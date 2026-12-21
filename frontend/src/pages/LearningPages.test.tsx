import { fireEvent, screen } from "@testing-library/react";
import App from "../App";
import { runAxe } from "../test-axe";
import { jsonResponse, mockAnonymousFetch, renderApp } from "../test-utils";

const moduleSummary = {
  modul_id: 1,
  baslik: "Prompt Temelleri",
  aciklama: "Görev tarif etmeyi öğrenin.",
  seviye: "baslangic",
};
const lessonSummary = { ders_id: 2, baslik: "Promptun dört parçası", sure_dk: 5 };
const exerciseSummary = { alistirma_id: 3, gorev_metni: "Bir görev tarif edin.", zorluk: 1 };
const imageAlt = "Görev, bağlam, kısıt ve çıktı biçimi";

const responses: Record<string, unknown> = {
  "/auth/refresh": { access_token: "sahte-erisim-jetonu", token_type: "bearer" },
  "/me": { kullanici_id: 1, ad_soyad: "Sahte Öğrenci", rol: "Öğrenci" },
  "/moduller": [moduleSummary],
  "/moduller?seviye=ileri": [],
  "/moduller/1": { ...moduleSummary, dersler: [lessonSummary] },
  "/dersler/2": {
    ...lessonSummary,
    modul_id: 1,
    icerik: "<script>Örnek metin</script>",
    gorsel_yolu: "/ders-gorselleri/promptun-dort-parcasi.png",
    gorsel_alternatif_metni: imageAlt,
    alistirmalar: [exerciseSummary],
  },
  "/alistirmalar/3/deneme-hakki": { kalan_hak: 5, yenilenme_zamani: "2026-12-23T00:00:00Z" },
  "/alistirmalar/3": {
    ...exerciseSummary,
    ders_id: 2,
    kriterler: [{ anahtar: "gorev", ad: "Görev açıklığı", aciklama: "Açık bir görev.", agirlik: 100 }],
  },
};

function mockLearningFetch() {
  vi.mocked(fetch).mockImplementation(async (input) => {
    const url = new URL(String(input), "https://ornek.invalid");
    const key = `${url.pathname.replace(/^\/api\/v1/, "")}${url.search}`;
    return key in responses
      ? jsonResponse(responses[key])
      : jsonResponse({ detail: "İçerik bulunamadı." }, 404);
  });
}

describe("Öğrenme ekranları", () => {
  beforeEach(() => vi.stubGlobal("fetch", vi.fn()));
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("seviye filtresi sonuçları ve boş durumu gösterir", async () => {
    mockLearningFetch();
    renderApp(<App />, { route: "/moduller" });
    expect(await screen.findByRole("link", { name: "Prompt Temelleri" })).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Seviye"), { target: { value: "ileri" } });
    expect(await screen.findByText("Bu seviyede yayımlanmış modül bulunamadı.")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Prompt Temelleri" })).not.toBeInTheDocument();
  });

  it("modülden derse ve alıştırmaya gider", async () => {
    mockLearningFetch();
    renderApp(<App />, { route: "/moduller" });
    fireEvent.click(await screen.findByRole("link", { name: "Prompt Temelleri" }));
    fireEvent.click(await screen.findByRole("link", { name: "Promptun dört parçası" }));
    expect(await screen.findByRole("img", { name: imageAlt })).toBeInTheDocument();
    expect(screen.getByText("<script>Örnek metin</script>")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("link", { name: "Bir görev tarif edin." }));
    expect(await screen.findByText("Görev açıklığı (%100)")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("link", { name: "Derse dön" }));
    expect(await screen.findByRole("img", { name: imageAlt })).toBeInTheDocument();
  });

  it("oturumsuz ziyaretçiyi girişe yönlendirir", async () => {
    mockAnonymousFetch();
    renderApp(<App />, { route: "/dersler/2" });
    expect(await screen.findByRole("heading", { level: 1, name: "Giriş" })).toBeInTheDocument();
    expect(vi.mocked(fetch).mock.calls.every(([input]) => !String(input).endsWith("/dersler/2"))).toBe(true);
  });

  it("bulunamayan derste anlaşılır hata gösterir", async () => {
    mockLearningFetch();
    renderApp(<App />, { route: "/dersler/99" });
    expect(await screen.findByRole("alert")).toHaveTextContent("İçerik bulunamadı.");
    expect(screen.getByRole("link", { name: "Tüm modüller" })).toBeInTheDocument();
  });

  it("prompt gönderir, gerekçeli sonucu gösterir ve itirazı kaydeder", async () => {
    mockLearningFetch();
    const fallback = vi.mocked(fetch).getMockImplementation();
    vi.mocked(fetch).mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/alistirmalar/3/denemeler")) {
        expect(JSON.parse(String(init?.body))).toEqual({ prompt: "Bir örnek görev yaz." });
        return jsonResponse({
          deneme_id: 9, puan: 80, kalan_hak: 4, ornek_sonuc: false,
          yenilenme_zamani: "2026-12-23T00:00:00Z",
          olcutler: [{ anahtar: "gorev", gerekce: "Görev açık." }],
        }, 201);
      }
      if (url.endsWith("/denemeler/9/itiraz")) {
        return new Response(null, { status: 204 });
      }
      return fallback!(input, init);
    });
    renderApp(<App />, { route: "/alistirmalar/3" });
    fireEvent.change(await screen.findByLabelText("Promptunuz"), {
      target: { value: "Bir örnek görev yaz." },
    });
    fireEvent.click(screen.getByRole("button", { name: "Gönder ve değerlendir" }));
    expect(await screen.findByText("Görev açık.")).toBeInTheDocument();
    expect(screen.getByText(/YZ tarafından üretildi/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "İtiraz et" }));
    expect(await screen.findByText("İtirazınız kaydedildi.")).toBeInTheDocument();
  });

  it.each([
    ["/moduller", "Modüller", "Prompt Temelleri"],
    ["/moduller/1", "Prompt Temelleri", "Dersler"],
    ["/dersler/2", "Promptun dört parçası", "Alıştırmalar"],
    ["/alistirmalar/3", "Alıştırma", "Değerlendirme ölçütleri"],
  ])("%s ekranında axe ihlali yoktur", async (route, heading, content) => {
    mockLearningFetch();
    const { container } = renderApp(<App />, { route });
    expect(await screen.findByText(content)).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: heading })).toBeInTheDocument();
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
