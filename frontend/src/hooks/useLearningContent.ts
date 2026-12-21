import { useEffect, useState } from "react";
import { ApiError, userFacingMessage } from "../api/errors";

type ContentState<T> = { key: string; data?: T; error?: string };

export function useLearningContent<T, Key extends string>(load: (key: Key) => Promise<T>, key: Key) {
  const [state, setState] = useState<ContentState<T>>({ key });

  useEffect(() => {
    let active = true;
    void load(key).then(
      (data) => {
        if (active) setState({ key, data });
      },
      (error: unknown) => {
        if (!active) return;
        const message = error instanceof ApiError && [404, 422].includes(error.status)
          ? "İçerik bulunamadı. Modül listesinden başka bir içerik seçin."
          : userFacingMessage(error);
        setState({ key, error: message });
      },
    );
    return () => {
      active = false;
    };
  }, [key, load]);

  return state.key === key ? state : { key };
}
