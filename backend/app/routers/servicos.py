from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, select

from ..db import get_db
from ..deps import exige
from ..models import Servico
from ..schemas import Pagina, ServicoIn, ServicoOut

router = APIRouter(prefix="/servicos", tags=["Serviços"])
admin = Depends(exige("admin"))


def _lista(db, pagina, tamanho, busca, so_ativos):
    conds = [Servico.nome.ilike(f"%{busca.strip()}%")] if busca else []
    if so_ativos:
        conds.append(Servico.ativo)
    total = db.scalar(select(func.count(Servico.id)).where(*conds))
    itens = db.scalars(select(Servico).where(*conds).order_by(Servico.nome)
                       .limit(tamanho).offset((pagina - 1) * tamanho)).all()
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


@router.get("", response_model=Pagina[ServicoOut], summary="Catálogo público (só ativos, com busca e paginação)")
def listar(busca: str | None = None, pagina: int = Query(1, ge=1), tamanho: int = Query(9, ge=1, le=100),
           db=Depends(get_db)):
    return _lista(db, pagina, tamanho, busca, True)


@router.get("/todos", response_model=Pagina[ServicoOut], dependencies=[admin], summary="Admin: inclui inativos")
def listar_todos(busca: str | None = None, pagina: int = Query(1, ge=1), tamanho: int = Query(10, ge=1, le=100),
                 db=Depends(get_db)):
    return _lista(db, pagina, tamanho, busca, False)


@router.get("/{id}", response_model=ServicoOut, summary="Detalhe de um serviço ativo")
def detalhe(id: int, db=Depends(get_db)):
    s = db.get(Servico, id)
    if not s or not s.ativo:
        raise HTTPException(404, "Serviço não encontrado")
    return s


def _nome_livre(db, nome, ignorar=None):
    outro = db.scalar(select(Servico).where(func.lower(Servico.nome) == nome.lower()))
    if outro and outro.id != ignorar:
        raise HTTPException(409, "Já existe um serviço com esse nome")


@router.post("", response_model=ServicoOut, status_code=201, dependencies=[admin], summary="Admin: cadastrar serviço")
def criar(d: ServicoIn, db=Depends(get_db)):
    _nome_livre(db, d.nome)
    s = Servico(**d.model_dump())
    db.add(s)
    db.commit()
    return s


@router.put("/{id}", response_model=ServicoOut, dependencies=[admin], summary="Admin: editar serviço")
def editar(id: int, d: ServicoIn, db=Depends(get_db)):
    s = db.get(Servico, id)
    if not s:
        raise HTTPException(404, "Serviço não encontrado")
    _nome_livre(db, d.nome, id)
    for k, v in d.model_dump().items():
        setattr(s, k, v)
    db.commit()
    return s


@router.delete("/{id}", status_code=204, dependencies=[admin], summary="Admin: desativar (soft delete)")
def desativar(id: int, db=Depends(get_db)):
    s = db.get(Servico, id)
    if not s:
        raise HTTPException(404, "Serviço não encontrado")
    s.ativo = False
    db.commit()
    return Response(status_code=204)
