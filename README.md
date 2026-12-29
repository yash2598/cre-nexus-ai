# CRE Nexus AI

**Conversational analytics for Commercial Real Estate (CRE) portfolios — work in progress.**

CRE Nexus AI is being developed as a natural-language analytics platform for commercial real estate data. The intended experience is to let an analyst ask questions about properties, leases, occupancy, rent, and market transactions, then receive a grounded answer with the underlying SQL and an appropriate table or visualization.

> **Current implementation status:** The repository currently contains the initial backend foundation: domain definitions, SQLAlchemy data models, PostgreSQL configuration, separate admin/read-only database connections, OpenAI provider configuration, sample portfolio seed data, an initial pgvector knowledge-indexing script, and a FastAPI health endpoint. The Text-to-SQL agent, SQL validation/execution pipeline, API query endpoints, and Angular application are **not implemented yet**. A few integration mismatches must also be resolved before the setup scripts can run end to end.

---

## 1. Project goals

The target product is an AI data analyst for CRE teams. It should eventually:

- Answer natural-language questions about a CRE portfolio using the application's PostgreSQL data.
- Generate SQL grounded in the actual database schema and relevant example queries.
- Validate generated SQL before execution and execute it through a strictly read-only database role.
- Recover from eligible SQL-generation or execution errors through a bounded correction loop.
- Return a concise explanation with tabular results and, when useful, a chart specification.
- Stream progress/results to the client and retain conversation state for follow-up questions.

These are **product goals**, not a claim that the full workflow already exists in the current codebase.

## 2. Current implementation: what is already in the repository

| Area | Implemented in this snapshot | Current status |
|---|---|---|
| Project structure | Backend package folders for `agent`, `application`, `domain`, `infrastructure`, and HTTP interfaces | The `agent` and `application` folders are currently empty apart from package initializers |
| CRE domain vocabulary | Enums for asset types, building classes, ESG certifications, lease types/statuses, query intents, chart types, pipeline steps/statuses, and forbidden SQL keywords | Definitions exist; not yet connected to an agent workflow |
| Domain exceptions | Base CRE exception plus security, SQL execution, and retry exceptions | Definitions exist; no pipeline currently raises them |
| PostgreSQL setup | PostgreSQL 16 image with pgvector; initialization enables `vector`, `pg_trgm`, and `uuid-ossp` extensions | Compose and initialization SQL are present; end-to-end setup still needs validation |
| Database access | Separate SQLAlchemy async engines/session factories for admin work and read-only query execution | Connection configuration exists; no application query service uses the read-only pool yet |
| CRE data model | `properties`, `leases`, and `market_transactions` SQLAlchemy models | Models are defined in `apps/api/src/infrastructure/db/model.py` |
| RAG support models | `golden_sql_examples` and `entity_value_index` models with HNSW vector indexes | Models are defined; retrieval/search logic is not implemented |
| Sample dataset | Seed script defines 6 properties, 5 leases, and 5 market transactions | Script exists but currently has a model mismatch described below |
| Knowledge indexing | Three starter golden SQL examples and code intended to embed them plus canonical tenant/brokerage/city values | Script exists but currently has import and schema mismatches described below |
| LLM integration foundation | Cached ChatOpenAI clients for SQL and fast tasks, plus OpenAI embeddings | Provider functions exist; no agent calls them yet |
| API foundation | FastAPI app, CORS configuration, lifespan cleanup, and `GET /api/v1/health` | Health endpoint only; no analytics/query endpoint exists |
| Container setup | Python 3.12 Dockerfile and Docker Compose services for PostgreSQL and API | Compose currently points to a Dockerfile path that does not exist at the configured location |
| Frontend | Compose contains a placeholder `web` service profile | No `apps/web` application is included in this snapshot |

### Existing API endpoint

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Opens a connection through the read-only database engine and returns a basic health response |

The API does **not** currently expose a Text-to-SQL, chat, results, chart, or streaming endpoint.

## 3. Current repository structure

```text
cre-nexus-ai-main/
├── .env.example
├── .gitignore
├── docker-compose.yaml
├── apps/
│   ├── Dockerfile
│   └── api/
│       ├── pyproject.toml
│       ├── scripts/
│       │   ├── index_rag_knowledge.py
│       │   └── seed_cre_portfolio.py
│       └── src/
│           ├── agent/                 # Placeholder; agent not implemented
│           ├── application/           # Placeholder; use cases not implemented
│           ├── domain/
│           │   ├── enums/
│           │   └── exception.py
│           ├── infrastructure/
│           │   ├── config.py
│           │   ├── db/
│           │   │   ├── model.py
│           │   │   └── session.py
│           │   └── llm/
│           │       └── provider.py
│           └── interfaces/
│               └── http/
│                   └── main.py
└── infra/
    └── postgres/
        └── 01_init.sql
```

## 4. Technology choices in the current code

- **Python 3.12** — backend runtime.
- **FastAPI + Uvicorn** — HTTP API foundation.
- **PostgreSQL 16 + pgvector** — relational portfolio data and planned semantic retrieval.
- **SQLAlchemy async + asyncpg** — ORM models and asynchronous database sessions.
- **OpenAI Chat Completions/Responses integration through `langchain-openai`** — configured LLM clients.
- **OpenAI `text-embedding-3-small`** — configured embedding provider; the configured dimension is 1536.
- **LangGraph and PostgreSQL checkpoint package** — dependencies are declared for the planned workflow/state layer; checkpoint integration is not present yet.
- **SQLGlot** — dependency is declared for the planned SQL parsing/validation layer; validation code is not present yet.
- **SSE-Starlette** — dependency is declared for planned streaming; no streaming endpoint is present yet.
- **Docker Compose** — local infrastructure orchestration.
- **Angular** — indicated as the intended frontend origin (`http://localhost:4200`), but the frontend itself is not in this archive.

## 5. Intended end-to-end workflow

The following is the target design to implement. It is **not yet wired into the application**.

```text
User question
     │
     ▼
Intent and scope routing
     │
     ▼
Schema + business-context grounding
     │       ├── Relevant schema / column definitions
     │       ├── Similar approved (golden) SQL examples
     │       └── Canonical entity-value matches
     ▼
SQL generation
     │
     ▼
SQL security and policy validation
     │       ├── SELECT-only policy
     │       ├── Single statement and allowed-table checks
     │       ├── Reject DDL/DML and unsafe constructs
     │       └── Apply row limits and execution constraints
     ▼
Read-only PostgreSQL execution
     │
     ├── On an eligible error: bounded repair and re-validation
     │
     ▼
Result interpretation + chart specification
     │
     ▼
Answer, SQL, data table, and optional visualization
     │
     ▼
Stream response and preserve conversation state
```

A critical design rule is that LLM-generated SQL must never run with the database administrator's credentials. The current repository already establishes separate admin and read-only database URLs and initializes a restricted PostgreSQL role. The application-level SQL validation and execution service still needs to be built around that foundation.

## 6. Known blockers to fix before the first complete run

These are concrete inconsistencies found by reviewing the files in this repository snapshot.

### 6.1 Lease model and seed data do not match

The seed script creates `Lease` objects with a `tenant_industry` field, and the knowledge-indexing script also queries `Lease.tenant_industry`. However, the `Lease` SQLAlchemy model in `src/infrastructure/db/model.py` does not define that field.

**Next action:** Decide the intended type/constraints for `tenant_industry`, add it consistently to the ORM model, and ensure the database schema and seed data use the same definition.

### 6.2 Knowledge-indexing import path is incorrect

`index_rag_knowledge.py` imports from `src.infrastructure.db.models`, but the model file included in this repository is named `model.py` (singular).

**Next action:** Update the import to match the actual module, or deliberately introduce a `models.py` module and keep all imports consistent. Also resolve the `tenant_industry` mismatch before running the indexer.

### 6.3 API Dockerfile path does not match Docker Compose

The API service uses build context `./apps/api` and specifies `dockerfile: Dockerfile`. The Dockerfile currently exists at `apps/Dockerfile`, not `apps/api/Dockerfile`.

**Next action:** Put the Dockerfile at the expected API build-context path or update the Compose build configuration so that it points to the actual file without breaking its `COPY` paths.

### 6.4 Frontend service points to a missing directory

The `web` Compose service references `./apps/web`, but this folder is not present in the archive.

**Next action:** Keep the frontend service disabled/removed until the Angular app exists, or create the Angular application and its Dockerfile before enabling the `fullstack` profile.

### 6.5 Read-only credentials are duplicated

`.env.example` contains `POSTGRES_RO_USER` and `POSTGRES_RO_PASSWORD`, while `infra/postgres/01_init.sql` creates the role with hard-coded values.

**Next action:** Make the role-creation mechanism and environment configuration a single source of truth. Keep development credentials out of production deployment configuration and rotate any credentials that have been used outside a local throwaway environment.

### 6.6 No automated test suite is included

There is no `tests/` directory or test configuration in this archive.

**Next action:** Add tests for model metadata, database startup/seeding, API health, SQL validation policy, and each agent node as they are implemented.

## 7. Recommended next development goals

The next milestone should be a **reliable vertical slice**: get PostgreSQL initialized and seeded, ask one natural-language question, generate a safe SQL query, execute it with the read-only role, and return the result through the API. Build this before adding advanced agent behavior or polishing the frontend.

### Milestone 1 — Make the foundation runnable

1. Fix the six integration gaps listed above, starting with the model/seed mismatch and Dockerfile path.
2. Confirm PostgreSQL starts and the required extensions and read-only role are created.
3. Run the seed script and verify the expected sample property, lease, and transaction records exist.
4. Run the API and verify `GET /api/v1/health` returns successfully.
5. Add a small smoke-test suite so the same checks can be repeated after future changes.

**Definition of done:** A clean local setup can start the database, seed it, start the API, and pass repeatable smoke tests.

### Milestone 2 — Implement secure Text-to-SQL

1. Add schema metadata/allow-list definitions for the CRE tables and columns the assistant may query.
2. Implement SQLGlot-based parsing and policy validation. Reject non-`SELECT` statements, multiple statements, disallowed tables/columns, and unsafe query patterns.
3. Apply a default row limit and execution timeout. Do not rely on prompt instructions as the security boundary.
4. Execute accepted SQL only through `readonly_session_factory` / the read-only database role.
5. Add structured responses containing the generated SQL, result columns, rows, and execution metadata.

**Definition of done:** A valid analytical question returns database-backed results; unsafe or unsupported SQL is rejected before execution; the database role independently prevents writes.

### Milestone 3 — Add grounding and retrieval

1. Fix and run the knowledge-indexing script.
2. Embed and retrieve relevant golden SQL examples using pgvector.
3. Add schema/business glossary context and canonical entity matching.
4. Make retrieval results traceable so the generated SQL can be tied to the business context used to produce it.
5. Test entity disambiguation and questions with unfamiliar phrasing.

**Definition of done:** SQL generation uses retrieved examples and grounded schema/entity context rather than relying only on the LLM's general knowledge.

### Milestone 4 — Orchestrate the agent with LangGraph

Implement clear, independently testable nodes for intent routing, grounding, SQL generation, security validation, execution, bounded repair, and response formatting. Define typed state, retry limits, error categories, and checkpointing. Every repaired query must pass the same security validation as a newly generated query.

**Definition of done:** A complete question-to-answer workflow runs through a traceable graph, with predictable failure handling and no path around SQL validation.

### Milestone 5 — Return useful analytical responses

Add chart/table selection and a validated chart-spec response contract. Include a natural-language summary, SQL used, result data, and visualization metadata. Add SSE only after the non-streaming API contract is stable.

**Definition of done:** The API can return a useful answer for both tabular and chart-friendly questions, with the query and result available for inspection.

### Milestone 6 — Build the Angular application

Create the Angular workspace under `apps/web`, add a chat/query experience, render tables and charts, show SQL transparently, and support follow-up questions. Wire CORS and API base URLs through environment configuration. Add loading, empty, error, and cancellation states.

**Definition of done:** A user can submit a question from the browser and view the answer, SQL, and results returned by the backend.

### Milestone 7 — Evaluation, security, and production readiness

Create a benchmark set of representative CRE questions and expected outcomes. Measure SQL validity, execution accuracy, result correctness, refusal/security accuracy, retrieval quality, and latency (including p50/p95). Add unit, integration, end-to-end, and regression tests; structured logs and tracing; CI checks; and production secret/configuration management.

**Definition of done:** Changes to prompts, models, retrieval, or agent logic are evaluated against a repeatable regression suite, and security checks are enforced in CI.

## 8. Local configuration

1. Copy `.env.example` to `.env`.
2. Set a valid `OPENAI_API_KEY` and confirm the configured model names are available to the account/environment being used.
3. For containers, the example database URLs use the Compose service hostname `postgres`. For running the API directly on the host, use `localhost` (or the relevant host) instead.
4. Do not commit `.env` or real credentials. The included passwords are development placeholders only.

The repository is not yet ready for a documented one-command full-stack launch: the API Dockerfile path and the missing frontend directory must be resolved first. Once the database/model and Dockerfile issues in Section 6 are fixed, a practical initial verification sequence is:

```bash
# Start only PostgreSQL while the API build configuration is being corrected
docker compose up -d postgres

# From apps/api, create a virtual environment and install the backend package
python -m venv .venv

# Activate the environment, then:
pip install -e ".[dev]"

# From apps/api, after the model/seed mismatch is fixed:
python -m scripts.seed_cre_portfolio

# Start the API from apps/api:
uvicorn src.interfaces.http.main:app --reload --host 0.0.0.0 --port 8000
```

Then open `http://localhost:8000/api/v1/health` or the FastAPI docs at `http://localhost:8000/docs`.

> Note: `index_rag_knowledge.py` should not be run until its module import and `tenant_industry` schema mismatches are corrected. The commands above are a development starting point, not a claim that the current archive has passed an end-to-end run.

## 9. Security principles to preserve

- Use the admin database connection only for schema management, seeding, and trusted indexing tasks.
- Use the read-only database connection for all LLM-generated SQL execution.
- Validate SQL programmatically before it reaches PostgreSQL; prompts alone are not a security control.
- Restrict accessible tables and columns, enforce query timeouts and row limits, and reject multi-statement or mutating SQL.
- Revalidate every query produced by a repair/retry step.
- Keep API keys and database passwords in environment/secret management, never in source control.
- Log enough metadata to debug and evaluate the pipeline without unnecessarily logging sensitive portfolio data.

## 10. Current milestone summary

**Completed groundwork:** backend package/configuration, CRE domain enums and exceptions, initial relational and vector ORM models, separate database pools, PostgreSQL initialization SQL, sample data/indexing scripts, OpenAI provider factories, and a basic FastAPI health route.

**Immediate next goal:** make the backend foundation start and seed cleanly by fixing the schema/import/container mismatches, then implement the first secure Text-to-SQL vertical slice using the read-only database connection.

**Not completed yet:** working agent graph, SQL safety validator, live RAG retrieval, query execution endpoint, repair loop, chart generation, streaming, Angular UI, automated evaluations, and CI/CD.

---

*This README describes the source code present in the supplied `cre-nexus-ai-main` archive. It intentionally separates implemented groundwork from planned functionality and known blockers.*
