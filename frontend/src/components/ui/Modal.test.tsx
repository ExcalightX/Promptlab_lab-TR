import { fireEvent, render, screen } from "@testing-library/react";
import { useState } from "react";
import { runAxe } from "../../test-axe";
import { Button } from "./Button";
import { Modal } from "./Modal";

function ModalHarness() {
  const [open, setOpen] = useState(false);
  return (
    <div>
      <Button onClick={() => setOpen(true)}>Pencereyi aç</Button>
      <Modal open={open} title="Örnek pencere" onClose={() => setOpen(false)}>
        <p>İçerik metni</p>
        <Button>İlk eylem</Button>
        <Button variant="secondary">İkinci eylem</Button>
      </Modal>
    </div>
  );
}

describe("Modal", () => {
  it("açıkken dialog niteliklerini taşır", () => {
    render(
      <Modal open title="Onay" onClose={() => undefined}>
        <p>Devam edilsin mi?</p>
      </Modal>,
    );

    const dialog = screen.getByRole("dialog", { name: "Onay" });
    expect(dialog).toHaveAttribute("aria-modal", "true");
    expect(dialog).toHaveAttribute("aria-labelledby");
  });

  it("odağı içeride tutar, Esc ile kapanır ve odağı tetikleyiciye döndürür", () => {
    render(<ModalHarness />);
    const trigger = screen.getByRole("button", { name: "Pencereyi aç" });
    trigger.focus();
    fireEvent.click(trigger);

    const dialog = screen.getByRole("dialog", { name: "Örnek pencere" });
    const closeButton = screen.getByRole("button", { name: "Kapat" });
    const lastButton = screen.getByRole("button", { name: "İkinci eylem" });

    expect(dialog.contains(document.activeElement)).toBe(true);

    lastButton.focus();
    fireEvent.keyDown(document, { key: "Tab" });
    expect(document.activeElement).toBe(closeButton);

    closeButton.focus();
    fireEvent.keyDown(document, { key: "Tab", shiftKey: true });
    expect(document.activeElement).toBe(lastButton);

    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(document.activeElement).toBe(trigger);
  });

  it("açıkken arka plan kaydırmasını kilitler", () => {
    const { rerender } = render(
      <Modal open title="Kilit" onClose={() => undefined}>
        <p>İçerik</p>
      </Modal>,
    );
    expect(document.body.style.overflow).toBe("hidden");

    rerender(
      <Modal open={false} title="Kilit" onClose={() => undefined}>
        <p>İçerik</p>
      </Modal>,
    );
    expect(document.body.style.overflow).not.toBe("hidden");
  });

  it("axe ihlali yoktur", async () => {
    const { container } = render(
      <Modal open title="Erişilebilir pencere" onClose={() => undefined}>
        <p>Kısa açıklama</p>
      </Modal>,
    );
    expect(await runAxe(container)).toHaveNoViolations();
  });
});
