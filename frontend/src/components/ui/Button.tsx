import type { ButtonHTMLAttributes, ReactNode } from "react";

export type ButtonVariant = "primary" | "secondary" | "danger";

type ButtonProps = {
  variant?: ButtonVariant;
  loading?: boolean;
  children: ReactNode;
} & ButtonHTMLAttributes<HTMLButtonElement>;

const VARIANT_CLASS: Record<ButtonVariant, string> = {
  primary:
    "bg-primary-600 text-white hover:bg-primary-700 disabled:bg-primary-600",
  secondary:
    "border border-primary-700 bg-white text-primary-800 hover:bg-primary-50 disabled:bg-white",
  danger: "bg-danger-700 text-white hover:bg-danger-800 disabled:bg-danger-700",
};

export function Button({
  variant = "primary",
  loading = false,
  disabled = false,
  children,
  className = "",
  type = "button",
  ...props
}: ButtonProps) {
  const isDisabled = disabled || loading;

  return (
    <button
      type={type}
      className={`inline-flex min-h-11 items-center justify-center rounded-md px-4 py-2 text-base font-medium disabled:cursor-not-allowed disabled:opacity-70 ${VARIANT_CLASS[variant]} ${className}`.trim()}
      disabled={isDisabled}
      {...props}
      aria-busy={loading || undefined}
    >
      {children}
    </button>
  );
}
