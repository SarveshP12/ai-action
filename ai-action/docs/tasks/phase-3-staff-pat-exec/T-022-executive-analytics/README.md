# T-022: Executive anonymised analytics dashboard

## 1. Header

| Field | Value |
|---|---|
| ID | T-022 |
| Title | Executive anonymised analytics dashboard |
| Phase | 3 Staff, PAT & exec |
| Area | full-stack |
| Priority | P0 (EXEC-1, EXEC-2, AI-5); the EXEC-3 compliance panel is P1 and is cut-line item 6 |
| Estimate | 0.75d |
| Depends on | [T-014](../../phase-2-student-hub-chatbot/T-014-student-hub-gamification/README.md), [T-017](../../phase-3-staff-pat-exec/T-017-staff-triage-case-view/README.md) |
| Blocks | [T-027](../../phase-4-safety-deploy-demo/T-027-ponytail-debt-review/README.md) |
| Owner | unassigned |
| Status | todo |

## 2. Summary

This task builds the Director of Student Services' dashboard at `/exec`. It shows anonymised weekly mood and stress trends by faculty, service demand per department, the open-case backlog, a time-to-first-response heatmap and, if time allows, a compliance panel with counts. Every number is an aggregate. Any group with fewer than 10 distinct students is hidden, and shows as "<10". No endpoint in the `analytics` app ever returns a row about one student, or any personal data.

## 3. Why this matters

- **User problem (PRD):** leaders can't see where demand and distress build up until complaints arrive (PRD §2). They need trends and bottlenecks without being able to identify any student (PRD §5 J4, §8.2 "No profiling").
- **Requirements:**
  - [EXEC-1](../../../PRD.md#66-executive-analytics-and-admin): mood/stress trends by week and faculty, groups under 10 suppressed
  - [EXEC-2](../../../PRD.md#66-executive-analytics-and-admin): utilisation by department, backlog, time-to-first-response heatmap
  - [EXEC-3](../../../PRD.md#66-executive-analytics-and-admin): compliance panel (audit events, consent rates, data-subject requests). P1, cuttable
  - [AI-5](../../../PRD.md#82-guardrails): no profiling; aggregates with small-group suppression; no per-student endpoint
  - [NFR-12](../../../PRD.md#7-non-functional-requirements): crisis, suppression and consent counters, with no content
  - [J4](../../../PRD.md#j4--executive-view): executive view, minute 4 of the demo
  - [CHK-4](../../../PRD.md#10-evaluation-checklist-and-deliverables): operational dashboards (EXEC-1–2 is the fourth view)
  - [GATE-3](../../../PRD.md#gates): four dashboards render with seed data by 6 Dec EOD
- **Evaluation checklist:** CHK-4 (fourth dashboard in the role-switch walk-through).
- **Journey:** J4. The Director sees trends, demand, bottlenecks and audit stats, and small groups are visibly suppressed.

## 4. User stories / flows

**Happy path (Director, EXECUTIVE)**
1. The Director picks "Director of Student Services" in the demo role switcher and lands on `/exec`.
2. The page header says "Anonymised. Groups under 10 hidden."
3. **Wellbeing trends:** a line chart of mean mood and mean stress per faculty over the last 8 weeks. The Law faculty (seeded with exactly 9 students) shows "<10" in every week, and its line is absent from the chart, with a legend note saying why.
4. **Utilisation:** a bar chart of cases opened per department per week, a backlog table (open cases by status), and a heatmap of median hours to first response by department × weekday.
5. **Compliance (P1):** audit event counts by action, consent rate, export/erase request counts, crisis escalation count and suppressed RAG answer count.
6. Under every chart, a "Show as table" disclosure opens the same numbers as an accessible table.

**Failure paths**
1. Priya (STUDENT) or Tom (STAFF) calls `GET /api/v1/analytics/overview`. The response is 403 `wrong_portal`, and `access.denied` is audited. The Next.js `(exec)` layout redirects them home.
2. `weeks=99` is sent. The response is 400 `validation_error` (allowed range is 1–26).
3. A decrypt fails for one mood log (corrupt or erased key). That row is skipped and counted as `decrypt_errors` in a log line with no values. The response is still produced. If skipping makes a cell fall under 10 students, that cell is suppressed.
4. The API is down. `error.tsx` shows "Analytics couldn't load right now" with a retry button. No cached client copy is shown.

## 5. Scope / Out of scope

**In scope**
- `analytics` app: `Counter` model, `counters.incr()` helper, suppression helpers, four GET endpoints, 5-minute cache of the suppressed results.
- One-line `analytics.counters.incr(...)` calls added at three existing sites: the crisis branch (T-008), RAG suppression (T-010) and consent grant (T-012).
- `/exec` page with charts, table alternatives, suppressed-cell rendering, and loading, empty and error states.
- Seed step: about 200 synthetic students over 6 faculties (Law has exactly 9), 8 weeks of mood logs, and historic cases with `first_response_at`.

**Out of scope**
- Nightly anonymised aggregate table `analytics.WeeklyWellbeing`. This is the documented upgrade path; see section 12.
- CSV/PDF export of analytics. Not required by the PRD.
- Drill-down to individual cases or students. Forbidden by AI-5.
- Audit log browsing. That belongs to admin, not exec → [T-023](../../phase-3-staff-pat-exec/T-023-admin-audit-viewer/README.md).
- Data-subject request handling itself → [T-024](../../phase-3-staff-pat-exec/T-024-gdpr-export-erasure/README.md). This task only counts its audit events.

## 6. Technical design

### Data model

App `analytics` (`backend/analytics/`).

`analytics.Counter`. Daily counts for NFR-12. Never stores content, user IDs or department IDs.

| Field | Type | Notes |
|---|---|---|
| `id` | `UUIDField(primary_key=True, default=uuid4)` | |
| `name` | `CharField(max_length=40, choices=CounterName.choices)` | `crisis_hits`, `suppressed_answers`, `consents_granted` |
| `date` | `DateField()` | Europe/London date of the increment |
| `count` | `PositiveIntegerField(default=0)` | |

- `Meta.constraints = [UniqueConstraint(fields=["name", "date"], name="analytics_counter_name_date_uniq")]`.
- `Meta.indexes = [Index(fields=["date"])]`.
- `counters.incr(name)` does `Counter.objects.get_or_create(name=..., date=today)`, then `.update(count=F("count") + 1)`. It's atomic and never takes a payload argument, so no content can be passed in.

The other models are read only and owned by other tasks:
- `accounts.User`: `faculty`, `role`, `is_active`.
- `hub.MoodLog`: `user`, `date`, `mood_enc`, `stress_enc` (**encrypted**, AES-256-GCM per-user DEK). Decrypted with `core.crypto.decrypt_for(user, blob, aad=f"hub.MoodLog:{field}:{id}")`.
- `cases.Case`: `department`, `subject`, `status`, `created_at`, `first_response_at` (plaintext metadata).
- `chat.ConcernSummary`: `created_at`, `consented_at` (plaintext metadata only).
- `audit.Event`: `action`, `created_at`.
- `safety.Escalation`: `created_at`.

No new encrypted fields. The analytics app stores no personal data.

**Suppression rules** (`backend/analytics/suppression.py`, Ponytail-exempt):
1. **Threshold.** `MIN_GROUP = 10`. A cell is published only if at least 10 **distinct students** contribute to it.
2. **In SQL for plaintext metrics.** For example, `Case.objects.values("department__slug", week=TruncWeek("created_at")).annotate(n=Count("subject", distinct=True), cases=Count("id")).filter(n__gte=10)` compiles to `HAVING COUNT(DISTINCT subject_id) >= 10`. Groups under 10 never leave the database.
3. **Grid fill.** The service builds the full grid of expected keys (every faculty × week, every department × weekday). Any key missing from the SQL result becomes `{"suppressed": true}`. A true zero is also shown as suppressed. **A suppressed cell is never 0.**
4. **In code for decrypted metrics.** Mood and stress means are computed in Python (they are encrypted). The same `n >= 10` check runs on the in-memory accumulator before anything is serialised.
5. **Complementary suppression, in plain words.** If a total is shown and only one cell in that row or column is hidden, anyone can subtract the visible cells from the total to work out the hidden one. Example: Law has 9 students and is hidden, Engineering has 40, and the institution-wide total says 49, so Law = 49 − 40 = 9. The rule: in any line that has a published total (or an institution-wide mean weighted by n), if exactly one cell is suppressed, also suppress the next-smallest visible cell in that line. Repeat over rows and columns until no line has exactly one suppressed cell. `apply_complementary(grid, lines)` implements this and is unit-tested.

### API contract

All endpoints:
- live under `/api/v1/analytics/`;
- use `permission_classes = [IsAuthenticated, IsExecutive]` (EXECUTIVE + SYSTEM_ADMIN, per `auth-patterns`);
- are GET only;
- write `audit.record(actor, "analytics.view", target="analytics:<endpoint>", purpose="exec_dashboard")`.

Every cell is either `{"value": ..., "n": int}` style data or `{"suppressed": true}`. Errors use the shared envelope.

**GET `/api/v1/analytics/overview`**. Headline tiles. Request: no body.
```json
{"generated_at": "2026-12-06T10:00:00Z", "suppression_threshold": 10,
 "students_logging_mood_this_week": {"value": 143},
 "open_cases": {"value": 37},
 "median_hours_to_first_response_30d": {"value": 5.5},
 "cases_opened_30d": {"value": 96}}
```

**GET `/api/v1/analytics/wellbeing-trends?weeks=8`**. `weeks` must be an integer from 1 to 26; the default is 8.
```json
{"weeks": ["2026-10-12", "2026-10-19"], "faculties": ["Engineering", "Law"],
 "scale": {"mood": "1-5", "stress": "1-5"}, "suppression_threshold": 10,
 "cells": [
   {"week": "2026-10-12", "faculty": "Engineering", "mood_mean": 3.4, "stress_mean": 3.1, "n": 41},
   {"week": "2026-10-12", "faculty": "Law", "suppressed": true}],
 "cached_at": "2026-12-06T10:00:00Z"}
```

**GET `/api/v1/analytics/utilisation?weeks=8`**
```json
{"cases_per_department_week": [
   {"department": "wellness", "week": "2026-11-30", "cases": 23, "n": 21},
   {"department": "visa", "week": "2026-11-30", "suppressed": true}],
 "backlog_by_status": [
   {"department": "wellness", "status": "NEW", "cases": 12, "n": 12},
   {"department": "housing", "status": "WAITING", "suppressed": true}],
 "ttfr_heatmap": [
   {"department": "wellness", "weekday": 1, "median_hours": 4.2, "n": 18},
   {"department": "finance", "weekday": 6, "suppressed": true}]}
```

How the heatmap is computed:
- TTFR = `first_response_at − created_at`, for cases where `first_response_at IS NOT NULL` in the window.
- Weekday is ISO (1 = Monday), from `ExtractIsoWeekDay("created_at", tzinfo=Europe/London)`.
- The median comes from a small custom aggregate: `PercentileCont(Aggregate)` with template `percentile_cont(0.5) WITHIN GROUP (ORDER BY %(expressions)s)` over `Extract(epoch)`.
- The cell is kept only with `HAVING COUNT(DISTINCT subject_id) >= 10`.

**GET `/api/v1/analytics/compliance?days=30`** (P1). **Counts only**, with no actor IDs and no targets.
```json
{"window_days": 30,
 "audit_events_by_action": [{"action": "case.view", "count": 412}, {"action": "access.denied", "count": 9}],
 "consent_rate": {"consented": 38, "drafted": 51, "rate": 0.745},
 "data_subject_requests": {"export": 3, "erase": 1},
 "crisis_escalations": 4, "suppressed_rag_answers": 7,
 "counters": {"crisis_hits": 6, "suppressed_answers": 7, "consents_granted": 38}}
```

How each figure is defined:
- `consent_rate`: consented = `ConcernSummary` rows created in the window with `consented_at` not null; drafted = all `ConcernSummary` rows created in the window.
- `data_subject_requests`: `audit.Event` counts for `me.export` and `me.erase`.
- `crisis_escalations`: `safety.Escalation` count.

These are institution-wide totals, never broken down by faculty or department, so they identify no group.

**Errors (all four endpoints)**

| Status | Code | When |
|---|---|---|
| 401 | `not_authenticated` | no or expired cookie |
| 403 | `wrong_portal` | role not EXECUTIVE/SYSTEM_ADMIN (audited `access.denied`) |
| 400 | `validation_error` | `weeks` outside 1–26, `days` outside 1–365, non-integer |
| 500 | `server_error` | unhandled. The envelope carries `request_id` and no values |

```json
{"error": {"code": "wrong_portal", "message": "This area is for executive users.", "details": {}, "request_id": "req_01JE..."}}
```

**Caching:** `cache.set(f"analytics:{endpoint}:{params}", suppressed_payload, 300)`. Only the final, already-suppressed payload is cached, never intermediate accumulators. The audit write happens on every request, including cache hits.

### Frontend

| Route / file | Kind | Purpose |
|---|---|---|
| `src/app/(exec)/exec/layout.tsx` | Server | `requireRole(["EXECUTIVE","SYSTEM_ADMIN"])` (from T-004) |
| `src/app/(exec)/exec/page.tsx` | Server | `Promise.all` over the 4 endpoints via `lib/api.server.ts`, `cache: "no-store"`. Renders sections |
| `src/app/(exec)/exec/loading.tsx` | Server | skeleton cards and chart placeholders |
| `src/app/(exec)/exec/error.tsx` | Client | "Analytics couldn't load right now" + Retry (`reset()`) |
| `src/components/exec/AnonymisedNote.tsx` | Server | "Anonymised. Groups under 10 hidden." with an info icon and text |
| `src/components/exec/TrendsChart.tsx` | Client (`next/dynamic`, `ssr:false`, skeleton) | Recharts `LineChart`. Suppressed points are `null` with `connectNulls={false}`, so a gap shows and never a 0 |
| `src/components/exec/UtilisationChart.tsx` | Client (dynamic) | Recharts `BarChart`. Suppressed bars omitted, with a "<10" label under the axis tick |
| `src/components/exec/TtfrHeatmap.tsx` | Server | an HTML `<table>` heatmap. Cell background is a `--chart-1..5` scale, and the value is always printed as text, so it is its own table alternative |
| `src/components/exec/ChartTable.tsx` | Server | `<details><summary>Show as table</summary>` with a `<table>`, `<th scope>` |
| `src/components/exec/SuppressedCell.tsx` | Server | `<span aria-hidden="true" class="text-muted-foreground">&lt;10</span><span class="sr-only">fewer than 10, hidden</span>` |
| `src/components/exec/CompliancePanel.tsx` | Server | stat tiles (P1; deleted if EXEC-3 is cut) |

- Charts use only the tokens `--chart-1..5` (colour-blind-safe set from `css-standards`). Line series also differ by dash pattern, so colour isn't the only signal.
- Recharts is loaded only through `next/dynamic` so it never lands in the student bundle (`performance` skill).
- **Empty state:** "No data for this period yet." when `cells` is empty.
- **All-suppressed state:** "All groups are under 10 this period, so nothing can be shown."

### AI / RAG

Not applicable. The dashboard uses deterministic SQL and Python aggregates. No Gemini call is made, and no data from here is ever sent to a model.

### Sequence

```mermaid
sequenceDiagram
  participant D as Director (browser)
  participant N as Next.js /exec (RSC)
  participant A as DRF analytics view
  participant C as Django cache
  participant DB as Postgres
  participant K as core.crypto
  D->>N: GET /exec
  N->>A: GET /api/v1/analytics/wellbeing-trends?weeks=8 (cookie)
  A->>A: IsExecutive check (else 403 + access.denied)
  A->>DB: audit.record(analytics.view)
  A->>C: get analytics:trends:8
  alt cache hit
    C-->>A: suppressed payload
  else miss
    loop each faculty, each student
      A->>DB: MoodLog rows in window (select_related user)
      A->>K: decrypt_for(user, mood_enc / stress_enc, aad)
      K-->>A: plaintext (in-process only)
      A->>A: add to (faculty, week) sum, count, distinct users; drop plaintext
    end
    A->>A: means; n<10 -> suppressed; complementary suppression
    A->>C: set payload, 300 s
  end
  A-->>N: JSON (aggregates only)
  N-->>D: charts + tables, "<10" cells
```

## 7. Implementation steps

1. [ ] Create the app: `backend/analytics/apps.py`, `backend/analytics/__init__.py`, and register it in `backend/config/settings/base.py`.
2. [ ] `backend/analytics/models.py`: `Counter` + `CounterName` TextChoices; migration `backend/analytics/migrations/0001_initial.py` (reversible).
3. [ ] `backend/analytics/counters.py`: `incr(name: CounterName) -> None`. Add one call each in `backend/safety/views.py` (crisis branch → `crisis_hits`), `backend/rag/services.py` or the Stage 2 validator (→ `suppressed_answers`) and `backend/consent/services.py` grant (→ `consents_granted`).
4. [ ] `backend/analytics/suppression.py`: `MIN_GROUP`, `fill_grid(keys, rows)`, `apply_complementary(grid, lines)`, `suppressed()` → `{"suppressed": True}`.
5. [ ] `backend/analytics/aggregates.py`: `PercentileCont` aggregate, then `utilisation(weeks)`, `backlog()`, `ttfr_heatmap(days)` and `compliance(days)`. Each SQL query uses `.filter(n__gte=MIN_GROUP)` (HAVING).
6. [ ] `backend/analytics/wellbeing.py`: `weekly_trends(weeks)`. This is the decrypt loop, with the `ponytail:` comment from section 12. Unwrap each DEK once per user, `del` plaintext after accumulating, and log only `{"faculties": k, "rows": n, "decrypt_errors": e, "duration_ms": t}`.
7. [ ] `backend/analytics/serializers.py`: query-param serializers (`weeks` 1–26, `days` 1–365). Response serializers with explicit fields, where a cell is a `oneOf` (value cell | `{"suppressed": true}`), for `@extend_schema`.
8. [ ] `backend/analytics/views.py`: four `APIView`s with `[IsAuthenticated, IsExecutive]`, `audit.record("analytics.view")`, a 5-minute cache, and `@extend_schema` with examples. Add `backend/analytics/urls.py` and include it from `backend/config/urls.py`.
9. [ ] Seed step `backend/seed/steps/22_analytics_cohorts.py`, registered in the step registry:
   - 6 faculties (Engineering, Science, Medicine & Health, Business, Arts & Humanities, Law). Law has exactly 9 students; Engineering includes Priya.
   - 8 weeks of `MoodLog` encrypted through `encrypt_for`.
   - About 400 historic cases over the student-facing departments, with `first_response_at` spread over weekdays, enough that wellness, pat and finance cells pass n ≥ 10.
10. [ ] Frontend:
    - `frontend/src/app/(exec)/exec/{layout,page,loading,error}.tsx`;
    - `frontend/src/components/exec/{AnonymisedNote,TrendsChart,UtilisationChart,TtfrHeatmap,ChartTable,SuppressedCell,CompliancePanel}.tsx`;
    - types in `frontend/src/lib/types/analytics.ts`.
11. [ ] MSW handlers in `frontend/src/test/msw/handlers.ts` for the four endpoints, including a suppressed cell and a 403 envelope.
12. [ ] Tests (section 9), then update the T-022 rows in `docs/api.md` with full entries.

## 8. Acceptance criteria

1. **AC1:** With seed data, `GET /api/v1/analytics/wellbeing-trends?weeks=8` as the Director returns every Law cell as `{"suppressed": true}` and every Engineering cell with `n >= 10`.
2. **AC2:** No analytics response anywhere contains a key from the PII deny-list or a UUID value (schema-walk test passes).
3. **AC3:** STUDENT, STAFF, PAT and DEPT_ADMIN get 403 `wrong_portal` on all four endpoints, and an `access.denied` audit row is written. EXECUTIVE and SYSTEM_ADMIN get 200.
4. **AC4:** Every successful request writes one `analytics.view` audit event, cache hits included.
5. **AC5:** Every utilisation query that touches cases contains `HAVING COUNT(DISTINCT ...) >= 10`, asserted on `CaptureQueriesContext` SQL.
6. **AC6:** Complementary suppression: a fixture with exactly one suppressed cell in a totalled line comes back with two suppressed cells.
7. **AC7:** The TTFR heatmap median for a hand-built fixture of 10 cases matches the expected value to 0.1 h.
8. **AC8:** `/exec` renders line chart, bar chart and heatmap, each with a "Show as table" alternative. Suppressed cells show "<10" and have the accessible text "fewer than 10, hidden". No suppressed cell renders 0.
9. **AC9:** Counters increment on a crisis hit, a suppressed RAG answer and a consent grant, with no content stored.
10. **AC10:** The decrypt loop emits no log record containing a mood/stress value (caplog test).

## 9. Test plan

**Unit** (`backend/analytics/tests/test_suppression.py`, `@pytest.mark.safety`)
- `test_faculty_with_9_students_is_suppressed`
- `test_faculty_with_10_students_is_shown`
- `test_suppressed_cell_is_never_zero`: an empty group comes back as `{"suppressed": True}`
- `test_complementary_suppression_hides_second_cell`: Law 9 / Engineering 40 / total 49 → both hidden
- `test_complementary_suppression_iterates_rows_and_columns`
- `test_counter_incr_is_atomic_and_contentless`: `incr` has no payload parameter (signature check) and two increments give count 2

**Integration (API)** (`backend/analytics/tests/test_api.py`)
- `test_trends_returns_aggregates_for_executive`
- `test_trends_weeks_out_of_range_400`
- `test_role_matrix_analytics` (`@pytest.mark.safety`), parametrised over STUDENT/STAFF/PAT/DEPT_ADMIN → 403 and EXECUTIVE/SYSTEM_ADMIN → 200
- `test_no_pii_keys_in_any_analytics_response` (`@pytest.mark.safety`). Recursively walks the JSON of all 4 endpoints and fails on:
  - keys `id, user_id, subject_id, actor_id, email, name, first_name, last_name, display_name, student_id, text, content, summary, mood, stress`;
  - any value matching the UUID regex.
- `test_analytics_view_is_audited_even_on_cache_hit`
- `test_utilisation_sql_has_having_distinct` (captured SQL)
- `test_ttfr_heatmap_median_from_first_response_at`: 10 distinct students, known deltas, expected median
- `test_ttfr_excludes_cases_without_first_response`
- `test_compliance_counts_only`: response keys are a fixed whitelist
- `test_decrypt_loop_never_logs_values` (`@pytest.mark.safety`): runs `weekly_trends` under `caplog` at DEBUG with sentinel mood values and asserts that no record's message or `extra` contains them
- `test_decrypt_error_skips_row_and_counts`
- `test_query_count_bounded` (`django_assert_max_num_queries`)

**Component** (Vitest, `frontend/src/components/exec/__tests__/`)
- `it("renders <10 and announces 'fewer than 10, hidden' for a suppressed cell")`
- `it("never renders 0 for a suppressed cell")`
- `it("every chart section has a Show as table alternative")`
- `it("shows the empty state when there are no cells")`
- `it("shows the anonymised note")`
- Safety copy in `frontend/src/test/safety/exec-suppression.test.tsx`: `describe("safety: exec suppression")` repeats the first two against the full page with MSW.

**E2E** (T-025 owns Playwright). The J4 smoke spec `e2e/j4-exec.spec.ts` checks that "<10" is visible for Law.

## 10. Verification / demo steps

1. Backend tests: `pytest -q analytics` and `pytest -q -m safety`. Exact form in `backend-build-test-verify`.
2. Frontend tests: `npm run test -- exec`. Exact form in `frontend-build-test-verify`.
3. `python manage.py seed_demo --reset-demo`, then log in as **the Director (EXECUTIVE)** via the role switcher → `/exec`.
4. Check:
   - the "Anonymised. Groups under 10 hidden." note;
   - the Law line is missing, and its table rows read "<10";
   - Engineering shows values with `n`;
   - the heatmap shows text values per cell.
5. Open "Show as table" with keyboard only (Tab, Enter). With a screen reader, a Law cell reads "fewer than 10, hidden".
6. Switch to **Priya** and open `/api/v1/analytics/overview` in the browser: 403 envelope. Then as **the platform admin**, `/admin/audit?action=access.denied` (T-023) lists it.
7. **What to show judges (J4, minute 4):** the trends chart, then point at Law ("9 students, so hidden, and we also hide one neighbour so it can't be worked out by subtraction"), then the TTFR heatmap's slow Friday cells for Finance, then the compliance counts ("counts only, no names").

## 11. Safety, privacy & GDPR notes

- **Consent:** analytics uses no consented content. Summaries contribute only `created_at`/`consented_at` counts.
- **Audit events:** `analytics.view` on every request, and `access.denied` on wrong role (from the permission class).
- **Encryption:** mood/stress stay encrypted at rest. Decryption happens only in the `weekly_trends` process memory. Plaintext is never written to DB, cache, logs or response. Only the final suppressed means are cached.
- **Retention:** `Counter` rows hold no personal data and are kept indefinitely. On-request trends drop students whose data was erased (T-024), which is acceptable for anonymised aggregates.
- **Never log:** mood/stress values, faculty × week cell values below threshold, user IDs inside the decrypt loop, or the response payload. Log counts and `duration_ms` only.
- **No profiling (AI-5):** no per-student endpoint, no ranking of faculties by "risk", and no individual scores.
- **Ponytail-exempt:** the suppression threshold and its SQL HAVING, complementary suppression, the permission checks, the `analytics.view` audit, the no-logging rule in the decrypt loop, and query-param validation.

## 12. Ponytail guidance

- **Simplest acceptable demo implementation:** compute everything on request from live tables, with Django's locmem/default cache for 5 minutes, and one page with three charts and `<details>` tables.
- **Allowed shortcuts:**
  - On-request decryption:
    ```python
    # ponytail: on-request decryption, upgrade to a nightly anonymised aggregate table analytics.WeeklyWellbeing when >500 students
    ```
  - Per-process cache: `# ponytail: locmem cache per process, upgrade to Redis when >1 API instance`.
  - Fixed faculty list from distinct `User.faculty`: `# ponytail: faculties derived from users, upgrade to org.Faculty table if faculties get metadata`.
  - Heatmap as an HTML table instead of a chart library heatmap (this is also more accessible).
  - EXEC-3 panel can be cut entirely (cut-line item 6). The counters and `incr()` calls stay, because NFR-12 also wants them in logs.
- **Not allowed:** cutting or weakening the crisis screening/banner, consent gates, audit logging, field encryption, permission checks, the `is_approved` filter or input validation. Also not allowed for this task:
  - lowering `MIN_GROUP` below 10;
  - suppressing in Python where the metric is plaintext SQL;
  - returning 0 for a suppressed cell;
  - skipping complementary suppression;
  - caching unsuppressed intermediates;
  - any per-student endpoint, even "for debugging".

## 13. Skills to load / Agent to review

- **Skills to load:** `ponytail`, `wellbeing-safety`, `api-design`, `postgres-patterns`, `auth-patterns`, `security-review`, `performance-tuning`, `database-migrations`, `backend-build-test-verify`, `frontend-design`, `accessibility`, `nextjs-patterns`, `performance`, `css-standards`, `component-testing`, `frontend-build-test-verify`, `self-review-checklist`.
- **Agent to review:** `backend-code-reviewer`, `security-reviewer`, `safety-consent-auditor` (suppression and no-PII), `accessibility-auditor` (chart alternatives), `frontend-performance-auditor` (Recharts dynamic import).

## 14. Risks / open questions / decisions needed

- Risk: the decrypt loop is slow on a large seed. Mitigation: 200 students × 56 days ≈ 11k decrypts, well under 1 s. Cache for 5 minutes and measure `duration_ms` before the demo.
- Risk: the seed doesn't reach n ≥ 10 in most department cells, so the dashboard looks empty. Mitigation: the seed step targets ≥ 12 distinct students per wellness/pat/finance week, and the verification step 4 checks this visually.
- Risk: the counter call sites live in T-008/T-010/T-012 code. Mitigation: one line each, added here. If those tasks aren't merged yet, leave a `incr()` call stub test so the wiring is not forgotten.
- Open question: should SYSTEM_ADMIN see analytics? `docs/api.md` lists only `/overview` as EXECUTIVE/SYSTEM_ADMIN, while `IsExecutive` allows both. This README follows `IsExecutive` (both roles) for all four.
- Open question: on-request trends lose erased students' history, while PRD NFR-3 says "keeps anonymised aggregates". The `WeeklyWellbeing` upgrade fixes this. Raise it at T-027.
- Decision: [D-23](../../../decisions.md#d-23) EXECUTIVE role in the enum (PROPOSED, built against).
- Decision: [D-12](../../../decisions.md#d-12) fictional "Northbridge University" faculties only.

## 15. Definition of done

- [ ] All acceptance criteria met, with evidence recorded in the PR
- [ ] Tests in the test plan written and passing (build-test-verify commands run, output read)
- [ ] Review agent run: no high-severity findings open
- [ ] `self-review-checklist` run (incl. `ponytail-review` pass)
- [ ] Status updated here and on the board; `docs/session-notes.md` updated
- [ ] `/exec` renders on the deployed site with seed data (GATE-3), with Law shown as "<10"
- [ ] EXPLAIN ANALYZE for the utilisation and TTFR queries pasted in the PR
- [ ] `docs/api.md` T-022 rows replaced with full entries
- [ ] Every `ponytail:` comment added here is listed for T-027
