import type { InputHTMLAttributes } from "react";
import { describedByIds, FormField } from "./FormField";

type InputProps = {
  id: string;
  label: string;
  hint?: string;
  error?: string;
} & Omit<InputHTMLAttributes<HTMLInputElement>, "id">;

export function Input({
  id,
  label,
  hint,
  error,
  className = "",
  ...props
}: InputProps) {
  const invalid = Boolean(error);

  return (
    <FormField id={id} label={label} hint={hint} error={error}>
      <input
        id={id}
        className={`min-h-11 w-full rounded-md border border-neutral-600 bg-white px-3 py-2 text-base text-neutral-900 ${className}`.trim()}
        {...props}
        aria-invalid={invalid || undefined}
        aria-describedby={describedByIds(id, hint, error)}
      />
    </FormField>
  );
}
