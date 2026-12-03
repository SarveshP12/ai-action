# Session notes

Update this before ending every session (see `CLAUDE.md` → How to work). The `SessionStart` hook prints it into the next session. Keep it short: replace old content instead of appending forever. Never put PII, secrets or chat content here.

## Current focus

Workspace setup complete (3 Dec 2026): skills, agents, hook and task docs are in place. Next step is **T-001 scaffold**. GATE-1 (deployed login + student 403 on `/staff/*`) is due end of 3 Dec ([D-27](decisions.md#d-27)).

## Done this session

- Converted the PRD PDF to `docs/PRD.md`; wrote `requirements-index.md`, `decisions.md` and `tooling.md`.
- Wrote `CLAUDE.md`, 24 project skills and 12 agents; installed Ponytail (6 skills) and 6 saizul Next.js skills.
- Wrote the task board, traceability matrix, template, 4 phase READMEs and 29 task READMEs.
- Branch `chore/ai-action-claude-setup` committed locally (not pushed).

## Open questions

Open questions are tracked in `docs/decisions.md` as DECISION NEEDED. The most urgent:
- [D-07](decisions.md#d-07) hosting (blocks T-002 today)
- [D-10](decisions.md#d-10) the 15 department names
- [D-15](decisions.md#d-15) team ownership
- [D-16](decisions.md#d-16) CI workflow location
- [D-22](decisions.md#d-22) Gemini paid tier

## Next up

1. Resolve D-07 and D-15.
2. T-001 scaffold → fill the real commands into `CLAUDE.md` and both `*-build-test-verify` skills.
3. T-002 deploy skeleton, then T-004 auth + role routing → GATE-1.
