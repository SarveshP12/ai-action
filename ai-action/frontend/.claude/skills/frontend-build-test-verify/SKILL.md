---
name: frontend-build-test-verify
description: Use when finishing any frontend change in AI ACTION, before claiming a task, fix or test is done. Lists the lint, typecheck, test and build commands for the Next.js app and requires running them and reading the output.
---

# Frontend build / test / verify

**Rule:** no "done", "fixed" or "passes" until you have run these commands in this session and read the output. Quote the summary lines (test counts, build route table) in your reply or PR. If something fails, show it.

## Commands (placeholders)

All commands run from `ai-action/frontend/`. **`TODO: confirm in T-001`**: T-001 replaces each placeholder with the real command and deletes this notice.

| Step | Command | Pass condition |
|---|---|---|
| Install | `TODO: confirm in T-001` (expected: `npm ci` or `pnpm install --frozen-lockfile`) | exits 0 |
| Lint | `TODO: confirm in T-001` (expected: `npm run lint`) | 0 errors |
| Typecheck | `TODO: confirm in T-001` (expected: `npm run typecheck` → `tsc --noEmit`) | 0 errors |
| Unit/component tests | `TODO: confirm in T-001` (expected: `npm test -- --run`) | 0 failed |
| Safety tests only | `TODO: confirm in T-001` (expected: `npm test -- --run src/test/safety`) | S1–S10 pass |
| Build | `TODO: confirm in T-001` (expected: `npm run build`) | succeeds; route sizes within `performance` budgets |
| E2E (after T-025) | `TODO: confirm in T-025` (expected: `npx playwright test`) | 0 failed |
| Dependency audit | `TODO: confirm in T-001` (expected: `npm audit --omit=dev`) | no unwaived high/critical |
| Env audit | vendor `nextjs-env-config` script | no secret-looking `NEXT_PUBLIC_*` |

## Verify beyond green

1. `grep -rn "NEXT_PUBLIC_" src app` shows only the allowlisted variables (see `env-config`).
2. In the built output, search `.next/static` for `GEMINI` or `MASTER_KEY`. There must be no hits.
3. Run the dev server, log in as each demo role, and confirm portal redirects.

## Checklist

- [ ] Lint, typecheck, tests and build run this session; output read
- [ ] Safety tests S1–S10 green
- [ ] No secrets in client bundle (grep check)
- [ ] Counts and route sizes pasted into the PR / task README
