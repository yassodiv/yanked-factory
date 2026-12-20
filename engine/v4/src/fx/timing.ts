/** Plain numbers of the story events. */
export type FxKind = 'appear' | 'drop';
/** Height above the ground (metres) and the size sideways and upwards. */
export type FxState = { y: number; sx: number; sy: number };

const POP = 10; // frames
/** Frames a drop falls. The thump in engine/sketch.py comes 10 frames into the beat too. */
export const LAND = 10;
const SQUASH = 9;
const FROM = 5; // metres, above the top of the picture

/** How an event looks at frame f: it starts at f0 and is gone from f1 on unless it stays. Null = not there. */
export const fxAt = (kind: FxKind, f: number, f0: number, f1: number, stay: boolean): FxState | null => {
  if (f < f0 || (f >= f1 && !stay)) return null;
  const n = f - f0;
  if (kind === 'appear') {
    const p = Math.min(1, (n + 1) / POP) - 1;
    const s = 1 + 2.7 * p ** 3 + 1.7 * p ** 2; // past full size, then back
    return { y: 0, sx: s, sy: s };
  }
  if (n < LAND) return { y: FROM * (1 - (n / LAND) ** 2), sx: 0.94, sy: 1.08 };
  const p = Math.min(1, (n - LAND) / SQUASH);
  const k = p < 1 ? 0.26 * Math.sin(Math.PI * Math.sqrt(p)) : 0;
  return { y: 0, sx: 1 + k * 0.6, sy: 1 - k };
};
