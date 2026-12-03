import "server-only";
import { z } from "zod";

// Server-only values. Gemini, encryption and audit keys never reach Next.js at all (env-config skill).
// Fails fast at import: Vercel must set API_INTERNAL_URL for Build and Preview too (T-002).
const server = z.object({ API_INTERNAL_URL: z.url({ protocol: /^https?$/ }) });

export const env = server.parse({ API_INTERNAL_URL: process.env.API_INTERNAL_URL });
