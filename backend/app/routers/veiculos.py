from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select

from ..db import get_db
from ..deps import exige
from ..models import Usuario, Veiculo
from ..schemas import VeiculoIn, VeiculoOut

router = APIRouter(prefix="/veiculos", tags=["Veículos (cliente)"])


def _meu(db, u, id):
    v = db.get(Veiculo, id)
    if not v or v.cliente_id != u.id or not v.ativo:
        raise HTTPException(404, "Veículo não encontrado")
    return v


@router.get("", response_model=list[VeiculoOut], summary="Meus veículos")
def listar(u: Usuario = Depends(exige("cliente")), db=Depends(get_db)):
    return db.scalars(select(Veiculo).where(Veiculo.cliente_id == u.id, Veiculo.ativo).order_by(Veiculo.placa)).all()


@router.post("", response_model=VeiculoOut, status_code=201, summary="Cadastrar veículo")
def criar(d: VeiculoIn, u: Usuario = Depends(exige("cliente")), db=Depends(get_db)):
    v = db.scalar(select(Veiculo).where(Veiculo.cliente_id == u.id, Veiculo.placa == d.placa))
    if v and v.ativo:
        raise HTTPException(409, "Você já cadastrou essa placa")
    if v:  # placa removida antes: reativa
        v.ativo, v.modelo = True, d.modelo
    else:
        v = Veiculo(**d.model_dump(), cliente_id=u.id)
        db.add(v)
    db.commit()
    return v


@router.put("/{id}", response_model=VeiculoOut, summary="Editar veículo")
def editar(id: int, d: VeiculoIn, u: Usuario = Depends(exige("cliente")), db=Depends(get_db)):
    v = _meu(db, u, id)
    outro = db.scalar(select(Veiculo.id).where(Veiculo.cliente_id == u.id, Veiculo.placa == d.placa, Veiculo.id != id))
    if outro:
        raise HTTPException(409, "Você já cadastrou essa placa")
    v.placa, v.modelo = d.placa, d.modelo
    db.commit()
    return v


@router.delete("/{id}", status_code=204, summary="Remover veículo (soft delete)")
def remover(id: int, u: Usuario = Depends(exige("cliente")), db=Depends(get_db)):
    _meu(db, u, id).ativo = False
    db.commit()
    return Response(status_code=204)
