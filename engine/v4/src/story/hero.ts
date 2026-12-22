// The hero of a narrated story reel: one big thing in an open set (timeline.hero). Pure: the camera planner reads
// this outside the browser too, so only files without browser code, imported with the .ts ending.
import { normThing } from '../thing/spec.ts';
import type { HeroKey, HeroV4 } from '../timeline.ts';

/** The hero's height is kept between these (metres). */
export const HERO_H = [0.5, 9] as const;
/** Seconds a walk takes to get going and to stop where the path holds still. */
const RAMP = 0.45;

const num = (v: unknown, d: number) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** How much bigger than its spec the hero is drawn: h metres tall, else scale, kept inside HERO_H. */
export const heroScale = (h: HeroV4) => {
  const s = normThing(h.char).spec;
  const want = num(h.h, 0) > 0 ? num(h.h, 0) / s.size.h_m : num(h.scale, 0) > 0 ? num(h.scale, 1) : 1;
  return clamp(want, HERO_H[0] / s.size.h_m, HERO_H[1] / s.size.h_m);
};

/** Size in metres as drawn, the face (x from the middle when it faces right, y up) and the lowest moving part. */
export const heroSize = (h: HeroV4) => {
  const s = normThing(h.char).spec;
  const k = heroScale(h);
  const fp = s.face && s.parts.find((x) => x.id === s.face!.part);
  const face: [number, number] = fp ? [(fp.x + s.face!.x * fp.w) * k, (fp.y + s.face!.y * fp.h) * k] : [0, s.size.h_m * 0.6 * k];
  const moving = s.parts.filter((p) => p.joint && (p.joint.kind === 'spin' || p.joint.kind === 'swing')).sort((a, b) => a.y - b.y);
  // the front wheel or leg, at its own height (at least 30 cm up)
  const front = moving.reduce<(typeof moving)[number] | undefined>((m, p) => (!m || p.x > m.x ? p : m), undefined);
  const low: [number, number] = front ? [front.x * k, Math.max(0.3, front.y * k)] : [face[0] * 0.5, Math.min(1, face[1] * 0.4)];
  return { k, w: s.size.w_m * k, h: s.size.h_m * k, face, low, wheel: front?.joint?.kind === 'spin', view: s.view };
};

/** The path keys in time order; the hero stands at (x, z) at t = 0 and walks to a first key that comes later. */
export const heroKeys = (h: HeroV4): HeroKey[] => {
  const p = (h.path ?? [])
    .filter((k) => k && [k.t, k.x, k.z].every((v) => typeof v === 'number' && Number.isFinite(v)))
    .map((k) => ({ t: Math.max(0, k.t), x: k.x, z: k.z }))
    .sort((a, b) => a.t - b.t);
  const start = { t: 0, x: num(h.x, 0), z: num(h.z, 0) };
  if (!p.length) return [start];
  return p[0].t > 0 ? [start, ...p] : p;
};

export type HeroState = {
  x: number;
  z: number;
  /** The way it goes, or went last (a unit vector on the ground; [1, 0] before it ever moves). */
  heading: [number, number];
  /** Metres travelled so far, always forward. */
  travel: number;
  /** 0 standing, 1 walking at full speed. */
  gait: number;
};

/** Where the hero is at t seconds. A segment that starts or ends in a hold speeds up and slows down (RAMP), so the
 * legs and wheels follow the ground. */
export const heroAt = (h: HeroV4, t: number): HeroState => {
  const keys = heroKeys(h);
  const len = keys.slice(1).map((k, i) => Math.hypot(k.x - keys[i].x, k.z - keys[i].z));
  const moves = (i: number) => (len[i] ?? 0) > 0.01 && keys[i + 1].t > keys[i].t;
  const dirOf = (i: number): [number, number] => [(keys[i + 1].x - keys[i].x) / len[i], (keys[i + 1].z - keys[i].z) / len[i]];
  let i = keys.findLastIndex((k) => t >= k.t);
  if (i < 0) i = 0;
  let travel = len.slice(0, Math.min(i, len.length)).reduce((a, b) => a + b, 0);
  // the heading: this segment's, else the last one that moved, else the next one that will
  const seg = Math.min(i, len.length - 1);
  const last = Array.from({ length: seg + 1 }, (_, j) => seg - j).find(moves);
  const next = len.findIndex((_, j) => j > seg && moves(j));
  const heading: [number, number] = last !== undefined ? dirOf(last) : next >= 0 ? dirOf(next) : [1, 0];
  if (i >= len.length || !moves(i)) {
    const k = keys[Math.min(i, keys.length - 1)];
    return { x: k.x, z: k.z, heading, travel, gait: 0 };
  }
  const a = keys[i];
  const d = keys[i + 1].t - a.t;
  const r0 = i > 0 && moves(i - 1) ? 0 : Math.min(RAMP, d / 3);
  const r1 = i + 1 < len.length && moves(i + 1) ? 0 : Math.min(RAMP, d / 3);
  const v = 1 / (d - (r0 + r1) / 2); // top speed, in path fractions a second
  const u = t - a.t;
  let p: number;
  let speed: number;
  if (u < r0) [p, speed] = [(v * u * u) / (2 * r0), (v * u) / r0];
  else if (u <= d - r1) [p, speed] = [v * (r0 / 2 + u - r0), v];
  else [p, speed] = [1 - (v * (d - u) ** 2) / (2 * r1), (v * (d - u)) / r1];
  p = clamp(p, 0, 1);
  const [hx, hz] = dirOf(i);
  travel += p * len[i];
  return { x: a.x + hx * p * len[i], z: a.z + hz * p * len[i], heading: [hx, hz], travel, gait: clamp(speed / v, 0, 1) };
};

/** Which way a side-view hero is drawn seen from cam: the card always faces the camera, so it points the way it goes
 * as the picture shows it (right = 1). The same right vector as LitCard. */
export const heroFacing = (st: HeroState, cam: readonly number[]): -1 | 1 => {
  const yaw = Math.atan2(cam[0] - st.x, cam[2] - st.z);
  return st.heading[0] * Math.cos(yaw) - st.heading[1] * Math.sin(yaw) < 0 ? -1 : 1;
};

/** A point on the hero's card seen from cam: x metres from its middle when it faces right, y up. */
export const heroPoint = (st: HeroState, cam: readonly number[], x: number, y: number, view: 'side' | 'front'): [number, number, number] => {
  const yaw = Math.atan2(cam[0] - st.x, cam[2] - st.z);
  const dx = view === 'side' ? x * heroFacing(st, cam) : x;
  return [st.x + Math.cos(yaw) * dx, y, st.z - Math.sin(yaw) * dx];
};
