from Backend.Banco.app.modelos.usuario import Usuario, UsuarioCriarAtualizar
from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated
from Backend.Banco.app.dependencias import obter_usuario_repositorio
from Backend.Banco.app.bd.usuario_repositorio import UsuarioRepositorio


router = APIRouter(
    prefix="/Usuarios"
)
 


@router.get("/",response_model=list[Usuario])
async def listar_usuarios(
    usuario_repositorio: Annotated [UsuarioRepositorio, 
                                    Depends(obter_usuario_repositorio)]):
    return await usuario_repositorio.listar_usuarios()
   
    return usuario_list

@router.get("/{usuario_id}",response_model=Usuario | None)
async def obter_usuario(
    usuario_repoositorio: Annotated [UsuarioRepositorio, Depends(obter_usuario_repositorio)], 
    usuario_id: int):
    usuario = await  usuario_repoositorio.obter_usuario(usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario

@router.post("/",response_model=Usuario, status_code=201)
async def criar_usuario(
    usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
    usuario: UsuarioCriarAtualizar
):
    return await usuario_repositorio.criar_usuario(usuario)

@router.put("/{usuario_id}", response_model= Usuario | None)
async def atualizar_usuario(
    usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
    usuario_id: int,
    usuario: UsuarioCriarAtualizar
):
    usuario_atualizado = await usuario_repositorio.atualizar_usuario(usuario_id,usuario)
    if not usuario_atualizado:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario_atualizado

@router.delete("/{usuario_id}", status_code=204)
async def deletar_usuario(
    usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
    usuario_id: int
):
    sucesso = await usuario_repositorio.deletar_usuario(usuario_id)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")