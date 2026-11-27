import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .db import get_db
from .models import Usuario
from .security import ler_token

bearer = HTTPBearer(auto_error=False, description="Cole o token devolvido por POST /auth/login")


def usuario_atual(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db=Depends(get_db)) -> Usuario:
    """401 se não houver token válido."""
    if not cred:
        raise HTTPException(401, "Token ausente")
    try:
        uid = int(ler_token(cred.credentials)["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(401, "Token inválido ou expirado")
    u = db.get(Usuario, uid)
    if not u:
        raise HTTPException(401, "Usuário não encontrado")
    return u


def exige(*papeis: str):
    """403 se o papel do usuário não estiver em `papeis`."""
    def dep(u: Usuario = Depends(usuario_atual)) -> Usuario:
        if u.papel not in papeis:
            raise HTTPException(403, "Acesso negado para o seu perfil")
        return u
    return dep
