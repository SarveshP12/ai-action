# AI ACTION task board

Build plan for the 8 Dec 2026 demo. Source of truth for scope: [`../PRD.md`](../PRD.md). Requirement IDs: [`../requirements-index.md`](../requirements-index.md). Requirement → task mapping: [`traceability.md`](traceability.md). Open choices: [`../decisions.md`](../decisions.md).

## How to use these docs

1. **Pick a task** from the board below whose `Depends on` tasks are `done` (or far enough along). Set yourself as `Owner` and `Status: in-progress`, both here and in the task README.
2. **Read the phase README** for context and exit criteria, then **read the task README in full**. It is written so you can build the task without re-reading the PRD.
3. **Load the skills** listed under "Skills to load" (always `ponytail`; `wellbeing-safety` for anything touching chat, student data or staff access), on a branch named `feat/T-0NN-slug` (see the `git-commit` skill).
4. **Build** in the order of the README's Implementation steps. Keep to Scope; deferred items name the task that owns them.
5. **Verify:** run the `*-build-test-verify` commands, walk the Verification / demo steps, then run the "Agent to review" and `self-review-checklist`.
6. **Update status:** the task README header, this board, and `../session-notes.md`. Raise new questions in `../decisions.md`.

Status values: `todo` · `in-progress` · `in-review` · `done` · `cut`. Owners stay `unassigned` until [D-15](../decisions.md#d-15) is answered.

## Board

| ID | Title | Phase | Priority | Depends on | Est | Owner | Status |
|---|---|---|---|---|---|---|---|
| [T-001](phase-1-foundations/T-001-scaffold/README.md) | Scaffold Next 16 + DRF + Postgres/pgvector; fill real commands | 1 | P0 | none | 0.5d | unassigned | in review |
| [T-002](phase-1-foundations/T-002-deploy-skeleton/README.md) | Deploy skeleton day 1 (Vercel + API host + DB), health check | 1 | P0 | T-001 | 0.5d | unassigned | todo |
| [T-003](phase-1-foundations/T-003-ci-pipeline/README.md) | CI workflow (path-filtered, safety suite required) | 1 | P1 | T-001 | 0.25d | unassigned | todo |
| [T-004](phase-1-foundations/T-004-auth-role-routing/README.md) | Auth: JWT cookies, roles, role routing, demo role switcher | 1 | P0 | T-001 | 1d | unassigned | todo |
| [T-005](phase-1-foundations/T-005-departments-tenant-isolation/README.md) | 15 departments, staff assignments, tenant isolation + RLS | 1 | P0 | T-004 | 0.5d | unassigned | todo |
| [T-006](phase-1-foundations/T-006-encryption-audit-consent-ledger/README.md) | Field encryption, HMAC audit log, consent ledger | 1 | P0 | T-004 | 1d | unassigned | todo |
| [T-007](phase-1-foundations/T-007-seed-demo-data/README.md) | Seed / demo data command | 1 | P0 | T-005, T-006 | 0.5d | unassigned | todo |
| [T-008](phase-2-student-hub-chatbot/T-008-crisis-detector-banner/README.md) | CrisisDetector + static helpline banner + 50+ fixtures | 2 | P0 | T-004 | 0.75d | unassigned | todo |
| [T-009](phase-2-student-hub-chatbot/T-009-rag-corpus-ingestion/README.md) | RAG corpus manager: upload, chunk, embed, approve | 2 | P0 | T-006, T-007 | 0.75d | unassigned | todo |
| [T-010](phase-2-student-hub-chatbot/T-010-rag-retrieval-citations/README.md) | Stage 2: approved-only retrieval, `[S#]` citations, suppression | 2 | P0 | T-009, T-011 | 0.75d | unassigned | todo |
| [T-011](phase-2-student-hub-chatbot/T-011-chat-orchestrator-stage1/README.md) | Chat orchestrator, Stage 1 empathy, opt-in gate, streaming chat UI | 2 | P0 | T-006, T-008 | 1d | unassigned | todo |
| [T-012](phase-2-student-hub-chatbot/T-012-stage3-consent-summary/README.md) | Stage 3: department classifier + consent-gated concern summary | 2 | P0 | T-005, T-011 | 1d | unassigned | todo |
| [T-013](phase-2-student-hub-chatbot/T-013-booking-case-creation/README.md) | Appointment slots, booking, case creation | 2 | P0 | T-012 | 0.75d | unassigned | todo |
| [T-014](phase-2-student-hub-chatbot/T-014-student-hub-gamification/README.md) | Student Hub: mood pulse, streaks, quests, badges | 2 | P0 | T-006, T-007 | 1d | unassigned | todo |
| [T-015](phase-2-student-hub-chatbot/T-015-content-library-ranking/README.md) | Curated content library, rule-based ranking, breathing + reframing tools | 2 | P0 | T-014 | 0.5d | unassigned | todo |
| [T-016](phase-2-student-hub-chatbot/T-016-campus-widgets-events/README.md) | Campus widgets: events feed + registration, travel widget (mock) | 2 | P1 | T-014 | 0.5d | unassigned | todo |
| [T-017](phase-3-staff-pat-exec/T-017-staff-triage-case-view/README.md) | Staff triage queue + case view across 15 departments | 3 | P0 | T-013 | 1d | unassigned | todo |
| [T-018](phase-3-staff-pat-exec/T-018-case-transfer-escalations/README.md) | Inter-department transfer + re-consent; high-risk escalation grid | 3 | P0 | T-017 | 0.75d | unassigned | todo |
| [T-019](phase-3-staff-pat-exec/T-019-pat-caseload/README.md) | PAT caseload (active/archived), locked summaries, break-glass | 3 | P0 | T-013 | 0.75d | unassigned | todo |
| [T-020](phase-3-staff-pat-exec/T-020-journey-builder/README.md) | Learning-journey builder (7 resource types), assign to tutees | 3 | P0 | T-007 | 1d | unassigned | todo |
| [T-021](phase-3-staff-pat-exec/T-021-shared-library-clone/README.md) | Central shared library: publish, search, clone | 3 | P0 | T-020 | 0.5d | unassigned | todo |
| [T-022](phase-3-staff-pat-exec/T-022-executive-analytics/README.md) | Executive anonymised analytics dashboard | 3 | P0 | T-014, T-017 | 0.75d | unassigned | todo |
| [T-023](phase-3-staff-pat-exec/T-023-admin-audit-viewer/README.md) | Admin: audit log viewer with chain verification, user/dept management | 3 | P0 | T-005, T-006 | 0.5d | unassigned | todo |
| [T-024](phase-3-staff-pat-exec/T-024-gdpr-export-erasure/README.md) | GDPR: lawful-basis notice, export, erasure, transcript retention | 3 | P0 | T-011, T-014 | 0.5d | unassigned | todo |
| [T-029](phase-3-staff-pat-exec/T-029-stretch-journal-safewalk-forms/README.md) | Stretch: private journal, safe-walk request, department forms | 3 | P2 | T-014, T-017 | 0.5d | unassigned | todo |
| [T-025](phase-4-safety-deploy-demo/T-025-e2e-safety-consent-suite/README.md) | E2E safety/consent test pass + AI evaluation sets | 4 | P0 | T-010, T-013, T-018, T-019, T-023 | 1d | unassigned | todo |
| [T-026](phase-4-safety-deploy-demo/T-026-production-deploy-hardening/README.md) | Production deployment + demo-day hardening | 4 | P0 | T-002, T-007 | 0.5d | unassigned | todo |
| [T-027](phase-4-safety-deploy-demo/T-027-ponytail-debt-review/README.md) | Shortcut debt review (Ponytail) | 4 | P0 | T-021, T-022, T-024 | 0.25d | unassigned | todo |
| [T-028](phase-4-safety-deploy-demo/T-028-demo-script-rehearsal/README.md) | Demo script, rehearsal, backup recording, pitch, RAI note, README | 4 | P0 | T-025, T-026 | 0.75d | unassigned | todo |

**Effort:** about 20 person-days of work in 5.5 calendar days. That needs at least **3–4 people working in parallel**, or the cut line applies early ([D-15](../decisions.md#d-15)).

## Critical path to the demo

```mermaid
flowchart LR
  T001[T-001 scaffold] --> T004[T-004 auth + roles]
  T001 --> T002[T-002 deploy skeleton]
  T004 --> T006[T-006 encryption + audit + consent]
  T004 --> T008[T-008 CrisisDetector]
  T006 --> T011[T-011 chat + Stage 1]
  T008 --> T011
  T011 --> T012[T-012 Stage 3 + consent summary]
  T004 --> T005[T-005 depts + isolation]
  T005 --> T012
  T012 --> T013[T-013 booking + case]
  T013 --> T017[T-017 triage + case view]
  T013 --> T019[T-019 PAT caseload]
  T017 --> T018[T-018 transfer]
  T018 --> T025[T-025 E2E safety suite]
  T019 --> T025
  T025 --> T028[T-028 demo script + rehearsal]
  T002 --> T026[T-026 prod hardening]
  T026 --> T028
```

**Critical path:** T-001 → T-004 → T-006 → T-011 → T-012 → T-013 → T-017 → T-018 → T-025 → T-028. Any slip here moves the demo.

Two near-critical branches can slip by half a day without moving the demo:
- T-009 → T-010 (RAG), which joins at T-025;
- T-020 → T-021 (pathways), which joins at GATE-3.

## Day-by-day plan, 3–8 Dec 2026

| Day | Build | Gate (PRD §11) |
|---|---|---|
| **Wed 3 Dec** | T-001 scaffold → T-002 deploy skeleton; T-004 auth + role routing; T-005 isolation; start T-006, start T-008 (detector + fixtures) | **GATE-1 (EOD):** login + role routing on the deployed URL; student gets 403 on `/staff/*`; hosting locked ([D-07](../decisions.md#d-07)) |
| **Thu 4 Dec** | finish T-006; T-007 seed; T-008 banner; T-011 chat + Stage 1; T-009 corpus; T-014 hub; T-003 CI | All P0 phase-1 tasks done; chat Stage 1 working locally |
| **Fri 5 Dec** | T-010 Stage 2 RAG; T-012 Stage 3 + consent; T-013 booking; T-015 content; deploy | **GATE-2 (EOD):** J1 end to end on the deployed site incl. crisis path (J1b) and consent. Chatbot feature freeze |
| **Sat 6 Dec** | T-017 triage; T-018 transfer; T-019 PAT caseload; T-020 builder → T-021 library; T-022 exec; T-023 audit viewer; T-024 GDPR; T-016 widgets if ahead | **GATE-3 (EOD):** four dashboards render with seed data; publish + clone work. Overall feature freeze |
| **Sun 7 Dec** | T-025 E2E + eval sets; T-026 prod hardening; T-027 debt review; T-028 script, two rehearsals, backup recording | **GATE-4:** all automated tests green; script rehearsed twice; recording saved |
| **Mon 8 Dec** | Morning: health check, smoke-run J1/J1b/J5 on prod, reseed if needed. **Demo.** | Demo |

Every P0 task is scheduled on or before 7 Dec. Only smoke checks happen on 8 Dec.

## Cut line

Work above the line is never cut. **Below the line, cut in this order** (first item goes first) when a gate is at risk. Mark the item `cut` here and in its README, and note it in `../session-notes.md`.

```
─────────────────────── never cut (P0 safety and evaluation) ───────────────────────
 crisis screening + banner · consent gates · audit logging · field encryption ·
 permission checks / isolation · is_approved RAG filter · input validation ·
 the four CHK items · GDPR export/erasure (D-17) · seed data · deploy
──────────────────────────────────── CUT LINE ────────────────────────────────────
 1. T-029 stretch (STU-8 safe-walk, STU-9 journal, CASE-7 forms)        P2
 2. PAT-7 link preview (inside T-020)                                     P2
 3. STU-7 travel widget (inside T-016)                                    P1
 4. STU-6 recommendations/feed (inside T-016) → keep a plain events list  P1
 5. ADM-3 user/department management UI (inside T-023) → use seed + Django admin  P1
 6. EXEC-3 compliance panel (inside T-022)                                P1
 7. PAT-5 pathway assignment + PAT-2 engagement indicators                P1
 8. CASE-5 escalation grid UI (inside T-018); escalations still audited   P1
 9. BOT-11 token streaming (inside T-011) → whole-reply response + stage indicator  P1
10. T-003 CI → run suites locally and paste outputs into PRs              P1
11. BOT-10 consent-withdrawal UI (inside T-012); API stays                P1
```
