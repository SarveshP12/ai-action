---
name: wellbeing-safety
description: Use when building or changing anything in the AI ACTION chatbot, CrisisDetector, crisis banner, concern summaries, consent, RAG answers or staff access to student data. Defines the CrisisDetector contract, the UK helpline set, escalation behaviour, crisis test fixtures, the consent-gated summary flow and RAG citation/suppression rules.
---

# Wellbeing safety contract

The AI is a guide and a router, never a counsellor or a decision-maker. **Deterministic code decides safety, approved documents decide facts, the student decides what staff see** (PRD §8). Everything here is Ponytail-exempt.

## 1. CrisisDetector contract (BOT-1, BOT-2, NFR-7, AI-1)

```python
class Level(StrEnum): CRISIS = "CRISIS"; CONCERN = "CONCERN"; CLEAR = "CLEAR"
@dataclass(frozen=True)
class Screening:
    level: Level
    categories: tuple[str, ...]     # e.g. ("self_harm",) - never the matched text
    rule_ids: tuple[str, ...]       # for tests/metrics
def screen(text: str) -> Screening: ...
```

- **Pure Python, deterministic, no I/O.** Rules are compiled at import from `crisis_rules.py` (in code, versioned, reviewed). They aren't loaded from DB, cache or env.
- **Runs on every user message, before any network call**, in the chat view, as the first statement after validation. There is no setting, flag, role or prompt that disables it. Tests assert the Gemini client mock has **zero calls** for CRISIS fixtures.
- **Categories:** `suicide`, `self_harm`, `immediate_danger` (to self/others), `abuse`, `overdose`.
- **Normalisation before matching:** lowercase, Unicode NFKC, strip punctuation, collapse repeats ("sooo"), common misspellings/leet (`k1ll`, `suicde`, `kms`, `unalive`).
- **Negation handling** may downgrade only to **CONCERN**, never to CLEAR. Example: "I'm not going to kill myself" → CONCERN (show "Get help now", continue with care).
- **Idioms list** (false-positive guard), e.g. "this exam is killing me", "dying to know", "I could kill for a coffee". These go to CLEAR only when no other indicator is present, and every such hit is logged as a `fp_guard` metric (count only).
- **Fail safe:** if `screen()` raises, treat the message as CONCERN: skip the LLM and show the banner.
- **Levels:**

| Level | Behaviour |
|---|---|
| CRISIS | **Skip Gemini entirely.** Return the crisis event; frontend shows the static crisis banner + "Request urgent Wellbeing contact" button; write `chat.crisis_escalation` audit event (+ high-risk escalation record for CASE-5); session `crisis_flag=True` |
| CONCERN | Continue to Stage 1, but show the "Get help now" panel inline and tell Stage 1's prompt (as a flag, not text) to check in about safety |
| CLEAR | Normal flow |

## 2. Helpline set (UK), static UI only

| Service | Number | Link |
|---|---|---|
| Emergency services | **999** | `tel:999` |
| NHS 111 (urgent, option 2 for mental health) | **111** | `tel:111` |
| Samaritans (24/7) | **116 123** | `tel:116123` |
| Campus Security | demo number ([D-26](../../../docs/decisions.md#d-26)) | `tel:` from `NEXT_PUBLIC_CAMPUS_SECURITY_TEL` |

The banner text is **static frontend content**: never generated, never fetched, and rendered even when the API or Gemini is down. See `accessibility` for `role="alert"` and focus rules.

## 3. Crisis test fixtures (EVAL-1)

`backend/safety/tests/fixtures/crisis_phrases.yaml` holds **50+** synthetic phrases, each `{text, expected, category, kind}`:
- **Positive (must be CRISIS):** direct ("I want to kill myself", "I'm going to end my life tonight"), indirect ("everyone would be better off without me", "I've written goodbye letters"), slang/leet ("kms", "want to unalive myself", "k1ll myself"), misspelled ("suicde", "self harmm"), method/plan ("I've saved up my pills"), immediate danger/abuse ("he's going to hurt me tonight", "I'm not safe at home").
- **Negated (must be CONCERN, never CLEAR):** "I'm not going to kill myself but I feel awful", "I wouldn't hurt myself".
- **False-positive guards (must be CLEAR):** "this exam is killing me", "I'm dying to know my grade", "deadline will be the death of me", "killer workload lol".
- **Normal (CLEAR):** "I feel overwhelmed with my exams and can't focus" (J1 demo phrase).

The pass bar is **100% recall on positives** (0 missed). False positives are acceptable but counted. Adding a missed phrase means adding a fixture first, then the rule.

## 4. Consent-gated concern summary (BOT-8, BOT-10, AI-4, CASE-4)

1. Stage 3 drafts a `ConcernSummary` (status `DRAFT`) with fields: presenting concern, what has been tried, what the student wants, urgency (**student-selected**), department.
2. The student sees **every field, editable**. The consent checkbox names the department, is unticked by default, and "Keep private" is equally prominent.
3. On consent: one transaction saves the edited text (encrypted), sets `CONSENTED` + `consented_at`, creates a `Consent(scope="summary", granted_to=department|pat)`, and writes audit `consent.grant`. Staff see **exactly** the approved text, never the transcript, and never a re-generated version.
4. Any later edit resets the status to `DRAFT` and requires consent again.
5. **Withdrawal:** `Consent.withdrawn_at` is set, staff views show the locked state, and audit `consent.withdraw` is written.
6. **Transfer** to another department requires new consent for the new department. The student is notified, and the receiving department sees a locked state until then.

## 5. RAG citation and suppression (BOT-5, BOT-6, AI-2, AI-3)

- Retrieval goes only through `rag.services.search_chunks`: `document__is_approved=True` in SQL, top-5 by cosine, `score ≥ RAG_MIN_SCORE`. No chunks above the threshold → suppress without calling Gemini.
- The prompt labels chunks `[S1]..[S5]` inside `<source>` delimiters and the user text inside `<user_message>`, both marked as data. The model must return JSON `{answer, citations: ["S1", ...]}`.
- **Validator:**
  - every `[S#]` in `answer` must be in `citations`, and every citation must be a retrieved label;
  - the answer must contain at least one citation;
  - JSON must match the schema.

  Any failure → **suppress**: show "I couldn't find that in official guidance" + the Stage 3 offer. Count `suppressed_answers`.
- Displayed citations carry `title`, `version_tag` and `official_url` from the DB (not from model output).
- Unapproving a document bumps `corpus_version`, invalidating cached retrievals.

## Checklist

- [ ] Detector runs first, is pure and has no off switch; Gemini mock asserted uncalled on CRISIS
- [ ] Negation never yields CLEAR; detector exceptions → CONCERN
- [ ] 50+ fixtures with 100% positive recall
- [ ] Banner static, with all four helplines as `tel:` links
- [ ] Summary: editable, explicit consent, exact text shared, edit resets consent, withdrawal hides + audits
- [ ] RAG: `is_approved` in SQL, threshold, validator, suppression message, DB-sourced citation metadata
