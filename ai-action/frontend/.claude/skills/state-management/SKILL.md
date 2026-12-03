---
name: state-management
description: Use when deciding where AI ACTION frontend state lives - server data, chat session state, consent dialog state, or before adding any client store library. Server state via RSC/fetch; minimal client state; a store only with a recorded decision.
---

# State management

Decision: **no store library** ([D-24](../../../../docs/decisions.md#d-24)). Adding Zustand, Redux, Jotai, React Query etc. needs a concrete need and a new `decisions.md` entry first.

## Where state lives

| State | Home | Why |
|---|---|---|
| User, role, hub data, cases, caseload, analytics | Server Components fetching DRF (`no-store`) | the server is the source of truth; nothing to sync |
| After a mutation | `router.refresh()` (or `revalidatePath` in a Server Action) | re-render server data, no client cache to invalidate |
| Chat session (messages streamed this visit, current stage, crisis flag, pending input) | `useReducer` in `ChatProvider` (client) | short-lived, one page |
| Consent dialog (edited summary fields, checkbox, submitting) | local `useState` in `ConsentDialog` | never global |
| Journey builder draft (step order, unsaved edits) | `useReducer` in the builder page | one page; save via API |
| Filters/sort on staff tables | URL search params (`useSearchParams`) | shareable, back-button safe |
| Theme / reduced-motion | CSS media queries | no JS state |

## Rules

1. **Sensitive data never goes into persistent client storage.** No chat text, summaries, mood values or case data in `localStorage`, `sessionStorage`, IndexedDB or URL params. Chat history after reload is refetched from the API (encrypted at rest server-side).
2. The **crisis flag is sticky for the session view**: once a `crisis` event arrives, the reducer keeps the banner shown until the student navigates away. The client never sets `crisisFlag = false` on its own.
3. The client doesn't hold the role-based authorisation truth. It only uses `me.role` for rendering choices, and the API still enforces.
4. Don't copy server data into client state "for convenience". Pass it as props from Server Components.

## Checklist

- [ ] No new store library without a decision entry
- [ ] No sensitive data in browser storage or URLs
- [ ] Chat/consent/builder state is local to its component tree
- [ ] Mutations followed by `router.refresh()` instead of manual cache juggling
