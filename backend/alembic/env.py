from alembic import context
from sqlalchemy import create_engine

from app.config import cfg
from app.db import Base
import app.models  # noqa: F401

with create_engine(cfg.database_url).connect() as con:
    context.configure(connection=con, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
