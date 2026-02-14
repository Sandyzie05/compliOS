# Run & Diagnose

Detailed operational guide for CompliOS. Covers startup, logs, migrations, seed data, troubleshooting, and end-to-end verification.

---

## Table of Contents

- [Start the Stack](#start-the-stack)
- [View Logs](#view-logs)
- [Database Migrations](#database-migrations)
- [Seed Data](#seed-data)
- [DB Connection Troubleshooting](#db-connection-troubleshooting)
- [End-to-End Verification](#end-to-end-verification)
- [Common Errors & Fixes](#common-errors--fixes)
- [Running Tests Locally](#running-tests-locally)
- [Local Dev Without Docker](#local-dev-without-docker)

---

## Start the Stack

```bash
# Build images and start all services in the background
docker compose up -d --build

# Check all containers are running
docker compose ps
```

Expected output:

```
NAME              SERVICE    STATUS
complios-db-1     db         running (healthy)
complios-backend-1 backend   running
complios-frontend-1 frontend running
```

Wait for the `db` container to show `healthy` before proceeding. The backend depends on this health check.

---

## View Logs

### Tail all services

```bash
docker compose logs -f
```

### Tail a single service

```bash
docker compose logs -f backend
docker compose logs -f db
docker compose logs -f frontend
```

### Last N lines

```bash
docker compose logs --tail=50 backend
```

### Filter for errors

```bash
docker compose logs backend 2>&1 | grep -i error
docker compose logs backend 2>&1 | grep -i traceback
```

### Postgres slow-query detection

```bash
docker compose logs db | grep "duration"
```

---

## Database Migrations

All migration commands run inside the backend container.

### Apply all pending migrations

```bash
docker compose exec backend alembic upgrade head
```

### Check current migration state

```bash
docker compose exec backend alembic current
```

### Create a new migration after model changes

```bash
docker compose exec backend alembic revision --autogenerate -m "describe_your_change"
```

Review the generated file in `backend/alembic/versions/` before applying.

### Rollback one migration

```bash
docker compose exec backend alembic downgrade -1
```

### Rollback to a specific revision

```bash
docker compose exec backend alembic downgrade <revision_id>
```

### View migration history

```bash
docker compose exec backend alembic history --verbose
```

### Fix "multiple heads" conflict

```bash
# Check for multiple heads
docker compose exec backend alembic heads

# If more than one, merge them
docker compose exec backend alembic merge heads -m "merge_migration_heads"
docker compose exec backend alembic upgrade head
```

---

## Seed Data

> Seed support is planned. When available:

```bash
docker compose exec backend python -m app.scripts.seed
```

For now, create test data via the API (see [End-to-End Verification](#end-to-end-verification)).

---

## DB Connection Troubleshooting

### Check the DB container is healthy

```bash
docker compose ps db
# STATUS should say "running (healthy)"
```

### Manually test Postgres connectivity

```bash
# From host (requires psql installed)
psql -h localhost -U complios -d complios
# Password: complios_dev

# From inside the backend container
docker compose exec backend python -c "
from app.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    print(conn.execute(text('SELECT 1')).scalar())
"
```

### Check the DATABASE_URL the backend sees

```bash
docker compose exec backend env | grep DATABASE_URL
# Expected: postgresql://complios:complios_dev@db:5432/complios
```

### Postgres refuses connections

```bash
# Restart only the DB container
docker compose restart db

# Wait for health check, then restart backend
sleep 5
docker compose restart backend
```

### Reset DB completely (destroys all data)

```bash
docker compose down -v
docker compose up -d --build
docker compose exec backend alembic upgrade head
```

---

## End-to-End Verification

Run these commands after `docker compose up -d --build` and `make init`.

### 1. Health check

```bash
curl -s http://localhost:8000/healthz | python3 -m json.tool
```

Expected:

```json
{
    "status": "ok",
    "database": "connected"
}
```

### 2. Create a company

```bash
curl -s -X POST http://localhost:8000/api/companies \
  -H "Content-Type: application/json" \
  -d '{
    "cin": "U12345MH2020PTC123456",
    "name": "Acme Pvt Ltd",
    "reg_date": "2020-06-15"
  }' | python3 -m json.tool
```

Save the returned `id` for subsequent requests.

### 3. List companies

```bash
curl -s http://localhost:8000/api/companies | python3 -m json.tool
```

### 4. Add a director

```bash
curl -s -X POST http://localhost:8000/api/companies/{company_id}/directors \
  -H "Content-Type: application/json" \
  -d '{
    "din": "00012345",
    "name": "Ravi Sharma",
    "designation": "Managing Director"
  }' | python3 -m json.tool
```

### 5. List directors

```bash
curl -s http://localhost:8000/api/companies/{company_id}/directors | python3 -m json.tool
```

### 6. Create a workflow event

```bash
curl -s -X POST http://localhost:8000/api/companies/{company_id}/workflows/event \
  -H "Content-Type: application/json" \
  -d '{
    "type": "AOC-4",
    "triggered_by": "annual_event",
    "due_date": "2026-10-30"
  }' | python3 -m json.tool
```

### 7. List filings

```bash
curl -s http://localhost:8000/api/companies/{company_id}/filings | python3 -m json.tool
```

### 8. Check the UI

Open http://localhost:3000 in a browser. The React SPA should load without console errors.

### 9. Check Swagger docs

Open http://localhost:8000/docs — all endpoints should be listed with interactive try-it-out.

---

## Common Errors & Fixes

| Symptom | Cause | Fix |
|---------|-------|-----|
| `connection refused` on port 5432 | DB container not ready or not running | `docker compose up -d db`, wait 5s, retry |
| `relation "companies" does not exist` | Migrations not applied | `docker compose exec backend alembic upgrade head` |
| `FAILED: Target database is not up to date` | Multiple Alembic heads | `alembic heads` then `alembic merge heads -m "merge"` |
| Port 8000 already in use | Another process bound to 8000 | `lsof -ti :8000 \| xargs kill` or change port in `docker-compose.yml` |
| Port 3000 already in use | Another process bound to 3000 | `lsof -ti :3000 \| xargs kill` |
| Backend exits immediately | Python import error or missing dep | `docker compose logs backend` — look for `ModuleNotFoundError` |
| Frontend shows blank page | Build failed or API unreachable | Check browser console; verify backend is running at :8000 |
| Tests fail with import errors | Not in the correct directory | `cd backend` before running `pytest` |
| `alembic.util.exc.CommandError: Can't locate revision` | Deleted or missing migration file | Check `alembic/versions/`; run `alembic stamp head` to force-sync |
| `psycopg2.OperationalError: FATAL: password authentication failed` | Wrong DB credentials | Check `DATABASE_URL` in `docker-compose.yml` matches Postgres env vars |
| Container OOM killed | Not enough Docker memory | Increase Docker Desktop memory to ≥ 4 GB |

---

## Running Tests Locally

### Backend (pytest)

Tests use an in-memory SQLite database — no Postgres required.

```bash
cd backend

# Activate venv (if using local dev)
source .venv/bin/activate

# Run all tests
pytest -q

# With coverage
pytest -q --cov=app --cov-report=term-missing

# Single test file
pytest tests/test_companies.py -v

# Single test
pytest tests/test_companies.py::test_create_company -v
```

### Frontend (vitest)

```bash
cd frontend

# Run all tests
npm run test

# Watch mode
npm run test:watch
```

---

## Local Dev Without Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copy and edit env
cp .env.sample .env
# Edit DATABASE_URL if your local Postgres differs

# Run migrations
alembic upgrade head

# Start dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
# → http://localhost:5173
```

### Local Postgres (if not using Docker)

```bash
# macOS (Homebrew)
brew install postgresql@16
brew services start postgresql@16

createuser -s complios
createdb -O complios complios
psql -U complios -d complios -c "ALTER USER complios PASSWORD 'complios_dev';"
```
