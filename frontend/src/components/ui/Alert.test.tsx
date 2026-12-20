import { render, screen } from "@testing-library/react";
import { runAxe } from "../../test-axe";
import { Alert } from "./Alert";

describe("Alert", () => {
  it("hata mesajını role=alert ile duyurur", () => {
    render(<Alert tone="error">İşlem tamamlanamadı. Lütfen tekrar deneyin.</Alert>);
    const alert = screen.getByRole("alert");
    expect(alert).toHaveAttribute("aria-live", "assertive");
    expect(alert).toHaveTextContent("İşlem tamamlanamadı. Lütfen tekrar deneyin.");
  });

  it("bilgi ve başarıyı role=status ile duyurur", () => {
    const { rerender } = render(<Alert tone="info">Kayıt tamamlandı.</Alert>);
    expect(screen.getByRole("status")).toHaveTextContent("Kayıt tamamlandı.");

    rerender(<Alert tone="success">Şifre güncellendi.</Alert>);
    expect(screen.getByRole("status")).toHaveTextContent("Şifre güncellendi.");
  });

  it("axe ihlali yoktur", async () => {
    const { container } = render(<Alert tone="error">E-posta veya şifre hatalı.</Alert>);
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
