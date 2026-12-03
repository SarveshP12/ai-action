import { z } from "zod";

// Allowlisted NEXT_PUBLIC_* values only (env-config skill).
export const publicEnvSchema = z.object({
  NEXT_PUBLIC_APP_NAME: z.string().min(1).default("Northbridge University"),
  NEXT_PUBLIC_DEMO_MODE: z.enum(["true", "false"]).default("false").transform((v) => v === "true"),
  // Becomes a tel: link in the crisis banner (T-008), which must also render when it is empty.
  NEXT_PUBLIC_CAMPUS_SECURITY_TEL: z.string().regex(/^\+?[0-9 ]*$/).default(""),
});

// Each variable is read literally so Next inlines it; "" falls back to the default.
export const publicConfig = publicEnvSchema.parse({
  NEXT_PUBLIC_APP_NAME: process.env.NEXT_PUBLIC_APP_NAME || undefined,
  NEXT_PUBLIC_DEMO_MODE: process.env.NEXT_PUBLIC_DEMO_MODE || undefined,
  NEXT_PUBLIC_CAMPUS_SECURITY_TEL: process.env.NEXT_PUBLIC_CAMPUS_SECURITY_TEL || undefined,
});
