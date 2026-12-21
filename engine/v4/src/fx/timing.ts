/** Plain numbers of the story events. */
import { at30 } from '../time';

export type FxKind = 'appear' | 'drop';
/** Height above the ground (metres) and the size sideways and upwards. */
export type FxState = { y: number; sx: number; sy: number };

// frames at 30 fps, turned into frames at the timeline's rate by at30
const POP = 10;
/** Seconds a drop falls. The thump in engine/sketch.py comes 1/3 s into the beat too. */
export const LAND_SEC = 1 / 3;
/** Frames a drop falls at a frame rate (10 at 30 fps). */
export const landFrames = (fps = 30) => at30(10, fps);
const SQUASH = 9;
const FROM = 5; // metres, above the top of the picture

/** How an event looks at frame f (at fps): it starts at f0 and is gone from f1 on unless it stays. Null = not there. */
export const fxAt = (kind: FxKind, f: number, f0: number, f1: number, stay: boolean, fps = 30): FxState | null => {
  if (f < f0 || (f >= f1 && !stay)) return null;
  const n = f - f0;
  if (kind === 'appear') {
    const p = Math.min(1, (n + 1) / at30(POP, fps)) - 1;
    const s = 1 + 2.7 * p ** 3 + 1.7 * p ** 2; // past full size, then back
    return { y: 0, sx: s, sy: s };
  }
  const land = landFrames(fps);
  if (n < land) return { y: FROM * (1 - (n / land) ** 2), sx: 0.94, sy: 1.08 };
  const p = Math.min(1, (n - land) / at30(SQUASH, fps));
  const k = p < 1 ? 0.26 * Math.sin(Math.PI * Math.sqrt(p)) : 0;
  return { y: 0, sx: 1 + k * 0.6, sy: 1 - k };
};
