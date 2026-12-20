import { fireEvent, screen } from "@testing-library/react";
import App from "../App";
import { mockAnonymousFetch, renderApp } from "../test-utils";

function fillValidAdultForm() {
  fireEvent.change(screen.getByLabelText("Ad soyad"), { target: { value: "Sahte Öğrenci" } });
  fireEvent.change(screen.getByLabelText("E-posta"), {
    target: { value: "sahte.ogrenci@example.com" },
  });
  fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "SahteSifre10" } });
  fireEvent.change(screen.getByLabelText("Doğum yılı"), { target: { value: "2000" } });
  fireEvent.click(screen.getByLabelText("Yukarıdaki açık rıza metnini okudum ve kabul ediyorum."));
}

describe("Kayıt sayfası", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    mockAnonymousFetch();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("kısa şifreyi reddeder ve hatayı canlı bölgede duyurur", async () => {
    renderApp(<App />, { route: "/kayit" });
    await screen.findByRole("heading", { name: "Kayıt" });

    fillValidAdultForm();
    fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "kisa" } });
    fireEvent.click(screen.getByRole("button", { name: "Kayıt ol" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveAttribute("aria-live", "assertive");
    expect(alert).toHaveTextContent("Şifre en az 10 karakter olmalı.");
    expect(screen.getByLabelText("Şifre")).toHaveAttribute("aria-invalid", "true");
  });

  it("aydınlatma ve açık rıza metinlerini kayıt formunda gösterir", async () => {
    renderApp(<App />, { route: "/kayit" });
    await screen.findByRole("heading", { name: "Kayıt" });

    expect(screen.getByRole("heading", { name: "Aydınlatma metni" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Açık rıza metni" })).toBeInTheDocument();
    expect(
      screen.getByText("Taslak metinlerdir. Yayına çıkmadan hukuk danışmanlığı gerekir."),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Yukarıdaki açık rıza metnini okudum ve kabul ediyorum.")).not.toBeChecked();
  });

  it("KVKK onayı işaretlenmeden kaydı göndermez", async () => {
    renderApp(<App />, { route: "/kayit" });
    await screen.findByRole("heading", { name: "Kayıt" });

    fireEvent.change(screen.getByLabelText("Ad soyad"), { target: { value: "Sahte Öğrenci" } });
    fireEvent.change(screen.getByLabelText("E-posta"), {
      target: { value: "sahte.ogrenci@example.com" },
    });
    fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "SahteSifre10" } });
    fireEvent.change(screen.getByLabelText("Doğum yılı"), { target: { value: "2000" } });
    fireEvent.click(screen.getByRole("button", { name: "Kayıt ol" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Devam etmek için açık rıza kutusunu işaretleyin.",
    );
  });

  it("18 yaş altı doğum yılında veli onayı alanını gösterir", async () => {
    renderApp(<App />, { route: "/kayit" });
    await screen.findByRole("heading", { name: "Kayıt" });

    expect(
      screen.queryByLabelText(
        "Veli veya vasimin onayını aldığımı beyan ederim.",
      ),
    ).not.toBeInTheDocument();

    const underageYear = String(new Date().getFullYear() - 16);
    fireEvent.change(screen.getByLabelText("Doğum yılı"), { target: { value: underageYear } });

    expect(
      screen.getByLabelText(
        "Veli veya vasimin onayını aldığımı beyan ederim.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Veli / vasi onay beyanı" })).toBeInTheDocument();
  });

  it("18 yaş ve üzeri doğum yılında veli onayı alanını gizler", async () => {
    renderApp(<App />, { route: "/kayit" });
    await screen.findByRole("heading", { name: "Kayıt" });

    fireEvent.change(screen.getByLabelText("Doğum yılı"), { target: { value: "2000" } });

    expect(
      screen.queryByLabelText(
        "Veli veya vasimin onayını aldığımı beyan ederim.",
      ),
    ).not.toBeInTheDocument();
  });

  it("veli onayı olmadan 18 yaş altı kaydı göndermez", async () => {
    renderApp(<App />, { route: "/kayit" });
    await screen.findByRole("heading", { name: "Kayıt" });

    fillValidAdultForm();
    fireEvent.change(screen.getByLabelText("Doğum yılı"), {
      target: { value: String(new Date().getFullYear() - 16) },
    });
    fireEvent.click(screen.getByRole("button", { name: "Kayıt ol" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "18 yaş altı kayıt için veli veya vasi onayı gerekli.",
    );
  });
});
