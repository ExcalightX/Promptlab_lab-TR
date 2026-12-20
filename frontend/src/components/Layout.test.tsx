import { fireEvent, screen } from "@testing-library/react";
import App from "../App";
import { mockAnonymousFetch, renderApp } from "../test-utils";

describe("Layout", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("içeriğe geç bağlantısı, ana menü ve alt bilgiyi gösterir", async () => {
    renderApp(<App />);
    await screen.findByRole("heading", { level: 1, name: "promptlab_TR" });

    expect(screen.getByRole("link", { name: "İçeriğe geç" })).toHaveAttribute("href", "#icerik");
    expect(screen.getByRole("navigation", { name: "Ana menü" })).toBeInTheDocument();
    expect(screen.getByRole("contentinfo")).toBeInTheDocument();
  });

  it("mobil menü düğmesi aria-expanded ve aria-controls kullanır", async () => {
    renderApp(<App />);
    await screen.findByRole("heading", { level: 1, name: "promptlab_TR" });

    const toggle = screen.getByRole("button", { name: "Menüyü aç" });
    const menuId = toggle.getAttribute("aria-controls");
    expect(toggle).toHaveAttribute("aria-expanded", "false");
    expect(menuId).toBeTruthy();
    expect(document.getElementById(menuId ?? "")).toBeInTheDocument();

    fireEvent.click(toggle);
    expect(screen.getByRole("button", { name: "Menüyü kapat" })).toHaveAttribute(
      "aria-expanded",
      "true",
    );

    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.getByRole("button", { name: "Menüyü aç" })).toHaveAttribute(
      "aria-expanded",
      "false",
    );
  });
});
