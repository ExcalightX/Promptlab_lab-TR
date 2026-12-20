import { axe } from "vitest-axe";

export async function runAxe(container: Element) {
  return axe(container, {
    rules: {
      // jsdom canvas desteklemez; kontrast src/design/contrast.test.ts ile denetlenir.
      "color-contrast": { enabled: false },
    },
  });
}
