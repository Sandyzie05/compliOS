# CompliOS – Frontend

Minimal React SPA for the CompliOS compliance management platform.

## Tech Stack

| Layer       | Technology                               |
| ----------- | ---------------------------------------- |
| Framework   | React 19 + TypeScript                    |
| Build       | Vite 7                                   |
| Routing     | React Router v7                          |
| Testing     | Vitest + React Testing Library           |
| Linting     | ESLint (flat config) + Prettier          |
| Deployment  | Nginx (Docker) / Vite dev server (local) |

## Pages

| Route                    | Description                                                 |
| ------------------------ | ----------------------------------------------------------- |
| `/`                      | Login placeholder (no auth for MVP)                         |
| `/dashboard`             | Firms dashboard – lists companies, shows risk badges        |
| `/companies/:companyId`  | Company detail – directors, filings, create event-workflow   |

## Quick Start

### With Docker Compose (recommended)

From the **project root**:

```bash
docker compose up          # starts db + backend + frontend
```

The frontend is available at **http://localhost:3000**.
The backend API runs at **http://localhost:8000**.

### Local Development

```bash
# Install dependencies
npm install

# Start dev server (hot reload)
npm run dev
```

The dev server runs at **http://localhost:5173** and proxies API calls
to `http://localhost:8000` by default.

> Set the `VITE_API_BASE_URL` environment variable to point at a different
> backend, e.g. `VITE_API_BASE_URL=http://localhost:8000 npm run dev`.

### Run Tests

```bash
npm run test          # single run
npm run test:watch    # watch mode
```

### Lint & Format

```bash
npm run lint          # check ESLint + Prettier
npm run lint:fix      # auto-fix issues
npm run format        # format with Prettier
```

## Project Structure

```
frontend/
├── public/                  # static assets
├── src/
│   ├── api/
│   │   ├── client.ts        # reusable ApiClient (fetch wrapper)
│   │   └── companies.ts     # typed API functions
│   ├── components/
│   │   ├── ErrorMessage.tsx
│   │   ├── Layout.tsx
│   │   ├── RiskBadge.tsx
│   │   └── Spinner.tsx
│   ├── hooks/
│   │   ├── useAsync.ts      # generic async-data hook
│   │   ├── useCompanies.ts
│   │   └── useCompany.ts
│   ├── pages/
│   │   ├── CompanyPage.tsx
│   │   ├── DashboardPage.tsx
│   │   ├── LoginPage.tsx
│   │   └── NotFoundPage.tsx
│   ├── types/
│   │   └── api.ts           # TS types mirroring backend schemas
│   ├── __tests__/           # unit tests
│   ├── App.tsx
│   ├── main.tsx
│   ├── index.css
│   └── test-setup.ts
├── Dockerfile
├── nginx.conf
├── eslint.config.js
├── .prettierrc
├── tsconfig.json
├── vite.config.ts
└── package.json
```

## Environment Variables

| Variable             | Default                  | Description              |
| -------------------- | ------------------------ | ------------------------ |
| `VITE_API_BASE_URL`  | `http://localhost:8000`  | Backend API base URL     |

## CI

The GitHub Actions workflow `.github/workflows/ci-frontend.yml` runs on
pushes / PRs to `main` that touch `frontend/**`:

1. **lint-and-test** – `npm ci`, `npm run lint`, `npm run test`
2. **docker-build** – builds the production Docker image
