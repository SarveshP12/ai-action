---
name: create-pull-request
description: Use when opening or updating a pull request for AI ACTION work. Provides the PR body template (task ID, changes, verification, safety/consent impact, screenshots), the required checks, and the rule that a human merges to the default branch.
---

# Create pull request

## Before opening

1. `self-review-checklist` completed, including the `ponytail-review` pass.
2. Branch pushed **only with the user's go-ahead**.
3. Every changed path starts with `ai-action/` (`git diff --name-only origin/main...HEAD`).

## Title

Use the commit convention: `feat(T-012): consent-gated concern summary`.

## Body template

```markdown
## Task
T-0NN: <title> · [task README](ai-action/docs/tasks/<phase>/<T-0NN-slug>/README.md)
Requirements: BOT-8, AI-4, …

## What changed
- …

## How verified
- Backend: `<command>` → `N passed` (paste summary)
- Frontend: `<command>` → `N passed`; build OK (route sizes: …)
- Manual / demo steps run: …
- Acceptance criteria: AC1 ✅ (evidence) · AC2 ✅ · …

## Safety / consent impact
- Crisis path touched? yes/no: if yes, which tests prove crisis-before-LLM still holds
- Consent gate / audit / encryption / permissions / `is_approved` touched? yes/no + tests
- New data stored? fields, encrypted?, retention
- Anything logged? confirm no PII or message bodies

## Ponytail
- Shortcuts added (`ponytail:` comments): file:line, limit, upgrade path
- Confirm none touch the safety-exempt list in CLAUDE.md

## Screenshots
<before/after for UI; synthetic data only>

## Review
Agent run: `<agent name>`, high-severity findings: none / fixed
```

## Required checks

- CI `backend` and `frontend` jobs green (once the workflow is installed, [D-16](../../../docs/decisions.md#d-16))
- `safety` test suites green, not skipped
- Review agent named in the task README has no open high-severity findings
- `security-reviewer` + `safety-consent-auditor` for anything touching auth, chat, consent, audit, encryption, env

## Merge rule

**Never merge to the default branch yourself.** A human reviews and merges. Don't enable auto-merge. Don't push to `main`.

## Checklist

- [ ] Body uses the template, with real command output
- [ ] Safety/consent section filled honestly
- [ ] Screenshots use synthetic data only
- [ ] Required checks listed and green
- [ ] Left for a human to merge
