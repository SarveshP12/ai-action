---
name: css-standards
description: Use when writing styles, adding colours, spacing or breakpoints, or creating shadcn/ui components in the AI ACTION frontend. Tailwind CSS + shadcn/ui (fixed by the PRD) with CSS-variable design tokens, responsive breakpoints and naming conventions.
---

# CSS standards (Tailwind + shadcn/ui)

The styling stack is **Tailwind CSS + shadcn/ui**, fixed by PRD §9.1 ([D-09](../../../../docs/decisions.md#d-09)). There are no CSS Modules, styled-components or inline `style={{}}` for layout.

## Tokens

All colours, radii and shadows are CSS variables in `app/globals.css`, exposed through the Tailwind theme (shadcn convention). Light theme first. Dark mode is optional and uses the same token names.

| Token | Use | Note |
|---|---|---|
| `--background` / `--foreground` | page | warm off-white / deep slate |
| `--card`, `--muted`, `--border` | surfaces | |
| `--primary` / `--primary-foreground` | main actions | muted teal; ≥ 4.5:1 with its foreground |
| `--secondary`, `--accent` | quiet actions, highlights | |
| `--crisis` / `--crisis-foreground` | **crisis banner and destructive errors only** | never decorative |
| `--success`, `--warning` | status badges, SLA | |
| `--radius` | corners | 0.75rem |
| `--chart-1..5` | exec charts | colour-blind-safe set |

Spacing and type use the Tailwind scale only (`p-4`, `gap-6`, `text-sm`). **No arbitrary values** (`p-[13px]`, `text-[#123456]`) except in `globals.css`. The `design-system-checker` agent flags them.

## Breakpoints

Tailwind defaults: `sm 640`, `md 768`, `lg 1024`, `xl 1280`. Design mobile-first:
- the Student Hub and chat are single-column at base, two-column from `lg`;
- staff and exec dashboards target `lg+`, with horizontal table scroll below `md`.

## Naming and structure

- Components live in `components/<area>/<PascalCase>.tsx` (`components/chat/CrisisBanner.tsx`). shadcn primitives stay in `components/ui/` and are not edited except for token tweaks.
- Compose classes with the `cn()` helper. Use `cva` for variants (`Badge` status/priority variants) instead of conditional string soup.
- Order classes layout → box → typography → colour → state (Prettier plugin `prettier-plugin-tailwindcss` sorts them).
- Every animation uses `motion-safe:`. Crisis UI has no transition classes at all.

## Checklist

- [ ] Only token-backed colours (`bg-primary`, `text-muted-foreground`), no hex or arbitrary values
- [ ] `--crisis` used only for crisis/destructive
- [ ] Mobile-first; tested at 375 px and 1280 px
- [ ] Variants via `cva`; classes merged with `cn()`
- [ ] Contrast of any new token pair checked (4.5:1 text, 3:1 UI)
