# Lava-Car — Sistema de Agendamentos

Stack: PostgreSQL + Alembic · FastAPI + SQLAlchemy + Pydantic · React (Vite) · Docker Compose.

## Executar
```bash
cp .env.example .env     # ajuste as senhas/segredos
docker compose up --build
```
- Aplicação: http://localhost:5173 · API/Swagger: http://localhost:8000/docs
- O container da API roda as migrations e o seed automaticamente.
- Logins (senhas definidas no `.env`): `admin@lavacar.com` (`SEED_ADMIN_SENHA`), `funcionario@lavacar.com` e `cliente@lavacar.com` (`SEED_DEMO_SENHA`).

## Perfis
| Perfil | Pode |
|---|---|
| Visitante | ver serviços (busca/paginação), criar conta |
| Cliente | agendar (vários serviços), cancelar, histórico, CRUD dos próprios veículos |
| Funcionário | agenda por data/status/busca; agendado → em andamento → concluído |
| Admin | tudo do funcionário + CRUD de serviços, horários de funcionamento, cadastro de funcionários |

## Decisões de modelagem
- **N:N**: `agendamento` ↔ `servico` via `agendamento_servico`, que guarda `preco_unitario` e `duracao_min` do momento (alterar o serviço não muda agendamentos antigos). Substitui o `id_servico` do rascunho (1 serviço por agendamento).
- `historico_status` registra cada mudança de status. `veiculo.ativo` e `servico.ativo` = soft delete.
- Valores em `NUMERIC(10,2)` (float perde precisão em dinheiro). CHECKs, UNIQUEs, FKs com `ON DELETE` e índices estão na migration `0001`.
- **1 box, grade de 30 min**: o horário é bloqueado pela soma das durações. `hora_fim` é gravada para detectar sobreposição.
- **Consistência**: `POST /agendamentos` cria agendamento + itens + histórico numa transação, com `pg_advisory_xact_lock` por data; conflito → `409`. Preço e total vêm do servidor.
- Dia da semana: 0 = segunda … 6 = domingo; dia sem registro = fechado.

## Rotas principais
`POST /auth/registro` · `POST /auth/login` · `GET /servicos` · `POST|PUT|DELETE /servicos` (admin) · `GET|POST|PUT|DELETE /veiculos` (cliente) · `GET|PUT /horarios` · `GET /agendamentos/disponibilidade` · `POST /agendamentos` · `GET /agendamentos/meus` · `PATCH /agendamentos/{id}/cancelar` · `GET /agendamentos` e `PATCH /agendamentos/{id}/status` (equipe) · `GET|POST /usuarios` (admin).
Erros: `{"erro": {"codigo", "mensagem", "detalhes"}}`. Sem token → 401; perfil sem permissão → 403.

## Estrutura
`backend/app/{routers,services,schemas.py,models.py}` (rotas → serviços/regras → ORM) · `backend/alembic` · `frontend/src/{pages,components}`.
