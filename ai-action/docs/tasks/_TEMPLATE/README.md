# T-0NN: <Title>

<!--
How to use this template:
- Copy this folder to docs/tasks/<phase-folder>/T-0NN-short-slug/ and fill every section.
- Keep all 15 "## N. ..." headings exactly as written; docs/tasks/check_setup.py checks them.
- Write for a teammate (or a fresh Claude session) who has never read the PRD: they must be able to build the task from this file alone.
- "TBD" is only allowed under section 14. Aim for 150+ lines of real content.
- Paths are relative to ai-action/. Requirement IDs come from docs/requirements-index.md.
-->

## 1. Header

| Field | Value |
|---|---|
| ID | T-0NN |
| Title | <title> |
| Phase | <1 Foundations · 2 Student hub & chatbot · 3 Staff, PAT & exec · 4 Safety, deploy & demo> |
| Area | <backend · frontend · full-stack · infra · docs> |
| Priority | <P0 · P1 · P2> |
| Estimate | <0.25d · 0.5d · 0.75d · 1d> |
| Depends on | [T-0XX](../../<phase>/T-0XX-slug/README.md) |
| Blocks | [T-0YY](../../<phase>/T-0YY-slug/README.md) |
| Owner | unassigned |
| Status | todo |

## 2. Summary

2–3 plain-English sentences: what gets built, and what a user can do afterwards that they couldn't before.

## 3. Why this matters

- **User problem (PRD):** the problem from PRD §2/§5 in one or two sentences.
- **Requirements:** `ID` with a PRD section link, e.g. [BOT-8](../../../PRD.md#63-stepped-care-chatbot), …
- **Evaluation checklist:** which CHK item this serves (or "none, supporting").
- **Journey:** J1/J1b/J2/J3/J4/J5 step it enables.

## 4. User stories / flows

Who does what, step by step (student Priya, wellbeing adviser Tom, PAT Dr Shah, Finance dept admin, Director, platform admin).

**Happy path**
1. …

**Failure path(s)** (at least one: wrong role, no consent, Gemini down, invalid input, …)
1. …

## 5. Scope / Out of scope

**In scope**
- …

**Out of scope** (name what is deferred and to which task)
- … → T-0XX

## 6. Technical design

### Data model
Django app + model, each field with type, constraints, and indexes; say which fields are **encrypted** (AES-256-GCM, per-user key). Map to the PRD §9.2 table names.

### API contract
For each endpoint: method, path (under `/api/v1/`), auth/role, request JSON example, response JSON example, and error codes using the shared envelope `{"error": {"code", "message", "details", "request_id"}}`.

### Frontend
Routes/pages with route group (`(student)`, `(staff)`, `(pat)`, `(exec)`, `(admin)`), components, which are Server vs Client Components, and the loading / empty / error states.

### AI / RAG (if relevant, else "Not applicable" with one line why)
Prompt outline; inputs passed to Gemini and what is deliberately withheld; retrieval filter (`is_approved=True`); citation format `[S#]`; fallback when Gemini fails.

### Sequence
A Mermaid `sequenceDiagram` or `flowchart` for any multi-step flow (chat stages, consent, escalation, booking, transfer).

## 7. Implementation steps

Ordered, numbered, small enough to tick off; each names the files to create or edit (paths under `ai-action/`).

1. [ ] Create `backend/<app>/models.py` …
2. [ ] …

## 8. Acceptance criteria

Numbered and checkable: an observable behaviour, API response or passing test.

1. **AC1:** …

## 9. Test plan

Exact cases.
- **Unit:** …
- **Integration (API):** …
- **E2E / component:** …
- **Safety fixtures** (for safety tasks): positive and negative crisis phrases, consent/isolation cases.

## 10. Verification / demo steps

Exact commands and click-paths that prove each AC (use the commands from the `*-build-test-verify` skills), plus what to show judges.

## 11. Safety, privacy & GDPR notes

Required for anything touching chat, student data or staff access: consent, audit events written, encryption, retention, and what must never be logged. Mark the **Ponytail-exempt** parts explicitly.

## 12. Ponytail guidance

- **Simplest acceptable implementation for the demo:** …
- **Allowed shortcuts** (each gets a `ponytail: <limit>, <upgrade path>` comment): …
- **Not allowed** (exempt): crisis screening/banner, consent gates, audit logging, field encryption, permission checks, `is_approved` filter, input validation, plus anything task-specific.

## 13. Skills to load / Agent to review

- **Skills to load:** `ponytail`, … (from `backend/.claude/skills/`, `frontend/.claude/skills/`, `.claude/skills/`)
- **Agent to review:** `<agent-name>` (+ `security-reviewer` / `safety-consent-auditor` when relevant)

## 14. Risks / open questions / decisions needed

- Risk: … mitigation: …
- Decision: [D-XX](../../../decisions.md#d-xx) …

## 15. Definition of done

- [ ] All acceptance criteria met, with evidence recorded in the PR
- [ ] Tests in the test plan written and passing (build-test-verify commands run, output read)
- [ ] Review agent run: no high-severity findings open
- [ ] `self-review-checklist` run (incl. `ponytail-review` pass)
- [ ] Status updated here and on the board; `docs/session-notes.md` updated
