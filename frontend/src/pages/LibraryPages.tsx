import { type FormEvent, useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { ApiError, userFacingMessage } from "../api/errors";
import { libraryApi, type Category } from "../api/library";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";
import { Button } from "../components/ui/Button";
import { useLearningContent } from "../hooks/useLearningContent";
import { usePageTitle } from "../hooks/usePageTitle";

export const fieldClass = "rounded-md border border-neutral-600 bg-white px-3 py-2";
const linkClass = "text-primary-700 underline";
const pageSize = 20;
const reportReasons = {
  kisisel_veri: "Kişisel veri",
  uygunsuz_icerik: "Uygunsuz içerik",
  spam: "Spam",
  diger: "Diğer",
};
const states: Record<string, string> = {
  beklemede: "İnceleme bekliyor", yayinda: "Yayında", reddedildi: "Reddedildi",
};

function CategoryOptions({ categories }: { categories: Category[] }) {
  return categories.map(({ kategori_id, ad }) => <option key={kategori_id} value={kategori_id}>{ad}</option>);
}

export function LibraryPage() {
  const { status, user } = useAuth();
  const [params, setParams] = useSearchParams();
  const page = Math.max(1, Number(params.get("sayfa")) || 1);
  const list = useLearningContent(libraryApi.list, params.toString());
  const categories = useLearningContent(libraryApi.categories, "");
  usePageTitle("Prompt kütüphanesi");

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const next = new URLSearchParams();
    for (const key of ["q", "kategori_id"]) {
      const value = String(form.get(key) ?? "").trim();
      if (value) next.set(key, value);
    }
    setParams(next);
  }

  function goPage(nextPage: number) {
    const next = new URLSearchParams(params);
    next.set("sayfa", String(nextPage));
    setParams(next);
  }

  return (
    <>
      <h1 className="text-3xl text-primary-700">Prompt kütüphanesi</h1>
      {status === "authenticated" && (
        <p className="flex flex-wrap gap-4">
          <Link className={linkClass} to="/kutuphane/paylas">Prompt paylaş</Link>
          <Link className={linkClass} to="/kutuphane/paylasimlarim">Paylaşımlarım</Link>
          {user?.rol === "Yönetici" && (
            <Link className={linkClass} to="/kutuphane/moderasyon">Moderasyon</Link>
          )}
        </p>
      )}
      <form key={`${params.get("q")}:${params.get("kategori_id")}`} onSubmit={search} className="grid gap-2 sm:max-w-md">
        <label htmlFor="kutuphane-arama">Prompt ara</label>
        <input className={fieldClass} id="kutuphane-arama" name="q" maxLength={100} defaultValue={params.get("q") ?? ""} />
        <label htmlFor="kutuphane-kategori">Kategori</label>
        <select key={Number(!!categories.data)} className={fieldClass} id="kutuphane-kategori" name="kategori_id" defaultValue={params.get("kategori_id") ?? ""}>
          <option value="">Tüm kategoriler</option>
          <CategoryOptions categories={categories.data ?? []} />
        </select>
        <Button type="submit">Ara</Button>
      </form>
      <LiveError message={list.error ?? categories.error ?? null} />
      {!list.data && !list.error && <p role="status">Promptlar yükleniyor…</p>}
      {list.data && (
        list.data.kayitlar.length > 0 ? (
          <ul className="grid gap-3 pl-5">
            {list.data.kayitlar.map((item) => (
              <li className="break-words" key={item.prompt_id}>
                <Link className={linkClass} to={`/kutuphane/promptlar/${item.prompt_id}`}>{item.baslik}</Link>
              </li>
            ))}
          </ul>
        ) : <p role="status">Aramanıza uygun prompt bulunamadı.</p>
      )}
      <nav aria-label="Kütüphane sayfaları" className="mt-4 flex flex-wrap gap-2">
        {page > 1 && <Button onClick={() => goPage(page - 1)}>Önceki sayfa</Button>}
        {list.data?.sonraki_sayfa && <Button onClick={() => goPage(page + 1)}>Sonraki sayfa</Button>}
      </nav>
    </>
  );
}

export function LibraryDetailPage() {
  const { id = "" } = useParams();
  return <PromptDetail key={id} id={id} />;
}

function PromptDetail({ id }: { id: string }) {
  const { status } = useAuth();
  const { data, error } = useLearningContent(libraryApi.detail, id);
  const [actionError, setActionError] = useState<string | null>(null);
  const [rating, setRating] = useState<Pick<NonNullable<typeof data>, "ortalama" | "oy_sayisi">>();
  const [copied, setCopied] = useState(false);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout>>();
  useEffect(() => () => clearTimeout(timer.current), []);
  usePageTitle(data?.baslik ?? "Kütüphane promptu");

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setActionError(null);
      clearTimeout(timer.current);
      setCopied(true);
      timer.current = setTimeout(() => setCopied(false), 2000);
    } catch {
      setActionError("Panoya kopyalanamadı. Metni seçip kopyalayabilirsiniz.");
    }
  }

  async function send(event: FormEvent<HTMLFormElement>, action: "rate" | "report") {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    setBusy(true);
    setNotice("");
    setActionError(null);
    try {
      if (action === "rate") {
        setRating(await libraryApi.rate(id, {
          puan: Number(values.get("puan")), yorum: String(values.get("yorum") ?? "").trim() || null,
        }));
        setNotice("Puanınız kaydedildi.");
      } else {
        await libraryApi.report(id, String(values.get("neden")));
        setNotice("Şikâyetiniz kaydedildi.");
      }
    } catch (caught) {
      setActionError(userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  const aggregate = rating ?? data;
  return (
    <>
      <Link className={linkClass} to="/kutuphane">Kütüphaneye dön</Link>
      <h1 className="break-words text-3xl text-primary-700">{data?.baslik ?? "Kütüphane promptu"}</h1>
      <LiveError message={actionError ?? error ?? null} />
      <p role="status">{copied ? "Panoya kopyalandı." : notice}</p>
      {data && (
        <>
          <p className="whitespace-pre-wrap break-words rounded-md border border-neutral-600 p-4">{data.metin}</p>
          <Button onClick={() => void copy(data.metin)}>Promptu kopyala</Button>
          <p>{aggregate?.ortalama == null ? "Henüz puanlanmadı." :
            `Ortalama ${aggregate.ortalama.toLocaleString("tr-TR", { maximumFractionDigits: 1 })}/5 (${aggregate.oy_sayisi} oy)`}</p>
          {data.yorumlar.length > 0 && (
            <section aria-label="Yorumlar"><h2>Yorumlar</h2>
              <ul className="pl-5">{data.yorumlar.map((comment, index) => <li key={index}>{comment}</li>)}</ul>
            </section>
          )}
          {status === "authenticated" ? (
            <div className="mt-5 grid gap-6">
              <form className="grid gap-2" onSubmit={(event) => void send(event, "rate")}>
                <h2>Puan ve yorum</h2>
                <label htmlFor="kutuphane-puan">Puan</label>
                <select id="kutuphane-puan" name="puan" className={fieldClass} defaultValue="5">
                  {[1, 2, 3, 4, 5].map((value) => <option key={value}>{value}</option>)}
                </select>
                <label htmlFor="kutuphane-yorum">Yorum (isteğe bağlı)</label>
                <textarea id="kutuphane-yorum" name="yorum" maxLength={500} className={fieldClass} rows={3} />
                <Button type="submit" disabled={busy}>Puanı kaydet</Button>
              </form>
              <form className="grid gap-2" onSubmit={(event) => void send(event, "report")}>
                <h2>Şikâyet et</h2>
                <label htmlFor="kutuphane-neden">Şikâyet nedeni</label>
                <select id="kutuphane-neden" name="neden" className={fieldClass}>
                  {Object.entries(reportReasons).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
                </select>
                <Button type="submit" disabled={busy}>Şikâyeti gönder</Button>
              </form>
            </div>
          ) : <p><Link className={linkClass} to="/giris">Puan vermek için giriş yap</Link></p>}
        </>
      )}
    </>
  );
}

export function SharePromptPage() {
  const categories = useLearningContent(libraryApi.categories, "");
  const [message, setMessage] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  usePageTitle("Prompt paylaş");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const input = new FormData(form);
    setError(null);
    setMessage("");
    setBusy(true);
    try {
      await libraryApi.share({
        baslik: String(input.get("baslik")),
        metin: String(input.get("metin")),
        kategori_id: Number(input.get("kategori")),
      });
      setMessage("Promptunuz inceleme sırasına alındı.");
      form.reset();
    } catch (caught) {
      setError(caught instanceof ApiError && caught.status === 422
        ? "Başlığı ve metni kontrol edin. Kişisel veri içeren metin paylaşılmaz."
        : userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <Link className={linkClass} to="/kutuphane">Kütüphaneye dön</Link>
      <h1 className="text-3xl text-primary-700">Prompt paylaş</h1>
      <p>Paylaşımınız yayımlanmadan önce incelenir. Kişisel veri eklemeyin.</p>
      <p role="status">{message}</p>
      <LiveError message={error ?? categories.error ?? null} />
      <form className="grid gap-3" onSubmit={(event) => void submit(event)}>
        <label htmlFor="paylas-baslik">Başlık</label>
        <input className={fieldClass} id="paylas-baslik" name="baslik" required maxLength={150} />
        <label htmlFor="paylas-metin">Prompt</label>
        <textarea className={fieldClass} id="paylas-metin" name="metin" rows={7} required maxLength={2000} />
        <label htmlFor="paylas-kategori">Kategori</label>
        <select className={fieldClass} id="paylas-kategori" name="kategori" required defaultValue="">
          <option value="" disabled>Kategori seçin</option>
          <CategoryOptions categories={categories.data ?? []} />
        </select>
        <Button type="submit" disabled={busy || !categories.data?.length}>İncelemeye gönder</Button>
      </form>
    </>
  );
}

function PageButtons({ page, more, go }: { page: number; more: boolean; go: (page: number) => void }) {
  return (
    <nav aria-label="Sonuç sayfaları" className="mt-4 flex flex-wrap gap-2">
      {page > 1 && <Button onClick={() => go(page - 1)}>Önceki sayfa</Button>}
      {more && <Button onClick={() => go(page + 1)}>Sonraki sayfa</Button>}
    </nav>
  );
}

export function OwnedPromptsPage() {
  const [page, setPage] = useState(1);
  const { data, error } = useLearningContent(libraryApi.own, String(page));
  usePageTitle("Paylaşımlarım");
  return (
    <>
      <Link className={linkClass} to="/kutuphane">Kütüphaneye dön</Link>
      <h1 className="text-3xl text-primary-700">Paylaşımlarım</h1>
      <LiveError message={error ?? null} />
      {!data && !error && <p role="status">Paylaşımlar yükleniyor…</p>}
      {data?.length === 0 && <p>Bu sayfada paylaşım yok.</p>}
      <ul className="pl-5">
        {data?.map((item) => (
          <li key={item.prompt_id} className="break-words">
            <strong>{item.baslik}</strong> · {states[item.durum ?? ""] ?? "Durum bilinmiyor"}
            {item.gerekce && <p>Moderasyon gerekçesi: {item.gerekce}</p>}
          </li>
        ))}
      </ul>
      <PageButtons page={page} more={data?.length === pageSize} go={setPage} />
    </>
  );
}

export function ModerationPage() {
  const { user } = useAuth();
  usePageTitle("Prompt moderasyonu");
  return user?.rol === "Yönetici"
    ? <ModerationQueue />
    : <><h1>Prompt moderasyonu</h1><p>Bu sayfaya erişim yetkiniz yok.</p></>;
}

function ModerationQueue() {
  const [page, setPage] = useState(1);
  const [removed, setRemoved] = useState<number[]>([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [actionError, setActionError] = useState<string | null>(null);
  const { data, error } = useLearningContent(libraryApi.queue, String(page));

  async function submit(event: FormEvent<HTMLFormElement>, id: number) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const decision = values.get("karar") === "reddedildi" ? "reddedildi" : "yayinda";
    const reason = String(values.get("gerekce") ?? "").trim() || null;
    if (decision === "reddedildi" && !reason) {
      setActionError("Ret gerekçesi yazın.");
      return;
    }
    setBusy(true);
    setActionError(null);
    try {
      await libraryApi.decide(id, decision, reason);
      setRemoved((previous) => [...previous, id]);
      setMessage("Moderasyon kararı kaydedildi.");
    } catch (caught) {
      setActionError(userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  const visible = data?.filter((item) => !removed.includes(item.prompt_id));
  return (
    <>
      <Link className={linkClass} to="/kutuphane">Kütüphaneye dön</Link>
      <h1 className="text-3xl text-primary-700">Prompt moderasyonu</h1>
      <p role="status">{message}</p>
      <LiveError message={actionError ?? error ?? null} />
      {!data && !error && <p role="status">İçerikler yükleniyor…</p>}
      {visible?.length === 0 && <p>Bu sayfada incelenecek prompt yok.</p>}
      <ul className="grid gap-5 p-0">
        {visible?.map((item) => (
          <li className="list-none rounded-md border border-neutral-600 p-4 break-words" key={item.prompt_id}>
            <h2>{item.baslik}</h2>
            {item.tarama_uyarisi && <p>Otomatik tarama uyarısı</p>}
            {item.sikayetler.length > 0 && <p>Şikâyetler: {item.sikayetler.map((reason) =>
              reportReasons[reason as keyof typeof reportReasons] ?? reason).join(", ")}</p>}
            <p className="whitespace-pre-wrap">{item.metin}</p>
            <form className="grid gap-2" onSubmit={(event) => void submit(event, item.prompt_id)}>
              <label htmlFor={`karar-${item.prompt_id}`}>Karar</label>
              <select className={fieldClass} id={`karar-${item.prompt_id}`} name="karar">
                <option value="yayinda">Onayla</option><option value="reddedildi">Reddet</option>
              </select>
              <label htmlFor={`gerekce-${item.prompt_id}`}>Ret gerekçesi</label>
              <textarea className={fieldClass} id={`gerekce-${item.prompt_id}`} name="gerekce" maxLength={500} rows={2} />
              <Button type="submit" disabled={busy}>Kararı kaydet</Button>
            </form>
          </li>
        ))}
      </ul>
      <PageButtons page={page} more={data?.length === pageSize} go={setPage} />
    </>
  );
}
