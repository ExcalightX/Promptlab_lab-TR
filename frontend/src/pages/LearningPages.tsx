import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { learningApi, levels, type Level } from "../api/learning";
import { LessonProgressAction } from "../components/LessonProgressAction";
import { LiveError } from "../components/LiveError";
import { useLearningContent } from "../hooks/useLearningContent";
import { usePageTitle } from "../hooks/usePageTitle";
import { useAuth } from "../auth/AuthContext";
import { ExerciseEvaluation } from "./ExerciseEvaluation";

const linkClass = "text-primary-700 underline underline-offset-2";
const imagePath = /^\/ders-gorselleri\/[a-z0-9_-]+\.(png|webp|jpe?g)$/;

function ContentStatus({ loading, error }: { loading: boolean; error?: string }) {
  return (
    <>
      <p role="status">{loading ? "İçerik yükleniyor…" : ""}</p>
      <LiveError message={error ?? null} />
    </>
  );
}

export function ModulesPage() {
  const [level, setLevel] = useState<Level | "">("");
  const { data, error } = useLearningContent(learningApi.modules, level);
  usePageTitle("Modüller");
  return (
    <>
      <h1 className="text-3xl text-primary-700">Modüller</h1>
      <label className="flex max-w-xs flex-col gap-1 font-semibold">
        Seviye
        <select
          className="rounded-md border border-neutral-600 bg-white px-3 py-2"
          value={level}
          onChange={(event) => {
            const value = event.currentTarget.value;
            setLevel(Object.hasOwn(levels, value) ? (value as Level) : "");
          }}
        >
          <option value="">Tüm seviyeler</option>
          {Object.entries(levels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select>
      </label>
      <ContentStatus loading={!data && !error} error={error} />
      {data && (data.length ? (
        <ul className="grid gap-4 p-0">
          {data.map((module) => (
            <li className="list-none rounded-lg border border-neutral-600 p-4" key={module.modul_id}>
              <h2 className="m-0 text-xl">
                <Link to={`/moduller/${module.modul_id}`} className={linkClass}>{module.baslik}</Link>
              </h2>
              {module.seviye && <p>{levels[module.seviye]}</p>}
              {module.aciklama && <p className="break-words">{module.aciklama}</p>}
            </li>
          ))}
        </ul>
      ) : <p>Bu seviyede yayımlanmış modül bulunamadı.</p>)}
    </>
  );
}

export function ModulePage() {
  const { id = "" } = useParams();
  const { data, error } = useLearningContent(learningApi.module, id);
  usePageTitle(data?.baslik ?? "Modül");
  return (
    <>
      <Link to="/moduller" className={linkClass}>Tüm modüller</Link>
      <h1 className="break-words text-3xl text-primary-700">{data?.baslik ?? "Modül"}</h1>
      <ContentStatus loading={!data && !error} error={error} />
      {data && (
        <>
          {data.aciklama && <p className="break-words">{data.aciklama}</p>}
          <h2>Dersler</h2>
          {data.dersler.length ? (
            <ol className="space-y-3 pl-5">
              {data.dersler.map((lesson) => (
                <li className="break-words" key={lesson.ders_id}>
                  <Link to={`/dersler/${lesson.ders_id}`} className={linkClass}>{lesson.baslik}</Link>
                  {lesson.sure_dk && <span> · {lesson.sure_dk} dakika</span>}
                </li>
              ))}
            </ol>
          ) : <p>Bu modülde henüz ders bulunmuyor.</p>}
        </>
      )}
    </>
  );
}

export function LessonPage() {
  const { id = "" } = useParams();
  const { data, error } = useLearningContent(learningApi.lesson, id);
  const { user } = useAuth();
  usePageTitle(data?.baslik ?? "Ders");
  return (
    <>
      <Link to={data?.modul_id ? `/moduller/${data.modul_id}` : "/moduller"} className={linkClass}>
        {data?.modul_id ? "Modüle dön" : "Tüm modüller"}
      </Link>
      <h1 className="break-words text-3xl text-primary-700">{data?.baslik ?? "Ders"}</h1>
      <ContentStatus loading={!data && !error} error={error} />
      {data && (
        <>
          {data.sure_dk && <p>{data.sure_dk} dakika</p>}
          <div className="whitespace-pre-wrap break-words">{data.icerik}</div>
          {data.gorsel_yolu && data.gorsel_alternatif_metni && imagePath.test(data.gorsel_yolu) && (
            <img className="mt-4 h-auto max-w-full" src={data.gorsel_yolu} alt={data.gorsel_alternatif_metni} />
          )}
          {user?.rol === "Öğrenci" && (
            <LessonProgressAction key={id} id={id} hasExercises={data.alistirmalar.length > 0} />
          )}
          <h2>Alıştırmalar</h2>
          {data.alistirmalar.length ? (
            <ul className="space-y-3 pl-5">
              {data.alistirmalar.map((exercise) => (
                <li className="break-words" key={exercise.alistirma_id}>
                  <Link to={`/alistirmalar/${exercise.alistirma_id}`} className={linkClass}>
                    {exercise.gorev_metni}
                  </Link>
                </li>
              ))}
            </ul>
          ) : <p>Bu derste henüz alıştırma bulunmuyor.</p>}
        </>
      )}
    </>
  );
}

export function ExercisePage() {
  const { id = "" } = useParams();
  const { data, error } = useLearningContent(learningApi.exercise, id);
  const { user } = useAuth();
  usePageTitle("Alıştırma");
  return (
    <>
      <Link to={data?.ders_id ? `/dersler/${data.ders_id}` : "/moduller"} className={linkClass}>
        {data?.ders_id ? "Derse dön" : "Tüm modüller"}
      </Link>
      <h1 className="text-3xl text-primary-700">Alıştırma</h1>
      <ContentStatus loading={!data && !error} error={error} />
      {data && (
        <>
          <h2>Görev</h2>
          <p className="whitespace-pre-wrap break-words">{data.gorev_metni}</p>
          {data.zorluk && <p>Zorluk {data.zorluk}/5</p>}
          <h2>Değerlendirme ölçütleri</h2>
          {data.kriterler.length === 0 && <p>Bu alıştırmanın ölçütleri henüz tanımlanmadı.</p>}
          <ul className="space-y-3 pl-5">
            {data.kriterler.map((criterion) => (
              <li className="break-words" key={criterion.anahtar}>
                <strong>{criterion.ad} (%{criterion.agirlik})</strong>
                <p className="m-0">{criterion.aciklama}</p>
              </li>
            ))}
          </ul>
          {data.kriterler.length > 0 && (user?.rol === "Öğrenci" || user?.rol === "Eğitmen") && (
            <ExerciseEvaluation key={id} id={id} criteria={data.kriterler} />
          )}
        </>
      )}
    </>
  );
}
