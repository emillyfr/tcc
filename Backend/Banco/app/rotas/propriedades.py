from Backend.Banco.app.modelos.propriedade import Propriedade
from fastapi import APIRouter, Depends, HTTPException, Form
from Backend.Banco.app.bd.propriedade_repositorio import Propriedade
from Backend.Banco.app.bd.propriedade_repositorio import PropriedadeRepositorio, PropriedadeAtualizar

router = APIRouter(
    prefix="/propriedades",
    tags=["propriedades"],
    dependencies=[Depends(obter_usuario_atual)],
)


@router.post("/", response_model=Propriedade, status_code=status.HTTP_201_CREATED)
async def criar_propriedade(
    dados: Propriedade,
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return await propriedade_repositorio.criar(usuario.id, dados.nome, dados.localizacao)


@router.get("/", response_model=list[Propriedade])
async def listar_propriedades(
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return await propriedade_repositorio.listar_por_usuario(usuario.id)


@router.get("/{propriedade_id}", response_model=Propriedade)
async def buscar_propriedade(
    propriedade_id: int,
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    propriedade = await propriedade_repositorio.buscar_por_id(propriedade_id, usuario.id)
    if not propriedade:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Não encontrada")
    return propriedade


@router.put("/{propriedade_id}", response_model=Propriedade)
async def atualizar_propriedade(
    propriedade_id: int,
    dados: PropriedadeAtualizar,
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    propriedade = await propriedade_repositorio.atualizar(
        propriedade_id, usuario.id, dados.model_dump(exclude_unset=True)
    )
    if not propriedade:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Não encontrada")
    return propriedade


@router.delete("/{propriedade_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover_propriedade(
    propriedade_id: int,
    propriedade_repositorio: PropriedadeRepositorio = Depends(obter_propriedade_repositorio),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    removido = await propriedade_repositorio.remover(propriedade_id, usuario.id)
    if not removido:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Não encontrada")