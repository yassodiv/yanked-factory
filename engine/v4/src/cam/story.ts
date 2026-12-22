// Shots for narrated story reels: around a big hero (or a person, or the world) in an open set. Opt-in: only beats
// that name one of these cameras, and narrator lines with the camera on auto, get them (planCamera in plan.ts).
// Pure, like plan.ts: Node reads it directly.
import type { V3 } from './plan.ts';

/** What a story shot is about: a ground point, a size, and where on it to look from a camera position. */
export type Subject = {
  /** Where it stands at the start of the shot (y = 0). */
  p: V3;
  /** Height and width as drawn (metres). */
  h: number;
  w: number;
  /** The face (or the middle of the head) as seen from a camera there. */
  face: (cam: V3) => V3;
  /** A low part (the front wheel or leg) as seen from a camera there. */
  low: (cam: V3) => V3;
  /** The low part is a wheel (worth a close look while it turns; a leg up close is not). */
  wheel?: boolean;
  /** The way it goes, on the ground. */
  heading: [number, number];
  /** Metres it moves during the shot. */
  moves: number;
  /** Ground points the wide high shots (aerial, top, the end of crane) also keep in the picture: the people on
   * stage and the props near the hero (review fix 2026-12-22: those shots framed the hero alone, so the bench and
   * Brock the narration talked about fell out). Missing or empty = the hero alone, as before. */
  near?: V3[];
};

/** A camera key before the planner adds the focus. up: only shots that look steeply down set their own. */
export type RawKey = { pos: V3; target: V3; fovV: number; ap: number; up?: V3 };
export type StoryIdea = {
  /** A moving shot that may hold up to 6 s (narrator lines that show nobody); the others stay 1.3-4 s. */
  long?: boolean;
  /** How much of the gap the camera closes each 1/30 s when the subject moves (smaller = further behind). */
  lag: number;
  /** Ease in and out over the shot instead of a steady drift. */
  ease: boolean;
  make: (s: Subject, side: -1 | 1, n: number) => { keys: RawKey[]; focus: V3 };
};

const DEG = Math.PI / 180;
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** The distance at which a w x h box fills about 80 % of a 9:16 picture with this vertical field of view. */
export const fitDist = (fovV: number, w: number, h: number) => {
  const tv = Math.tan((fovV * DEG) / 2);
  return Math.max((w * 0.62) / (tv * (9 / 16)), (h * 0.62) / tv);
};

/** What the wide high shots frame: the hero with the near points round it. c = the middle on the ground, w = the
 * box's larger side (it is seen from any angle round), h = the hero's height. Points further than 14 m are left out. */
export const groupOf = (s: Subject): { c: V3; w: number; h: number } => {
  const pts = (s.near ?? []).filter((q) => Math.hypot(q[0] - s.p[0], q[2] - s.p[2]) <= 14);
  if (!pts.length) return { c: s.p, w: s.w, h: s.h };
  const xs = [s.p[0] - s.w / 2, s.p[0] + s.w / 2, ...pts.flatMap((q) => [q[0] - 0.6, q[0] + 0.6])];
  const zs = [s.p[2] - s.w / 4, s.p[2] + s.w / 4, ...pts.flatMap((q) => [q[2] - 0.6, q[2] + 0.6])];
  const [x0, x1, z0, z1] = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
  return { c: [(x0 + x1) / 2, 0, (z0 + z1) / 2], w: Math.max(s.w, x1 - x0, z1 - z0), h: s.h };
};

/** A point horiz metres from c on the ground, ang degrees round from the camera side (+z), at height y. */
const around = (c: V3, ang: number, horiz: number, y: number): V3 => [c[0] + Math.sin(ang * DEG) * horiz, y, c[2] + Math.cos(ang * DEG) * horiz];
/** A key looking down at tgt from l metres away, pitch degrees below level. */
const down = (tgt: V3, ang: number, pitch: number, l: number, fovV: number, ap: number): RawKey => ({
  pos: around(tgt, ang, l * Math.cos(pitch * DEG), tgt[1] + l * Math.sin(pitch * DEG)), target: tgt, fovV, ap,
});
/** Level ahead of a steep camera, so "up" in the picture is the way it looks even almost straight down. */
const upOf = (k: RawKey): RawKey => {
  const [dx, dz] = [k.target[0] - k.pos[0], k.target[2] - k.pos[2]];
  const l = Math.hypot(dx, dz) || 1;
  return { ...k, up: [dx / l, 0, dz / l] };
};

/** Cards are flat paintings: a steeper look than this makes them thin (they lean back at most 43 degrees). */
export const MAX_PITCH = 62;

export const STORY: Record<string, StoryIdea> = {
  // high and far back, looking down at the hero, drifting round and in
  aerial: { long: true, lag: 0.2, ease: true, make: (s, side) => {
    const g = groupOf(s);
    const tgt: V3 = [g.c[0], s.h * 0.4, g.c[2]];
    const l = Math.max(12.5, fitDist(50, g.w, s.h) * 1.25);
    return { keys: [down(tgt, side * 12, 47, l, 50, 3), down(tgt, side * 21, 45, l * 0.96, 50, 3), down(tgt, side * 30, 42, l * 0.92, 50, 3)], focus: tgt };
  } },
  // steep from above (not straight down: the cards would vanish), turning slowly
  top: { long: true, lag: 0.25, ease: true, make: (s, side) => {
    const g = groupOf(s);
    const tgt: V3 = [g.c[0], s.h * 0.3, g.c[2]];
    const l = Math.max(11, fitDist(55, g.w, s.h) * 1.2);
    return { keys: [upOf(down(tgt, side * -12, 60, l, 55, 3)), upOf(down(tgt, side * 2, MAX_PITCH, l * 0.97, 55, 3)), upOf(down(tgt, side * 16, MAX_PITCH, l * 0.94, 55, 3))], focus: tgt };
  } },
  // side-on, going along with the hero a little behind it
  track: { long: true, lag: 0.06, ease: false, make: (s, side) => {
    const [hx, hz] = s.heading;
    let n: [number, number] = [-hz, hx];
    if (n[1] < 0 || (Math.abs(n[1]) < 1e-6 && side * n[0] < 0)) n = [hz, -hx];
    const d = Math.max(5.5, fitDist(58, s.w, s.h) * 1.15);
    const y = clamp(s.h * 0.45, 1.2, 3);
    const ahead = s.moves > 0.3 ? 0.12 * d : 0;
    const tgt = (k: number): V3 => [s.p[0] + hx * (ahead + k), s.h * 0.45, s.p[2] + hz * (ahead + k)];
    const at = (k: number): V3 => [s.p[0] + n[0] * d + hx * k, y, s.p[2] + n[1] * d + hz * k];
    // standing still: a slow dolly past it
    const [a, b] = s.moves > 0.3 ? [-0.15 * d, 0.05 * d] : [-0.12 * d, 0.12 * d];
    return { keys: [{ pos: at(a), target: tgt(a * 0.3), fovV: 58, ap: 6 }, { pos: at(b), target: tgt(b * 0.3), fovV: 58, ap: 6 }], focus: tgt(0) };
  } },
  // from the ground, close, looking up: the hero towers
  lowhero: { lag: 0.35, ease: true, make: (s, side) => {
    const tgt: V3 = [s.p[0], s.h * 0.64, s.p[2]];
    const l = Math.max(2.4, s.w * 0.45 + 1.4);
    return { keys: [{ pos: around(s.p, side * 28, l, 0.4), target: tgt, fovV: 78, ap: 8 }, { pos: around(s.p, side * 20, l * 0.88, 0.35), target: tgt, fovV: 78, ap: 9 }], focus: tgt };
  } },
  // one part up close: the face, or (every other time, on something with wheels) the front wheel
  closeobj: { lag: 0.35, ease: true, make: (s, side, n) => {
    // the card turns to face the camera and its face goes with it, so the camera stands on a line from the hero's
    // middle and aims at the part as seen from there (2026-12-22: placed round the part it filmed the hero's back)
    const part = n % 2 && s.wheel ? s.low : s.face;
    const key = (ang: number, l: number): RawKey => {
      const pt = part(around(s.p, ang, 2, s.h * 0.5));
      const off = Math.hypot(pt[0] - s.p[0], pt[2] - s.p[2]);
      return { pos: around(s.p, ang, Math.max(Math.sqrt(Math.max(0, l * l - off * off)), off * 1.1), Math.max(0.3, pt[1] + 0.1)), target: pt, fovV: 52, ap: 12 };
    };
    const [a, b] = [key(side * 18, 1.95), key(side * 10, 1.65)];
    return { keys: [a, b], focus: b.target };
  } },
  // round the hero, about 40 degrees
  orbithero: { long: true, lag: 0.3, ease: true, make: (s, side) => {
    const tgt: V3 = [s.p[0], s.h * 0.48, s.p[2]];
    const l = Math.max(6, fitDist(60, s.w, s.h) * 1.1);
    const y = clamp(s.h * 0.5, 1.4, 3.2);
    return { keys: [-22, -11, 0, 11, 22].map((a) => ({ pos: around(tgt, side * a, l, y), target: tgt, fovV: 60, ap: 6 })), focus: tgt };
  } },
  // from half a metre up to about 8 m: the world opens round the hero
  crane: { long: true, lag: 0.25, ease: true, make: (s, side) => {
    const l = Math.max(5, fitDist(62, s.w, s.h));
    const t0: V3 = [s.p[0], s.h * 0.5, s.p[2]];
    // it ends on the hero and what is near it (the same as the hero alone without near points)
    const g = groupOf(s);
    const l1 = Math.max(l + 3, fitDist(56, g.w, s.h) * 0.9);
    const t1: V3 = [g.c[0], s.h * 0.32, g.c[2]];
    return { keys: [
      { pos: around(s.p, side * 12, l, 0.5), target: t0, fovV: 62, ap: 7 },
      { pos: around(s.p, side * 16, l + 1.5, 3.6), target: [s.p[0], s.h * 0.42, s.p[2]], fovV: 60, ap: 5 },
      { pos: around(g.c, side * 20, l1, 8), target: t1, fovV: 56, ap: 4 },
    ], focus: t1 };
  } },
};

/** Narrator lines with the camera on auto go through these in turn ('track' only while the subject moves). */
export const STORY_AUTO = ['aerial', 'lowhero', 'orbithero', 'closeobj', 'crane', 'track', 'top'];
/** A shot longer than 4 s that asked for no long shot is one of these. */
export const STORY_LONG = ['aerial', 'crane'];
