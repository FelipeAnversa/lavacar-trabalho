from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..db import get_db
from ..models import Usuario
from ..schemas import LoginIn, RegistroIn, TokenOut, UsuarioOut
from ..security import conferir, criar_token, gerar_hash

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def por_email(db, email: str):
    return db.scalar(select(Usuario).where(Usuario.email == email.lower()))


@router.post("/registro", response_model=UsuarioOut, status_code=201, summary="Criar conta de cliente")
def registro(d: RegistroIn, db=Depends(get_db)):
    if por_email(db, d.email):
        raise HTTPException(409, "E-mail já cadastrado")
    u = Usuario(nome=d.nome, email=d.email.lower(), senha_hash=gerar_hash(d.senha), papel="cliente")
    db.add(u)
    db.commit()
    return u


@router.post("/login", response_model=TokenOut, summary="Autenticar e receber o JWT")
def login(d: LoginIn, db=Depends(get_db)):
    u = por_email(db, d.email)
    if not u or not conferir(d.senha, u.senha_hash):
        raise HTTPException(401, "E-mail ou senha incorretos")
    return {"access_token": criar_token(u.id, u.papel), "usuario": u}
