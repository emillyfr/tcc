import hashlib
import secrets
import bcrypt
import jwt
import os
from datetime import datetime, timedelta, timezone



_ALGORITMO = "HS256"
_EXPIRA_MINUTOS = 60 * 24 * 7  
_EXPIRA_ACESSO_MINUTOS = 15
_EXPIRA_REFRESH_DIAS = 30

def _segredo() -> str:
    segredo = os.getenv("JWT_SECRET")
    if not segredo:
        raise RuntimeError("Defina a variável de ambiente JWT_SECRET")
    return segredo


def gerar_hash_senha(senha: str) -> str:
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_senha(senha: str, hash_senha: str) -> bool:
    try:
        return bcrypt.checkpw(senha.encode("utf-8"), hash_senha.encode("utf-8"))
    except ValueError:
        return False


def criar_token(usuario_id: int) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=_EXPIRA_ACESSO_MINUTOS)
    payload = {"sub": str(usuario_id), "exp": expira}
    return jwt.encode(payload, _segredo(), algorithm=_ALGORITMO)

def hash_refresh(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def validar_token(token: str) -> int:
    """Devolve o id do usuário. Lança jwt.PyJWTError se o token for inválido ou expirado."""
    payload = jwt.decode(token, _segredo(), algorithms=[_ALGORITMO])
    return int(payload["sub"])

def gerar_refresh_token() -> tuple[str, str, datetime]:
    """Devolve (token para o cliente, hash para o banco, data de expiração)."""
    token = secrets.token_urlsafe(48)
    expira = datetime.now(timezone.utc) + timedelta(days=_EXPIRA_REFRESH_DIAS)
    return token, hash_refresh(token), expira