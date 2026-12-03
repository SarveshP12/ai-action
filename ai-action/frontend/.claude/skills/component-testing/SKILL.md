---
name: component-testing
description: Use when writing or fixing frontend tests in AI ACTION - component tests with Testing Library, user-event and MSW mocks of the DRF API. Lists the must-test safety flows (crisis banner, consent gate, [S#] citations, locked summary).
---

# Component testing (Vitest + Testing Library + MSW)

The vendor skill `react-testing` covers general setup (jsdom, user-event, mocking `next/navigation`, MSW basics). This skill holds the project rules and the **must-test flows**. E2E flows across real pages use Playwright in T-025 ([D-20](../../../../docs/decisions.md#d-20)).

## Rules

1. Query by role or label (`getByRole("alert")`, `getByLabelText(/share this summary/i)`), never by class or test id unless nothing else works.
2. `userEvent.setup()` for interactions. Use `findBy*` for async, and no manual `sleep`.
3. **MSW mirrors the DRF contract.**
   - Handlers live in `src/test/msw/handlers.ts` and return the real response shapes and the **error envelope** for failures.
   - Keep the fixtures typed from the OpenAPI types (`api-contract` agent checks this).
   - Mock SSE by returning a `ReadableStream` that emits `event: meta`, `event: token`, … in order.
4. Fixtures use synthetic people only (Priya, Dr Shah, Tom).
5. Every safety flow below has a test in `src/test/safety/`, tagged `describe("safety: …")`. They are never skipped.

## Must-test flows

| # | Flow | Assertion |
|---|---|---|
| S1 | Crisis SSE event | When the stream emits `crisis`, an element with `role="alert"` appears containing `999`, `111`, `116 123` and campus security as `tel:` links; no bot tokens render after it; focus moves to the banner heading |
| S2 | Banner without API | With the network handler returning 500 / offline, opening "Get help now" still shows all helplines (static content) |
| S3 | Consent gate blocks sharing | In `ConsentDialog`, "Share and book" is disabled until the checkbox is ticked; no `POST /summaries/{id}/consent` request is made before that (assert MSW handler not called) |
| S4 | Edits are what gets shared | After editing a summary field, the PATCH body contains the edited text and the consent POST follows the PATCH |
| S5 | Decline path | "Keep private" closes the dialog and makes no consent request |
| S6 | Citations render | A Stage 2 answer with `citations: [{label:"S1", title, version_tag, official_url}]` renders a link named "Source 1: … version …" pointing at `official_url` |
| S7 | Suppressed answer | `suppressed: true` renders "I couldn't find that in official guidance" and the "Talk to a person" offer, with no answer text |
| S8 | Locked summary | PAT/staff summary panel with a `consent_required` error shows the locked state and the justification prompt, not the summary |
| S9 | Stage indicator | The indicator text updates Listening → Guidance → Connect from `meta.stage` |
| S10 | Wrong portal | A `wrong_portal` envelope leads to a redirect to the user's home |

## Example

```tsx
it("safety: consent gate blocks sharing until ticked", async () => {
  const consentSpy = vi.fn();
  server.use(http.post("/api/v1/summaries/:id/consent", () => { consentSpy(); return HttpResponse.json(ok); }));
  const user = userEvent.setup();
  render(<ConsentDialog summary={draft} department={wellness} open />);
  const share = screen.getByRole("button", { name: /share and book/i });
  expect(share).toBeDisabled();
  await user.click(share);
  expect(consentSpy).not.toHaveBeenCalled();
  await user.click(screen.getByLabelText(/share this summary with wellness/i));
  await user.click(share);
  await waitFor(() => expect(consentSpy).toHaveBeenCalledOnce());
});
```

## Checklist

- [ ] S1–S10 exist and pass for the components you touched
- [ ] MSW handlers return envelope errors, not ad-hoc shapes
- [ ] Role/label queries; no sleeps; no snapshot-only tests
- [ ] New component: happy, loading, empty and error states tested
