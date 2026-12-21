import { useState } from "react";
import { dashboardApi } from "../api/dashboard";
import { ApiError, userFacingMessage } from "../api/errors";
import { LiveError } from "./LiveError";
import { Button } from "./ui/Button";

export function LessonProgressAction({ id, hasExercises }: { id: string; hasExercises: boolean }) {
  const [state, setState] = useState<string>();
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function record() {
    setError(null);
    setBusy(true);
    try {
      const lesson = await dashboardApi.recordLesson(id, !hasExercises);
      setState(lesson.durum);
    } catch (caught) {
      setError(caught instanceof ApiError && caught.status === 409
        ? "Dersi tamamlamak için alıştırmaları değerlendirin."
        : userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mt-4">
      <LiveError message={error} />
      {state ? <p role="status">{state === "tamamlandi" ? "Ders tamamlandı." : "Ders başlatıldı."}</p> : (
        <Button variant="secondary" disabled={busy} onClick={() => void record()}>
          {hasExercises ? "Derse başladım" : "Dersi tamamla"}
        </Button>
      )}
    </div>
  );
}
