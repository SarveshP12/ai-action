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
- Remote: `origin` = github.com/SarveshP12/ai-action (**public**). The setup branch was pushed as `main`; T-001 is PR #1 into `main`, waiting for a human review and merge.
- D-07 DECIDED: Vercel + Render + Neon. Install the Neon vendor skill (D-28, command in `docs/tooling.md`).
- Decisions still open: [D-10](decisions.md#d-10), [D-15](decisions.md#d-15), [D-16](decisions.md#d-16), [D-22](decisions.md#d-22).
- `/api/v1/schema/` is public in prod (no data); Swagger UI is dev-only. Confirm this in the T-001 PR.

- T-001 review agents ran (backend, frontend, security). All Highs and Mediums are fixed on `feat/T-001-scaffold`. The main ones:
  - asgi/wsgi now default to prod settings (fail closed);
  - unhandled 500s roll back;
  - validation redaction now covers form lists, query params and nested keys;
  - logs drop %-args;
  - the Gemini test guard can't be swallowed;
  - the MSW test proves the "error" strategy.
- Deferred review items, each needing a decision or a later task:
  - `/api/v1/schema/` is public in prod and maps the `/staff/*` surface: [D-29](decisions.md#d-29), proposed admin-only in T-004.
  - T-002: set `API_INTERNAL_URL` for Vercel Build/Preview; use the **pooled** Neon URL (`CONN_MAX_AGE=0` under ASGI); add `metadataBase`, an OG image and `app/robots.ts`.
  - T-026: frontend security headers (CSP, frame-ancestors).
  - When the root layout gains logic: `global-error.tsx`.
  - Before T-008 reuses Button: reduced-motion variants.
  - Pick one trailing-slash convention (`health` has none, `schema/` and `docs/` do).
  - Proposed for CLAUDE.md rule 5 (not applied): log messages are constant event names, and URL paths never carry emails or free text.

## Next up

1. Review and merge PR #1 (T-001), then verify the quick-start on a fresh clone.
2. T-002 deploy skeleton (Vercel + Render + Neon).
3. T-004 auth + role routing (`src/proxy.ts`; `cacheComponents` is on) → GATE-1.
