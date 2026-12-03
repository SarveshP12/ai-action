# backend/: Django REST Framework API

## Quick start

```bash
docker compose up -d --wait db        # from ai-action/: Postgres 16 + pgvector on 127.0.0.1:5433
uv sync && cp .env.example .env       # from backend/
uv run python manage.py migrate
uv run uvicorn config.asgi:application --env-file .env --reload --port 8000 --no-access-log
curl -i http://localhost:8000/api/v1/health   # Swagger UI (dev only): /api/v1/docs/
```

Checks: see the `backend-build-test-verify` skill.

One DRF API serves all portals (Student, Staff/PAT, Executive, Admin). It owns every security decision:
- DRF permission classes and department-scoped querysets are the real authorisation gate, backed by Postgres row-level security;
- the deterministic `CrisisDetector` screens every chat message before any Gemini call;
- sensitive fields are AES-256-GCM encrypted with per-user keys;
- every staff access lands in an HMAC-chained audit log.

Stack: Django 5, DRF, SimpleJWT (httpOnly cookies), drf-spectacular, PostgreSQL 16 + pgvector, Google GenAI SDK (Gemini 2.5 Flash + 768-d embeddings), `cryptography`, running under ASGI (uvicorn) for SSE chat streaming.

## Planned layout

```
backend/
  config/        settings (base/dev/prod), urls (/api/v1/), asgi
  core/          error envelope handler, request-ID middleware, RLS context middleware, crypto.py, health view
  accounts/      User (UUID, email login, role incl. EXECUTIVE), auth views, permission classes
  org/           Department (15), StaffAssignment
  audit/         audit.Event (HMAC chain, append-only trigger), record(), verify_chain()
  consent/       Consent ledger, can_view_summary()
  safety/        CrisisDetector (crisis.py + crisis_rules.py, pure Python), Escalation, urgent referral, fixtures
  chat/          Session, Message, ConcernSummary; orchestrator; stage 1/3; core/ai/gemini.py client
  rag/           Document, Chunk (VectorField 768, HNSW), ingestion, search_chunks()
  booking/       Slot, Appointment
  cases/         Case, Note, Transfer, Escalation
  hub/           MoodLog, Streak, Quest, QuestProgress, Badge, Content
  community/     Event, Registration, travel mock
  pat/           Tutee (created in T-005 as a scoping relation), caseload views, BreakGlassGrant (T-019)
  pathways/      Pathway, Step, Assignment, StepProgress
  analytics/     aggregate queries with small-group suppression
  privacy/       export, erasure, retention job, privacy notice ack
  seed/          management command seed_demo (+ fixtures: departments, corpus, crisis phrases)
```

The exact paths are fixed by each task README; if a task deviates, update this list.

## Tasks that touch this folder

| Task | What it adds here |
|---|---|
| [T-001](../docs/tasks/phase-1-foundations/T-001-scaffold/README.md) | Project scaffold, settings, Docker Compose DB, pytest, ruff, mypy, health stub |
| [T-002](../docs/tasks/phase-1-foundations/T-002-deploy-skeleton/README.md) | Deploy config, `/api/v1/health` |
| [T-003](../docs/tasks/phase-1-foundations/T-003-ci-pipeline/README.md) | CI job definition (in `ai-action/ci/`) |
| [T-004](../docs/tasks/phase-1-foundations/T-004-auth-role-routing/README.md) | `accounts`: User, roles, JWT cookies, permissions, throttles |
| [T-005](../docs/tasks/phase-1-foundations/T-005-departments-tenant-isolation/README.md) | `org`, scoped managers, RLS migrations + middleware |
| [T-006](../docs/tasks/phase-1-foundations/T-006-encryption-audit-consent-ledger/README.md) | `core/crypto.py`, `audit`, `consent` |
| [T-007](../docs/tasks/phase-1-foundations/T-007-seed-demo-data/README.md) | `seed_demo` command |
| [T-008](../docs/tasks/phase-2-student-hub-chatbot/T-008-crisis-detector-banner/README.md) | `safety` app: CrisisDetector + fixtures, Escalation, urgent referral |
| [T-009](../docs/tasks/phase-2-student-hub-chatbot/T-009-rag-corpus-ingestion/README.md) | `rag` models, ingestion, admin endpoints, demo corpus |
| [T-010](../docs/tasks/phase-2-student-hub-chatbot/T-010-rag-retrieval-citations/README.md) | `search_chunks`, Stage 2 synthesiser + citation validator |
| [T-011](../docs/tasks/phase-2-student-hub-chatbot/T-011-chat-orchestrator-stage1/README.md) | `chat` sessions/messages, orchestrator, SSE, Stage 1, Gemini client + fallbacks |
| [T-012](../docs/tasks/phase-2-student-hub-chatbot/T-012-stage3-consent-summary/README.md) | Classifier, ConcernSummary, consent/withdraw endpoints |
| [T-013](../docs/tasks/phase-2-student-hub-chatbot/T-013-booking-case-creation/README.md) | `booking`, case creation |
| [T-014](../docs/tasks/phase-2-student-hub-chatbot/T-014-student-hub-gamification/README.md) | `hub` mood/streak/quests/badges |
| [T-015](../docs/tasks/phase-2-student-hub-chatbot/T-015-content-library-ranking/README.md) | `hub` content + ranking rules |
| [T-016](../docs/tasks/phase-2-student-hub-chatbot/T-016-campus-widgets-events/README.md) | `community` events + travel mock |
| [T-017](../docs/tasks/phase-3-staff-pat-exec/T-017-staff-triage-case-view/README.md) | `cases` queue, view, notes |
| [T-018](../docs/tasks/phase-3-staff-pat-exec/T-018-case-transfer-escalations/README.md) | transfers, escalations |
| [T-019](../docs/tasks/phase-3-staff-pat-exec/T-019-pat-caseload/README.md) | `pat` caseload, break-glass |
| [T-020](../docs/tasks/phase-3-staff-pat-exec/T-020-journey-builder/README.md) | `pathways` builder + assignment |
| [T-021](../docs/tasks/phase-3-staff-pat-exec/T-021-shared-library-clone/README.md) | publish, library search, clone |
| [T-022](../docs/tasks/phase-3-staff-pat-exec/T-022-executive-analytics/README.md) | `analytics` |
| [T-023](../docs/tasks/phase-3-staff-pat-exec/T-023-admin-audit-viewer/README.md) | admin audit + users endpoints |
| [T-024](../docs/tasks/phase-3-staff-pat-exec/T-024-gdpr-export-erasure/README.md) | `privacy` |
| [T-025](../docs/tasks/phase-4-safety-deploy-demo/T-025-e2e-safety-consent-suite/README.md) | Safety/eval test suites |
| [T-026](../docs/tasks/phase-4-safety-deploy-demo/T-026-production-deploy-hardening/README.md) | Prod settings, demo answer cache, reseed |
| [T-029](../docs/tasks/phase-3-staff-pat-exec/T-029-stretch-journal-safewalk-forms/README.md) | Journal, safe-walk, dept forms (stretch) |

## Skills to use here

Discovered automatically from `backend/.claude/skills/`:
- `api-design`
- `database-migrations`
- `postgres-patterns`
- `auth-patterns`
- `security-review`
- `backend-build-test-verify`
- `performance-tuning`
- `documentation`
- `error-handling`
- `ci-cd-pipeline`

Shared, from `ai-action/.claude/skills/`: `wellbeing-safety`, `ponytail`, `self-review-checklist`, `git-commit`, `create-pull-request`.

Review agents: `backend-code-reviewer`, `security-reviewer`, `db-auditor`, `backend-performance-auditor`, `api-contract`, `safety-consent-auditor`.
