# Architecture & Design

## 1. Project Summary

**CA Compliance Workflow Platform (CompliOS)** automates the end-to-end compliance lifecycle for Chartered Accountant (CA) firms — company filings (ROC, annual returns, DIR-3 KYC), document generation, deadline tracking, and MCA data synchronization.
The platform targets small-to-mid CA practices that manage tens to hundreds of client companies and need a single pane of glass for compliance status, task assignment, and audit-ready document storage.
Stack: FastAPI + Postgres + React (Vite), all containerized, with Mermaid-rendered diagrams in Markdown.

---

## 2. High-Level Architecture

```mermaid
flowchart LR
    Frontend["React SPA\n(Vite)"]
    Backend["FastAPI\n(Uvicorn)"]
    DB[(Postgres)]
    DocEngine["Document Engine\n(Jinja2 + WeasyPrint)"]
    Scheduler["Job Scheduler\n(APScheduler)"]
    Notify["Notification Svc\n(SMTP / Twilio)"]
    MCA["MCA Integration\n(httpx + BS4)"]
    CI["CI\n(GitHub Actions)"]

    Frontend -->|REST / JSON| Backend
    Backend --> DB
    Backend --> DocEngine
    Backend --> Notify
    Scheduler -->|cron triggers| Backend
    Backend --> MCA
    CI -->|build + test| Backend
    CI -->|build + test| Frontend
```

**Data flow (happy path):**

1. User interacts with the React SPA.
2. SPA calls FastAPI endpoints (JWT-authenticated).
3. Backend reads/writes Postgres, triggers document generation or MCA lookups as needed.
4. Scheduler fires periodic jobs (deadline reminders, MCA data refresh) that call internal backend functions.
5. Notification service dispatches emails/SMS on task events.

---

## 3. Component-by-Component Design Reasoning

### 3.1 Backend — FastAPI + Uvicorn

| Aspect | Detail |
|---|---|
| **Why chosen** | Async-native, automatic OpenAPI docs, Pydantic validation, excellent Python ecosystem. Uvicorn is the standard ASGI server. |
| **Alternatives rejected** | **Django REST Framework** — heavier ORM migration story, synchronous by default. **Flask** — no native async, manual validation. |
| **Cost / Ops** | Zero license cost. Single `uvicorn main:app` process for dev; Gunicorn + Uvicorn workers for prod horizontal scaling. |

### 3.2 Database — PostgreSQL

| Aspect | Detail |
|---|---|
| **Why chosen** | ACID compliance, JSONB for semi-structured MCA data, mature ecosystem, free. Row-level security possible if needed later. |
| **Alternatives rejected** | **MySQL** — weaker JSON support, less common in Python tooling. **MongoDB** — compliance data is highly relational; document DB adds complexity. |
| **Cost / Ops** | Docker container for dev. Managed Postgres (RDS / Cloud SQL / Supabase) for prod — starts at ~$15/mo. SQLite accepted only as a single-developer quick-run fallback (no concurrency, no JSONB). |

### 3.3 Frontend — React + Vite

| Aspect | Detail |
|---|---|
| **Why chosen** | Vite gives sub-second HMR. React has the largest hiring pool and component library ecosystem (shadcn/ui, Radix). |
| **Alternatives rejected** | **Next.js** — SSR unnecessary for an internal tool. **Vue** — smaller talent pool in target market. |
| **Cost / Ops** | Static build served by Caddy/Nginx or S3 + CloudFront. Zero runtime cost beyond hosting. |

### 3.4 Document Engine — Jinja2 + WeasyPrint

| Aspect | Detail |
|---|---|
| **Why chosen** | Jinja2 templates are plain HTML; WeasyPrint renders them to PDF. No external service, no per-page billing. |
| **Alternatives rejected** | **wkhtmltopdf** — deprecated upstream. **Puppeteer/Playwright** — heavier runtime, Node dependency. **Paid APIs (DocRaptor)** — per-document cost adds up. |
| **Cost / Ops** | CPU-bound PDF render; keep a worker pool or run in a background task to avoid blocking the event loop. WeasyPrint needs system libs (`libpango`, `libcairo`) — handled in the Docker image. |

### 3.5 Job Scheduler — APScheduler

| Aspect | Detail |
|---|---|
| **Why chosen** | In-process Python scheduler; no extra broker service. Supports cron, interval, and date triggers. Backed by the same Postgres for job persistence (`APScheduler[sqlalchemy]`). |
| **Alternatives rejected** | **Celery + Redis/RabbitMQ** — production-grade but adds two services and operational complexity for an MVP. Can migrate later. **cron on host** — not container-friendly. |
| **Cost / Ops** | Runs inside the FastAPI process (or a dedicated worker container). For HA, use Postgres-backed job store so only one instance picks a job. |

### 3.6 Notification Service — SMTP + Twilio

| Aspect | Detail |
|---|---|
| **Why chosen** | Email via SMTP (AWS SES or Mailgun free tier). SMS via Twilio (pay-per-message, ~$0.01/SMS in India). Both have Python SDKs. |
| **Alternatives rejected** | **In-app-only notifications** — compliance deadlines need push to email/SMS. **Firebase Cloud Messaging** — overkill for B2B. |
| **Cost / Ops** | SES free tier covers 62K emails/month from EC2. Twilio is metered. Wrap behind an internal `notify()` function so the provider can be swapped. |

### 3.7 MCA Integration — httpx + BeautifulSoup

| Aspect | Detail |
|---|---|
| **Why chosen** | MCA (Ministry of Corporate Affairs) has limited public API; most data must be scraped from the MCA portal. `httpx` is async-capable; `beautifulsoup4` handles messy HTML. |
| **Alternatives rejected** | **Selenium/Playwright** — slower and heavier; not needed unless MCA adds heavy JS rendering. **Paid MCA data providers** — cost per query; can integrate later as a premium tier. |
| **Cost / Ops** | Scraping is fragile; wrap in a retry-with-backoff pattern. Cache results in Postgres JSONB to reduce repeated fetches. Schedule nightly refreshes via APScheduler. |

### 3.8 CI — GitHub Actions

| Aspect | Detail |
|---|---|
| **Why chosen** | Free for public repos, 2000 min/mo for private. Native Docker support. |
| **Alternatives rejected** | **GitLab CI** — viable but team is on GitHub. **Jenkins** — self-hosted operational burden. |
| **Cost / Ops** | Workflow: lint (ruff) -> test (pytest) -> build Docker image -> push to registry. ~3 min per run. |

---

## 4. API Surface Summary

Base URL: `http://localhost:8000/api/v1`

All endpoints require a JWT `Authorization: Bearer <token>` header unless noted.

### Endpoint Groups

| Group | Prefix | Key Operations |
|---|---|---|
| Auth | `/auth` | `POST /login`, `POST /register`, `POST /refresh` |
| Firms | `/firms` | `GET /me` (current firm) |
| Users | `/users` | `GET /`, `POST /`, `PATCH /{id}` |
| Companies | `/companies` | `GET /`, `POST /`, `GET /{id}`, `PATCH /{id}` |
| Directors | `/directors` | `GET /`, `POST /`, `PATCH /{id}` |
| Filings | `/filings` | `GET /`, `POST /`, `GET /{id}`, `PATCH /{id}` |
| Documents | `/documents` | `POST /generate`, `GET /{id}/download` |
| Tasks | `/tasks` | `GET /`, `POST /`, `PATCH /{id}`, `POST /{id}/complete` |

### Example: Create a Company

```http
POST /api/v1/companies
Content-Type: application/json
Authorization: Bearer eyJhbG...

{
  "name": "Acme Pvt Ltd",
  "cin": "U12345MH2020PTC123456",
  "incorporation_date": "2020-06-15",
  "registered_address": "123 MG Road, Mumbai",
  "authorized_capital": 1000000,
  "paid_up_capital": 500000
}
```

```json
// 201 Created
{
  "id": "b7e3f1a2-...",
  "firm_id": "a1b2c3d4-...",
  "name": "Acme Pvt Ltd",
  "cin": "U12345MH2020PTC123456",
  "incorporation_date": "2020-06-15",
  "registered_address": "123 MG Road, Mumbai",
  "authorized_capital": 1000000,
  "paid_up_capital": 500000,
  "created_at": "2026-02-14T10:30:00Z"
}
```

### Example: List Filings for a Company

```http
GET /api/v1/filings?company_id=b7e3f1a2-...&status=pending
Authorization: Bearer eyJhbG...
```

```json
// 200 OK
{
  "items": [
    {
      "id": "f1a2b3c4-...",
      "company_id": "b7e3f1a2-...",
      "filing_type": "AOC-4",
      "due_date": "2026-10-30",
      "status": "pending",
      "assigned_to": "u9d8e7f6-..."
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 20
}
```

### Example: Generate a Document

```http
POST /api/v1/documents/generate
Content-Type: application/json
Authorization: Bearer eyJhbG...

{
  "template": "board_resolution",
  "company_id": "b7e3f1a2-...",
  "context": {
    "resolution_date": "2026-02-14",
    "subject": "Appointment of Auditor"
  }
}
```

```json
// 202 Accepted
{
  "document_id": "d4c3b2a1-...",
  "status": "generating",
  "download_url": "/api/v1/documents/d4c3b2a1-.../download"
}
```

### Example: Complete a Workflow Task

```http
POST /api/v1/tasks/t1a2b3c4-.../complete
Content-Type: application/json
Authorization: Bearer eyJhbG...

{
  "notes": "Filed AOC-4 on MCA portal. SRN: S12345678."
}
```

```json
// 200 OK
{
  "id": "t1a2b3c4-...",
  "status": "completed",
  "completed_at": "2026-02-14T11:00:00Z",
  "completed_by": "u9d8e7f6-..."
}
```

---

## 5. Data Model

### ER Diagram

```mermaid
erDiagram
    Firm ||--o{ User : "has members"
    Firm ||--o{ Company : "manages"
    Company ||--o{ Director : "has"
    Company ||--o{ Filing : "requires"
    Filing ||--o{ Document : "produces"
    Filing ||--o{ WorkflowTask : "tracked by"
    User ||--o{ WorkflowTask : "assigned to"

    Firm {
        uuid id PK
        string name
        string pan
        string gstin
        string address
        timestamp created_at
    }

    User {
        uuid id PK
        uuid firm_id FK
        string email
        string hashed_password
        string full_name
        string role
        boolean is_active
        timestamp created_at
    }

    Company {
        uuid id PK
        uuid firm_id FK
        string name
        string cin
        date incorporation_date
        string registered_address
        bigint authorized_capital
        bigint paid_up_capital
        string status
        jsonb mca_raw
        timestamp created_at
        timestamp updated_at
    }

    Director {
        uuid id PK
        uuid company_id FK
        uuid firm_id FK
        string din
        string name
        date dob
        string pan
        string nationality
        date appointment_date
        date cessation_date
        timestamp created_at
    }

    Filing {
        uuid id PK
        uuid company_id FK
        uuid firm_id FK
        string filing_type
        string financial_year
        date due_date
        date filed_date
        string srn
        string status
        uuid assigned_to FK
        timestamp created_at
        timestamp updated_at
    }

    Document {
        uuid id PK
        uuid filing_id FK
        uuid firm_id FK
        string template_name
        string file_path
        string content_type
        bigint size_bytes
        timestamp generated_at
    }

    WorkflowTask {
        uuid id PK
        uuid filing_id FK
        uuid firm_id FK
        uuid assigned_to FK
        string title
        string description
        string status
        int priority
        date due_date
        timestamp completed_at
        string notes
        timestamp created_at
        timestamp updated_at
    }
```

### Core Table Details

**Firm** — the CA practice. All data is scoped under a firm.

**User** — members of a firm. `role` is one of: `admin`, `manager`, `associate`. Password stored as bcrypt hash.

**Company** — client companies managed by the firm. `cin` (Corporate Identification Number) is unique. `mca_raw` stores the latest scraped JSON from MCA for audit/debug.

**Director** — directors/officers of a company. `din` (Director Identification Number) is the MCA key. `cessation_date` is null for active directors.

**Filing** — a specific compliance filing (e.g., AOC-4, MGT-7, DIR-3 KYC). `status` enum: `upcoming`, `pending`, `in_progress`, `filed`, `overdue`. `srn` is the MCA Service Request Number after filing.

**Document** — generated or uploaded documents tied to a filing. `file_path` points to local storage or S3 key.

**WorkflowTask** — granular to-do items within a filing. `status` enum: `todo`, `in_progress`, `review`, `completed`, `blocked`. `priority`: 1 (low) to 4 (critical).

### Indexes (non-exhaustive)

```sql
CREATE INDEX idx_company_firm ON company (firm_id);
CREATE INDEX idx_company_cin ON company (cin);
CREATE INDEX idx_filing_company ON filing (company_id, status);
CREATE INDEX idx_filing_due ON filing (due_date) WHERE status != 'filed';
CREATE INDEX idx_task_assigned ON workflow_task (assigned_to, status);
CREATE INDEX idx_director_din ON director (din);
```

---

## 6. Architecture Decisions

### 6.1 Multi-Tenancy Strategy

**Decision:** Firm-scoped multi-tenancy via a `firm_id` column on every tenant-scoped table.

**Rationale:**
- Schema-per-tenant adds migration complexity (run Alembic N times) and connection pool fragmentation.
- Database-per-tenant is operationally expensive at small scale.
- Row-level isolation with `firm_id` is simple, well-understood, and works with a single connection pool.

**Enforcement:**
- A FastAPI dependency (`get_current_firm_id`) extracts `firm_id` from the JWT.
- All repository/query functions accept `firm_id` and append it to every WHERE clause.
- A SQLAlchemy event listener raises an error if a query on a tenant-scoped table omits `firm_id`.

### 6.2 Data Isolation

- Application-level: every query is scoped by `firm_id`.
- Database-level (future): Postgres Row Level Security (RLS) policies can be layered on for defense-in-depth.
- API-level: middleware validates that any referenced entity belongs to the caller's firm before mutation.

### 6.3 Backups

| Environment | Strategy |
|---|---|
| Dev | Docker named volumes. Disposable; seed script recreates data. |
| Prod | `pg_dump --format=custom` via cron (daily). Upload to S3 with 30-day lifecycle. Point-in-time recovery via WAL archiving if on managed Postgres. |

### 6.4 Logging and Observability

| Layer | Tool | Notes |
|---|---|---|
| Structured logging | `structlog` | JSON output, correlation IDs per request. |
| Metrics | Prometheus `/metrics` endpoint via `prometheus-fastapi-instrumentator` | Request latency, status codes, active connections. |
| Error tracking | Sentry (optional) | Free tier: 5K errors/mo. Add `sentry-sdk[fastapi]`. |
| Log aggregation | stdout -> Docker log driver -> CloudWatch / Loki | No sidecar needed in dev. |

### 6.5 SQLite Fallback

SQLite is supported **only** for single-developer quick runs where Docker is unavailable. Limitations:
- No concurrent writes (acceptable for solo dev).
- No JSONB — `mca_raw` stored as TEXT (JSON string).
- Alembic migrations target Postgres; a `--sqlite` flag swaps the connection string and skips Postgres-specific DDL.

---

## 7. Security & Compliance Notes

### Authentication

- **JWT tokens**: short-lived access token (15 min) + long-lived refresh token (7 days, stored in DB, revocable).
- **Password hashing**: `bcrypt` via `passlib[bcrypt]`. Minimum 12 rounds.
- **Login throttling**: 5 failed attempts per email per 15-minute window (in-memory counter or Redis if available).

### Authorization (RBAC)

| Role | Permissions |
|---|---|
| `admin` | Full CRUD on all firm resources. User management. Firm settings. |
| `manager` | CRUD on companies, filings, tasks. Cannot manage users or firm settings. |
| `associate` | View companies/filings. Update only tasks assigned to self. |

Enforced via a `require_role(min_role)` FastAPI dependency.

### Secrets Handling

- **Dev**: `.env` file loaded by `pydantic-settings`. `.env` is in `.gitignore`.
- **Prod**: environment variables injected by the orchestrator (ECS task definition, K8s Secret, etc.). No secrets in Docker images.
- **Database credentials**: a dedicated `complios_app` Postgres user with `SELECT, INSERT, UPDATE, DELETE` on application tables only. No `CREATE`, `DROP`, or superuser grants.

### Transport Security

- Dev: HTTP on localhost (acceptable).
- Prod: TLS terminated at a reverse proxy (Caddy with automatic HTTPS or Nginx + Let's Encrypt).

### Audit Trail

- All mutation endpoints log `user_id`, `firm_id`, `action`, `entity_type`, `entity_id`, and `timestamp` to an `audit_log` table (append-only, no deletes).

---

## 8. Local Dev & Production Deployment

### 8.1 Local Development (Docker Compose)

```yaml
# docker-compose.yml (illustrative — not runnable code)
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: complios
      POSTGRES_PASSWORD: complios_dev
      POSTGRES_DB: complios
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  backend:
    build: ./backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    environment:
      DATABASE_URL: postgresql+asyncpg://complios:complios_dev@db:5432/complios
      SECRET_KEY: dev-secret-change-me
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
    depends_on:
      - db

  frontend:
    build: ./frontend
    command: npm run dev -- --host 0.0.0.0 --port 3000
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
      - /app/node_modules

volumes:
  pgdata:
```

**Key points:**
- Backend mounts source code for hot-reload via `--reload`.
- Frontend uses Vite's HMR.
- Postgres data persists in a named volume.

### 8.2 Production Deployment

```
                   ┌──────────────┐
                   │  Caddy / ALB │  (TLS termination)
                   └──────┬───────┘
                          │
            ┌─────────────┼─────────────┐
            │             │             │
     ┌──────▼──────┐  ┌──▼──────────┐  │
     │  FastAPI     │  │  FastAPI    │  │  (N replicas)
     │  Worker 1    │  │  Worker 2   │  │
     └──────┬───────┘  └──┬──────────┘  │
            │             │             │
            └──────┬──────┘             │
                   │                    │
            ┌──────▼───────┐     ┌──────▼───────┐
            │  Postgres    │     │  S3 / Minio  │
            │  (managed)   │     │  (documents) │
            └──────────────┘     └──────────────┘
```

**Production specifics:**
- FastAPI served by `gunicorn -k uvicorn.workers.UvicornWorker -w 4`.
- Managed Postgres (RDS, Cloud SQL, or Supabase) with daily backups and read replicas if needed.
- Static frontend assets served from S3 + CloudFront or Caddy file server.
- Docker images tagged with git SHA; pushed to ECR / GHCR.
- APScheduler runs in a **single dedicated container** (`scheduler` service) to avoid duplicate job execution.

### 8.3 SQLite Quick-Run (Solo Dev, No Docker)

```bash
# Only when Docker is unavailable
export DATABASE_URL="sqlite+aiosqlite:///./complios_dev.db"
cd backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

---

## 9. Run & Diagnose

### Start Locally

```bash
# Clone and start all services
git clone <repo-url> && cd CompliOS
docker compose up --build -d

# Verify services are running
docker compose ps
# Expected: db (healthy), backend (running), frontend (running)
```

### Run Database Migrations

```bash
# Apply all pending migrations
docker compose exec backend alembic upgrade head

# Create a new migration after model changes
docker compose exec backend alembic revision --autogenerate -m "add_xyz_column"

# Rollback one migration
docker compose exec backend alembic downgrade -1
```

### Run Tests and Lint

```bash
# Unit tests with coverage
docker compose exec backend pytest --cov=app --cov-report=term-missing

# Lint (ruff) and format check
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .

# Frontend lint and type check
docker compose exec frontend npm run lint
docker compose exec frontend npx tsc --noEmit
```

### Check Logs

```bash
# Tail all services
docker compose logs -f

# Tail only backend
docker compose logs -f backend

# Last 100 lines from scheduler
docker compose logs --tail=100 backend | grep "scheduler"

# Check Postgres logs for slow queries
docker compose logs db | grep "duration"
```

### Common Debug Steps

| Symptom | Diagnosis | Fix |
|---|---|---|
| `connection refused` on port 5432 | DB container not ready | `docker compose up -d db` and wait 5s, then retry |
| `relation "company" does not exist` | Migrations not applied | `docker compose exec backend alembic upgrade head` |
| Alembic `FAILED: Target database is not up to date` | Migration conflict | `alembic heads` to check; merge with `alembic merge heads -m "merge"` |
| Port 8000 already in use | Another process on the port | `lsof -i :8000` and kill, or change port in `docker-compose.yml` |
| PDF generation hangs | WeasyPrint missing system libs | Verify Dockerfile installs `libpango-1.0-0 libcairo2 libgdk-pixbuf2.0-0` |
| MCA scrape returns empty | MCA portal HTML changed | Check `backend/app/integrations/mca.py` selectors; update and re-test |
| JWT `401 Unauthorized` | Token expired or malformed | Obtain a new token via `POST /api/v1/auth/login`; check clock skew |

### Seed Data (Development)

```bash
# Load sample firms, companies, and filings
docker compose exec backend python -m app.scripts.seed
```

---

## 10. Acceptance Criteria

The MVP is considered **done** when:

- [ ] A firm admin can register, log in, and receive a JWT.
- [ ] Admin can invite users (manager/associate) to the firm.
- [ ] Users can CRUD companies with CIN validation.
- [ ] Users can CRUD directors linked to companies.
- [ ] The system auto-generates upcoming filings based on company type and financial year.
- [ ] Users can assign filings to team members as workflow tasks.
- [ ] Tasks can be moved through statuses: `todo` -> `in_progress` -> `review` -> `completed`.
- [ ] A board resolution PDF can be generated from a template and downloaded.
- [ ] The scheduler sends email reminders 7 days before filing due dates.
- [ ] MCA data (company master) can be fetched and cached for a given CIN.
- [ ] All tenant data is isolated by `firm_id` (verified by test: user from Firm A cannot see Firm B data).
- [ ] CI pipeline passes: lint, tests (>80% coverage on backend), Docker build.
- [ ] The platform runs fully via `docker compose up` with no manual steps beyond migrations.

---

## 11. Top 5 Next Engineering Tasks

1. **Scaffold the backend** — Initialize the FastAPI project structure (`app/main.py`, `app/routers/`, `app/models/`, `app/schemas/`, `app/core/`), configure Pydantic settings, and set up the SQLAlchemy async engine with Alembic.

2. **Implement auth and user management** — Build `/auth/login`, `/auth/register`, `/auth/refresh` endpoints with JWT issuance, bcrypt hashing, and the `require_role()` dependency. Write the `User` and `Firm` models and initial Alembic migration.

3. **Build the Company and Director CRUD** — Create models, schemas, and routers for Companies and Directors with full `firm_id` scoping. Add CIN format validation and the `mca_raw` JSONB field. Write integration tests against a test Postgres container.

4. **Set up the React frontend with auth flow** — Scaffold the Vite + React + TypeScript project, configure React Router, build the login/register pages, and wire up an Axios/fetch client with JWT interceptor.

5. **Create the Docker Compose stack and CI pipeline** — Write `Dockerfile` for backend and frontend, `docker-compose.yml`, a GitHub Actions workflow (lint -> test -> build), and a seed script for development data.
