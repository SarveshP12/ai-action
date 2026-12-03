---
name: postgres-patterns
description: Use when writing or reviewing Django ORM queries, querysets, managers, indexes or pgvector similarity search in the AI ACTION backend. Covers N+1 avoidance, the HNSW cosine index, the mandatory is_approved filter, tenant-scoped managers, connection pooling and EXPLAIN ANALYZE before shipping hot queries.
---

# Postgres patterns (Django ORM + pgvector)

## Rules

1. **No N+1.** List endpoints use `select_related` for FKs and `prefetch_related` for reverse/M2M. Triage queue: `.select_related("department", "assignee", "subject")`. Test with `django_assert_max_num_queries` (pytest-django) on every list view.
2. **Tenant-scoped default managers.** Models holding case or student data get a manager whose methods *require* a user:
   ```python
   class CaseQuerySet(models.QuerySet):
       def for_staff(self, user):
           if user.role == Role.SYSTEM_ADMIN:
               return self
           return self.filter(department_id__in=user.assignments.values("department_id"))
       def for_student(self, user):
           return self.filter(subject=user)
   class Case(models.Model):
       objects = CaseQuerySet.as_manager()
   ```
   Views must call `for_staff`/`for_student`. A raw `Case.objects.all()` in a view is a review blocker. RLS ([D-18](../../../../docs/decisions.md#d-18)) is the backstop, not a replacement.
3. **pgvector retrieval: `is_approved=True` is mandatory**, in the SQL, not filtered afterwards in Python:
   ```python
   from pgvector.django import CosineDistance
   def search_chunks(query_vec, k=5, min_score=0.70):
       qs = (Chunk.objects
             .filter(document__is_approved=True)
             .annotate(distance=CosineDistance("embedding", query_vec))
             .order_by("distance")
             .select_related("document")[:k])
       return [c for c in qs if 1 - c.distance >= min_score]
   ```
   `min_score` is a setting (`RAG_MIN_SCORE`), tuned against the EVAL-2 set. The only way to search is through `rag.services.search_chunks`. Don't write ad-hoc vector queries anywhere else.
4. **HNSW index** on `Chunk.embedding` with cosine ops:
   ```python
   class Meta:
       indexes = [HnswIndex(name="chunk_embedding_hnsw", fields=["embedding"],
                            m=16, ef_construction=64, opclasses=["vector_cosine_ops"])]
   ```
   Filtering on `is_approved` with HNSW can return fewer than k rows when most rows are unapproved. With a small corpus this is fine. If recall drops, raise `hnsw.ef_search` (`SET LOCAL hnsw.ef_search = 100`) and record it in `decisions.md`.
5. **Connection pooling:** set `CONN_MAX_AGE=60` and `CONN_HEALTH_CHECKS=True`. On Neon, use the **pooled** connection string for the app and the direct one for migrations. With PgBouncer transaction pooling, `SET` (session) leaks between clients, so RLS context must use `SET LOCAL` inside the request transaction (`ATOMIC_REQUESTS=True`).
6. **Aggregates for analytics** use `values().annotate()` with `HAVING count >= 10` (small-group suppression, EXEC-1) done **in SQL**. Never fetch rows and count in Python, and never return a group under 10.
7. **Encrypted fields can't be filtered or sorted.** Design queries on plaintext metadata (dates, status, department). Mood trends for exec analytics are computed by a job that decrypts per user and writes an anonymised aggregate table: `ponytail:` compute on request for the demo, with suppression applied.
8. **Transactions:** booking (slot claim + appointment + case + consent) runs in one `transaction.atomic()` with `select_for_update()` on the slot.
9. **EXPLAIN ANALYZE before shipping a new hot query** (triage queue, caseload, RAG search, analytics). Paste the plan in the PR. Look for Seq Scans on big tables, and in the RAG query check that the HNSW index is used.

## Checklist

- [ ] List views use `select_related`/`prefetch_related`; a query-count test exists
- [ ] Every case/student query goes through a scoped manager method
- [ ] RAG search filters `document__is_approved=True` in SQL, with `min_score` applied
- [ ] HNSW index (`vector_cosine_ops`) is present for the embedding field
- [ ] Analytics groups under 10 are suppressed in SQL
- [ ] Multi-write flows are wrapped in `transaction.atomic()`
- [ ] EXPLAIN ANALYZE output attached for new hot queries
