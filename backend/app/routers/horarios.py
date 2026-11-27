from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select

from ..db import get_db
from ..deps import exige
from ..models import HorarioFuncionamento as H
from ..schemas import HorarioIn, HorarioOut

router = APIRouter(prefix="/horarios", tags=["Horários de funcionamento"])


@router.get("", response_model=list[HorarioOut], summary="Dias e horários em que o lava-car abre")
def listar(db=Depends(get_db)):
    return db.scalars(select(H).order_by(H.dia_semana)).all()


@router.put("", response_model=list[HorarioOut], dependencies=[Depends(exige("admin"))],
            summary="Admin: substitui a grade (dia ausente = fechado)")
def definir(itens: list[HorarioIn], db=Depends(get_db)):
    if len({i.dia_semana for i in itens}) != len(itens):
        raise HTTPException(422, "Dia da semana repetido")
    db.execute(delete(H))
    db.add_all(H(**i.model_dump()) for i in itens)
    db.commit()
    return listar(db)
