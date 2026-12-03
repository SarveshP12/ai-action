import { describe, expect, it } from "vitest";
import { publicEnvSchema } from "./env.public";

describe("publicEnvSchema", () => {
  it("falls back to defaults when values are missing", () => {
    expect(publicEnvSchema.parse({})).toEqual({
      NEXT_PUBLIC_APP_NAME: "Northbridge University",
      NEXT_PUBLIC_DEMO_MODE: false,
      NEXT_PUBLIC_CAMPUS_SECURITY_TEL: "",
    });
  });

  it("turns the demo flag into a boolean", () => {
    expect(publicEnvSchema.parse({ NEXT_PUBLIC_DEMO_MODE: "true" }).NEXT_PUBLIC_DEMO_MODE).toBe(true);
    expect(publicEnvSchema.parse({ NEXT_PUBLIC_DEMO_MODE: "false" }).NEXT_PUBLIC_DEMO_MODE).toBe(false);
  });

  it("rejects an invalid demo flag or phone number", () => {
    expect(() => publicEnvSchema.parse({ NEXT_PUBLIC_DEMO_MODE: "yes" })).toThrow();
    expect(() => publicEnvSchema.parse({ NEXT_PUBLIC_CAMPUS_SECURITY_TEL: "call 999" })).toThrow();
  });
});
