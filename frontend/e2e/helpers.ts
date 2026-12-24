import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, type Route } from "@playwright/test";

export type MockRole = "Öğrenci" | "Eğitmen" | "Yönetici";

export type MockUser = {
  kullanici_id: number;
  ad_soyad: string;
  eposta: string;
  dogum_yili: number;
  rol: MockRole;
  kvkk_metin_surumu: string;
};

export type MockApiState = {
  user: MockUser | null;
  remainingQuota: number;
  appealedIds: number[];
  prompts: {
    prompt_id: number;
    baslik: string;
    metin: string;
    kategori_id: number;
    durum: "beklemede" | "yayinda" | "reddedildi";
    gerekce: string | null;
    ortalama: number | null;
    oy_sayisi: number;
    yorumlar: string[];
    tarama_uyarisi: boolean;
    sikayetler: string[];
  }[];
  lessonState: "baslamadi" | "devam" | "tamamlandi";
  forceRateLimit: boolean;
  forceInvalidLogin: boolean;
};

export function createUser(rol: MockRole = "Öğrenci"): MockUser {
  const idByRole: Record<MockRole, number> = {
    Öğrenci: 101,
    Eğitmen: 202,
    Yönetici: 303,
  };
  return {
    kullanici_id: idByRole[rol],
    ad_soyad: `Sahte ${rol}`,
    eposta: `sahte.${idByRole[rol]}@example.test`,
    dogum_yili: 2002,
    rol,
    kvkk_metin_surumu: "v1",
  };
}

function json(route: Route, body: unknown, status = 200) {
  return route.fulfill({
    status,
    contentType: "application/json",
    body: JSON.stringify(body),
  });
}

export async function installMockApi(
  page: Page,
  initial: Partial<MockApiState> = {},
): Promise<MockApiState> {
  const state: MockApiState = {
    user: initial.user ?? null,
    remainingQuota: initial.remainingQuota ?? 5,
    appealedIds: initial.appealedIds ?? [],
    lessonState: initial.lessonState ?? "baslamadi",
    forceRateLimit: initial.forceRateLimit ?? false,
    forceInvalidLogin: initial.forceInvalidLogin ?? false,
    prompts: initial.prompts ?? [
      {
        prompt_id: 1,
        baslik: "Su tasarrufu duyurusu",
        metin: "Ortaokul öğrencileri için su tasarrufu konusunda 3 maddelik kısa bir duyuru yaz.",
        kategori_id: 1,
        durum: "yayinda",
        gerekce: null,
        ortalama: 4.5,
        oy_sayisi: 2,
        yorumlar: ["Net ve anlaşılır bir örnek."],
        tarama_uyarisi: false,
        sikayetler: [],
      },
      {
        prompt_id: 2,
        baslik: "İnceleme bekleyen kurgusal prompt",
        metin: "Fen dersi için kısa soru listesi oluştur.",
        kategori_id: 2,
        durum: "beklemede",
        gerekce: null,
        ortalama: null,
        oy_sayisi: 0,
        yorumlar: [],
        tarama_uyarisi: false,
        sikayetler: [],
      },
    ],
  };

  await page.route("**/api/v1/**", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname.replace(/^\/api\/v1/, "");
    const method = request.method();

    if (path === "/health") {
      return json(route, { status: "ok" });
    }

    if (path === "/auth/refresh" && method === "POST") {
      if (!state.user) {
        return json(route, { detail: "Oturum bulunamadı." }, 401);
      }
      return json(route, { access_token: "sahte-erisim-jetonu", token_type: "bearer" });
    }

    if (path === "/auth/register" && method === "POST") {
      const body = request.postDataJSON() as {
        ad_soyad: string;
        eposta: string;
        dogum_yili: number;
      };
      const created: MockUser = {
        kullanici_id: 105,
        ad_soyad: body.ad_soyad,
        eposta: body.eposta,
        dogum_yili: body.dogum_yili,
        rol: "Öğrenci",
        kvkk_metin_surumu: "v1",
      };
      return json(route, created, 201);
    }

    if (path === "/auth/login" && method === "POST") {
      if (state.forceInvalidLogin) {
        return json(route, { detail: "E-posta veya şifre hatalı." }, 401);
      }
      if (!state.user) {
        state.user = createUser("Öğrenci");
      }
      return json(route, { access_token: "sahte-erisim-jetonu", token_type: "bearer" });
    }

    if (path === "/auth/logout" && method === "POST") {
      state.user = null;
      return route.fulfill({ status: 204 });
    }

    if (path === "/auth/sifre-sifirlama/istek" && method === "POST") {
      return json(
        route,
        { detail: "E-posta adresiniz kayıtlıysa şifre sıfırlama bağlantısı gönderildi." },
        202,
      );
    }

    if (path === "/auth/sifre-sifirlama/onay" && method === "POST") {
      return json(route, { detail: "Şifreniz güncellendi." }, 200);
    }

    if (path === "/me" && method === "GET") {
      if (!state.user) return json(route, { detail: "Oturum gerekli." }, 401);
      return json(route, state.user);
    }

    if (path === "/me" && method === "PATCH") {
      if (!state.user) return json(route, { detail: "Oturum gerekli." }, 401);
      const body = request.postDataJSON() as {
        ad_soyad: string;
        eposta: string;
        dogum_yili: number | null;
      };
      state.user = {
        ...state.user,
        ad_soyad: body.ad_soyad,
        eposta: body.eposta,
        dogum_yili: body.dogum_yili ?? state.user.dogum_yili,
      };
      return json(route, state.user);
    }

    if (path === "/me/veriler" && method === "GET") {
      if (!state.user) return json(route, { detail: "Oturum gerekli." }, 401);
      return json(route, {
        hesap: state.user,
        ilerlemeler: [{ ders_id: 1, durum: state.lessonState }],
        denemeler: [],
      });
    }

    if (path === "/me/silme-talebi" && method === "POST") {
      if (!state.user) return json(route, { detail: "Oturum gerekli." }, 401);
      state.user = null;
      return json(route, { silme_zamani: "2027-01-22T12:00:00Z" });
    }

    if (path === "/moduller" && method === "GET") {
      const level = url.searchParams.get("seviye");
      const all = [
        {
          modul_id: 1,
          baslik: "Prompt Mühendisliğine Giriş",
          aciklama: "Görev, bağlam, kısıt ve biçim bileşenleriyle etkili prompt yazma.",
          seviye: "baslangic",
        },
        {
          modul_id: 2,
          baslik: "Eleştirel Çıktı Değerlendirme",
          aciklama: "Yapay zekâ yanıtlarını doğrulama ve kaynak kontrolü.",
          seviye: "orta",
        },
      ];
      return json(route, level ? all.filter((item) => item.seviye === level) : all);
    }

    if (path === "/moduller/1" && method === "GET") {
      return json(route, {
        modul_id: 1,
        baslik: "Prompt Mühendisliğine Giriş",
        aciklama: "Görev, bağlam, kısıt ve biçim bileşenleriyle etkili prompt yazma.",
        seviye: "baslangic",
        dersler: [
          { ders_id: 1, baslik: "Promptun Dört Parçası", sure_dk: 10 },
          { ders_id: 2, baslik: "Kişisel Verileri Korumak", sure_dk: 8 },
        ],
      });
    }

    if (path === "/dersler/1" && method === "GET") {
      return json(route, {
        ders_id: 1,
        modul_id: 1,
        baslik: "Promptun Dört Parçası",
        sure_dk: 10,
        icerik: "İyi bir prompt dört temel parçadan oluşur: görev, bağlam, kısıt ve çıktı biçimi.",
        gorsel_yolu: "/ders-gorselleri/promptun-dort-parcasi.png",
        gorsel_alternatif_metni: "Promptun dört parçası diyagramı: görev, bağlam, kısıt ve biçim.",
        alistirmalar: [
          {
            alistirma_id: 1,
            gorev_metni: "Okul bilim kulübü için su tasarrufu duyurusu yazdıran prompt hazırlayın.",
            zorluk: 2,
            azami_puan: 100,
          },
        ],
      });
    }

    if (path === "/dersler/1/ilerleme" && method === "PUT") {
      state.lessonState = "devam";
      return json(route, {
        ders_id: 1,
        baslik: "Promptun Dört Parçası",
        durum: state.lessonState,
      });
    }

    if (path === "/alistirmalar/1" && method === "GET") {
      return json(route, {
        alistirma_id: 1,
        ders_id: 1,
        gorev_metni: "Okul bilim kulübü için su tasarrufu duyurusu yazdıran prompt hazırlayın.",
        zorluk: 2,
        azami_puan: 100,
        kriterler: [
          {
            anahtar: "gorev",
            ad: "Görev netliği",
            aciklama: "İstenen eylem açıkça belirtilmelidir.",
            agirlik: 50,
          },
          {
            anahtar: "bicim",
            ad: "Çıktı biçimi",
            aciklama: "Hedef kitle ve uzunluk kısıtı yer almalıdır.",
            agirlik: 50,
          },
        ],
      });
    }

    if (path === "/alistirmalar/1/deneme-hakki" && method === "GET") {
      return json(route, {
        kalan_hak: state.remainingQuota,
        yenilenme_zamani: "2026-12-24T00:00:00Z",
      });
    }

    if (path === "/alistirmalar/1/denemeler" && method === "POST") {
      if (state.forceRateLimit) {
        return json(route, { detail: "Hız sınırı aşıldı." }, 429);
      }
      state.remainingQuota = Math.max(0, state.remainingQuota - 1);
      return json(
        route,
        {
          deneme_id: 501,
          puan: 85,
          olcutler: [
            { anahtar: "gorev", gerekce: "Görev açık ve doğrudan ifade edilmiş." },
            { anahtar: "bicim", gerekce: "Hedef kitle ve madde sınırı belirtilmiş." },
          ],
          ornek_sonuc: false,
          kalan_hak: state.remainingQuota,
          yenilenme_zamani: "2026-12-24T00:00:00Z",
        },
        201,
      );
    }

    if (path === "/denemeler/501/itiraz" && method === "PUT") {
      state.appealedIds.push(501);
      return route.fulfill({ status: 204 });
    }

    if (path === "/kutuphane/kategoriler" && method === "GET") {
      return json(route, [
        { kategori_id: 1, ad: "Eğitim" },
        { kategori_id: 2, ad: "Özetleme" },
      ]);
    }

    if (path === "/kutuphane/promptlar" && method === "GET") {
      const q = (url.searchParams.get("q") ?? "").toLowerCase();
      const cat = url.searchParams.get("kategori_id");
      const published = state.prompts.filter((p) => {
        if (p.durum !== "yayinda") return false;
        if (cat && String(p.kategori_id) !== cat) return false;
        if (q && !`${p.baslik} ${p.metin}`.toLowerCase().includes(q)) return false;
        return true;
      });
      return json(route, {
        kayitlar: published.map(({ prompt_id, baslik, kategori_id }) => ({
          prompt_id,
          baslik,
          kategori_id,
        })),
        sonraki_sayfa: false,
      });
    }

    if (path === "/kutuphane/promptlar" && method === "POST") {
      const body = request.postDataJSON() as {
        baslik: string;
        metin: string;
        kategori_id: number;
      };
      const nextId = state.prompts.length + 1;
      const created = {
        prompt_id: nextId,
        baslik: body.baslik,
        metin: body.metin,
        kategori_id: body.kategori_id,
        durum: "beklemede" as const,
        gerekce: null,
        ortalama: null,
        oy_sayisi: 0,
        yorumlar: [],
        tarama_uyarisi: false,
        sikayetler: [],
      };
      state.prompts.push(created);
      return json(
        route,
        {
          prompt_id: created.prompt_id,
          baslik: created.baslik,
          kategori_id: created.kategori_id,
          durum: created.durum,
          gerekce: null,
        },
        201,
      );
    }

    const promptMatch = path.match(/^\/kutuphane\/promptlar\/(\d+)$/);
    if (promptMatch && method === "GET") {
      const id = Number(promptMatch[1]);
      const found = state.prompts.find((p) => p.prompt_id === id && p.durum === "yayinda");
      if (!found) return json(route, { detail: "Bulunamadı." }, 404);
      return json(route, found);
    }

    const rateMatch = path.match(/^\/kutuphane\/promptlar\/(\d+)\/puan$/);
    if (rateMatch && method === "PUT") {
      const id = Number(rateMatch[1]);
      const body = request.postDataJSON() as { puan: number; yorum: string | null };
      const found = state.prompts.find((p) => p.prompt_id === id);
      if (found) {
        found.oy_sayisi += 1;
        found.ortalama = body.puan;
        if (body.yorum) found.yorumlar.push(body.yorum);
        return json(route, { ortalama: found.ortalama, oy_sayisi: found.oy_sayisi });
      }
      return json(route, { detail: "Bulunamadı." }, 404);
    }

    const reportMatch = path.match(/^\/kutuphane\/promptlar\/(\d+)\/sikayet$/);
    if (reportMatch && method === "PUT") {
      return route.fulfill({ status: 204 });
    }

    if (path === "/kutuphane/paylasimlarim" && method === "GET") {
      return json(
        route,
        state.prompts.map(({ prompt_id, baslik, kategori_id, durum, gerekce }) => ({
          prompt_id,
          baslik,
          kategori_id,
          durum,
          gerekce,
        })),
      );
    }

    if (path === "/kutuphane/moderasyon" && method === "GET") {
      if (state.user?.rol !== "Yönetici") {
        return json(route, { detail: "Yetkiniz yok." }, 403);
      }
      return json(
        route,
        state.prompts
          .filter((p) => p.durum === "beklemede")
          .map(({ prompt_id, baslik, kategori_id, metin, durum, tarama_uyarisi, sikayetler }) => ({
            prompt_id,
            baslik,
            kategori_id,
            metin,
            durum,
            tarama_uyarisi,
            sikayetler,
          })),
      );
    }

    const modMatch = path.match(/^\/kutuphane\/moderasyon\/(\d+)$/);
    if (modMatch && method === "PUT") {
      const id = Number(modMatch[1]);
      const body = request.postDataJSON() as { karar: "yayinda" | "reddedildi"; gerekce: string | null };
      const found = state.prompts.find((p) => p.prompt_id === id);
      if (found) {
        found.durum = body.karar;
        found.gerekce = body.gerekce;
      }
      return route.fulfill({ status: 204 });
    }

    if (path === "/panolar/ogrenci" && method === "GET") {
      return json(route, {
        toplam_puan: 85,
        moduller: [
          {
            modul_id: 1,
            baslik: "Prompt Mühendisliğine Giriş",
            yuzde: 50,
            dersler: [
              { ders_id: 1, baslik: "Promptun Dört Parçası", durum: "tamamlandi" },
              { ders_id: 2, baslik: "Kişisel Verileri Korumak", durum: "baslamadi" },
            ],
          },
        ],
        rozetler: [{ rozet_id: 1, ad: "İlk Adım", aciklama: "İlk alıştırmayı tamamladı." }],
        denemeler: [
          {
            deneme_id: 501,
            alistirma_id: 1,
            prompt_metni: "Su tasarrufu için 3 maddelik duyuru yaz.",
            skor: 85,
            geri_bildirim: JSON.stringify({
              olcutler: [{ anahtar: "gorev", gerekce: "Görev açık." }],
            }),
            ornek_sonuc: false,
            deneme_tarihi: "2026-12-23T10:00:00Z",
            itiraz_zamani: null,
          },
        ],
      });
    }

    if (path === "/panolar/egitmen" && method === "GET") {
      return json(route, [
        {
          alistirma_id: 1,
          ders_basligi: "Promptun Dört Parçası",
          gorev_metni: "Okul bilim kulübü için su tasarrufu duyurusu yazdıran prompt hazırlayın.",
          ortalama_skor: 81.5,
          tamamlanma_yuzdesi: 80,
          ogrenci_sayisi: 12,
        },
      ]);
    }

    if (path === "/panolar/yonetici" && method === "GET") {
      return json(route, {
        hesap_sayisi: 15,
        bugunku_deneme: 24,
        bugunku_yz_istegi: 28,
        bugunku_yz_belirteci: 4200,
        hesaplar: [
          { kullanici_id: 101, ad_soyad: "Sahte Öğrenci", rol: "Öğrenci", aktif: true },
          { kullanici_id: 303, ad_soyad: "Sahte Yönetici", rol: "Yönetici", aktif: true },
        ],
        sonraki_sayfa: false,
      });
    }

    const adminPatchMatch = path.match(/^\/panolar\/yonetici\/hesaplar\/(\d+)$/);
    if (adminPatchMatch && method === "PATCH") {
      const id = Number(adminPatchMatch[1]);
      const body = request.postDataJSON() as { rol?: string; etkisizlestir?: boolean };
      return json(route, {
        kullanici_id: id,
        ad_soyad: "Sahte Öğrenci",
        rol: body.rol ?? "Öğrenci",
        aktif: !body.etkisizlestir,
      });
    }

    return json(route, { detail: `Beklenmeyen test yolu: ${method} ${path}` }, 404);
  });

  return state;
}

export async function expectNoWcagViolations(page: Page, contextName: string): Promise<void> {
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .analyze();
  expect(
    results.violations,
    `${contextName} sayfasında WCAG 2.1 AA ihlali tespit edildi: ${JSON.stringify(
      results.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length })),
    )}`,
  ).toEqual([]);
}
