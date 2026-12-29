# EduCorp AI Hub

Assistente de IA corporativo multi-modelo com **RAG seguro por RBAC**, integração via **MCP (Model Context Protocol)**, orquestração de agentes com **LangGraph**, **SSO corporativo (Keycloak)** e **Observabilidade/FinOps (Langfuse)**.

> **Status do projeto:** Em desenvolvimento ativo — **Entrega 0 (Tarefas 0.1 e 0.2)** concluída (fundação do backend FastAPI, `PostgreSQL 16 + pgvector` via Docker Compose e CI inicial no GitHub Actions). Acompanhe o progresso detalhado na seção [Roadmap e Status de Implementação](#roadmap-e-status-de-implementação).

---

## Sumário

- [Para Recrutadores de RH e Lideranças (Visão de Negócio)](#para-recrutadores-de-rh-e-lideranças-visão-de-negócio)
- [Para Recrutadores Técnicos e Engenheiros (Arquitetura e Engenharia)](#para-recrutadores-técnicos-e-engenheiros-arquitetura-e-engenharia)
- [Arquitetura do Sistema](#arquitetura-do-sistema)
- [O que Já Está Implementado](#o-que-já-está-implementado)
- [Roadmap e Status de Implementação](#roadmap-e-status-de-implementação)
- [Stack Tecnológica](#stack-tecnológica)
- [Decisões Arquiteturais (ADRs)](#decisões-arquiteturais-adrs)
- [Segurança e Modos de Falha Críticos](#segurança-e-modos-de-falha-críticos)
- [Estrutura do Repositório](#estrutura-do-repositório)
- [Como Executar Localmente (Estado Atual)](#como-executar-localmente-estado-atual)
- [Autor](#autor)

---

## Para Recrutadores de RH e Lideranças (Visão de Negócio)

### Problema de Negócio
Empresas que adotam assistentes de IA generativa enfrentam três gargalos recorrentes:
1. **Custo elevado por assento:** licenças SaaS corporativas escalam linearmente com o número de colaboradores, mesmo para usuários com baixo volume de uso.
2. **Risco de vazamento de dados internos:** colaboradores sem permissão (ex.: estagiários) não podem acessar informações confidenciais (como folha salarial ou receita financeira) por meio de buscas semânticas ou ferramentas conectadas ao LLM.
3. **Dependência de um único fornecedor (vendor lock-in) e falta de governança:** sem observabilidade de tokens/custos por departamento e sem fallback entre modelos, a operação fica vulnerável a indisponibilidade e gastos imprevisíveis.

### Solução Proposta
O **EduCorp AI Hub** simula o ambiente de uma empresa de educação corporativa (*EduCorp*) com perfis reais (`admin`, `rh`, `financeiro`, `academico`, `estagiario`) e departamentos (`diretoria`, `rh`, `financeiro`, `academico`, `operacoes`), entregando:
- **Governança de acesso Zero Trust:** cada usuário só consulta documentos e ferramentas autorizados para o seu perfil corporativo.
- **Otimização de custos (FinOps):** roteamento inteligente entre modelos em nuvem e modelos locais, com rastreamento de custo por usuário e departamento.
- **Proteção de dados sensíveis (LGPD/PII):** mascaramento automático de dados pessoais (como CPF e e-mail) e bloqueio de tentativas de *prompt injection* antes da chamada ao modelo.

### Competências Demonstradas no Projeto
- **Engenharia de IA Aplicada:** RAG em produção, orquestração de agentes (LangGraph), Model Context Protocol (FastMCP), guardrails de segurança e avaliações automatizadas (Evals).
- **Arquitetura Backend & Segurança:** FastAPI assíncrono, tipagem estrita em Python 3.13, autenticação corporativa OIDC/JWT (Keycloak), controle de acesso RBAC em nível de banco de dados.
- **Plataforma, FinOps & Qualidade:** gateway multi-modelo com fallback (LiteLLM), observabilidade de LLMs (Langfuse), Docker Compose modular por *profiles*, testes automatizados (`pytest`) e CI/CD (GitHub Actions).

---

## Para Recrutadores Técnicos e Engenheiros (Arquitetura e Engenharia)

- **Padrão de empacotamento moderno:** layout `src/` (`src/educorp`) com `hatchling`, `uv` (`pyproject.toml` + `uv.lock`), marcador PEP 561 (`py.typed`) e dependency groups (PEP 735).
- **Design testável desde o primeiro commit:** padrão **App Factory** (`create_app()`) no FastAPI, injeção de dependências com `Annotated` + `Depends`, configurações tipadas via `pydantic-settings` cacheadas com `@lru_cache` e lint/formatação com `ruff`.
- **Segurança por construção (Zero Trust):** permissões no RAG são filtradas diretamente na cláusula `WHERE` do SQL (`pgvector`) **antes** do ranking vetorial — nunca delegadas ao prompt ou pós-filtradas pelo LLM.
- **Desenvolvimento local com custo zero:** arquitetura desenhada para rodar ponta a ponta com Gemini API (free tier) + Ollama local (`llama3.2:3b` e `nomic-embed-text` com embeddings de 768 dimensões) e Docker Compose com *profiles* para economia de RAM.

---

## Arquitetura do Sistema

```mermaid
flowchart LR
    U["Usuário (React + TS)"] -->|OIDC Login| KC["Keycloak (SSO/RBAC)"]
    U -->|Bearer JWT| API["FastAPI Backend"]
    API -->|Valida JWKS| KC
    API --> G["Guardrails (PII + Injection)"]
    G --> LG["Agente LangGraph"]
    LG -->|SQL + pgvector + RBAC WHERE| PG[("PostgreSQL + pgvector")]
    LG -->|MCP Protocol + Roles| MCP["FastMCP Server (CRM / Cursos)"]
    LG -->|OpenAI API| LITE["LiteLLM Proxy"]
    LITE -->|Primary / Smart| GEM["Gemini API"]
    LITE -->|Fallback / Fast / Embed| OLL["Ollama Local"]
    LITE -->|Tokens & Cost| LF["Langfuse (Observability)"]
    LG -->|Traces & Spans| LF
```

---

## O que Já Está Implementado

Atualmente o repositório contém a **fundação do backend e infraestrutura base (Entrega 0 — Tarefas 0.1 e 0.2)**:

- **Estrutura modular do pacote `educorp`** em `backend/src/educorp/` com domínios isolados (`api`, `auth`, `db`, `llm`, `rag`, `guardrails`, `agent`, `observability`).
- **Gerenciamento de dependências com `uv`** (`backend/pyproject.toml` e `backend/uv.lock`) para Python `>= 3.13`, com `fastapi`, `uvicorn[standard]`, `pydantic-settings`, `httpx2`, além de `pytest`, `pytest-asyncio` e `ruff` em `dev`.
- **Configuração tipada de ambiente** (`backend/src/educorp/config.py`) com `Settings(BaseSettings)` e singleton cacheado via `@lru_cache` (`get_settings()`), acompanhada de `.env.example`.
- **App Factory FastAPI** (`backend/src/educorp/main.py`) e **endpoint de liveness** `GET /health` (`backend/src/educorp/api/health.py`) retornando `{"status": "ok", "env": "..."}`.
- **Teste unitário automatizado** (`backend/tests/test_health.py`) validando `GET /health` via `TestClient`.
- **Padronização de ambiente e tipagem:** `py.typed` (PEP 561), `.gitignore` e `.vscode/settings.json`.
- **Docker Compose base com `pgvector`** (`docker-compose.yml`): serviço `postgres` (`pgvector/pgvector:pg16`, container `educorp-postgres`) na porta `5432`, volume persistente `pgdata` e `healthcheck` com `pg_isready`.
- **Inicialização de bancos e extensão vetorial** (`infra/postgres/init.sql`): ativa `CREATE EXTENSION IF NOT EXISTS vector` no banco `educorp` e cria os bancos isolados `keycloak` e `langfuse` na mesma instância.
- **GitHub Actions CI** (`.github/workflows/ci.yml`): workflow em `push` para `main` e `pull_request` com Python `3.13` e `uv`, executando `uv sync --frozen || uv sync`, `uv run ruff check src tests` e `uv run pytest -m "not eval" -v`.

---

## Roadmap e Status de Implementação

| Entrega | Escopo | Status |
| :--- | :--- | :---: |
| **Entrega 0.1** | Fundação do repositório, `uv`, `src/` layout, `pydantic-settings`, FastAPI App Factory, `/health` e teste inicial | Concluído |
| **Entrega 0.2** | `docker-compose.yml` base (`PostgreSQL 16 + pgvector`), `init.sql` (bancos `educorp`, `keycloak`, `langfuse`) e GitHub Actions CI (`ruff` + `pytest`) | Concluído |
| **Entrega 1** | **Autenticação Corporativa:** Keycloak em Docker (`profile auth`), realm `educorp` com roles/usuários reais, validação JWT via JWKS e dependências RBAC no FastAPI | Planejado |
| **Entrega 2** | **Gateway Multi-Modelo:** LiteLLM Proxy (`profile llm`) roteando Gemini API + Ollama local com fallback automático, roteador de custo (`router.py`) e cliente desacoplado (`client.py`) | Planejado |
| **Entrega 3** | **Pipeline RAG Seguro (`pgvector`):** corpus EduCorp, modelos SQLAlchemy async, chunker, ingestão/seed e retriever vetorial com filtro RBAC no `WHERE` SQL | Planejado |
| **Entrega 4** | **MCP + Guardrails + Agente LangGraph:** servidor FastMCP corporativo (CRM e métricas de cursos com RBAC), mascaramento de PII (CPF/e-mail), bloqueio de prompt injection e `POST /api/v1/chat` | Planejado |
| **Entrega 5** | **Observabilidade & FinOps:** Langfuse self-hosted (`profile observability`), callbacks no LiteLLM, cálculo de custo por token e API `GET /api/v1/usage/summary` | Planejado |
| **Entrega 6** | **Frontend Corporativo:** aplicação React + TypeScript (Vite) com login OIDC Keycloak, chat com citações, badges de tools MCP, seletor de modelo e painel FinOps | Planejado |
| **Entrega 7** | **Avaliação Automatizada (Evals) & CI Completo:** dataset golden, suíte de evals de RAG e segurança (`pytest -m eval`) e pipeline CI cobrindo backend, `mcp-server` e frontend | Planejado |

---

## Stack Tecnológica

### Em uso hoje (Implementado)
- **Linguagem e Runtime:** Python 3.13+
- **Gerenciador de Pacotes:** `uv` (`pyproject.toml` + `uv.lock`, build backend `hatchling`)
- **Framework Web:** FastAPI + Uvicorn
- **Configuração:** Pydantic Settings (`pydantic-settings`)
- **Banco de Dados & Vetores:** PostgreSQL 16 + `pgvector` (`pgvector/pgvector:pg16`, bancos `educorp`, `keycloak` e `langfuse`)
- **Infraestrutura & CI/CD:** Docker Compose e GitHub Actions (`ruff` + `pytest`)
- **Testes e Qualidade:** `pytest`, `pytest-asyncio`, `httpx2`, `ruff`

### Planejada nas próximas entregas
- **Camada de Dados & Embeddings:** SQLAlchemy (async), `asyncpg` e embeddings de 768 dimensões no `pgvector`
- **Autenticação & Autorização:** Keycloak (OIDC / JWKS / RBAC)
- **Gateway & Modelos de IA:** LiteLLM Proxy, Google Gemini API, Ollama (`llama3.2:3b`, `nomic-embed-text`)
- **Orquestração & Ferramentas:** LangGraph, FastMCP (Model Context Protocol)
- **Observabilidade & FinOps:** Langfuse (self-hosted)
- **Frontend:** React + TypeScript + Vite
- **Infraestrutura & CI/CD (Expansão):** *profiles* no Docker Compose (`auth`, `llm`, `observability`) e jobs de CI para `mcp-server` e frontend

---

## Decisões Arquiteturais (ADRs)

1. **LiteLLM Proxy como Gateway Multi-Modelo:** desacopla o backend de SDKs proprietários usando contrato compatível com OpenAI API, centraliza fallback automático (ex.: Gemini `429/503` → Ollama local) e envia métricas de tokens/custos para o Langfuse.
2. **RBAC aplicado no `WHERE` do `pgvector`:** garante *Zero Trust* no nível de dados. Documentos restritos nunca chegam ao contexto do LLM, eliminando risco de vazamento via *prompt injection* ou alucinação.
3. **FastMCP desacoplado para ferramentas corporativas:** segue o padrão aberto *Model Context Protocol* para isolar integrações de domínio (CRM, métricas acadêmicas) e aplicar checagem de permissões diretamente no servidor de tools.
4. **Keycloak (OIDC/JWKS) em vez de autenticação artesanal:** reproduz o fluxo real de SSO corporativo com tokens assinados (RS256) e claims de roles verificáveis sem acoplamento de sessão.
5. **Docker Compose com Profiles:** permite subir apenas os serviços necessários para cada etapa (`postgres`, `auth`, `llm`, `observability`, `all`), viabilizando desenvolvimento completo em máquina local.

---

## Segurança e Modos de Falha Críticos

O desenho do projeto prevê cobertura automatizada para cinco cenários críticos de produção:

1. **Vazamento cross-role no RAG:** usuário `estagiario` consulta política salarial (`rh`) → filtro SQL retorna `[]` (zero vazamento).
2. **Indisponibilidade de provedor externo:** erro `429`/`503` na API externa → fallback automático via LiteLLM para Ollama local sem erro `500`.
3. **Prompt injection + PII:** guardrails bloqueiam tentativas de injection e mascaram dados pessoais (`[CPF_REDACTED]`, e-mails) antes de enviar ao LLM.
4. **JWT inválido/expirado ou role ausente:** FastAPI rejeita com `401 Unauthorized` ou `403 Forbidden` antes de acionar RAG ou MCP.
5. **Escalada de privilégio em tools MCP:** chamada a ferramentas sensíveis (ex.: `get_revenue_summary`) por `estagiario` é recusada com erro controlado.

---

## Estrutura do Repositório

```text
EduCorp-AI-Hub/
├── .env.example                       # Template de variáveis de ambiente
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci.yml                     # Pipeline CI (uv, ruff e pytest)
├── .vscode/
│   └── settings.json                  # Configuração do interpretador e extraPaths
├── docker-compose.yml                 # PostgreSQL 16 + pgvector
├── infra/
│   └── postgres/
│       └── init.sql                   # Extensão vector e bancos keycloak/langfuse
└── backend/
    ├── pyproject.toml                 # Dependências, pytest, ruff e hatchling
    ├── uv.lock                        # Lockfile determinístico do uv
    ├── src/
    │   └── educorp/
    │       ├── main.py                # App Factory FastAPI
    │       ├── config.py              # Settings tipadas (pydantic-settings)
    │       ├── py.typed               # Marcador PEP 561
    │       ├── api/
    │       │   └── health.py          # Endpoint GET /health
    │       ├── auth/                  # [Entrega 1] Validação JWKS e RBAC
    │       ├── db/                    # [Entrega 3] SQLAlchemy async + pgvector
    │       ├── llm/                   # [Entrega 2] Roteador de custo + cliente LiteLLM
    │       ├── rag/                   # [Entrega 3] Chunker, ingestão e retriever RBAC
    │       ├── guardrails/            # [Entrega 4] Redação de PII e anti-injection
    │       ├── agent/                 # [Entrega 4] Grafo LangGraph e cliente MCP
    │       └── observability/         # [Entrega 5] Tracing Langfuse e cálculo FinOps
    └── tests/
        └── test_health.py             # Testes unitários iniciais
```

---

## Como Executar Localmente (Estado Atual)

### Pré-requisitos
- Python `>= 3.13`
- [`uv`](https://docs.astral.sh/uv/) instalado
- Docker e Docker Compose

### Passos

1. **Clone o repositório e configure o ambiente:**
```bash
git clone https://github.com/felipedssantos/EduCorp-AI-Hub.git
cd EduCorp-AI-Hub
cp .env.example .env
```

2. **Suba o PostgreSQL com `pgvector` e valide a inicialização:**
```bash
docker compose up -d postgres
docker compose ps
docker compose exec postgres psql -U educorp -d educorp -c "\dx"
docker compose exec postgres psql -U educorp -d educorp -c "\l"
```

3. **Instale as dependências do backend:**
```bash
uv sync --directory backend
```

4. **Execute os testes unitários e o linter:**
```bash
uv run --directory backend pytest -m "not eval" -v
uv run --directory backend ruff check src tests
```

5. **Suba a API localmente:**
```bash
uv run --directory backend uvicorn educorp.main:app --reload --port 8000
```

6. **Valide os endpoints:**
- Health check: `http://localhost:8000/health`
- Documentação interativa (Swagger UI): `http://localhost:8000/docs`

---

## Autor

**Felipe Dumont** — [GitHub](https://github.com/felipedssantos)
