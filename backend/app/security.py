from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from .config import cfg


def gerar_hash(senha: str) -> str:
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def conferir(senha: str, hash_: str) -> bool:
    return bcrypt.checkpw(senha.encode(), hash_.encode())


def criar_token(uid: int, papel: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=cfg.jwt_expira_min)
    return jwt.encode({"sub": str(uid), "papel": papel, "exp": exp}, cfg.jwt_segredo, algorithm="HS256")


def ler_token(token: str) -> dict:
    return jwt.decode(token, cfg.jwt_segredo, algorithms=["HS256"])
