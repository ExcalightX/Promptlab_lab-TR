import { render, screen } from "@testing-library/react";
import { ErrorBoundary } from "./ErrorBoundary";

function Boom(): never {
  throw new Error("teknik ayrıntı sızmamalı");
}

describe("ErrorBoundary", () => {
  it("beklenmeyen hatada Türkçe sade mesaj gösterir", () => {
    const spy = vi.spyOn(console, "error").mockImplementation(() => undefined);
    render(
      <ErrorBoundary>
        <Boom />
      </ErrorBoundary>,
    );

    expect(screen.getByRole("heading", { name: "Bir sorun oluştu" })).toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Beklenmeyen bir hata oluştu. Lütfen sayfayı yenileyip tekrar deneyin.",
    );
    expect(screen.queryByText("teknik ayrıntı sızmamalı")).not.toBeInTheDocument();
    spy.mockRestore();
  });
});
