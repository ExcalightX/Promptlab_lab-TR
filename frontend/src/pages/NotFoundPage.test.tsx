import { screen } from "@testing-library/react";
import App from "../App";
import { runAxe } from "../test-axe";
import { mockAnonymousFetch, renderApp } from "../test-utils";

describe("NotFoundPage (404)", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("bilinmeyen adreste anlaşılır 404 mesajı, dönüş bağlantıları gösterir ve axe ihlali yoktur", async () => {
    const { container } = renderApp(<App />, { route: "/bilinmeyen-yol" });

    expect(
      await screen.findByRole("heading", { level: 1, name: "Sayfa bulunamadı" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ana sayfaya dön" })).toHaveAttribute("href", "/");
    expect(screen.getByRole("link", { name: "Prompt kütüphanesi" })).toHaveAttribute(
      "href",
      "/kutuphane",
    );
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
