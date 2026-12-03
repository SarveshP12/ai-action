# T-013: Appointment slots, booking, case creation

## 1. Header

| Field | Value |
|---|---|
| ID | T-013 |
| Title | Appointment slots, booking, case creation |
| Phase | 2 Student hub & chatbot |
| Area | full-stack |
| Priority | P0 |
| Estimate | 0.75d |
| Depends on | [T-012](../../phase-2-student-hub-chatbot/T-012-stage3-consent-summary/README.md) |
| Blocks | [T-017](../../phase-3-staff-pat-exec/T-017-staff-triage-case-view/README.md), [T-019](../../phase-3-staff-pat-exec/T-019-pat-caseload/README.md), [T-025](../../phase-4-safety-deploy-demo/T-025-e2e-safety-consent-suite/README.md) |
| Owner | unassigned |
| Status | todo |

## 2. Summary

Adds the `booking` app: staff appointment slots, a slot picker shown after the consent step of Stage 3, and a booking endpoint that, in one database transaction, claims the slot, creates a `cases.Case` in the right department queue and links the student's consented concern summary (or no summary at all). Afterwards Priya can book a real slot with Dr Shah or the Wellness team and see it under "My appointments", and the case is ready for the staff triage queue (T-017) and the PAT caseload (T-019). This task closes the hero journey J1 and with it GATE-2.

## 3. Why this matters

- **User problem (PRD):** students give up when they have to repeat their story and chase several offices for an appointment (PRD §2). The chatbot is only useful if the last step lands the student with a named person at a known time, with exactly the context they agreed to share.
- **Requirements:**
  - [BOT-9](../../../PRD.md#63-stepped-care-chatbot): booking shows available slots for the chosen department/PAT and creates appointment + case.
  - [J1](../../../PRD.md#j1--student-from-overwhelmed-to-booked-hero-flow): hero flow from "overwhelmed" to a booked, consented appointment visible to the PAT.
  - [GATE-2](../../../PRD.md#gates): J1 incl. crisis path and consent on the deployed site by 5 Dec EOD.
  - [CHK-2](../../../PRD.md#10-evaluation-checklist-and-deliverables): functional chatbot pipeline, proven by J1 end to end.
- **Evaluation checklist:** CHK-2 (final step of BOT-1..BOT-9).
- **Journey:** J1 steps 7–8 (book a slot; booking + approved summary appear for Dr Shah).

## 4. User stories / flows

**Happy path: Priya books her PAT with a consented summary**
1. In chat Stage 3 (T-012), the classifier suggests "Personal Academic Tutoring". Priya edits the summary, ticks "Share this summary with Dr Shah (your personal tutor)" and confirms. The summary is now `CONSENTED` to her PAT.
2. The `SlotPicker` opens. It calls `GET /api/v1/departments/{pat_id}/slots?pat=me`, which resolves her active PAT through `pat.Tutee` and lists only Dr Shah's free slots for the next 7 days.
3. She picks Thursday 10:00, online. The confirmation card shows date, time, mode/location and "What Dr Shah will see": the exact approved summary text.
4. She presses "Book". `POST /api/v1/appointments` with `{"slot_id": "...", "summary_id": "..."}` returns 201.
5. The confirmation card switches to "Booked". On her hub, "My appointments" lists it.
6. Dr Shah's caseload (T-019) and the PAT department queue (T-017) show a NEW case with the summary viewable; nothing else from the chat is visible.

**Happy path: book without sharing**
1. In the consent dialog Priya chooses "Keep private", then "Book without sharing".
2. She picks a Wellness slot with Tom. The confirmation card says "Staff will see only your name and appointment time. You can tell them what's going on in person."
3. The case is created with no summary; staff views show the locked summary state (`LockedSummary`, T-017/T-019).

**Failure paths**
1. **Slot taken meanwhile:** another student books the same slot a second earlier. Priya gets 409 `conflict`; the picker shows "That time was just taken. Here are the times still free." and reloads the slot list.
2. **Summary not consented to this department:** a crafted request attaches a `DRAFT` or `WITHDRAWN` summary, or one consented to Wellness while booking Finance. API returns 403 `consent_required`; nothing is created.
3. **Someone else's PAT:** a request books a `pat` slot belonging to a PAT who is not the student's active tutor. API returns 404 `not_found`.
4. **Wrong role:** Tom (STAFF) calls `POST /api/v1/appointments` → 403 `wrong_portal`, audited as `access.denied`.
5. **Gemini down:** booking makes no Gemini call, so it still works (NFR-11). The classifier fallback in T-012 lets the student pick a department by hand.
6. **No active PAT:** `?pat=me` for a student without an active `pat.Tutee` row → 404 `not_found`, UI shows "We couldn't find your personal tutor. You can book with the Wellness team instead."

## 5. Scope / Out of scope

**In scope**
- `booking.Slot` and `booking.Appointment` models, migrations, RLS policy on `booking_appointment`.
- `GET /api/v1/departments/{id}/slots`, `POST /api/v1/appointments`, `GET /api/v1/appointments`.
- Atomic booking: slot lock, consent check, case creation with priority + SLA, summary link, audit.
- Seed step `backend/seed/steps/40_slots.py`.
- Frontend `SlotPicker`, `BookingConfirmation`, `MyAppointments`, wiring into the Stage 3 panel from T-012.

**Out of scope**
- Staff triage queue, case view and case status changes → [T-017](../../phase-3-staff-pat-exec/T-017-staff-triage-case-view/README.md).
- PAT caseload and upcoming-meetings view → [T-019](../../phase-3-staff-pat-exec/T-019-pat-caseload/README.md).
- Re-consent on transfer → [T-018](../../phase-3-staff-pat-exec/T-018-case-transfer-escalations/README.md).
- Cancelling or rescheduling from the student UI, staff slot management UI, calendar invites, email/SMS reminders (roadmap; `CANCELLED`/`NO_SHOW` exist as statuses for staff and seed only).
- Staff-as-client booking for staff-facing departments (Staff EAP cases for the demo come from the seed).
- Playwright J1 spec → [T-025](../../phase-4-safety-deploy-demo/T-025-e2e-safety-consent-suite/README.md).

## 6. Technical design

### Data model

App `booking` (PRD §9.2 tables `slots`, `appointments`).

`booking.Slot` (`booking_slot`)

| Field | Type | Notes |
|---|---|---|
| `id` | `UUIDField(primary_key=True, default=uuid4)` | |
| `staff` | `FK(accounts.User, on_delete=PROTECT, related_name="slots")` | must hold a `StaffAssignment` to `department` (or be the PAT for `pat`) — validated in `clean()` and the seed |
| `department` | `FK(org.Department, on_delete=PROTECT)` | |
| `starts_at` | `DateTimeField()` | timezone-aware, stored UTC, displayed Europe/London |
| `ends_at` | `DateTimeField()` | |
| `mode` | `CharField(max_length=16, choices=IN_PERSON/ONLINE)` | |
| `location` | `CharField(max_length=200)` | room name or "Online (link sent by staff)"; no real meeting links in seed |
| `is_booked` | `BooleanField(default=False)` | flipped inside the booking transaction |

- `Meta.indexes = [Index(fields=["department", "starts_at"], name="slot_dept_start_idx")]`
- `Meta.constraints = [CheckConstraint(check=Q(ends_at__gt=F("starts_at")), name="slot_ends_after_start")]`

`booking.Appointment` (`booking_appointment`)

| Field | Type | Notes |
|---|---|---|
| `id` | `UUIDField(primary_key=True, default=uuid4)` | |
| `slot` | `OneToOneField(Slot, on_delete=PROTECT, related_name="appointment")` | DB-level backstop against double booking |
| `student` | `FK(accounts.User, on_delete=CASCADE, related_name="appointments")` | |
| `department` | `FK(org.Department, on_delete=PROTECT)` | copied from `slot.department`; denormalised so the RLS policy needs no join |
| `case` | `FK(cases.Case, on_delete=PROTECT, related_name="appointments")` | |
| `summary` | `FK(chat.ConcernSummary, null=True, blank=True, on_delete=SET_NULL)` | null = student chose not to share |
| `status` | `CharField(max_length=16, choices=BOOKED/CANCELLED/COMPLETED/NO_SHOW, default=BOOKED)` | |
| `created_at` | `DateTimeField(auto_now_add=True)` | |

- `Meta.indexes = [Index(fields=["student", "-created_at"])]`
- No encrypted fields here: slot times and department are metadata; the sensitive text stays in `chat.ConcernSummary.fields_enc` (T-012).
- **Summary → case link:** `chat.ConcernSummary.case` (`FK(cases.Case, null=True, on_delete=SET_NULL)`). If T-012 did not add it, this task adds it in a `chat` migration.
- **Case fields used** (from T-005's minimal `cases.Case`): `subject`, `department`, `status=NEW`, `priority`, `assignee` (set to the PAT for `pat` bookings, the slot's staff otherwise), `sla_due`.

**RLS (D-18)** — migration `backend/booking/migrations/0002_appointment_rls.py` (`RunSQL` with `reverse_sql`), same shape as T-005's `cases_case` policy:

```sql
ALTER TABLE booking_appointment ENABLE ROW LEVEL SECURITY;
ALTER TABLE booking_appointment FORCE ROW LEVEL SECURITY;
CREATE POLICY appointment_scope ON booking_appointment USING (
  current_setting('app.role', true) = 'SYSTEM_ADMIN'
  OR student_id = current_setting('app.user_id', true)::uuid
  OR department_id IN (SELECT department_id FROM org_staffassignment
                       WHERE user_id = current_setting('app.user_id', true)::uuid)
  OR slot_id IN (SELECT id FROM booking_slot
                 WHERE staff_id = current_setting('app.user_id', true)::uuid));
```
The default `WITH CHECK` equals `USING`, so a student can insert only rows where `student_id` is themselves. The same holds for T-005's `cases_case` policy (`subject_id` = the student), which is what lets the booking transaction insert the case.

**Priority and SLA** (`backend/booking/services.py`):
- `URGENCY_TO_PRIORITY = {"LOW": "LOW", "MEDIUM": "MEDIUM", "HIGH": "HIGH"}` applied to the summary's student-selected `urgency` (T-012). No summary → `MEDIUM`. `URGENT` is never set from student input; it is reserved for staff and crisis escalations.
- `settings.CASE_SLA_HOURS = {"URGENT": 4, "HIGH": 24, "MEDIUM": 72, "LOW": 120}`; `sla_due = now + timedelta(hours=CASE_SLA_HOURS[priority])`.

### API contract

All views: `permission_classes = [IsAuthenticated, IsStudent]`. Errors use `{"error": {"code","message","details","request_id"}}`.

**`GET /api/v1/departments/{id}/slots?from=&to=`** and **`?pat=me`** — STUDENT
- `from`/`to` ISO dates, default today → +7 days, max range 14 days (else 400 `validation_error`). Only `is_booked=False` and `starts_at > now()`.
- Department must have `audience=STUDENT`; a staff-facing department → 404 `not_found`.
- `?pat=me`: `{id}` must be the `pat` department; resolve `pat.Tutee.objects.get(student=request.user, active=True).pat` and filter `staff=that PAT`. Without `pat=me`, a `pat` department returns 400 `validation_error` (PAT slots are only listed for your own PAT). No active tutee → 404.

```json
{"results": [
  {"id": "6f1c…", "starts_at": "2026-12-11T10:00:00Z", "ends_at": "2026-12-11T10:30:00Z",
   "mode": "ONLINE", "location": "Online (link sent by staff)",
   "staff_display_name": "Dr Shah", "department": {"id": "…", "slug": "pat", "name": "Personal Academic Tutoring"}}
], "next": null, "previous": null}
```

**`POST /api/v1/appointments`** — STUDENT
```json
{"slot_id": "6f1c…", "summary_id": "a2b9…"}
```
`summary_id` may be `null`. Response 201:
```json
{"id": "c71e…", "status": "BOOKED", "starts_at": "2026-12-11T10:00:00Z", "ends_at": "2026-12-11T10:30:00Z",
 "mode": "ONLINE", "location": "Online (link sent by staff)", "staff_display_name": "Dr Shah",
 "department": {"slug": "pat", "name": "Personal Academic Tutoring"},
 "summary_shared": true, "case": {"id": "9d0a…", "status": "NEW"}}
```
| Status | Code | When |
|---|---|---|
| 400 | `validation_error` | missing/invalid UUIDs, slot in the past |
| 403 | `consent_required` | summary not `CONSENTED`, or consent not to this department/PAT, or withdrawn |
| 403 | `wrong_portal` | non-student caller |
| 404 | `not_found` | slot or summary does not exist, summary owned by someone else, PAT slot not the student's PAT, staff-facing department |
| 409 | `conflict` | slot already booked, or summary already linked to another case |

Transaction (`booking.services.book_appointment(student, slot_id, summary_id)`):
```python
with transaction.atomic():
    slot = Slot.objects.select_for_update().select_related("department", "staff").get(id=slot_id)  # 404
    if slot.is_booked: raise Conflict()
    _check_pat_scope(student, slot)                       # 404 if PAT slot of another tutor
    summary = None
    if summary_id:
        summary = ConcernSummary.objects.select_for_update().get(id=summary_id, session__user=student)  # 404
        if summary.case_id: raise Conflict()
        if not consent.services.can_view_summary(slot.staff, summary): raise ConsentRequired()
    case = Case.objects.create(subject=student, department=slot.department, status="NEW",
                               priority=_priority(summary), sla_due=_sla(...), assignee=slot.staff)
    appt = Appointment.objects.create(slot=slot, student=student, department=slot.department,
                                      case=case, summary=summary)
    slot.is_booked = True; slot.save(update_fields=["is_booked"])
    if summary: summary.case = case; summary.save(update_fields=["case"])
    audit.record(actor=student, action="appointment.book", target=appt, purpose="student_booking")
```
`can_view_summary(slot.staff, summary)` is the single consent chokepoint: it is true only if the summary is `CONSENTED` and an active `Consent(scope="summary")` grants it to the slot's department or (for `pat`) to that PAT user. An `IntegrityError` on the `slot` OneToOne is caught and mapped to 409 as a second line of defence.

**`GET /api/v1/appointments`** — STUDENT, own rows only (`Appointment.objects.filter(student=request.user)`), cursor pagination ordered by `slot__starts_at`, same item shape as the POST response. Default shows upcoming `BOOKED` first, then past.

### Frontend

- `frontend/src/components/booking/SlotPicker.tsx` — **Client**. Props: `departmentId`, `isPat`, `summaryId | null`. Fetches slots via `lib/api.client.ts`; groups by day; each slot is a radio (`role="radiogroup"`, label "Thursday 11 December, 10:00 to 10:30, online, Dr Shah"). States: skeleton (3 rows), empty ("No free times in the next week. Try the Wellness team, or use Get help now if you need someone today."), error ("Couldn't load times right now" + retry). On 409 refetch and announce via `aria-live="polite"`.
- `frontend/src/components/booking/BookingConfirmation.tsx` — **Client**. Shows date/time/mode/location and a "What staff will see" panel: the exact approved summary text passed from the consent step, or "Nothing from your chat. Staff will see only your name and appointment time." Primary "Book" button, secondary "Choose another time". After 201 shows "Booked" with focus moved to the heading.
- Wiring: the Stage 3 panel from T-012 (`frontend/src/components/chat/`) renders `SlotPicker` after a successful consent, and after "Keep private" offers a "Book without sharing" button that opens `SlotPicker` with `summaryId={null}`.
- `frontend/src/components/hub/MyAppointments.tsx` — **Server**, fetched with `no-store` via `lib/api.server.ts`, rendered on `src/app/(student)/student/page.tsx` in its own `<Suspense>` with a skeleton. Empty: "No appointments yet." Error: quiet "Couldn't load your appointments".
- Error mapping by `code`: `conflict` → refetch slots; `consent_required` → back to the consent dialog with "Please confirm sharing first"; `not_found` → "That time isn't available".

### AI / RAG

Not applicable: booking is deterministic and makes no Gemini or RAG call, which is what keeps it working when Gemini is down (NFR-11).

### Sequence

```mermaid
sequenceDiagram
  autonumber
  actor P as Priya (STUDENT)
  participant UI as Next.js (SlotPicker)
  participant API as DRF booking
  participant DB as Postgres (RLS)
  participant AU as audit.record
  actor S as Dr Shah (PAT)
  P->>UI: ticks consent (T-012) → summary CONSENTED to PAT
  UI->>API: GET /departments/{pat}/slots?pat=me
  API->>DB: pat.Tutee(student=Priya, active) → PAT; free slots
  API-->>UI: slots
  P->>UI: picks slot, reviews "what staff will see", Book
  UI->>API: POST /appointments {slot_id, summary_id}
  API->>DB: BEGIN; SELECT slot FOR UPDATE
  alt slot already booked
    API-->>UI: 409 conflict
  else summary not consented to this dept/PAT
    API-->>UI: 403 consent_required
  else ok
    API->>DB: INSERT case (NEW, priority, sla_due)
    API->>DB: INSERT appointment; slot.is_booked=true; summary.case=case
    API->>AU: appointment.book
    API->>DB: COMMIT
    API-->>UI: 201 appointment
  end
  S->>API: GET /staff/pat/caseload (T-019) / GET /staff/cases (T-017)
  API-->>S: new case + upcoming meeting; summary only via can_view_summary
```

## 7. Implementation steps

1. [ ] Create the app: `backend/booking/__init__.py`, `apps.py`, register in `backend/config/settings/base.py` `INSTALLED_APPS`.
2. [ ] Write `backend/booking/models.py` (`Slot`, `Appointment`, choices, index, check constraint); run `makemigrations booking` → `backend/booking/migrations/0001_initial.py`.
3. [ ] Add `backend/booking/migrations/0002_appointment_rls.py` with the policy above and `reverse_sql` (`DROP POLICY …; ALTER TABLE … DISABLE ROW LEVEL SECURITY;`).
4. [ ] If missing, add `case` FK to `backend/chat/models.py` `ConcernSummary` with a new migration in `backend/chat/migrations/`.
5. [ ] Add `CASE_SLA_HOURS` to `backend/config/settings/base.py`.
6. [ ] Write `backend/booking/services.py`: `list_slots(student, department, date_from, date_to, pat_me)`, `book_appointment(...)`, `_priority`, `_sla`, `_check_pat_scope`.
7. [ ] Add exceptions `Conflict` (409 `conflict`) to `backend/core/errors.py` if T-001/T-006 did not; reuse `ConsentRequired`.
8. [ ] Write `backend/booking/serializers.py`: `SlotSerializer`, `BookingRequestSerializer` (`slot_id` UUID, `summary_id` UUID nullable), `AppointmentSerializer` (explicit `fields`, `summary_shared = summary_id is not None`, never the summary text).
9. [ ] Write `backend/booking/views.py` (`DepartmentSlotsView`, `AppointmentListCreateView`) with `IsStudent`, `@extend_schema` examples; mount in `backend/booking/urls.py` and include in `backend/config/urls.py` at `departments/<uuid:id>/slots` and `appointments`.
10. [ ] Seed step `backend/seed/steps/40_slots.py` registered in the T-007 step registry: for the next 5 working days (skip Sat/Sun, relative to the seed run date) create 30-min slots — Tom/Wellness 10:00, 11:00, 14:00 in person "Student Hub, Room 2"; Dr Shah/PAT 09:30, 10:00, 15:00 (alternating online/in person "Engineering Building 3.12"); Sam/Finance 11:00, 14:30; Jordan/Staff EAP 13:00, 16:00 online. Idempotent under `--reset-demo`.
11. [ ] Tests in `backend/booking/tests/` (see section 9), including the race test with `transactional_db`.
12. [ ] Frontend: `frontend/src/components/booking/SlotPicker.tsx`, `BookingConfirmation.tsx`, `frontend/src/components/hub/MyAppointments.tsx`; wire into the T-012 Stage 3 panel under `frontend/src/components/chat/`; add `MyAppointments` to `frontend/src/app/(student)/student/page.tsx`.
13. [ ] MSW handlers for the three endpoints (incl. 409/403 envelopes) in `frontend/src/test/msw/handlers.ts`; component tests in `frontend/src/components/booking/*.test.tsx` and `frontend/src/test/safety/booking-consent.test.tsx`.
14. [ ] Update the rows for these endpoints in `docs/api.md` to full entries (documentation skill) and regenerate `backend/schema.yml`.

## 8. Acceptance criteria

1. **AC1:** `GET /api/v1/departments/{wellness_id}/slots` as Priya returns only free, future Wellness slots in the requested window; a staff-facing department returns 404.
2. **AC2:** `GET /api/v1/departments/{pat_id}/slots?pat=me` as Priya returns only Dr Shah's slots; a student with no active tutee gets 404.
3. **AC3:** `POST /api/v1/appointments` with a consented summary returns 201, creates exactly one `Appointment`, one `Case` (department = slot department, `status=NEW`, priority from urgency, `sla_due` per `CASE_SLA_HOURS`), sets `slot.is_booked=True`, links `summary.case`, and writes one `appointment.book` audit event.
4. **AC4:** Two concurrent bookings of the same slot → exactly one 201 and one 409 `conflict`; one appointment row exists.
5. **AC5:** Booking with a `DRAFT`, `WITHDRAWN`, or other-department summary returns 403 `consent_required` and creates no case, appointment or audit `appointment.book` row.
6. **AC6:** Booking with `summary_id: null` returns 201 with `summary_shared: false`; the case has no linked summary.
7. **AC7:** A PAT slot belonging to Dr Okafor cannot be booked by Priya (404).
8. **AC8:** `GET /api/v1/appointments` returns only the caller's appointments; with RLS context set to Priya, a raw `Appointment.objects.all()` returns no other student's rows.
9. **AC9:** With the Gemini client patched to raise, booking still returns 201 and the mock is never called.
10. **AC10:** The UI shows the slot picker after consent and after "Book without sharing", the confirmation card shows exactly the approved summary or "Nothing from your chat", and "My appointments" lists the new booking.
11. **AC11:** After `seed_demo --reset-demo`, each of Tom, Dr Shah, Sam and Jordan has slots on each of the next 5 working days.

## 9. Test plan

- **Unit (`backend/booking/tests/test_services.py`):**
  - `test_priority_maps_student_urgency` (LOW/MEDIUM/HIGH; none → MEDIUM; never URGENT)
  - `test_sla_due_uses_case_sla_hours`
  - `test_slot_check_constraint_rejects_end_before_start` (IntegrityError)
- **Integration (`backend/booking/tests/test_api.py`):**
  - `test_list_slots_returns_only_free_future_slots_in_window`
  - `test_list_slots_staff_facing_department_404`
  - `test_list_slots_pat_me_returns_only_own_pat`
  - `test_list_slots_pat_me_without_tutee_404`
  - `test_list_slots_range_over_14_days_400`
  - `test_book_with_consented_summary_creates_case_with_department_and_sla`
  - `test_book_links_summary_to_case_and_audits_appointment_book`
  - `test_book_without_summary_allowed_case_has_no_summary`
  - `test_book_already_booked_slot_409`
  - `test_book_summary_already_linked_409`
  - `test_book_other_students_summary_404`
  - `test_book_pat_slot_of_other_pat_404`
  - `test_book_as_staff_403_wrong_portal`
  - `test_book_works_when_gemini_down` (patch `core.ai.gemini` to raise; assert not called)
  - `test_my_appointments_lists_only_own` (+ `django_assert_max_num_queries(4)`)
- **Safety (`@pytest.mark.safety`, `backend/booking/tests/test_safety.py`):**
  - `test_double_booking_race_one_succeeds_one_409` (two threads, `transactional_db`, barrier before `book_appointment`)
  - `test_unconsented_summary_403_and_nothing_created` (parametrised: DRAFT, WITHDRAWN, consented-to-wellness-but-booking-finance)
  - `test_withdrawn_consent_after_draft_blocks_booking`
  - `test_other_student_cannot_see_appointment_via_rls` (set `app.user_id` to Priya, query raw)
  - `test_appointment_serializer_never_contains_summary_text`
- **Component (Vitest + MSW):**
  - `it("lists slots grouped by day with accessible radio labels")`
  - `it("shows empty state with Wellness and Get help now when no slots")`
  - `it("refetches and announces when booking returns 409")`
  - `it("confirmation shows exactly the approved summary text")`
  - `it("book without sharing shows nothing-from-your-chat copy and posts summary_id null")`
  - `src/test/safety/booking-consent.test.tsx`: `it("safety: consent_required returns user to consent step and shows no success")`
- **E2E:** the J1 Playwright spec `e2e/j1-hero-flow.spec.ts` is owned by T-025; this task makes it passable.

## 10. Verification / demo steps

1. Backend checks (exact forms in `backend-build-test-verify`): `ruff check .`, `python manage.py makemigrations --check --dry-run`, `pytest -q backend/booking`, `pytest -q -m safety`.
2. Migration reversibility: `python manage.py migrate booking 0001` then `python manage.py migrate booking`.
3. Frontend (exact forms in `frontend-build-test-verify`): `npm test -- --run src/components/booking src/test/safety`, `npm run build`.
4. `python manage.py seed_demo --reset-demo`, then click-path:
   - Login as **Priya** → Chat → "I feel overwhelmed with my exams and can't focus" → opt into guidance → "Can I talk to someone?" → choose PAT → edit summary → tick consent → slot picker shows Dr Shah's times → pick one → confirmation shows the summary → Book → "Booked".
   - Hub → "My appointments" shows the booking.
   - Switch to **Dr Shah** → PAT caseload (T-019) shows the upcoming meeting and "View Summary" opens exactly the approved text.
   - Switch to **Tom** → Wellness queue (T-017) does **not** show Priya's PAT case.
5. Repeat as Priya with "Keep private" → "Book without sharing" with Wellness; as **Tom** the case shows the locked summary state.
6. Gemini-down check: unset `GEMINI_API_KEY` on a local run, repeat step 5 — booking still succeeds.
7. Show judges: the consent-then-book moment, the "What staff will see" card, and Dr Shah seeing only the approved summary. Optionally the admin audit viewer (T-023) showing `consent.grant` then `appointment.book`.

## 11. Safety, privacy & GDPR notes

- **Consent:** a summary is attached only if `consent.services.can_view_summary(slot.staff, summary)` is true at booking time, inside the transaction. Booking without a summary is always allowed; nothing from the chat travels with it.
- **Audit events:** `appointment.book` (actor student, target appointment, purpose `student_booking`); `access.denied` from the permission class on wrong-role calls. Staff reads of the resulting case are audited by T-017/T-019 (`case.view`, `summary.view`).
- **Encryption:** no new encrypted fields; summary text stays in `ConcernSummary.fields_enc`. Appointment metadata (time, department) is not special-category text but is still RLS-protected.
- **Isolation:** RLS on `booking_appointment` (D-18) plus queryset scoping `filter(student=request.user)`; out-of-scope objects return 404.
- **Retention:** appointments and cases are kept for the case lifecycle; erasure (T-024) anonymises `student` and crypto-shreds the summary.
- **Never log:** summary text, urgency free text, student names/emails. Log appointment/case IDs and request IDs only.
- **Ponytail-exempt:** the consent check, `select_for_update` + OneToOne double-booking protection, the audit write, the `IsStudent` permission, PAT scoping, RLS policy, request validation.

## 12. Ponytail guidance

- **Simplest acceptable demo implementation:** two models, one service function with the transaction, three DRF views, one seed step, a radio-list picker without a calendar widget.
- **Allowed shortcuts:**
  - Calendar-hour SLAs: `# ponytail: SLA in calendar hours, not working hours; upgrade to a business-calendar helper when departments set their own SLAs`
  - No cancel/reschedule UI: `# ponytail: students can't cancel in-app; add PATCH /appointments/{id} when staff request it`
  - Assignee = slot staff: `# ponytail: case assignee is the slot owner; DEPT_ADMIN reassignment arrives with T-017`
  - Fixed seeded slot times: `# ponytail: slots seeded, no staff availability editor; upgrade to a staff slot UI`
  - Online location text only: `# ponytail: no meeting-link generation; integrate Teams/Zoom later`
- **Not allowed (exempt):** crisis screening/banner, consent gates, audit logging, field encryption, permission checks, the `is_approved` filter, input validation; plus, for this task, the slot row lock, the OneToOne backstop, PAT scoping and the appointments RLS policy.

## 13. Skills to load / Agent to review

- **Skills to load:** `ponytail`, `wellbeing-safety`, `api-design`, `database-migrations`, `postgres-patterns`, `auth-patterns`, `security-review`, `error-handling`, `backend-build-test-verify`, `frontend-design`, `accessibility`, `nextjs-patterns`, `component-testing`, `state-management`, `frontend-build-test-verify`, `self-review-checklist`.
- **Agent to review:** `backend-code-reviewer`, `safety-consent-auditor`, `db-auditor` (RLS + constraint), `api-contract`, `frontend-code-reviewer`, `accessibility-auditor`.

## 14. Risks / open questions / decisions needed

- Risk: T-012's `urgency` values may differ from `LOW/MEDIUM/HIGH`; mitigation: keep `URGENCY_TO_PRIORITY` as the single mapping and align it when T-012 lands.
- Risk: `can_view_summary(slot.staff, summary)` might check consent via the case department, which does not exist yet at booking time; mitigation: confirm with T-006/T-012 that it accepts a summary before a case exists (granted_to = summary department or PAT user), otherwise add a `consent.services.has_active_consent(summary, department, pat_user)` beside it and call that.
- Risk: RLS is bypassed if the app DB role owns the tables; mitigation: inherited from T-005 / [D-07](../../../decisions.md#d-07).
- Open question: who books Staff EAP slots? Students can't (staff-facing department → 404). For the demo, Staff EAP cases are seeded; a staff-client booking path is roadmap.
- Decision: [D-18](../../../decisions.md#d-18) puts appointments among the four RLS tables; this task owns that policy.
- Decision: [D-10](../../../decisions.md#d-10) department slugs (`wellness`, `pat`, `finance`, `staff-eap`) used by the seed step.

## 15. Definition of done

- [ ] All acceptance criteria met, with evidence recorded in the PR
- [ ] Tests in the test plan written and passing (build-test-verify commands run, output read)
- [ ] Review agent run: no high-severity findings open
- [ ] `self-review-checklist` run (incl. `ponytail-review` pass)
- [ ] Status updated here and on the board; `docs/session-notes.md` updated
- [ ] Race test passes 10 runs in a row (no flakiness)
- [ ] RLS migration applied and reversed locally
- [ ] J1 walked end to end on the **deployed** site (GATE-2) with a screenshot of Dr Shah's view in the PR
