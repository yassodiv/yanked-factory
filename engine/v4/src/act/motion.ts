import type { FaceState } from '../char/faces';
import type { Pose } from '../char/paint';
import { at30 } from '../time.ts';
import type { ActTrack, Action } from './plan';

/** The pose an action ends in; side = the side the other character stands on. */
type Target = (side: -1 | 1) => Partial<Pose>;
const arm = (side: -1 | 1, v: [number, number]): Partial<Pose> => (side > 0 ? { armR: v } : { armL: v });
const both = (v: [number, number], more: Partial<Pose> = {}): Partial<Pose> => ({ armL: v, armR: v, ...more });

export const ACTIONS: Record<string, Target> = {
  idle: () => ({}),
  talk: (s) => ({ ...arm(s, [0.75, 1.05]), lean: s * 0.03 }),
  talk2: (s) => ({ ...arm(s === 1 ? -1 : 1, [0.7, 1.15]), lean: -s * 0.03 }),
  open: () => both([0.62, 0.75], { lean: 0.02 }),
  jab: (s) => ({ ...arm(s, [1.35, 0.35]), ...arm(s === 1 ? -1 : 1, [0.75, -1.5]), lean: s * 0.09 }),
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
  groove_a: (s) => ({ ...arm(s, [2.3, 0.5]), ...arm(s === 1 ? -1 : 1, [0.6, -1.7]), lean: s * 0.16, legBend: 0.55 }),
  groove_b: (s) => ({ ...arm(s, [1.2, 1.3]), ...arm(s === 1 ? -1 : 1, [1.2, 1.3]), lean: -s * 0.1, legBend: 0 }),
  walk_in: () => ({}),
  walk_out: () => ({}),
  nod: (s) => ({ lean: s * 0.09 }),
  salute: (s) => arm(s, [1.7, -3.6]),
  clap: () => both([0.8, -2.1]),
  cross_arms: () => both([0.62, -2.15]),
};

// frames at 30 fps, turned into frames at the track's rate by at30
const BACK = 9; // to return to rest
const TILT_MOVE = 4;
const TURN_MOVE = 6;
const STEP = 0.62; // metres in two steps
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

const bodyAt = (actions: Action[], i: number, f: number, base: Pose, fps: number): Pose => {
  const a = actions[i];
  if (!a) return base;
  // an action starts from wherever the one before it left the body
  const start = i ? bodyAt(actions, i - 1, a.f, base, fps) : base;
  const to = { ...base, ...ACTIONS[a.name]?.(a.side) };
  const hit = a.f + a.wind;
  // a short line may end before the move does: the pose still lands, then goes back
  const leave = Math.max(a.end, hit + a.move + at30(4, fps));
  // wind-up: a little the other way, then straight to the target, then hold
  if (f < hit) return mix(start, to, -0.14 * ease((f - a.f) / a.wind));
  if (f <= leave || actions[i + 1]?.f === a.end) return mix(start, to, -0.14 + 1.14 * ease((f - hit) / a.move));
  return mix(to, base, ease((f - leave) / at30(BACK, fps)));
};

/** Metres from the mark at a frame, and the walk it is in. */
export const walkAt = (t: ActTrack, f: number) => {
  const m = t.moves.findLast((x) => f >= x.f0);
  if (!m) return { dx: t.moves[0]?.from ?? 0, p: 1, dist: 0 };
  const p = Math.min(1, (f - m.f0) / (m.f1 - m.f0));
  const dx = m.from + (m.to - m.from) * p * (2 - p); // sets off at once, slows down to stop
  return { dx: Math.abs(dx) < 1e-9 ? 0 : dx, p, dist: Math.abs(dx - m.from) };
};

/** Metres walked so far over every walk up to a frame (always forward): what turns a thing's wheels and legs. */
export const travelAt = (t: ActTrack, f: number) =>
  t.moves.reduce((sum, m) => {
    if (f < m.f0) return sum;
    const p = Math.min(1, (f - m.f0) / Math.max(1, m.f1 - m.f0));
    return sum + Math.abs((m.to - m.from) * p * (2 - p));
  }, 0);

/** Pose, face and sideways offset (metres from the mark) of one character at a frame. */
export const poseAt = (t: ActTrack, f: number, base: Pose): { pose: Pose; face: FaceState; dx: number } => {
  const fps = t.fps ?? 30;
  const pose = bodyAt(t.actions, t.actions.findLastIndex((x) => f >= x.f), f, base, fps);

  const i = Math.max(0, t.faces.findLastIndex((x) => f >= x.f));
  const face = t.faces[i];
  const was = t.faces[i - 1]?.tilt ?? face.tilt;
  const headTilt = base.headTilt + was + (face.tilt - was) * ease((f - face.f) / at30(TILT_MOVE, fps));

  const j = Math.max(0, t.looks.findLastIndex((x) => f >= x.f));
  const l = t.looks[j];
  const wasTurn = t.looks[j - 1]?.turn ?? l.turn;
  const turn = wasTurn + (l.turn - wasTurn) * ease((f - l.f) / at30(TURN_MOVE, fps));

  const w = walkAt(t, f);
  const gait = w.p < 1 && f >= 0 ? Math.min(1, (1 - w.p) * 3, w.p * 8 + 0.3) : 0;
  const stride = w.dist / STEP;

  const talk = t.talk.find((x) => f >= x.f0 && f < x.f1);
  const env = talk?.env[f - talk.f0] ?? 0; // one mouth value per frame at the timeline's fps
  // the clock in 30ths of a second, so blinks and breaths take the same time at any frame rate (u = f at 30)
  const u = fps === 30 ? f : (f * 30) / fps;
  // a blink of 4/30 s every 97/30 s (about 3 s), at a different time for each character, and on every big turn
  const seed = [...t.id].reduce((s, ch) => s + ch.charCodeAt(0), 0);
  const turning = Math.abs(l.turn - wasTurn) > 0.9 && f - l.f < at30(4, fps);
  const blink = turning || (u + seed * 13) % 97 < 4 ? 1 : 0;
  return {
    pose: { ...pose, headTilt, turn, gait, stride: gait ? stride : 0, breath: gait ? Math.abs(Math.cos(stride * Math.PI * 2)) * 5 * gait : Math.sin((u + seed * 7) / 16) * 0.9 },
    face: { mood: face.mood, open: env < 0.12 ? 0 : env, blink },
    dx: w.dx,
  };
};
