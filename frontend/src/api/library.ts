import { apiRequest } from "./client";

export type Category = { kategori_id: number; ad: string };
type PromptSummary = { prompt_id: number; baslik: string; kategori_id: number | null };
export type PromptDetail = PromptSummary & {
  metin: string; ortalama: number | null; oy_sayisi: number; yorumlar: string[];
};
type PromptPage = { kayitlar: PromptSummary[]; sonraki_sayfa: boolean };
type OwnedPrompt = PromptSummary & { durum: string | null; gerekce: string | null };
export type ModerationItem = PromptSummary & {
  metin: string; durum: string | null; tarama_uyarisi: boolean; sikayetler: string[];
};

const root = "/kutuphane";

export const libraryApi = {
  categories(_: string) { return apiRequest<Category[]>(`${root}/kategoriler`); },
  list(query: string) { return apiRequest<PromptPage>(`${root}/promptlar?${query}`); },
  detail(id: string) { return apiRequest<PromptDetail>(`${root}/promptlar/${encodeURIComponent(id)}`); },
  own(page: string) {
    return apiRequest<OwnedPrompt[]>(`${root}/paylasimlarim?sayfa=${page}`, { auth: true });
  },
  share(body: { baslik: string; metin: string; kategori_id: number }) {
    return apiRequest<OwnedPrompt>(`${root}/promptlar`, { method: "POST", auth: true, body });
  },
  rate(id: string, body: { puan: number; yorum: string | null }) {
    return apiRequest<Pick<PromptDetail, "ortalama" | "oy_sayisi">>(`${root}/promptlar/${id}/puan`, {
      method: "PUT", auth: true, body,
    });
  },
  report(id: string, neden: string) {
    return apiRequest<void>(`${root}/promptlar/${id}/sikayet`, {
      method: "PUT", auth: true, body: { neden },
    });
  },
  queue(page: string) {
    return apiRequest<ModerationItem[]>(`${root}/moderasyon?sayfa=${page}`, { auth: true });
  },
  decide(id: number, karar: "yayinda" | "reddedildi", gerekce: string | null) {
    return apiRequest<void>(`${root}/moderasyon/${id}`, {
      method: "PUT", auth: true, body: { karar, gerekce },
    });
  },
};
