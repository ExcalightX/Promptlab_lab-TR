import { render, screen } from "@testing-library/react";
import { runAxe } from "../../test-axe";
import { FormField } from "./FormField";

describe("FormField", () => {
  it("etiket ve hata metnini alanla ilişkilendirir", () => {
    render(
      <FormField id="dogum-yili" label="Doğum yılı" error="Doğum yılı geçersiz.">
        <input id="dogum-yili" aria-invalid="true" aria-describedby="dogum-yili-error" />
      </FormField>,
    );

    expect(screen.getByLabelText("Doğum yılı")).toBeInTheDocument();
    expect(screen.getByText("Doğum yılı geçersiz.")).toHaveAttribute("id", "dogum-yili-error");
  });

  it("axe ihlali yoktur", async () => {
    const { container } = render(
      <FormField id="ad" label="Ad soyad" hint="Kimlikte yazdığı gibi.">
        <input id="ad" aria-describedby="ad-hint" />
      </FormField>,
    );
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
