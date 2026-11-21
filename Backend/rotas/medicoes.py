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

# minúsculo: é o que o Arduino e o app Flutter chamam
router = APIRouter(prefix="/medicoes", tags=["medicoes"])


# -----------------------------------------------------------------
# POST /medicoes/  -> chamado pelo ARDUINO/ESP32, não pelo app
# Body: { "identificador": "ESP32-UMIDADE-01", "valor": 42.5 }
# Auth: header  x-api-key: <SENSOR_API_KEY>
# -----------------------------------------------------------------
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


# -----------------------------------------------------------------
# GET /medicoes/?sensor_id=&limite=  -> consulta usada pelo app
# Auth: JWT do usuário; só devolve medições de sensores dele.
# -----------------------------------------------------------------

@router.get("/", response_model=list[Medicao])
async def listar_medicoes(
    medicao_repositorio: Annotated[MedicoesRepositorio, Depends(obter_medicao_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
    sensor_id: int | None = None,
    limite: Annotated[int, Query(ge=1, le=1000)] = 100,
):
    return await medicao_repositorio.buscar_medicoes_por_usuario(usuario.id_, sensor_id, limite)