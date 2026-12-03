---
name: auth-patterns
description: Use when implementing or changing login, JWT/cookie handling, roles, DRF permission classes, department scoping, consent checks or break-glass access in the AI ACTION backend. SimpleJWT with a role claim in httpOnly cookies; DRF permissions are the real gate.
---

# Auth patterns (SimpleJWT + DRF permissions)

## Roles

`STUDENT, STAFF, PAT, DEPT_ADMIN, SYSTEM_ADMIN` from the PRD enum, plus `EXECUTIVE` for the read-only exec view ([D-23](../../../../docs/decisions.md#d-23)).

| Role | Portal | API namespaces |
|---|---|---|
| STUDENT | `/student/*` | chat, summaries, appointments, hub, me |
| STAFF, PAT, DEPT_ADMIN | `/staff/*` (PAT also `/staff/pat/*`) | staff/*, pathways, library |
| EXECUTIVE | `/exec/*` | analytics (aggregates only) |
| SYSTEM_ADMIN | `/admin/*` | admin/*, audit |

## Rules

1. **Hashing:** set `PASSWORD_HASHERS` with `Argon2PasswordHasher` first (`argon2-cffi`). Use Django's password validators.
2. **Tokens:** SimpleJWT with `ACCESS_TOKEN_LIFETIME=10 min`, `REFRESH_TOKEN_LIFETIME=1 day`, `ROTATE_REFRESH_TOKENS=True`, `BLACKLIST_AFTER_ROTATION=True` (`token_blacklist` app). Signing key comes from env `JWT_SIGNING_KEY`, never `SECRET_KEY` reuse in prod.
3. **Claims:** a custom `TokenObtainPairSerializer.get_token` adds `role` and `dept_ids`. The claim is a **routing hint only**. Permission classes reload role and assignments from the DB (`request.user`), so a stale token can't keep revoked access longer than the access lifetime.
4. **Cookies, not localStorage:** login and refresh set `access` and `refresh` cookies with `HttpOnly; Secure; SameSite=Lax; Path=/`. The refresh cookie is `Path=/api/v1/auth/refresh`. A custom `JWTCookieAuthentication` reads the cookie. Logout blacklists the refresh token and clears both cookies.
5. **CSRF:** cookie auth means CSRF matters.
   - Enforce Django CSRF on unsafe methods (double-submit `csrftoken` cookie + `X-CSRFToken` header, set by the Next.js proxy/fetch wrapper).
   - `SameSite=Lax` is defence in depth, not the fix.
6. **DRF permission classes are the gate.** The Next.js `proxy.ts` and layout checks are UX only. Every view declares a role permission:
   ```python
   class HasRole(BasePermission):
       allowed: tuple[str, ...] = ()
       def has_permission(self, request, view):
           ok = request.user.is_authenticated and request.user.role in self.allowed
           if not ok and request.user.is_authenticated:
               audit.record(actor=request.user, action="access.denied", target=request.path,
                            purpose="wrong_portal")
           return ok
   class IsStudent(HasRole): allowed = ("STUDENT",)
   class IsStaffRole(HasRole): allowed = ("STAFF", "PAT", "DEPT_ADMIN")
   class IsExecutive(HasRole): allowed = ("EXECUTIVE", "SYSTEM_ADMIN")
   class IsSystemAdmin(HasRole): allowed = ("SYSTEM_ADMIN",)
   ```
   A student calling `/api/v1/staff/*` gets **403 `wrong_portal`**, and the attempt is audited (J5).
7. **Department scoping:** staff querysets filter by `StaffAssignment` (see `postgres-patterns`). Objects outside scope return **404**. DEPT_ADMIN manages assignments only in their own departments.
8. **Consent gate for student data:** staff may read a student's `ConcernSummary` only if a `Consent` row exists with `scope="summary"`, `granted_to` = the case department (or PAT user), and `withdrawn_at IS NULL`. Put this in one function, `consent.services.can_view_summary(staff, summary)`, used by every serializer or view that exposes it.
9. **Break-glass (AUTH-5):** without consent, `POST /api/v1/staff/students/{id}/break-glass` with `{"justification": "..."}` (min 20 chars, validated) grants read access for 15 minutes, writes an audit event with the justification as `purpose`, and flags the case. Without a justification the API returns 403 `justification_required`. Mood logs and journals are **never** viewable, even with break-glass.
10. **Throttling:** `ScopedRateThrottle` on login (`5/min` per IP + per email) and refresh. Lock out by email after 10 failures in 15 min (cache counter).
11. **Demo accounts (AUTH-6):** created by `seed_demo` with a shared demo password from env (`DEMO_PASSWORD`). The role switcher logs in through the normal endpoint, so there is no auth bypass endpoint, and the switcher is disabled when `DEMO_MODE=false`.

## Checklist

- [ ] Argon2 first in `PASSWORD_HASHERS`
- [ ] Access ≤ 15 min, refresh rotation + blacklist on
- [ ] Tokens only in httpOnly Secure cookies; nothing in JS-readable storage
- [ ] CSRF enforced on unsafe methods
- [ ] Every view has a role permission class; denied attempts audited
- [ ] Department scoping returns 404 out of scope
- [ ] Summary access goes through `can_view_summary`; break-glass needs justification + audit
- [ ] Login and chat throttled
- [ ] Tests: each role × each namespace matrix (allowed / 403), Finance→Wellness case 404, PAT locked summary
