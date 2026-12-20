import type { InputHTMLAttributes } from "react";
import { describedByIds } from "./FormField";

type CheckboxProps = {
  id: string;
  label: string;
  hint?: string;
  error?: string;
} & Omit<InputHTMLAttributes<HTMLInputElement>, "id" | "type">;

export function Checkbox({
  id,
  label,
  hint,
  error,
  className = "",
  ...props
}: CheckboxProps) {
  const invalid = Boolean(error);

  return (
    <div className="grid grid-cols-[auto_1fr] items-start gap-x-2 gap-y-1.5">
      <input
        id={id}
        type="checkbox"
        className={`mt-1 h-5 w-5 accent-primary-600 ${className}`.trim()}
        {...props}
        aria-invalid={invalid || undefined}
        aria-describedby={describedByIds(id, hint, error)}
      />
      <label htmlFor={id} className="text-neutral-900">
        {label}
      </label>
      {hint ? (
        <p id={`${id}-hint`} className="col-span-2 m-0 text-sm text-neutral-700">
          {hint}
        </p>
      ) : null}
      {error ? (
        <p id={`${id}-error`} className="col-span-2 m-0 text-sm text-danger-800">
          {error}
        </p>
      ) : null}
    </div>
  );
}
