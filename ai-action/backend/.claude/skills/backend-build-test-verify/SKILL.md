---
name: backend-build-test-verify
description: Use when finishing any backend change in AI ACTION, before claiming a task, fix or test is done. Lists the lint, type-check, test and migration-check commands for the DRF backend and requires running them and reading the output.
---

# Backend build / test / verify

**Rule:** you may not say "done", "fixed" or "tests pass" until you have run the commands below in this session and read their output. Quote the summary line (e.g. `142 passed, 0 failed`) in your reply or PR. If a command fails, show the failure and fix it, or report it. Never paper over it.

## Commands

All commands run from `ai-action/backend/` unless noted. Tests need the compose DB running (`config.settings.dev` reads `backend/.env`; default DB is `127.0.0.1:5433`).

| Step | Command | Pass condition |
|---|---|---|
| Local stack | `docker compose up -d --wait db` (from `ai-action/`) | db healthy |
| Install | `uv sync` (CI / host: `uv sync --frozen`) | exits 0 |
| Lint + format | `uv run ruff check . && uv run ruff format --check .` | no findings |
| Type check | `uv run mypy .` | "Success: no issues found" |
| Migrations check | `uv run python manage.py makemigrations --check --dry-run` | "No changes detected" |
| Unit + integration tests | `uv run pytest -q` | 0 failed |
| Safety suites only | `uv run pytest -q -m safety` | 0 failed; crisis recall 100%. Until the first `safety` test lands (T-004+), 0 are selected and pytest exits 5 |
| Django checks | `DJANGO_SETTINGS_MODULE=config.settings.prod SECRET_KEY=… DATABASE_URL=… ALLOWED_HOSTS=… CORS_ALLOWED_ORIGINS=… CSRF_TRUSTED_ORIGINS=… uv run python manage.py check --deploy` (fake values are fine) | "no issues" |
| Dependency audit | `uv run pip-audit` | no unwaived high/critical |
| OpenAPI schema | `uv run python manage.py spectacular --file schema.yml --validate --fail-on-warn` | exits 0 |
| Run the API | `uv run uvicorn config.asgi:application --env-file .env --reload --port 8000 --no-access-log` | `curl -i http://localhost:8000/api/v1/health` → 200 + `X-Request-ID` |

Pass `--no-access-log` to uvicorn: its access log includes query strings. `LOGGING` also silences `uvicorn.access` and `django.server` as a backstop; `RequestIDMiddleware` writes the PII-free access line. The ASGI/WSGI entry points default to **prod** settings (fail closed), so local runs load `.env` via `--env-file`.

## Test markers

- `safety`: CrisisDetector fixtures, crisis-before-LLM ordering, consent gate, isolation matrix, `is_approved` filter. These must **never** be skipped or xfailed.
- `gemini`: tests that call the real API. Skipped by default; run manually with a key. Everything else mocks Gemini.

## What to verify beyond green tests

1. Crisis path: a test asserts the Gemini client mock was **not called** for crisis fixtures.
2. Any new staff-visible endpoint has a role-matrix test (each role → expected status).
3. New migrations reverse cleanly (`migrate <app> <prev>` then forwards).
4. `grep -rn "print(\|logger.*content\|logger.*message" backend/` shows no logged message bodies.

## Checklist

- [ ] Lint, type check, migrations check, tests all run this session; output read
- [ ] `safety` marker suite green
- [ ] No skipped or xfailed safety tests
- [ ] Results (counts) pasted into the PR / task README
