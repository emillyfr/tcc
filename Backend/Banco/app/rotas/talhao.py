from Backend.Banco.app.modelos.talhao import Talhao
from fastapi import APIRouter, Depends, HTTPException
from Backend.Banco.app.bd.talhao_repositorio import TalhaoRepositorio
from typing import Annotated
router = APIRouter(
    prefix="/talhoes",
    tags=["talhoes"],
    dependencies=[Depends(obter_usuario_atual)],
)


@router.post("/", response_model=Talhao, status_code=status.HTTP_201_CREATED)
async def criar_talhao(
    dados: Talhao,
    talhao_repositorio: TalhaoRepositorio = Depends(obter_talhao_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    if not await talhao_repositorio.propriedade_pertence_ao_usuario(dados.propriedade_id, usuario.id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Propriedade não pertence a este usuário")
    talhao = await talhao_repositorio.criar(dados.propriedade_id, dados.nome)
    return talhao


@router.get("/", response_model=list[Talhao])
async def listar_talhoes(
    propriedade_id: int | None = None,
    talhao_repositorio: TalhaoRepositorio = Depends(obter_talhao_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return await talhao_repositorio.listar_por_usuario(usuario.id, propriedade_id)


@router.delete("/{talhao_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover_talhao(
    talhao_id: int,
    talhao_repositorio: TalhaoRepositorio = Depends(get_talhao_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    removido = await talhao_repositorio.remover(talhao_id, usuario.id)
    if not removido:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Não encontrado o Talhao")