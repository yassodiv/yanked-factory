import type { CharPart, EyeStyle } from './free.ts';

/** A character's look: today's `stick` fields plus what engine v4 adds. Every part is optional in old specs. */
type Part = { type?: string; color?: string; color2?: string };

export type CharSpec = {
  kind?: 'robot';
  head: 'round' | 'squircle' | 'rect';
  line: string;
  /** sleeves: long (the default for most tops), short, or none (bare arms: a tank top) */
  top: Part & { color: string; sleeves?: 'long' | 'short' | 'none' };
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
  /** free parts in the Things' shape format, pinned to head / face / torso / a hand / legs (char/free.ts) */
  parts?: CharPart[];
  /** eye whites, pupil colour, lids, glow, a permanent scowl (char/free.ts) */
  eye_style?: EyeStyle;
};

/** Outline navy, picked by Yasser 2026-12-20 (same as LINE in engine/v4bridge.py). */
export const LINE_DEFAULT = '#1b2a52';
