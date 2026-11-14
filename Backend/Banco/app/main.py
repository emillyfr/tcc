from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ajuste os nomes abaixo para os arquivos que você tem em Backend/Banco/app/rotas/
from Backend.Banco.app.rotas import usuario,  talhao, propriedades, sensores, medicoes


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