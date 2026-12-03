---
name: frontend-build-test-verify
description: Use when finishing any frontend change in AI ACTION, before claiming a task, fix or test is done. Lists the lint, typecheck, test and build commands for the Next.js app and requires running them and reading the output.
---

# Frontend build / test / verify

**Rule:** no "done", "fixed" or "passes" until you have run these commands in this session and read the output. Quote the summary lines (test counts, build route table) in your reply or PR. If something fails, show it.

## Commands

All commands run from `ai-action/frontend/`. Verified in T-001 on Next.js 16.5.0, Vitest 4, MSW 3.

| Step | Command | Pass condition |
|---|---|---|
| Install | `npm ci` | exits 0 |
| Lint | `npm run lint` (`eslint .`) | 0 errors |
| Typecheck | `npm run typecheck` (`next typegen && tsc --noEmit`; typegen creates the `LayoutProps`/`PageProps` globals) | 0 errors |
| Unit/component tests | `npm test -- --run` | 0 failed |
| Safety tests only | `npm test -- --run src/test/safety` | S1–S10 pass (no tests until T-008) |
| Build | `npm run build` | succeeds; route sizes within `performance` budgets |
| E2E (after T-025) | `TODO: confirm in T-025` (expected: `npx playwright test`) | 0 failed |
| Dependency audit | `npm audit --omit=dev` | no unwaived high/critical |
| Env audit | `python .claude/skills/nextjs-env-config/scripts/env_audit.py .` | 0 high, 0 medium |

MSW 3 note: the unhandled-request option is `server.listen({ onUnhandledFrame: "error" })` (renamed from `onUnhandledRequest`), set in `src/test/setup.ts`.

## Verify beyond green

1. `grep -rn "NEXT_PUBLIC_" src app` shows only the allowlisted variables (see `env-config`).
2. In the built output, search `.next/static` for `GEMINI` or `MASTER_KEY`. There must be no hits.
3. Run the dev server, log in as each demo role, and confirm portal redirects.

## Checklist

- [ ] Lint, typecheck, tests and build run this session; output read
- [ ] Safety tests S1–S10 green
- [ ] No secrets in client bundle (grep check)
- [ ] Counts and route sizes pasted into the PR / task README
