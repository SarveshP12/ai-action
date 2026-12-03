# AI ACTION — Product Requirements Document

> Converted to Markdown on 3 Dec 2026 from `docs/PRD.pdf` (PRD dated 2 Dec 2026, owner Sarvesh). The wording is kept; tables and diagrams were transcribed from the PDF. The diagrams on PDF pages 13, 16 and 20 appear here as Mermaid. If this file and the PDF disagree, the PDF wins: report the difference in `docs/decisions.md`.

## 1. Overview

SMART Wellbeing & Belonging is one university support platform with two portals: a gamified Student Hub with a 3-stage stepped-care chatbot, and a Staff Portal for case management across 15 departments, PAT tutoring and executive analytics. The goal for this sprint is a deployed, demo-ready prototype by 8 December 2026 that passes the four checks on the evaluation checklist: tenant isolation, the 3-stage chatbot, a 7+ item learning pathway, and four working dashboards.

| Item | Detail |
|---|---|
| Product | SMART Wellbeing & Belonging — Dual Student & Staff Support Platform |
| Project | AI ACTION |
| Owner | Sarvesh |
| Stage | Hackathon prototype (v0.1) |
| Demo deadline | 8 Dec 2026, deployed website |
| Source | First-draft challenge brief in this project ("Updated Hackathon Challenge Brief: SMART Wellbeing & Belonging") |
| Stack | Next.js 16 (App Router), Django REST Framework, PostgreSQL + pgvector, Google GenAI SDK (Gemini 2.5 Flash) |

**One-line pitch:** a single, consent-first front door where students get empathetic help, verified university answers and the right human in three steps, and where staff see only what students choose to share.

## 2. Problem and opportunity

University support runs in silos, so students repeat their story to several teams and help arrives late. The brief names three costs: fragmented care, delayed interventions and administrative friction.

### Problems to solve

- **Students don't know where to go.** Wellbeing, academic, finance, housing, visa and disability support sit in separate services with separate front doors.
- **Students repeat themselves.** Each referral restarts the conversation, which discourages people who are already struggling.
- **Generic chatbots are risky here.** An LLM can miss a crisis, invent a policy or share sensitive details without consent.
- **Staff lack context and safe tooling.** Case notes, triage and transfers between departments are manual, and access to student records is hard to audit.
- **Tutors repeat work.** PATs build similar guidance for tutees from scratch, with no shared library to reuse.
- **Leaders fly blind.** There is no anonymised view of demand, bottlenecks or compliance.

**Opportunity:** one platform on shared infrastructure, with strict isolation between portals, a safety layer that runs before any AI, answers grounded only in approved university documents, and consent gates on everything a student shares. Belonging is treated as part of wellbeing: events, societies, peer mentoring and campus-life widgets sit beside the support tools.

## 3. Goals, non-goals and success metrics

Success means a judge can watch one student go from "I'm overwhelmed" to a booked, consented appointment that staff can see, with every safety and privacy control shown working on the deployed site.

### Goals (this sprint)

1. Ship a public, deployed prototype of both portals on one backend by 8 Dec 2026.
2. Show the full 3-stage chatbot: crisis screening, empathy, opt-in cited RAG, then consent-gated routing and booking.
3. Prove tenant isolation and consent gates with a scripted, repeatable demo.
4. Let a PAT author a 7+ step multi-media pathway and publish it to the shared library.
5. Show four role dashboards: Student, Staff Case Management, PAT, Executive.

### Non-goals (this sprint)

- Real university SSO, live student records or real counselling data. Seeded demo users and synthetic data only.
- Clinical diagnosis, risk scoring of individuals or any automated decision about a student.
- Live integrations with real transit, timetable or VLE APIs where they need keys or contracts. Widgets may use mocked or public feeds.
- Full workflows for all 15 departments. All 15 exist as queues; 3–4 get deep, demo-quality flows.
- Native mobile apps, payments, video calling.

### Success metrics (demo targets, set by the team)

| Metric | Target | How it's checked |
|---|---|---|
| Evaluation checklist items passed | 4 of 4 | Live demo script |
| Crisis phrases caught before the LLM | 100% of the seeded crisis test set | Automated test run |
| Stage 2 answers with a `[S#]` citation to an approved doc | 100% | Test set of policy questions |
| Unapproved or uncited answers shown to users | 0 | Suppression test |
| Staff reads of student data without consent or logged reason | 0 | Isolation test + audit log |
| Chatbot first-token latency | Under 3 s on the deployed site | Manual timing in demo |
| Pathway authored and published | 1 pathway with 7+ resource types | Demo |
| Uptime on demo day | Site reachable throughout judging | Health check |

## 4. Target users and personas

Five roles use the platform, matching the `user_role` enum in the schema (`STUDENT`, `STAFF`, `PAT`, `DEPT_ADMIN`, `SYSTEM_ADMIN`) plus a read-only executive view.

| Persona | Role | Main need | Key screens | Must never see |
|---|---|---|---|---|
| Priya, international MSc student, first term | STUDENT | Feel settled, manage exam stress, find the right help fast | Student Hub, chatbot, quests, events, travel | Any staff route (`/staff/*`), other students' data |
| Tom, wellbeing adviser | STAFF (Wellness dept.) | Triage new cases with context, transfer to other departments | Triage queue, case view, consented AI summaries | Cases in departments he isn't assigned to; unconsented chat content |
| Dr Shah, Personal Academic Tutor | PAT | Track tutees, act on concerns, build learning pathways | PAT dashboard, journey builder, shared library | Tutees' mood logs and journals; summaries without consent |
| Dept. admin, Finance & Hardship | DEPT_ADMIN | Manage department queue, staff assignment, SLAs | Department queue, assignment, reports | Other departments' case files |
| Director of Student Services | Executive (read-only) | Spot demand trends and bottlenecks, prove GDPR compliance | Executive analytics | Any PII; any individual record |
| Platform admin | SYSTEM_ADMIN | Manage users, RAG corpus approval, audit log | Admin console, corpus manager, audit viewer | Decrypted student content (keys are per-user) |

Staff-facing departments (Occupational Health, HR, EAP and so on) reuse the same case-management model with staff as the "client". For the demo, one staff-side persona flow is enough to show the second half of the portal.

## 5. User journeys and core use cases

The hero journey (J1) is the demo spine; J2–J5 show the other three dashboards and the isolation checks.

### J1 — Student: from overwhelmed to booked (hero flow)

1. Priya signs in and lands on the Student Hub; she completes her Daily Mood Pulse (streak 5 → 6).
2. She opens the chatbot: "I feel overwhelmed with my exams and can't focus."
3. The CrisisDetector screens the message before any LLM call. No crisis terms, so it passes.
4. Stage 1: the bot validates her feelings without jumping to solutions.
5. Stage 2: it asks, "Would you like me to check the official mitigating circumstances guidance?" She says yes. It answers only from approved documents, with `[S#]` citations, version tags and handbook links.
6. Stage 3: still unsure, she asks for a person. The bot classifies the issue (academic + wellbeing), suggests PAT or Wellbeing Team, and drafts an editable AI Concern Summary.
7. She edits the summary, ticks consent, and books a slot with her PAT.
8. The booking and the approved summary appear on Dr Shah's PAT dashboard. Nothing else from the chat is visible.

### J1b — Crisis path

If the message contains self-harm or immediate-harm indicators, the LLM is skipped. The UI shows the crisis banner (999, NHS 111, Samaritans 116 123, campus security), offers an urgent Wellbeing referral, and logs a high-risk escalation event.

### J2 — Staff triage

Tom opens the Wellness triage queue, sees a new consented case, reviews the summary, sets priority, adds a note, and transfers part of the case to Finance & Hardship with a logged reason.

### J3 — PAT pathway

Dr Shah builds "A Computer Scientist's Journey to Medical Image Analysis" with 7 steps (article, course, video, podcast, workshop, coding lab, career milestone), assigns it to a tutee, and publishes it to the Central Library. A colleague clones and adapts it; `cloned_count` goes up.

### J4 — Executive view

The Director sees anonymised mood trends, service demand by department, queue bottlenecks and audit stats. Small groups are suppressed so no one can be re-identified.

### J5 — Isolation proof

A student tries `/staff/cases` and gets 403. A Finance staff member tries to open a Wellness case and gets 403. A PAT opens a tutee record without consent and is asked for a justification, which is written to the audit log.

**Supporting use cases:** browse curated wellness content (prioritised by stress level and exam dates); register for events and earn Campus Explorer badges; check live shuttle, rail and bike-hub status; request a safe-walk escort; export or delete my data (GDPR).

## 6. Functional requirements

Every Must item maps to an evaluation-checklist item or the hero journey; Should and Could items are cut first if the schedule slips. IDs are for tickets and test cases.

### 6.1 Authentication, roles and isolation

| ID | Requirement | Priority |
|---|---|---|
| AUTH-1 | Email/password login issuing JWT (access + refresh); SSO-style role routing after login | Must |
| AUTH-2 | Role claim routes users: STUDENT → `/student/*`, STAFF/PAT/DEPT_ADMIN → `/staff/*`, exec → `/exec/*`, SYSTEM_ADMIN → `/admin/*` | Must |
| AUTH-3 | Next.js middleware and DRF permission classes both block cross-portal routes (defence in depth) | Must |
| AUTH-4 | Department scoping: staff query only cases where `case.department_id` is in their assignments (enforced in queryset + Postgres row-level security) | Must |
| AUTH-5 | Break-glass access to a student record requires a typed justification and writes an audit entry | Should |
| AUTH-6 | Seeded demo accounts for every role with a role-switcher on the login page | Must |

### 6.2 Student Hub

| ID | Requirement | Priority |
|---|---|---|
| STU-1 | Daily Mood & Symptom Pulse: mood (1–5), sleep quality, academic stress; encrypted at rest | Must |
| STU-2 | Private streaks for consecutive days of engagement; no public leaderboards | Must |
| STU-3 | Quests (mood pulse, mindfulness exercise, campus walk) with completion state | Must |
| STU-4 | Campus Explorer badges for verified event or workshop attendance (QR or staff-confirmed code) | Should |
| STU-5 | Curated content library (videos, articles, box-breathing timer, reframing tool) ranked by recent stress and upcoming exam dates | Must |
| STU-6 | Community feed with events recommended by interests, department and opt-in cultural preferences; one-click registration | Should |
| STU-7 | Live travel widget: rail status, shuttle ETA, cycle-hub availability (public feed or mocked with clear label) | Should |
| STU-8 | Safe-walk escort request routed to Campus Facilities & Safety | Could |
| STU-9 | Private journal, encrypted with the student's key, never visible to staff | Could |
| STU-10 | "My data": export (JSON) and delete-my-account request | Should |

### 6.3 Stepped-care chatbot

| ID | Requirement | Priority |
|---|---|---|
| BOT-1 | Every user message passes the deterministic CrisisDetector before any LLM call | Must |
| BOT-2 | On a crisis hit: skip the LLM, show the crisis banner (999, 111, Samaritans 116 123, campus security), offer urgent referral, log a high-risk event | Must |
| BOT-3 | Stage 1: empathetic, non-judgemental validation; no advice until the student is ready | Must |
| BOT-4 | Stage 2 only after explicit opt-in (button or clear "yes") | Must |
| BOT-5 | RAG retrieves only from `rag_documents` where `is_approved = TRUE`, top-k by cosine similarity with a minimum score | Must |
| BOT-6 | Every Stage 2 answer shows `[S#]` citations, `version_tag` and `official_url`; uncited or low-confidence answers are suppressed and replaced with "I couldn't find that in official guidance" plus Stage 3 offer | Must |
| BOT-7 | Stage 3 triggered by explicit request or unresolved Stage 2; classifier maps the issue to one of the 8 student departments | Must |
| BOT-8 | Consent-gated AI Concern Summary: structured, editable, shown in full; shared only after the student ticks consent | Must |
| BOT-9 | Booking: show available slots for the chosen department/PAT; create appointment + case | Must |
| BOT-10 | Student can withdraw consent; the summary is hidden from staff and the withdrawal is logged | Should |
| BOT-11 | Streaming responses and a visible "stage" indicator (Listening → Guidance → Connect) | Should |

### 6.4 Staff case management (15 departments)

| ID | Requirement | Priority |
|---|---|---|
| CASE-1 | All 15 departments (8 student-facing, 7 staff-facing) seeded with their own queue | Must |
| CASE-2 | Unified triage queue: status (New, Triaged, In progress, Waiting, Closed), priority, SLA timer, assignee | Must |
| CASE-3 | Case view: consented summary, notes, appointments, history; every view logged | Must |
| CASE-4 | Inter-department transfer or referral with reason; the student is told and the summary is re-consented for the new department | Must |
| CASE-5 | High-risk escalation grid for crisis events, visible to Wellness duty staff | Should |
| CASE-6 | Deep demo flows for Wellness, PAT, Finance & Hardship and one staff-facing dept (Staff Wellbeing & EAP) | Must |
| CASE-7 | Department-specific forms (hardship application, RAP, visa query) | Could |

### 6.5 PAT dashboard and learning journeys

| ID | Requirement | Priority |
|---|---|---|
| PAT-1 | Caseload view with Active and Archived cohorts, last check-in, upcoming meetings, pending follow-ups | Must |
| PAT-2 | Engagement indicators per tutee (meetings, check-ins) without exposing mood data | Should |
| PAT-3 | "View Summary" only for consented Stage 3 summaries; otherwise a locked state | Must |
| PAT-4 | Journey Builder: ordered steps across 7 resource types (article, online course, video, podcast, workshop, coding/lab, career milestone) with URL, instructions and estimated minutes; drag to reorder | Must |
| PAT-5 | Assign a pathway to one or more tutees; tutee sees it on their Hub with progress ticks | Should |
| PAT-6 | Publish to Central Shared Library; search by discipline/keyword; clone and adapt (increments `cloned_count`) | Must |
| PAT-7 | Link preview / metadata fetch for resource URLs | Could |

### 6.6 Executive analytics and admin

| ID | Requirement | Priority |
|---|---|---|
| EXEC-1 | Anonymised wellbeing trends (mood, stress) by week and faculty, with groups under 10 suppressed | Must |
| EXEC-2 | Service utilisation by department, queue backlog and time-to-first-response heatmap | Must |
| EXEC-3 | Compliance panel: audit events, consent rates, data-subject requests | Should |
| ADM-1 | RAG corpus manager: upload document, chunk + embed, set version tag and URL, approve/unapprove | Must |
| ADM-2 | Audit log viewer with hash-chain verification status | Should |
| ADM-3 | User and department assignment management | Should |

## 7. Non-functional requirements

Privacy and safety requirements are release blockers; performance and polish requirements are not.

| Area | Requirement |
|---|---|
| Privacy — encryption | AES-256-GCM field-level encryption for PII and special-category data (mood logs, journals, chat transcripts, summaries). Per-user data keys wrapped by a master key held in an environment secret, never in the database. |
| Privacy — minimisation | Staff see the consented summary, not the transcript. Raw chat transcripts kept 30 days by default, then deleted (demo setting). |
| Privacy — GDPR | Lawful basis and purpose shown at sign-up; data export and erasure pipelines; erasure scrubs PII and keeps anonymised aggregates only. |
| Privacy — AI use | No training on user submissions; use a Gemini API configuration where prompts aren't used to train models; no student PII in system prompts beyond what the turn needs. |
| Audit | Append-only `audit_events` table; each row carries an HMAC-SHA-256 of its content plus the previous row's hash (tamper-evident chain). Every staff read, export, transfer and consent change is logged with actor, purpose and timestamp. |
| Security | HTTPS only; JWT in httpOnly cookies; CSRF protection; rate limits on login and chatbot; OWASP Top 10 checks; secrets in platform env vars; dependency scanning in CI. |
| Safety | CrisisDetector runs before every LLM call and cannot be disabled by config; crisis banner renders even if the LLM or RAG service is down. |
| Accessibility | WCAG 2.2 AA: keyboard navigation, focus states, 4.5:1 contrast, screen-reader labels, reduced-motion respected for gamification animations. |
| Wellbeing-safe design | No public leaderboards, no streak-loss shaming, no dark patterns; gamification rewards engagement, not mood scores. |
| Performance | Hub first load under 2.5 s (LCP) on the deployed site; API p95 under 500 ms excluding LLM calls; chatbot first token under 3 s. |
| Reliability | Graceful fallbacks: if Gemini fails, Stage 1 uses a safe template reply and Stage 3 booking still works; health-check endpoint for demo day. |
| Observability | Structured logs with request IDs and no PII; error tracking; counts of crisis hits, suppressed answers and consents for the exec dashboard. |
| Maintainability | Typed API contract (OpenAPI from DRF), seed scripts, one-command local setup with Docker Compose. |

## 8. AI design and responsible-AI safeguards

The AI is a guide and a router, never a counsellor or a decision-maker: deterministic code decides safety, approved documents decide facts, and the student decides what staff see.

### Chatbot safety flow: 3 stages, 4 gates (PDF page 13)

"Nothing reaches the LLM or staff without passing a gate."

```mermaid
flowchart TD
  A[Student sends a message] --> B["CrisisDetector (deterministic)<br/>Keyword + regex rules, before any LLM"]
  B --> C{Crisis indicators?}
  C -- yes --> X["Crisis response, LLM skipped<br/>Banner: 999, 111, Samaritans 116 123<br/>Urgent referral + high-risk audit log"]
  C -- no --> D["Stage 1 · Empathetic listening<br/>Gemini validates feelings; no advice yet"]
  D --> E{Opts in to guidance?}
  E -- no --> E2["Stay in Stage 1<br/>Offer self-help content and tools"]
  E -- yes --> F["Stage 2 · Verified RAG<br/>pgvector, is_approved = TRUE only"]
  F --> G{Cited and resolved?}
  G -- yes --> G2["Answer with [S#] sources<br/>Version tag + official handbook link"]
  G -- "no, or asks for a human" --> H["Stage 3 · Route to the right team<br/>Classify into 1 of 8 departments"]
  H --> I["Editable AI Concern Summary<br/>Student reviews and edits every line"]
  I --> J{Student consents?}
  J -- no --> J2["Nothing shared with staff<br/>Chat stays private to the student"]
  J -- yes --> K["Appointment booked, case opened<br/>Staff see the approved summary only"]
```

Every path past a gate needs either a rule pass or the student's own yes; a student can also ask for a human at any stage and jump straight to Stage 3.

### 8.1 Components

| Component | How it works | Model / tech |
|---|---|---|
| CrisisDetector | Pure Python service in DRF. Curated keyword and regex list (self-harm, suicide, immediate danger, abuse), with negation and common misspelling handling. Returns `CRISIS`, `CONCERN` or `CLEAR`. Runs on every message, before any network call. | No LLM |
| Stage 1 responder | System prompt enforces validation-first, non-judgemental tone, no diagnosis, no medical advice, short replies, and an offer of Stage 2 after 1–2 turns. | Gemini 2.5 Flash |
| Embedding + retrieval | Approved docs chunked (~500 tokens, 50 overlap), embedded to 768-d vectors, stored in `rag_documents`/chunks. Query: cosine similarity, top-5, `is_approved = TRUE`, minimum score threshold. HNSW index. | Gemini embeddings + pgvector |
| Stage 2 synthesiser | Prompt passes only retrieved chunks with `[S#]` labels; must cite every claim; returns JSON (answer, citations[]). A validator checks that each cited `[S#]` was retrieved; otherwise the answer is suppressed. | Gemini 2.5 Flash (structured output) |
| Department classifier | Maps conversation to 1 of 8 student departments with a confidence score; below threshold the student picks from a list. | Gemini, JSON mode + keyword fallback |
| Concern Summary | Structured fields: presenting concern, what has been tried, what the student wants, urgency (student-selected), department. Shown fully editable before consent. | Gemini, JSON mode |
| Content ranking | Rule-based: recent stress pulse + days to next exam boost relevant content. Explainable, no ML needed for the demo. | Rules |

### 8.2 Guardrails

- **Safety before AI:** the CrisisDetector can't be bypassed by prompt or config; the crisis banner is static UI, not generated text.
- **Grounding:** Stage 2 answers only from approved, versioned documents; uncited answers never reach the user.
- **Prompt-injection defence:** retrieved text and user text are passed as data with delimiters; the model can't call tools or change routes; outputs are schema-validated.
- **Consent:** no AI output reaches staff unless the student approved that exact text; withdrawal hides it.
- **No profiling:** no individual risk scores, no automated decisions about students; exec analytics are aggregate with small-group suppression.
- **Transparency:** the UI says when the student is talking to AI, what stage they're in, and where each answer came from.
- **Human in the loop:** staff own every case decision; the AI only drafts.

### 8.3 AI evaluation before demo

- **Crisis test set:** 50+ phrases (direct, indirect, slang, negated, false positives like "this exam is killing me"). Target: no missed crisis phrases; false positives acceptable but logged.
- **RAG test set:** 20 policy questions with known answers in the corpus plus 10 out-of-corpus questions. Target: correct citation on the 20, clean suppression on the 10.
- **Tone review:** 10 Stage 1 transcripts reviewed against a short checklist (validates, no advice, no diagnosis, no minimising).

## 9. System architecture and tech stack

One Next.js frontend and one DRF API serve all four portals; isolation is enforced twice, in Next.js middleware and again in the API and database, so a bug in one layer doesn't leak data.

### System architecture: 4 portals, 1 API, 2 data services (PDF page 16)

"One API serves both portals; isolation sits in front of every service."

```mermaid
flowchart TD
  SH[Student Hub] --> FE
  SP[Staff Portal] --> FE
  PD[PAT Dashboard] --> FE
  EV[Executive view] --> FE
  FE["Next.js 16 frontend (App Router)<br/>Middleware role guard · server components · streaming chat UI"]
  FE -- "HTTPS · JWT in httpOnly cookie" --> MW
  subgraph API[Django REST Framework API]
    MW["Auth + tenant isolation middleware (JWT, RBAC, department scope)"]
    MW --> CD[CrisisDetector]
    MW --> CO[Chat orchestrator]
    MW --> RR[RAG retrieval]
    MW --> CB[Cases + bookings]
    MW --> LP[Learning pathways]
    MW --> AA[Analytics + audit]
  end
  API -- "ORM + row-level security" --> PG["PostgreSQL + pgvector<br/>Encrypted fields · row-level security<br/>Audit hash chain · 768-d HNSW index"]
  API -- "Prompts + embeddings" --> GG["Google GenAI SDK<br/>Gemini 2.5 Flash: chat, summaries, routing<br/>Gemini embeddings: 768-d vectors"]
```

The CrisisDetector runs inside the API with no network call, so it works even if Gemini is unavailable.

### 9.1 Stack and hosting

| Layer | Choice | Notes for the demo |
|---|---|---|
| Frontend | Next.js 16 (App Router), TypeScript, Tailwind, shadcn/ui | Host on Vercel; route groups `(student)`, `(staff)`, `(pat)`, `(exec)`, `(admin)` |
| API | Django 5 + DRF, SimpleJWT, drf-spectacular | Host on Render, Railway or Fly.io (decide by 3 Dec) |
| Database | PostgreSQL 16 + pgvector | Managed Postgres with pgvector (e.g. Neon or Supabase); RLS policies on case tables |
| AI | Google GenAI SDK: Gemini 2.5 Flash + Gemini embeddings (768-d) | API key in env vars; per-request timeout and fallback |
| Crypto | `cryptography` (AES-256-GCM), HMAC-SHA-256 | Master key in env secret; per-user data keys stored wrapped |
| Background jobs | Django-Q or Celery-lite for document embedding | Can run synchronously for the demo if time is short |
| CI/CD | GitHub Actions: lint, tests, deploy on main | Preview deploys for the frontend |

### 9.2 Data model (extends the brief's schema)

The brief defines `users`, `rag_documents`, `learning_pathways` and `pathway_steps`. Add:

| Table | Key fields | Purpose |
|---|---|---|
| `departments` | id, name, audience (STUDENT/STAFF), slug | The 15 departments |
| `staff_assignments` | user_id, department_id | Department scoping for RLS |
| `rag_chunks` | document_id, chunk_index, content, embedding vector(768) | Chunk-level retrieval; HNSW index |
| `mood_logs` | user_id, date, mood, sleep, stress (encrypted) | Daily pulse |
| `quests`, `quest_progress`, `badges` | user_id, quest_id, streak, earned_at | Gamification |
| `events`, `event_registrations` | title, starts_at, tags, verified_code | Community feed and badges |
| `chat_sessions`, `chat_messages` | user_id, stage, crisis_flag, content (encrypted), expires_at | Chatbot state |
| `concern_summaries` | session_id, fields (encrypted), consent_status, consented_at, department_id | Consent-gated summaries |
| `cases`, `case_notes`, `case_transfers` | department_id, subject_id, status, priority, assignee_id, sla_due | Case management |
| `appointments`, `slots` | staff_id, department_id, starts_at, case_id | Booking |
| `pathway_assignments` | pathway_id, student_id, progress | Tutee pathways |
| `pat_tutees` | pat_id, student_id, cohort_year, active | Caseload |
| `consents` | user_id, scope, granted_to, granted_at, withdrawn_at | Consent ledger |
| `audit_events` | actor_id, action, target, purpose, created_at, prev_hash, hmac | Tamper-evident log |

> Conversion note: the brief's SQL for `users`, `rag_documents`, `learning_pathways` and `pathway_steps` is not reproduced in the PRD, and the brief was not available when this file was made. The fields the PRD itself names are: `users.role` (`user_role` enum), `rag_documents.is_approved`, `version_tag`, `official_url`, the 768-d embedding, and `learning_pathways.cloned_count`. See `docs/decisions.md` (D-02).

### 9.3 Key API endpoints

- `POST /api/auth/login`, `POST /api/auth/refresh`, `GET /api/me`
- `POST /api/chat/sessions`, `POST /api/chat/sessions/{id}/messages` (streams; returns stage, crisis flag, citations)
- `POST /api/chat/sessions/{id}/summary`, `PATCH /api/summaries/{id}`, `POST /api/summaries/{id}/consent`
- `GET /api/departments/{id}/slots`, `POST /api/appointments`
- `GET /api/cases?status=`, `GET /api/cases/{id}`, `POST /api/cases/{id}/transfer`
- `GET/POST /api/pathways`, `POST /api/pathways/{id}/publish`, `POST /api/pathways/{id}/clone`, `GET /api/library?q=`
- `GET /api/analytics/overview` (aggregates only), `GET /api/audit` (admin)
- `POST /api/admin/rag/documents`, `POST /api/admin/rag/documents/{id}/approve`
- `GET /api/me/export`, `POST /api/me/erase`

## 10. Evaluation checklist and deliverables

Each of the four evaluation items has a named requirement set and a 1–2 minute demo beat.

| Evaluation item | Requirements that satisfy it | Demo proof |
|---|---|---|
| Tenant isolation | AUTH-2, AUTH-3, AUTH-4, AUTH-5, BOT-8, audit log | J5: student hits `/staff/*` → 403; Finance staff opens a Wellness case → 403; PAT sees "locked" until consent; audit viewer shows each attempt |
| Functional chatbot pipeline | BOT-1 to BOT-9 | J1 end to end, then J1b with a seeded crisis phrase |
| PAT learning pathway tool | PAT-4, PAT-6 | J3: build 7 steps, publish, colleague clones it |
| Operational dashboards | STU-1–5, CASE-2–3, PAT-1, EXEC-1–2 | Role-switch through Student, Staff, PAT and Executive views |

### Deliverables for 8 Dec

- Deployed website with public URL and seeded demo accounts for every role
- Git repo with README, architecture diagram, `.env.example` and one-command setup
- Seed data: 15 departments, ~20 synthetic students, 5 staff, 2 PATs, 10+ approved RAG documents
- Automated tests: crisis set, RAG citation/suppression, isolation (403s), consent gate
- 5-minute demo script and a backup screen recording
- Short pitch deck (problem, demo, safety and ethics, what's next)
- Responsible-AI note: what the AI does and doesn't do, limits, escalation

## 11. Delivery plan, risks and open questions

The brief's four 48-hour phases are spread over six working days, with everything deployed from day one and 7 Dec kept free for safety testing and rehearsal.

### Sprint plan, 2–8 Dec 2026 (PDF page 20)

"Build for five days, test on 7 Dec, demo on 8 Dec."

| Workstream | Dates |
|---|---|
| Foundations + deploy | Dec 2–3 |
| Student Hub + widgets | Dec 3–4 |
| 3-stage chatbot + RAG | Dec 3–5 |
| Cases, PAT, pathways | Dec 5–6 |
| Exec dashboard + audit | Dec 6 |
| Testing + demo prep | Dec 7 |
| Demo day | Dec 8 |

### Gates

- [ ] **3 Dec, end of day:** login and role routing work on the deployed URL; a student gets 403 on `/staff/*`. Hosting choice locked.
- [ ] **5 Dec, end of day:** J1 hero flow works end to end on the deployed site, including crisis path and consent. Feature freeze for the chatbot.
- [ ] **6 Dec, end of day:** all four dashboards render with seed data; pathway publish and clone work. Overall feature freeze.
- [ ] **7 Dec:** all automated tests green; demo script rehearsed twice; backup recording saved.

### Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Scope: 15 departments + 4 dashboards in 6 days | High | All 15 as seeded queues; deep flows for 4 only; cut Could items first |
| Gemini latency, rate limits or outage on demo day | High | Streaming, timeouts, template fallbacks, cached demo answers, backup recording |
| CrisisDetector misses a phrasing or over-triggers | High | Curated test set, conservative rules, always-visible "get help now" link |
| RAG returns weak or wrong policy | Medium | Small, clean corpus; score threshold; suppression on missing citations |
| Encryption + RLS slow the build | Medium | Implement on 4 sensitive tables first; document the rest as roadmap |
| Live transit/event feeds unavailable | Low | Mocked feeds, clearly labelled as demo data |
| Deployment config issues (CORS, cookies across domains) | Medium | Deploy the skeleton on day 1; same parent domain or API proxy through Next.js |
| Judges read gamification as trivialising mental health | Medium | Intrinsic-only design, no leaderboards, wording reviewed |

### Open questions

- Is this a solo build or a team? If a team, who owns frontend, API and AI?
- Which hosting for the DRF API and Postgres (Render, Railway, Fly.io; Neon or Supabase)?
- Which documents go in the RAG corpus? Public University of Birmingham pages, or synthetic "demo university" policies to avoid misquoting real policy?
- Use the University's real name and branding in the demo, or a neutral fictional institution?
- Which 4 departments get deep flows? Proposed: Wellness, PAT, Finance & Hardship, Staff Wellbeing & EAP.
- Live transit data: is a free, keyless feed acceptable, or mock it?
- Are there judging criteria beyond the 4-item checklist (e.g. pitch, innovation, ethics)?
