interface Props {
  error: Error | null;
}

export function ErrorMessage({ error }: Props) {
  if (!error) return null;
  return (
    <div role="alert" className="error-message">
      <strong>Error:</strong> {error.message}
    </div>
  );
}
