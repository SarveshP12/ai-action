# Tooling inventory

This lists every Claude Code skill, agent, hook and vendor package in `ai-action/`, with its location, purpose and status.

Locations are relative to `ai-action/`. Skills under `backend/.claude/skills/` and `frontend/.claude/skills/` are discovered when Claude works on files in that subtree.

## Project skills (written for this stack)

| Skill | Location | Purpose | Status |
|---|---|---|---|
| api-design | `backend/.claude/skills/` | `/api/v1/` namespaces, error envelope, cursor pagination, drf-spectacular | installed |
| database-migrations | `backend/.claude/skills/` | Django migrations, pgvector extension, RLS SQL, PRD table → model map | installed |
| postgres-patterns | `backend/.claude/skills/` | N+1, scoped managers, HNSW + `is_approved` retrieval, pooling, EXPLAIN | installed |
| auth-patterns | `backend/.claude/skills/` | SimpleJWT cookies, roles, permission classes, consent check, break-glass | installed |
| security-review | `backend/.claude/skills/` | AES-256-GCM per-user keys, HMAC audit chain, CORS/throttles, Gemini hygiene | installed |
| backend-build-test-verify | `backend/.claude/skills/` | Backend lint/type/test/migration commands (placeholders until T-001) | installed |
| performance-tuning | `backend/.claude/skills/` | Caching rules (never crisis), SSE streaming, Gemini budgets | installed |
| documentation | `backend/.claude/skills/` | OpenAPI generation, docstrings, `docs/api.md` template | installed |
| error-handling | `backend/.claude/skills/` | Envelope handler, retry/circuit breaker, fallbacks, crisis independence | installed |
| ci-cd-pipeline | `backend/.claude/skills/` | Path-filtered GitHub Actions, envs, health check, deploy targets | installed |
| frontend-design | `frontend/.claude/skills/` | Calm visual language, intrinsic gamification, component patterns | installed |
| accessibility | `frontend/.claude/skills/` | WCAG 2.2 AA; crisis banner, chat, consent dialog rules | installed |
| nextjs-patterns | `frontend/.claude/skills/` | Route groups, `proxy.ts`, `requireRole`, API proxy, chat streaming | installed |
| component-testing | `frontend/.claude/skills/` | Vitest + RTL + MSW, must-test safety flows S1–S10 | installed |
| performance | `frontend/.claude/skills/` | Bundle budgets, lazy dashboards, CWV targets | installed |
| css-standards | `frontend/.claude/skills/` | Tailwind + shadcn tokens, breakpoints, naming | installed |
| frontend-build-test-verify | `frontend/.claude/skills/` | Frontend lint/typecheck/test/build commands (placeholders until T-001) | installed |
| seo-metadata | `frontend/.claude/skills/` | Landing-only indexing; noindex everywhere else; no student data in meta | installed |
| env-config | `frontend/.claude/skills/` | `NEXT_PUBLIC_*` allowlist, zod validation, `.env.example` | installed |
| state-management | `frontend/.claude/skills/` | RSC server state, minimal client state, no store | installed |
| git-commit | `.claude/skills/` | Conventional Commits with task scope; stage only `ai-action/` | installed |
| create-pull-request | `.claude/skills/` | PR template with safety/consent impact; human merges | installed |
| self-review-checklist | `.claude/skills/` | Definition-of-done gate incl. `ponytail-review` pass | installed |
| wellbeing-safety | `.claude/skills/` | CrisisDetector contract, helplines, fixtures, consent flow, RAG suppression | installed |

## Agents (`.claude/agents/`)

| Agent | Tools | Purpose | Status |
|---|---|---|---|
| backend-code-reviewer | Read, Grep, Glob | DRF diff review: permissions, validation, scoping, tests | installed |
| frontend-code-reviewer | Read, Grep, Glob | Server/client boundary, role guards, states, safety UI | installed |
| security-reviewer | Read, Grep, Glob | Auth, isolation, encryption, audit, consent, env, AI hygiene | installed |
| db-auditor | Read, Grep, Glob, Bash (read-only) | Migrations, RLS, HNSW, `is_approved`, EXPLAIN | installed |
| api-contract | Read, Grep, Glob | Frontend calls vs OpenAPI; envelope; SSE contract | installed |
| backend-performance-auditor | Read, Grep, Glob, Bash (read-only) | N+1, indexes, caches, Gemini latency | installed |
| frontend-performance-auditor | Read, Grep, Glob, Bash (read-only) | Bundles, Lighthouse, renders | installed |
| accessibility-auditor | Read, Grep, Glob | WCAG 2.2 AA, crisis banner + consent first | installed |
| design-system-checker | Read, Grep, Glob | Tokens, primitives, wellbeing-safe design | installed |
| test-writer | Read, Grep, Glob, Edit, Write, Bash | Writes pytest/Vitest/Playwright tests incl. safety fixtures | installed |
| research | Read, Grep, Glob, WebSearch, WebFetch | Cited lookups of current library docs | installed |
| safety-consent-auditor | Read, Grep, Glob | End-to-end crisis/consent/audit/RAG/anonymity audit | installed |

## Hooks

| Hook | Location | Purpose | Status |
|---|---|---|---|
| session-notes (SessionStart) | `.claude/hooks/session-notes.sh`, registered in `.claude/settings.json` | Prints `docs/session-notes.md` into context at session start; prints "No session notes yet" if missing | installed, tested by hand |

## Vendor packages

| Source | Verdict | Location | What it provides / reason | Status |
|---|---|---|---|---|
| `DietrichGebert/ponytail` (`npx -y skills add DietrichGebert/ponytail --agent claude-code`) | **Install (required)** | `.claude/skills/ponytail*`, lock in `skills-lock.json` | See the Ponytail detail table below. Conflicts with our safety rules are logged in [decisions.md → Ponytail conflict notes](decisions.md#ponytail-conflict-notes) | **installed** (6 skills: the 5 expected + `ponytail-gain`) |
| Ponytail plugin route: `/plugin marketplace add DietrichGebert/ponytail` then `/plugin install ponytail@ponytail` | Optional | user-level plugin (outside `ai-action/`) | Always-on activation, `/ponytail lite\|full\|ultra` switching, status band. Needs Node on PATH | **needs human** (interactive slash command) |
| `saizul/nextjs-react-skills` | Install (targets Next.js 14–16 App Router, Next 16 defaults) | `frontend/.claude/skills/`, lock in `frontend/skills-lock.json` | Kept: `nextjs-app-router-patterns`, `nextjs-env-config`, `react-accessibility-review` (WCAG 2.2 AA), `react-performance-review`, `react-testing` (Vitest/RTL/MSW), `server-actions-security` | **installed** (6 of 8) |
| ↳ `nextjs-deploy-selfhost` | Removed | n/a | Explicitly for non-Vercel self-hosting; our frontend is on Vercel (PRD §9.1) | **skipped**: contradicts hosting |
| ↳ `nextjs-seo-metadata` | Removed | n/a | Its auditor flags missing sitemaps/OG/per-page metadata as defects; our `seo-metadata` deliberately noindexes every authenticated route | **skipped**: contradicts our `seo-metadata` |
| `frontend-standard-skills` (nextjs) | Not installed | n/a | `npx skills add frontend-standard-skills` → `SKILLS_GIT_CLONE_FAILED: repository 'frontend-standard-skills' does not exist`. No alternative source was tried, per instructions | **skipped**: package not found |
| `microsoft/playwright` skills | Not installed | n/a | The repo's skills (`playwright-dev`, `-release-notes`, `-bisect-chromium`, `-test-results`, `-audit-deps`, `-devops`, `api-review`) are for Playwright's own maintainers, not for writing E2E tests. We still use Playwright for E2E ([D-20](decisions.md#d-20)); `react-testing` + `component-testing` cover the guidance | **skipped**: doesn't fit |
| `neondatabase/agent-skills` | Conditional | would go to `backend/.claude/skills/` | Install only if [D-07](decisions.md#d-07) picks Neon ([D-28](decisions.md#d-28)). Command: from `ai-action/backend/` run `npx -y skills add neondatabase/agent-skills --agent claude-code -y` | **needs human** (D-07 picked Neon: ready to install) |
| Supabase skills | Skip | n/a | Supabase auth/client SDK patterns don't fit DRF + SimpleJWT + Django ORM. Supabase could still host Postgres, but its skills target its own SDKs | **skipped** |
| Prisma skills | Skip | n/a | The ORM is Django's; Prisma isn't used | **skipped** |
| Auth0 / Clerk / Better Auth skills | Skip | n/a | Auth is SimpleJWT in DRF (PRD §9.1); no third-party identity provider | **skipped** |
| Anthropic `frontend-design` plugin | Optional | user-level plugin | `/plugin install` is an interactive slash command, so it isn't run here. If installed, our `frontend/.claude/skills/frontend-design` rules (no leaderboards, calm language, tokens) take precedence | **needs human**: open `/plugin`, find `frontend-design` in Anthropic's marketplace, and install it (check the exact `name@marketplace` id there; this setup didn't verify it) |

### Ponytail skills: what each does (from the installed SKILL.md files)

| Skill | What it does | How we use it |
|---|---|---|
| `ponytail` | "Lazy senior dev" mode: the smallest complete change, reuse before writing, no speculative abstractions, marks known-limit shortcuts with a comment, ends replies naming what was skipped. Levels lite/full/ultra. Its own never-cut list: validation at trust boundaries, data-loss error handling, security, accessibility | In every implementation task's "Skills to load". Use the `full` level. The safety-exempt list in `CLAUDE.md` overrides it |
| `ponytail-review` | Reviews a diff in order correct → safe → load → tested → fast → lean, with numbered Must/Should/Nice findings in plain English. Changes no code | Mandatory pass inside `self-review-checklist` §5 |
| `ponytail-audit` | The same review across the whole repo: ranked findings, lean opportunities, a "not checked" list. Changes no code | T-027 shortcut-debt review, before the demo |
| `ponytail-debt` | Greps `shortcut:` / `ponytail:` comments into a ledger (file:line, ceiling, upgrade trigger) and flags `no-trigger` markers | T-027: list every shortcut and confirm none sits in an exempt area |
| `ponytail-help` | Reference card for levels, commands, config and the plugin band | Reference only |
| `ponytail-gain` | Shows Ponytail's published benchmark savings. Doesn't measure this repo | Not used in the workflow (extra skill beyond the expected 5) |

## Human to-do list

1. Optional: `/plugin marketplace add DietrichGebert/ponytail` then `/plugin install ponytail@ponytail` (Node must be on PATH).
2. Optional: install Anthropic's `frontend-design` plugin via `/plugin`.
3. After [D-07](decisions.md#d-07): if Neon, run the Neon install command above from `ai-action/backend/`.
4. After [D-16](decisions.md#d-16): copy `ai-action/ci/ai-action.yml` (created in T-003) to `.github/workflows/` in a separate reviewed commit.
