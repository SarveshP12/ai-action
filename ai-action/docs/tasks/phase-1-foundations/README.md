# Phase 1: Foundations, auth and tenant isolation

**Dates:** 3–4 Dec 2026 · **Gate:** GATE-1, end of 3 Dec (PRD §11)

## Goal

Get both apps running locally and deployed from day one, with these in place:
- real login and role routing;
- tenant isolation enforced in three layers (Next.js guard, DRF permissions + scoped querysets, Postgres RLS);
- the security primitives every later task depends on: field encryption, the HMAC-chained audit log and the consent ledger;
- seed data for every role.

## Demo outcome at the end of the phase

On the **deployed URL**, a judge can:
1. open `/login` and use the demo role switcher;
2. log in as Priya (student) and land on `/student`;
3. type `/staff/cases` and be redirected by the UI, while a direct API call to `/api/v1/staff/cases` returns **403 `wrong_portal`**, written to the audit log;
4. log in as Finance staff, then fetch a Wellness case by ID and get **404**;
5. see `GET /api/v1/health` return `{"status":"ok", ...}`.

## Tasks

| ID | Title | Priority | Est | Owner | Status |
|---|---|---|---|---|---|
| [T-001](T-001-scaffold/README.md) | Scaffold Next 16 + DRF + Postgres/pgvector; fill real commands | P0 | 0.5d | unassigned | in review |
| [T-002](T-002-deploy-skeleton/README.md) | Deploy skeleton day 1, health check | P0 | 0.5d | unassigned | todo |
| [T-003](T-003-ci-pipeline/README.md) | CI workflow (path-filtered) | P1 | 0.25d | unassigned | todo |
| [T-004](T-004-auth-role-routing/README.md) | Auth, JWT cookies, roles, routing, role switcher | P0 | 1d | unassigned | todo |
| [T-005](T-005-departments-tenant-isolation/README.md) | 15 departments, assignments, isolation + RLS | P0 | 0.5d | unassigned | todo |
| [T-006](T-006-encryption-audit-consent-ledger/README.md) | Field encryption, audit log, consent ledger | P0 | 1d | unassigned | todo |
| [T-007](T-007-seed-demo-data/README.md) | Seed / demo data | P0 | 0.5d | unassigned | todo |

## Order

```mermaid
flowchart LR
  T001[T-001 scaffold] --> T002[T-002 deploy]
  T001 --> T003[T-003 CI]
  T001 --> T004[T-004 auth]
  T004 --> T005[T-005 isolation]
  T004 --> T006[T-006 crypto + audit + consent]
  T005 --> T007[T-007 seed]
  T006 --> T007
```

Parallel lanes once T-001 is merged:
- **Lane A:** T-002 → T-003.
- **Lane B:** T-004 → T-005.
- **Lane C:** T-006, starting from the T-004 user model stub.

T-007 starts once T-005 and T-006 have migrations.

## Exit criteria

- [ ] `CLAUDE.md` and both `*-build-test-verify` skills contain real, working commands (T-001)
- [ ] Deployed frontend + API + DB reachable; `/api/v1/health` 200 (T-002)
- [ ] Every role logs in and lands on its portal; wrong portal → redirect (UI) and 403 (API) (T-004)
- [ ] Isolation tests green: student→staff 403; Finance→Wellness 404; RLS blocks a raw query without context (T-005)
- [ ] Encrypt/decrypt round-trip, audit chain verify and tamper detection tests green (T-006)
- [ ] `seed_demo` creates 15 departments, ~20 students, 5 staff, 2 PATs, an exec and an admin; idempotent (T-007)
- [ ] Hosting decision D-07 recorded as DECIDED

## Risks

| Risk | Mitigation |
|---|---|
| Cross-domain cookies fail on deploy | Same-origin proxy through Next.js ([D-08](../../decisions.md#d-08)), proven in T-002 before auth work lands |
| RLS + pooled connections leak context | `SET LOCAL` inside `ATOMIC_REQUESTS` transactions; test with two users back to back |
| Hosting not decided (D-07) | T-002 proceeds with the proposed Render + Neon. Switching later only changes env and deploy config |
| Day-1 gate is tight | T-002 deploys the bare scaffold first; auth lands on top. If it slips, GATE-1 moves to 4 Dec midday ([D-27](../../decisions.md#d-27)) |

## Hand-off to phase 2

Phase 2 can rely on:
- `request.user.role` and department assignments;
- the permission classes `IsStudent`, `IsStaffRole`, `IsExecutive`, `IsSystemAdmin`;
- `encrypt_for` / `decrypt_for`, `audit.record(...)`, and the `Consent` model with `can_view_summary`;
- seeded users;
- the `(student)` layout to mount the crisis banner into;
- a working deploy pipeline to push to after each task.
