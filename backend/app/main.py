from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import cfg
from .errors import registrar
from .routers import agendamentos, auth, horarios, servicos, usuarios, veiculos

app = FastAPI(
    title="Lava-Car — API de Agendamentos",
    version="1.0.0",
    description="Perfis: **cliente**, **funcionario**, **admin**. Faça login em `POST /auth/login` e use "
                "o botão *Authorize* com o token. Erros: `{\"erro\": {\"codigo\", \"mensagem\", \"detalhes\"}}`.",
)
app.add_middleware(CORSMiddleware, allow_origins=cfg.cors_origem.split(","), allow_methods=["*"], allow_headers=["*"])
registrar(app)
for r in (auth, servicos, veiculos, horarios, agendamentos, usuarios):
    app.include_router(r.router)
