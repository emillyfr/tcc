from Backend.Banco.app.modelos.sensor import Sensor
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from Backend.Banco.app.bd.sensor_repositorio import SensorRepositorio

router = APIRouter(
    prefix="/sensores",
    tags=["sensores"],
    dependencies=[Depends(obter_usuario_atual)],
)

@router.post("/", response_model=Sensor, status_code=status.HTTP_201_CREATED)
async def criar_sensor(
    dados: Sensor,
    sensores_repository: SensorRepositorio = Depends(obter_sensor_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    if not await sensores_repository.talhao_pertence_ao_usuario(dados.talhao_id, usuario.id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Talhão não pertence a este usuário")

    try:
        return await sensores_repository.criar(dados.talhao_id, dados.tipo, dados.identificador)
    except ValueError as erro:
        raise HTTPException(status.HTTP_409_CONFLICT, str(erro))


@router.get("/", response_model=list[Sensor])
async def listar_sensores(
    talhao_id: int | None = None,
    sensores_repository: SensorRepositorio = Depends(get_sensor_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return await sensores_repository.listar_por_usuario(usuario.id, talhao_id)