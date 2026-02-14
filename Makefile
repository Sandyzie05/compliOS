.PHONY: init up down test lint format test-frontend lint-frontend format-frontend

# ── Infrastructure ────────────────────────────────────────────

init:
	docker compose exec backend alembic upgrade head

up:
	docker compose up -d --build

down:
	docker compose down

# ── Backend ───────────────────────────────────────────────────

test:
	cd backend && pytest -q --cov=app --cov-report=term-missing

lint:
	cd backend && ruff check . && black --check . && isort --check-only .

format:
	cd backend && black . && isort .

# ── Frontend ──────────────────────────────────────────────────

test-frontend:
	cd frontend && npm run test

lint-frontend:
	cd frontend && npm run lint

format-frontend:
	cd frontend && npm run format
