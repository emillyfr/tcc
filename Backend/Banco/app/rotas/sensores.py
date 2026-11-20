from Backend.Banco.app.modelos.sensor import Sensor, SensorCriar
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from Backend.Banco.app.bd.sensor_repositorio import SensorRepositorio
from Backend.Banco.app.dependencias import obter_usuario_repositorio, obter_usuario_atual
from Backend.Banco.app.dependencias import obter_sensor_repositorio
from Backend.Banco.app.modelos.usuario import Usuario

router = APIRouter(
    prefix="/sensores",
    tags=["sensores"],
    dependencies=[Depends(obter_usuario_repositorio)],
)


@router.post("/", response_model=Sensor, status_code=status.HTTP_201_CREATED)
async def criar_sensor(
    dados: SensorCriar,
    sensores_repository: Annotated[SensorRepositorio, Depends(obter_sensor_repositorio)],
    usuario: Annotated[Usuario,Depends(obter_usuario_atual) ]  ,
):
    if not await sensores_repository.talhao_pertence_ao_usuario(dados.talhao_id, usuario.id_):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Talhão não pertence a este usuário")

    try:
        return await sensores_repository.criar(dados)
    except ValueError as erro:
        raise HTTPException(status.HTTP_409_CONFLICT, str(erro))


@router.get("/", response_model=list[Sensor])
async def listar_sensores(
    sensores_repository: Annotated[SensorRepositorio,Depends(obter_sensor_repositorio)],
    usuario: Annotated[Usuario,Depends(obter_usuario_atual)] ,
    talhao_id: int | None = None,
    
):
    return await sensores_repository.listar_por_usuario(usuario.id_, talhao_id)

@router.delete("/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover_sensor(
    sensor_id: int,
    sensores_repository: Annotated[SensorRepositorio, Depends(obter_sensor_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
):
    if not await sensores_repository.remover(sensor_id, usuario.id_):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Sensor não encontrado")