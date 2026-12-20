import { useEffect, useRef, type ReactNode } from "react";

export type AlertTone = "error" | "info" | "success";

type AlertProps = {
  id?: string;
  tone?: AlertTone;
  children?: ReactNode;
  focusOnShow?: boolean;
};

const TONE_CLASS: Record<AlertTone, string> = {
  error: "border-danger-700 bg-danger-50 text-danger-800",
  info: "border-primary-700 bg-primary-50 text-primary-800",
  success: "border-success-800 bg-success-50 text-success-800",
};

export function Alert({
  id,
  tone = "info",
  children,
  focusOnShow = false,
}: AlertProps) {
  const ref = useRef<HTMLDivElement>(null);
  const isError = tone === "error";
  const hasContent = Boolean(children);

  useEffect(() => {
    if (focusOnShow && hasContent) {
      ref.current?.focus();
    }
  }, [focusOnShow, hasContent, children]);

  if (!hasContent && isError) {
    return (
      <div
        ref={ref}
        id={id}
        role="alert"
        aria-live="assertive"
      />
    );
  }

  if (!hasContent) {
    return null;
  }

  return (
    <div
      ref={ref}
      id={id}
      className={`rounded-md border px-3 py-2 ${TONE_CLASS[tone]}`}
      role={isError ? "alert" : "status"}
      aria-live={isError ? "assertive" : "polite"}
      tabIndex={focusOnShow ? -1 : undefined}
    >
      {children}
    </div>
  );
}
