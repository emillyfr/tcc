from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from Backend.bd.medicoes_repositorio import MedicoesRepositorio
from Backend.dependencias import (
    obter_medicao_repositorio,
    obter_usuario_atual,
    verificar_chave_sensor,
)
from Backend.modelos.medicao import Medicao, MedicaoCriar
from Backend.modelos.usuario import Usuario


router = APIRouter(prefix="/medicoes", tags=["medicoes"])

@router.post(
    "/",
    response_model=Medicao,
    status_code=201,
    dependencies=[Depends(verificar_chave_sensor)],
)
async def registrar_medicao(
    dados: MedicaoCriar,
    medicao_repositorio: Annotated[MedicoesRepositorio, Depends(obter_medicao_repositorio)],
):
    try:
        medicao = await medicao_repositorio.registrar(dados)
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))
    if not medicao:
        raise HTTPException(status_code=404, detail="Sensor não cadastrado")
    return medicao




@router.get("/", response_model=list[Medicao])
async def listar_medicoes(
    medicao_repositorio: Annotated[MedicoesRepositorio, Depends(obter_medicao_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
    sensor_id: int | None = None,
    limite: Annotated[int, Query(ge=1, le=1000)] = 100,
):
    return await medicao_repositorio.buscar_medicoes_por_usuario(usuario.id_, sensor_id, limite)