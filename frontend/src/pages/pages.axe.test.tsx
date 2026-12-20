import { screen } from "@testing-library/react";
import App from "../App";
import { jsonResponse, mockAnonymousFetch, renderApp } from "../test-utils";
import { runAxe } from "../test-axe";

function mockAuthenticatedFetch(): void {
  vi.mocked(fetch).mockImplementation(async (input) => {
    const url = String(input);
    if (url.endsWith("/auth/refresh")) {
      return jsonResponse({ access_token: "sahte-erisim-jetonu", token_type: "bearer" });
    }
    if (url.endsWith("/me")) {
      return jsonResponse({
        kullanici_id: 1,
        ad_soyad: "Sahte Öğrenci",
        eposta: "sahte.ogrenci@example.com",
        dogum_yili: 2000,
        rol: "Öğrenci",
        kvkk_metin_surumu: "v1",
      });
    }
    return jsonResponse({ detail: "İşlem tamamlanamadı." }, 500);
  });
}

describe("Sayfa axe taramaları", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it.each([
    ["/", "promptlab_TR"],
    ["/kayit", "Kayıt"],
    ["/giris", "Giriş"],
    ["/sifre-sifirlama-istek", "Şifre sıfırlama"],
    ["/sifre-sifirlama?jeton=ornek-jeton", "Yeni şifre belirle"],
  ] as const)("%s sayfasında axe ihlali yoktur", async (route, heading) => {
    mockAnonymousFetch();
    const { container } = renderApp(<App />, { route });
    expect(await screen.findByRole("heading", { level: 1, name: heading })).toBeInTheDocument();
    expect(await runAxe(container)).toHaveNoViolations();
  });

  it("profil sayfasında axe ihlali yoktur", async () => {
    mockAuthenticatedFetch();
    const { container } = renderApp(<App />, { route: "/me" });
    expect(await screen.findByRole("heading", { level: 1, name: "Profilim" })).toBeInTheDocument();
    expect(await screen.findByText("Sahte Öğrenci")).toBeInTheDocument();
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
