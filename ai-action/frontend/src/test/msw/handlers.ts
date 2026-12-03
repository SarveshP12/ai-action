import { http, HttpResponse } from "msw/http";

// Shared default handlers. Tests add their own with server.use(...).
export const handlers = [
  http.get("*/api/v1/health", () => HttpResponse.json({ status: "ok", version: "test" })),
];
