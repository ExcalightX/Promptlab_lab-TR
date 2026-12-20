const HEX_COLOR = /^#([0-9a-fA-F]{6})$/;

export const NORMAL_TEXT_MIN_CONTRAST = 4.5;
export const LARGE_TEXT_MIN_CONTRAST = 3;
export const FOCUS_RING_MIN_CONTRAST = 3;

function channelToLinear(channel: number): number {
  const scaled = channel / 255;
  return scaled <= 0.03928 ? scaled / 12.92 : ((scaled + 0.055) / 1.055) ** 2.4;
}

export function parseHexColor(hex: string): { r: number; g: number; b: number } {
  const match = HEX_COLOR.exec(hex);
  if (!match?.[1]) {
    throw new Error(`Geçersiz renk kodu: ${hex}`);
  }
  const value = match[1];
  return {
    r: Number.parseInt(value.slice(0, 2), 16),
    g: Number.parseInt(value.slice(2, 4), 16),
    b: Number.parseInt(value.slice(4, 6), 16),
  };
}

export function relativeLuminance(hex: string): number {
  const { r, g, b } = parseHexColor(hex);
  return 0.2126 * channelToLinear(r) + 0.7152 * channelToLinear(g) + 0.0722 * channelToLinear(b);
}

export function contrastRatio(foreground: string, background: string): number {
  const first = relativeLuminance(foreground);
  const second = relativeLuminance(background);
  const lighter = Math.max(first, second);
  const darker = Math.min(first, second);
  return (lighter + 0.05) / (darker + 0.05);
}
