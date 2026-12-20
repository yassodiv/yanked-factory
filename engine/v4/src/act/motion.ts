import type { FaceState } from '../char/faces';
import type { Pose } from '../char/paint';
import type { ActTrack } from './plan';

/** The pose an action ends in; side = the side the other character stands on. */
type Target = (side: -1 | 1) => Partial<Pose>;
const arm = (side: -1 | 1, v: [number, number]): Partial<Pose> => (side > 0 ? { armR: v } : { armL: v });
const both = (v: [number, number], more: Partial<Pose> = {}): Partial<Pose> => ({ armL: v, armR: v, ...more });

export const ACTIONS: Record<string, Target> = {
  idle: () => ({}),
  talk: (s) => ({ ...arm(s, [0.75, 1.05]), lean: s * 0.03 }),
  point: (s) => ({ ...arm(s, [1.45, 0.08]), lean: s * 0.06 }),
  wave: (s) => arm(s, [1.5, 1.15]),
  shrug: () => both([0.8, 1.1]),
  jump: () => both([2.2, 0.4]),
  surprised: () => both([1.35, 1.1], { lean: -0.05 }),
  laugh: () => both([0.6, -1.5], { lean: -0.07 }),
  angry: () => both([1.3, 0.55], { lean: 0.05 }),
  sad: () => both([0.5, -0.4], { lean: 0.08, legBend: 0.3 }),
  facepalm: (s) => arm(s, [0.9, -3.3]),
  think: (s) => arm(s, [0.55, -2.9]),
  dance: () => both([1.7, 0.9], { legBend: 0.4 }),
  walk_in: () => ({}),
  walk_out: () => ({}),
  nod: (s) => ({ lean: s * 0.09 }),
  salute: (s) => arm(s, [1.7, -3.6]),
  clap: () => both([0.8, -2.1]),
  cross_arms: () => both([0.62, -2.15]),
};

const BACK = 9; // frames to return to rest
const TILT_MOVE = 4;
const WALK = 3.4; // metres from off screen to the mark
const ease = (p: number) => {
  const x = Math.min(1, Math.max(0, p));
  return x * x * (3 - 2 * x);
};

const NUMS = ['lean', 'legBend'] as const;
const ARMS = ['armL', 'armR'] as const;
/** base + k * (target - base) for every joint */
const mix = (base: Pose, to: Partial<Pose>, k: number): Pose => {
  const p = { ...base };
  for (const n of NUMS) if (to[n] !== undefined) p[n] = base[n] + (to[n] - base[n]) * k;
  for (const n of ARMS) if (to[n]) p[n] = [0, 1].map((i) => base[n][i] + (to[n]![i] - base[n][i]) * k) as [number, number];
  return p;
};

/** Pose, face and sideways offset (metres from the mark) of one character at a frame. */
export const poseAt = (t: ActTrack, f: number, base: Pose): { pose: Pose; face: FaceState; dx: number } => {
  let pose = base;
  const a = t.actions.findLast((x) => f >= x.f);
  if (a && f < a.end + BACK) {
    const to = ACTIONS[a.name]?.(a.side) ?? {};
    const hit = a.f + a.wind;
    // a short line may end before the move does: the pose still lands, then goes back
    const leave = Math.max(a.end, hit + a.move + 4);
    // wind-up: a little the other way, then the move straight to the target, then hold
    const k = f < hit ? -0.14 * ease((f - a.f) / a.wind)
      : f < leave ? -0.14 + 1.14 * ease((f - hit) / a.move)
      : 1 - ease((f - leave) / BACK);
    pose = mix(base, to, k);
  }

  const i = Math.max(0, t.faces.findLastIndex((x) => f >= x.f));
  const face = t.faces[i];
  const was = t.faces[i - 1]?.tilt ?? face.tilt;
  const headTilt = base.headTilt + was + (face.tilt - was) * ease((f - face.f) / TILT_MOVE);

  let dx = 0;
  let hop = 0;
  const first = t.walks[0];
  const w = t.walks.findLast((x) => f >= x.f0) ?? (first && !first.out ? first : undefined);
  if (w) {
    const p = ease((f - w.f0) / (w.f1 - w.f0));
    dx = w.dir * WALK * (w.out ? p : 1 - p);
    if (f > w.f0 && f < w.f1) hop = Math.abs(Math.sin((f - w.f0) * 0.7)) * 7;
  }

  const talk = t.talk.find((x) => f >= x.f0 && f < x.f1);
  const env = talk?.env[f - talk.f0] ?? 0;
  // a blink of 4 frames every 3 seconds or so, at a different time for each character
  const seed = [...t.id].reduce((s, ch) => s + ch.charCodeAt(0), 0);
  const blink = (f + seed * 13) % 97 < 4 ? 1 : 0;
  return {
    pose: { ...pose, headTilt, breath: hop || Math.sin((f + seed * 7) / 16) * 0.9 },
    face: { mood: face.mood, open: env < 0.12 ? 0 : env, blink },
    dx: Object.is(dx, -0) ? 0 : dx,
  };
};
