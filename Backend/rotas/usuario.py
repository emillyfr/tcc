from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from Backend.modelos.usuario import Usuario, UsuarioCriarAtualizar
from Backend.dependencias import obter_usuario_repositorio, obter_usuario_atual
from Backend.bd.usuario_repositorio import UsuarioRepositorio
from Backend.servicos.seguranca import (
    gerar_hash_senha,
    verificar_senha,
    criar_token,
    gerar_refresh_token,
    hash_refresh,
)
router = APIRouter(prefix="/usuarios", tags=["usuarios"])


RepositorioUsuario = Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)]
UsuarioLogado = Annotated[Usuario, Depends(obter_usuario_atual)]


SEM_SENHA = {"senha"}


class LoginEntrada(BaseModel):
    email: str
    senha: str


class LoginSaida(BaseModel):
    token: str
    refresh_token: str
    usuario: Usuario


class RefreshEntrada(BaseModel):
    refresh_token: str


class RefreshSaida(BaseModel):
    token: str
    refresh_token: str


def _validar_senha(senha: str | None) -> str:
    if not senha or not (6 <= len(senha) <= 72) or len(senha.encode("utf-8")) > 72:
        raise HTTPException(422, "A senha deve ter entre 6 e 72 caracteres")
    return senha


def _garantir_mesmo_usuario(usuario_id: int, usuario_logado: Usuario) -> None:
    if usuario_id != usuario_logado.id_:
        raise HTTPException(403, "Você só pode acessar a sua própria conta")


async def _emitir_refresh(usuario_id: int, repositorio: UsuarioRepositorio) -> str:
    token, token_hash, expira = gerar_refresh_token()
    await repositorio.salvar_refresh(usuario_id, token_hash, expira)
    return token


# ---------- Rotas públicas ----------

@router.post("/login", response_model=LoginSaida)
async def login(dados: LoginEntrada, usuario_repositorio: RepositorioUsuario):
    credenciais = await usuario_repositorio.buscar_credenciais_por_email(dados.email)

    if not credenciais or not verificar_senha(dados.senha, credenciais[1]):
        raise HTTPException(401, "E-mail ou senha incorretos")

    usuario = credenciais[0]
    refresh = await _emitir_refresh(usuario.id_, usuario_repositorio)
    return LoginSaida(
        token=criar_token(usuario.id_), refresh_token=refresh, usuario=usuario
    )


@router.post("/refresh", response_model=RefreshSaida)
async def renovar_token(dados: RefreshEntrada, usuario_repositorio: RepositorioUsuario):
    token_hash = hash_refresh(dados.refresh_token)
    registro = await usuario_repositorio.buscar_refresh(token_hash)

    if not registro:
        raise HTTPException(401, "Refresh token inválido")
    if registro.revogado:
        # token já usado: pode ter sido roubado, então encerra todas as sessões
        await usuario_repositorio.revogar_todos_refresh(registro.usuario_id)
        raise HTTPException(401, "Refresh token inválido")
    if datetime.fromisoformat(registro.expira_em) < datetime.now(timezone.utc):
        raise HTTPException(401, "Sessão expirada")

    # rotação atômica: só um pedido consegue revogar este token
    if not await usuario_repositorio.revogar_refresh(token_hash):
        raise HTTPException(401, "Refresh token inválido")

    novo_refresh = await _emitir_refresh(registro.usuario_id, usuario_repositorio)
    return RefreshSaida(
        token=criar_token(registro.usuario_id), refresh_token=novo_refresh
    )


@router.post("/logout", status_code=204)
async def logout(dados: RefreshEntrada, usuario_repositorio: RepositorioUsuario):
    await usuario_repositorio.revogar_refresh(hash_refresh(dados.refresh_token))


@router.post("/", response_model=Usuario, response_model_exclude=SEM_SENHA, status_code=201)
async def criar_usuario(usuario: UsuarioCriarAtualizar, usuario_repositorio: RepositorioUsuario):
    senha = _validar_senha(usuario.senha)
    dados = usuario.model_copy(update={"senha": gerar_hash_senha(senha)})
    try:
        return await usuario_repositorio.criar_usuario(dados)
    except ValueError as erro:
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
    if usuario.senha:
        dados = usuario.model_copy(
            update={"senha": gerar_hash_senha(_validar_senha(usuario.senha))}
        )

    try:
        atualizado = await usuario_repositorio.atualizar_usuario(usuario_id, dados)
    except ValueError as erro:
        raise HTTPException(409, str(erro))

    if not atualizado:
        raise HTTPException(404, "Usuário não encontrado")
    if usuario.senha:
        await usuario_repositorio.revogar_todos_refresh(usuario_id)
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