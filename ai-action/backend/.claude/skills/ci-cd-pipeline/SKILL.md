---
name: ci-cd-pipeline
description: Use when creating or changing CI workflows, deploy configuration, environment variables per environment, or the health check for AI ACTION. Covers GitHub Actions scoped to ai-action/**, env handling, /api/v1/health and the Vercel + API host + Postgres deploy targets.
---

# CI/CD pipeline

## Constraints

- The repo is shared, so **CI must only react to `ai-action/**`** and must not change the team's existing pipelines.
- GitHub reads workflows only from `<repo-root>/.github/workflows/`, which is **outside `ai-action/`**. DECISION NEEDED ([D-16](../../../../docs/decisions.md#d-16)).
  - **Proposed:** keep the workflow source at `ai-action/ci/ai-action.yml`.
  - A human copies it to `.github/workflows/ai-action.yml` in a separate, reviewed commit.
  - Claude never writes to `.github/`.

## Workflow shape (`ai-action/ci/ai-action.yml`)

```yaml
name: ai-action
on:
  pull_request: { paths: ["ai-action/**"] }
  push: { branches: [main], paths: ["ai-action/**"] }
concurrency: { group: ai-action-${{ github.ref }}, cancel-in-progress: true }
jobs:
  backend:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: ai-action/backend } }
    services:
      postgres:
        image: pgvector/pgvector:pg16
        env: { POSTGRES_PASSWORD: postgres }
        ports: ["5432:5432"]
        options: --health-cmd pg_isready --health-interval 5s --health-retries 10
    env:
      DATABASE_URL: postgres://postgres:postgres@localhost:5432/postgres
      FIELD_ENCRYPTION_MASTER_KEY: ${{ secrets.CI_TEST_MASTER_KEY }}  # test-only key
      GEMINI_API_KEY: ""   # all Gemini calls mocked in CI
    steps:
      - uses: actions/checkout@v4
      - # TODO: confirm in T-001: install, ruff, mypy, makemigrations --check, pytest -m "not gemini", pip-audit
  frontend:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: ai-action/frontend } }
    steps:
      - uses: actions/checkout@v4
      - # TODO: confirm in T-001: install, lint, typecheck, test, build, npm audit --omit=dev
```

Required checks before merge: `backend`, `frontend`. The `safety` pytest marker must run in `backend` and can't be skipped.

## Environments

| Env | Frontend | API | DB |
|---|---|---|---|
| local | `next dev` | `uvicorn` / `runserver` | Docker Compose `pgvector/pgvector:pg16` |
| preview | Vercel preview per PR | shared staging API | staging DB (Neon branch) |
| production (demo) | Vercel production | API host | production DB |

- Secrets live in the platform env (Vercel, API host, GitHub Actions secrets), never in the repo.
- `.env.example` lists every variable name, with no values.
- Frontend server-only variables: `API_INTERNAL_URL`. Browser-exposed: only `NEXT_PUBLIC_APP_NAME` and similar non-secrets (see the `env-config` skill).
- Production must set `DEMO_MODE`, `DEBUG=false`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`.

## Health check

`GET /api/v1/health` (public, no auth, no data) returns `{"status": "ok", "db": "ok", "crisis_detector": "ok", "gemini": "ok|degraded", "version": "<git sha>"}`.
- **`crisis_detector`** runs the detector on a built-in fixture.
- **`gemini`** reports circuit-breaker state only, without calling Gemini.
- The endpoint returns 200 if DB and detector are ok, even when Gemini is degraded. Point the host's health check and the demo-day uptime monitor at it.

## Deploy targets

DECISION NEEDED ([D-07](../../../../docs/decisions.md#d-07)). Proposed:
- **Vercel** for the frontend (fixed by the PRD);
- **Render** for DRF (ASGI with uvicorn workers; streaming must not be buffered);
- **Neon** for Postgres + pgvector, with the pooled URL for the app and the direct URL for migrations.

Release step: `python manage.py migrate` runs as a pre-deploy command, then `seed_demo --if-empty`.

## Checklist

- [ ] Workflow paths filtered to `ai-action/**`; file kept under `ai-action/ci/` until D-16 is resolved
- [ ] CI mocks Gemini; the `safety` marker runs and is required
- [ ] Secrets only in platform env; `.env.example` updated with names
- [ ] `/api/v1/health` checks DB + detector, returns git SHA
- [ ] Migrations run before the new release serves traffic
