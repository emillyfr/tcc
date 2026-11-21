import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

_ALGORITMO = "HS256"
_EXPIRA_MINUTOS = 60 * 24 * 7  # 7 dias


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
        # hash inválido (por exemplo, usuário antigo salvo com senha em texto puro)
        return False


def criar_token(usuario_id: int) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=_EXPIRA_MINUTOS)
    # "sub" deve ser string, é o padrão do JWT
    payload = {"sub": str(usuario_id), "exp": expira}
    return jwt.encode(payload, _segredo(), algorithm=_ALGORITMO)


def validar_token(token: str) -> int:
    """Devolve o id do usuário. Lança jwt.PyJWTError se o token for inválido ou expirado."""
    payload = jwt.decode(token, _segredo(), algorithms=[_ALGORITMO])
    return int(payload["sub"])