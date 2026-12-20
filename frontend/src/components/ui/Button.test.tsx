import { fireEvent, render, screen } from "@testing-library/react";
import { runAxe } from "../../test-axe";
import { Button } from "./Button";

describe("Button", () => {
  it("tıklanınca eylemi çalıştırır", () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Kaydet</Button>);
    fireEvent.click(screen.getByRole("button", { name: "Kaydet" }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("disabled iken tıklanamaz", () => {
    const onClick = vi.fn();
    render(
      <Button disabled onClick={onClick}>
        Kaydet
      </Button>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Kaydet" }));
    expect(onClick).not.toHaveBeenCalled();
    expect(screen.getByRole("button", { name: "Kaydet" })).toBeDisabled();
  });

  it("loading iken meşgul ve devre dışıdır", () => {
    render(<Button loading>Kaydediliyor…</Button>);
    const button = screen.getByRole("button", { name: "Kaydediliyor…" });
    expect(button).toBeDisabled();
    expect(button).toHaveAttribute("aria-busy", "true");
  });

  it.each(["primary", "secondary", "danger"] as const)(
    "%s görünümünde axe ihlali yoktur",
    async (variant) => {
      const { container } = render(<Button variant={variant}>Devam</Button>);
      expect(await runAxe(container)).toHaveNoViolations();
    },
  );
});
