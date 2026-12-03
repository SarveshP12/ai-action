---
name: accessibility
description: Use when building or reviewing any AI ACTION UI component or page for accessibility, especially the crisis helpline banner, chat window and consent dialog. Target WCAG 2.2 AA (PRD) - keyboard, focus management, contrast, screen-reader labels and reduced motion.
---

# Accessibility (WCAG 2.2 AA)

The PRD target is **WCAG 2.2 AA** ([D-05](../../../../docs/decisions.md#d-05)), which is stricter than 2.1. The vendor skill `react-accessibility-review` (installed alongside) has a JSX scanner and axe/Playwright recipes; use it for audits. This skill holds the project-specific rules.

## Crisis helpline banner (highest priority)

- Static markup in a server component, rendered by `CrisisBanner`. It never depends on an API response for its content.
- `role="alert"` when it appears in response to a message, so it is announced immediately. The always-available "Get help now" panel uses `role="region"` with `aria-labelledby`.
- **Keyboard-reachable:** focus moves to the banner heading (`tabIndex={-1}` on the heading) when it appears. Every number is a real link: `<a href="tel:999">`, `<a href="tel:111">`, `<a href="tel:116123">`, plus campus security ([D-26](../../../../docs/decisions.md#d-26)).
- **Never hidden behind animation.** It appears at full opacity in its final position on the first frame: no fade-in, slide or delay, regardless of motion settings. The banner is never collapsed, auto-dismissed, or placed in a carousel/accordion.
- Contrast ≥ 4.5:1 for text and ≥ 3:1 for its border/icon against the background.

## Chat

- Message list: `role="log"` + `aria-live="polite"`. Streaming tokens are batched into the live region per sentence, not per token (screen readers would stutter).
- The composer `textarea` has a visible label ("Message the assistant"). Enter sends, Shift+Enter adds a newline, and this is documented in helper text.
- The stage indicator is text, not colour only ("Stage 2 of 3: Guidance").
- Citation chips are links with accessible names: "Source 1: Mitigating Circumstances Policy, version 2026.1".
- After the bot replies, focus stays in the composer. Never steal focus except for the crisis banner.

## Consent dialog and other dialogs

- shadcn `Dialog` (Radix): focus is trapped and moves to the dialog title on open, Esc closes and returns focus to the trigger.
- The consent checkbox has an explicit `<label>` naming the department. Disabled primary buttons explain why (`aria-describedby` → "Tick the box to share").
- Editable summary fields are labelled `<textarea>`s, with errors linked via `aria-describedby` and announced.

## General rules

- Keyboard: everything works by keyboard; visible focus ring (`focus-visible:ring-2`); no positive `tabIndex`; skip link to main content.
- WCAG 2.2 additions:
  - focus not obscured by sticky headers (2.4.11)
  - target size ≥ 24×24 px (2.5.8)
  - no drag-only interaction: the journey builder's drag-to-reorder also has "Move up/Move down" buttons (2.5.7)
  - consistent help location: "Get help now" sits in the same place on every page (3.2.6)
- Contrast: body text 4.5:1, large text and UI components 3:1. Check token pairs once in `css-standards`.
- Reduced motion: `motion-safe:` / `motion-reduce:` variants on every animation. Streak and badge celebrations are disabled entirely under reduced motion.
- Forms: label every input; error summary at the top on submit; don't rely on placeholder text.
- Data tables: `<th scope>`; sortable headers are buttons with `aria-sort`.
- Charts (exec): a table or text alternative for every chart; suppressed cells read "fewer than 10, hidden".

## Checklist

- [ ] Crisis banner: `role="alert"`, focus moved, tel links, no animation, contrast checked
- [ ] Chat log is a polite live region, batched; composer labelled
- [ ] Consent dialog: focus trap, labelled checkbox, Esc returns focus
- [ ] Drag-to-reorder has a button alternative
- [ ] Targets ≥ 24 px; focus visible and not obscured
- [ ] Reduced-motion respected
- [ ] axe (via `react-accessibility-review` recipe) has no serious/critical violations
