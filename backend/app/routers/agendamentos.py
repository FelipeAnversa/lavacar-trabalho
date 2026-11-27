from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query

from ..db import get_db
from ..deps import exige, usuario_atual
from ..models import Usuario
from ..schemas import AgendamentoIn, AgendamentoOut, DisponibilidadeOut, Pagina, StatusIn
from ..services import agendamento as svc

router = APIRouter(prefix="/agendamentos", tags=["Agendamentos"])
Status = Literal["agendado", "em_andamento", "concluido", "cancelado"]
cliente = Depends(exige("cliente"))
equipe = Depends(exige("funcionario", "admin"))


@router.get("/disponibilidade", response_model=DisponibilidadeOut, dependencies=[Depends(usuario_atual)],
            summary="Horários livres para uma data e um conjunto de serviços")
def disponibilidade(data: date, servicos: list[int] = Query(min_length=1), db=Depends(get_db)):
    return {"data": data, "horarios": svc.horarios_livres(db, data, servicos)}


@router.post("", response_model=AgendamentoOut, status_code=201, summary="Cliente: agendar (409 se horário ocupado)")
def criar(d: AgendamentoIn, u: Usuario = cliente, db=Depends(get_db)):
    return svc.criar(db, u, d)


@router.get("/meus", response_model=Pagina[AgendamentoOut], summary="Cliente: histórico dos próprios agendamentos")
def meus(status: Status | None = None, pagina: int = Query(1, ge=1), tamanho: int = Query(10, ge=1, le=100),
         u: Usuario = cliente, db=Depends(get_db)):
    return svc.listar(db, pagina, tamanho, cliente_id=u.id, status=status)


@router.get("", response_model=Pagina[AgendamentoOut], dependencies=[equipe],
            summary="Funcionário/admin: agenda com filtros por data, status e busca (placa ou cliente)")
def agenda(data: date | None = None, status: Status | None = None, busca: str | None = None,
           pagina: int = Query(1, ge=1), tamanho: int = Query(20, ge=1, le=100), db=Depends(get_db)):
    return svc.listar(db, pagina, tamanho, data=data, status=status, busca=busca)


@router.patch("/{id}/cancelar", response_model=AgendamentoOut, summary="Cliente: cancelar o próprio agendamento")
def cancelar(id: int, u: Usuario = cliente, db=Depends(get_db)):
    return svc.cancelar(db, u, id)


@router.patch("/{id}/status", response_model=AgendamentoOut, dependencies=[equipe],
              summary="Funcionário/admin: agendado → em_andamento → concluido")
def status(id: int, d: StatusIn, db=Depends(get_db)):
    return svc.mudar_status(db, id, d.status)
