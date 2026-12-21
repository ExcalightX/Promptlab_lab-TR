import { apiRequest } from "./client";
import type { UserPublic } from "./types";

export type LessonState = "baslamadi" | "devam" | "tamamlandi";
export type LessonProgress = { ders_id: number; baslik: string; durum: LessonState };
export type StudentDashboard = {
  toplam_puan: number;
  moduller: { modul_id: number; baslik: string; yuzde: number; dersler: LessonProgress[] }[];
  rozetler: { rozet_id: number; ad: string; aciklama: string | null }[];
  denemeler: {
    deneme_id: number; alistirma_id: number | null; prompt_metni: string; skor: number | null;
    geri_bildirim: string | null; ornek_sonuc: boolean; deneme_tarihi: string | null;
    itiraz_zamani: string | null;
  }[];
};
export type InstructorSummary = {
  alistirma_id: number; ders_basligi: string; gorev_metni: string;
  ortalama_skor: number; tamamlanma_yuzdesi: number; ogrenci_sayisi: number;
};
export type AdminAccount = { kullanici_id: number; ad_soyad: string; rol: string | null; aktif: boolean };
type AdminDashboard = {
  hesap_sayisi: number; bugunku_deneme: number; bugunku_yz_istegi: number;
  bugunku_yz_belirteci: number; hesaplar: AdminAccount[]; sonraki_sayfa: boolean;
};
type AccountInput = {
  ad_soyad: string; eposta: string; dogum_yili: number | null;
  mevcut_sifre: string; veli_onayi_beyani: boolean;
};

export const dashboardApi = {
  student(_: string) { return apiRequest<StudentDashboard>("/panolar/ogrenci", { auth: true }); },
  instructor(_: string) { return apiRequest<InstructorSummary[]>("/panolar/egitmen", { auth: true }); },
  admin(page: string) { return apiRequest<AdminDashboard>(`/panolar/yonetici?sayfa=${page}`, { auth: true }); },
  updateUser(id: number, body: { rol?: string; etkisizlestir?: boolean }) {
    return apiRequest<AdminAccount>(`/panolar/yonetici/hesaplar/${id}`, {
      method: "PATCH", auth: true, body,
    });
  },
  recordLesson(id: string, complete: boolean) {
    return apiRequest<LessonProgress>(`/dersler/${id}/ilerleme`, {
      method: "PUT", auth: true, body: { tamamla: complete },
    });
  },
  export() { return apiRequest<object>("/me/veriler", { auth: true }); },
  updateAccount(body: AccountInput) {
    return apiRequest<UserPublic>("/me", { method: "PATCH", auth: true, body });
  },
  deleteAccount(password: string) {
    return apiRequest<{ silme_zamani: string }>("/me/silme-talebi", {
      method: "POST", auth: true, body: { mevcut_sifre: password },
    });
  },
};

export function formatUtcDate(value: string): string {
  const date = /(?:Z|[+-]\d{2}:\d{2})$/.test(value) ? value : `${value}Z`;
  return new Date(date).toLocaleString("tr-TR");
}
