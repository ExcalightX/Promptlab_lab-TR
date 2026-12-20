import { screen } from "@testing-library/react";
import App from "../App";
import { mockAnonymousFetch, renderApp } from "../test-utils";

describe("Korumalı rota", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("oturum yokken /me adresinden giriş sayfasına yönlendirir", async () => {
    renderApp(<App />, { route: "/me" });

    expect(await screen.findByRole("heading", { name: "Giriş" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Profilim" })).not.toBeInTheDocument();
  });
});
