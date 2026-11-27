from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import cfg

engine = create_engine(cfg.database_url, pool_pre_ping=True)
Sessao = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    with Sessao() as s:
        yield s
