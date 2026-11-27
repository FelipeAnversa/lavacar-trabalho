from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..db import get_db
from ..deps import exige
from ..models import Usuario
from ..schemas import RegistroIn, UsuarioOut
from ..security import gerar_hash
from .auth import por_email

router = APIRouter(prefix="/usuarios", tags=["Funcionários (admin)"], dependencies=[Depends(exige("admin"))])


@router.get("", response_model=list[UsuarioOut], summary="Listar usuários por papel")
def listar(papel: Literal["funcionario", "cliente", "admin"] = "funcionario", db=Depends(get_db)):
    return db.scalars(select(Usuario).where(Usuario.papel == papel).order_by(Usuario.nome)).all()


@router.post("", response_model=UsuarioOut, status_code=201, summary="Cadastrar funcionário")
def criar_funcionario(d: RegistroIn, db=Depends(get_db)):
    if por_email(db, d.email):
        raise HTTPException(409, "E-mail já cadastrado")
    u = Usuario(nome=d.nome, email=d.email.lower(), senha_hash=gerar_hash(d.senha), papel="funcionario")
    db.add(u)
    db.commit()
    return u
