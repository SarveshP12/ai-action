---
name: self-review-checklist
description: Use before calling any AI ACTION task, fix or PR done. The gate - acceptance criteria evidenced, build/tests run and passed, no secrets or PII, CLAUDE.md safety rules respected, a ponytail-review pass, and docs/task status updated.
---

# Self-review checklist (definition-of-done gate)

Run this **in order** at the end of every task. Each box needs **evidence** (command output, file:line, screenshot), not a feeling. If a box can't be ticked, the task is not done: say which and why.

## 1. Acceptance criteria

- [ ] Re-read the task README's **Acceptance criteria**. For each AC, write `ACn ✅ <evidence>` (test name + result, API response, or click-path observed).
- [ ] Nothing outside the task's **Scope** was built (out-of-scope items are deferred to the named task).

## 2. Build and tests (run them now and read the output)

- [ ] `backend-build-test-verify` and/or `frontend-build-test-verify` commands run this session. Paste the summary lines.
- [ ] `safety` suites green; no skipped/xfailed safety tests.
- [ ] Every new branch of logic has a test that would fail if it broke.

## 3. Safety rules from CLAUDE.md

- [ ] Crisis: every path to Gemini goes through `CrisisDetector` first, and a test asserts Gemini isn't called on crisis fixtures.
- [ ] No `GEMINI_API_KEY`, encryption, HMAC or JWT keys reachable from `NEXT_PUBLIC_*` or client code.
- [ ] Staff-visible student data is gated by a consent record (or logged break-glass); staff never see transcripts.
- [ ] RAG queries filter `is_approved=True` in SQL; uncited answers are suppressed.
- [ ] Every staff read/export/transfer/consent change writes an audit event.
- [ ] Sensitive fields are encrypted at rest.
- [ ] Logs and errors contain IDs only, with no PII or message bodies (grep your diff for `logger`, `print`, `console.log`).
- [ ] Every changed path is under `ai-action/` (`git status --porcelain`).

## 4. Secrets and PII in the diff

- [ ] `git diff` has no keys, tokens, passwords, `.env` files, or real-looking personal data (fixtures use Priya/Tom/Dr Shah-style synthetic data).

## 5. Ponytail review pass

Run the **`ponytail-review`** skill on your diff, then confirm:
- [ ] **No over-building:** nothing beyond the acceptance criteria (no speculative options, abstractions or config).
- [ ] Every deliberate shortcut carries a `ponytail:` comment with its limit and upgrade path.
- [ ] **No safety-exempt code was cut or weakened:**
  - crisis screening and the helpline banner
  - consent gates
  - audit logging
  - field encryption
  - permission checks
  - the `is_approved` filter
  - input validation

  If `ponytail-review` suggests deleting any of these, reject that suggestion ([D-21](../../../docs/decisions.md#d-21)).
- [ ] Fix every "Must fix" finding from `ponytail-review`.

## 6. Review agent

- [ ] Ran the agent named in the task README's "Agent to review". No open high-severity findings (or each one is fixed and re-checked).

## 7. Docs and status

- [ ] Task README `Status` updated (`in-review`/`done`) and board row in `docs/tasks/README.md` updated.
- [ ] `docs/api.md` / `CLAUDE.md` commands / `.env.example` updated if affected.
- [ ] New open questions added to `docs/decisions.md`.
- [ ] `docs/session-notes.md` updated (done, open questions, next up).

When all boxes are ticked, report: the AC evidence list, test counts, ponytail shortcuts added, and the review agent verdict.
