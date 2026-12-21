import { type FormEvent, useState } from "react";
import { apiRequest } from "../api/client";
import { ApiError, userFacingMessage } from "../api/errors";
import { LiveError } from "../components/LiveError";
import { Button } from "../components/ui/Button";
import { useLearningContent } from "../hooks/useLearningContent";

const promptLimit = 2000;

type Quota = { kalan_hak: number; yenilenme_zamani: string };
type Evaluation = Quota & {
  deneme_id: number;
  puan: number;
  olcutler: { anahtar: string; gerekce: string }[];
  ornek_sonuc: boolean;
};

function fetchQuota(id: string) {
  return apiRequest<Quota>(`/alistirmalar/${id}/deneme-hakki`, { auth: true });
}

export function ExerciseEvaluation({
  id, criteria,
}: { id: string; criteria: ReadonlyArray<{ anahtar: string; ad: string }> }) {
  const quota = useLearningContent(fetchQuota, id);
  const [prompt, setPrompt] = useState("");
  const [result, setResult] = useState<Evaluation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [appealed, setAppealed] = useState(false);
  const remaining = result ?? quota.data;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !prompt.trim() || !remaining?.kalan_hak) return;
    setBusy(true);
    setError(null);
    try {
      setResult(await apiRequest<Evaluation>(`/alistirmalar/${id}/denemeler`, {
        method: "POST", body: { prompt }, auth: true,
      }));
      setAppealed(false);
    } catch (caught) {
      setError(caught instanceof ApiError && caught.status === 429
        ? "Deneme sınırına ulaştınız. Biraz bekleyin veya günlük hakkınızı kontrol edin."
        : "Geri bildirim alınamadı. Tekrar deneyebilirsiniz.");
    } finally {
      setBusy(false);
    }
  }

  async function appeal(attemptId: number) {
    setBusy(true);
    setError(null);
    try {
      await apiRequest<void>(`/denemeler/${attemptId}/itiraz`, { method: "PUT", auth: true });
      setAppealed(true);
    } catch (caught) {
      setError(userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-labelledby="deneme-baslik" className="mt-6">
      <h2 id="deneme-baslik">Prompt yaz</h2>
      <LiveError message={error ?? quota.error ?? null} />
      <p role="status">
        {remaining
          ? `Kalan günlük hak: ${remaining.kalan_hak}. Yenilenme: ${new Date(remaining.yenilenme_zamani).toLocaleString("tr-TR")}.`
          : quota.error ? "" : "Deneme hakkı yükleniyor…"}
      </p>
      <form onSubmit={(event) => void submit(event)} className="grid gap-3">
        <label htmlFor="deneme-prompt">Promptunuz</label>
        <textarea
          id="deneme-prompt" rows={6} required maxLength={promptLimit} value={prompt}
          aria-describedby="deneme-sinir" className="rounded-md border border-neutral-600 p-3"
          onChange={(event) => setPrompt(event.currentTarget.value)}
        />
        <p id="deneme-sinir" className="m-0">
          {prompt.length}/{promptLimit} karakter. Kişisel veri paylaşmayın.
        </p>
        <Button type="submit" disabled={busy || !remaining?.kalan_hak || !prompt.trim()}>
          {busy ? "İşleniyor…" : "Gönder ve değerlendir"}
        </Button>
      </form>
      {result && (
        <section aria-labelledby="sonuc-baslik" className="mt-6 border-t border-neutral-600 pt-4">
          <h3 id="sonuc-baslik">Değerlendirme sonucu</h3>
          <p role="status">
            {result.ornek_sonuc
              ? "Örnek sonuç. Gerçek bir değerlendirme yapılmadı."
              : `Puan ${result.puan}/100. YZ tarafından üretildi ve hata içerebilir.`}
          </p>
          <ul className="pl-5">
            {result.olcutler.map((item) => (
              <li key={item.anahtar} className="break-words">
                <strong>{criteria.find((criterion) => criterion.anahtar === item.anahtar)?.ad ?? item.anahtar}</strong>
                <p>{item.gerekce}</p>
              </li>
            ))}
          </ul>
          {appealed ? <p role="status">İtirazınız kaydedildi.</p> : (
            <Button type="button" disabled={busy} onClick={() => void appeal(result.deneme_id)}>
              İtiraz et
            </Button>
          )}
        </section>
      )}
    </section>
  );
}
