import { render, screen } from "@testing-library/react";
import App from "./App";

describe("App", () => {
  it("proje adını ana başlık olarak gösterir", () => {
    render(<App />);
    expect(screen.getByRole("heading", { level: 1, name: "promptlab_TR" })).toBeInTheDocument();
  });

  it("sayfada tek bir ana içerik alanı bulunur", () => {
    render(<App />);
    expect(screen.getAllByRole("main")).toHaveLength(1);
  });
});
