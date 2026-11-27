"""Regras de negócio do agendamento (as rotas só chamam estas funções)."""
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session, joinedload, selectinload

from ..config import cfg
from ..models import (Agendamento, AgendamentoServico, HistoricoStatus, HorarioFuncionamento,
                      Servico, Usuario, Veiculo)

PASSO = 30  # minutos entre horários oferecidos
TRANSICOES = {"agendado": {"em_andamento", "cancelado"}, "em_andamento": {"concluido"}}
CARGA = (joinedload(Agendamento.cliente), joinedload(Agendamento.veiculo),
         selectinload(Agendamento.itens).joinedload(AgendamentoServico.servico),
         selectinload(Agendamento.historico))


def agora() -> datetime:
    return datetime.now(ZoneInfo(cfg.fuso)).replace(tzinfo=None)


def _min(t: time) -> int:
    return t.hour * 60 + t.minute


def _hora(m: int) -> time:
    return time(m // 60, m % 60)


def _servicos_ativos(db: Session, ids: list[int]) -> list[Servico]:
    ids = list(dict.fromkeys(ids))
    ss = db.scalars(select(Servico).where(Servico.id.in_(ids), Servico.ativo)).all()
    if len(ss) != len(ids):
        raise HTTPException(422, "Serviço inexistente ou inativo")
    return ss


def _ocupados(db: Session, dia: date) -> list[tuple[int, int]]:
    q = select(Agendamento.hora_inicio, Agendamento.hora_fim).where(
        Agendamento.data == dia, Agendamento.status != "cancelado")
    return [(_min(a), _min(b)) for a, b in db.execute(q)]


def _janela(db: Session, dia: date):
    return db.scalar(select(HorarioFuncionamento).where(HorarioFuncionamento.dia_semana == dia.weekday()))


def horarios_livres(db: Session, dia: date, ids: list[int]) -> list[str]:
    """Horários (de 30 em 30 min) em que a duração total dos serviços cabe sem sobrepor outro agendamento."""
    dur = sum(s.duracao_min for s in _servicos_ativos(db, ids))
    h = _janela(db, dia)
    if not h:
        return []
    ocup, lim, livres = _ocupados(db, dia), agora(), []
    ini = _min(h.abertura)
    while ini + dur <= _min(h.fechamento):
        if all(ini + dur <= a or ini >= b for a, b in ocup) and datetime.combine(dia, _hora(ini)) > lim:
            livres.append(_hora(ini).strftime("%H:%M"))
        ini += PASSO
    return livres


def carregar(db: Session, id_: int) -> Agendamento | None:
    return db.scalars(select(Agendamento).where(Agendamento.id == id_).options(*CARGA)
                      .execution_options(populate_existing=True)).first()


def criar(db: Session, cliente: Usuario, d) -> Agendamento:
    """Cria agendamento + itens + histórico em UMA transação.
    O lock por data serializa agendamentos concorrentes: o 2º recebe 409."""
    ss = _servicos_ativos(db, d.servicos)
    v = db.get(Veiculo, d.veiculo_id)
    if not v or v.cliente_id != cliente.id or not v.ativo:
        raise HTTPException(404, "Veículo não encontrado")
    dur = sum(s.duracao_min for s in ss)
    ini = _min(d.hora_inicio)
    fim = ini + dur
    h = _janela(db, d.data)
    if not h:
        raise HTTPException(422, "O lava-car não funciona neste dia")
    ab = _min(h.abertura)
    if ini < ab or fim > _min(h.fechamento) or (ini - ab) % PASSO:
        raise HTTPException(422, "Horário fora do funcionamento ou não oferecido")
    if datetime.combine(d.data, _hora(ini)) <= agora():
        raise HTTPException(422, "Esse horário já passou")
    db.execute(text("SELECT pg_advisory_xact_lock(:k)"), {"k": d.data.toordinal()})
    if any(not (fim <= a or ini >= b) for a, b in _ocupados(db, d.data)):
        raise HTTPException(409, "Esse horário acabou de ser ocupado. Escolha outro horário.")
    a = Agendamento(data=d.data, hora_inicio=_hora(ini), hora_fim=_hora(fim), status="agendado",
                    valor_total=sum(s.preco for s in ss), cliente_id=cliente.id, veiculo_id=v.id)
    a.itens = [AgendamentoServico(servico_id=s.id, preco_unitario=s.preco, duracao_min=s.duracao_min) for s in ss]
    a.historico = [HistoricoStatus(status="agendado")]
    db.add(a)
    db.commit()
    return carregar(db, a.id)


def listar(db: Session, pagina: int, tamanho: int, *, cliente_id=None, data=None, status=None, busca=None):
    conds = []
    if cliente_id:
        conds.append(Agendamento.cliente_id == cliente_id)
    if data:
        conds.append(Agendamento.data == data)
    if status:
        conds.append(Agendamento.status == status)
    if busca:
        b = f"%{busca.strip()}%"
        conds.append(or_(Agendamento.cliente.has(Usuario.nome.ilike(b)),
                         Agendamento.veiculo.has(Veiculo.placa.ilike(b))))
    ordem = (Agendamento.data, Agendamento.hora_inicio)
    ordem = ordem if data else tuple(o.desc() for o in ordem)
    total = db.scalar(select(func.count(Agendamento.id)).where(*conds))
    itens = db.scalars(select(Agendamento).where(*conds).options(*CARGA).order_by(*ordem)
                       .limit(tamanho).offset((pagina - 1) * tamanho)).all()
    return {"itens": itens, "total": total, "pagina": pagina, "tamanho": tamanho}


def _mudar(db: Session, a: Agendamento, novo: str) -> Agendamento:
    a.status = novo
    a.historico.append(HistoricoStatus(status=novo))
    db.commit()
    return carregar(db, a.id)


def cancelar(db: Session, cliente: Usuario, id_: int) -> Agendamento:
    a = db.get(Agendamento, id_, with_for_update=True)
    if not a or a.cliente_id != cliente.id:
        raise HTTPException(404, "Agendamento não encontrado")
    if a.status != "agendado":
        raise HTTPException(409, "Só é possível cancelar agendamentos com status 'agendado'")
    if datetime.combine(a.data, a.hora_inicio) <= agora():
        raise HTTPException(409, "Esse agendamento já passou e não pode ser cancelado")
    return _mudar(db, a, "cancelado")


def mudar_status(db: Session, id_: int, novo: str) -> Agendamento:
    """Fluxo: agendado → em_andamento → concluido (ou agendado → cancelado)."""
    a = db.get(Agendamento, id_, with_for_update=True)
    if not a:
        raise HTTPException(404, "Agendamento não encontrado")
    if novo not in TRANSICOES.get(a.status, ()):
        if a.status == "agendado" and novo == "concluido":
            raise HTTPException(409, "Serviço ainda não iniciado: marque 'em andamento' antes de concluir")
        raise HTTPException(409, f"Transição inválida: {a.status} → {novo}")
    return _mudar(db, a, novo)
