import { type FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { dashboardApi, formatUtcDate, type AdminAccount, type StudentDashboard } from "../api/dashboard";
import { userFacingMessage } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";
import { Button } from "../components/ui/Button";
import { useLearningContent } from "../hooks/useLearningContent";
import { usePageTitle } from "../hooks/usePageTitle";

const stateLabels = { baslamadi: "Başlamadı", devam: "Devam ediyor", tamamlandi: "Tamamlandı" };
const roles = ["Öğrenci", "Eğitmen", "Yönetici"];
const linkClass = "text-primary-700 underline";

export function DashboardPage() {
  const { user } = useAuth();
  usePageTitle("Panom");
  if (user?.rol === "Öğrenci") return <StudentPanel />;
  if (user?.rol === "Eğitmen") return <InstructorPanel />;
  if (user?.rol === "Yönetici") return <AdminPanel currentId={user.kullanici_id} />;
  return <><h1>Panom</h1><p>Bu hesabın pano erişimi yok.</p></>;
}

export function InstructorDashboardPage() {
  const { user } = useAuth();
  usePageTitle("Eğitmen panosu");
  if (user?.rol === "Eğitmen" || user?.rol === "Yönetici") return <InstructorPanel />;
  return <><h1>Eğitmen panosu</h1><p>Bu hesaba erişim izni verilmedi.</p></>;
}

function AttemptDetails({ attempt }: { attempt: StudentDashboard["denemeler"][number] }) {
  let reasons: { anahtar: string; gerekce: string }[] = [];
  try {
    const parsed: unknown = JSON.parse(attempt.geri_bildirim ?? "null");
    if (parsed && typeof parsed === "object" && "olcutler" in parsed && Array.isArray(parsed.olcutler)) {
      reasons = parsed.olcutler.filter((item: unknown): item is { anahtar: string; gerekce: string } =>
        !!item && typeof item === "object" && "anahtar" in item && "gerekce" in item &&
        typeof item.anahtar === "string" && typeof item.gerekce === "string");
    }
  } catch {
    // Eski kayıtlar düz metin olarak gösterilir.
  }
  return (
    <details>
      <summary className="cursor-pointer">
        {attempt.deneme_tarihi ? formatUtcDate(attempt.deneme_tarihi) : "Tarih belirtilmedi"}
        {" · "}{attempt.ornek_sonuc ? "Örnek sonuç" : `${attempt.skor ?? 0}/100`}
      </summary>
      {attempt.alistirma_id && <p><Link className={linkClass} to={`/alistirmalar/${attempt.alistirma_id}`}>Alıştırmaya dön</Link></p>}
      <p className="whitespace-pre-wrap break-words">{attempt.prompt_metni}</p>
      {reasons.length > 0 ? (
        <ul className="pl-5">{reasons.map((item) => <li key={item.anahtar}>{item.gerekce}</li>)}</ul>
      ) : <p className="break-words">{attempt.geri_bildirim}</p>}
      {attempt.itiraz_zamani && <p>İtiraz kaydedildi.</p>}
    </details>
  );
}

function StudentPanel() {
  const { data, error } = useLearningContent(dashboardApi.student, "");
  return (
    <>
      <h1 className="text-3xl text-primary-700">Öğrenci panosu</h1>
      <LiveError message={error ?? null} />
      {!data && !error && <p role="status">İlerlemeniz yükleniyor…</p>}
      {data && (
        <>
          <p>Toplam puan <strong>{data.toplam_puan}</strong></p>
          <h2>İlerlemem</h2>
          {data.moduller.length === 0 && <p>Yayımlanmış modül yok.</p>}
          <ul className="pl-5">
            {data.moduller.map((module) => (
              <li key={module.modul_id}>
                <Link className={linkClass} to={`/moduller/${module.modul_id}`}>{module.baslik}</Link> · %{module.yuzde}
                <ul className="pl-5">
                  {module.dersler.map((lesson) => (
                    <li className="break-words" key={lesson.ders_id}>
                      <Link className={linkClass} to={`/dersler/${lesson.ders_id}`}>{lesson.baslik}</Link> · {stateLabels[lesson.durum]}
                    </li>
                  ))}
                </ul>
              </li>
            ))}
          </ul>
          <h2>Rozetlerim</h2>
          {data.rozetler.length ? (
            <ul className="pl-5">{data.rozetler.map((badge) => <li key={badge.rozet_id}>{badge.ad}</li>)}</ul>
          ) : <p>Henüz rozet kazanmadınız.</p>}
          <h2>Son denemelerim</h2>
          {data.denemeler.length ? (
            <ul className="grid gap-3 pl-5">
              {data.denemeler.map((attempt) => <li key={attempt.deneme_id}><AttemptDetails attempt={attempt} /></li>)}
            </ul>
          ) : <p>Henüz denemeniz yok.</p>}
        </>
      )}
    </>
  );
}

function InstructorPanel() {
  const { data, error } = useLearningContent(dashboardApi.instructor, "");
  return (
    <>
      <h1 className="text-3xl text-primary-700">Eğitmen panosu</h1>
      <Link className={linkClass} to="/moduller">Modülleri gör</Link>
      <p>Raporlar yalnızca en az beş öğrencinin bulunduğu alıştırmaları gösterir.</p>
      <LiveError message={error ?? null} />
      {!data && !error && <p role="status">Rapor yükleniyor…</p>}
      {data?.length === 0 && <p>Raporlanabilecek alıştırma bulunamadı.</p>}
      <ul className="grid gap-3 p-0">
        {data?.map((item) => (
          <li key={item.alistirma_id} className="list-none rounded-md border border-neutral-600 p-4 break-words">
            <h2>{item.ders_basligi}</h2>
            <p>{item.gorev_metni}</p>
            <dl>
              <dt>Ortalama skor</dt><dd>{item.ortalama_skor.toLocaleString("tr-TR")}/100</dd>
              <dt>Tamamlanma oranı</dt><dd>%{item.tamamlanma_yuzdesi.toLocaleString("tr-TR")}</dd>
              <dt>Deneme yapan öğrenci</dt><dd>{item.ogrenci_sayisi}</dd>
            </dl>
          </li>
        ))}
      </ul>
    </>
  );
}

function AdminPanel({ currentId }: { currentId: number }) {
  const [page, setPage] = useState(1);
  const { data, error } = useLearningContent(dashboardApi.admin, String(page));
  const [edits, setEdits] = useState<Record<number, AdminAccount>>({});
  const [notice, setNotice] = useState("");
  const [actionError, setActionError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function save(event: FormEvent<HTMLFormElement>, id: number) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const role = String(values.get("rol") ?? "");
    setActionError(null);
    setNotice("");
    setBusy(true);
    try {
      const account = await dashboardApi.updateUser(id, {
        rol: role || undefined, etkisizlestir: values.has("etkisizlestir"),
      });
      setEdits((previous) => ({ ...previous, [id]: account }));
      setNotice("Hesap güncellendi.");
    } catch (caught) {
      setActionError(userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <h1 className="text-3xl text-primary-700">Yönetici panosu</h1>
      <p className="flex flex-wrap gap-4">
        <Link className={linkClass} to="/kutuphane/moderasyon">Moderasyon</Link>
        <Link className={linkClass} to="/panom/egitmen">Anonim başarı raporları</Link>
      </p>
      <LiveError message={actionError ?? error ?? null} />
      <p role="status">{notice || (!data && !error ? "Pano yükleniyor…" : "")}</p>
      {data && (
        <>
          <dl>
            <dt>Hesap sayısı</dt><dd>{data.hesap_sayisi}</dd>
            <dt>Bugünkü denemeler</dt><dd>{data.bugunku_deneme}</dd>
            <dt>Bugünkü YZ istekleri</dt><dd>{data.bugunku_yz_istegi}</dd>
            <dt>Bugünkü YZ belirteçleri</dt><dd>{data.bugunku_yz_belirteci}</dd>
          </dl>
          <h2>Hesaplar</h2>
          <ul className="grid gap-4 p-0">
            {data.hesaplar.map((initial) => {
              const account = edits[initial.kullanici_id] ?? initial;
              const id = account.kullanici_id;
              return (
                <li key={id} className="list-none rounded-md border border-neutral-600 p-4 break-words">
                  <h3>{account.ad_soyad}</h3>
                  <p>{account.rol ?? "Rol yok"} · {account.aktif ? "Aktif" : "Pasif"}</p>
                  {id !== currentId && (
                    <form className="grid gap-2" onSubmit={(event) => void save(event, id)}>
                      <label htmlFor={`rol-${id}`}>Yeni rol</label>
                      <select id={`rol-${id}`} name="rol" className="rounded-md border border-neutral-600 p-2">
                        <option value="">Rolü koru</option>
                        {roles.map((role) => <option key={role}>{role}</option>)}
                      </select>
                      {account.aktif && <label><input type="checkbox" name="etkisizlestir" /> Hesabı etkisizleştir</label>}
                      <Button type="submit" disabled={busy}>Hesabı güncelle</Button>
                    </form>
                  )}
                </li>
              );
            })}
          </ul>
          <nav aria-label="Hesap sayfaları" className="flex flex-wrap gap-2">
            {page > 1 && <Button onClick={() => setPage(page - 1)}>Önceki sayfa</Button>}
            {data.sonraki_sayfa && <Button onClick={() => setPage(page + 1)}>Sonraki sayfa</Button>}
          </nav>
        </>
      )}
    </>
  );
}
