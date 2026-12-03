---
name: documentation
description: Use when adding or changing a DRF endpoint, viewset or service in AI ACTION and the API docs need updating, or when asked to document the backend. Covers drf-spectacular OpenAPI generation, viewset docstrings, the endpoint doc template and keeping docs/api.md in sync.
---

# Backend documentation

The API contract is **generated** from code (drf-spectacular). `docs/api.md` is the human index on top of it, and it must stay in sync in the same PR.

## Rules

1. Every viewset and APIView has a docstring:
   - first line: what it does
   - who may call it (role + scoping)
   - what it audits
   - what it never returns
2. `@extend_schema(summary=..., request=..., responses={200: ..., 403: ErrorEnvelope, ...}, examples=[OpenApiExample(...)])` on each action. Examples use **synthetic** data only (Priya, Dr Shah, demo departments), never real-looking PII.
3. Register `ErrorEnvelopeSerializer` once and reference it for every error response.
4. Generate the schema: `uv run python manage.py spectacular --file schema.yml --validate --fail-on-warn` (from `backend/`). Commit `schema.yml`; the `api-contract` agent diffs frontend calls against it.
5. SSE endpoints: document the event names and payloads in the `description`, because OpenAPI can't model them.
6. `docs/api.md` gets one row per endpoint, added or changed in the same PR, using the template below.
7. Safety-relevant behaviour (crisis branch, consent gate, suppression) is documented explicitly, because reviewers and judges read it.

## Endpoint doc template (`docs/api.md`)

```markdown
### POST /api/v1/summaries/{id}/consent
- **Who:** STUDENT (owner of the summary)
- **Does:** records consent to share this exact summary text with `department_id`; creates Consent row; audits `consent.grant`
- **Request:** `{"department_id": "uuid", "confirm": true}`
- **200:** `{"id": "uuid", "consent_status": "CONSENTED", "consented_at": "2026-12-05T10:12:00Z"}`
- **Errors:** 400 validation_error · 403 permission_denied (not owner) · 409 conflict (already consented)
- **Never returns:** transcript content
- **Task:** T-012
```

## Checklist

- [ ] Docstring on every new view (role, scope, audit, never-returns)
- [ ] `@extend_schema` with request/response/error examples (synthetic data)
- [ ] `schema.yml` regenerated and validated
- [ ] `docs/api.md` row added or updated
