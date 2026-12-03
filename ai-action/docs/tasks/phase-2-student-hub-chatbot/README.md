# Phase 2: Student hub, widgets and the 3-stage chatbot

**Dates:** 3–5 Dec 2026 · **Gate:** GATE-2, end of 5 Dec, chatbot feature freeze (PRD §11)

## Goal

Build the student half of the hero journey (J1) and the crisis path (J1b), with every safety gate in place:
1. the deterministic CrisisDetector runs before any LLM call;
2. Stage 1 empathy;
3. opt-in Stage 2 RAG over approved documents only, with `[S#]` citations and suppression;
4. Stage 3 department routing with an editable, consent-gated concern summary;
5. booking that creates an appointment and a case.

Around it, build the gamified Student Hub: mood pulse, private streaks, quests, badges, the ranked content library and campus widgets.

## Demo outcome at the end of the phase

On the deployed site, logged in as Priya:
1. Complete the Daily Mood Pulse; the streak goes 5 → 6; a quest ticks.
2. Open chat: "I feel overwhelmed with my exams and can't focus." Stage 1 validates her feelings.
3. Say yes to guidance; the mitigating-circumstances answer appears with `[S1]` citations, version tag and link.
4. Ask for a person; the classifier suggests PAT/Wellbeing; edit the summary, tick consent, book a PAT slot.
5. A new chat with a seeded crisis phrase shows the static crisis banner instantly, with no AI reply. The high-risk event is in the audit log.

## Tasks

| ID | Title | Priority | Est | Owner | Status |
|---|---|---|---|---|---|
| [T-008](T-008-crisis-detector-banner/README.md) | CrisisDetector + helpline banner + fixtures | P0 | 0.75d | unassigned | todo |
| [T-009](T-009-rag-corpus-ingestion/README.md) | RAG corpus manager: upload, chunk, embed, approve | P0 | 0.75d | unassigned | todo |
| [T-010](T-010-rag-retrieval-citations/README.md) | Stage 2 retrieval, citations, suppression | P0 | 0.75d | unassigned | todo |
| [T-011](T-011-chat-orchestrator-stage1/README.md) | Chat orchestrator, Stage 1, opt-in gate, streaming UI | P0 | 1d | unassigned | todo |
| [T-012](T-012-stage3-consent-summary/README.md) | Stage 3 classifier + consent-gated summary | P0 | 1d | unassigned | todo |
| [T-013](T-013-booking-case-creation/README.md) | Slots, booking, case creation | P0 | 0.75d | unassigned | todo |
| [T-014](T-014-student-hub-gamification/README.md) | Hub: mood pulse, streaks, quests, badges | P0 | 1d | unassigned | todo |
| [T-015](T-015-content-library-ranking/README.md) | Content library + ranking + tools | P0 | 0.5d | unassigned | todo |
| [T-016](T-016-campus-widgets-events/README.md) | Campus widgets: events + travel (mock) | P1 | 0.5d | unassigned | todo |

## Order

```mermaid
flowchart LR
  T008[T-008 CrisisDetector] --> T011[T-011 chat + Stage 1]
  T011 --> T010[T-010 Stage 2 RAG]
  T009[T-009 corpus] --> T010
  T011 --> T012[T-012 Stage 3 + consent]
  T012 --> T013[T-013 booking]
  T014[T-014 hub] --> T015[T-015 content]
  T014 --> T016[T-016 widgets]
```

**Lanes:**
- **AI:** T-008 → T-011 → T-012 → T-013.
- **RAG:** T-009 → T-010, which plugs into T-011's orchestrator.
- **Hub:** T-014 → T-015 / T-016.

## Exit criteria

- [ ] Crisis fixture set ≥ 50 phrases, 100% recall, Gemini mock never called on CRISIS (T-008)
- [ ] Banner renders with API/Gemini down (T-008)
- [ ] RAG: unapproved docs never retrieved; uncited answers suppressed; citations show version tag + URL (T-009/T-010)
- [ ] Stage gating: Stage 2 only after explicit opt-in; "talk to a person" jumps to Stage 3 from any stage (T-011)
- [ ] Summary editable, unticked consent, exact text stored, withdrawal hides it (T-012)
- [ ] Booking creates appointment + case + consent in one transaction; double booking → 409 (T-013)
- [ ] Hub works: pulse encrypted at rest, private streak, quests, badges, ranked content (T-014/T-015)
- [ ] J1 + J1b pass on the **deployed** site (GATE-2)

## Risks

| Risk | Mitigation |
|---|---|
| Gemini latency/outage | Timeouts, circuit breaker, Stage 1 template fallback, demo answer cache (`performance-tuning`, `error-handling`) |
| CrisisDetector misses phrasing | Fixture-first rule changes; conservative matching; negation never → CLEAR; always-visible "Get help now" |
| Weak RAG answers | Small clean synthetic corpus ([D-11](../../decisions.md#d-11)); tuned `RAG_MIN_SCORE`; suppression over guessing |
| SSE buffering on host | Verified in T-002; fallback is a non-streamed reply (cut item 9) |
| Gamification reads as trivialising | `frontend-design` rules; copy review; no leaderboards |

## Hand-off to phase 3

Phase 3 receives:
- `Case`, `Appointment`, `ConcernSummary` + `Consent` records created by real student flows;
- crisis escalation events for the escalation grid (CASE-5);
- mood logs and quest data for exec aggregates;
- the `can_view_summary` gate, which staff and PAT views must call.
