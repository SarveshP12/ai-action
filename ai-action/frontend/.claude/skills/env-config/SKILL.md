---
name: env-config
description: Use when adding, reading or changing environment variables in the AI ACTION frontend, or editing .env.example. Allowlist for NEXT_PUBLIC_*, typed validation with zod, and the rule that Gemini and encryption keys never reach Next.js at all.
---

# Environment config (frontend)

The vendor skill `nextjs-env-config` has an audit script that prints names, never values. Run it before deploys. This skill is the project allowlist.

## Allowlist

| Variable | Exposure | Purpose |
|---|---|---|
| `API_INTERNAL_URL` | **server only** | DRF base URL for the `/api/v1/*` proxy and server fetches |
| `NEXT_PUBLIC_APP_NAME` | public | display name of the fictional institution ([D-12](../../../../docs/decisions.md#d-12)) |
| `NEXT_PUBLIC_DEMO_MODE` | public | shows the demo role switcher on `/login` (AUTH-6); `false` hides it |
| `NEXT_PUBLIC_CAMPUS_SECURITY_TEL` | public | campus security number for the static crisis banner ([D-26](../../../../docs/decisions.md#d-26)) |

The browser talks to the same origin only ([D-08](../../../../docs/decisions.md#d-08)), so **no API URL needs to be public**. Anything not in this table needs a `decisions.md` entry before it is added.

## Never in the frontend

- `GEMINI_API_KEY`: Gemini is called only by DRF. It isn't present in Vercel env at all.
- `FIELD_ENCRYPTION_MASTER_KEY`, `AUDIT_HMAC_KEY`, `JWT_SIGNING_KEY`, `DATABASE_URL`, `DEMO_PASSWORD`.
- Any `NEXT_PUBLIC_*` name containing `KEY`, `SECRET`, `TOKEN`, `PASSWORD`, `PRIVATE`.

## Typed validation (`src/env.ts`)

```ts
import "server-only";
import { z } from "zod";
const server = z.object({ API_INTERNAL_URL: z.string().url() });
export const env = server.parse({ API_INTERNAL_URL: process.env.API_INTERNAL_URL });
```

`src/env.public.ts` validates the `NEXT_PUBLIC_*` values, read literally (`process.env.NEXT_PUBLIC_APP_NAME`), since dynamic access isn't inlined. The build fails fast on a missing or invalid variable.

## `.env.example`

`ai-action/frontend/.env.example` lists every variable above with an empty or dummy value and a one-line comment. Update it in the same commit as any env change. Real `.env*` files are gitignored.

## Checklist

- [ ] New variable is on the allowlist (or a decision is recorded)
- [ ] No secret-like `NEXT_PUBLIC_*`; vendor env audit is clean
- [ ] Server-only values read via `src/env.ts` (`server-only` import)
- [ ] `.env.example` updated; no real values committed
