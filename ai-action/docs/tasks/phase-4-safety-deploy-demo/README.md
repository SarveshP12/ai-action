# Phase 4: Safety/consent testing, deployment, demo prep

**Dates:** 6–8 Dec 2026 · **Gate:** GATE-4 on 7 Dec (all tests green, two rehearsals, backup recording), demo on 8 Dec

## Goal

Prove, rather than claim, that the platform is safe and demo-ready:
- the automated safety, consent and isolation suites and the AI evaluation sets (crisis 50+, RAG 20+10, tone review 10) are green;
- production deployment is hardened for demo day (health check, fallbacks, cached demo answers, non-training Gemini configuration);
- every Ponytail shortcut is reviewed against the safety-exempt list;
- the deliverables are ready: 5-minute demo script, two rehearsals, backup recording, pitch deck, responsible-AI note, repo README and architecture diagram.

## Demo outcome at the end of the phase

The 5-minute scripted demo runs on the production URL without touching a terminal:
1. role-switch through Student → Staff → PAT → Executive (CHK-4);
2. J1 + J1b (CHK-2);
3. J3 (CHK-3);
4. J5 with the audit viewer (CHK-1).

A backup recording of the same script exists, along with CI or local test reports that show the safety suites green.

## Tasks

| ID | Title | Priority | Est | Owner | Status |
|---|---|---|---|---|---|
| [T-025](T-025-e2e-safety-consent-suite/README.md) | E2E safety/consent suite + AI evaluation sets | P0 | 1d | unassigned | todo |
| [T-026](T-026-production-deploy-hardening/README.md) | Production deploy + demo-day hardening | P0 | 0.5d | unassigned | todo |
| [T-027](T-027-ponytail-debt-review/README.md) | Shortcut debt review (Ponytail) | P0 | 0.25d | unassigned | todo |
| [T-028](T-028-demo-script-rehearsal/README.md) | Demo script, rehearsal, recording, pitch, RAI note, README | P0 | 0.75d | unassigned | todo |

## Order

```mermaid
flowchart LR
  T025[T-025 E2E + eval sets] --> T027[T-027 debt review]
  T026[T-026 prod hardening] --> T028[T-028 script + rehearsal]
  T025 --> T028
  T027 --> T028
```

T-026 can start as soon as T-002 and T-007 are done; the production env and the Gemini decision shouldn't wait. T-025 starts on 6 Dec for flows that are already frozen (J1/J1b after GATE-2).

## Exit criteria

- [ ] Playwright E2E for J1, J1b, J3, J5 green against a deployed environment (T-025)
- [ ] Crisis set 100% recall; RAG set 20/20 cited + 10/10 suppressed; tone review 10 transcripts checked (T-025)
- [ ] `safety-consent-auditor` verdict "demo-safe" with no FAIL/UNPROVEN rows (T-025)
- [ ] Production has `DEBUG=false`, non-training Gemini config ([D-22](../../decisions.md#d-22)), throttles on, health check monitored, demo reseed command ready (T-026)
- [ ] `ponytail-debt` ledger reviewed; zero shortcuts in exempt areas; every marker has an upgrade trigger (T-027)
- [ ] Script rehearsed twice within 5 minutes; backup recording saved; deck + RAI note + README done (T-028)

## Risks

| Risk | Mitigation |
|---|---|
| Gemini outage or rate limit during judging | Template fallbacks, demo answer cache with real citation validation, backup recording |
| Flaky E2E on the deployed site | Deterministic seed + reseed command; Gemini mocked in E2E except one live smoke test |
| Late safety finding | Safety auditor runs at GATE-2 and GATE-3 too, not only on 7 Dec |
| Demo data drift after rehearsals | `seed_demo --reset-demo` restores the script's starting state (streak 5, no open chat) |

## Hand-off

After the demo: the `ponytail-debt` ledger and `decisions.md` DECISION NEEDED items form the post-hackathon roadmap. `session-notes.md` records the final state.
