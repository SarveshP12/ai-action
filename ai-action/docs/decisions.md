# Decisions log

Each entry has a **Status**:
- `DECIDED`: settled and in force.
- `PROPOSED`: a default the team should confirm. Build against it until changed.
- `DECISION NEEDED`: a human must choose. Skills and tasks that depend on it say so.

When the PRD and the brief disagree, the PRD wins and the conflict is logged here. When you change a decision, edit its entry, add the date, and update every skill or task README that links to it.

| ID | Topic | Status |
|---|---|---|
| [D-01](#d-01) | Workspace location and git | DECIDED |
| [D-02](#d-02) | PRD source; brief unavailable; brief SQL missing | DECIDED |
| [D-03](#d-03) | Requirement ID scheme | DECIDED |
| [D-04](#d-04) | API prefix `/api/v1/` | DECIDED |
| [D-05](#d-05) | WCAG 2.2 AA (PRD) over 2.1 AA (setup prompt) | DECIDED |
| [D-06](#d-06) | Next.js 16 `proxy.ts` replaces "middleware" | DECIDED |
| [D-07](#d-07) | Hosting: Vercel + Render (API) + Neon (Postgres) | DECIDED |
| [D-08](#d-08) | Cookies across domains: proxy the API through Next.js | PROPOSED |
| [D-09](#d-09) | Styling: Tailwind + shadcn/ui | DECIDED |
| [D-10](#d-10) | The 15 department names | DECISION NEEDED |
| [D-11](#d-11) | RAG corpus: synthetic vs real university pages | DECISION NEEDED |
| [D-12](#d-12) | Institution name and branding | DECISION NEEDED |
| [D-13](#d-13) | Embedding ingestion runs synchronously | PROPOSED |
| [D-14](#d-14) | Transit and event feeds: mock data | PROPOSED |
| [D-15](#d-15) | Team and ownership | DECISION NEEDED |
| [D-16](#d-16) | CI workflow file lives outside `ai-action/` | DECISION NEEDED |
| [D-17](#d-17) | GDPR export/erasure raised to P0 | DECIDED |
| [D-18](#d-18) | RLS on four sensitive tables first | DECIDED |
| [D-19](#d-19) | Chat streaming transport (SSE over ASGI) | PROPOSED |
| [D-20](#d-20) | E2E tool: Playwright | PROPOSED |
| [D-21](#d-21) | Ponytail vs safety never-do rules | DECIDED |
| [D-22](#d-22) | Gemini "no training" configuration | DECISION NEEDED |
| [D-23](#d-23) | Executive role in `user_role` enum | PROPOSED |
| [D-24](#d-24) | Frontend state store: none | DECIDED |
| [D-25](#d-25) | Embedding model and dimension | PROPOSED |
| [D-26](#d-26) | Crisis helpline set and campus security number | DECISION NEEDED |
| [D-27](#d-27) | Day-1 gate timing (3 Dec) | DECIDED |
| [D-28](#d-28) | Neon vendor skill install deferred | DECIDED |
| [D-29](#d-29) | OpenAPI schema visibility in production | DECISION NEEDED |

---

## D-01
**Workspace location and git.** DECIDED (3 Dec 2026, user).
The setup prompt assumed a clone of `smart-wellbeing-team/smart-wellbeing`. The local folder `d:\PROJECT\UOB_Projects\AIAction` was not a git repo. The user chose to create `AIAction/ai-action/` and run `git init` in `AIAction/`, so the "only `ai-action/` paths change" rule and the branch/commit steps still work. When the folder moves into the team repo, copy `ai-action/` across as-is. The repo-root PDF (`AI ACTION — Product Requirements Document.pdf`) stays untracked and outside the folder.

## D-02
**PRD source; brief unavailable.** DECIDED (3 Dec 2026, user).
`docs/PRD.md` was converted from the PRD PDF (kept as `docs/PRD.pdf`). The challenge brief (`brief.pdf`) wasn't available, so the PRD is the only source. Sprint phases come from the setup prompt and PRD §11.
**Gap:** the PRD says "the brief defines `users`, `rag_documents`, `learning_pathways` and `pathway_steps`" but doesn't reproduce that SQL. The Django models in the task READMEs are derived from fields the PRD names (`user_role` enum, `is_approved`, `version_tag`, `official_url`, 768-d embedding, `cloned_count`, the 7 resource types). **If the brief turns up, diff its SQL against T-001/T-004/T-009/T-020 and log any change here.**

## D-03
**Requirement IDs.** DECIDED.
The PRD already has IDs for functional requirements, and they are kept. Requirements without one got `NFR-*`, `AI-*`, `EVAL-*`, `CHK-*`, `DEL-*`, `J*` and `GATE-*` IDs in `requirements-index.md`. "R-xx" in the setup prompt means any of these.

## D-04
**API prefix.** DECIDED.
PRD §9.3 lists `/api/...`. The setup prompt asks for `/api/v1/` versioning. Every PRD endpoint is mounted unchanged under `/api/v1/` (e.g. `POST /api/v1/chat/sessions`). Staff-only endpoints live under `/api/v1/staff/...` where the PRD path is shared, so permission classes can be applied by namespace. See `backend/.claude/skills/api-design`.

## D-05
**Accessibility level.** DECIDED.
PRD §7 says WCAG **2.2** AA. The setup prompt says 2.1 AA. 2.2 AA is a superset, so the PRD wins: skills and agents target WCAG 2.2 AA.

## D-06
**Next.js 16 route guard file.** DECIDED (T-001, 3 Dec 2026).
PRD §6.1/§9 say "Next.js middleware". In Next.js 16, `middleware.ts` was renamed to `proxy.ts` (export `proxy`). Verified on the installed **Next.js 16.5.0**: a probe `src/proxy.ts` exporting `proxy()` appears in `npm run build` output as `ƒ Proxy (Middleware)`, and the bundled docs (`node_modules/next/dist/docs/app/api-reference/file-conventions/proxy.md`) mark `middleware` as deprecated. Use **`frontend/src/proxy.ts`**.
Also note for T-004: the scaffold enables `cacheComponents: true`, so layouts that read `cookies()` need a `<Suspense>` boundary.

## D-07
**Hosting.** DECIDED (3 Dec 2026).
Frontend: **Vercel** (fixed by the PRD).
API: **Render** (free web service plus env groups, a simple Docker or native Python deploy, and a health-check path). Alternatives considered: Railway, Fly.io.
Postgres: **Neon** (pgvector supported, branching for previews). Alternative considered: Supabase (its auth/client SDKs would not have been used either way).
Unblocks: T-002, T-026, the `ci-cd-pipeline` skill, and the Neon vendor skill install ([D-28](#d-28)).

## D-08
**Cookies across domains.** PROPOSED.
JWTs live in httpOnly cookies (PRD §7). With Vercel and Render on different domains, third-party cookies are fragile. **Proposed:** the browser only ever talks to the Next.js origin, and Next.js rewrites or route handlers proxy `/api/v1/*` to DRF, so cookies stay first-party. CORS on DRF then allows only the Vercel origin (and localhost). The alternative is a shared parent domain, which needs a custom domain. Confirm in T-002.

## D-09
**Styling.** DECIDED. Tailwind CSS + shadcn/ui (PRD §9.1). No CSS Modules.

## D-10
**The 15 departments.** DECISION NEEDED.
The PRD fixes the count (8 student-facing, 7 staff-facing) and names some of them, but gives no full list. **Proposed list** (all names appear in, or follow from, the PRD):
- Student-facing (8): Wellness & Counselling (`wellness`), Personal Academic Tutoring (`pat`), Academic Support & Mitigating Circumstances (`academic`), Finance & Hardship (`finance`), Accommodation & Housing (`housing`), International Student & Visa Advice (`visa`), Disability & Inclusion (`disability`), Campus Facilities & Safety (`campus-safety`).
- Staff-facing (7): Staff Wellbeing & EAP (`staff-eap`), Occupational Health (`occ-health`), Human Resources (`hr`), Payroll & Pensions (`payroll`), Learning & Organisational Development (`learning-dev`), Equality, Diversity & Inclusion (`edi`), Health & Safety (`health-safety`).

Deep flows (CASE-6): Wellness, PAT, Finance & Hardship, Staff Wellbeing & EAP. Used by T-005 and T-007.

## D-11
**RAG corpus.** DECISION NEEDED.
**Proposed:** 10–12 synthetic "demo university" policy documents (mitigating circumstances, extensions, hardship fund, counselling access, visa attendance, accommodation, disability RAP, complaints, academic integrity, safe-walk), each with a fictional `official_url` and a `version_tag`. This avoids misquoting real policy. Used by T-009 and the EVAL-2 test set.

## D-12
**Institution branding.** DECISION NEEDED. **Proposed:** a neutral fictional institution ("Northbridge University") on screen. No real university logo or name in the UI or the corpus.

## D-13
**Background jobs.** PROPOSED. Embed documents synchronously in the admin upload request for the demo (PRD §9.1 allows this). Mark it `ponytail: sync ingestion; upgrade to Django-Q worker`. Crisis screening never goes async.

## D-14
**Transit and event feeds.** PROPOSED. Mock JSON fixtures with a visible "Demo data" label (PRD §11 risk mitigation). Replace with a keyless public feed only if time allows after GATE-3.

## D-15
**Team and ownership.** DECISION NEEDED. PRD open question: solo or team? Every task's Owner is `unassigned` until this is answered. Suggested split for a team of 3: API + data (T-004–T-007, T-017–T-019), AI + chatbot (T-008–T-013), frontend + dashboards (T-014–T-016, T-020–T-022).

## D-16
**CI workflow location.** DECISION NEEDED.
GitHub Actions only reads `.github/workflows/` at the repository root, which is outside `ai-action/`, and this setup must not touch it. **Proposed:** T-003 writes the workflow to `ai-action/ci/ai-action.yml` with `paths: ['ai-action/**']` filters and `working-directory: ai-action/...`. A human copies it to `<repo-root>/.github/workflows/ai-action.yml` in a separate, reviewed commit.

## D-17
**GDPR pipeline priority.** DECIDED.
STU-10 (export/delete) is *Should* in §6.2, but §7 says privacy NFRs (incl. "data export and erasure pipelines") are release blockers. T-024 is therefore **P0**. The journal (STU-9) and safe-walk (STU-8) stay P2 in T-029.

## D-18
**Row-level security scope.** DECIDED (PRD §11 risk mitigation).
AUTH-4 asks for queryset scoping **and** Postgres RLS. RLS policies go first on `cases`, `case_notes`, `concern_summaries` and `appointments`. Other tables rely on queryset scoping plus DRF permissions, recorded as roadmap. This is a PRD-sanctioned scope limit, not a Ponytail cut: queryset scoping is never skipped.

## D-19
**Chat streaming.** PROPOSED. DRF runs under ASGI (uvicorn). `POST /api/v1/chat/sessions/{id}/messages` returns `text/event-stream` (SSE) via `StreamingHttpResponse`, with events `meta` (stage, crisis_flag), `token`, `citations` and `done`. The crisis branch returns one non-streamed `meta` + `crisis` event and never contacts Gemini. Confirm that the chosen host supports streaming in T-002.

## D-20
**E2E testing.** PROPOSED. Use Playwright for the demo-path E2E checks (J1, J1b, J5) in T-025. Component tests use Vitest + Testing Library + MSW.

## D-21
**Ponytail vs safety.** DECIDED. `CLAUDE.md` exempts these areas from any Ponytail cut:
- crisis screening and the helpline banner
- consent gates
- audit logging
- field encryption
- permission checks
- the `is_approved` RAG filter
- input validation

Where a Ponytail skill's instructions (e.g. "delete code", "skip validation", "fewest lines") would weaken any of these, the never-do rules win. Conflicts found after reading the installed Ponytail skills are listed in [Ponytail conflict notes](#ponytail-conflict-notes) below.

## D-22
**Gemini data use.** DECISION NEEDED.
NFR-4 requires that prompts are not used for training. Per Google's terms, free-tier Gemini API usage may be used to improve products, while paid-tier usage is not. **Proposed:** use a paid-tier (billing-enabled) Gemini API key, or Vertex AI, for every environment that receives real-looking student text. Confirm before demo day (T-026). Until then, use seed text only.

## D-23
**Executive role.** PROPOSED. PRD §4 lists five enum roles "plus a read-only executive view" routed to `/exec/*`. **Proposed:** add `EXECUTIVE` to the `user_role` enum (six values) rather than a flag, so DRF permission classes and the Next.js route guard stay table-driven. Used by T-004 and T-022.

## D-24
**Frontend state.** DECIDED. Server state via RSC and fetch. Client state is limited to the chat session and the consent dialog (React state/context). Adding a store library needs a new entry here.

## D-25
**Embeddings.** PROPOSED. Use the Gemini embedding model via the Google GenAI SDK with `output_dimensionality=768` (PRD: 768-d). Use `RETRIEVAL_DOCUMENT` for chunks and `RETRIEVAL_QUERY` for questions. Verify the current model name with the `research` agent in T-009.

## D-26
**Helpline set.** DECISION NEEDED. The PRD fixes 999, NHS 111 and Samaritans 116 123, plus "campus security". The campus security number for the fictional institution must be chosen. **Proposed:** a clearly fake demo number shown as "Campus Security (demo)", plus a 24/7 "Get help now" link that is always visible. Optional: add the Shout text line (85258) if the team agrees.

## D-27
**Day-1 gate.** DECIDED. PRD GATE-1 (3 Dec EOD: deployed login + role routing + student 403) falls on the same day as this setup. T-001, T-002 and T-004 are the first tasks. If GATE-1 slips, it moves to 4 Dec midday and the cut line in `tasks/README.md` applies.

## D-28
**Neon vendor skill.** DECIDED. `neondatabase/agent-skills` is installed only once [D-07](#d-07) picks Neon. Until then it is listed in `docs/tooling.md` as "needs human".

## D-29
**OpenAPI schema visibility in production.** DECISION NEEDED (raised by the T-001 security review).
`/api/v1/schema/` is public in every environment (no data in it); Swagger UI is dev-only. Once T-004 lands, the public schema lists every `/staff/*` endpoint for anyone.
Options: (a) keep public, so the pitch can show the typed contract (NFR-13); (b) mount the schema only when `DEBUG`; (c) in prod, require `IsSystemAdmin` via `SPECTACULAR_SETTINGS["SERVE_PERMISSIONS"]`. **Proposed: (c)**, done in T-004 when roles exist. The committed `backend/schema.yml` still documents the contract for the team.

## Ponytail conflict notes

These were found while reading the installed Ponytail `SKILL.md` files (Phase 6 of setup). See `docs/tooling.md` for what each skill does.

Read on 3 Dec 2026 from `.claude/skills/ponytail*/SKILL.md`. Ponytail's own "Never cut" list (validation at trust boundaries, error handling that prevents data loss, security, accessibility) already agrees with ours. The conflicts below are about *degree*. In every case `CLAUDE.md`'s exemption list governs.

| # | Ponytail instruction | Conflict | Resolution |
|---|---|---|---|
| PC-1 | Marker is `shortcut: <limit>, <upgrade>`; `ponytail:` is the "older" form | Setup prompt mandates `ponytail:` comments | Keep `ponytail:` in this repo. `ponytail-debt` greps both, so the ledger is complete. |
| PC-2 | "Lazy code without its check is unfinished: … one small test" | One small test is too little for safety logic | Safety areas need the full sets: 50+ crisis fixtures (EVAL-1), the RAG 20+10 set (EVAL-2), the role × namespace isolation matrix, and consent-gate tests. "One good test" applies only outside the exempt list. |
| PC-3 | "No abstraction, wrapper … Deletion beats addition"; review/audit "yagni: wrapper that only passes calls through" | Could flag the single chokepoints `audit.record`, `consent.services.can_view_summary`, `rag.services.search_chunks`, `CaseQuerySet.for_staff`, and `CrisisDetector.screen` as needless wrappers | These chokepoints are required safety controls, not speculative abstraction. Reviewers must not inline or delete them. |
| PC-4 | ponytail-review/audit: "A shortcut marked with `ponytail:` … is a decision, not a finding" | A marked shortcut inside an exempt area would be waved through | A `ponytail:` comment in an exempt area **is** a finding (High). See `self-review-checklist` §5 and T-027. |
| PC-5 | `/ponytail ultra` "pushes back on any part the need does not justify" | Could argue away re-consent on transfer, audit on reads, etc. | Use `full` (default) or `lite` for implementation. If `ultra` is used, exempt items aren't open to pushback. |
| PC-6 | ponytail-help: config at `%APPDATA%\ponytail\config.json`, `/ponytail band import`, plugin auto-update | These write outside `ai-action/` | Not run by Claude in this repo. Optional human steps are listed in `docs/tooling.md`. |
