# Requirements index

This is a flat list of every requirement in [`PRD.md`](PRD.md). **Requirement IDs:** the PRD's own IDs (`AUTH-1`, `BOT-6`, …) are kept as they are. Requirements the PRD lists without an ID got one here: `NFR-*` for non-functional (§7), `AI-*` for guardrails (§8.2), `EVAL-*` for AI evaluation (§8.3), `CHK-*` for evaluation-checklist items (§10), `DEL-*` for deliverables (§10), `J*` for journeys (§5) and `GATE-*` for sprint gates (§11). "R-xx" elsewhere in the setup docs means any ID in this table (see [D-03](decisions.md#d-03)). Every ID maps to tasks in [`tasks/traceability.md`](tasks/traceability.md).

**Priority rule.** **P0** (demo-critical) means one of these:
- the requirement is named in the evaluation checklist (§10);
- the hero journey or the demo can't work without it;
- it is a privacy or safety NFR ("release blockers", §7).

**P1** means Should, or a non-blocking NFR. **P2** means Could.

## Evaluation checklist (§10): all P0

| ID | Requirement | PRD section | Priority |
|---|---|---|---|
| CHK-1 | Tenant isolation: AUTH-2, AUTH-3, AUTH-4, AUTH-5, BOT-8, audit log. Proof: J5 | [§10](PRD.md#10-evaluation-checklist-and-deliverables) | P0 |
| CHK-2 | Functional chatbot pipeline: BOT-1 to BOT-9. Proof: J1 end to end, then J1b | [§10](PRD.md#10-evaluation-checklist-and-deliverables) | P0 |
| CHK-3 | PAT learning pathway tool: PAT-4, PAT-6. Proof: J3 | [§10](PRD.md#10-evaluation-checklist-and-deliverables) | P0 |
| CHK-4 | Operational dashboards: STU-1–5, CASE-2–3, PAT-1, EXEC-1–2. Proof: role-switch through four views | [§10](PRD.md#10-evaluation-checklist-and-deliverables) | P0 |

## Functional (§6)

| ID | Requirement | PRD section | Priority |
|---|---|---|---|
| AUTH-1 | Email/password login issuing JWT (access + refresh); role routing after login | [§6.1](PRD.md#61-authentication-roles-and-isolation) | P0 |
| AUTH-2 | Role claim routes STUDENT→`/student/*`, STAFF/PAT/DEPT_ADMIN→`/staff/*`, exec→`/exec/*`, SYSTEM_ADMIN→`/admin/*` | [§6.1](PRD.md#61-authentication-roles-and-isolation) | P0 |
| AUTH-3 | Next.js route guard and DRF permission classes both block cross-portal routes | [§6.1](PRD.md#61-authentication-roles-and-isolation) | P0 |
| AUTH-4 | Department scoping in queryset and Postgres RLS | [§6.1](PRD.md#61-authentication-roles-and-isolation) | P0 |
| AUTH-5 | Break-glass access needs a typed justification and writes an audit entry (Should, but named in CHK-1) | [§6.1](PRD.md#61-authentication-roles-and-isolation) | P0 |
| AUTH-6 | Seeded demo accounts for every role plus a role switcher on the login page | [§6.1](PRD.md#61-authentication-roles-and-isolation) | P0 |
| STU-1 | Daily Mood & Symptom Pulse (mood 1–5, sleep, stress), encrypted at rest | [§6.2](PRD.md#62-student-hub) | P0 |
| STU-2 | Private streaks; no public leaderboards | [§6.2](PRD.md#62-student-hub) | P0 |
| STU-3 | Quests (mood pulse, mindfulness, campus walk) with completion state | [§6.2](PRD.md#62-student-hub) | P0 |
| STU-4 | Campus Explorer badges for verified attendance (Should, but named in CHK-4 via STU-1–5) | [§6.2](PRD.md#62-student-hub) | P0 |
| STU-5 | Curated content library ranked by recent stress and upcoming exams | [§6.2](PRD.md#62-student-hub) | P0 |
| STU-6 | Community feed with recommended events; one-click registration | [§6.2](PRD.md#62-student-hub) | P1 |
| STU-7 | Travel widget (rail, shuttle, cycle hub), public feed or clearly labelled mock | [§6.2](PRD.md#62-student-hub) | P1 |
| STU-8 | Safe-walk escort request routed to Campus Facilities & Safety | [§6.2](PRD.md#62-student-hub) | P2 |
| STU-9 | Private journal encrypted with the student's key, never visible to staff | [§6.2](PRD.md#62-student-hub) | P2 |
| STU-10 | "My data": JSON export and delete-my-account request (raised to P0 by NFR-3, see [D-17](decisions.md#d-17)) | [§6.2](PRD.md#62-student-hub) | P0 |
| BOT-1 | Every user message passes the deterministic CrisisDetector before any LLM call | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-2 | Crisis hit: skip the LLM, show the banner, offer urgent referral, log a high-risk event | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-3 | Stage 1: empathetic validation, no advice until the student is ready | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-4 | Stage 2 only after explicit opt-in | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-5 | RAG only from `is_approved = TRUE`, top-k cosine with a minimum score | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-6 | `[S#]` citations with `version_tag` and `official_url`; uncited or low-confidence answers suppressed | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-7 | Stage 3 on request or unresolved Stage 2; classify into 1 of 8 student departments | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-8 | Consent-gated, editable AI Concern Summary, shared only after consent | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-9 | Booking: available slots for the department or PAT; creates appointment + case | [§6.3](PRD.md#63-stepped-care-chatbot) | P0 |
| BOT-10 | Withdraw consent: summary hidden from staff, withdrawal logged | [§6.3](PRD.md#63-stepped-care-chatbot) | P1 |
| BOT-11 | Streaming responses and stage indicator (Listening → Guidance → Connect) | [§6.3](PRD.md#63-stepped-care-chatbot) | P1 |
| CASE-1 | All 15 departments (8 student-facing, 7 staff-facing) seeded with queues | [§6.4](PRD.md#64-staff-case-management-15-departments) | P0 |
| CASE-2 | Unified triage queue: status, priority, SLA timer, assignee | [§6.4](PRD.md#64-staff-case-management-15-departments) | P0 |
| CASE-3 | Case view: consented summary, notes, appointments, history; every view logged | [§6.4](PRD.md#64-staff-case-management-15-departments) | P0 |
| CASE-4 | Inter-department transfer with reason; student told; summary re-consented | [§6.4](PRD.md#64-staff-case-management-15-departments) | P0 |
| CASE-5 | High-risk escalation grid for Wellness duty staff | [§6.4](PRD.md#64-staff-case-management-15-departments) | P1 |
| CASE-6 | Deep flows: Wellness, PAT, Finance & Hardship, Staff Wellbeing & EAP | [§6.4](PRD.md#64-staff-case-management-15-departments) | P0 |
| CASE-7 | Department-specific forms (hardship, RAP, visa) | [§6.4](PRD.md#64-staff-case-management-15-departments) | P2 |
| PAT-1 | Caseload: Active/Archived cohorts, last check-in, meetings, follow-ups | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P0 |
| PAT-2 | Engagement indicators without mood data | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P1 |
| PAT-3 | "View Summary" only for consented summaries; otherwise locked | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P0 |
| PAT-4 | Journey Builder: 7 resource types, URL, instructions, minutes, drag reorder | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P0 |
| PAT-5 | Assign pathway to tutees; progress ticks on the Hub | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P1 |
| PAT-6 | Publish to Central Shared Library; search; clone (`cloned_count`) | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P0 |
| PAT-7 | Link preview / metadata fetch for resource URLs | [§6.5](PRD.md#65-pat-dashboard-and-learning-journeys) | P2 |
| EXEC-1 | Anonymised mood/stress trends by week and faculty; groups under 10 suppressed | [§6.6](PRD.md#66-executive-analytics-and-admin) | P0 |
| EXEC-2 | Service utilisation by department, backlog, time-to-first-response heatmap | [§6.6](PRD.md#66-executive-analytics-and-admin) | P0 |
| EXEC-3 | Compliance panel: audit events, consent rates, data-subject requests | [§6.6](PRD.md#66-executive-analytics-and-admin) | P1 |
| ADM-1 | RAG corpus manager: upload, chunk + embed, version tag + URL, approve/unapprove | [§6.6](PRD.md#66-executive-analytics-and-admin) | P0 |
| ADM-2 | Audit log viewer with hash-chain verification (Should, but CHK-1's demo proof uses it) | [§6.6](PRD.md#66-executive-analytics-and-admin) | P0 |
| ADM-3 | User and department assignment management | [§6.6](PRD.md#66-executive-analytics-and-admin) | P1 |

## Non-functional (§7)

| ID | Requirement | PRD section | Priority |
|---|---|---|---|
| NFR-1 | AES-256-GCM field encryption (mood, journals, transcripts, summaries); per-user keys wrapped by an env master key | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-2 | Minimisation: staff see the consented summary, never the transcript; transcripts deleted after 30 days | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-3 | GDPR: lawful basis and purpose shown at sign-up; export and erasure pipelines; erasure keeps anonymised aggregates only | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-4 | AI use: no training on submissions (non-training Gemini configuration); minimal PII in prompts | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-5 | Append-only `audit_events` with an HMAC-SHA-256 chain; every staff read, export, transfer and consent change logged | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-6 | Security: HTTPS, httpOnly JWT cookies, CSRF, rate limits on login and chat, OWASP Top 10, env secrets, dependency scanning | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-7 | Safety: CrisisDetector before every LLM call, cannot be disabled; banner renders when LLM/RAG is down | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-8 | Accessibility: WCAG 2.2 AA, keyboard, focus, 4.5:1 contrast, labels, reduced motion | [§7](PRD.md#7-non-functional-requirements) | P1 |
| NFR-9 | Wellbeing-safe design: no leaderboards, no streak-loss shaming, no dark patterns; reward engagement, not mood | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-10 | Performance: Hub LCP < 2.5 s, API p95 < 500 ms (excluding LLM), chatbot first token < 3 s | [§7](PRD.md#7-non-functional-requirements) | P1 |
| NFR-11 | Reliability: Gemini-down fallbacks (Stage 1 template, booking still works); health-check endpoint | [§7](PRD.md#7-non-functional-requirements) | P0 |
| NFR-12 | Observability: structured logs with request IDs and no PII; error tracking; crisis/suppression/consent counters | [§7](PRD.md#7-non-functional-requirements) | P1 |
| NFR-13 | Maintainability: OpenAPI from DRF, seed scripts, one-command Docker Compose setup | [§7](PRD.md#7-non-functional-requirements) | P1 |

## AI guardrails (§8.2) and evaluation (§8.3)

| ID | Requirement | PRD section | Priority |
|---|---|---|---|
| AI-1 | Safety before AI: CrisisDetector can't be bypassed; the crisis banner is static UI | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-2 | Grounding: Stage 2 only from approved, versioned docs; uncited answers never reach the user | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-3 | Prompt-injection defence: delimited data, no tools or routing for the model, schema-validated output | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-4 | Consent: staff see only the exact text the student approved; withdrawal hides it | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-5 | No profiling: no individual risk scores or automated decisions; aggregates with small-group suppression | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-6 | Transparency: UI shows "you are talking to AI", the current stage, and answer sources | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-7 | Human in the loop: staff own case decisions; AI only drafts | [§8.2](PRD.md#82-guardrails) | P0 |
| AI-8 | Rule-based content ranking (stress pulse + days to exam), explainable | [§8.1](PRD.md#81-components) | P0 |
| EVAL-1 | Crisis test set of 50+ phrases (direct, indirect, slang, negated, false positives); 0 misses | [§8.3](PRD.md#83-ai-evaluation-before-demo) | P0 |
| EVAL-2 | RAG test set: 20 in-corpus with correct citation + 10 out-of-corpus with clean suppression | [§8.3](PRD.md#83-ai-evaluation-before-demo) | P0 |
| EVAL-3 | Tone review of 10 Stage 1 transcripts against a checklist | [§8.3](PRD.md#83-ai-evaluation-before-demo) | P1 |

## Journeys (§5)

| ID | Requirement | PRD section | Priority |
|---|---|---|---|
| J1 | Hero flow: student from "overwhelmed" to booked, consented appointment visible to PAT | [§5](PRD.md#j1--student-from-overwhelmed-to-booked-hero-flow) | P0 |
| J1b | Crisis path: LLM skipped, banner, urgent referral, high-risk log | [§5](PRD.md#j1b--crisis-path) | P0 |
| J2 | Staff triage: queue → summary → priority → note → transfer with logged reason | [§5](PRD.md#j2--staff-triage) | P0 |
| J3 | PAT pathway: 7 steps, assign, publish, colleague clones | [§5](PRD.md#j3--pat-pathway) | P0 |
| J4 | Executive view: anonymised trends, demand, bottlenecks, audit stats | [§5](PRD.md#j4--executive-view) | P0 |
| J5 | Isolation proof: three 403/justification scenarios with audit | [§5](PRD.md#j5--isolation-proof) | P0 |

## Deliverables (§10) and gates (§11)

| ID | Requirement | PRD section | Priority |
|---|---|---|---|
| DEL-1 | Deployed website, public URL, seeded demo accounts for every role | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| DEL-2 | Repo README, architecture diagram, `.env.example`, one-command setup | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| DEL-3 | Seed data: 15 depts, ~20 students, 5 staff, 2 PATs, 10+ approved RAG docs | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| DEL-4 | Automated tests: crisis set, RAG citation/suppression, isolation 403s, consent gate | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| DEL-5 | 5-minute demo script and backup screen recording | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| DEL-6 | Short pitch deck (problem, demo, safety and ethics, what's next) | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| DEL-7 | Responsible-AI note: what the AI does and doesn't do, limits, escalation | [§10](PRD.md#deliverables-for-8-dec) | P0 |
| GATE-1 | 3 Dec EOD: deployed login + role routing; student 403 on `/staff/*`; hosting locked | [§11](PRD.md#gates) | P0 |
| GATE-2 | 5 Dec EOD: J1 incl. crisis path and consent on deployed site; chatbot freeze | [§11](PRD.md#gates) | P0 |
| GATE-3 | 6 Dec EOD: four dashboards with seed data; pathway publish + clone; feature freeze | [§11](PRD.md#gates) | P0 |
| GATE-4 | 7 Dec: all tests green; script rehearsed twice; backup recording saved | [§11](PRD.md#gates) | P0 |
