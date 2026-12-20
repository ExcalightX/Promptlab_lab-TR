import { describe, expect, it } from "vitest";
import { contrastRatio } from "./contrast";
import { focusContrastPairs, largeTextContrastPairs, textContrastPairs } from "./tokens";

describe("WCAG kontrast belirteçleri", () => {
  it.each(textContrastPairs)("$name oranı en az $minRatio:1", ({ foreground, background, minRatio }) => {
    expect(contrastRatio(foreground, background)).toBeGreaterThanOrEqual(minRatio);
  });

  it.each(largeTextContrastPairs)("$name oranı en az $minRatio:1", ({ foreground, background, minRatio }) => {
    expect(contrastRatio(foreground, background)).toBeGreaterThanOrEqual(minRatio);
  });

  it.each(focusContrastPairs)("$name oranı en az $minRatio:1", ({ foreground, background, minRatio }) => {
    expect(contrastRatio(foreground, background)).toBeGreaterThanOrEqual(minRatio);
  });

  it("bilinen siyah-beyaz oranını hesaplar", () => {
    expect(contrastRatio("#000000", "#ffffff")).toBeCloseTo(21, 5);
  });
});
