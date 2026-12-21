import { fireEvent, screen, waitFor } from "@testing-library/react";
import App from "../App";
import { runAxe } from "../test-axe";
import { jsonResponse, renderApp } from "../test-utils";

const prompt = { prompt_id: 1, baslik: "Örnek duyuru", kategori_id: 2 };

describe("Prompt kütüphanesi", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn(async (input: RequestInfo | URL) => {
      const url = new URL(String(input), "https://ornek.invalid");
      if (url.pathname.endsWith("/kategoriler")) {
        return jsonResponse([{ kategori_id: 2, ad: "Örnek kategori" }]);
      }
      if (url.pathname.endsWith("/promptlar/1")) {
        return jsonResponse({ ...prompt, metin: "Bir duyuru yaz.", yorumlar: [], ortalama: null, oy_sayisi: 0 });
      }
      if (url.pathname.endsWith("/promptlar")) {
        return jsonResponse({ kayitlar: [prompt], sonraki_sayfa: false });
      }
      return jsonResponse({}, 401);
    }));
  });

  afterEach(() => vi.unstubAllGlobals());

  it("misafir olarak arar ve kategori filtresi gönderir", async () => {
    const { container } = renderApp(<App />, { route: "/kutuphane" });
    expect(await screen.findByRole("link", { name: prompt.baslik })).toBeInTheDocument();
    expect(await screen.findByRole("option", { name: "Örnek kategori" })).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Prompt ara"), { target: { value: "duyuru" } });
    fireEvent.change(screen.getByLabelText("Kategori"), { target: { value: "2" } });
    fireEvent.click(screen.getByRole("button", { name: "Ara" }));
    await waitFor(() => expect(vi.mocked(fetch).mock.calls.some(([url]) =>
      String(url).includes("q=duyuru&kategori_id=2"))).toBe(true));
    expect(await runAxe(container)).toHaveNoViolations();
  });

  it("promptu tek tıklamayla kopyalar", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(window.navigator, "clipboard", { configurable: true, value: { writeText } });
    try {
      renderApp(<App />, { route: "/kutuphane/promptlar/1" });
      fireEvent.click(await screen.findByRole("button", { name: "Promptu kopyala" }));
      expect(await screen.findByText("Panoya kopyalandı.")).toBeInTheDocument();
      expect(writeText).toHaveBeenCalledWith("Bir duyuru yaz.");
    } finally {
      Reflect.deleteProperty(window.navigator, "clipboard");
    }
  });
});
