# T-001: Scaffold Next 16 + DRF + Postgres/pgvector; fill real commands

## 1. Header

| Field | Value |
|---|---|
| ID | T-001 |
| Title | Scaffold Next 16 + DRF + Postgres/pgvector; fill real commands |
| Phase | 1 Foundations |
| Area | full-stack · infra |
| Priority | P0 |
| Estimate | 0.5d |
| Depends on | none |
| Blocks | [T-002](../../phase-1-foundations/T-002-deploy-skeleton/README.md), [T-003](../../phase-1-foundations/T-003-ci-pipeline/README.md), [T-004](../../phase-1-foundations/T-004-auth-role-routing/README.md) |
| Owner | unassigned |
| Status | in review |

## 2. Summary

Create the two empty applications and the local database so every later task has somewhere to put code: a Next.js 16 app in `frontend/` (TypeScript, Tailwind, shadcn/ui, Vitest) and a Django 5 + DRF project in `backend/` (settings split, JWT/crypto/AI dependencies installed, ruff, mypy, pytest), plus a `docker-compose.yml` that starts PostgreSQL 16 with pgvector in one command. The `core` app gets the cross-cutting plumbing (request IDs, JSON logs that never contain bodies, the error envelope, a health stub, the OpenAPI schema). Finally the task **replaces every placeholder command** in `CLAUDE.md` and the two `*-build-test-verify` skills with the real, tested commands, so no later task has to guess.

## 3. Why this matters

- **User problem (PRD):** a hackathon team of 3–4 people has 5.5 days; without one agreed scaffold and one set of commands, every task invents its own layout and verification, and the "deploy from day one" plan (PRD §11) fails.
- **Requirements:**
  - [DEL-2](../../../PRD.md#deliverables-for-8-dec): repo README, `.env.example`, one-command setup (this task delivers the scaffold, `.env.example` files and `docker compose up`; T-028 writes the final README and architecture diagram).
  - [NFR-12](../../../PRD.md#7-non-functional-requirements): structured logs with request IDs and no PII.
  - [NFR-13](../../../PRD.md#7-non-functional-requirements): OpenAPI from DRF, one-command Docker Compose setup.
- **Evaluation checklist:** none directly, supporting all four CHK items.
- **Journey:** none directly; every journey (J1–J5) runs on this scaffold.

## 4. User stories / flows

**Happy path (developer)**
1. A teammate clones the repo, goes to `ai-action/`, and runs `docker compose up -d db`. Postgres 16 with pgvector is healthy within ~10 s.
2. In `ai-action/backend/` they run `uv sync`, copy `.env.example` to `.env`, run `uv run python manage.py migrate`, then `uv run uvicorn config.asgi:application --reload --port 8000`.
3. `curl -i http://localhost:8000/api/v1/health` returns `200 {"status":"ok", ...}` with an `X-Request-ID` header.
4. `http://localhost:8000/api/v1/schema/` serves the OpenAPI YAML; `/api/v1/docs/` serves Swagger UI (dev only).
5. In `ai-action/frontend/` they run `npm ci`, copy `.env.example` to `.env.local`, then `npm run dev`; `http://localhost:3000` shows a placeholder "Northbridge University: AI ACTION" landing page.
6. They open `CLAUDE.md` or a `*-build-test-verify` skill and copy a real command (for example `uv run pytest -q -m safety`) that works.

**Failure paths**
1. Database not running: `/api/v1/health` returns `503` with the envelope `{"error":{"code":"service_unavailable",...}}` once T-002 adds the DB check; in this task the stub returns 200 without touching the DB, and `manage.py migrate` fails with a clear connection error.
2. Unknown URL: `GET /api/v1/nope` returns `404 {"error":{"code":"not_found","message":"Not found.","details":{},"request_id":"..."}}`, never Django's HTML page.
3. Unhandled exception in a view: response is `500` envelope with `code: "server_error"`; the log line has the request ID and the exception class, never the request body.
4. A required secret env var missing in prod settings: startup raises `ImproperlyConfigured` naming the variable (not its value).

## 5. Scope / Out of scope

**In scope**
- `frontend/`: `create-next-app` (TypeScript, Tailwind, ESLint, App Router, `src/` dir, import alias `@/*`), shadcn/ui init, Vitest + Testing Library + MSW + jsdom, `npm run typecheck`, `src/env.ts` / `src/env.public.ts` skeletons, a placeholder landing page in the `(public)` group.
- Check whether the installed Next.js version uses `proxy.ts` or `middleware.ts` ([D-06](../../../decisions.md#d-06)) and record the result.
- `backend/`: Django 5 project `config` with `settings/base.py`, `dev.py`, `prod.py`; dependencies DRF, SimpleJWT, drf-spectacular, django-cors-headers, pgvector, psycopg, argon2-cffi, cryptography, google-genai, uvicorn; dev tools ruff, mypy + django-stubs + djangorestframework-stubs, pytest-django (markers `safety`, `gemini`), pip-audit.
- `core` app: request-ID middleware, JSON log formatter, error-envelope exception handler, `/api/v1/health` stub, `/api/v1/schema/` and dev-only `/api/v1/docs/`.
- `ai-action/docker-compose.yml` with `pgvector/pgvector:pg16` (plus optional `api` and `web` services behind a profile).
- `backend/.env.example`, `frontend/.env.example` (names and dummy values only).
- Replace all placeholder commands in `CLAUDE.md`, `backend/.claude/skills/backend-build-test-verify/SKILL.md` and `frontend/.claude/skills/frontend-build-test-verify/SKILL.md`.

**Out of scope**
- Deploying anything, the Next.js API proxy route, full health checks → [T-002](../../phase-1-foundations/T-002-deploy-skeleton/README.md)
- CI workflow (and the `TODO: confirm in T-001` lines inside `backend/.claude/skills/ci-cd-pipeline/SKILL.md`, which describe CI steps) → [T-003](../../phase-1-foundations/T-003-ci-pipeline/README.md)
- `accounts.User`, login, `proxy.ts` route guard logic, portal layouts → [T-004](../../phase-1-foundations/T-004-auth-role-routing/README.md)
- RLS context middleware and DB roles → T-005; `core/crypto.py` → T-006; seed command → T-007
- Gemini client `core/ai/gemini.py` → T-011 (only the `google-genai` dependency is installed here)

## 6. Technical design

### Data model

No domain models. Two infrastructure points:
- `AUTH_USER_MODEL = "accounts.User"` is **not** set here (T-004 creates the custom user before the first real migration). To avoid the "custom user model after first migrate" trap, T-001 does **not** run Django's built-in `auth` migrations against a shared DB; local `migrate` is fine because developers will `docker compose down -v` once T-004 lands. Note this in the PR.
- The pgvector extension is enabled later by a migration in the `rag` app (T-009, `VectorExtension()`); the `pgvector/pgvector:pg16` image only makes it available.

Settings layout:

| File | Contents |
|---|---|
| `backend/config/settings/base.py` | apps (`rest_framework`, `drf_spectacular`, `corsheaders`, `core`), middleware order, `DATABASES` from `DATABASE_URL` (psycopg 3), `ATOMIC_REQUESTS=True`, `CONN_MAX_AGE=60`, `CONN_HEALTH_CHECKS=True`, `PASSWORD_HASHERS` with Argon2 first, `REST_FRAMEWORK` (default permission `IsAuthenticated`, exception handler `core.errors.envelope_exception_handler`, schema class `drf_spectacular.openapi.AutoSchema`), `SPECTACULAR_SETTINGS`, `LOGGING` (JSON formatter) |
| `backend/config/settings/dev.py` | `DEBUG=True`, `ALLOWED_HOSTS=["localhost","127.0.0.1"]`, `CORS_ALLOWED_ORIGINS=["http://localhost:3000"]`, Swagger UI enabled |
| `backend/config/settings/prod.py` | `DEBUG=False`; required env via `core.env.require("NAME")` (fails fast): `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`; `SECURE_SSL_REDIRECT`, `SECURE_PROXY_SSL_HEADER`, HSTS, secure cookies |

Middleware order (base): `SecurityMiddleware`, `core.middleware.request_id.RequestIDMiddleware`, `CorsMiddleware`, `CommonMiddleware`, `CsrfViewMiddleware`, `AuthenticationMiddleware` (later), `XFrameOptionsMiddleware`. T-005 inserts `core.middleware.rls.RLSContextMiddleware` after authentication.

### API contract

**`GET /api/v1/health`** (public, `AllowAny`, no auth, no data). Stub in this task; T-002 adds the DB, detector and Gemini-breaker checks.

Request: no body.

Response `200`:
```json
{"status": "ok", "version": "dev"}
```
`version` comes from env `GIT_SHA` (default `"dev"`).

**`GET /api/v1/schema/`** (public in dev; in prod restrict to `IsSystemAdmin` once T-004 lands, or leave public since it holds no data; record the choice in the PR). Returns OpenAPI 3 YAML generated by drf-spectacular.

**`GET /api/v1/docs/`**: Swagger UI, only mounted when `DEBUG=True`.

Error envelope produced by `core.errors.envelope_exception_handler` for every non-2xx:
```json
{"error": {"code": "not_found", "message": "Not found.", "details": {}, "request_id": "req_6f1c2a9e4b7d4c55"}}
```

| Status | `code` | When |
|---|---|---|
| 400 | `validation_error` | serializer errors; `details` lists field names + messages, never the submitted value |
| 401 | `not_authenticated` | no/invalid credentials |
| 403 | `permission_denied` | DRF permission failure |
| 404 | `not_found` | `Http404` / unknown route (via `handler404` returning the envelope as JSON for `/api/` paths) |
| 405 | `method_not_allowed` | wrong method |
| 429 | `throttled` | throttles (T-004) |
| 500 | `server_error` | anything unhandled; message is fixed "Something went wrong." |

### Frontend

| Route | Group | File | Component type |
|---|---|---|---|
| `/` | `(public)` | `frontend/src/app/(public)/page.tsx` | Server Component, static placeholder heading "Northbridge University: AI ACTION" and a link to `/login` (page arrives in T-004) |
| root layout | — | `frontend/src/app/layout.tsx` | Server Component; `<html lang="en">`, Tailwind globals, skip link "Skip to main content" |
| not found | — | `frontend/src/app/not-found.tsx` | Server Component, friendly copy |
| error | — | `frontend/src/app/error.tsx` | Client Component (required by Next), friendly copy, no stack trace |
| loading | `(public)` | `frontend/src/app/(public)/loading.tsx` | simple text skeleton |

Other files: `components.json` (shadcn), `src/components/ui/button.tsx` (first shadcn component, proves the setup), `src/lib/utils.ts` (`cn`), `src/env.ts` (`import "server-only"`, zod schema for `API_INTERNAL_URL`), `src/env.public.ts` (`NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_DEMO_MODE`, `NEXT_PUBLIC_CAMPUS_SECURITY_TEL`), `vitest.config.mts`, `src/test/setup.ts`, `src/test/msw/{handlers,server}.ts`, empty `src/test/safety/` with a `README` line in the first test file explaining its purpose.

`package.json` scripts: `dev`, `build`, `start`, `lint` (`eslint .`), `typecheck` (`tsc --noEmit`), `test` (`vitest`).

### AI / RAG

Not applicable: this task only installs `google-genai`; no prompt, retrieval or model call is written until T-009/T-011.

### Sequence

```mermaid
sequenceDiagram
  participant Dev as Developer
  participant DC as docker compose
  participant API as DRF (uvicorn)
  participant MW as RequestIDMiddleware
  participant EH as envelope_exception_handler
  Dev->>DC: docker compose up -d db
  DC-->>Dev: pgvector/pgvector:pg16 healthy
  Dev->>API: GET /api/v1/health
  API->>MW: assign request_id (or reuse valid X-Request-ID)
  MW->>API: request.request_id set
  API-->>Dev: 200 {"status":"ok","version":"dev"} + X-Request-ID
  Dev->>API: GET /api/v1/unknown
  API->>EH: Http404
  EH-->>Dev: 404 {"error":{"code":"not_found",...,"request_id"}}
```

## 7. Implementation steps

1. [ ] Frontend scaffold: in `ai-action/` run `npx create-next-app@latest frontend --ts --tailwind --eslint --app --src-dir --import-alias "@/*"`; delete the demo content in `frontend/src/app/page.tsx` and move the landing page to `frontend/src/app/(public)/page.tsx`.
2. [ ] Record the Next.js version (`npx next --version`) and check the route-guard convention: create a throwaway `frontend/src/proxy.ts` exporting `export function proxy() {}` with `export const config = { matcher: ["/__probe"] }`, run `npm run build`, and check the build output lists the proxy. If it doesn't, the installed version still uses `middleware.ts`. Delete the probe, and write the result (version + file name) in the PR and in the T-004 README section 14. The `docs/decisions.md` D-06 entry is updated to DECIDED in the same PR.
3. [ ] `npx shadcn@latest init` (neutral base colour, CSS variables) → `frontend/components.json`, `frontend/src/lib/utils.ts`; add `button` → `frontend/src/components/ui/button.tsx`.
4. [ ] Install test tooling: `npm i -D vitest @vitejs/plugin-react jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom msw vite-tsconfig-paths`; create `frontend/vitest.config.mts` (environment `jsdom`, setup file, `tsconfigPaths()`), `frontend/src/test/setup.ts` (jest-dom, MSW `server.listen({ onUnhandledRequest: "error" })`), `frontend/src/test/msw/handlers.ts`, `frontend/src/test/msw/server.ts`.
5. [ ] Add scripts `typecheck` and `test` to `frontend/package.json`; install `zod` and `server-only`; create `frontend/src/env.ts` and `frontend/src/env.public.ts`.
6. [ ] Write `frontend/src/app/(public)/page.test.tsx` (landing heading renders) and `frontend/src/test/msw/handlers.test.ts` (an unhandled request errors).
7. [ ] Create `frontend/.env.example` with `API_INTERNAL_URL=http://localhost:8000`, `NEXT_PUBLIC_APP_NAME=Northbridge University`, `NEXT_PUBLIC_DEMO_MODE=true`, `NEXT_PUBLIC_CAMPUS_SECURITY_TEL=` (comment: demo number per D-26). Confirm `.env*` (except `.env.example`) is gitignored.
8. [ ] Backend tool choice: **uv** (one lockfile `uv.lock` for app + dev groups, `uv sync --frozen` is reproducible and ~10× faster than pip in CI, `uv run` avoids venv activation mistakes on Windows and Linux). If the API host build image lacks uv, its build command is `pip install uv && uv sync --frozen --no-dev`. Record this justification in the PR.
9. [ ] `cd backend && uv init --app --python 3.12`, then `uv add "django>=5.1,<6" djangorestframework djangorestframework-simplejwt drf-spectacular django-cors-headers pgvector "psycopg[binary]" argon2-cffi cryptography google-genai "uvicorn[standard]"` and `uv add --dev ruff mypy django-stubs djangorestframework-stubs pytest pytest-django pip-audit`.
10. [ ] `uv run django-admin startproject config .`; split settings into `backend/config/settings/{__init__,base,dev,prod}.py`; point `manage.py`, `config/asgi.py`, `config/wsgi.py` at `config.settings.dev` by default (`DJANGO_SETTINGS_MODULE` overrides).
11. [ ] Create `backend/core/env.py` with `require(name: str) -> str` raising `ImproperlyConfigured(f"Missing required env var {name}")`.
12. [ ] `uv run python manage.py startapp core`; add `backend/core/middleware/__init__.py` and `backend/core/middleware/request_id.py` (accept incoming `X-Request-ID` only if it matches `^[A-Za-z0-9_-]{8,64}$`, else generate `req_<uuid4 hex[:16]>`; set `request.request_id`, response header, and a `contextvars` var for logging).
13. [ ] `backend/core/logging.py`: `JsonFormatter` emitting `ts, level, logger, msg, request_id, path, method, status, duration_ms`; an allowlist of `extra` keys so arbitrary fields (bodies, emails) are dropped. Wire it in `LOGGING` in `base.py`; add a one-line access log in `RequestIDMiddleware`.
14. [ ] `backend/core/errors.py`: `envelope_exception_handler` as in the `error-handling` skill, plus `core.views.api_not_found` set as `handler404` for `/api/` paths.
15. [ ] `backend/core/views.py`: `HealthView` (`AllowAny`, `authentication_classes = []`); `backend/core/urls.py`; `backend/config/urls.py` mounting `api/v1/` → `core.urls`, `api/v1/schema/` → `SpectacularAPIView`, and `api/v1/docs/` → `SpectacularSwaggerView` only if `settings.DEBUG`.
16. [ ] `backend/pyproject.toml`: `[tool.ruff]` (line length 100, rules `E,F,I,B,UP,S,DJ`), `[tool.mypy]` with `plugins = ["mypy_django_plugin.main", "mypy_drf_plugin.main"]` and `[tool.django-stubs] django_settings_module = "config.settings.dev"`, `[tool.pytest.ini_options]` with `DJANGO_SETTINGS_MODULE`, `addopts = "-m 'not gemini' --strict-markers"`, and `markers = ["safety: safety-critical suite, never skipped", "gemini: calls the real Gemini API, manual only"]`.
17. [ ] `backend/conftest.py` with an autouse fixture that fails any test making a real network call to `generativelanguage.googleapis.com` (monkeypatch `socket.create_connection` for that host) unless marked `gemini`.
18. [ ] Tests in `backend/core/tests/test_health.py`, `test_request_id.py`, `test_errors.py`, `test_logging.py` (see section 9).
19. [ ] `backend/.env.example`: `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `DATABASE_URL=postgres://postgres:postgres@localhost:5432/ai_action`, `DATABASE_URL_MIGRATIONS` (used from T-005), `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, `JWT_SIGNING_KEY`, `FIELD_ENCRYPTION_MASTER_KEY`, `AUDIT_HMAC_KEY`, `GEMINI_API_KEY`, `DEMO_MODE`, `DEMO_PASSWORD`, `GIT_SHA`, each with an empty or obviously fake value and a one-line comment.
20. [ ] `ai-action/docker-compose.yml`: service `db` (`pgvector/pgvector:pg16`, env `POSTGRES_DB=ai_action`, `POSTGRES_PASSWORD=postgres`, port `5432:5432`, named volume `pgdata`, healthcheck `pg_isready -U postgres`); services `api` (builds `backend/`, runs `uv run uvicorn config.asgi:application --host 0.0.0.0`) and `web` (`npm run dev`) under `profiles: ["full"]`, so `docker compose up -d db` is the default and `docker compose --profile full up` runs all three. Add `backend/Dockerfile` (python:3.12-slim + uv) for the `api` service.
21. [ ] Run every command in section 10 and read the output.
22. [ ] **Fill the real commands (deliverable):**
    - in `ai-action/CLAUDE.md`, replace every `TODO: fill after scaffolding (task T-001)` (the intro line and the four table rows: local stack up, backend lint/types/tests, migrations check, frontend lint/typecheck/tests/build) with the commands verified in step 21. Leave the `T-007` and `T-025` rows untouched;
    - in `backend/.claude/skills/backend-build-test-verify/SKILL.md`, replace every `TODO: confirm in T-001` in the commands table with the real command, rename the heading "Commands (placeholders)" to "Commands", and delete the "They don't exist yet" notice;
    - in `frontend/.claude/skills/frontend-build-test-verify/SKILL.md`, do the same for every `TODO: confirm in T-001` row (leave the E2E row's `TODO: confirm in T-025`).
23. [ ] Update `backend/README.md` and `frontend/README.md` to remove the "No code yet" notices and add a 5-line quick-start each.

## 8. Acceptance criteria

1. **AC1:** From a clean clone, `docker compose up -d db` (in `ai-action/`) brings up a healthy `pgvector/pgvector:pg16` container; `docker compose ps` shows `healthy`.
2. **AC2:** `uv run python manage.py check` and `uv run python manage.py migrate` succeed against the compose DB using `backend/.env.example` values.
3. **AC3:** `GET /api/v1/health` returns `200` JSON `{"status":"ok","version":...}` with an `X-Request-ID` header (`test_health_returns_ok`).
4. **AC4:** `GET /api/v1/schema/` returns a valid OpenAPI document; `uv run python manage.py spectacular --file schema.yml --validate` exits 0.
5. **AC5:** An unknown `/api/v1/...` path returns the `404` error envelope with a `request_id` that equals the `X-Request-ID` header; an unhandled exception returns the `500` envelope (`test_unknown_api_path_returns_404_envelope`, `test_unhandled_exception_returns_500_envelope`).
6. **AC6:** Log output is one JSON object per line with `request_id`; a test posting a body containing `"I feel overwhelmed"` and `priya@example.ac.uk` finds neither string in captured logs (`test_logs_never_contain_request_body`).
7. **AC7:** `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy .`, `uv run pytest -q` and `uv run pip-audit` all pass; `uv run pytest -q -m safety` runs (0 tests selected is acceptable at this stage) and `--strict-markers` rejects an unknown marker.
8. **AC8:** `npm run lint`, `npm run typecheck`, `npm test -- --run` and `npm run build` pass in `frontend/`; the landing page renders at `/`.
9. **AC9:** The installed Next.js version and whether it uses `proxy.ts` or `middleware.ts` is written in the PR and D-06 in `docs/decisions.md` is updated accordingly.
10. **AC10:** `grep -rn "TODO: fill after scaffolding (task T-001)" CLAUDE.md` returns nothing, and `grep -rn "TODO: confirm in T-001" backend/.claude/skills/backend-build-test-verify/SKILL.md frontend/.claude/skills/frontend-build-test-verify/SKILL.md` returns nothing; every command written there was run in this task and its output read.
11. **AC11:** `backend/.env.example` and `frontend/.env.example` exist, list every variable named in section 7, and contain no real secret.

## 9. Test plan

- **Unit (backend, `backend/core/tests/`):**
  - `test_request_id_generated_when_absent`: response carries `X-Request-ID` matching `^req_[0-9a-f]{16}$`.
  - `test_request_id_reused_when_valid`: incoming `X-Request-ID: abc12345XYZ` is echoed.
  - `test_request_id_rejected_when_malformed`: incoming `X-Request-ID: <script>` is replaced with a generated one.
  - `test_json_formatter_drops_unknown_extra_keys`: `logger.info("x", extra={"email": "a@b"})` output has no `email`.
  - `test_logs_never_contain_request_body`: POST to a test-only view with a synthetic disclosure; `caplog` text contains neither the phrase nor the email.
  - `test_validation_error_details_do_not_echo_values`: a serializer error for `{"text": "secret phrase"}` has `details.text` messages but not `"secret phrase"`.
- **Integration (API):**
  - `test_health_returns_ok`: 200, `status == "ok"`, `version` present, no auth needed.
  - `test_schema_endpoint_serves_openapi`: 200, body starts with `openapi:`.
  - `test_docs_not_mounted_when_debug_false` (override settings): `/api/v1/docs/` → 404 envelope.
  - `test_unknown_api_path_returns_404_envelope`: envelope shape and `request_id` equals header.
  - `test_unhandled_exception_returns_500_envelope`: a test-only view raises `RuntimeError("boom")`; body has `code == "server_error"` and does not contain `boom`.
  - `test_prod_settings_fail_fast_without_secret_key`: importing `config.settings.prod` with `SECRET_KEY` unset raises `ImproperlyConfigured`.
- **Component (frontend):**
  - `it("renders the landing heading with the institution name")` in `src/app/(public)/page.test.tsx`.
  - `it("fails on unhandled network requests")` in `src/test/msw/handlers.test.ts` (proves MSW is wired with `onUnhandledRequest: "error"`).
- **Safety fixtures:** not applicable to this task; the `safety` marker is registered so T-004/T-005/T-006/T-008 can use it.

## 10. Verification / demo steps

Commands (these are the ones this task writes into `CLAUDE.md` and the `backend-build-test-verify` / `frontend-build-test-verify` skills; adjust there if the verified form differs):

```bash
# ai-action/
docker compose up -d db && docker compose ps
# ai-action/backend/
uv sync
uv run ruff check . && uv run ruff format --check .
uv run mypy .
uv run python manage.py makemigrations --check --dry-run
uv run pytest -q
uv run pytest -q -m safety
uv run pip-audit
uv run python manage.py spectacular --file schema.yml --validate
uv run uvicorn config.asgi:application --reload --port 8000
curl -i http://localhost:8000/api/v1/health
curl -i http://localhost:8000/api/v1/does-not-exist
# ai-action/frontend/
npm ci && npm run lint && npm run typecheck && npm test -- --run && npm run build
npm run dev   # open http://localhost:3000
```

Click-path: open `http://localhost:3000`, see the Northbridge University placeholder; open `http://localhost:8000/api/v1/docs/` and see the Swagger UI with the health endpoint. Demo accounts (Priya, Tom, Dr Shah, Sam, Alex, the Director, the platform admin) do not exist yet; they arrive with T-004/T-007.

**What to show judges:** not shown live. In the final pitch (T-028), mention "one command brings up the stack" and show `/api/v1/schema/` as the typed contract (NFR-13).

## 11. Safety, privacy & GDPR notes

- **Consent:** no student data exists yet; nothing to gate.
- **Audit events:** none written in this task (`audit.record` arrives in T-006).
- **Encryption and retention:** not applicable yet; `cryptography` is installed for T-006. `FIELD_ENCRYPTION_MASTER_KEY` and `AUDIT_HMAC_KEY` appear in `.env.example` as names with fake placeholder values only.
- **Never logged:** request and response bodies, query strings containing free text, cookies, `Authorization` headers, emails, names. The JSON formatter uses an allowlist of fields, so new code cannot accidentally add them via `extra=`.
- **Secrets:** none committed; `.env`, `.env.local` gitignored; no secret uses a `NEXT_PUBLIC_` prefix.
- **Ponytail-exempt parts:** the "no bodies in logs" rule (logging PII would breach never-do rule 5) and input validation in the error handler (never echo submitted values) are built fully and tested.

## 12. Ponytail guidance

- **Simplest acceptable implementation for the demo:** stock `create-next-app` and `startproject` output, one settings split, a 30-line JSON formatter, a 20-line middleware, the exception handler from the `error-handling` skill verbatim. No custom CLI wrappers, Makefiles or task runners: the commands in `CLAUDE.md` are the interface.
- **Allowed shortcuts:**
  - Single `Dockerfile` for local `api` only, not production-hardened: `# ponytail: dev-only image, no multi-stage build; harden in T-026 if the host uses Docker`.
  - `GIT_SHA` read from env rather than computed: `# ponytail: version from env GIT_SHA; set by host build in T-002`.
  - No error-tracking SDK (Sentry etc.): `# ponytail: logs only, no error tracker; add Sentry if NFR-12 gets time after GATE-3`.
- **Not allowed (exempt):** crisis screening/banner, consent gates, audit logging, field encryption, permission checks, the `is_approved` filter, input validation. Task-specific: do not weaken the no-body logging allowlist, do not make `DEFAULT_PERMISSION_CLASSES` `AllowAny`, do not mount Swagger UI in prod, do not put any secret in `NEXT_PUBLIC_*`.

## 13. Skills to load / Agent to review

- **Skills to load:** `ponytail`, `backend-build-test-verify`, `frontend-build-test-verify`, `api-design`, `error-handling`, `database-migrations`, `nextjs-patterns`, `env-config`, `component-testing`, `css-standards`, `documentation`, `self-review-checklist`, `git-commit`, `create-pull-request`, `ponytail-review`.
- **Agent to review:** `backend-code-reviewer`, `frontend-code-reviewer`, `security-reviewer` (logging and env handling).

## 14. Risks / open questions / decisions needed

- Risk: custom user model added after the first migration breaks `auth` migrations. Mitigation: T-001 adds no models; T-004 lands `accounts.User` with `AUTH_USER_MODEL` before any shared or deployed DB is migrated; developers reset local volumes once.
- Risk: Windows developers hit path or line-ending issues with uv and Docker. Mitigation: `.gitattributes` with `* text=auto eol=lf`; all commands run in Git Bash or WSL.
- Risk: latest `create-next-app` defaults change (e.g. Turbopack flags, ESLint flat config). Mitigation: record the exact Next.js version in the PR; commands in `CLAUDE.md` are the verified ones.
- Decision: [D-06](../../../decisions.md#d-06) `proxy.ts` vs `middleware.ts`, confirmed by step 2 of this task.
- Decision: [D-07](../../../decisions.md#d-07) hosting affects whether the host can run uv natively (Render can via build command); T-002 confirms.
- Decision: [D-09](../../../decisions.md#d-09) Tailwind + shadcn/ui is DECIDED and used here.
- Open: whether `/api/v1/schema/` is public in production. Proposed: public (no data), Swagger UI dev-only.

## 15. Definition of done

- [ ] All acceptance criteria met, with evidence recorded in the PR
- [ ] Tests in the test plan written and passing (build-test-verify commands run, output read)
- [ ] Review agent run: no high-severity findings open
- [ ] `self-review-checklist` run (incl. `ponytail-review` pass)
- [ ] Status updated here and on the board; `docs/session-notes.md` updated
- [ ] No `TODO: fill after scaffolding (task T-001)` left in `CLAUDE.md`; no `TODO: confirm in T-001` left in either `*-build-test-verify` skill
- [ ] D-06 in `docs/decisions.md` updated with the verified Next.js version and file convention
- [ ] `docker compose up -d db` + quick-start verified on a second machine (or a fresh clone)
