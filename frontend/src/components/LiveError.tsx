import { useEffect, useRef } from "react";

type LiveErrorProps = {
  id?: string;
  message: string | null;
};

export function LiveError({ id, message }: LiveErrorProps) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (message) {
      ref.current?.focus();
    }
  }, [message]);

  return (
    <div
      ref={ref}
      id={id}
      className="live-error"
      role="alert"
      aria-live="assertive"
      tabIndex={message ? -1 : undefined}
    >
      {message ?? ""}
    </div>
  );
}
