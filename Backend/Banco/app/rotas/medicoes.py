from Backend.Banco.app.modelos.medicao import Medicao
from Backend.Banco.app.bd.medicoes_repositorio import MedicoesRepositorio
from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated

from typing import Annotated
router = APIRouter(
    prefix="/Medicoes"
)
 
 
@router.post(
    "/",
    response_model=Medicao,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verificar_chave_sensor)],
)
async def registrar_medicao(
    dados: Medicao,
    repo: MedicoesRepositorio = Depends(obter_medicao_repositorio),
):
    medicao = await repo.registrar(dados)
    if not medicao:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Sensor não cadastrado")
    return medicao


@router.get("/", response_model=list[Medicao])
async def listar_medicoes(
    sensor_id: int | None = None,
    limite: int = 100,
    repo: MedicoesRepositorio = Depends(obter_medicao_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return await repo.listar_por_usuario(usuario.id_, sensor_id, limite)