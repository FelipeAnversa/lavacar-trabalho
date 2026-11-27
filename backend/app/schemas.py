import re
from datetime import date, datetime, time
from decimal import Decimal
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator, model_validator

T = TypeVar("T")
Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
Placa = re.compile(r"^[A-Z]{3}[0-9][A-Z0-9][0-9]{2}$")  # antiga (ABC1234) e Mercosul (ABC1D23)


def exemplo(**kw):
    return ConfigDict(json_schema_extra={"examples": [kw]})


class Saida(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Pagina(BaseModel, Generic[T]):
    itens: list[T]
    total: int
    pagina: int
    tamanho: int


# ---------- usuários ----------
class RegistroIn(BaseModel):
    model_config = exemplo(nome="Maria Silva", email="maria@email.com", senha="senha123")
    nome: Nome
    email: EmailStr
    senha: str = Field(min_length=6, max_length=72)  # limite do bcrypt


class LoginIn(BaseModel):
    model_config = exemplo(email="cliente@lavacar.com", senha="sua-senha")
    email: EmailStr
    senha: str = Field(max_length=72)


class UsuarioOut(Saida):
    id: int
    nome: str
    email: str
    papel: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioOut


# ---------- serviços ----------
class ServicoIn(BaseModel):
    model_config = exemplo(nome="Lavagem completa", preco="60.00", duracao_min=60, ativo=True)
    nome: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)]
    preco: Decimal = Field(gt=0, max_digits=8, decimal_places=2)
    duracao_min: int = Field(gt=0, le=480)
    ativo: bool = True


class ServicoOut(Saida):
    id: int
    nome: str
    preco: Decimal
    duracao_min: int
    ativo: bool


# ---------- veículos ----------
class VeiculoIn(BaseModel):
    model_config = exemplo(placa="ABC1D23", modelo="Gol prata")
    placa: str = Field(min_length=7, max_length=8)
    modelo: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)]

    @field_validator("placa")
    @classmethod
    def _placa(cls, v):
        v = v.upper().replace("-", "").strip()
        if not Placa.match(v):
            raise ValueError("Placa inválida (ex.: ABC1D23)")
        return v


class VeiculoOut(Saida):
    id: int
    placa: str
    modelo: str
    ativo: bool


# ---------- horários ----------
class HorarioIn(BaseModel):
    model_config = exemplo(dia_semana=0, abertura="08:00", fechamento="18:00")
    dia_semana: int = Field(ge=0, le=6, description="0 = segunda ... 6 = domingo")
    abertura: time
    fechamento: time

    @model_validator(mode="after")
    def _ordem(self):
        if self.fechamento <= self.abertura:
            raise ValueError("Fechamento deve ser depois da abertura")
        return self


class HorarioOut(HorarioIn, Saida):
    pass


# ---------- agendamentos ----------
class AgendamentoIn(BaseModel):
    model_config = exemplo(data="2030-01-15", hora_inicio="09:00", veiculo_id=1, servicos=[1, 4])
    data: date
    hora_inicio: time
    veiculo_id: int
    servicos: list[int] = Field(min_length=1)


class StatusIn(BaseModel):
    model_config = exemplo(status="em_andamento")
    status: Literal["em_andamento", "concluido", "cancelado"]


class ItemOut(Saida):
    servico_id: int
    nome: str
    preco_unitario: Decimal
    duracao_min: int


class HistoricoOut(Saida):
    status: str
    criado_em: datetime


class AgendamentoOut(Saida):
    id: int
    data: date
    hora_inicio: time
    hora_fim: time
    status: str
    valor_total: Decimal
    cliente_nome: str
    placa: str
    modelo: str
    itens: list[ItemOut]
    historico: list[HistoricoOut]


class DisponibilidadeOut(BaseModel):
    data: date
    horarios: list[str]
