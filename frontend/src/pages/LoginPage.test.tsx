import { fireEvent, screen } from "@testing-library/react";
import App from "../App";
import { jsonResponse, mockAnonymousFetch, renderApp } from "../test-utils";

describe("Giriş sayfası", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("boş formu reddeder ve hatayı erişilebilir kılar", async () => {
    renderApp(<App />, { route: "/giris" });
    await screen.findByRole("heading", { name: "Giriş" });

    fireEvent.click(screen.getByRole("button", { name: "Giriş yap" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveAttribute("aria-live", "assertive");
    expect(alert).toHaveTextContent("E-posta adresinizi yazın.");
  });

  it("başarısız girişte genel Türkçe mesaj gösterir", async () => {
    vi.mocked(fetch).mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/auth/refresh")) {
        return jsonResponse({ detail: "Oturum yenilenemedi." }, 401);
      }
      if (url.endsWith("/auth/login")) {
        return jsonResponse({ detail: "E-posta veya şifre hatalı" }, 401);
      }
      return jsonResponse({ detail: "İşlem tamamlanamadı." }, 500);
    });

    renderApp(<App />, { route: "/giris" });
    await screen.findByRole("heading", { name: "Giriş" });

    fireEvent.change(screen.getByLabelText("E-posta"), {
      target: { value: "sahte.ogrenci@example.com" },
    });
    fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "SahteSifre10" } });
    fireEvent.click(screen.getByRole("button", { name: "Giriş yap" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("E-posta veya şifre hatalı.");
    expect(alert).not.toHaveTextContent("detail");
  });
});
