---
name: nextjs-patterns
description: Use when creating or changing routes, layouts, route groups, the proxy route guard, data fetching, server/client component boundaries or chat streaming in the AI ACTION Next.js 16 App Router app.
---

# Next.js 16 patterns (AI ACTION)

The vendor skill `nextjs-app-router-patterns` (installed alongside) covers general App Router mechanics: caching, `use cache`, async params, and the boundary checker. This skill holds the project's structure and rules. If they conflict, this skill wins.

## Route structure

```
frontend/src/
  app/
    (public)/page.tsx, (public)/login/page.tsx   # landing + login with demo role switcher (AUTH-6)
    (student)/student/layout.tsx                  # requireRole(["STUDENT"])
    (student)/student/{page,chat,content,events,pathways,data}/...
    (staff)/staff/layout.tsx                      # requireRole(["STAFF","PAT","DEPT_ADMIN"])
    (staff)/staff/{cases,cases/[id],escalations}/...
    (pat)/staff/pat/{page,tutees/[id],journeys,journeys/[id],library}/...  # requireRole(["PAT"])
    (exec)/exec/layout.tsx                        # requireRole(["EXECUTIVE","SYSTEM_ADMIN"])
    (admin)/admin/{corpus,audit,users}/...        # requireRole(["SYSTEM_ADMIN"])
    api/v1/[...path]/route.ts                     # same-origin proxy to DRF (D-08)
  components/<area>/PascalCase.tsx                # chat/, hub/, staff/, pat/, exec/, admin/, ui/ (shadcn)
  lib/api.server.ts, lib/api.client.ts, lib/auth.ts (requireRole), lib/sse.ts
  env.ts, env.public.ts
  test/ (msw/, safety/)
  proxy.ts                                        # Next 16 route guard (was middleware.ts)
e2e/                                              # Playwright (T-025)
```

## Rules

1. **Server Components by default.** Add `"use client"` only for interactivity: chat composer/stream, consent dialog, mood pulse form, journey-builder drag and drop. Keep client components small, at the leaves.
2. **`proxy.ts` replaces `middleware.ts` in Next 16** ([D-06](../../../../docs/decisions.md#d-06); verify against the installed version in T-001).
   - It reads the `access` cookie, decodes (not verifies) the role claim, and redirects wrong-portal requests to the user's home.
   - Unauthenticated users go to `/login`.
   - **This is UX only.** Never put the authorisation decision only here.
3. **Server-side role check in each portal layout:** `requireRole()` calls `GET /api/v1/me` server-side with the cookie. On mismatch it calls `forbidden()` (or `notFound()`), on no session `redirect("/login")`. Data pages still rely on DRF returning 403/404.
4. **The API proxy** (`app/api/v1/[...path]/route.ts`) forwards method, body, cookies and `X-CSRFToken` to `API_INTERNAL_URL` (server-only env) and streams the response body through untouched (SSE). It adds `X-Request-ID` and strips hop-by-hop headers. It never adds auth on its own, never logs bodies, and never caches.
5. **Data fetching:** fetch in Server Components through `lib/api.server.ts` (`import "server-only"`), forwarding cookies. Personal data uses `cache: "no-store"`, never `use cache` and never ISR. Static content library metadata can use `revalidate: 300`.
6. **Mutations:** client components call the same-origin `/api/v1/*` through `lib/api.client.ts`, which sets `X-CSRFToken` and handles the error envelope by `code`. Server Actions are allowed only if they call DRF (no direct DB access); check with the vendor `server-actions-security` skill.
7. **Streaming the chat:** the client `fetch`es `POST /api/v1/chat/sessions/{id}/messages`, reads `response.body` with a `ReadableStream` reader, and parses SSE events (`meta`, `token`, `citations`, `crisis`, `done`). On `crisis` it renders `CrisisBanner` immediately and stops reading tokens. `loading.tsx` + `<Suspense>` handle page-level streaming.
8. **Errors:** each route group has `error.tsx` (friendly message + "Get help now" in student routes) and `not-found.tsx`. Map envelope codes: `wrong_portal` → redirect home, `consent_required` → locked state, `ai_unavailable` → fallback copy.
9. **No secrets client-side:** see `env-config`. Gemini is never called from Next.js.

## Checklist

- [ ] New page sits in the right route group; layout calls `requireRole`
- [ ] `"use client"` only where needed, at the leaves
- [ ] Personal data fetched with `no-store` via `api.server.ts`
- [ ] Mutations send CSRF header; errors handled by envelope `code`
- [ ] Proxy streams SSE untouched and adds no auth logic
- [ ] `error.tsx`/`loading.tsx` present for the route group
