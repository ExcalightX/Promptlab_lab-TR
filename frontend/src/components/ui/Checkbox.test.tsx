import { fireEvent, render, screen } from "@testing-library/react";
import { runAxe } from "../../test-axe";
import { Checkbox } from "./Checkbox";

describe("Checkbox", () => {
  it("önceden işaretli gelmez ve etiketle değişir", () => {
    render(<Checkbox id="kvkk" label="Açık rıza metnini kabul ediyorum." />);
    const box = screen.getByLabelText("Açık rıza metnini kabul ediyorum.");
    expect(box).not.toBeChecked();
    fireEvent.click(box);
    expect(box).toBeChecked();
  });

  it("hatayı aria-invalid ve aria-describedby ile bağlar", () => {
    render(
      <Checkbox
        id="kvkk"
        label="Açık rıza metnini kabul ediyorum."
        error="Devam etmek için açık rıza kutusunu işaretleyin."
      />,
    );
    const box = screen.getByLabelText("Açık rıza metnini kabul ediyorum.");
    expect(box).toHaveAttribute("aria-invalid", "true");
    expect(box).toHaveAttribute("aria-describedby", "kvkk-error");
  });

  it("axe ihlali yoktur", async () => {
    const { container } = render(
      <Checkbox id="onay" label="Veli veya vasimin onayını aldığımı beyan ederim." />,
    );
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
