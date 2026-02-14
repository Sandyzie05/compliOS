export function Spinner() {
  return (
    <div className="spinner" role="status" aria-label="Loading">
      <span className="spinner-dot" />
      <span className="sr-only">Loading…</span>
    </div>
  );
}
