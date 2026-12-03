import { describe, expect, it } from "vitest";

describe("MSW wiring", () => {
  it("serves the default health handler", async () => {
    const response = await fetch("http://localhost/api/v1/health");
    await expect(response.json()).resolves.toEqual({ status: "ok", version: "test" });
  });

  it("fails on unhandled network requests", async () => {
    await expect(fetch("http://localhost/api/v1/not-mocked")).rejects.toThrow();
  });
});
