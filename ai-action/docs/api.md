# API index (planned)

This is the human index of the DRF API. It is **planned** until each owning task ships the endpoint. When a task ships one, replace its row with a full entry using the template in `backend/.claude/skills/documentation`. The generated contract is `backend/schema.yml` (drf-spectacular).

**Conventions:**
- Every path is under `/api/v1/` ([D-04](decisions.md#d-04)).
- The browser reaches it through the Next.js same-origin proxy ([D-08](decisions.md#d-08)).
- Auth is JWT in httpOnly cookies, with CSRF required on unsafe methods.
- Errors use `{"error": {"code", "message", "details", "request_id"}}`.
- Lists use cursor pagination.
- IDs are UUIDs.

| Method | Path | Role | Purpose | Task |
|---|---|---|---|---|
| GET | `/api/v1/health` | public | DB + CrisisDetector + Gemini breaker status, git SHA (stub returning `{"status","version"}` shipped in T-001) | T-002 |
| POST | `/api/v1/auth/login` | public | email/password → sets `access`/`refresh` cookies; returns `me` | T-004 |
| POST | `/api/v1/auth/refresh` | cookie | rotate refresh, new access | T-004 |
| POST | `/api/v1/auth/logout` | any | blacklist refresh, clear cookies | T-004 |
| GET | `/api/v1/me` | any | id, role, display name, departments, home path | T-004 |
| GET | `/api/v1/departments` | any | 15 departments (`audience` STUDENT/STAFF) | T-005 |
| POST | `/api/v1/chat/sessions` | STUDENT | start session (stage `LISTENING`) | T-011 |
| GET | `/api/v1/chat/sessions/{id}` | STUDENT (owner) | session + decrypted messages (owner only) | T-011 |
| POST | `/api/v1/chat/sessions/{id}/messages` | STUDENT (owner) | body `{"text", "action": null\|"opt_in_guidance"\|"request_human"}` → **SSE** events `meta`, `token`, `citations`, `suppressed`, `crisis`, `done` ([D-19](decisions.md#d-19)) | T-011 (Stage 2: T-010) |
| POST | `/api/v1/safety/urgent-referral` | STUDENT | crisis "request urgent Wellbeing contact" → `safety.Escalation` + audit (body `{"session_id": uuid\|null}`) | T-008 |
| POST | `/api/v1/chat/sessions/{id}/summary` | STUDENT (owner) | classify + draft `ConcernSummary` (DRAFT) | T-012 |
| GET, PATCH | `/api/v1/summaries/{id}` | STUDENT (owner) | read/edit draft; edit resets consent | T-012 |
| POST | `/api/v1/summaries/{id}/consent` | STUDENT (owner) | consent to share exact text with a department/PAT | T-012 |
| POST | `/api/v1/summaries/{id}/withdraw` | STUDENT (owner) | withdraw consent | T-012 |
| GET | `/api/v1/departments/{id}/slots` | STUDENT | open slots (dept or `?pat=me`) | T-013 |
| POST | `/api/v1/appointments` | STUDENT | book slot → appointment + case (+ consent check) | T-013 |
| GET | `/api/v1/appointments` | STUDENT | my appointments | T-013 |
| GET | `/api/v1/hub/summary` | STUDENT | streak, today's quests, badges count, next exam | T-014 |
| POST | `/api/v1/hub/mood` | STUDENT | daily pulse (encrypted) | T-014 |
| GET | `/api/v1/hub/quests` · POST `/api/v1/hub/quests/{id}/complete` | STUDENT | quests | T-014 |
| GET | `/api/v1/hub/badges` · POST `/api/v1/hub/badges/redeem` | STUDENT | badges; redeem attendance code | T-014 |
| GET | `/api/v1/hub/content` | STUDENT | ranked content with reason labels | T-015 |
| GET | `/api/v1/hub/events` · POST `/api/v1/hub/events/{id}/register` | STUDENT | events feed + registration | T-016 |
| GET | `/api/v1/hub/travel` | STUDENT | mock travel widget data (`is_demo_data: true`) | T-016 |
| GET | `/api/v1/hub/pathways` · POST `/api/v1/hub/pathways/{assignment_id}/steps/{step_id}/complete` | STUDENT | assigned pathways + progress | T-020 |
| GET | `/api/v1/staff/cases` | STAFF/PAT/DEPT_ADMIN | triage queue (`?department=&status=&priority=`), scoped | T-017 |
| GET, PATCH | `/api/v1/staff/cases/{id}` | staff, scoped | case view (audited) / set status, priority, assignee | T-017 |
| POST | `/api/v1/staff/cases/{id}/notes` | staff, scoped | add note (encrypted) | T-017 |
| GET | `/api/v1/staff/cases/{id}/summary` | staff, scoped | consented summary or 403 `consent_required` | T-017 |
| POST | `/api/v1/staff/cases/{id}/transfer` | staff, scoped | transfer/referral with reason → re-consent request | T-018 |
| GET | `/api/v1/staff/escalations` | Wellness duty staff | high-risk escalation grid (no content) | T-018 |
| GET | `/api/v1/staff/pat/caseload` | PAT | `?cohort=active\|archived` | T-019 |
| GET | `/api/v1/staff/pat/tutees/{id}` | PAT (own tutee) | engagement + summary lock state | T-019 |
| POST | `/api/v1/staff/students/{id}/break-glass` | STAFF/PAT | justification → 15-min access, audited | T-019 |
| GET, POST | `/api/v1/pathways` | PAT/STAFF | my pathways / create | T-020 |
| GET, PATCH, DELETE | `/api/v1/pathways/{id}` | owner | read/edit | T-020 |
| PUT | `/api/v1/pathways/{id}/steps` | owner | replace ordered steps | T-020 |
| POST | `/api/v1/pathways/{id}/assign` | owner PAT | assign to tutees | T-020 |
| POST | `/api/v1/pathways/{id}/publish` | owner | publish to Central Library | T-021 |
| POST | `/api/v1/pathways/{id}/clone` | PAT/STAFF | clone published pathway, `cloned_count += 1` | T-021 |
| GET | `/api/v1/library` | PAT/STAFF | `?q=&discipline=` published pathways | T-021 |
| GET | `/api/v1/analytics/overview` | EXECUTIVE/SYSTEM_ADMIN | headline aggregates (suppressed) | T-022 |
| GET | `/api/v1/analytics/wellbeing-trends` | EXECUTIVE | mood/stress by week × faculty, n ≥ 10 | T-022 |
| GET | `/api/v1/analytics/utilisation` | EXECUTIVE | demand by department, backlog, TTFR heatmap | T-022 |
| GET | `/api/v1/analytics/compliance` | EXECUTIVE | audit counts, consent rate, DSRs | T-022 |
| GET, POST | `/api/v1/admin/rag/documents` | SYSTEM_ADMIN | list / upload (chunk + embed) | T-009 |
| POST | `/api/v1/admin/rag/documents/{id}/approve` · `/unapprove` | SYSTEM_ADMIN | toggle approval, bump `corpus_version` | T-009 |
| GET | `/api/v1/admin/audit` | SYSTEM_ADMIN | audit events (cursor) | T-023 |
| GET | `/api/v1/admin/audit/verify` | SYSTEM_ADMIN | chain verification result | T-023 |
| GET, PATCH | `/api/v1/admin/users` · POST/DELETE `/api/v1/admin/assignments` | SYSTEM_ADMIN (DEPT_ADMIN own dept) | users + department assignments | T-023 |
| POST | `/api/v1/me/privacy-notice/ack` | any | lawful basis/purpose acknowledged | T-024 |
| GET | `/api/v1/me/export` | any | JSON export of own data (audited) | T-024 |
| POST | `/api/v1/me/erase` | any | erasure request → crypto-shred, anonymise | T-024 |
| POST | `/api/v1/hub/journal` · GET | STUDENT | private journal (stretch) | T-029 |
| POST | `/api/v1/hub/safe-walk` | STUDENT | safe-walk request → Campus Facilities & Safety (stretch) | T-029 |
