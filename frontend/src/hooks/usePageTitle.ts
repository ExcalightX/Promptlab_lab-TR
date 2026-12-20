import { useEffect } from "react";

const APP_NAME = "promptlab_TR";

export function usePageTitle(title: string): void {
  useEffect(() => {
    document.title = title === APP_NAME ? APP_NAME : `${title} · ${APP_NAME}`;
  }, [title]);
}
