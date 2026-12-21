import { fireEvent, screen } from "@testing-library/react";
import App from "../App";
import { runAxe } from "../test-axe";
import { jsonResponse, renderApp } from "../test-utils";

const sampleUser = {
  ad_soyad: "Sahte Öğrenci", eposta: "ornek@example.com", kullanici_id: 1,
  dogum_yili: 2000, kvkk_metin_surumu: "v1",
};

function mockPanel(role: string) {
  vi.stubGlobal("fetch", vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input);
    if (url.endsWith("/auth/refresh")) {
      return jsonResponse({ access_token: "ornek-oturum-jetonu", token_type: "bearer" });
    }
    if (url.endsWith("/me")) return jsonResponse({ ...sampleUser, rol: role });
    if (url.endsWith("/panolar/ogrenci")) {
      return jsonResponse({
        toplam_puan: 80, rozetler: [{ rozet_id: 1, ad: "Örnek İlk Adım", aciklama: null }],
        moduller: [{ modul_id: 1, baslik: "Prompt Temelleri", yuzde: 50, dersler: [
          { ders_id: 1, baslik: "Örnek ders", durum: "tamamlandi" },
        ] }], denemeler: [],
      });
    }
    if (url.endsWith("/panolar/egitmen")) return jsonResponse([]);
    if (url.includes("/panolar/yonetici?sayfa=")) {
      return jsonResponse({
        hesap_sayisi: 3, bugunku_deneme: 2, bugunku_yz_istegi: 4,
        bugunku_yz_belirteci: 100, hesaplar: [], sonraki_sayfa: false,
      });
    }
    if (url.endsWith("/me/silme-talebi")) {
      return jsonResponse({ silme_zamani: "2027-01-20T00:00:00Z" }, 202);
    }
    return jsonResponse({}, 404);
  }));
}

describe("Panolar ve hesap işlemleri", () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each([
    ["Öğrenci", "Öğrenci panosu", "Örnek İlk Adım"],
    ["Eğitmen", "Eğitmen panosu", "Raporlanabilecek alıştırma bulunamadı."],
    ["Yönetici", "Yönetici panosu", "Bugünkü YZ istekleri"],
  ])("%s panosunu gösterir ve erişilebilirlik kurallarını karşılar", async (role, heading, content) => {
    mockPanel(role);
    const { container } = renderApp(<App />, { route: "/panom" });
    expect(await screen.findByRole("heading", { level: 1, name: heading })).toBeInTheDocument();
    expect(await screen.findByText(content)).toBeInTheDocument();
    expect(await runAxe(container)).toHaveNoViolations();
  });

  it("silme talebinden sonra oturumu kapatır ve sonucu gösterir", async () => {
    mockPanel("Öğrenci");
    const { container } = renderApp(<App />, { route: "/me/veriler" });
    const password = await screen.findByLabelText("Silme işlemi için mevcut şifre");
    expect(await runAxe(container)).toHaveNoViolations();
    fireEvent.change(password, { target: { value: "ornek-sifre" } });
    fireEvent.click(screen.getByLabelText("Hesabımın ve verilerimin silinmesini istiyorum."));
    fireEvent.click(screen.getByRole("button", { name: "Silme talebi gönder" }));
    expect(await screen.findByText(/Hesap silme talebiniz kaydedildi/)).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Profilim" })).not.toBeInTheDocument();
  });
});
