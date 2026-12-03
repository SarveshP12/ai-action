# AI ACTION: SMART Wellbeing & Belonging

One university support platform with two portals on one backend. Students get a gamified **Student Hub** and a 3-stage stepped-care chatbot. Staff get a **Staff Portal** with case management across 15 departments, a PAT dashboard with a learning-journey builder, and anonymised executive analytics. It is a hackathon prototype, and the deployed demo is due **8 Dec 2026**. Students disclose mental-health information here, so safety and consent rules come first. Full scope: [docs/PRD.md](docs/PRD.md). Requirement IDs: [docs/requirements-index.md](docs/requirements-index.md). Open choices: [docs/decisions.md](docs/decisions.md).

## Architecture

- **Frontend** `frontend/`: Next.js 16 App Router, TypeScript, Tailwind + shadcn/ui, hosted on Vercel.
  - Route groups `(student)`, `(staff)`, `(pat)`, `(exec)`, `(admin)`.
  - `proxy.ts` route guard plus server-side role checks in layouts. These are UX only, not the security gate.
  - The browser talks only to the Next.js origin, which proxies `/api/v1/*` to DRF ([D-08](docs/decisions.md#d-08)).
- **Backend** `backend/`: Django 5 + DRF, SimpleJWT in httpOnly cookies, drf-spectacular.
  - All endpoints are under `/api/v1/`.
  - **DRF permission classes are the real gate.**
- **Data**: PostgreSQL 16 + pgvector.
  - 768-d embeddings with an HNSW cosine index.
  - AES-256-GCM field encryption with per-user keys wrapped by an env master key.
  - HMAC-SHA-256 chained, append-only `audit_events`.
- **Tenant isolation, three layers:**
  1. Next.js route guard (UX);
  2. DRF permission classes plus department-scoped querysets;
  3. Postgres RLS on `cases`, `case_notes`, `concern_summaries` and `appointments` ([D-18](docs/decisions.md#d-18)).
- **Chatbot, 3 stages and 4 gates:** every message → `CrisisDetector` (pure Python, no network) → **Stage 1** Empathy (Gemini 2.5 Flash) → opt-in **Stage 2** RAG (`is_approved=True` chunks only, `[S#]` citations, uncited answers suppressed) → **Stage 3** routing: department classifier → editable Concern Summary → **student consent** → booking + case.

## Where things live

| Path | What |
|---|---|
| `backend/` | DRF API (scaffolded by T-001). Skills: `backend/.claude/skills/` |
| `frontend/` | Next.js app (scaffolded by T-001). Skills: `frontend/.claude/skills/` |
| `.claude/skills/` | Shared skills (git, PR, self-review, wellbeing-safety, Ponytail) |
| `.claude/agents/` | Review and audit agents (12) |
| `docs/tasks/` | Task board and one README per task: **start here** |
| `docs/session-notes.md` | Hand-off notes, injected at session start by a hook |

## Commands

Verified in T-001 (Windows + Git Bash). Don't guess others; the `*-build-test-verify` skills have the full lists. The DB listens on host port **5433** (override with `DB_HOST_PORT`).

| Purpose | Command |
|---|---|
| Local stack up | `docker compose up -d --wait db` (from `ai-action/`); full stack: `docker compose --profile full up` |
| Backend setup + run | in `backend/`: `uv sync`, `cp .env.example .env`, `uv run python manage.py migrate`, `uv run uvicorn config.asgi:application --env-file .env --reload --port 8000 --no-access-log` |
| Backend lint / types / tests | in `backend/`: `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest -q` |
| Migrations check | in `backend/`: `uv run python manage.py makemigrations --check --dry-run` |
| Frontend setup + run | in `frontend/`: `npm ci`, `cp .env.example .env.local`, `npm run dev` |
| Frontend lint / typecheck / tests / build | in `frontend/`: `npm run lint && npm run typecheck && npm test -- --run && npm run build` |
| Seed demo data | `TODO: fill after task T-007` |
| E2E safety suite | `TODO: fill after task T-025` |

## Never do

1. **Never send a message to Gemini before `CrisisDetector` has screened it.** No config flag, env var or prompt can disable or bypass the detector. The crisis banner is static UI and renders even when Gemini or RAG is down.
2. **Never expose `GEMINI_API_KEY`, encryption keys or the audit HMAC key through `NEXT_PUBLIC_*`** or any client bundle. All Gemini calls happen in DRF.
3. **Never return staff-visible student data without a consent record**, unless it is a logged break-glass access with a typed justification. Staff see the consented summary text only, never the transcript.
4. **Never query RAG without `is_approved=True`.** Never show a Stage 2 answer whose `[S#]` citations weren't all retrieved.
5. **Never log PII or message bodies**: no chat text, summaries, mood values, names or emails in logs, errors, analytics or Gemini debug output. Log IDs and request IDs.
6. **Never edit files outside `ai-action/`.** This folder sits in a shared team repo. If something needs a change outside it, stop and ask.
7. Every staff read, export, transfer and consent change writes an `audit_events` row. There are no silent reads.

## How to work

1. Pick a task from [docs/tasks/README.md](docs/tasks/README.md). Read its phase README, then **the task's own README in full**, before touching code.
2. Load the skills listed under "Skills to load" in that README (always including `ponytail`, and `wellbeing-safety` for anything touching chat, student data or staff access).
3. Build on a branch named `feat/T-0NN-short-slug` (see `git-commit`). Run the build and test commands from the `*-build-test-verify` skill and **read the output**.
4. Run the review agent named in the task README. Then run `self-review-checklist`, which includes a `ponytail-review` pass, before calling anything done.
5. Update the task README's `Status` and the board in `docs/tasks/README.md`.
6. **Before ending a session, update [docs/session-notes.md](docs/session-notes.md)**: current focus, done this session, open questions, next up. A `SessionStart` hook prints it into the next session.
7. If a choice isn't settled, add or update an entry in `docs/decisions.md`. Don't decide silently.

## Ponytail rule

Ponytail is **on for all implementation work** (`.claude/skills/ponytail`). Write the least code that meets the task's acceptance criteria, and mark every deliberate shortcut with a comment naming its limit and upgrade path:

```python
# ponytail: synchronous embedding in the request; move to Django-Q when docs > 50 or upload > 5 s
```

(Ponytail's newer marker is `shortcut:`. `ponytail-debt` collects both, but use `ponytail:` in this repo.)

**Exempt from cutting**, always built fully and tested:
- crisis screening and the helpline banner
- consent gates
- audit logging
- field encryption
- permission checks
- the `is_approved` RAG filter
- input validation

If Ponytail's minimalism conflicts with any never-do rule above, **the never-do rule wins** ([D-21](docs/decisions.md#d-21)).
