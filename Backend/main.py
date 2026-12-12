from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from http import HTTPStatus
import logging
from fastapi import Request
from Backend.rotas import usuario
from Backend.rotas import medicoes, propriedades, sensores, talhao


load_dotenv(Path(__file__).resolve().parents[1] / ".env")


app = FastAPI(
    title="My system Agro",
    description="Sistema de monitoramento de lavouras",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?|https://[a-z0-9-]+\.trycloudflare\.com",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(usuario.router)       
app.include_router(propriedades.router)   
app.include_router(talhao.router)       
app.include_router(sensores.router)        
app.include_router(medicoes.router)      

log = logging.getLogger("uvicorn.error")

@app.middleware("http")
async def medir_bytes(request: Request, call_next):
    if not (request.method == "POST" and request.url.path == "/medicoes/"):
        return await call_next(request)

   
    linha = f"{request.method} {request.url.path} HTTP/1.1\r\n"
    cabecalhos = sum(len(n) + len(v) + 4 for n, v in request.scope["headers"]) + 2
    corpo = int(request.headers.get("content-length", 0))
    total_req = len(linha) + cabecalhos + corpo

    resposta = await call_next(request)

   
    frase = HTTPStatus(resposta.status_code).phrase
    linha_resp = f"HTTP/1.1 {resposta.status_code} {frase}\r\n"
    cab_resp = sum(len(n) + len(v) + 4 for n, v in resposta.raw_headers) + 2
    corpo_resp = int(resposta.headers.get("content-length", 0))
    total_resp = len(linha_resp) + cab_resp + corpo_resp

    if not getattr(medir_bytes, "ja_listou", False):
        medir_bytes.ja_listou = True
        for n, v in request.scope["headers"]:
            log.info("CAB %s = %d B", n.decode(), len(n) + len(v) + 4)
    
    log.info(
        "BYTES req: linha=%d cab=%d corpo=%d total=%d | resp: total=%d",
        len(linha), cabecalhos, corpo, total_req, total_resp,
    )
    return resposta

    

@app.get("/health")
async def health_check():
    return {"status": "OK"}


_PASTA_PAINEL = Path(__file__).resolve().parents[1] / "projetofinal" / "build" / "web"
if _PASTA_PAINEL.exists():
    app.mount("/", StaticFiles(directory=_PASTA_PAINEL, html=True), name="painel")