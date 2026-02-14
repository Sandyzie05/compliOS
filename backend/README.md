# CompliOS Backend

CA Compliance Workflow Platform — FastAPI backend for managing company filings, directors, and compliance workflows.

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (recommended)
- PostgreSQL 16 (if running without Docker)

## Quick Start (Docker)

From the **repository root**:

```bash
# Start DB and backend
docker compose up -d --build

# Run database migrations
docker compose exec backend alembic upgrade head
# Or: make init

# Verify
curl http://localhost:8000/healthz
# → {"status":"ok","database":"connected"}
```

## Local Development (without Docker)

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set environment variables (copy and edit)
cp .env.sample .env
# Edit .env to match your local Postgres settings

# Run migrations
alembic upgrade head
# Or: bash scripts/init_db.sh

# Start dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Running Tests

```bash
cd backend

# Quick run
pytest -q

# With coverage report
pytest -q --cov=app --cov-report=term-missing
```

Tests use an in-memory SQLite database — no Postgres required.

## Linting & Formatting

```bash
cd backend

# Lint
ruff check .

# Format
black .
isort .

# Check formatting without changes
black --check .
isort --check-only .
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/healthz` | Health check with DB connectivity status |
| `POST` | `/api/companies` | Create a company (CIN, name, reg_date) |
| `GET` | `/api/companies/{id}` | Get company by ID |
| `GET` | `/api/companies` | List companies (filters: `risk`, `due_before`, pagination) |
| `POST` | `/api/companies/{id}/directors` | Add a director to a company |
| `GET` | `/api/companies/{id}/directors` | List directors for a company |
| `POST` | `/api/companies/{id}/workflows/event` | Create event-based workflow (creates filing + workflow event) |
| `GET` | `/api/companies/{id}/filings` | List filings for a company (filter: `status`) |

### Example: Create a Company

```bash
curl -X POST http://localhost:8000/api/companies \
  -H "Content-Type: application/json" \
  -d '{"cin": "U12345MH2020PTC123456", "name": "Acme Pvt Ltd", "reg_date": "2020-06-15"}'
```

### Example: Create a Workflow

```bash
curl -X POST http://localhost:8000/api/companies/{company_id}/workflows/event \
  -H "Content-Type: application/json" \
  -d '{"type": "AOC-4", "triggered_by": "annual_event", "due_date": "2026-10-30"}'
```

## Project Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI application with lifespan
│   ├── config.py          # Settings via pydantic-settings
│   ├── database.py        # SQLAlchemy engine & session
│   ├── models/            # SQLAlchemy ORM models
│   │   ├── company.py
│   │   ├── director.py
│   │   ├── filing.py
│   │   └── workflow.py
│   ├── schemas/           # Pydantic request/response models
│   │   ├── company.py
│   │   ├── director.py
│   │   ├── filing.py
│   │   └── workflow.py
│   ├── routers/           # API route handlers
│   │   ├── health.py
│   │   ├── companies.py
│   │   ├── directors.py
│   │   └── workflows.py
│   └── services/          # Business logic layer
│       ├── company_service.py
│       ├── director_service.py
│       ├── filing_service.py
│       └── workflow_service.py
├── alembic/               # Database migrations
│   ├── env.py
│   └── versions/
├── tests/                 # pytest test suite
├── scripts/
│   └── init_db.sh
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
└── .env.sample
```

## Database Migrations

```bash
# Apply all pending migrations
docker compose exec backend alembic upgrade head

# Create a new migration after model changes
docker compose exec backend alembic revision --autogenerate -m "describe_change"

# Rollback one migration
docker compose exec backend alembic downgrade -1
```

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `connection refused` on port 5432 | Ensure DB is running: `docker compose up -d db` and wait a few seconds |
| `relation "companies" does not exist` | Run migrations: `alembic upgrade head` |
| Port 8000 already in use | Kill the existing process: `lsof -i :8000` |
| Tests fail with import errors | Ensure you're in the `backend/` directory |
| Alembic `Target database is not up to date` | Check heads: `alembic heads`, merge if needed |

## CI

The GitHub Actions workflow (`.github/workflows/ci-backend.yml`) runs on every push/PR to `main` that touches `backend/`:

1. **Lint** — `ruff check`, `black --check`, `isort --check-only`
2. **Test** — `pytest` with coverage (minimum 70%)
3. **Docker build** — builds the backend image
