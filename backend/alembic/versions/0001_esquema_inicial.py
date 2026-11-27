"""esquema inicial"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

STATUS = "status IN ('agendado','em_andamento','concluido','cancelado')"
ID = lambda: sa.Column("id", sa.Integer, primary_key=True)
CRIADO = lambda: sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)


def fk(col, tabela, apagar):
    return sa.Column(col, sa.Integer, sa.ForeignKey(f"{tabela}.id", ondelete=apagar), nullable=False)


def upgrade():
    op.create_table(
        "usuario", ID(),
        sa.Column("nome", sa.String(120), nullable=False),
        sa.Column("email", sa.String(160), nullable=False),
        sa.Column("senha_hash", sa.String(100), nullable=False),
        sa.Column("papel", sa.String(15), nullable=False),
        CRIADO(),
        sa.UniqueConstraint("email", name="uq_usuario_email"),
        sa.CheckConstraint("papel IN ('cliente','funcionario','admin')", name="ck_usuario_papel"),
    )
    op.create_table(
        "servico", ID(),
        sa.Column("nome", sa.String(80), nullable=False),
        sa.Column("preco", sa.Numeric(10, 2), nullable=False),
        sa.Column("duracao_min", sa.Integer, nullable=False),
        sa.Column("ativo", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("nome", name="uq_servico_nome"),
        sa.CheckConstraint("preco > 0", name="ck_servico_preco"),
        sa.CheckConstraint("duracao_min > 0", name="ck_servico_duracao"),
    )
    op.create_table(
        "veiculo", ID(),
        sa.Column("placa", sa.String(8), nullable=False),
        sa.Column("modelo", sa.String(80), nullable=False),
        fk("cliente_id", "usuario", "RESTRICT"),
        sa.Column("ativo", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("cliente_id", "placa", name="uq_veiculo_cliente_placa"),
    )
    op.create_table(
        "agendamento", ID(),
        sa.Column("data", sa.Date, nullable=False),
        sa.Column("hora_inicio", sa.Time, nullable=False),
        sa.Column("hora_fim", sa.Time, nullable=False),
        sa.Column("status", sa.String(15), nullable=False, server_default="agendado"),
        sa.Column("valor_total", sa.Numeric(10, 2), nullable=False),
        fk("cliente_id", "usuario", "RESTRICT"),
        fk("veiculo_id", "veiculo", "RESTRICT"),
        CRIADO(),
        sa.CheckConstraint(STATUS, name="ck_agendamento_status"),
        sa.CheckConstraint("hora_fim > hora_inicio", name="ck_agendamento_horas"),
        sa.CheckConstraint("valor_total > 0", name="ck_agendamento_valor"),
    )
    op.create_index("ix_agendamento_data_hora", "agendamento", ["data", "hora_inicio"])
    op.create_index("ix_agendamento_cliente_id", "agendamento", ["cliente_id"])
    op.create_index("ix_agendamento_veiculo_id", "agendamento", ["veiculo_id"])
    op.create_index("ix_agendamento_status", "agendamento", ["status"])
    # N:N agendamento x servico (guarda preço e duração praticados)
    op.create_table(
        "agendamento_servico",
        fk("agendamento_id", "agendamento", "CASCADE"),
        fk("servico_id", "servico", "RESTRICT"),
        sa.Column("preco_unitario", sa.Numeric(10, 2), nullable=False),
        sa.Column("duracao_min", sa.Integer, nullable=False),
        sa.PrimaryKeyConstraint("agendamento_id", "servico_id"),
        sa.CheckConstraint("preco_unitario > 0", name="ck_agsrv_preco"),
        sa.CheckConstraint("duracao_min > 0", name="ck_agsrv_duracao"),
    )
    op.create_index("ix_agendamento_servico_servico_id", "agendamento_servico", ["servico_id"])
    op.create_table(
        "historico_status", ID(),
        fk("agendamento_id", "agendamento", "CASCADE"),
        sa.Column("status", sa.String(15), nullable=False),
        CRIADO(),
        sa.CheckConstraint(STATUS, name="ck_historico_status"),
    )
    op.create_index("ix_historico_agendamento_id", "historico_status", ["agendamento_id"])
    op.create_table(
        "horario_funcionamento", ID(),
        sa.Column("dia_semana", sa.Integer, nullable=False),
        sa.Column("abertura", sa.Time, nullable=False),
        sa.Column("fechamento", sa.Time, nullable=False),
        sa.UniqueConstraint("dia_semana", name="uq_horario_dia"),
        sa.CheckConstraint("dia_semana BETWEEN 0 AND 6", name="ck_horario_dia"),
        sa.CheckConstraint("fechamento > abertura", name="ck_horario_periodo"),
    )


def downgrade():
    for t in ("horario_funcionamento", "historico_status", "agendamento_servico",
              "agendamento", "veiculo", "servico", "usuario"):
        op.drop_table(t)
