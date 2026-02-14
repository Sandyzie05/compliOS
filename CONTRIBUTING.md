# Contributing to CompliOS

## Table of Contents

- [Branch Naming](#branch-naming)
- [Commit Messages](#commit-messages)
- [Pull Request Process](#pull-request-process)
- [PR Template](#pr-template)
- [Code Style & Linting](#code-style--linting)
- [Testing Requirements](#testing-requirements)
- [CI Checks](#ci-checks)

---

## Branch Naming

Format: `<type>/<short-description>`

| Type | Use |
|------|-----|
| `feat/` | New feature |
| `fix/` | Bug fix |
| `refactor/` | Code restructuring (no behavior change) |
| `docs/` | Documentation only |
| `test/` | Adding or updating tests |
| `chore/` | Build config, deps, CI changes |

Examples:

```
feat/director-crud
fix/filing-due-date-validation
refactor/extract-company-service
docs/update-readme
chore/upgrade-fastapi
```

Rules:
- Use lowercase and hyphens (no underscores, no slashes beyond the type prefix).
- Keep it under 50 characters.
- Branch off `main`.

---

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/).

Format:

```
<type>(<scope>): <subject>

[optional body]
```

| Type | Meaning |
|------|---------|
| `feat` | New feature |
| `fix` | Bug fix |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `docs` | Documentation |
| `test` | Adding or correcting tests |
| `chore` | Maintenance (deps, CI, config) |
| `style` | Formatting (no logic change) |
| `perf` | Performance improvement |

Scope is optional but encouraged. Use the module name: `companies`, `directors`, `filings`, `workflows`, `frontend`, `ci`, `db`.

Examples:

```
feat(companies): add risk score filter to list endpoint
fix(workflows): prevent duplicate filing creation on retry
test(directors): add edge case for missing DIN
chore(ci): bump Python to 3.11.8 in backend workflow
docs: add run_and_diagnose guide
```

Rules:
- Subject line: imperative mood, lowercase, no period, max 72 chars.
- Body (if needed): wrap at 72 chars. Explain *why*, not *what*.

---

## Pull Request Process

1. **Create a branch** from `main` using the naming convention above.
2. **Make your changes.** Keep PRs focused — one logical change per PR.
3. **Run lint + tests locally** before pushing:
   ```bash
   # Backend
   make lint && make test

   # Frontend (if you touched frontend/)
   make lint-frontend && make test-frontend
   ```
4. **Push and open a PR** against `main`.
5. **Fill in the PR template** (below).
6. **Wait for CI** — all checks must pass.
7. **Request review** from at least one maintainer.
8. **Squash-merge** into `main` (default merge strategy).

---

## PR Template

Copy this into your PR description:

```markdown
## What

<!-- One-line summary of the change. -->

## Why

<!-- Motivation: bug report link, feature request, tech debt, etc. -->

## How

<!-- Brief description of the approach. Call out non-obvious decisions. -->

## Testing

- [ ] New/updated unit tests pass locally (`make test` / `make test-frontend`)
- [ ] Lint passes (`make lint` / `make lint-frontend`)
- [ ] Manual verification (describe steps if applicable)

## Checklist

- [ ] Branch name follows convention (`type/short-description`)
- [ ] Commit messages follow Conventional Commits
- [ ] No secrets, credentials, or `.env` files committed
- [ ] Migration added (if models changed): `alembic revision --autogenerate -m "..."`
- [ ] Docs updated (if behavior/API changed)
```

---

## Code Style & Linting

### Backend (Python)

| Tool | Purpose | Config |
|------|---------|--------|
| **ruff** | Linter (replaces flake8) | `pyproject.toml` — rules: E, F, I, W; line length 120 |
| **black** | Formatter | `pyproject.toml` — line length 120, target py311 |
| **isort** | Import sorter | `pyproject.toml` — profile "black", line length 120 |

```bash
# Check
cd backend
ruff check .
black --check .
isort --check-only .

# Auto-fix
black .
isort .
ruff check --fix .
```

Key rules:
- Line length: 120 characters.
- Type hints on all function signatures.
- Use Pydantic models for request/response validation, not raw dicts.
- Prefer `async def` for I/O-bound operations.
- Use early returns / guard clauses over nested `if-else`.

### Frontend (TypeScript/React)

| Tool | Purpose | Config |
|------|---------|--------|
| **ESLint** | Linter | `eslint.config.js` |
| **Prettier** | Formatter | `.prettierrc` |

```bash
cd frontend

# Check
npm run lint

# Auto-fix
npm run lint:fix
npm run format
```

Key rules:
- Strict TypeScript (`tsconfig.json` strict mode).
- Functional components only.
- No `any` types unless absolutely necessary (and commented why).

---

## Testing Requirements

### Backend

- **Framework:** pytest
- **DB:** Tests use in-memory SQLite — no external dependencies needed.
- **Coverage threshold:** 70% minimum (enforced by CI).
- **Naming:** `tests/test_<module>.py`, test functions: `test_<behavior>`.

```bash
# Run with coverage
cd backend
pytest -q --cov=app --cov-report=term-missing
```

Guidelines:
- Test the happy path and at least one error case per endpoint.
- Use the `client` fixture from `conftest.py` for API tests.
- Don't mock the database — use the test DB session.

### Frontend

- **Framework:** Vitest + React Testing Library
- **Test location:** `src/__tests__/`

```bash
cd frontend
npm run test
```

Guidelines:
- Test user-visible behavior, not implementation details.
- Use `screen.getByRole` / `screen.getByText` over test IDs where possible.

---

## CI Checks

Every push/PR to `main` triggers GitHub Actions:

### Backend pipeline (`.github/workflows/ci-backend.yml`)

1. **Lint** — `ruff check .`, `black --check .`, `isort --check-only .`
2. **Test** — `pytest` with `--cov-fail-under=70`
3. **Docker build** — builds the backend image

### Frontend pipeline (`.github/workflows/ci-frontend.yml`)

1. **Lint** — `npm run lint`
2. **Test** — `npm run test`
3. **Docker build** — builds the frontend image

**All checks must pass before merge.** No exceptions.
