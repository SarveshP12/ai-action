---
name: performance
description: Use when an AI ACTION page is slow, a bundle is large, or before shipping a dashboard or the student hub. Covers bundle budgets, lazy-loading heavy staff/exec dashboards, next/image, fonts and Core Web Vitals targets from the PRD.
---

# Frontend performance

The vendor skill `react-performance-review` has a build-output analyser and re-render guidance; use it for audits. Project targets (PRD §7, NFR-10):

| Metric | Target | Where |
|---|---|---|
| LCP | < 2.5 s | Student Hub on the deployed site (4G, mid-range mobile) |
| INP | < 200 ms | chat composer, mood pulse, journey builder |
| CLS | < 0.1 | all pages (widgets reserve space with skeletons) |
| Chat first token | < 3 s | end to end (see backend `performance-tuning`) |
| First-load JS | ≤ 180 kB gz for `/student`; ≤ 300 kB for staff/exec | `next build` output |

## Rules

1. **Server Components first.** Hub cards (streak, quests, content list) render on the server. Only the mood-pulse form and chat are client islands.
2. **Lazy-load heavy staff/exec UI:** charts (Recharts), the data table and drag-and-drop (`@dnd-kit`) via `next/dynamic` with a skeleton fallback. They must not land in the student bundle.
3. **No heavy deps for small jobs:** use `Intl.DateTimeFormat`/`Intl.RelativeTimeFormat` instead of moment; import icons by name from `lucide-react`; no lodash.
4. **Images:** `next/image` with explicit `width`/`height` or `fill` + `sizes`, `priority` only on the LCP image (hub hero, if any). Content thumbnails are lazy.
5. **Fonts:** `next/font` with one family, `display: "swap"`, subset latin.
6. **Widgets** fetch in parallel on the server (`Promise.all`) with short timeouts. A slow widget shows its own fallback and never blocks the hub (wrap each in `<Suspense>`).
7. **Crisis banner and "Get help now" are never lazy-loaded.** They are in the initial HTML of every student page.
8. **Measure:** run `next build` (route sizes) and Lighthouse mobile on the deployed preview. Record numbers in the task README. The `frontend-performance-auditor` agent runs this.

## Checklist

- [ ] Route first-load JS within budget (`next build` output pasted)
- [ ] Charts, tables and DnD are dynamically imported, absent from `/student` chunks
- [ ] Images via `next/image` with sizes; one font via `next/font`
- [ ] Widgets suspended individually; skeletons reserve space (CLS)
- [ ] Crisis UI in initial HTML
- [ ] Lighthouse mobile LCP < 2.5 s on deployed hub
