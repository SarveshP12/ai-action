---
name: performance-tuning
description: Use when an AI ACTION backend endpoint is slow, when adding caching, streaming or background work, or when setting Gemini timeouts and latency budgets. Covers what may and may not be cached (never crisis checks), SSE streaming, embedding ingestion and the PRD latency targets.
---

# Performance tuning (DRF + Gemini)

Targets (PRD §7, NFR-10):
- API p95 < 500 ms, excluding LLM calls
- chatbot **first token < 3 s** on the deployed site
- Hub LCP < 2.5 s (frontend; see the `performance` skill)

## Latency budget for one chat turn

| Step | Budget |
|---|---|
| Auth + session load | 30 ms |
| **CrisisDetector** | **< 5 ms**: pure Python, precompiled regexes, no I/O |
| Query embedding (Stage 2 only) | 300 ms, timeout 2 s |
| pgvector top-5 (HNSW) | 50 ms |
| Gemini first token | ≤ 2 s, connect/read timeout 8 s total, 15 s for full stream |
| **Total to first token** | **< 3 s** |

## Rules

1. **Never cache crisis checks.** `CrisisDetector` runs on every message, every time. It is fast enough that caching would only add risk. Never cache any response that includes a crisis decision.
2. **What may be cached** (Django cache, Redis if available, locmem for the demo):
   - campus widgets (events, mock transit): 60 s
   - content library ranking inputs: 5 min
   - RAG retrieval results keyed by `sha256(normalised_query) + corpus_version`: 10 min
   - query embeddings: 1 h
   - analytics overview (already-suppressed aggregates): 5 min

   Bump `corpus_version` on approve/unapprove so retrieval never serves a now-unapproved chunk.
3. **Never cache per-student sensitive data** (summaries, mood, cases) in a shared cache, and never cache anything across users.
4. **Streaming:** the chat endpoint streams SSE ([D-19](../../../../docs/decisions.md#d-19)) under ASGI (uvicorn workers).
   - Send a `meta` event (stage, crisis flag) immediately, then `token` events from `client.models.generate_content_stream`, then `citations` and `done`.
   - Stage 2 citations validation needs the full JSON. Stream a "Checking official guidance…" status, then send the validated answer in one event. Correctness over a fast token.
5. **Gemini calls:**
   - one shared `genai.Client` per process, with explicit `http_options` timeout
   - retry only on 429/5xx with backoff (see `error-handling`)
   - circuit breaker opens after 3 failures in 60 s
   - `max_output_tokens` set per stage (Stage 1: 300, Stage 2: 600, summary: 500)
6. **Embedding ingestion** (ADM-1): batch chunks (≤ 100 per embed call). Synchronous in the upload request for the demo ([D-13](../../../../docs/decisions.md#d-13)) with a `ponytail:` comment. Move to Django-Q if a document takes > 5 s.
7. **DB:** see `postgres-patterns` (N+1, HNSW, pooling). Use `django-silk` or `connection.queries` in dev to count queries.
8. **Demo-day fallback cache:** pre-compute the Stage 2 answers for the scripted demo questions into a fixture (`ponytail:` demo cache). Serve one only if Gemini times out **and** the question matches exactly, still with the real `[S#]` validation.
9. **Measure before tuning:** log `duration_ms` per stage (no content) with the request ID, and check p95 in the logs before and after.

## Checklist

- [ ] No cache wraps CrisisDetector or crisis responses
- [ ] Cache keys include `corpus_version` for RAG; no cross-user caching of personal data
- [ ] Chat streams first bytes within budget; timeouts set on every Gemini call
- [ ] Ingestion batched; sync path marked `ponytail:`
- [ ] Before/after timings recorded in the PR
