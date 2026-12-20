const HEX = /^#[0-9a-f]{6}$/i;
const parts = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
const hex = (c: number[]) => `#${c.map((v) => Math.round(Math.min(255, Math.max(0, v))).toString(16).padStart(2, '0')).join('')}`;

/** How bright a colour looks, 0-255. */
export const luma = (color: string) => {
  const [r, g, b] = parts(color);
  return 0.299 * r + 0.587 * g + 0.114 * b;
};

/** A colour as dark as the outline is lifted until the two can be told apart. Others come back unchanged. */
export const clear = (color: string, min = 61) => {
  if (!HEX.test(color) || luma(color) >= min) return color;
  const k = Math.min(2.4, min / Math.max(1, luma(color)));
  const c = parts(color).map((v) => v * k);
  const add = Math.max(0, min + 1 - luma(hex(c)));
  return hex(c.map((v) => v + add));
};

/** Mixes toward white (k > 0) or toward the violet of the shade (k < 0). */
export const tone = (color: string, k: number) => {
  if (!HEX.test(color)) return color;
  const to = k > 0 ? [255, 255, 255] : [52, 42, 92];
  return hex(parts(color).map((v, i) => v + (to[i] - v) * Math.abs(k)));
};

/** A second tone of the same cloth that still shows: darker on light cloth, lighter on dark cloth. */
export const second = (color: string) => (HEX.test(color) && luma(color) < 95 ? tone(color, 0.28) : tone(color, -0.26));
