# 💧 Lava-Car — Sistema de Agendamentos

Aplicação web completa (banco de dados, API e interface) para agendamento de serviços em um lava-car, substituindo o controle informal por WhatsApp e caderno.

> **Universidade Comunitária da Região de Chapecó (Unochapecó)**
> Curso de Ciência da Computação · 4º período · Turma BX
> Disciplina: Desenvolvimento Web · Professor: Lucas Antunes da Rocha Volfe
> Trabalho AV5 — Desenvolvimento de Aplicações · Chapecó/SC, 2026

**Integrantes:** Felipe de Melo Anversa · Bruno Rigoni

---

## 📌 Problema

Lava-cars pequenos controlam horários por WhatsApp, ligação ou caderno. Isso gera choque de horários, clientes esperando sem saber se há vaga, esquecimentos e falta de controle sobre os carros atendidos no dia.

**Solução:** uma aplicação web em que o cliente agenda em horários realmente livres, o funcionário acompanha a agenda do dia e o administrador gerencia serviços, preços e horários de funcionamento.

## 🧰 Tecnologias

| Camada | Tecnologia |
|---|---|
| Banco de dados | PostgreSQL 16 + migrations com Alembic |
| API (back-end) | Python 3.12 · FastAPI · SQLAlchemy 2 · Pydantic 2 |
| Autenticação | JWT (PyJWT) · senhas com hash bcrypt |
| Front-end | React 18 (Vite) · React Router |
| Infraestrutura | Docker · Docker Compose · Nginx |

## 🚀 Como executar

**Pré-requisito:** [Docker Desktop](https://www.docker.com/products/docker-desktop) instalado e **aberto** (com o motor em execução).

```bash
# 1. Clonar o repositório
git clone https://github.com/FelipeAnversa/lavacar-trabalho.git
cd lavacar-trabalho

# 2. Criar o arquivo de variáveis de ambiente
cp .env.example .env          # no PowerShell: copy .env.example .env

# 3. Subir banco, API e front-end
docker compose up --build
```

Na primeira execução o Docker baixa as imagens, então pode levar alguns minutos. O container da API roda **as migrations e o seed automaticamente**.

| Serviço | Endereço |
|---|---|
| Aplicação (front-end) | http://localhost:5173 |
| API | http://localhost:8000 |
| Documentação interativa (Swagger) | http://localhost:8000/docs |

**Comandos úteis**

```bash
docker compose down        # para os containers (mantém os dados)
docker compose down -v     # para e apaga o banco (recomeça do zero)
```

### 🔑 Usuários de demonstração

As senhas são definidas no arquivo `.env` (valores do `.env.example` entre parênteses):

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | `admin@lavacar.com` | `SEED_ADMIN_SENHA` (`troque-admin-123`) |
| Funcionário | `funcionario@lavacar.com` | `SEED_DEMO_SENHA` (`troque-demo-123`) |
| Cliente | `cliente@lavacar.com` | `SEED_DEMO_SENHA` (`troque-demo-123`) |

O seed também cria 10 serviços de exemplo e os horários de funcionamento (seg–sex 8h–18h, sábado 8h–14h, domingo fechado).

## ✨ Funcionalidades

| Perfil | O que pode fazer |
|---|---|
| **Visitante** | Ver o catálogo de serviços (com busca e paginação) e criar conta |
| **Cliente** | Agendar um ou mais serviços escolhendo data e horário livre, cancelar agendamentos, consultar o histórico e gerenciar os próprios veículos |
| **Funcionário** | Ver a agenda por data, status e busca (placa ou cliente) e atualizar o atendimento: agendado → em andamento → concluído |
| **Administrador** | Tudo o que o funcionário faz, mais: CRUD de serviços, configuração dos horários de funcionamento e cadastro de funcionários |

### Regras de negócio

- Só são oferecidos horários em que a **duração total dos serviços cabe** sem sobrepor outro agendamento e dentro do expediente (grade de 30 minutos, 1 box de atendimento).
- Dois clientes **não conseguem agendar o mesmo horário**: a criação usa transação com `pg_advisory_xact_lock` por data. Quem chegar depois recebe `409`.
- O cancelamento só é permitido enquanto o agendamento está como "agendado" e ainda não passou; ao cancelar, o horário é liberado.
- Não é possível concluir um serviço que não foi iniciado.
- Preço e total são calculados **no servidor**, e o valor praticado fica gravado no agendamento (alterar o serviço depois não muda agendamentos antigos).
- Toda mudança de status é registrada no histórico.

## 🗄️ Modelagem do banco

```mermaid
erDiagram
    USUARIO ||--o{ VEICULO : possui
    USUARIO ||--o{ AGENDAMENTO : faz
    VEICULO ||--o{ AGENDAMENTO : "é atendido em"
    AGENDAMENTO ||--|{ AGENDAMENTO_SERVICO : contém
    SERVICO ||--o{ AGENDAMENTO_SERVICO : "é escolhido em"
    AGENDAMENTO ||--o{ HISTORICO_STATUS : registra
    HORARIO_FUNCIONAMENTO {
        int dia_semana
        time abertura
        time fechamento
    }
```

`horario_funcionamento` não se relaciona diretamente com as demais tabelas: é consultada para definir quais horários podem ser oferecidos.

**Decisões de modelagem**

- **Relação N:N** entre agendamento e serviço (`agendamento_servico`), substituindo o `id_servico` do rascunho inicial (um serviço por agendamento). A tabela guarda `preco_unitario` e `duracao_min` do momento do agendamento.
- `historico_status` registra cada mudança de status.
- `veiculo.ativo` e `servico.ativo` implementam *soft delete*.
- Valores monetários em `NUMERIC(10,2)` (ponto flutuante perde precisão em dinheiro).
- CHECKs, UNIQUEs, chaves estrangeiras com `ON DELETE` e índices estão na migration `0001`.
- Dia da semana: `0` = segunda … `6` = domingo; dia sem registro = fechado.

## 🔌 API REST

A documentação completa e testável está em **http://localhost:8000/docs**. Para testar rotas protegidas: faça login em `POST /auth/login` e use o botão *Authorize* com o token.

| Recurso | Rotas | Acesso |
|---|---|---|
| Autenticação | `POST /auth/registro` · `POST /auth/login` | Público |
| Serviços | `GET /servicos` · `GET /servicos/{id}` | Público |
| | `GET /servicos/todos` · `POST` · `PUT /{id}` · `DELETE /{id}` | Admin |
| Veículos | `GET` · `POST` · `PUT /{id}` · `DELETE /{id}` em `/veiculos` | Cliente |
| Horários | `GET /horarios` | Público |
| | `PUT /horarios` | Admin |
| Disponibilidade | `GET /agendamentos/disponibilidade` | Logado |
| Agendamentos | `POST /agendamentos` · `GET /agendamentos/meus` · `PATCH /agendamentos/{id}/cancelar` | Cliente |
| | `GET /agendamentos` · `PATCH /agendamentos/{id}/status` | Funcionário/Admin |
| Usuários | `GET /usuarios` · `POST /usuarios` (cadastra funcionário) | Admin |

**Códigos HTTP:** `200` / `201` / `204` sucesso · `401` sem token ou token inválido · `403` perfil sem permissão · `404` não encontrado · `409` conflito (horário ocupado, transição inválida, duplicidade) · `422` dados inválidos.

**Formato padronizado de erro:**

```json
{ "erro": { "codigo": 409, "mensagem": "Esse horário acabou de ser ocupado. Escolha outro horário.", "detalhes": [] } }
```

## 📁 Estrutura do projeto

```
lavacar-trabalho/
├── docker-compose.yml        # db + api + web
├── .env.example              # modelo das variáveis de ambiente
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/              # migrations do banco
│   └── app/
│       ├── main.py           # aplicação FastAPI
│       ├── routers/          # rotas HTTP (auth, serviços, veículos, ...)
│       ├── services/         # regras de negócio do agendamento
│       ├── models.py         # modelos SQLAlchemy (ORM)
│       ├── schemas.py        # validação de entrada e saída (Pydantic)
│       ├── security.py       # hash de senha e JWT
│       ├── deps.py           # autenticação e controle de perfil
│       └── seed.py           # carga inicial de dados
└── frontend/
    ├── Dockerfile            # build do Vite + Nginx
    └── src/
        ├── pages/            # telas (agendar, agenda, admin, ...)
        ├── components/       # componentes reutilizáveis
        ├── api.js            # cliente HTTP
        └── auth.jsx          # contexto de autenticação
```

O fluxo no back-end segue **rotas → serviços (regras) → ORM**: as rotas só validam e delegam, e a lógica de agendamento fica isolada em `services/`.

## ⚙️ Variáveis de ambiente

Definidas no `.env` (copie de `.env.example` e troque os valores):

| Variável | Descrição |
|---|---|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | Credenciais e nome do banco |
| `JWT_SEGREDO` | Segredo de assinatura do token (use um valor longo e aleatório) |
| `JWT_EXPIRA_MIN` | Validade do token em minutos |
| `FUSO` | Fuso horário usado nas regras de horário (`America/Sao_Paulo`) |
| `CORS_ORIGEM` | Origem permitida do front-end |
| `VITE_API_URL` | URL da API vista pelo navegador |
| `SEED_ADMIN_EMAIL` / `SEED_ADMIN_SENHA` | Administrador criado pelo seed |
| `SEED_DEMO_SENHA` | Senha dos usuários de demonstração |

> O arquivo `.env` real não é versionado (está no `.gitignore`).

## 🚫 Fora do escopo

Pagamento online, notificações por WhatsApp/e-mail/SMS, aplicativo mobile nativo (a interface é apenas web) e emissão de nota fiscal ou controle financeiro.
