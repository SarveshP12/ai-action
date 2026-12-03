export default function Loading() {
  return (
    <main id="main" tabIndex={-1} className="p-8">
      <p role="status" className="text-muted-foreground">
        Loading…
      </p>
    </main>
  );
}
