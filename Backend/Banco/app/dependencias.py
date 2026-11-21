import os
import secrets
from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException

from Backend.Banco.app.bd.local import BancoDeDados
from Backend.Banco.app.bd.usuario_repositorio import UsuarioRepositorio
from Backend.Banco.app.bd.medicoes_repositorio import MedicoesRepositorio
from Backend.Banco.app.bd.propriedade_repositorio import PropriedadeRepositorio
from Backend.Banco.app.bd.sensor_repositorio import SensorRepositorio
from Backend.Banco.app.bd.talhao_repositorio import TalhaoRepositorio
from Backend.Banco.app.modelos.usuario import Usuario
from Backend.Banco.app.servicos.seguranca import validar_token

# Uma instância só pra aplicação inteira
banco_de_dados = BancoDeDados()


def obter_banco_de_dados() -> BancoDeDados:
    return banco_de_dados


# Cada fábrica usa o banco que RECEBEU (banco_de_dados_local), e não a variável
# global. Assim o Depends funciona de verdade e dá pra trocar o banco nos testes.

def obter_usuario_repositorio(
    banco_de_dados_local: Annotated[BancoDeDados, Depends(obter_banco_de_dados)],
) -> UsuarioRepositorio:
    return UsuarioRepositorio(banco_de_dados_local)


def obter_medicao_repositorio(
    banco_de_dados_local: Annotated[BancoDeDados, Depends(obter_banco_de_dados)],
) -> MedicoesRepositorio:
    return MedicoesRepositorio(banco_de_dados_local)


def obter_propriedade_repositorio(
    banco_de_dados_local: Annotated[BancoDeDados, Depends(obter_banco_de_dados)],
) -> PropriedadeRepositorio:
    return PropriedadeRepositorio(banco_de_dados_local)


def obter_sensor_repositorio(
    banco_de_dados_local: Annotated[BancoDeDados, Depends(obter_banco_de_dados)],
) -> SensorRepositorio:
    return SensorRepositorio(banco_de_dados_local)


def obter_talhao_repositorio(
    banco_de_dados_local: Annotated[BancoDeDados, Depends(obter_banco_de_dados)],
) -> TalhaoRepositorio:
    return TalhaoRepositorio(banco_de_dados_local)


# Lê o token do header "Authorization: Bearer <token>" e devolve o usuário logado.
# Qualquer rota que declare `usuario: Annotated[Usuario, Depends(obter_usuario_atual)]`
# fica protegida: sem token válido, responde 401.
async def obter_usuario_atual(
    usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
    authorization: Annotated[str | None, Header()] = None,
) -> Usuario:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Token não informado")

    try:
        usuario_id = validar_token(authorization.split(" ", 1)[1])
    except jwt.PyJWTError:
        raise HTTPException(401, "Token inválido ou expirado")

    usuario = await usuario_repositorio.obter_usuario(usuario_id)
    if not usuario:
        raise HTTPException(401, "Usuário não encontrado")
    return usuario


# Protege o POST /medicoes/, que é chamado pelo Arduino (que não tem login).
# O Arduino manda a chave no header "x-api-key"; o FastAPI converte o parâmetro
# x_api_key para esse nome de header sozinho.
def verificar_chave_sensor(x_api_key: Annotated[str | None, Header()] = None) -> None:
    chave_esperada = os.getenv("SENSOR_API_KEY")
    if not chave_esperada:
        raise RuntimeError("Defina a variável de ambiente SENSOR_API_KEY")
    if not x_api_key or not secrets.compare_digest(
        x_api_key.encode(), chave_esperada.encode()
    ):
        raise HTTPException(401, "Chave de API inválida")