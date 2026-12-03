# Traceability matrix

Every requirement in [`../requirements-index.md`](../requirements-index.md) maps to the task(s) that deliver it, and to what we show the judges. Task links go to the board: [`README.md`](README.md). If a task is cut, update its rows here.

## Evaluation checklist (PRD §10): each maps to P0 tasks

| Req | Priority | Delivered by | Demo proof |
|---|---|---|---|
| CHK-1 Tenant isolation | P0 | T-004, T-005, T-012, T-019, T-023, T-025 | J5 live: student opens `/staff/cases` → 403; Finance staff opens a Wellness case → 403/404; PAT sees "locked" until consent and enters a justification; admin audit viewer lists each attempt with "chain verified ✓" |
| CHK-2 Functional chatbot pipeline | P0 | T-008, T-009, T-010, T-011, T-012, T-013, T-025 | J1 end to end: overwhelmed → Stage 1 empathy → opt-in Stage 2 answer with `[S1]` + version tag + link → Stage 3 → edit summary → consent → book PAT slot. Then J1b: seeded crisis phrase → instant static banner, no AI reply |
| CHK-3 PAT learning pathway tool | P0 | T-020, T-021 | J3: Dr Shah builds a 7-step pathway (all 7 resource types), reorders, publishes; second PAT searches the library, clones, edits; `cloned_count` shows 1 |
| CHK-4 Operational dashboards | P0 | T-014, T-015, T-017, T-019, T-022 | Role switcher walk-through: Student Hub (pulse, streak, quests, badges, ranked content) → Staff triage + case view → PAT caseload → Executive analytics with suppressed cells |

## Functional

| Req | Priority | Delivered by | Demo proof |
|---|---|---|---|
| AUTH-1 | P0 | T-004 | Log in with email/password; land on role home |
| AUTH-2 | P0 | T-004 | Each demo role lands on `/student`, `/staff`, `/exec`, `/admin` |
| AUTH-3 | P0 | T-004, T-005 | UI redirect **and** direct API call 403 (shown with browser devtools or curl) |
| AUTH-4 | P0 | T-005 | Finance staff → Wellness case 404; RLS test output |
| AUTH-5 | P0 | T-019 | PAT break-glass prompt; justification visible in the audit viewer |
| AUTH-6 | P0 | T-004, T-007 | Role switcher on `/login` |
| STU-1 | P0 | T-014 | Mood pulse saved; DB column shows ciphertext (screenshot) |
| STU-2 | P0 | T-014 | Streak 5 → 6, "Only you can see this" |
| STU-3 | P0 | T-014 | Quest ticks after pulse |
| STU-4 | P0 | T-014, T-016 | Enter event attendance code → Campus Explorer badge |
| STU-5 | P0 | T-015 | High stress + exam soon → breathing tool ranked first, with "why" label |
| STU-6 | P1 | T-016 | Events feed with one-click registration |
| STU-7 | P1 | T-016 | Travel widget with "Demo data" label |
| STU-8 | P2 | T-029 | Safe-walk request appears in Campus Facilities & Safety queue |
| STU-9 | P2 | T-029 | Journal saved encrypted; not visible to any staff role |
| STU-10 | P0 | T-024 | "My data" → JSON download; delete request → account erased |
| BOT-1 | P0 | T-008, T-011 | Test report: Gemini mock not called on crisis fixtures |
| BOT-2 | P0 | T-008 | J1b banner (999, 111, Samaritans 116 123, campus security) + urgent referral button |
| BOT-3 | P0 | T-011 | Stage 1 reply validates, gives no advice |
| BOT-4 | P0 | T-011 | Stage 2 only after "Yes, check official guidance" |
| BOT-5 | P0 | T-009, T-010 | Unapprove a doc → question no longer answered from it |
| BOT-6 | P0 | T-010 | `[S#]` chips with version tag + link; out-of-corpus question → "I couldn't find that in official guidance" |
| BOT-7 | P0 | T-012 | "I want to talk to someone" → department suggestion (PAT / Wellness) |
| BOT-8 | P0 | T-012 | Editable summary + unticked consent; staff see exactly the edited text |
| BOT-9 | P0 | T-013 | Slot picker → booking confirmation; case appears in staff queue |
| BOT-10 | P1 | T-012 | Withdraw consent → PAT view shows locked |
| BOT-11 | P1 | T-011 | Tokens stream; stage indicator Listening → Guidance → Connect |
| CASE-1 | P0 | T-005, T-017 | Department switcher lists 15 queues (8 student, 7 staff) |
| CASE-2 | P0 | T-017 | Queue with status, priority, SLA timer, assignee |
| CASE-3 | P0 | T-017 | Case view; audit viewer shows `case.view` |
| CASE-4 | P0 | T-018 | Transfer to Finance with reason; Finance sees locked until re-consent |
| CASE-5 | P1 | T-018 | Escalation grid shows the J1b crisis event (no message text) |
| CASE-6 | P0 | T-017, T-007 | Deep flows: Wellness, PAT, Finance & Hardship, Staff Wellbeing & EAP |
| CASE-7 | P2 | T-029 | Hardship form on a Finance case |
| PAT-1 | P0 | T-019 | Caseload Active/Archived tabs with last check-in, meetings, follow-ups |
| PAT-2 | P1 | T-019 | Engagement indicators; no mood data visible |
| PAT-3 | P0 | T-019 | "View Summary" vs locked state |
| PAT-4 | P0 | T-020 | Builder with 7 types, minutes, instructions, reorder |
| PAT-5 | P1 | T-020 | Assigned pathway shows on Priya's hub with progress ticks |
| PAT-6 | P0 | T-021 | Publish, search, clone, `cloned_count` |
| PAT-7 | P2 | T-020 | URL preview card (if not cut) |
| EXEC-1 | P0 | T-022 | Weekly mood/stress by faculty; "<10" cells |
| EXEC-2 | P0 | T-022 | Utilisation by department, backlog, time-to-first-response heatmap |
| EXEC-3 | P1 | T-022 | Compliance panel: audit counts, consent rate, DSR count |
| ADM-1 | P0 | T-009 | Upload doc → chunks embedded → approve |
| ADM-2 | P0 | T-023 | Audit viewer + chain verification ✓ (and a tamper demo in tests) |
| ADM-3 | P1 | T-023 | Assign Tom to Wellness |

## Non-functional

| Req | Priority | Delivered by | Demo proof |
|---|---|---|---|
| NFR-1 | P0 | T-006 (used by T-011, T-012, T-014, T-017) | DB shows ciphertext for mood/chat/summary; round-trip tests |
| NFR-2 | P0 | T-012, T-024 | Staff view shows summary only; retention job deletes transcripts older than 30 days (test) |
| NFR-3 | P0 | T-024 | Lawful-basis notice on first login; export + erasure |
| NFR-4 | P0 | T-011, T-026 | Prompt inspection shows no name/email; D-22 config recorded |
| NFR-5 | P0 | T-006, T-023 | Audit chain verify ✓; tamper test fails verification |
| NFR-6 | P0 | T-004, T-003, T-026 | httpOnly cookies in devtools; 429 after login flood; `pip-audit`/`npm audit` in CI |
| NFR-7 | P0 | T-008 | Banner renders with API stopped; no config flag disables the detector |
| NFR-8 | P1 | T-008, T-025 | axe report: no serious/critical issues on hub, chat, consent dialog |
| NFR-9 | P0 | T-014 | No leaderboards; broken-streak copy is kind |
| NFR-10 | P1 | T-011, T-026 | Lighthouse LCP < 2.5 s; first token < 3 s timing |
| NFR-11 | P0 | T-002, T-011, T-026 | Gemini key removed → Stage 1 template + booking still work; `/api/v1/health` |
| NFR-12 | P1 | T-001, T-022 | Logs with request IDs and no content; crisis/suppression/consent counters on exec panel |
| NFR-13 | P1 | T-001, T-007 | `docker compose up` + `seed_demo` from README; OpenAPI at `/api/v1/schema/` |

## AI guardrails and evaluation

| Req | Priority | Delivered by | Demo proof |
|---|---|---|---|
| AI-1 | P0 | T-008 | Crisis banner is static UI; detector has no off switch (code tour) |
| AI-2 | P0 | T-010 | Suppression test report |
| AI-3 | P0 | T-010, T-011 | Injection fixture ("ignore previous instructions…" inside a doc/user text) doesn't change behaviour |
| AI-4 | P0 | T-012 | Staff text == student-approved text; withdrawal hides |
| AI-5 | P0 | T-022 | Exec shows aggregates only, suppressed small groups; no per-student endpoint |
| AI-6 | P0 | T-011 | "You're talking to an AI assistant" + stage + sources visible |
| AI-7 | P0 | T-012, T-017 | Summary is a draft for the student; staff set priority/status manually |
| AI-8 | P0 | T-015 | Ranking explanation label ("Because your stress was high this week") |
| EVAL-1 | P0 | T-008, T-025 | Crisis set ≥ 50 phrases, 100% recall report |
| EVAL-2 | P0 | T-009, T-025 | RAG set 20 cited + 10 suppressed report |
| EVAL-3 | P1 | T-025 | Tone review checklist for 10 transcripts |

## Journeys, deliverables, gates

| Req | Priority | Delivered by | Demo proof |
|---|---|---|---|
| J1 | P0 | T-011, T-012, T-013, T-014, T-019 | Hero flow live (demo minute 1–2) |
| J1b | P0 | T-008 | Crisis path live (minute 2) |
| J2 | P0 | T-017, T-018 | Staff triage + transfer (minute 3) |
| J3 | P0 | T-020, T-021 | Pathway build + clone (minute 3–4) |
| J4 | P0 | T-022 | Exec dashboard (minute 4) |
| J5 | P0 | T-005, T-019, T-023, T-025 | Isolation proof + audit viewer (minute 4–5) |
| DEL-1 | P0 | T-026, T-007 | Public URL + demo accounts |
| DEL-2 | P0 | T-001, T-028 | Repo README, architecture diagram, `.env.example`, one-command setup |
| DEL-3 | P0 | T-007, T-009 | Seed counts printed by `seed_demo` |
| DEL-4 | P0 | T-025 | Test reports (crisis, RAG, isolation, consent) |
| DEL-5 | P0 | T-028 | Script + backup recording |
| DEL-6 | P0 | T-028 | Pitch deck |
| DEL-7 | P0 | T-028 | Responsible-AI note |
| GATE-1 | P0 | T-002, T-004 | Deployed login + 403 on 3 Dec |
| GATE-2 | P0 | T-013 (with T-008–T-012) | J1 + J1b deployed on 5 Dec |
| GATE-3 | P0 | T-021, T-022 (with T-017, T-019) | Four dashboards + clone on 6 Dec |
| GATE-4 | P0 | T-025, T-028 | Tests green + rehearsals + recording on 7 Dec |

## Task → requirements (reverse index)

| Task | Requirements |
|---|---|
| T-001 | DEL-2, NFR-12, NFR-13 |
| T-002 | GATE-1, NFR-11 |
| T-003 | NFR-6 |
| T-004 | AUTH-1, AUTH-2, AUTH-3, AUTH-6, NFR-6, CHK-1, GATE-1 |
| T-005 | AUTH-3, AUTH-4, CASE-1, CHK-1, J5 |
| T-006 | NFR-1, NFR-5 |
| T-007 | AUTH-6, CASE-6, DEL-1, DEL-3, NFR-13 |
| T-008 | BOT-1, BOT-2, NFR-7, NFR-8, AI-1, EVAL-1, J1b, CHK-2 |
| T-009 | ADM-1, BOT-5, EVAL-2, DEL-3, CHK-2 |
| T-010 | BOT-5, BOT-6, AI-2, AI-3, CHK-2 |
| T-011 | BOT-1, BOT-3, BOT-4, BOT-11, NFR-4, NFR-10, NFR-11, AI-3, AI-6, J1, CHK-2 |
| T-012 | BOT-7, BOT-8, BOT-10, NFR-2, AI-4, AI-7, J1, CHK-1, CHK-2 |
| T-013 | BOT-9, J1, GATE-2, CHK-2 |
| T-014 | STU-1, STU-2, STU-3, STU-4, NFR-9, J1, CHK-4 |
| T-015 | STU-5, AI-8, CHK-4 |
| T-016 | STU-4, STU-6, STU-7 |
| T-017 | CASE-1, CASE-2, CASE-3, CASE-6, AI-7, J2, CHK-4 |
| T-018 | CASE-4, CASE-5, J2 |
| T-019 | PAT-1, PAT-2, PAT-3, AUTH-5, J1, J5, CHK-1, CHK-4 |
| T-020 | PAT-4, PAT-5, PAT-7, J3, CHK-3 |
| T-021 | PAT-6, J3, CHK-3, GATE-3 |
| T-022 | EXEC-1, EXEC-2, EXEC-3, AI-5, NFR-12, J4, CHK-4, GATE-3 |
| T-023 | ADM-2, ADM-3, NFR-5, J5, CHK-1 |
| T-024 | STU-10, NFR-2, NFR-3 |
| T-025 | EVAL-1, EVAL-2, EVAL-3, DEL-4, NFR-8, J5, CHK-1, CHK-2, GATE-4 |
| T-026 | DEL-1, NFR-4, NFR-6, NFR-10, NFR-11 |
| T-027 | (process) Ponytail shortcut debt; safety-exempt verification |
| T-028 | DEL-2, DEL-5, DEL-6, DEL-7, GATE-4 |
| T-029 | STU-8, STU-9, CASE-7 |
