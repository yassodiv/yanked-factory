/** A character's look: today's `stick` fields plus what engine v4 adds. Every part is optional in old specs. */
type Part = { type?: string; color?: string; color2?: string };

export type CharSpec = {
  kind?: 'robot';
  head: 'round' | 'squircle' | 'rect';
  line: string;
  top: Part & { color: string };
  bottom?: Part;
  shoes?: Part;
  headwear?: Part;
  hair?: { style?: string; color?: string };
  build?: string;
  age?: string;
  height?: number;
  facial_hair?: string;
  glasses?: string;
  extras?: string[];
  acc_color?: string;
  eyes?: string;
  seed?: number;
};

/** Outline navy, picked by Yasser 2026-12-20 (same as LINE in engine/v4bridge.py). */
export const LINE_DEFAULT = '#1b2a52';
