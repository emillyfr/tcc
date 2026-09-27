from typing import Annotated

from Backend.Banco.app.bd.usuario_repositorio import UsuarioRepositorio
from Backend.Banco.app.dependencias import obter_usuario_repositorio
from fastapi import APIRouter, Depends, HTTPException, Form
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, RedirectResponse
router = APIRouter(
    prefix="/registro"
)


@router.get("/",response_class=HTMLResponse)
async def pagina_registro(request: Request):
    return templates.TemplateResponse("", {"request": request})

@router.post("/")
async def registrar_usuario(
                usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
                request: Request, 
                nome = Form(...),
                email = Form(...),
                senha = Form(...), 
                confirmar_senha = Form(...)
):
    data = {
        "nome":nome,
        "email":email,
        "senha":senha,
        "confirmar_senha":confirmar_senha
    }
    #talvez de errro pq não linkei a um html
    if not all([email,nome,senha,confirmar_senha]):
        return {"request":request,
                "error":"Campos obrigatórios faltantes",
                **data}
    
    usuario_existente=await usuario_repositorio.buscar_usuario_email(email)
    if usuario_repositorio:
        return {"request":request,
                        "error":"Usuarios inválido.",
                        **data}
        
    usuario_criar = UsuarioCriarAtualizar(nome=nome, email=email, senha=senha)
    usuario = await usuario_repositorio.criar_usuario(usuario_criar)
    if usuario:
        response = RedirectResponse(url="/login", status_code=303)
        return  response
    return {"request":request,
                        "error":"Não foi possivel criar usuario.",
                        **data
                        }
    