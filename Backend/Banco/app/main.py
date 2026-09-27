from fastapi import FastAPI
from Backend.Banco.app.rotas import usuario, login, registro
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from Backend.Banco.app.autenticacao_middleware import AuthenticationToken


app = FastAPI(
    title="My system Agro",
    description="Sistema de monitoramento de lavouras",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:49751"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#app.mount("/static", StaticFiles(directory="static"), name="static")
app.add_middleware(AuthenticationToken)
app.include_router(usuario.router)
app.include_router(login.router)
app.include_router(registro.router)

@app.get("/health")
async def health_check():
    return{"status":"OK"}

#@app.get("/", response_class=HTMLResponse)
#async def front_page(request: Request):
#    return templates.TemplateResponse("index.html",{"request":request, "titulo":"Agriculture", "versao":"1.0.0"})

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/login",status_code=303)
    response.delete_cookie("session_token")
    return response