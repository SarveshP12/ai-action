# T-017: Staff triage queue + case view across 15 departments

## 1. Header

| Field | Value |
|---|---|
| ID | T-017 |
| Title | Staff triage queue + case view across 15 departments |
| Phase | 3 Staff, PAT & exec |
| Area | full-stack |
| Priority | P0 |
| Estimate | 1d |
| Depends on | [T-013](../../phase-2-student-hub-chatbot/T-013-booking-case-creation/README.md) |
| Blocks | [T-018](../../phase-3-staff-pat-exec/T-018-case-transfer-escalations/README.md), [T-022](../../phase-3-staff-pat-exec/T-022-executive-analytics/README.md), [T-029](../../phase-3-staff-pat-exec/T-029-stretch-journal-safewalk-forms/README.md) |
| Owner | unassigned |
| Status | todo |

## 2. Summary

Staff (STAFF, PAT, DEPT_ADMIN) get one triage queue that works for every one of the 15 departments, scoped to the departments they are assigned to, with status, priority, an SLA countdown and assignee. Opening a case shows its metadata, appointments, history, encrypted internal notes and the student's concern summary: the exact consented text, or a locked state when there is no consent. Every case view is audited. Afterwards Tom can triage Priya's consented Wellness case (J2 steps 1–4), and the four deep-flow departments have realistic seeded queues.

## 3. Why this matters

- **User problem (PRD):** support staff today work from scattered inboxes with no shared context; they need one queue with priority and SLA, and they must see only what the student agreed to share, never the chat transcript (PRD §2, §4 persona Tom).
- **Requirements:**
  - [CASE-1](../../../PRD.md#64-staff-case-management-15-departments): all 15 departments have their own queue
  - [CASE-2](../../../PRD.md#64-staff-case-management-15-departments): unified triage queue with status, priority, SLA timer, assignee
  - [CASE-3](../../../PRD.md#64-staff-case-management-15-departments): case view with consented summary, notes, appointments, history; every view logged
  - [CASE-6](../../../PRD.md#64-staff-case-management-15-departments): deep flows for Wellness, PAT, Finance & Hardship, Staff Wellbeing & EAP
  - [AI-7](../../../PRD.md#82-guardrails): human in the loop; staff own case decisions, AI only drafted the summary
  - [J2](../../../PRD.md#j2--staff-triage): staff triage journey
  - [CHK-4](../../../PRD.md#10-evaluation-checklist-and-deliverables): operational dashboards (CASE-2–3)
- **Evaluation checklist:** CHK-4 (staff dashboard is one of the four views); supports CHK-1 (Finance → Wellness case returns 404).
- **Journey:** J2 steps 1–4 (open queue, see new consented case, review summary, set priority, add note). Step 5 (transfer) is T-018.

## 4. User stories / flows

**Happy path (Tom, Wellness adviser)**
1. Tom signs in via the role switcher and lands on `/staff/cases`. The department switcher shows only "Wellness & Counselling" (his only assignment).
2. The queue lists Wellness cases ordered by SLA due (soonest first). Priya's case `WEL-0042` (source BOOKING, status NEW, priority MEDIUM, SLA "2d 21h left") is at the top of the NEW filter.
3. He clicks it. `/staff/cases/{id}` shows reference, source, status, priority, SLA timer, the appointment Priya booked, the history timeline, and the summary panel with Priya's approved text, labelled "Shared by the student on 5 Dec 2026, 14:02". The API writes an `audit_events` row `case.view` (purpose `triage`).
4. He sets priority to HIGH (SLA recalculates to one working day from creation) and status to TRIAGED. `first_response_at` is set; a `StatusChange` row and audit `case.update` are written.
5. He adds the note "Called Priya, agreed to discuss extension options with PAT." The note is encrypted with Priya's DEK; audit `case.note_add`.

**Happy path (Alex, Finance DEPT_ADMIN)**
1. Alex opens the Finance queue, filters `status=NEW`, and assigns a hardship case to Sam. The assignee must hold a Finance `StaffAssignment`.

**Failure paths**
1. **Wrong department:** Sam (Finance) pastes Priya's Wellness case URL. `GET /api/v1/staff/cases/{id}` returns 404 `not_found` (existence not leaked); the denial is audited `access.denied`. The page renders `not-found.tsx`.
2. **No consent:** a Wellness case whose student kept the summary private shows `LockedSummary` ("The student has not shared a summary with this department"). `GET /summary` returns 403 `consent_required`.
3. **Invalid transition:** a PATCH `CLOSED → NEW` returns 400 `validation_error` with `details.status`.
4. **Wrong role:** Priya calls `GET /api/v1/staff/cases` → 403 `wrong_portal`, audited.
5. **Assign outside department:** Alex assigns a Finance case to Tom → 400 `validation_error` (`details.assignee`).

## 5. Scope / Out of scope

**In scope**
- `cases.Case` extensions (reference, source, first_response_at, closed_at, summary FK), `cases.Note`, `cases.StatusChange`, `cases.ReferenceCounter`.
- RLS policy on the notes table, same pattern as T-005.
- Queue, case detail, PATCH, notes, summary endpoints with audit.
- SLA computation from priority (working days, Mon–Fri).
- Frontend queue page, case detail page, department switcher.
- Seed step `backend/seed/steps/50_cases.py` for deep-flow and generic departments.

**Out of scope**
- Transfer/referral and re-consent → [T-018](../../phase-3-staff-pat-exec/T-018-case-transfer-escalations/README.md)
- High-risk escalation grid → T-018
- PAT caseload and break-glass → [T-019](../../phase-3-staff-pat-exec/T-019-pat-caseload/README.md)
- TTFR heatmap and backlog charts (read `first_response_at`) → [T-022](../../phase-3-staff-pat-exec/T-022-executive-analytics/README.md)
- Department-specific forms (CASE-7) → [T-029](../../phase-3-staff-pat-exec/T-029-stretch-journal-safewalk-forms/README.md)
- Staff assignment management UI → [T-023](../../phase-3-staff-pat-exec/T-023-admin-audit-viewer/README.md)
- Bank holidays in SLA calendar (weekends only for the demo)

## 6. Technical design

### Data model

App `cases` (PRD §9.2 `cases`, `case_notes`, `case_transfers`). T-005 created the minimal `Case` (id UUID, department FK `org.Department`, subject FK `accounts.User`, status, priority, assignee FK nullable, sla_due, created_at, updated_at) with `CaseQuerySet.for_staff/for_student` and RLS on the cases table. This task adds:

**`cases.Case` (new fields)**

| Field | Type | Constraints / notes |
|---|---|---|
| `reference` | `CharField(max_length=12)` | unique; e.g. `WEL-0042`; set in `save()` on create via `ReferenceCounter` |
| `source` | `CharField(max_length=10, choices=CHAT/BOOKING/TRANSFER/MANUAL)` | default `BOOKING`; T-013 bookings set `BOOKING` |
| `first_response_at` | `DateTimeField(null=True)` | set once, on the first staff PATCH or note; read by T-022 for TTFR |
| `closed_at` | `DateTimeField(null=True)` | set when status → CLOSED, cleared on reopen |
| `summary` | `ForeignKey("chat.ConcernSummary", null=True, on_delete=SET_NULL, related_name="cases")` | the summary the student consented to; never the session |

Indexes: `Index(fields=["department", "status", "sla_due"])` (queue hot path), `Index(fields=["assignee", "status"])`.

Prefix map in `cases/refs.py`: wellness `WEL`, pat `PAT`, academic `ACA`, finance `FIN`, housing `HOU`, visa `VIS`, disability `DIS`, campus-safety `CSF`, staff-eap `EAP`, occ-health `OCC`, hr `HRS`, payroll `PAY`, learning-dev `LOD`, edi `EDI`, health-safety `HSF`.

**`cases.ReferenceCounter`**: `department` OneToOne PK, `last` `PositiveIntegerField(default=0)`. Incremented with `select_for_update()` inside the case-create transaction, so references never collide.

**`cases.Note`** (PRD `case_notes`)

| Field | Type | Notes |
|---|---|---|
| `id` | `UUIDField(primary_key=True, default=uuid4)` | |
| `case` | `ForeignKey(Case, on_delete=CASCADE, related_name="notes")` | indexed |
| `author` | `ForeignKey(User, on_delete=PROTECT, related_name="+")` | |
| `body_enc` | `BinaryField` | **encrypted**: `core.crypto.encrypt_for(case.subject, body, aad=f"cases.Note:body:{id}")`. Uses the **case subject's** DEK so GDPR erasure (T-024) crypto-shreds notes. Never indexed or filtered |
| `key_version` | `PositiveSmallIntegerField(default=1)` | per `database-migrations` rule 7 |
| `created_at` | `DateTimeField(auto_now_add=True)` | |

`Meta.ordering = ["created_at"]`. Body validated 1–4,000 chars in the serializer. If decryption fails (subject erased), the serializer returns `"body": null, "erased": true`.

**`cases.StatusChange`**: `id` UUID, `case` FK CASCADE (`related_name="status_changes"`), `from_status` CharField(choices, blank for creation), `to_status` CharField(choices), `actor` FK User PROTECT, `at` DateTimeField(auto_now_add). Index `(case, at)`.

**Allowed transitions** (`cases/transitions.py`, a dict, validated in the PATCH serializer):

| From | To |
|---|---|
| NEW | TRIAGED, IN_PROGRESS, CLOSED |
| TRIAGED | IN_PROGRESS, WAITING, CLOSED |
| IN_PROGRESS | WAITING, CLOSED |
| WAITING | IN_PROGRESS, CLOSED |
| CLOSED | TRIAGED (reopen) |

**SLA** (`cases/sla.py`, pure function `compute_sla_due(created_at, priority)`): URGENT = +4 clock hours; HIGH = +1 working day; MEDIUM = +3 working days; LOW = +5 working days. Working days skip Saturday and Sunday (Europe/London). Recomputed from `created_at` whenever priority changes.

**RLS** (D-18): migration `cases/migrations/00xx_note_rls.py` with `RunSQL` + `reverse_sql`:

```sql
ALTER TABLE cases_note ENABLE ROW LEVEL SECURITY;
ALTER TABLE cases_note FORCE ROW LEVEL SECURITY;
CREATE POLICY note_staff_scope ON cases_note USING (
  current_setting('app.role', true) = 'SYSTEM_ADMIN'
  OR case_id IN (SELECT c.id FROM cases_case c WHERE c.department_id IN (
      SELECT department_id FROM org_staffassignment
      WHERE user_id = current_setting('app.user_id', true)::uuid)));
```

Students have no policy branch here: they never read notes.

### API contract

All views: `permission_classes = [IsAuthenticated, IsStaffRole]`, queryset `Case.objects.for_staff(request.user)`. Out-of-scope IDs → 404 `not_found` + audit `access.denied`. Errors use `{"error": {"code","message","details","request_id"}}`.

**GET `/api/v1/staff/cases`**: STAFF/PAT/DEPT_ADMIN. Query (whitelisted via a filter serializer): `department` (UUID, must be one of the user's departments, else 400), `status`, `priority`, `assignee=me`, `cursor`. Cursor pagination, ordering `("sla_due", "id")`, page size 25. `select_related("department", "assignee", "subject")`.

```json
{"results": [{"id": "6f1c…", "reference": "WEL-0042", "department": {"id": "…", "slug": "wellness", "name": "Wellness & Counselling"},
  "subject_display_name": "Priya S.", "source": "BOOKING", "status": "NEW", "priority": "MEDIUM",
  "sla_due": "2026-12-08T17:00:00Z", "assignee": null, "summary_state": "CONSENTED", "created_at": "2026-12-05T14:03:11Z"}],
 "next": "https://…/api/v1/staff/cases?cursor=cD0y…", "previous": null}
```

`summary_state` is `CONSENTED`, `LOCKED` or `NONE`, computed with `consent.services.can_view_summary` (no text in lists). Errors: 400 `validation_error` (bad filter), 401, 403 `wrong_portal`.

**GET `/api/v1/staff/cases/{id}?purpose=triage`**: staff, scoped. `purpose` ∈ `triage` (default), `follow_up`, `transfer_review`, `supervision`; other values → 400. Every successful retrieve calls `audit.record(actor, "case.view", case, purpose)` before the response is built.

```json
{"id": "6f1c…", "reference": "WEL-0042", "department": {"slug": "wellness", "name": "Wellness & Counselling"},
 "subject_display_name": "Priya S.", "source": "BOOKING", "status": "TRIAGED", "priority": "HIGH",
 "sla_due": "2026-12-08T14:03:11Z", "assignee": {"id": "…", "display_name": "Tom R."},
 "first_response_at": "2026-12-06T09:12:00Z", "closed_at": null,
 "appointments": [{"id": "…", "starts_at": "2026-12-09T10:00:00Z", "staff_display_name": "Dr Shah", "status": "BOOKED"}],
 "history": [{"from_status": "NEW", "to_status": "TRIAGED", "actor": "Tom R.", "at": "2026-12-06T09:12:00Z"}],
 "notes": [{"id": "…", "author": "Tom R.", "body": "Called Priya, agreed to discuss extension options with PAT.", "erased": false, "created_at": "…"}],
 "summary": {"locked": false, "consented_at": "2026-12-05T14:02:40Z",
   "fields": {"presenting_concern": "…", "tried_so_far": "…", "wants": "…", "urgency": "Soon"}}}
```

Locked variant: `"summary": {"locked": true}`. The `summary` block is built only via T-012's `StaffSummarySerializer` after `can_view_summary` returns True. No transcript, session ID or message field appears in any staff serializer. Errors: 400 (bad purpose), 403 `wrong_portal`, 404 `not_found`.

**PATCH `/api/v1/staff/cases/{id}`**: staff, scoped. Body (any subset):

```json
{"status": "TRIAGED", "priority": "HIGH", "assignee_id": "b2e0…"}
```

Rules: transition must be in the table; priority change recomputes `sla_due`; STAFF/PAT may set `assignee_id` only to themselves or `null`; DEPT_ADMIN may set any user with a `StaffAssignment` in the case's department. First change sets `first_response_at`. Writes `StatusChange` (if status changed) and audit `case.update` (purpose: the changed field names, e.g. `"status,priority"`). Response: the detail body (no second `case.view` row). Errors: 400 `validation_error` (`details.status`, `details.assignee`), 403 `permission_denied` (STAFF assigning others), 404.

**POST `/api/v1/staff/cases/{id}/notes`**: staff, scoped. Body `{"body": "Called Priya, agreed …"}` (1–4,000 chars). Response 201 `{"id": "…", "author": "Tom R.", "body": "…", "created_at": "…"}`. Audit `case.note_add` (purpose `note`, never the text). Sets `first_response_at` if empty. Errors: 400, 404.

**GET `/api/v1/staff/cases/{id}/summary`**: staff, scoped. 200 `{"locked": false, "consented_at": "…", "fields": {…}}` when `can_view_summary` is True (audit `summary.view`); otherwise 403:

```json
{"error": {"code": "consent_required", "message": "The student has not shared a summary with this department.", "details": {}, "request_id": "req_01J…"}}
```

**Consent check context:** the summary is visible only if an active `Consent(scope="summary")` is granted to **this case's department** (or to the requesting PAT user). Implement by calling `can_view_summary(request.user, case.summary)` and confirming the matching consent's `granted_to` is `case.department`; if T-006's signature cannot express that, add an optional `department=` kwarg inside `consent/services.py` (still the single chokepoint).

### Frontend

- `src/app/(staff)/staff/cases/page.tsx`: **Server Component**. Reads `searchParams` (`department`, `status`, `priority`, `assignee`, `cursor`), fetches via `lib/api.server.ts` with `no-store`, renders `DepartmentSwitcher` and the table. `StaffTable` is loaded with `next/dynamic` (`ssr: true`, skeleton fallback) to keep the route chunk small.
- `src/components/staff/StaffTable.tsx` (**Client**): sticky header (`sticky top-0`), columns Reference, Subject, Status, Priority, SLA, Assignee, Summary. `StatusBadge` and `PriorityBadge` use `cva` variants (NEW blue, TRIAGED violet, IN_PROGRESS amber, WAITING slate, CLOSED grey; URGENT red with icon + text, never colour alone). Filters update URL search params via `useSearchParams` + `router.replace`. Row is a link with an accessible name ("Open case WEL-0042").
- `src/components/staff/SlaCountdown.tsx` (**Client**): ticks every 60 s, text "2d 21h left" / "Overdue by 3h" (red + icon), `aria-live="off"` (no announcements every minute), `<time dateTime>`.
- `src/components/staff/DepartmentSwitcher.tsx` (Server): options from `GET /api/v1/me` departments only.
- `src/app/(staff)/staff/cases/[id]/page.tsx` (Server): fetches detail; renders `CaseHeader`, `SummaryPanel` (text) or `LockedSummary` (shared component from `src/components/staff/LockedSummary.tsx`), `NotesList` + `NoteForm` (Client), `AppointmentsList`, `HistoryTimeline` (`<ol>`), `CaseControls` (Client: status/priority/assignee selects, PATCH then `router.refresh()`).
- States: `loading.tsx` skeleton rows; empty state "No cases in this queue"; `error.tsx` with retry; `not-found.tsx` "Case not found or not in your departments"; `consent_required` → `LockedSummary`; `wrong_portal` → redirect home.

### AI / RAG

Not applicable: no model calls here. The summary was drafted by AI in T-012 and is shown verbatim as the student approved it; staff make all decisions (AI-7).

### Sequence

```mermaid
sequenceDiagram
  participant Tom as Tom (browser)
  participant N as Next.js proxy
  participant API as DRF CaseViewSet
  participant DB as Postgres (RLS)
  participant C as consent.services
  participant A as audit.record
  Tom->>N: GET /staff/cases/{id}
  N->>API: GET /api/v1/staff/cases/{id}?purpose=triage
  API->>DB: Case.objects.for_staff(user).get(id) [SET LOCAL app.user_id]
  alt not in user's departments
    API->>A: access.denied
    API-->>N: 404 not_found
  else found
    API->>A: case.view (purpose triage)
    API->>C: can_view_summary(Tom, case.summary)
    C-->>API: True / False
    API-->>N: 200 detail (summary text or {"locked": true})
  end
  Tom->>API: PATCH priority=HIGH, status=TRIAGED
  API->>DB: update case, recompute sla_due, StatusChange, first_response_at
  API->>A: case.update
  Tom->>API: POST /notes
  API->>DB: Note(body_enc = encrypt_for(subject))
  API->>A: case.note_add
```

## 7. Implementation steps

1. [ ] Add fields to `backend/cases/models.py` (`reference`, `source`, `first_response_at`, `closed_at`, `summary`), plus `ReferenceCounter`, `Note`, `StatusChange`; create `backend/cases/refs.py` (prefix map, `next_reference(department)`).
2. [ ] `python manage.py makemigrations cases`; add the separate RLS migration `backend/cases/migrations/00xx_note_rls.py` (RunSQL + reverse). Backfill `reference` for existing rows in a data migration with `reverse_code=noop`.
3. [ ] Create `backend/cases/sla.py` (`compute_sla_due`) and `backend/cases/transitions.py` (`ALLOWED`, `validate_transition`).
4. [ ] Update T-013's case creation (`backend/booking/services.py`) to set `source=BOOKING`, `summary`, `reference`, and `sla_due` via `compute_sla_due`.
5. [ ] Create `backend/cases/serializers.py`: `CaseListSerializer`, `CaseDetailSerializer` (nested appointments, history, notes, summary block), `CaseUpdateSerializer`, `NoteSerializer`, `CaseFilterSerializer`. Explicit `fields`, no `__all__`.
6. [ ] Create `backend/cases/views.py` `StaffCaseViewSet` (list, retrieve, partial_update) + `notes` and `summary` actions; `QueueCursorPagination` in `backend/cases/pagination.py`; `@extend_schema` with examples.
7. [ ] Wire routes in `backend/cases/urls.py` under `staff/cases`, included from `backend/config/urls.py` under `/api/v1/`.
8. [ ] If needed, extend `backend/consent/services.py` `can_view_summary` with the department context (keep one function).
9. [ ] Add `backend/seed/steps/50_cases.py` (see seed list below) and register it in the seed step order.
10. [ ] Write backend tests in `backend/cases/tests/` (files listed in §9).
11. [ ] Frontend: `src/components/staff/{StaffTable,StatusBadge,PriorityBadge,SlaCountdown,DepartmentSwitcher,LockedSummary,SummaryPanel,NotesList,NoteForm,HistoryTimeline,CaseControls}.tsx`.
12. [ ] Frontend pages `src/app/(staff)/staff/cases/page.tsx`, `loading.tsx`, `error.tsx`, `src/app/(staff)/staff/cases/[id]/page.tsx`, `not-found.tsx`.
13. [ ] MSW handlers in `src/test/msw/handlers.ts` for the five endpoints (real shapes + envelope errors); component tests in `src/components/staff/__tests__/` and `src/test/safety/locked-summary.test.tsx`.
14. [ ] Update `docs/api.md` rows for T-017 with full entries; update this README's status.

**Seed `50_cases.py`** (synthetic, Northbridge University; consents created through T-012's consent service so `consent.grant` audit rows exist):
- Wellness: 4 cases: `WEL-0001` URGENT/NEW (from an urgent referral, summary NONE), `WEL-0002` HIGH/TRIAGED consented ("exam anxiety, poor sleep"), `WEL-0003` MEDIUM/NEW locked (student kept it private), `WEL-0004` LOW/CLOSED with 2 notes. Priya's `WEL-0042`-style case is created live in J1 (or seeded when `--reset-demo` skips J1).
- PAT: 3 cases assigned to Dr Shah (extension discussion, attendance worry, career advice).
- Finance & Hardship: 3 cases (hardship fund application, rent arrears, delayed bursary), one locked, one assigned to Sam.
- Staff Wellbeing & EAP: 2 cases whose subjects are **staff** members (a lab technician, an administrator), assigned to Jordan; same model, `subject` is a staff user.
- Other 11 departments: 1 NEW MEDIUM case each so every queue renders (CASE-1).

## 8. Acceptance criteria

1. **AC1:** `GET /api/v1/staff/cases` as Tom returns only Wellness cases, ordered by `sla_due`, with `next` cursor when > 25 rows.
2. **AC2:** As Sam (Finance), `GET /api/v1/staff/cases/{wellness_case_id}` returns 404 `not_found` and writes an `access.denied` audit row.
3. **AC3:** Every successful `GET /api/v1/staff/cases/{id}` writes exactly one `case.view` audit row with the requested purpose; an unknown purpose returns 400.
4. **AC4:** Without consent the detail `summary` is `{"locked": true}` and `GET …/summary` returns 403 `consent_required`; with consent it returns the exact approved text.
5. **AC5:** PATCH `CLOSED → NEW` returns 400 `validation_error`; a valid change writes a `StatusChange` and a `case.update` audit row, and sets `first_response_at` once.
6. **AC6:** Changing priority to URGENT sets `sla_due = created_at + 4h`; HIGH on a Friday-created case lands on Monday.
7. **AC7:** A note's `body_enc` column does not contain the plaintext; the API returns the decrypted body to scoped staff.
8. **AC8:** The queue list endpoint runs in a constant number of queries (≤ 6) for 30 cases.
9. **AC9:** No staff serializer exposes transcript/session/message fields (schema test passes).
10. **AC10:** After `seed_demo`, each of the 15 departments has ≥ 1 case, and the four deep-flow departments have the cases listed in §7.
11. **AC11:** The queue page shows sticky header, badges, SLA countdown, URL-driven filters, and "No cases in this queue" when empty.

## 9. Test plan

- **Unit** (`backend/cases/tests/test_sla.py`, `test_transitions.py`, `test_refs.py`):
  - `test_sla_urgent_is_four_clock_hours`
  - `test_sla_high_skips_weekend`
  - `test_sla_low_is_five_working_days`
  - `test_all_allowed_transitions_pass` / `test_closed_to_new_rejected`
  - `test_reference_increments_per_department` (WEL-0001, WEL-0002, FIN-0001)
- **Integration (API)** (`backend/cases/tests/test_staff_cases_api.py`):
  - `test_list_scoped_to_assigned_departments`
  - `test_list_filters_status_priority_assignee_me`
  - `test_list_rejects_department_not_assigned` (400)
  - `@pytest.mark.safety test_finance_staff_get_wellness_case_returns_404`
  - `@pytest.mark.safety test_student_gets_403_wrong_portal`
  - `@pytest.mark.safety test_every_retrieve_writes_case_view_audit` (two GETs → two rows)
  - `test_retrieve_invalid_purpose_400`
  - `@pytest.mark.safety test_summary_locked_without_consent`
  - `@pytest.mark.safety test_summary_shown_with_consent_exact_text` (string equality with the consented text)
  - `@pytest.mark.safety test_summary_locked_after_withdrawal`
  - `@pytest.mark.safety test_summary_endpoint_403_consent_required`
  - `test_invalid_status_transition_400`
  - `test_patch_sets_first_response_at_once`
  - `test_staff_cannot_assign_others_403` / `test_dept_admin_assigns_within_department` / `test_assign_outside_department_400`
  - `@pytest.mark.safety test_note_encrypted_at_rest` (raw SQL select of `body_enc` has no plaintext; decrypts with subject DEK and AAD)
  - `test_note_add_writes_audit_without_body`
  - `test_queue_query_count` using `django_assert_max_num_queries(6)` with 30 cases
  - `@pytest.mark.safety test_no_transcript_fields_in_staff_serializers` (iterate every serializer in `cases.serializers`; assert none of `session`, `messages`, `transcript`, `content`, `content_enc` in `fields`)
  - `@pytest.mark.safety test_rls_blocks_notes_outside_department` (raw cursor with `SET LOCAL app.user_id` of Sam returns 0 Wellness notes)
  - `test_seed_every_department_has_case`
- **E2E / component** (Vitest + MSW):
  - `it("renders status and priority badges with text, not colour only")`
  - `it("updates URL search params when a filter changes")`
  - `it("shows 'No cases in this queue' for an empty result")`
  - `it("shows overdue SLA in red with 'Overdue by' text")`
  - `src/test/safety/locked-summary.test.tsx`: `it("safety: consent_required shows LockedSummary, not summary text")` (S8)
  - Playwright (T-025 owns the suite): `e2e/j2-staff-triage.spec.ts` steps 1–4.

## 10. Verification / demo steps

Commands (exact forms in `backend-build-test-verify` / `frontend-build-test-verify`): `pytest -q backend/cases`, `pytest -q -m safety`, `python manage.py makemigrations --check --dry-run`, `python manage.py seed_demo --reset-demo`, `npm test -- --run`, `npm run build`.

Click-path:
1. Log in as **Tom** → `/staff/cases`: Wellness queue, sticky header, SLA timers ticking. Filter Status = NEW: URL becomes `?status=NEW`.
2. Open Priya's case → consented summary visible verbatim. Set priority HIGH, status TRIAGED, add a note.
3. Log in as **platform admin** → audit viewer (T-023): `case.view`, `case.update`, `case.note_add` rows by Tom.
4. Log in as **Sam (Finance)** → paste Tom's case URL → "Case not found". Audit shows `access.denied`.
5. Log in as **Alex (Finance DEPT_ADMIN)** → assign a hardship case to Sam.
6. Log in as **Jordan (Staff EAP)** → queue of staff-subject cases (second half of the portal).
7. Log in as **Priya** → `/staff/cases` → redirected/403.

**Show the judges:** the locked vs unlocked summary side by side, the audit row created by simply opening a case, and the 404 for Finance.

## 11. Safety, privacy & GDPR notes

- **Consent:** summary text only via `can_view_summary`, matched to the case's department; withdrawal (T-012) re-locks immediately because the check is live, not cached.
- **Audit events:** `case.view` (every retrieve), `case.update`, `case.note_add`, `summary.view`, `access.denied`. Purpose never contains note or summary text.
- **Encryption:** `Note.body_enc` AES-256-GCM with the subject's DEK and AAD `cases.Note:body:{id}`; erasure (T-024) destroys the DEK, so notes become unreadable and render as "erased".
- **Minimisation:** staff serializers never include transcript, session or message fields; list views show `summary_state` only.
- **Never log:** note bodies, summary text, subject names, filter values containing names. Log case IDs and request IDs.
- **Retention:** cases and notes follow T-024 policy; StatusChange carries no content.
- **Ponytail-exempt:** department scoping + RLS policy, `case.view` audit on every read, consent check, note encryption, input validation (purpose, transitions, assignee, note length).

## 12. Ponytail guidance

- **Simplest acceptable implementation:** one `StaffCaseViewSet` with two `@action`s, a dict for transitions, a pure SLA function, server-rendered pages with one dynamic client table.
- **Allowed shortcuts:**
  - Weekends-only calendar: `# ponytail: SLA skips Sat/Sun only, no UK bank holidays; upgrade to a holidays table`
  - SLA countdown recomputed client-side from `sla_due`: `# ponytail: client clock drift ignored; upgrade to server-sent now offset`
  - History timeline merges status changes and notes in Python: `# ponytail: merge in Python for <100 events per case; upgrade to a UNION query`
  - 11 generic departments get one seeded case each: `# ponytail: shallow seed for non-deep departments; add per-department forms in T-029`
- **Not allowed** (exempt): crisis screening/banner, consent gates, audit logging, field encryption, permission checks, the `is_approved` filter, input validation; plus: skipping `case.view` audit on any retrieve path, using `Case.objects.all()` in a view, caching the summary block, returning 403 instead of 404 for out-of-department cases.

## 13. Skills to load / Agent to review

- **Skills to load:** `ponytail`, `wellbeing-safety`, `api-design`, `database-migrations`, `postgres-patterns`, `auth-patterns`, `security-review`, `error-handling`, `performance-tuning`, `backend-build-test-verify`, `nextjs-patterns`, `frontend-design`, `accessibility`, `component-testing`, `state-management`, `performance`, `frontend-build-test-verify`, `self-review-checklist`.
- **Agent to review:** `backend-code-reviewer`, `frontend-code-reviewer`, `safety-consent-auditor`, `security-reviewer`, `db-auditor`, `backend-performance-auditor`, `accessibility-auditor`.

## 14. Risks / open questions / decisions needed

- Risk: `can_view_summary(staff_user, summary)` has no department argument, so a Wellness consent could unlock the summary for a staff member who is also assigned to Finance. Mitigation: match `granted_to` to `case.department` (see API contract); confirm with the T-006 owner.
- Risk: the queue for a DEPT_ADMIN with many departments gets slow. Mitigation: composite index + EXPLAIN ANALYZE in the PR.
- Open question: should reopening a CLOSED case reset `sla_due`? Default: no, keep the original.
- Open question: CASE-1 demo with single-department personas shows 4 queues live; the other 11 are proven by `test_seed_every_department_has_case`. Confirm that is acceptable for the judges.
- Decision: [D-18](../../../decisions.md#d-18) RLS on `case_notes`; [D-10](../../../decisions.md#d-10) department slugs and prefixes; [D-24](../../../decisions.md#d-24) filters in URL, no store.

## 15. Definition of done

- [ ] All acceptance criteria met, with evidence recorded in the PR
- [ ] Tests in the test plan written and passing (build-test-verify commands run, output read)
- [ ] Review agent run: no high-severity findings open
- [ ] `self-review-checklist` run (incl. `ponytail-review` pass)
- [ ] Status updated here and on the board; `docs/session-notes.md` updated
- [ ] EXPLAIN ANALYZE of the queue query pasted in the PR
- [ ] `docs/api.md` T-017 rows replaced with full entries
- [ ] Seed run shows the deep-flow cases and one case in each of the other 11 departments
