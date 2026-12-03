---
name: database-migrations
description: Use when creating or changing a Django model, writing or reviewing a migration, enabling pgvector, adding RLS policies, or mapping the PRD tables to Django models in the AI ACTION backend. Django migrations only; covers reversibility, schema vs data migrations and CI checks.
---

# Database migrations (Django + Postgres 16 + pgvector)

Django's migration framework is the **only** way the schema changes. There is no raw `psql` DDL outside a migration, and no other migration tool.

## Rules

1. **pgvector is enabled by migration**, first in the `rag` app:
   ```python
   from pgvector.django import VectorExtension
   class Migration(migrations.Migration):
       initial = True
       operations = [VectorExtension()]
   ```
   Every app that uses `VectorField` depends on it.
2. **Every migration is reversible.**
   - `RunPython` always has a `reverse_code`. Use `migrations.RunPython.noop` only when the forward step is purely additive and safe to leave.
   - `RunSQL` always has `reverse_sql`.
   - Test with `migrate <app> <previous>` and then forwards again.
3. **Schema and data migrations are separate files.** Seed and demo data is **not** a migration: it lives in the `seed_demo` management command (T-007). The only exceptions are reference data the code depends on (the 15 departments, [D-10](../../../../docs/decisions.md#d-10)), which go in a dedicated data migration.
4. **Never edit an applied migration** (anything merged to main or applied to a shared or deployed DB). Add a new one. Squash only with team agreement.
5. **CI runs** `python manage.py makemigrations --check --dry-run` and fails on missing migrations (see `ci-cd-pipeline`).
6. **RLS policies are migrations** using `RunSQL` with a reverse. They cover `cases`, `case_notes`, `concern_summaries` and `appointments` first ([D-18](../../../../docs/decisions.md#d-18)). The policies read `current_setting('app.user_id', true)` and `current_setting('app.role', true)`, which middleware sets per request with `SET LOCAL` inside the request transaction (`ATOMIC_REQUESTS=True`).
   ```sql
   ALTER TABLE cases_case ENABLE ROW LEVEL SECURITY;
   ALTER TABLE cases_case FORCE ROW LEVEL SECURITY;
   CREATE POLICY staff_department_scope ON cases_case USING (
     current_setting('app.role', true) = 'SYSTEM_ADMIN'
     OR department_id IN (SELECT department_id FROM accounts_staffassignment
                          WHERE user_id = current_setting('app.user_id', true)::uuid)
     OR subject_id = current_setting('app.user_id', true)::uuid);
   ```
   The app's DB role must **not** be the table owner or superuser, or RLS is bypassed. Migrations run as an owner role. DECISION NEEDED if the host only gives one role ([D-07](../../../../docs/decisions.md#d-07)).
7. **Encrypted fields** are `BinaryField` (ciphertext = nonce‖ct‖tag) with a `key_version` column. Never index or filter on them.
8. **Indexes go in `Meta.indexes`**, including the HNSW index (see `postgres-patterns`). Use `AddIndexConcurrently` (with `atomic = False`) for big tables after go-live. For the demo, a plain `AddIndex` is fine.

## PRD tables → Django models

| PRD table | App.Model | Notes |
|---|---|---|
| `users` | `accounts.User` (AbstractUser, email login) | `role` = TextChoices `STUDENT, STAFF, PAT, DEPT_ADMIN, SYSTEM_ADMIN, EXECUTIVE` ([D-23](../../../../docs/decisions.md#d-23)); `faculty`, `wrapped_dek` (BinaryField), `id` UUID |
| `departments`, `staff_assignments` | `org.Department`, `org.StaffAssignment` | `audience` STUDENT/STAFF; unique (user, department) |
| `rag_documents` | `rag.Document` | `title, official_url, version_tag, is_approved (default False), approved_by, approved_at, source_text` |
| `rag_chunks` | `rag.Chunk` | `document FK, chunk_index, content, embedding VectorField(dimensions=768)`; unique (document, chunk_index) |
| `mood_logs` | `hub.MoodLog` | `user, date, mood_enc, sleep_enc, stress_enc`; unique (user, date) |
| `quests`, `quest_progress`, `badges` | `hub.Quest`, `hub.QuestProgress`, `hub.Badge` | streak on `hub.Streak` (one row per user) |
| `events`, `event_registrations` | `community.Event`, `community.Registration` | `verified_code` hashed |
| `chat_sessions`, `chat_messages` | `chat.Session`, `chat.Message` | `content_enc`, `crisis_flag`, `expires_at` (+30 days) |
| `concern_summaries` | `chat.ConcernSummary` | `fields_enc`, `consent_status` (DRAFT/CONSENTED/WITHDRAWN), `consented_at`, `department` |
| `cases`, `case_notes`, `case_transfers` | `cases.Case`, `cases.Note`, `cases.Transfer` | `status, priority, assignee, sla_due, subject` |
| `appointments`, `slots` | `booking.Slot`, `booking.Appointment` | unique slot booking (`OneToOne`) |
| `learning_pathways`, `pathway_steps` | `pathways.Pathway`, `pathways.Step` | `cloned_from`, `cloned_count`, `is_published`, `discipline`; Step `resource_type` (7 choices), `order` |
| `pathway_assignments`, `pat_tutees` | `pathways.Assignment`, `pat.Tutee` | `pat.Tutee` is created in T-005 (scoping relation) |
| `consents` | `consent.Consent` | `scope, granted_to (dept or user), granted_at, withdrawn_at` |
| `audit_events` | `audit.Event` | append-only; `prev_hash, hmac`; DB trigger blocks UPDATE/DELETE |

The brief's exact SQL wasn't available ([D-02](../../../../docs/decisions.md#d-02)). Derive models from this table and the task READMEs.

## Checklist

- [ ] `makemigrations --check --dry-run` is clean after the change
- [ ] New migration applied and reversed locally (`migrate app <prev>`) without error
- [ ] Schema and data changes are in separate migrations; no demo seed in migrations
- [ ] No edit to an already-applied migration
- [ ] RLS / trigger SQL has `reverse_sql`
- [ ] Encrypted columns are `BinaryField` and not indexed
- [ ] Vector columns are `dimensions=768`, with the HNSW index declared
