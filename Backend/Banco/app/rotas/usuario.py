from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from Backend.Banco.app.modelos.usuario import Usuario, UsuarioCriarAtualizar
from Backend.Banco.app.dependencias import obter_usuario_repositorio, obter_usuario_atual
from Backend.Banco.app.bd.usuario_repositorio import UsuarioRepositorio
from Backend.Banco.app.servicos.seguranca import gerar_hash_senha, verificar_senha, criar_token

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

# Atalhos pra não repetir Annotated[..., Depends(...)] em toda rota
RepositorioUsuario = Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)]
UsuarioLogado = Annotated[Usuario, Depends(obter_usuario_atual)]

# Garante que o hash da senha nunca vai na resposta, mesmo que o repositório o devolva
SEM_SENHA = {"senha"}


class LoginEntrada(BaseModel):
    email: str
    senha: str


class LoginSaida(BaseModel):
    token: str
    usuario: Usuario


def _validar_senha(senha: str | None) -> str:
    # bcrypt só considera os primeiros 72 bytes
    if not senha or not (6 <= len(senha) <= 72) or len(senha.encode("utf-8")) > 72:
        raise HTTPException(422, "A senha deve ter entre 6 e 72 caracteres")
    return senha


def _garantir_mesmo_usuario(usuario_id: int, usuario_logado: Usuario) -> None:
    if usuario_id != usuario_logado.id_:
        raise HTTPException(403, "Você só pode acessar a sua própria conta")


# ---------- Rotas públicas ----------

@router.post("/login", response_model=LoginSaida)
async def login(dados: LoginEntrada, usuario_repositorio: RepositorioUsuario):
    credenciais = await usuario_repositorio.buscar_credenciais_por_email(dados.email)

    # mesma mensagem pra e-mail inexistente e senha errada, pra não revelar
    # quais e-mails têm conta
    if not credenciais or not verificar_senha(dados.senha, credenciais[1]):
        raise HTTPException(401, "E-mail ou senha incorretos")

    usuario = credenciais[0]
    return LoginSaida(token=criar_token(usuario.id_), usuario=usuario)


@router.post("/", response_model=Usuario, response_model_exclude=SEM_SENHA, status_code=201)
async def criar_usuario(usuario: UsuarioCriarAtualizar, usuario_repositorio: RepositorioUsuario):
    senha = _validar_senha(usuario.senha)
    dados = usuario.model_copy(update={"senha": gerar_hash_senha(senha)})
    try:
        return await usuario_repositorio.criar_usuario(dados)
    except ValueError as erro:  # e-mail duplicado (o repositório levanta ValueError)
        raise HTTPException(409, str(erro))


# ---------- Rotas protegidas (exigem token) ----------
# /me vem antes de /{usuario_id} pra "me" não ser lido como um id

@router.get("/me", response_model=Usuario, response_model_exclude=SEM_SENHA)
async def meu_usuario(usuario_logado: UsuarioLogado):
    return usuario_logado


@router.get("/{usuario_id}", response_model=Usuario, response_model_exclude=SEM_SENHA)
async def obter_usuario(
    usuario_id: int,
    usuario_repositorio: RepositorioUsuario,
    usuario_logado: UsuarioLogado,
):
    _garantir_mesmo_usuario(usuario_id, usuario_logado)
    usuario = await usuario_repositorio.obter_usuario(usuario_id)
    if not usuario:
        raise HTTPException(404, "Usuário não encontrado")
    return usuario


@router.put("/{usuario_id}", response_model=Usuario, response_model_exclude=SEM_SENHA)
async def atualizar_usuario(
    usuario_id: int,
    usuario: UsuarioCriarAtualizar,
    usuario_repositorio: RepositorioUsuario,
    usuario_logado: UsuarioLogado,
):
    _garantir_mesmo_usuario(usuario_id, usuario_logado)

    dados = usuario
    if usuario.senha:  # senha é opcional na atualização
        dados = usuario.model_copy(
            update={"senha": gerar_hash_senha(_validar_senha(usuario.senha))}
        )

    try:
        atualizado = await usuario_repositorio.atualizar_usuario(usuario_id, dados)
    except ValueError as erro:
        raise HTTPException(409, str(erro))

    if not atualizado:
        raise HTTPException(404, "Usuário não encontrado")
    return atualizado


@router.delete("/{usuario_id}", status_code=204)
async def deletar_usuario(
    usuario_id: int,
    usuario_repositorio: RepositorioUsuario,
    usuario_logado: UsuarioLogado,
):
    _garantir_mesmo_usuario(usuario_id, usuario_logado)
    if not await usuario_repositorio.deletar_usuario(usuario_id):
        raise HTTPException(404, "Usuário não encontrado")