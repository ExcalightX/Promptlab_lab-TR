import { render, screen } from "@testing-library/react";
import { runAxe } from "../../test-axe";
import { Input } from "./Input";

describe("Input", () => {
  it("etiket, ipucu ve hatayı erişilebilir bağlar", () => {
    render(
      <Input
        id="eposta"
        label="E-posta"
        hint="Kurumsal adresinizi yazın."
        error="Geçerli bir e-posta adresi yazın."
      />,
    );

    const input = screen.getByLabelText("E-posta");
    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(input).toHaveAttribute("aria-describedby", "eposta-hint eposta-error");
    expect(screen.getByText("Kurumsal adresinizi yazın.")).toHaveAttribute("id", "eposta-hint");
    expect(screen.getByText("Geçerli bir e-posta adresi yazın.")).toHaveAttribute(
      "id",
      "eposta-error",
    );
  });

  it("axe ihlali yoktur", async () => {
    const { container } = render(<Input id="ad" label="Ad soyad" />);
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
