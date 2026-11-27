from pydantic_settings import BaseSettings


class Config(BaseSettings):
    database_url: str
    jwt_segredo: str
    jwt_expira_min: int = 120
    cors_origem: str = "http://localhost:5173"  # várias origens separadas por vírgula
    fuso: str = "America/Sao_Paulo"


cfg = Config()
