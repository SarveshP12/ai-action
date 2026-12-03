"use client";

import { Button } from "@/components/ui/button";

// Friendly copy only: never show the error message or stack, which may contain user input.
// `retry` (Next 16.2+) re-fetches and re-renders; `reset` would only re-render and fail again.
export default function ErrorPage({ retry }: { error: unknown; retry: () => void }) {
  return (
    <main id="main" tabIndex={-1} className="mx-auto flex max-w-2xl flex-1 flex-col justify-center gap-4 p-8">
      <h1 className="text-2xl font-semibold">Something went wrong</h1>
      <p className="text-muted-foreground">Please try again. If it keeps happening, come back in a few minutes.</p>
      <div>
        <Button onClick={() => retry()}>Try again</Button>
      </div>
    </main>
  );
}
