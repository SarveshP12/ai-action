---
name: frontend-design
description: Use when designing or building any visible UI in the AI ACTION Next.js app - student hub, quests/streaks, widgets, chatbot, consent dialog, staff tables or dashboards. Calm non-clinical visual language, intrinsic-only gamification with no leaderboards, and a shared token set on Tailwind + shadcn/ui.
---

# Frontend design (calm, consent-first)

Some users are distressed. The UI should feel like a quiet, kind student-services desk, not a hospital and not a game show. Judges are watching for "gamification that trivialises mental health" (PRD §11 risk). Design against that.

## Visual language

- **Calm, not clinical.** Soft neutrals and one muted primary. No red except crisis/error, no alarm iconography outside the crisis banner, no clinical terms ("patient", "diagnosis", "risk score").
- **Plain, warm copy:** second person, short sentences. Write "You can share this with your tutor if you want to", not "Submit concern for triage".
- **AI transparency (AI-6):** the chat header always shows "You're talking to an AI assistant", the stage (Listening → Guidance → Connect), and that a human can be reached at any time.
- **Always visible:** a "Get help now" link in the student layout header, opening the static helpline panel (see `accessibility` and the `wellbeing-safety` skill).

## Gamification rules (STU-2/3/4, NFR-9)

- **Intrinsic only.** Streaks, quests and badges are private to the student.
  - No public leaderboards, rankings, peer comparisons, or "X% of students did better".
  - No social sharing of mood or streaks.
- **Reward engagement, never mood scores.** Logging a low mood counts exactly the same as a high one.
- **No streak-loss shaming.** A broken streak shows "Welcome back. Start a new streak today", never "You lost your 6-day streak!". No countdown timers or FOMO prompts.
- **No dark patterns:** no confirm-shaming, pre-ticked consent, or nagging modals.
- Celebrations are small (a subtle check animation), and are disabled under `prefers-reduced-motion`.

## Component patterns (shadcn/ui base)

| Component | Pattern |
|---|---|
| `MoodPulseCard` | 5 labelled options (emoji **plus** text label), sleep + stress selects, one "Save" button; success toast "Saved privately" |
| `StreakBadge` | number + "day streak", private label "Only you can see this" |
| `QuestList` | checklist rows with state (todo/done), no points totals |
| `Widget` | Card with title, `Demo data` pill when mocked (STU-7), skeleton while loading, quiet error ("Couldn't load right now") |
| `ChatWindow` | stage indicator, message list (`role="log"`, `aria-live="polite"`), composer, `CrisisBanner` slot pinned above messages, citation chips `[S1]` linking to `official_url` with `version_tag` |
| `ConsentDialog` | full summary text, every field editable, an explicit unticked checkbox naming the department ("Share this summary with Wellness & Counselling"), primary "Share and book" disabled until ticked, secondary "Keep private" equally visible |
| `StaffTable` | dense data table (TanStack Table via shadcn), sticky header, status/priority badges, SLA countdown, row → case view; empty state "No cases in this queue" |
| `LockedSummary` | lock icon + "The student hasn't shared a summary" + "Request access (justification required)" |
| Exec charts | aggregate only; suppressed cells render "<10" in grey, never 0 |

## Tokens (see `css-standards`)

Use Tailwind theme tokens via CSS variables (`--background`, `--foreground`, `--primary`, `--muted`, `--crisis`, `--success`, `--warning`, radius `--radius`), not hard-coded hex or arbitrary spacing. `--crisis` is reserved for the crisis banner and destructive errors.

## Checklist

- [ ] No leaderboard, ranking or comparison UI anywhere
- [ ] Copy reviewed: kind, plain, no shaming, no clinical labels
- [ ] Chat shows the AI disclosure + stage indicator; "Get help now" is visible in the student layout
- [ ] Consent checkbox unticked by default; decline is as easy as accept
- [ ] Mocked widgets show `Demo data`
- [ ] Only design tokens used (the `design-system-checker` agent passes)
- [ ] Loading, empty and error states designed for every data component
