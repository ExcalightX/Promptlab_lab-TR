import type { Config } from "tailwindcss";
import { borderRadius, boxShadow, colors, fontFamily, fontSize, spacing } from "./src/design/tokens";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        white: colors.white,
        primary: colors.primary,
        neutral: colors.neutral,
        success: colors.success,
        warning: colors.warning,
        danger: colors.danger,
      },
      fontFamily: {
        sans: [fontFamily.sans],
      },
      fontSize,
      spacing,
      borderRadius,
      boxShadow,
    },
  },
  plugins: [],
} satisfies Config;
