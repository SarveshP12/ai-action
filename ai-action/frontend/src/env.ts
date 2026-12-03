import "server-only";
import { z } from "zod";

// Server-only values. Gemini, encryption and audit keys never reach Next.js at all (env-config skill).
const server = z.object({ API_INTERNAL_URL: z.url() });

export const env = server.parse({ API_INTERNAL_URL: process.env.API_INTERNAL_URL });
