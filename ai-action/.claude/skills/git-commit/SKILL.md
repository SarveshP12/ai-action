---
name: git-commit
description: Use when committing, creating a branch, or writing a commit message for AI ACTION work. Conventional Commits with the task ID as scope, feat/T-0NN-slug branches, and only files under ai-action/ may be staged.
---

# Git commit

## Branches

`<type>/T-0NN-short-slug`, branched from the default branch, e.g. `feat/T-012-consent-summary`, `fix/T-008-negation-rule`, `chore/T-003-ci-workflow`. Setup and docs work without a task uses `chore/ai-action-<slug>`.

## Messages: Conventional Commits, task ID as scope

```
feat(T-012): add consent-gated concern summary endpoint

Student edits and consents before any staff visibility; consent row and
audit event written in one transaction. Crisis path untouched.

Refs: docs/tasks/phase-2-student-hub-chatbot/T-012-.../README.md
```

- Types: `feat`, `fix`, `test`, `docs`, `refactor`, `perf`, `chore`, `ci`, `build`.
- Subject: imperative, ≤ 72 chars, no trailing period.
- The body says *why*, plus safety/consent impact if any. Never paste student-like content, secrets or tokens.
- One logical change per commit. Tests go in the same commit as the code they cover.
- End with the attribution line the harness provides, if any.

## Staging rules

1. **Stage only paths under `ai-action/`.** Never use `git add -A` or `git add .` from the repo root. Use `git add ai-action/<paths>`.
2. Before committing, run `git status --porcelain` and confirm **every** staged path starts with `ai-action/`. If anything else is staged, unstage it and tell the user.
3. Never stage `.env`, `.env.local`, keys, `*.pem`, DB dumps, or recordings containing real data.
4. Don't commit with `--no-verify`, and don't amend or force-push shared branches. Pushing needs the user's go-ahead.

## Checklist

- [ ] On a `type/T-0NN-slug` branch
- [ ] `git status --porcelain` shows only `ai-action/` paths staged
- [ ] No secrets or env files staged
- [ ] Message is `type(T-0NN): subject` with a why-body
- [ ] Build/test verify skill run before the commit
