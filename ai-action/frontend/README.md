# frontend/: Next.js 16 app (all portals)

## Quick start

```bash
npm ci                          # from frontend/ (Next.js 16.5, React 19.3)
cp .env.example .env.local
npm run dev                     # http://localhost:3000
npm run lint && npm run typecheck && npm test -- --run && npm run build
```

Checks: see the `frontend-build-test-verify` skill. `AGENTS.md` is written by `next dev` itself; keep it committed.

One Next.js 16 App Router app (TypeScript, Tailwind + shadcn/ui, hosted on Vercel) renders four portals from route groups: `(student)`, `(staff)`, `(pat)`, `(exec)`, `(admin)`, plus `(public)` for the landing and login pages.
- The browser talks only to this origin. `src/app/api/v1/[...path]/route.ts` proxies to DRF, so JWT cookies stay first-party ([D-08](../docs/decisions.md#d-08)).
- `src/proxy.ts` and layout role checks are **UX only**. DRF enforces access.
- Gemini is never called from here, and no secrets live here.

## Planned layout

See `frontend/.claude/skills/nextjs-patterns` for the full tree:
- `src/app/...`: route groups;
- `src/components/<area>/`: chat, hub, staff, pat, exec, admin, and `ui/` for shadcn;
- `src/lib/`: `api.server.ts`, `api.client.ts`, `auth.ts`, `sse.ts`;
- `src/env.ts`, `src/env.public.ts`;
- `src/test/`: `msw/` and `safety/`;
- `e2e/`: Playwright.

Key safety components:
- `CrisisBanner` and the "Get help now" panel: static, in every student layout;
- `ConsentDialog`;
- `LockedSummary`;
- the citation chips in `ChatWindow`.

## Tasks that touch this folder

| Task | What it adds here |
|---|---|
| [T-001](../docs/tasks/phase-1-foundations/T-001-scaffold/README.md) | Next 16 scaffold, Tailwind + shadcn, Vitest + RTL + MSW, lint/typecheck |
| [T-002](../docs/tasks/phase-1-foundations/T-002-deploy-skeleton/README.md) | Vercel project, API proxy route, env |
| [T-004](../docs/tasks/phase-1-foundations/T-004-auth-role-routing/README.md) | Login + demo role switcher, `proxy.ts`, `requireRole`, portal layouts |
| [T-008](../docs/tasks/phase-2-student-hub-chatbot/T-008-crisis-detector-banner/README.md) | `CrisisBanner`, "Get help now" panel |
| [T-009](../docs/tasks/phase-2-student-hub-chatbot/T-009-rag-corpus-ingestion/README.md) | `(admin)/admin/corpus` |
| [T-010](../docs/tasks/phase-2-student-hub-chatbot/T-010-rag-retrieval-citations/README.md) | Citation chips, suppressed-answer state |
| [T-011](../docs/tasks/phase-2-student-hub-chatbot/T-011-chat-orchestrator-stage1/README.md) | `ChatWindow`, SSE client, stage indicator, AI disclosure |
| [T-012](../docs/tasks/phase-2-student-hub-chatbot/T-012-stage3-consent-summary/README.md) | Department picker, `ConsentDialog`, withdraw |
| [T-013](../docs/tasks/phase-2-student-hub-chatbot/T-013-booking-case-creation/README.md) | Slot picker, booking confirmation |
| [T-014](../docs/tasks/phase-2-student-hub-chatbot/T-014-student-hub-gamification/README.md) | Hub page, `MoodPulseCard`, `StreakBadge`, `QuestList`, badges |
| [T-015](../docs/tasks/phase-2-student-hub-chatbot/T-015-content-library-ranking/README.md) | Content library, box-breathing timer, reframing tool |
| [T-016](../docs/tasks/phase-2-student-hub-chatbot/T-016-campus-widgets-events/README.md) | Events + travel widgets |
| [T-017](../docs/tasks/phase-3-staff-pat-exec/T-017-staff-triage-case-view/README.md) | Triage queue table, case view |
| [T-018](../docs/tasks/phase-3-staff-pat-exec/T-018-case-transfer-escalations/README.md) | Transfer dialog, escalation grid |
| [T-019](../docs/tasks/phase-3-staff-pat-exec/T-019-pat-caseload/README.md) | PAT caseload, `LockedSummary`, break-glass dialog |
| [T-020](../docs/tasks/phase-3-staff-pat-exec/T-020-journey-builder/README.md) | Journey builder, student pathway view |
| [T-021](../docs/tasks/phase-3-staff-pat-exec/T-021-shared-library-clone/README.md) | Library search + clone |
| [T-022](../docs/tasks/phase-3-staff-pat-exec/T-022-executive-analytics/README.md) | Exec charts + heatmap |
| [T-023](../docs/tasks/phase-3-staff-pat-exec/T-023-admin-audit-viewer/README.md) | Audit viewer, users/assignments |
| [T-024](../docs/tasks/phase-3-staff-pat-exec/T-024-gdpr-export-erasure/README.md) | Privacy notice, "My data" page |
| [T-025](../docs/tasks/phase-4-safety-deploy-demo/T-025-e2e-safety-consent-suite/README.md) | Playwright E2E, axe checks |
| [T-029](../docs/tasks/phase-3-staff-pat-exec/T-029-stretch-journal-safewalk-forms/README.md) | Journal, safe-walk, forms (stretch) |

## Skills to use here

Discovered automatically from `frontend/.claude/skills/`.

Project skills:
- `frontend-design`
- `accessibility`
- `nextjs-patterns`
- `component-testing`
- `performance`
- `css-standards`
- `frontend-build-test-verify`
- `seo-metadata`
- `env-config`
- `state-management`

Vendor (saizul, see `docs/tooling.md`): `nextjs-app-router-patterns`, `nextjs-env-config`, `react-accessibility-review`, `react-performance-review`, `react-testing`, `server-actions-security`. **Project skills win on conflict.**

Shared: `wellbeing-safety`, `ponytail`, `self-review-checklist`, `git-commit`, `create-pull-request`.

Review agents: `frontend-code-reviewer`, `accessibility-auditor`, `design-system-checker`, `frontend-performance-auditor`, `api-contract`, `safety-consent-auditor`.
