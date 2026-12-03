---
name: error-handling
description: Use when writing exception handling, the DRF exception handler, Gemini retries, timeouts, circuit breakers or fallback behaviour in the AI ACTION backend, or when a failure path must still keep students safe. The crisis path never depends on an external call.
---

# Error handling and fallbacks

## 1. Central DRF exception handler

`REST_FRAMEWORK["EXCEPTION_HANDLER"] = "core.errors.envelope_exception_handler"` turns every error into the envelope from `api-design`:

```python
def envelope_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    request_id = getattr(context["request"], "request_id", None)
    if response is None:  # unhandled -> 500, never leak internals
        logger.exception("unhandled_error", extra={"request_id": request_id})
        return Response({"error": {"code": "server_error", "message": "Something went wrong.",
                                   "details": {}, "request_id": request_id}}, status=500)
    code = getattr(exc, "default_code", "error")
    details = response.data if isinstance(exc, ValidationError) else {}
    response.data = {"error": {"code": code, "message": _safe_message(exc), "details": details,
                               "request_id": request_id}}
    return response
```

- Domain exceptions subclass `APIException` with a stable `default_code` (`ConsentRequired` → 403 `consent_required`, `JustificationRequired`, `AIUnavailable` → 503).
- `details` for validation errors lists field names and messages, **never echoing the submitted value** (it may be a disclosure).
- A `RequestIDMiddleware` sets `request.request_id` and the `X-Request-ID` response header and adds it to every log line.

## 2. Gemini: retry, backoff, circuit breaker

- Retry only 429, 500, 503 and timeouts. Up to 2 retries, exponential backoff with jitter (0.5 s, 1.5 s). Never retry 400 (bad prompt) or safety blocks.
- **Circuit breaker:**
  - open after 3 consecutive failures in 60 s (state in the cache);
  - while open, skip Gemini immediately for 30 s;
  - then half-open with one trial call.
- Every Gemini call has an explicit timeout (see `performance-tuning`).

## 3. Fallbacks (PRD §7 Reliability, NFR-11)

| Failure | Behaviour |
|---|---|
| Gemini down, **Stage 1** | Safe template reply from a fixed list ("Thank you for telling me. That sounds really hard…"), plus the offer: guidance (Stage 2) or talk to a person (Stage 3). Event `fallback=stage1_template`. |
| Gemini down, **Stage 2** | "I can't check official guidance right now." + offer Stage 3. Never show an unvalidated answer. |
| Gemini down, **classifier** | Keyword fallback classifier; if no match, the student picks from the 8 departments. |
| Gemini down, **summary draft** | Empty structured form for the student to fill in; consent flow unchanged. |
| Embedding/RAG down | Same as Stage 2 down. |
| DB down | 503 envelope. The frontend still shows the static "Get help now" link and helplines. |

## 4. The crisis path has no external dependencies

- `CrisisDetector.screen(text)` is pure Python with an in-process rule set, and has **no network, DB read or cache dependency** before its decision.
- On CRISIS the view returns the crisis response **before** constructing any Gemini request. The escalation audit write happens after the response is decided. If that write fails, log `crisis_audit_failed` (no content) and **still return the crisis response**. Never turn a crisis into a 500.
- The crisis banner content (999, NHS 111, Samaritans 116 123, campus security) is static frontend UI, so it renders even if the API is unreachable.
- Never wrap the detector in a broad `try/except` that defaults to CLEAR. If the detector raises, treat the message as **CONCERN**: show the banner and skip the LLM.

## Checklist

- [ ] All errors leave via the envelope with `request_id`; no stack traces or input values in responses
- [ ] Gemini calls have timeout, bounded retry, circuit breaker
- [ ] Each Gemini-backed step has a tested fallback
- [ ] Detector failure fails safe (CONCERN, LLM skipped), tested
- [ ] Crisis response is independent of Gemini, cache and audit-write success, tested
