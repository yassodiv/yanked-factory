import type { CharSpec } from './spec';

// Measures of the drawing in card pixels. Also read by the camera planner outside the browser: type imports only.
export const CARD_PX_PER_M = 220;
export const R = 80;
export const LEG = 124;
export const BODY = 112;

/** Sizes by age: overall, the head, the leg length, and how low the head hangs. Kids are small with a big head. */
const BY_AGE: Record<string, { size: number; head: number; leg: number; stoop: number }> = {
  adult: { size: 1, head: 1, leg: LEG, stoop: 0 },
  kid: { size: 0.8, head: 1.16, leg: LEG - 30, stoop: 0 },
  old: { size: 1, head: 1, leg: LEG - 8, stoop: 9 },
};
export const byAge = (spec: Pick<CharSpec, 'age'>) => BY_AGE[spec.age ?? 'adult'] ?? BY_AGE.adult;

/** The middle of the head above the ground when standing still, in metres. */
export const headHeight = (spec: Pick<CharSpec, 'age' | 'height'>) => {
  const a = byAge(spec);
  return ((spec.height ?? 1) * a.size * (a.leg + BODY + 66 + R * (a.head - 1) - a.stoop)) / CARD_PX_PER_M;
};
