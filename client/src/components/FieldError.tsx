export function FieldError({ id, message }: { id: string; message?: string }) {
  if (!message) return null;
  return (
    <span id={id} className="field__error" data-testid={id}>
      {message}
    </span>
  );
}

export const describedBy = (id: string, message?: string) => (message ? id : undefined);
export const invalid = (message?: string) => (message ? "true" : undefined);
