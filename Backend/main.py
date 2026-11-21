from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from fastapi.staticfiles import StaticFiles

# Ajuste os nomes abaixo para os arquivos que você tem em Backend/Banco/app/rotas/
from Backend.rotas import usuario
from Backend.rotas import medicoes, propriedades, sensores, talhao


app = FastAPI(
    title="My system Agro",
    description="Sistema de monitoramento de lavouras",
    version="1.0.0",
)

# CORS só importa para Flutter Web (navegador). O app no celular ignora isso.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?|https://[a-z0-9-]+\.trycloudflare\.com",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# A proteção é feita por rota, com Depends(obter_usuario_atual) (JWT).
# Não existe middleware global de autenticação, para não bloquear o login,
# o Swagger (/docs) nem o Arduino (POST /medicoes/, que usa x-api-key).
app.include_router(usuario.router)       # /usuarios (cadastro, login, /me...)
app.include_router(propriedades.router)   # /propriedades
app.include_router(talhao.router)        # /talhoes
app.include_router(sensores.router)        # /sensores
app.include_router(medicoes.router)      # /medicoes


@app.get("/health")
async def health_check():
    return {"status": "OK"}

# Serve o app Flutter (flutter build web) no endereço raiz.
# Precisa vir POR ÚLTIMO: o "/" captura qualquer caminho que as rotas da API
# não reconheceram.
_PASTA_PAINEL = Path(__file__).resolve().parents[1] / "projetofinal" / "build" / "web"
if _PASTA_PAINEL.exists():
    app.mount("/", StaticFiles(directory=_PASTA_PAINEL, html=True), name="painel")