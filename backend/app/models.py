from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Time, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base

agora_db = dict(server_default=func.now())


class Usuario(Base):
    __tablename__ = "usuario"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(160), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(100))
    papel: Mapped[str] = mapped_column(String(15))  # cliente | funcionario | admin
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), **agora_db)


class Servico(Base):
    __tablename__ = "servico"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80), unique=True)
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    duracao_min: Mapped[int] = mapped_column(Integer)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)


class Veiculo(Base):
    __tablename__ = "veiculo"
    id: Mapped[int] = mapped_column(primary_key=True)
    placa: Mapped[str] = mapped_column(String(8))
    modelo: Mapped[str] = mapped_column(String(80))
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuario.id", ondelete="RESTRICT"))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)


class HorarioFuncionamento(Base):
    __tablename__ = "horario_funcionamento"
    id: Mapped[int] = mapped_column(primary_key=True)
    dia_semana: Mapped[int] = mapped_column(Integer, unique=True)  # 0 = segunda ... 6 = domingo
    abertura: Mapped[time] = mapped_column(Time)
    fechamento: Mapped[time] = mapped_column(Time)


class AgendamentoServico(Base):
    """Tabela N:N agendamento x serviço; guarda preço e duração praticados."""
    __tablename__ = "agendamento_servico"
    agendamento_id: Mapped[int] = mapped_column(ForeignKey("agendamento.id", ondelete="CASCADE"), primary_key=True)
    servico_id: Mapped[int] = mapped_column(ForeignKey("servico.id", ondelete="RESTRICT"), primary_key=True)
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    duracao_min: Mapped[int] = mapped_column(Integer)
    servico: Mapped[Servico] = relationship()

    @property
    def nome(self):
        return self.servico.nome


class HistoricoStatus(Base):
    __tablename__ = "historico_status"
    id: Mapped[int] = mapped_column(primary_key=True)
    agendamento_id: Mapped[int] = mapped_column(ForeignKey("agendamento.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(15))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), **agora_db)


class Agendamento(Base):
    __tablename__ = "agendamento"
    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date] = mapped_column(Date)
    hora_inicio: Mapped[time] = mapped_column(Time)
    hora_fim: Mapped[time] = mapped_column(Time)
    status: Mapped[str] = mapped_column(String(15), default="agendado")
    valor_total: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuario.id", ondelete="RESTRICT"))
    veiculo_id: Mapped[int] = mapped_column(ForeignKey("veiculo.id", ondelete="RESTRICT"))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), **agora_db)
    cliente: Mapped[Usuario] = relationship()
    veiculo: Mapped[Veiculo] = relationship()
    itens: Mapped[list[AgendamentoServico]] = relationship(cascade="all, delete-orphan")
    historico: Mapped[list[HistoricoStatus]] = relationship(cascade="all, delete-orphan", order_by=HistoricoStatus.id)

    cliente_nome = property(lambda s: s.cliente.nome)
    placa = property(lambda s: s.veiculo.placa)
    modelo = property(lambda s: s.veiculo.modelo)
