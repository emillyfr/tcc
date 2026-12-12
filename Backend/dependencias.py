import os
import secrets
from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException

from Backend.bd.local import BancoDeDados
from Backend.bd.usuario_repositorio import UsuarioRepositorio
from Backend.bd.medicoes_repositorio import MedicoesRepositorio
from Backend.bd.propriedade_repositorio import PropriedadeRepositorio
from Backend.bd.sensor_repositorio import SensorRepositorio
from Backend.bd.talhao_repositorio import TalhaoRepositorio
from Backend.modelos.usuario import Usuario
from Backend.servicos.seguranca import validar_token


banco_de_dados = BancoDeDados()


def obter_banco_de_dados() -> BancoDeDados:
    return banco_de_dados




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


def verificar_chave_sensor(x_api_key: Annotated[str | None, Header()] = None) -> None:
    chave_esperada = os.getenv("SENSOR_API_KEY")
    if not chave_esperada:
        raise RuntimeError("Defina a variável de ambiente SENSOR_API_KEY")
    if not x_api_key or not secrets.compare_digest(
        x_api_key.encode(), chave_esperada.encode()
    ):
        raise HTTPException(401, "Chave de API inválida")