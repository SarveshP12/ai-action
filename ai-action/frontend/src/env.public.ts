import { z } from "zod";

// Allowlisted NEXT_PUBLIC_* values only (env-config skill). Each is read literally so Next inlines it.
const publicEnv = z.object({
  NEXT_PUBLIC_APP_NAME: z.string().min(1).default("Northbridge University"),
  NEXT_PUBLIC_DEMO_MODE: z.enum(["true", "false"]).default("false").transform((v) => v === "true"),
  NEXT_PUBLIC_CAMPUS_SECURITY_TEL: z.string().default(""),
});

export const publicConfig = publicEnv.parse({
  NEXT_PUBLIC_APP_NAME: process.env.NEXT_PUBLIC_APP_NAME || undefined,
  NEXT_PUBLIC_DEMO_MODE: process.env.NEXT_PUBLIC_DEMO_MODE || undefined,
  NEXT_PUBLIC_CAMPUS_SECURITY_TEL: process.env.NEXT_PUBLIC_CAMPUS_SECURITY_TEL || undefined,
});
