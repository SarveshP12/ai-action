# T-002: Deploy skeleton day 1 (Vercel + API host + DB), health check

## 1. Header

| Field | Value |
|---|---|
| ID | T-002 |
| Title | Deploy skeleton day 1 (Vercel + API host + DB), health check |
| Phase | 1 Foundations |
| Area | infra |
| Priority | P0 |
| Estimate | 0.5d |
| Depends on | [T-001](../../phase-1-foundations/T-001-scaffold/README.md) |
| Blocks | [T-026](../../phase-4-safety-deploy-demo/T-026-production-deploy-hardening/README.md) |
| Owner | unassigned |
| Status | todo |

## 2. Summary

Put the bare T-001 scaffold on the internet on day 1: the Next.js app on Vercel, the DRF API on Render (ASGI via uvicorn), and Postgres 16 with pgvector on Neon. The browser only ever talks to the Vercel origin; a Next.js route handler proxies `/api/v1/*` to DRF so JWT cookies stay first-party and SSE chat streams pass through unbuffered. Afterwards anyone can open the public URL, hit `/api/v1/health` and see the DB, CrisisDetector and Gemini status plus the deployed git SHA, and every later task deploys by merging.

## 3. Why this matters

- **User problem (PRD):** PRD §11 lists "deployment config issues (CORS, cookies across domains)" as a medium risk and mitigates it by deploying the skeleton on day 1 with an API proxy through Next.js. If this slips, GATE-1 (deployed login + 403 on 3 Dec) cannot be met.
- **Requirements:**
  - [GATE-1](../../../PRD.md#gates): 3 Dec EOD, deployed login + role routing, student 403 on `/staff/*`, hosting locked (this task supplies the deployed URL and locks hosting; T-004 supplies login and the 403).
  - [NFR-11](../../../PRD.md#7-non-functional-requirements): reliability, health-check endpoint for demo day.
- **Evaluation checklist:** none directly, supporting (every CHK demo runs on this deploy).
- **Journey:** all journeys J1–J5 are demoed on this URL; J1 depends on unbuffered SSE through the proxy.

## 4. User stories / flows

**Happy path**
1. A developer merges to `main`. Vercel builds `ai-action/frontend`; Render builds `ai-action/backend`, runs migrations against Neon's **direct** URL in the pre-deploy step, then starts uvicorn.
2. The platform admin (or a judge) opens `https://<app>.vercel.app/api/v1/health`. The Next.js proxy forwards to Render; the response is `200 {"status":"ok","db":"ok","crisis_detector":"pending","gemini":"pending","version":"<sha>"}` with `X-Request-ID` and `X-Robots-Tag: noindex`.
3. Render's own health check polls `https://<api>.onrender.com/api/v1/health` and marks the service healthy.
4. With `SSE_SMOKE_ENABLED=true`, a developer runs `curl -N https://<app>.vercel.app/api/v1/dev/sse-smoke` and sees five `tick` events arrive about one second apart, proving neither Vercel nor Render buffers the stream ([D-19](../../../decisions.md#d-19)).
5. Once T-004 lands, Priya logs in on the Vercel URL; the `access`/`refresh` cookies are set on the Vercel domain (first-party) because the proxy passes `Set-Cookie` through.

**Failure paths**
1. Neon unreachable: health returns `503` with `{"status":"degraded","db":"error",...}`; Render marks the instance unhealthy; the frontend still renders static pages (and, once T-008 lands, the static crisis banner).
2. Gemini circuit breaker open (after T-011): health stays `200` with `"gemini":"degraded"`; this is expected and must not fail the deploy.
3. API down or cold-starting: the proxy returns `502 {"error":{"code":"upstream_unavailable","message":"The service is starting up. Please retry.","details":{},"request_id":"..."}}` after a 15 s connect timeout, never an HTML error page.
4. A direct browser call from another origin to the Render URL: CORS rejects it (only the Vercel origin and localhost are allowed).
5. A forged `API_INTERNAL_URL` in a `NEXT_PUBLIC_*` variable: forbidden by the env allowlist; `src/env.ts` reads it server-only.

## 5. Scope / Out of scope

**In scope**
- Vercel project (root directory `ai-action/frontend`), Render web service (root directory `ai-action/backend`), Neon project with pgvector available; pooled URL for the app, direct URL for migrations.
- `frontend/src/app/api/v1/[...path]/route.ts` proxy: streams bodies (incl. SSE) unbuffered, forwards cookies and `X-CSRFToken`, adds `X-Request-ID`, sets `X-Robots-Tag: noindex`.
- `API_INTERNAL_URL` server-only; prod `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`.
- Full `GET /api/v1/health`.
- Dev-only SSE smoke endpoint `GET /api/v1/dev/sse-smoke`, gated by env.
- Record [D-07](../../../decisions.md#d-07) and [D-08](../../../decisions.md#d-08) as DECIDED; record the D-19 host-streaming result.

**Out of scope**
- Login, cookies' content and CSRF token issuance → [T-004](../../phase-1-foundations/T-004-auth-role-routing/README.md) (this task only proves cookies and the CSRF header pass through)
- Separate DB roles for RLS (owner vs app) → [T-005](../../phase-1-foundations/T-005-departments-tenant-isolation/README.md)
- The real CrisisDetector fixture check inside health → T-008 (health shows `"pending"` until then)
- Gemini client and circuit breaker → T-011 (health shows `"pending"` until then)
- CI → [T-003](../../phase-1-foundations/T-003-ci-pipeline/README.md); demo-day hardening, uptime monitor, seeding prod, disabling the smoke endpoint → [T-026](../../phase-4-safety-deploy-demo/T-026-production-deploy-hardening/README.md)
- Custom domain (not needed with the proxy)

## 6. Technical design

### Data model

No new models. Infrastructure:

| Item | Value |
|---|---|
| Neon project | region closest to Render (e.g. `aws-eu-west-2` / London if Render region is Frankfurt or close) |
| Database | `ai_action` |
| App URL | `DATABASE_URL` = Neon **pooled** connection string (`-pooler` host, PgBouncer transaction mode), `sslmode=require` |
| Migration URL | `DATABASE_URL_MIGRATIONS` = Neon **direct** connection string |
| pgvector | available on Neon; created by the `rag` migration in T-009 (`VectorExtension()`). This task checks `SELECT name FROM pg_available_extensions WHERE name='vector'` returns a row |
| Django DB settings (prod) | `CONN_MAX_AGE=60`, `CONN_HEALTH_CHECKS=True`, `ATOMIC_REQUESTS=True`, `DISABLE_SERVER_SIDE_CURSORS=True` (required with PgBouncer transaction pooling) |

### API contract

**`GET /api/v1/health`** (public, `AllowAny`, no authentication classes, returns no user data).

Request: no body.

Response `200` (DB ok and detector ok or pending):
```json
{"status": "ok", "db": "ok", "crisis_detector": "pending", "gemini": "pending", "version": "3f9c2ab"}
```
After T-008/T-011: `"crisis_detector": "ok"` (detector run on a built-in fixture: one CRISIS and one CLEAR phrase must classify correctly) and `"gemini": "ok" | "degraded"` (circuit-breaker state only; Gemini is never called).

Response `503` (DB down or detector failing its fixture):
```json
{"status": "degraded", "db": "error", "crisis_detector": "ok", "gemini": "pending", "version": "3f9c2ab"}
```
Health deliberately returns its own shape (not the error envelope) so uptime monitors can read component status; the `X-Request-ID` header is still set.

**`GET /api/v1/dev/sse-smoke`** (public, mounted only when env `SSE_SMOKE_ENABLED=true`; otherwise 404 envelope). Returns `text/event-stream`:
```
event: tick
data: {"n": 1, "ts": "2026-12-03T14:00:01Z"}

event: tick
data: {"n": 2, "ts": "2026-12-03T14:00:02Z"}
...
event: done
data: {}
```
Headers: `Cache-Control: no-cache`, `X-Accel-Buffering: no`. Implemented as an async generator in `StreamingHttpResponse` under ASGI.

**Proxy errors** (from the Next.js route handler, same envelope):

| Status | `code` | When |
|---|---|---|
| 502 | `upstream_unavailable` | connect error / timeout to `API_INTERNAL_URL` |
| 405 | `method_not_allowed` | method other than GET/POST/PUT/PATCH/DELETE/OPTIONS |

### Frontend

`frontend/src/app/api/v1/[...path]/route.ts` (Route Handler, Node.js runtime):
- `export const runtime = "nodejs"; export const dynamic = "force-dynamic"; export const maxDuration = 60;`
- One `handler(req, { params })` exported as `GET, POST, PUT, PATCH, DELETE, OPTIONS`. Next 16 `params` is a Promise: `const { path } = await params`.
- Builds `${env.API_INTERNAL_URL}/api/v1/${path.join("/")}${search}`; preserves the trailing slash policy of DRF.
- **Request headers forwarded (allowlist):** `cookie`, `content-type`, `accept`, `x-csrftoken`, `origin`, `referer`, `user-agent`, `x-request-id` (generated `req_<16 hex>` with `crypto.randomUUID()` if absent or malformed). Adds `x-forwarded-for` (from the incoming request) and `x-forwarded-proto: https`. Everything else, including `host` and `authorization`, is dropped.
- Body: `req.body` streamed with `duplex: "half"` for non-GET methods; never read into memory, never logged.
- **Response:** `new Response(upstream.body, { status, headers })`, so SSE chunks pass straight through. Copies upstream headers except hop-by-hop (`connection`, `keep-alive`, `transfer-encoding`, `upgrade`, `proxy-*`, `te`, `trailer`) and `content-encoding`/`content-length` (Node fetch has already decompressed). Each `Set-Cookie` is forwarded individually via `upstream.headers.getSetCookie()`. Adds `X-Robots-Tag: noindex`, `X-Request-ID`, and `Cache-Control: no-store` if upstream set none.
- Never adds credentials of its own, never caches, never logs bodies (logs `method`, `path` template, `status`, `duration_ms`, `request_id` only).

`frontend/src/env.ts` (server-only, from T-001) validates `API_INTERNAL_URL`. No page or component changes; no loading/empty/error UI is needed because the route returns JSON envelopes that pages (from T-004 on) map by `code`.

### AI / RAG

Not applicable: the health check reports the Gemini circuit-breaker state only once T-011 builds it, and never calls Gemini.

### Sequence

```mermaid
sequenceDiagram
  participant B as Browser
  participant V as Next.js on Vercel (route.ts)
  participant R as DRF on Render (uvicorn ASGI)
  participant N as Neon Postgres (pooled)
  B->>V: GET /api/v1/health (same origin)
  V->>V: add X-Request-ID, allowlist headers
  V->>R: GET {API_INTERNAL_URL}/api/v1/health
  R->>N: SELECT 1
  N-->>R: 1
  R->>R: detector fixture check (pending until T-008), breaker state (pending until T-011)
  R-->>V: 200 JSON + X-Request-ID
  V-->>B: 200 JSON + X-Robots-Tag: noindex
  B->>V: GET /api/v1/dev/sse-smoke
  V->>R: proxy (streamed)
  loop 5 ticks, 1 s apart
    R-->>V: event: tick
    V-->>B: event: tick (not buffered)
  end
  R-->>V: event: done
  V-->>B: event: done
```

```mermaid
flowchart LR
  GH[git push main] --> VB[Vercel build ai-action/frontend]
  GH --> RB[Render build: pip install uv && uv sync --frozen --no-dev]
  RB --> PD[Pre-deploy: DATABASE_URL=$DATABASE_URL_MIGRATIONS uv run python manage.py migrate]
  PD --> ST[Start: uv run uvicorn config.asgi:application --host 0.0.0.0 --port $PORT --proxy-headers]
  ST --> HC[Render health check /api/v1/health]
```

## 7. Implementation steps

1. [ ] Neon: create project + database `ai_action`; copy the pooled and direct connection strings into a password manager (never the repo). Run `SELECT name FROM pg_available_extensions WHERE name='vector';` and record the result in the PR.
2. [ ] `backend/config/settings/prod.py`: read `DATABASE_URL`; set `DISABLE_SERVER_SIDE_CURSORS=True`, `CONN_MAX_AGE=60`, `CONN_HEALTH_CHECKS=True`; `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS` from comma-separated env via `core.env.require`; `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`; `CORS_ALLOW_CREDENTIALS = True`; never `CORS_ALLOW_ALL_ORIGINS`.
3. [ ] `backend/core/health.py`: functions `check_db()` (`connection.cursor().execute("SELECT 1")`), `check_crisis_detector()` (returns `"pending"` if the `safety` app is not installed, `apps.is_installed("safety")`; T-008 replaces the body with the fixture check), `check_gemini()` (returns `"pending"` until `core.ai.gemini` exists; T-011 replaces it with breaker state). Update `backend/core/views.py` `HealthView` to compose them and pick 200/503.
4. [ ] `backend/core/views_dev.py`: async `sse_smoke(request)` returning `StreamingHttpResponse(gen(), content_type="text/event-stream")` with `asyncio.sleep(1)` between five ticks; mount in `backend/core/urls.py` only `if settings.SSE_SMOKE_ENABLED` (env, default `False`).
5. [ ] Tests in `backend/core/tests/test_health.py` and `backend/core/tests/test_sse_smoke.py` (section 9).
6. [ ] `backend/render.yaml` (Blueprint): web service, `rootDir: ai-action/backend`, `runtime: python`, build `pip install uv && uv sync --frozen --no-dev`, `preDeployCommand: DATABASE_URL=$DATABASE_URL_MIGRATIONS uv run python manage.py migrate --noinput`, start `uv run uvicorn config.asgi:application --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips "*"`, `healthCheckPath: /api/v1/health`, env vars listed with `sync: false` (values entered in the dashboard). `GIT_SHA` from `RENDER_GIT_COMMIT`.
7. [ ] Render dashboard: create the service from the blueprint (or manually with the same settings); set `DJANGO_SETTINGS_MODULE=config.settings.prod`, `SECRET_KEY`, `DATABASE_URL`, `DATABASE_URL_MIGRATIONS`, `ALLOWED_HOSTS=<api>.onrender.com`, `CORS_ALLOWED_ORIGINS=https://<app>.vercel.app`, `CSRF_TRUSTED_ORIGINS=https://<app>.vercel.app`, `SSE_SMOKE_ENABLED=true` (temporarily).
8. [ ] `frontend/src/app/api/v1/[...path]/route.ts`: implement as in section 6. Extract the header allowlist and hop-by-hop list as `const` arrays at the top of the file.
9. [ ] `frontend/src/app/api/v1/[...path]/route.test.ts`: Vitest tests with a mocked global `fetch` (section 9).
10. [ ] Vercel: import the repo, set **Root Directory** `ai-action/frontend`, framework Next.js; env `API_INTERNAL_URL=https://<api>.onrender.com` (Production + Preview, not exposed), `NEXT_PUBLIC_APP_NAME`, `NEXT_PUBLIC_DEMO_MODE=true`, `NEXT_PUBLIC_CAMPUS_SECURITY_TEL`. Confirm no other variable is set.
11. [ ] `frontend/next.config.ts`: `headers()` adding `X-Robots-Tag: noindex` on all routes (the demo must not be indexed) and `poweredByHeader: false`.
12. [ ] Deploy both; run the verification commands in section 10 against the public URL; paste outputs into the PR.
13. [ ] Update `docs/decisions.md`: D-07 → DECIDED (Vercel + Render + Neon, date, who); D-08 → DECIDED (same-origin proxy proven); D-19 → note "host streaming verified via sse-smoke on <date>"; D-28 can now proceed (Neon chosen).
14. [ ] Update `docs/api.md`: health row (full shape) and a row for `GET /api/v1/dev/sse-smoke` (dev only, env-gated, T-002).
15. [ ] Add deploy notes to `backend/README.md` and `frontend/README.md` (service names, root dirs, env var names; never values).

## 8. Acceptance criteria

1. **AC1:** `https://<app>.vercel.app/` serves the T-001 landing page from Vercel with the root directory set to `ai-action/frontend`.
2. **AC2:** `curl -i https://<app>.vercel.app/api/v1/health` returns `200` with `status`, `db`, `crisis_detector`, `gemini`, `version` keys; `db == "ok"`; `version` equals the deployed git SHA; headers include `X-Request-ID` and `X-Robots-Tag: noindex`.
3. **AC3:** With Neon unreachable (simulated in tests by patching `check_db` to raise), health returns `503` and `"db": "error"` (`test_health_503_when_db_down`).
4. **AC4:** `curl -N https://<app>.vercel.app/api/v1/dev/sse-smoke` prints each `tick` roughly one second apart (timestamps in the output show ≥ 0.8 s gaps between arrivals, not one burst at the end).
5. **AC5:** With `SSE_SMOKE_ENABLED` unset, `/api/v1/dev/sse-smoke` returns the `404` envelope (`test_sse_smoke_not_mounted_by_default`).
6. **AC6:** The proxy forwards `cookie` and `x-csrftoken`, drops `authorization` and `host`, forwards every `Set-Cookie` separately, and passes the response body through as a stream (Vitest tests in section 9 pass).
7. **AC7:** A direct cross-origin request to the Render URL from an origin other than the Vercel URL gets no `Access-Control-Allow-Origin` header.
8. **AC8:** `API_INTERNAL_URL` does not appear in the client bundle: `grep -r "onrender.com" frontend/.next/static` returns nothing.
9. **AC9:** Render runs migrations with the **direct** URL in the pre-deploy step and the app uses the **pooled** URL (visible in `render.yaml` and the deploy log line `Applying ...` / `No migrations to apply.`).
10. **AC10:** `docs/decisions.md` shows D-07 and D-08 as DECIDED with the date.

## 9. Test plan

- **Unit (backend):**
  - `test_health_ok_shape` (`backend/core/tests/test_health.py`): keys and types; `version` taken from `GIT_SHA`.
  - `test_health_503_when_db_down`: patch `core.health.check_db` to raise `OperationalError` → 503, `db == "error"`, response body contains no exception text.
  - `test_health_detector_pending_until_safety_app`: without `safety` installed → `"pending"` and status 200.
  - `test_health_requires_no_auth`: anonymous client gets 200.
  - `test_sse_smoke_not_mounted_by_default`: 404 envelope.
  - `test_sse_smoke_streams_ticks` (settings override `SSE_SMOKE_ENABLED=True`, `asyncio.sleep` patched to no-op): async client receives 5 `tick` events then `done`, `content-type` is `text/event-stream`.
  - `test_prod_settings_reject_cors_allow_all`: `config.settings.prod` never sets `CORS_ALLOW_ALL_ORIGINS`.
- **Unit (frontend, `route.test.ts`):**
  - `it("forwards cookie and x-csrftoken and drops authorization and host")`.
  - `it("generates an X-Request-ID when the incoming one is missing or malformed")`.
  - `it("forwards each Set-Cookie header separately")`.
  - `it("passes the upstream body through as a stream without reading it")`: upstream body is a `ReadableStream` that enqueues two chunks; the proxy's response yields the first chunk before the second is enqueued.
  - `it("strips hop-by-hop and content-encoding headers")`.
  - `it("adds X-Robots-Tag noindex")`.
  - `it("returns a 502 upstream_unavailable envelope when fetch rejects")`.
- **Integration / smoke (manual, against the deploy):** the curl commands in section 10.
- **Safety fixtures:** not applicable here; T-008 adds the detector fixture used by health.

## 10. Verification / demo steps

Local first (exact forms in `backend-build-test-verify` and `frontend-build-test-verify`):

```bash
# ai-action/backend
uv run pytest -q core/tests/test_health.py core/tests/test_sse_smoke.py
# ai-action/frontend
npm test -- --run src/app/api/v1
npm run build
```

Against the deploy:

```bash
curl -i https://<app>.vercel.app/api/v1/health
curl -N https://<app>.vercel.app/api/v1/dev/sse-smoke | while read -r l; do echo "$(date +%T.%N) $l"; done
curl -i -H "Origin: https://evil.example" https://<api>.onrender.com/api/v1/health   # no ACAO header
grep -r "onrender.com" frontend/.next/static || echo "no API URL in client bundle"
```

Click-path: open `https://<app>.vercel.app/` (landing), then `https://<app>.vercel.app/api/v1/health` in the browser; devtools Network tab shows `X-Request-ID` and `X-Robots-Tag`. After T-004 merges: log in as Priya on the deployed URL and see the `access` cookie on the Vercel domain marked HttpOnly + Secure (GATE-1 evidence).

**What to show judges:** on demo day, open `/api/v1/health` to show `db: ok`, `crisis_detector: ok` and the git SHA, and explain that the browser only talks to one origin (cookies stay first-party, secrets stay server-side).

## 11. Safety, privacy & GDPR notes

- **Consent:** no student data flows yet; the proxy is content-agnostic and must stay so (no inspection, no caching).
- **Audit events:** none in this task. Health and smoke endpoints are public and return no data, so they are not audited.
- **Encryption and retention:** in transit only: HTTPS on Vercel and Render, `sslmode=require` to Neon. `FIELD_ENCRYPTION_MASTER_KEY`, `AUDIT_HMAC_KEY`, `JWT_SIGNING_KEY`, `GEMINI_API_KEY` are set **only** on Render (added by T-004/T-006/T-011), never on Vercel.
- **Never logged:** request/response bodies passing through the proxy (they will carry chat text and summaries from T-011 on), cookies, CSRF tokens, `DATABASE_URL` values. Proxy logs carry method, path, status, duration and request ID only. Vercel and Render log retention is the platform default; nothing sensitive is in them.
- **Indexing:** `X-Robots-Tag: noindex` on every response so the demo with synthetic data is not indexed.
- **Ponytail-exempt parts:** CORS allowlist (no wildcard), CSRF header pass-through, the "no body logging" rule in the proxy, and health never calling Gemini are built fully and tested.

## 12. Ponytail guidance

- **Simplest acceptable implementation for the demo:** one Render web service, one Neon branch, one Vercel project; a single ~80-line route handler; health as three small functions. No staging environment: Vercel previews point at the same Render API.
- **Allowed shortcuts:**
  - Previews share the production API and DB: `# ponytail: previews hit prod API/DB with synthetic data only; add a Neon branch + staging Render service if real data ever appears`.
  - Smoke endpoint gated by env rather than removed: `# ponytail: env-gated dev endpoint; T-026 asserts SSE_SMOKE_ENABLED is false in prod`.
  - Render free/starter instance with cold starts: `# ponytail: starter instance; T-026 upgrades or adds keep-warm ping before demo day`.
- **Not allowed (exempt):** crisis screening/banner, consent gates, audit logging, field encryption, permission checks, the `is_approved` filter, input validation. Task-specific: no `CORS_ALLOW_ALL_ORIGINS`, no secret in Vercel env, no response caching in the proxy, no buffering of SSE (`await upstream.text()` is forbidden), no auth logic in the proxy.

## 13. Skills to load / Agent to review

- **Skills to load:** `ponytail`, `ci-cd-pipeline`, `env-config`, `nextjs-patterns`, `error-handling`, `security-review`, `performance-tuning`, `backend-build-test-verify`, `frontend-build-test-verify`, `documentation`, `self-review-checklist`, `git-commit`, `create-pull-request`, `ponytail-review`.
- **Agent to review:** `security-reviewer` (CORS, headers, env exposure), `frontend-code-reviewer` (proxy route), `backend-code-reviewer`.

## 14. Risks / open questions / decisions needed

- Decision: [D-07](../../../decisions.md#d-07) hosting. This task builds against the proposal (Render + Neon) and records it as DECIDED; switching later changes only env and deploy config.
- Decision: [D-08](../../../decisions.md#d-08) same-origin proxy; recorded as DECIDED once AC6 passes on the deploy.
- Decision: [D-19](../../../decisions.md#d-19) SSE transport; this task confirms the host does not buffer.
- Decision: [D-28](../../../decisions.md#d-28) Neon vendor skill can be installed once D-07 is DECIDED (a human step).
- Risk: Vercel function duration caps a long SSE stream. Mitigation: `maxDuration = 60`; chat replies finish well under that; T-011 keeps streams short.
- Risk: Render free tier sleeps after inactivity (cold start 30–60 s). Mitigation: T-026 upgrades the instance or adds an uptime ping on demo day.
- Risk: Neon pooled URL (PgBouncer transaction mode) breaks session-level `SET` and server-side cursors. Mitigation: `DISABLE_SERVER_SIDE_CURSORS=True` here; T-005 uses `SET LOCAL` inside `ATOMIC_REQUESTS`.
- Risk: Django CSRF origin check fails through the proxy. Mitigation: proxy forwards `Origin`/`Referer`; `CSRF_TRUSTED_ORIGINS` contains the Vercel origin; T-004 verifies a real POST.
- Open: does Render's region match Neon's? Pick the same AWS region to keep p95 < 500 ms (NFR-10).

## 15. Definition of done

- [ ] All acceptance criteria met, with evidence recorded in the PR
- [ ] Tests in the test plan written and passing (build-test-verify commands run, output read)
- [ ] Review agent run: no high-severity findings open
- [ ] `self-review-checklist` run (incl. `ponytail-review` pass)
- [ ] Status updated here and on the board; `docs/session-notes.md` updated
- [ ] D-07 and D-08 marked DECIDED in `docs/decisions.md`; D-19 streaming check noted
- [ ] `docs/api.md` health and sse-smoke rows updated
- [ ] Public URLs (Vercel and Render) written in `docs/session-notes.md` for the team
