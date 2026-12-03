---
name: api-design
description: Use when designing, adding or changing a DRF endpoint, serializer, URL route, error response or pagination in the AI ACTION backend. Covers /api/v1/ versioning, resource naming, the shared error envelope, cursor pagination, drf-spectacular schemas and the separate student/staff route namespaces.
---

# API design (DRF, AI ACTION)

The source of truth for endpoints is PRD §9.3, mounted under `/api/v1/` ([D-04](../../../../docs/decisions.md#d-04)). The frontend calls the API only through the Next.js proxy, so URLs are same-origin to the browser.

## Rules

1. **Versioning:** every route sits under `/api/v1/`. Breaking changes need a new version namespace. Never change a v1 response shape in place.
2. **Namespaces by audience.** Permission classes are set per namespace, then narrowed per view:
   - `/api/v1/auth/*`, `/api/v1/me*`: any authenticated user (login is public)
   - `/api/v1/chat/*`, `/api/v1/summaries/*`, `/api/v1/appointments`, `/api/v1/hub/*`: `IsStudent`
   - `/api/v1/staff/*` (cases, queues, transfers, PAT caseload): `IsStaffRole` plus department scoping
   - `/api/v1/pathways/*`, `/api/v1/library`: PAT/STAFF write, STUDENT read of assigned pathways only
   - `/api/v1/analytics/*`: `IsExecutive` or `IsSystemAdmin`, aggregates only
   - `/api/v1/admin/*`: `IsSystemAdmin`
   - `/api/v1/health`: public, no data
   The PRD paths `GET /api/cases` etc. map to `/api/v1/staff/cases`. Record any other renames in `docs/api.md`.
3. **Resource naming:** plural nouns, kebab-case, nested at most one level (`/chat/sessions/{id}/messages`). Actions that aren't CRUD are POST sub-resources: `/summaries/{id}/consent`, `/cases/{id}/transfer`, `/pathways/{id}/publish`, `/pathways/{id}/clone`.
4. **IDs:** use UUIDv4 primary keys on every model exposed by the API. No sequential IDs in URLs (enumeration risk).
5. **One error envelope** for every non-2xx, produced by the central exception handler (see `error-handling`):
   ```json
   {"error": {"code": "consent_required", "message": "Student has not consented to share this summary.",
              "details": {}, "request_id": "req_01HV..."}}
   ```
   `code` is snake_case and stable (the frontend switches on it). `message` is safe to show and never echoes student content. Standard codes:
   - 400 `validation_error`
   - 401 `not_authenticated`
   - 403 `permission_denied`, `consent_required`, `justification_required`, `wrong_portal`
   - 404 `not_found`: use 404, not 403, for objects outside the user's department, so existence doesn't leak
   - 409 `conflict` (e.g. slot already booked)
   - 429 `throttled`
   - 503 `ai_unavailable`
6. **Cursor pagination** (`CursorPagination`, `ordering="-created_at"`, `page_size=25`) for triage queues, caseloads, audit log and library. Response: `{"results": [...], "next": "...", "previous": null}`. Page-number pagination isn't allowed on growing lists.
7. **Serializers validate everything.** Explicit `fields = [...]`, never `__all__`. Read and write serializers are separate when the shapes differ. Encrypted fields are decrypted only in serializers for authorised viewers.
8. **Filtering:** whitelisted query params only (`?status=new&priority=high`), validated by a filter serializer or django-filter. Never pass raw params to `.filter(**request.GET)`.
9. **Schema:** annotate every view with `@extend_schema` (request, responses incl. the error envelope, examples). `GET /api/v1/schema/` serves OpenAPI, `/api/v1/docs/` serves Swagger UI in dev only.
10. **Streaming endpoint:** `POST /api/v1/chat/sessions/{id}/messages` returns SSE ([D-19](../../../../docs/decisions.md#d-19)). Document the event types in the schema description, because OpenAPI can't express SSE.
11. **Safe defaults:** `DEFAULT_PERMISSION_CLASSES = [IsAuthenticated]`. Every view also declares its own role permission. A view with no role permission is a review blocker.

## Good example

```python
class CaseViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated, IsStaffRole]
    serializer_class = CaseListSerializer
    pagination_class = QueueCursorPagination

    def get_queryset(self):
        return Case.objects.for_staff(self.request.user).select_related("department", "assignee")

    def retrieve(self, request, *args, **kwargs):
        case = self.get_object()  # 404 if outside the user's departments
        audit.record(actor=request.user, action="case.view", target=case, purpose="triage")
        return Response(CaseDetailSerializer(case, context={"request": request}).data)
```

## Checklist

- [ ] Path is under `/api/v1/` in the correct audience namespace
- [ ] Explicit role permission class on the view, in addition to `IsAuthenticated`
- [ ] Queryset scoped to the user (own data, or assigned departments)
- [ ] Explicit serializer fields; input validated; no `__all__`
- [ ] Errors use the envelope with a stable `code`; cross-department access returns 404
- [ ] Growing lists use cursor pagination
- [ ] `@extend_schema` with request/response examples; `docs/api.md` updated
- [ ] Staff reads of student data call `audit.record(...)`
- [ ] Tests: happy path, wrong role (403), other department (404), invalid input (400)
