import { describe, expect, it } from "vitest";

describe("MSW wiring", () => {
  it("serves the default health handler", async () => {
    const response = await fetch("http://localhost/api/v1/health");
    await expect(response.json()).resolves.toEqual({ status: "ok", version: "test" });
  });

  it("fails on unhandled network requests", async () => {
    // Assert on MSW's own error, not just any rejection: with "bypass" the fetch would also
    // reject (connection refused), which must not count as a pass.
    await expect(fetch("http://localhost/api/v1/not-mocked")).rejects.toMatchObject({
      cause: expect.objectContaining({ message: expect.stringContaining('"error" strategy') }),
    });
  });
});
