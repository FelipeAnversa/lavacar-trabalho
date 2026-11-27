"""Carga inicial idempotente: 1 admin, 1 funcionário, 1 cliente, 10 serviços e horários de funcionamento."""
import os
from datetime import time

from sqlalchemy import select

from .db import Sessao
from .models import HorarioFuncionamento, Servico, Usuario, Veiculo
from .security import gerar_hash

SERVICOS = [("Lavagem simples", 35, 30), ("Lavagem completa", 60, 60), ("Polimento", 180, 120), ("Cera", 50, 30),
            ("Higienização interna", 150, 120), ("Lavagem de motor", 70, 45), ("Cristalização de vidros", 90, 60),
            ("Hidratação de couro", 120, 90), ("Lavagem a seco", 45, 30), ("Lavagem de chassi", 55, 45)]


def rodar():
    demo = os.environ["SEED_DEMO_SENHA"]
    usuarios = [("Administrador", os.environ["SEED_ADMIN_EMAIL"], os.environ["SEED_ADMIN_SENHA"], "admin"),
                ("Funcionário Demo", "funcionario@lavacar.com", demo, "funcionario"),
                ("Cliente Demo", "cliente@lavacar.com", demo, "cliente")]
    with Sessao() as db:
        for nome, email, senha, papel in usuarios:
            if not db.scalar(select(Usuario.id).where(Usuario.email == email.lower())):
                db.add(Usuario(nome=nome, email=email.lower(), senha_hash=gerar_hash(senha), papel=papel))
        for nome, preco, dur in SERVICOS:
            if not db.scalar(select(Servico.id).where(Servico.nome == nome)):
                db.add(Servico(nome=nome, preco=preco, duracao_min=dur))
        if not db.scalar(select(HorarioFuncionamento.id)):  # seg-sex 8h-18h, sáb 8h-14h, domingo fechado
            db.add_all(HorarioFuncionamento(dia_semana=d, abertura=time(8), fechamento=time(18 if d < 5 else 14))
                       for d in range(6))
        db.flush()
        cli = db.scalar(select(Usuario).where(Usuario.email == "cliente@lavacar.com"))
        if not db.scalar(select(Veiculo.id).where(Veiculo.cliente_id == cli.id)):
            db.add(Veiculo(placa="ABC1D23", modelo="Gol prata", cliente_id=cli.id))
        db.commit()


if __name__ == "__main__":
    rodar()
