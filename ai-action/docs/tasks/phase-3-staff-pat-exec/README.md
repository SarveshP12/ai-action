# Phase 3: Staff case management, PAT dashboard, pathways, exec analytics

**Dates:** 5–6 Dec 2026 · **Gate:** GATE-3, end of 6 Dec, overall feature freeze (PRD §11)

## Goal

Build the staff half of the platform on the same backend:
- a unified triage queue and case view across all 15 departments, with deep flows for Wellness, PAT, Finance & Hardship and Staff Wellbeing & EAP;
- inter-department transfer with re-consent;
- a PAT caseload with locked summaries and break-glass;
- the learning-journey builder (7 resource types) with a shared library and clone;
- anonymised executive analytics;
- the admin audit viewer;
- GDPR export and erasure.

## Demo outcome at the end of the phase

Using the role switcher:
- **Staff (Tom):** the Wellness triage queue shows Priya's consented case. He sets priority, adds a note, and transfers part of the case to Finance & Hardship with a reason (J2). Finance sees it locked until Priya re-consents.
- **PAT (Dr Shah):**
  - The caseload has Active/Archived tabs. Priya's booking and approved summary are visible; another tutee shows "locked" until justification (J5).
  - Builds "A Computer Scientist's Journey to Medical Image Analysis" with 7 steps, assigns it, and publishes it. A colleague clones it and `cloned_count` increments (J3).
- **Executive:** mood/stress trends by week and faculty, with groups under 10 suppressed; demand by department; backlog; time-to-first-response heatmap (J4).
- **Admin:** the audit viewer lists every attempt and shows "chain verified ✓".

## Tasks

| ID | Title | Priority | Est | Owner | Status |
|---|---|---|---|---|---|
| [T-017](T-017-staff-triage-case-view/README.md) | Staff triage queue + case view | P0 | 1d | unassigned | todo |
| [T-018](T-018-case-transfer-escalations/README.md) | Transfer + re-consent; escalation grid | P0 | 0.75d | unassigned | todo |
| [T-019](T-019-pat-caseload/README.md) | PAT caseload, locked summary, break-glass | P0 | 0.75d | unassigned | todo |
| [T-020](T-020-journey-builder/README.md) | Journey builder + assignment | P0 | 1d | unassigned | todo |
| [T-021](T-021-shared-library-clone/README.md) | Shared library: publish, search, clone | P0 | 0.5d | unassigned | todo |
| [T-022](T-022-executive-analytics/README.md) | Executive anonymised analytics | P0 | 0.75d | unassigned | todo |
| [T-023](T-023-admin-audit-viewer/README.md) | Admin audit viewer + user/dept management | P0 | 0.5d | unassigned | todo |
| [T-024](T-024-gdpr-export-erasure/README.md) | GDPR notice, export, erasure, retention | P0 | 0.5d | unassigned | todo |
| [T-029](T-029-stretch-journal-safewalk-forms/README.md) | Stretch: journal, safe-walk, dept forms | P2 | 0.5d | unassigned | todo |

## Order

```mermaid
flowchart LR
  T013[T-013 booking] --> T017[T-017 triage]
  T013 --> T019[T-019 PAT caseload]
  T017 --> T018[T-018 transfer]
  T017 --> T022[T-022 exec]
  T007[T-007 seed] --> T020[T-020 builder]
  T020 --> T021[T-021 library]
  T006[T-006 audit] --> T023[T-023 audit viewer]
  T011[T-011 chat] --> T024[T-024 GDPR]
  T017 --> T029[T-029 stretch]
```

**Lanes:**
- **Cases:** T-017 → T-018.
- **PAT:** T-019, and T-020 → T-021. The builder can start on 5 Dec since it only needs seed data.
- **Platform:** T-022, T-023, T-024.

## Exit criteria

- [ ] All 15 department queues exist; the 4 deep-flow departments have demo-quality data (T-017)
- [ ] Every case view writes an audit event; transfer requires a reason and re-consent (T-017/T-018)
- [ ] PAT summary locked without consent; break-glass needs justification and is audited (T-019)
- [ ] Pathway with 7 resource types saved, reordered (drag + buttons), published, cloned; `cloned_count` increments (T-020/T-021)
- [ ] Exec endpoints return aggregates only, with groups < 10 suppressed in SQL (T-022)
- [ ] Audit viewer shows chain verification status (T-023)
- [ ] Export returns the student's data as JSON; erasure crypto-shreds and keeps anonymised aggregates (T-024)
- [ ] All four dashboards render with seed data on the deployed site (GATE-3)

## Risks

| Risk | Mitigation |
|---|---|
| 15 departments is a lot of UI | One generic queue component, parameterised by department; deep flows only for 4 (CASE-6) |
| Exec mood trends need decrypting many rows | Aggregate on request with suppression for the demo (`ponytail:`), precomputed table as the upgrade |
| Re-identification in small cohorts | Suppression in SQL, tested with a seeded cohort of 9 |
| Builder drag and drop accessibility | Up/Down buttons as the primary control, drag as an enhancement |
| Scope creep before freeze | Cut line in [`../README.md`](../README.md#cut-line) |

## Hand-off to phase 4

Phase 4 freezes features and turns to proof:
- the full flow set for E2E (J1–J5);
- the audit viewer for the isolation demo beat;
- every `ponytail:` shortcut, ready for the debt review;
- seed data that covers all four dashboards.
