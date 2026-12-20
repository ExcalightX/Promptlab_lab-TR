import { screen } from "@testing-library/react";
import App from "./App";
import { mockAnonymousFetch, renderApp } from "./test-utils";

describe("App", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("proje adını ana başlık olarak gösterir", async () => {
    renderApp(<App />);
    expect(await screen.findByRole("heading", { level: 1, name: "promptlab_TR" })).toBeInTheDocument();
  });

  it("sayfada tek bir ana içerik alanı bulunur", async () => {
    renderApp(<App />);
    expect(await screen.findByRole("heading", { level: 1, name: "promptlab_TR" })).toBeInTheDocument();
    expect(screen.getAllByRole("main")).toHaveLength(1);
  });
});
