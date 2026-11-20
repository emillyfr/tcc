from Backend.Banco.app.modelos.talhao import Talhao, TalhaoCriar
from fastapi import APIRouter, Depends, HTTPException,status
from Backend.Banco.app.bd.talhao_repositorio import TalhaoRepositorio
from Backend.Banco.app.modelos.usuario import Usuario
from Backend.Banco.app.dependencias import obter_usuario_repositorio, obter_usuario_atual
from Backend.Banco.app.dependencias import obter_talhao_repositorio
from typing import Annotated
router = APIRouter(
    prefix="/talhoes",
    tags=["talhoes"],
    dependencies=[Depends(obter_usuario_repositorio)],
)


@router.post("/", response_model=Talhao, status_code=status.HTTP_201_CREATED)
async def criar_talhao(  
    dados: TalhaoCriar,
    talhao_repositorio: Annotated[TalhaoRepositorio, Depends(obter_talhao_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)] 
):
    if not await talhao_repositorio.propriedade_pertence_ao_usuario(dados.propriedade_id, usuario.id_):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Propriedade não pertence a este usuário")
    talhao = await talhao_repositorio.criar(dados)
    return talhao


@router.get("/", response_model=list[Talhao])
async def listar_talhoes(
    talhao_repositorio: Annotated[TalhaoRepositorio, Depends(obter_talhao_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
    propriedade_id: int | None = None,
):
    return await talhao_repositorio.listar_por_usuario(usuario.id_,propriedade_id)


@router.delete("/{talhao_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover_talhao(
    talhao_id: int,
    talhao_repositorio: Annotated[TalhaoRepositorio, Depends(obter_talhao_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
):
    removido = await talhao_repositorio.remover(talhao_id, usuario.id_)
    if not removido:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Talhão não encontrado")