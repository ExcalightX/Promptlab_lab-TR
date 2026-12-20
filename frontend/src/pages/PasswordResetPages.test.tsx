import { fireEvent, screen } from "@testing-library/react";
import App from "../App";
import { mockAnonymousFetch, renderApp } from "../test-utils";

describe("Şifre sıfırlama sayfaları", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("geçersiz e-posta için erişilebilir hata gösterir", async () => {
    renderApp(<App />, { route: "/sifre-sifirlama-istek" });
    await screen.findByRole("heading", { name: "Şifre sıfırlama" });

    fireEvent.change(screen.getByLabelText("E-posta"), { target: { value: "bozuk" } });
    fireEvent.click(screen.getByRole("button", { name: "Sıfırlama bağlantısı iste" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveAttribute("aria-live", "assertive");
    expect(alert).toHaveTextContent("Geçerli bir e-posta adresi yazın.");
  });

  it("jeton yoksa sıfırlama onayında sade hata gösterir", async () => {
    renderApp(<App />, { route: "/sifre-sifirlama" });
    await screen.findByRole("heading", { name: "Yeni şifre belirle" });

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveAttribute("aria-live", "assertive");
    expect(alert).toHaveTextContent("Sıfırlama bağlantısı geçersiz veya süresi dolmuş.");
  });

  it("kısa yeni şifreyi reddeder", async () => {
    renderApp(<App />, { route: "/sifre-sifirlama?jeton=ornek-jeton" });
    await screen.findByRole("heading", { name: "Yeni şifre belirle" });

    fireEvent.change(screen.getByLabelText("Yeni şifre"), { target: { value: "kisa" } });
    fireEvent.click(screen.getByRole("button", { name: "Şifreyi güncelle" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Şifre en az 10 karakter olmalı.");
  });
});
