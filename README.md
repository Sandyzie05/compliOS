# CompliOS

CA Compliance Workflow Platform — manage company filings, directors, and compliance workflows for Chartered Accountant firms.

**Stack:** FastAPI · PostgreSQL 16 · React 19 (Vite) · Docker Compose

---

## Quickstart

### Prerequisites

- Docker & Docker Compose v2
- (Optional) Python 3.11+, Node 20+ for local dev without Docker

### 1. Start everything

```bash
git clone <repo-url> && cd CompliOS
docker compose up -d --build
```

### 2. Run database migrations

```bash
docker compose exec backend alembic upgrade head
# shortcut: make init
```

### 3. Verify

```bash
# Health check
curl http://localhost:8000/healthz
# → {"status":"ok","database":"connected"}

# Create a company
curl -s -X POST http://localhost:8000/api/companies \
  -H "Content-Type: application/json" \
  -d '{"cin":"U12345MH2020PTC123456","name":"Acme Pvt Ltd","reg_date":"2020-06-15"}' | python3 -m json.tool

# Open the UI
open http://localhost:3000
```

### 4. Run tests

```bash
# Backend (pytest + coverage)
make test

# Frontend (vitest)
make test-frontend
```

### 5. Lint & format

```bash
# Backend
make lint        # ruff + black + isort (check only)
make format      # auto-fix

# Frontend
make lint-frontend
make format-frontend
```

### 6. Tear down

```bash
docker compose down            # stop containers
docker compose down -v         # stop + delete DB volume
```

---

## Services

| Service | URL | Description |
|---------|-----|-------------|
| Backend API | http://localhost:8000 | FastAPI (Uvicorn, hot-reload) |
| Swagger UI | http://localhost:8000/docs | Interactive API docs |
| Frontend | http://localhost:3000 | React SPA (Nginx) |
| PostgreSQL | localhost:5432 | User: `complios` / Pass: `complios_dev` / DB: `complios` |

---

## API Endpoints (current)

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/healthz` | Health check + DB status |
| `POST` | `/api/companies` | Create a company |
| `GET` | `/api/companies` | List companies (filters: `risk`, `due_before`, pagination) |
| `GET` | `/api/companies/{id}` | Get company by ID |
| `POST` | `/api/companies/{id}/directors` | Add a director |
| `GET` | `/api/companies/{id}/directors` | List directors |
| `POST` | `/api/companies/{id}/workflows/event` | Create workflow event + filing |
| `GET` | `/api/companies/{id}/filings` | List filings (filter: `status`) |

---

## Project Layout

```
CompliOS/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + lifespan
│   │   ├── config.py           # pydantic-settings
│   │   ├── database.py         # SQLAlchemy engine & session
│   │   ├── models/             # ORM models (company, director, filing, workflow)
│   │   ├── schemas/            # Pydantic request/response
│   │   ├── routers/            # Route handlers
│   │   └── services/           # Business logic
│   ├── alembic/                # DB migrations
│   ├── tests/                  # pytest suite (SQLite in-memory)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── src/
│   │   ├── pages/              # Route-level components
│   │   ├── components/         # Shared UI components
│   │   ├── hooks/              # Custom React hooks
│   │   ├── api/                # API client
│   │   └── __tests__/          # Vitest tests
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── architecture.md         # System design & data model
│   └── run_and_diagnose.md     # Operational guide
├── .github/workflows/          # CI pipelines (backend + frontend)
├── docker-compose.yml
├── Makefile
└── CONTRIBUTING.md
```

---

## Further Reading

- **[Architecture & Design](docs/architecture.md)** — system design, data model, ADRs, security notes.
- **[Run & Diagnose](docs/run_and_diagnose.md)** — logs, migrations, seed data, troubleshooting, E2E verification.
- **[Contributing](CONTRIBUTING.md)** — branch naming, PR process, commit style, lint/test requirements.
- **[Backend README](backend/README.md)** — backend-specific deep dive (local dev without Docker, full endpoint docs).

---

## Make Targets

| Target | Command | Description |
|--------|---------|-------------|
| `make up` | `docker compose up -d --build` | Build & start all services |
| `make down` | `docker compose down` | Stop services |
| `make init` | `docker compose exec backend alembic upgrade head` | Run DB migrations |
| `make test` | `cd backend && pytest -q --cov=app --cov-report=term-missing` | Backend tests + coverage |
| `make lint` | `cd backend && ruff check . && black --check . && isort --check-only .` | Backend lint |
| `make format` | `cd backend && black . && isort .` | Backend auto-format |
| `make test-frontend` | `cd frontend && npm run test` | Frontend tests |
| `make lint-frontend` | `cd frontend && npm run lint` | Frontend lint |
| `make format-frontend` | `cd frontend && npm run format` | Frontend auto-format |
