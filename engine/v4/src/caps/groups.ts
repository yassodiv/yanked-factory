/** Caption groups, the same rules as word_groups in engine/sketch.py: up to 3 words or about 15 letters, a break after . ! ? and after a comma. */
export const wordGroups = <W extends { w: string }>(words: W[], maxW = 3, maxC = 15): W[][] => {
  const len = (g: W[]) => g.map((x) => x.w).join(' ').length;
  const out: W[][] = [];
  let cur: W[] = [];
  for (const w of words) {
    if (cur.length && (cur.length >= maxW || len([...cur, w]) > maxC)) {
      out.push(cur);
      cur = [];
    }
    cur.push(w);
    if (/[.!?;:…]$/.test(w.w) || (w.w.endsWith(',') && cur.length >= 2)) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  // no lonely last word: it joins the group before when that still fits on two lines
  const [a, b] = out.slice(-2);
  if (b?.length === 1 && a.length <= 3 && !/[.!?;:…]$/.test(a.at(-1)!.w) && len([...a, ...b]) <= 22) out.splice(-2, 2, [...a, ...b]);
  return out;
};

/** Upper case, on two lines when long, broken at the space nearest the middle. */
export const wrapTitle = (title: string, width = 16): string[] => {
  const t = title.split(/\s+/).filter(Boolean).join(' ').toUpperCase();
  if (t.length <= width || !t.includes(' ')) return [t];
  const spaces = [...t].flatMap((c, i) => (c === ' ' ? [i] : []));
  const sp = spaces.reduce((a, b) => (Math.abs(b - t.length / 2) < Math.abs(a - t.length / 2) ? b : a));
  return [t.slice(0, sp), t.slice(sp + 1)];
};

/** The speaker's colour, light enough to read with a dark outline; amber when it has no real colour. */
export const bright = (hex: string): string => {
  let c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  if (c.some(Number.isNaN)) return '#ffb703';
  for (let i = 0; i < 12 && 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] < 0.55; i++) c = c.map((v) => v + (1 - v) * 0.18);
  if (Math.max(...c) - Math.min(...c) < 0.12) return '#ffb703';
  return `#${c.map((v) => Math.floor(v * 255).toString(16).padStart(2, '0')).join('')}`;
};
