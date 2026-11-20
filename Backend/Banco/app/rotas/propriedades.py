from typing import Annotated

from Backend.Banco.app.modelos.propriedade import Propriedade
from fastapi import APIRouter, Depends, HTTPException, status
from Backend.Banco.app.bd.propriedade_repositorio import Propriedade, PropriedadeCriar
from Backend.Banco.app.bd.propriedade_repositorio import PropriedadeRepositorio, PropriedadeAtualizar
from Backend.Banco.app.dependencias import obter_usuario_repositorio
from Backend.Banco.app.modelos.usuario import Usuario
from Backend.Banco.app.dependencias import obter_propriedade_repositorio
from Backend.Banco.app.dependencias import (
    obter_propriedade_repositorio,
    obter_usuario_atual,
)

router = APIRouter(
    prefix="/propriedades",
    tags=["propriedades"],
    dependencies=[Depends(obter_usuario_repositorio)],
)


@router.post("/", response_model=Propriedade)
async def criar_propriedade(
    dados: PropriedadeCriar,
    propriedade_repositorio: Annotated[PropriedadeRepositorio, Depends(obter_propriedade_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
):
    return await propriedade_repositorio.criar(usuario.id_, dados)


@router.get("/", response_model=list[Propriedade])
async def listar_propriedades(
    propriedade_repositorio: Annotated[PropriedadeRepositorio, Depends(obter_propriedade_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
):
    return await propriedade_repositorio.listar_por_usuario(usuario.id_)


@router.get("/{propriedade_id}", response_model=Propriedade)
async def buscar_propriedade(
    propriedade_id: int,
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_repositorio),
):
    propriedade = await propriedade_repositorio.buscar_por_id(propriedade_id, usuario.id_)
    if not propriedade:
        raise HTTPException(status_code=404, detail= "Não encontrada")
    return propriedade


@router.put("/{propriedade_id}", response_model=Propriedade)
async def atualizar_propriedade(
    propriedade_id: int,
    dados: PropriedadeAtualizar,
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_repositorio),
):
    propriedade = await propriedade_repositorio.atualizar(
        propriedade_id, usuario.id_, dados.model_dump(exclude_unset=True)
    )
    if not propriedade:
        raise HTTPException(status_code=404, detail=  "Não encontrada")
    return propriedade


@router.delete("/{propriedade_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover_propriedade(
    propriedade_id: int,
    propriedade_repositorio: Annotated[PropriedadeRepositorio, Depends(obter_propriedade_repositorio)],
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
):
    removido = await propriedade_repositorio.remover(propriedade_id, usuario.id_)
    if not removido:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Propriedade não encontrada")