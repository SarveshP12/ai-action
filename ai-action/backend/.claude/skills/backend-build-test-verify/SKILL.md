---
name: backend-build-test-verify
description: Use when finishing any backend change in AI ACTION, before claiming a task, fix or test is done. Lists the lint, type-check, test and migration-check commands for the DRF backend and requires running them and reading the output.
---

# Backend build / test / verify

**Rule:** you may not say "done", "fixed" or "tests pass" until you have run the commands below in this session and read their output. Quote the summary line (e.g. `142 passed, 0 failed`) in your reply or PR. If a command fails, show the failure and fix it, or report it. Never paper over it.

## Commands (placeholders)

All commands run from `ai-action/backend/`. **They don't exist yet. `TODO: confirm in T-001`**, which replaces every placeholder with the real command and deletes this notice.

| Step | Command | Pass condition |
|---|---|---|
| Install | `TODO: confirm in T-001` (expected: `uv sync` or `pip install -r requirements-dev.txt`) | exits 0 |
| Lint + format | `TODO: confirm in T-001` (expected: `ruff check . && ruff format --check .`) | no findings |
| Type check | `TODO: confirm in T-001` (expected: `mypy .` with django-stubs) | no errors |
| Migrations check | `TODO: confirm in T-001` (expected: `python manage.py makemigrations --check --dry-run`) | "No changes detected" |
| Unit + integration tests | `TODO: confirm in T-001` (expected: `pytest -q`) | 0 failed |
| Safety suites only | `TODO: confirm in T-001` (expected: `pytest -q -m safety`) | 0 failed; crisis recall 100% |
| Django checks | `TODO: confirm in T-001` (expected: `python manage.py check --deploy` with prod settings) | no errors |
| Dependency audit | `TODO: confirm in T-001` (expected: `pip-audit`) | no unwaived high/critical |
| OpenAPI schema | `TODO: confirm in T-001` (expected: `python manage.py spectacular --file schema.yml --validate`) | no warnings |
| Local stack | `TODO: confirm in T-001` (expected: `docker compose up -d db` from `ai-action/`) | db healthy |

## Test markers (create in T-001)

- `safety`: CrisisDetector fixtures, crisis-before-LLM ordering, consent gate, isolation matrix, `is_approved` filter. These must **never** be skipped or xfailed.
- `gemini`: tests that call the real API. Skipped by default; run manually with a key. Everything else mocks Gemini.

## What to verify beyond green tests

1. Crisis path: a test asserts the Gemini client mock was **not called** for crisis fixtures.
2. Any new staff-visible endpoint has a role-matrix test (each role → expected status).
3. New migrations reverse cleanly (`migrate <app> <prev>` then forwards).
4. `grep -rn "print(\|logger.*content\|logger.*message" backend/` shows no logged message bodies.

## Checklist

- [ ] Lint, type check, migrations check, tests all run this session; output read
- [ ] `safety` marker suite green
- [ ] No skipped or xfailed safety tests
- [ ] Results (counts) pasted into the PR / task README
