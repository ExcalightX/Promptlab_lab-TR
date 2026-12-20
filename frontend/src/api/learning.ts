import { apiRequest } from "./client";

export const levels = {
  baslangic: "Başlangıç",
  orta: "Orta",
  ileri: "İleri",
} as const;

export type Level = keyof typeof levels;

export type ModuleSummary = {
  modul_id: number;
  baslik: string;
  aciklama: string | null;
  seviye: Level | null;
};

type LessonSummary = {
  ders_id: number;
  baslik: string;
  sure_dk: number | null;
};

type ExerciseSummary = {
  alistirma_id: number;
  gorev_metni: string;
  zorluk: number | null;
  azami_puan: number | null;
};

export type ModuleDetail = ModuleSummary & { dersler: LessonSummary[] };

export type LessonDetail = LessonSummary & {
  modul_id: number | null;
  icerik: string;
  gorsel_yolu: string | null;
  gorsel_alternatif_metni: string | null;
  alistirmalar: ExerciseSummary[];
};

export type ExerciseDetail = ExerciseSummary & {
  ders_id: number | null;
  kriterler: { anahtar: string; ad: string; aciklama: string; agirlik: number }[];
};

export const learningApi = {
  modules(level: Level | "") {
    const query = level ? `?seviye=${encodeURIComponent(level)}` : "";
    return apiRequest<ModuleSummary[]>(`/moduller${query}`, { auth: true });
  },
  module(id: string) {
    return apiRequest<ModuleDetail>(`/moduller/${encodeURIComponent(id)}`, { auth: true });
  },
  lesson(id: string) {
    return apiRequest<LessonDetail>(`/dersler/${encodeURIComponent(id)}`, { auth: true });
  },
  exercise(id: string) {
    return apiRequest<ExerciseDetail>(`/alistirmalar/${encodeURIComponent(id)}`, { auth: true });
  },
};
