export const colors = {
  white: "#ffffff",
  primary: {
    50: "#f3f2fc",
    100: "#e4e2f8",
    200: "#c9c5f1",
    300: "#a39ce6",
    400: "#6f64d4",
    500: "#3b2fb5",
    600: "#32289a",
    700: "#2a227f",
    800: "#221c66",
    900: "#1b164f",
    950: "#110e33",
  },
  neutral: {
    50: "#f9fafb",
    100: "#f3f4f6",
    200: "#e5e7eb",
    300: "#d1d5db",
    400: "#9ca3af",
    500: "#6b7280",
    600: "#4b5563",
    700: "#374151",
    800: "#1f2937",
    900: "#111827",
    950: "#030712",
  },
  success: {
    50: "#f0fdf4",
    100: "#dcfce7",
    700: "#14532d",
    800: "#166534",
    900: "#14532d",
  },
  warning: {
    50: "#fffbeb",
    100: "#fef3c7",
    800: "#92400e",
    900: "#78350f",
  },
  danger: {
    50: "#fef2f2",
    100: "#fee2e2",
    700: "#9b1c1c",
    800: "#7f1d1d",
    900: "#7f1d1d",
  },
} as const;

export const fontFamily = {
  sans: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
} as const;

export const fontSize: Record<string, [string, { lineHeight: string }]> = {
  sm: ["0.875rem", { lineHeight: "1.5" }],
  base: ["1rem", { lineHeight: "1.6" }],
  lg: ["1.125rem", { lineHeight: "1.6" }],
  xl: ["1.25rem", { lineHeight: "1.5" }],
  "2xl": ["1.5rem", { lineHeight: "1.4" }],
  "3xl": ["1.875rem", { lineHeight: "1.3" }],
};

export const spacing = {
  18: "4.5rem",
  22: "5.5rem",
} as const;

export const borderRadius = {
  sm: "0.25rem",
  md: "0.375rem",
  lg: "0.5rem",
} as const;

export const boxShadow = {
  sm: "0 1px 2px 0 rgb(17 24 39 / 0.08)",
  md: "0 4px 12px 0 rgb(17 24 39 / 0.12)",
} as const;

export type ContrastPair = {
  name: string;
  foreground: string;
  background: string;
  minRatio: number;
};

export const textContrastPairs: ContrastPair[] = [
  { name: "gövde metni / beyaz", foreground: colors.neutral[900], background: colors.white, minRatio: 4.5 },
  { name: "ikincil metin / beyaz", foreground: colors.neutral[700], background: colors.white, minRatio: 4.5 },
  { name: "gövde metni / nötr 50", foreground: colors.neutral[900], background: colors.neutral[50], minRatio: 4.5 },
  { name: "başlık / beyaz", foreground: colors.primary[700], background: colors.white, minRatio: 4.5 },
  { name: "bağlantı / beyaz", foreground: colors.primary[700], background: colors.white, minRatio: 4.5 },
  { name: "birincil düğme", foreground: colors.white, background: colors.primary[600], minRatio: 4.5 },
  { name: "birincil düğme hover", foreground: colors.white, background: colors.primary[700], minRatio: 4.5 },
  { name: "ikincil düğme", foreground: colors.primary[800], background: colors.white, minRatio: 4.5 },
  { name: "tehlike düğmesi", foreground: colors.white, background: colors.danger[700], minRatio: 4.5 },
  { name: "hata metni / beyaz", foreground: colors.danger[800], background: colors.white, minRatio: 4.5 },
  { name: "hata metni / tehlike 50", foreground: colors.danger[800], background: colors.danger[50], minRatio: 4.5 },
  { name: "başarı metni / beyaz", foreground: colors.success[800], background: colors.white, minRatio: 4.5 },
  { name: "başarı metni / başarı 50", foreground: colors.success[800], background: colors.success[50], minRatio: 4.5 },
  { name: "uyarı metni / uyarı 50", foreground: colors.warning[900], background: colors.warning[50], minRatio: 4.5 },
  { name: "uyarı metni / beyaz", foreground: colors.warning[900], background: colors.white, minRatio: 4.5 },
  { name: "birincil metin / birincil 50", foreground: colors.primary[800], background: colors.primary[50], minRatio: 4.5 },
  { name: "kenarlık metni değil ama etiket / nötr 100", foreground: colors.neutral[800], background: colors.neutral[100], minRatio: 4.5 },
];

export const largeTextContrastPairs: ContrastPair[] = [
  { name: "büyük başlık / beyaz", foreground: colors.primary[600], background: colors.white, minRatio: 3 },
];

export const focusContrastPairs: ContrastPair[] = [
  { name: "odak halkası / beyaz", foreground: colors.primary[600], background: colors.white, minRatio: 3 },
  { name: "odak halkası / nötr 50", foreground: colors.primary[600], background: colors.neutral[50], minRatio: 3 },
  { name: "odak halkası / birincil düğme", foreground: colors.white, background: colors.primary[600], minRatio: 3 },
  { name: "odak halkası / tehlike düğmesi", foreground: colors.white, background: colors.danger[700], minRatio: 3 },
];
