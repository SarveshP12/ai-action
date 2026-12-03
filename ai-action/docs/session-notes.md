# Session notes

Update this before ending every session (see `CLAUDE.md` → How to work). The `SessionStart` hook prints it into the next session. Keep it short: replace old content instead of appending forever. Never put PII, secrets or chat content here.

## Current focus

T-001 scaffold is built and verified on branch `feat/T-001-scaffold` (status: in review). GATE-1 (deployed login + student 403 on `/staff/*`) is due end of 3 Dec ([D-27](decisions.md#d-27)); T-002 deploy and T-004 auth are next.

## Done this session

- Committed the workspace setup on `chore/ai-action-claude-setup` (first commit in the repo; `main` has none yet). Added `.gitignore` and `.gitattributes` (LF).
- T-001 built on `feat/T-001-scaffold`, branched from the setup branch:
  - backend: Django 5.2 + DRF with a settings split, request-ID middleware, JSON logs (allowlisted keys), error envelope, health and schema endpoints. 14 tests pass.
  - frontend: Next.js 16.5 with shadcn/ui (Radix), Vitest 4, RTL and MSW 3. 3 tests pass and the build is clean.
  - docker-compose: pgvector:pg16.
- Real commands are now in `CLAUDE.md` and both `*-build-test-verify` skills. D-06 is DECIDED (`src/proxy.ts`).
- Local DB uses host port **5433**: another local project holds 5432.

## Open questions

- Only 6 of the 29 task READMEs exist in `docs/tasks/` (T-001, T-002, T-013, T-017, T-022, T-025), though the phase READMEs link all of them. T-004's README is missing, so the D-06 note for its section 14 lives in `decisions.md` instead.
- `main` has no commits. Decide how the setup and T-001 branches reach the default branch (PR into `main`, or push the setup branch as `main`).
- D-07 DECIDED: Vercel + Render + Neon. Install the Neon vendor skill (D-28, command in `docs/tooling.md`).
- Decisions still open: [D-10](decisions.md#d-10), [D-15](decisions.md#d-15), [D-16](decisions.md#d-16), [D-22](decisions.md#d-22).
- `/api/v1/schema/` is public in prod (no data); Swagger UI is dev-only. Confirm this in the T-001 PR.

## Next up

1. Run the T-001 review agents (`backend-code-reviewer`, `frontend-code-reviewer`, `security-reviewer`) and `self-review-checklist`, then open the PR.
2. T-002 deploy skeleton (Vercel + Render + Neon).
3. T-004 auth + role routing (`src/proxy.ts`; `cacheComponents` is on) → GATE-1.
