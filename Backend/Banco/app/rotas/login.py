from typing import Annotated
from Backend.Banco.app.bd.usuario_repositorio import UsuarioRepositorio
from Backend.Banco.app.dependencias import obter_usuario_repositorio
from fastapi import APIRouter, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
router = APIRouter(
    prefix="/login"
)



templates = Jinja2Templates(directory="templates")


@router.get("/",response_class=HTMLResponse)
async def pagina_login(request: Request):
    return templates.TemplateResponse("", {"request": request})

@router.post("/")
async def login(
                usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
                request: Request, 
                email = Form(...),
                senha = Form(...), 
):
    usuario = await usuario_repositorio.buscar_usuario_por_email_senha(email,senha)
    if usuario:
        response = RedirectResponse(url="",status_code=303)
        response.set_cookie(key="session_token", value="token-senha", httponly=True)
        return response
    