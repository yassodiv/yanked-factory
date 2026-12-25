import { walkAt } from '../act/motion.ts';
import { offFor, planActing } from '../act/plan.ts';
import { headHeight } from '../char/size.ts';
import { isThing, normThing, thingFaceHeight } from '../thing/spec.ts';
import type { SetInfo } from '../sets/data.ts';
import { heroAt, heroPoint, heroSize } from '../story/hero.ts';
import type { BeatV4, Timeline } from '../timeline.ts';
import { at30, sec } from '../time.ts';
import { type RawKey, STORY, STORY_AUTO, STORY_LONG, type Subject } from './story.ts';

export type V3 = [number, number, number];
/** fovV = vertical degrees, focus = metres, ap = how much the rest blurs (pixels). */
/** up: only story shots that look steeply down carry their own (the default is straight up). */
export type CamKey = { pos: V3; target: V3; fovV: number; focus: number; ap: number; up?: V3 };
export type Shot = { name: string; f0: number; f1: number; from: CamKey; to: CamKey; fast: boolean; cut: boolean;
  /** The timeline's frame rate: f0, f1 and follow are in frames at this rate. */
  fps: number;
  /** How far the people in the shot have walked since it began, per frame: the camera goes with them. */
  follow: number[];
  /** Story shots (cam/story.ts): every key from first to last (from and to are the ends), passed through smoothly. */
  keys?: CamKey[];
  /** Ease in and out over the whole shot. */
  ease?: boolean;
  /** How far the subject has moved since the shot began, per frame, on the ground (with the shot's lag). */
  follow3?: V3[];
  /** Not kept between LOW and HIGH: inside the set's openBounds. */
  free?: boolean };

// frames at 30 fps (1.33 s and 4 s), turned into frames at the timeline's rate by at30
const MIN = 40;
const MAX = 120;
const LAST = 30;
/** Moving story shots (aerial, crane, track, orbithero, top) over the hero on narrator lines may hold up to 6 s. */
const LONG = 180;
/** No camera goes lower than this (metres). */
const GROUND = 0.25;
const LOW = 0.5; // camera height, metres
const HIGH = 1.3;
/** How much of the gap the camera closes each 1/30 s when it goes with someone walking. */
const LAG = 0.35;

/** s = the one the shot is about, o = the other one (or a spot beside s when alone) */
type Ctx = { s: V3; o: V3; mid: number; side: -1 | 1; span: number; reveal: V3; /** the hero's middle at the shot's start */ hero?: V3 };
type Idea = { fast?: boolean; make: (c: Ctx) => [Omit<CamKey, 'focus'>, Omit<CamKey, 'focus'>, focusOn?: V3] };
const at = (x: number, y: number, z: number): V3 => [x, y, z];

/** The shot list. Heads sit in the upper half of the frame, the captions below them. */
const IDEAS: Record<string, Idea> = {
  push: { make: ({ s, side }) => [
    { pos: at(s[0] + side * 0.35, 1.1, 2.5), target: at(s[0], s[1] - 0.25, 0), fovV: 66, ap: 9 },
    { pos: at(s[0] + side * 0.1, 1.15, 1.55), target: at(s[0], s[1] - 0.16, 0), fovV: 64, ap: 13 }] },
  pull: { fast: true, make: ({ s, mid, reveal, span }) => [
    { pos: at(s[0], 1.15, 1.5), target: at(s[0], s[1] - 0.2, 0), fovV: 64, ap: 10 },
    { pos: at(mid + 0.4, 1.3, Math.max(4.1, 2.8 + span * 0.95)), target: at(mid + (reveal[0] - mid) * 0.4, 0.95, reveal[2]), fovV: 72, ap: 4 }] },
  close: { make: ({ s, side }) => [
    { pos: at(s[0] - side * 0.35, s[1] - 0.05, 1.55), target: at(s[0], s[1] - 0.17, 0), fovV: 64, ap: 13 },
    { pos: at(s[0] - side * 0.1, s[1] - 0.05, 1.35), target: at(s[0], s[1] - 0.15, 0), fovV: 64, ap: 14 }] },
  face: { make: ({ s, side }) => [
    { pos: at(s[0] + side * 0.12, s[1] - 0.1, 1.3), target: at(s[0], s[1] - 0.12, 0), fovV: 64, ap: 14 },
    { pos: at(s[0], s[1] - 0.08, 1.08), target: at(s[0], s[1] - 0.1, 0), fovV: 64, ap: 15 }] },
  low: { make: ({ s, side }) => [
    { pos: at(s[0] - side * 0.9, 0.5, 1.8), target: at(s[0], s[1] - 0.2, 0), fovV: 70, ap: 10 },
    { pos: at(s[0] - side * 0.25, 0.55, 1.65), target: at(s[0], s[1] - 0.15, 0), fovV: 70, ap: 11 }] },
  over: { make: ({ s, o, side }) => [
    { pos: at(o[0] - side * 0.62, 1.15, 1.35), target: at(s[0] + side * 0.2, s[1] - 0.2, 0), fovV: 66, ap: 12 },
    { pos: at(o[0] - side * 0.8, 1.15, 1.2), target: at(s[0] + side * 0.1, s[1] - 0.2, 0), fovV: 64, ap: 12 }] },
  two: { make: ({ mid, side, span }) => [
    { pos: at(mid - side * 0.4, 1.05, 2.4 + span * 0.95), target: at(mid, 0.95, 0), fovV: 66, ap: 6 },
    { pos: at(mid + side * 0.25, 1.0, 2.2 + span * 0.92), target: at(mid, 1, 0), fovV: 66, ap: 7 }] },
  wide: { make: ({ mid, side, reveal, span }) => [
    { pos: at(mid + side * 0.4, 1.3, Math.max(4.2, 2.9 + span * 0.95)), target: at(mid, 0.9, reveal[2] / 2), fovV: 70, ap: 4 },
    { pos: at(mid + side * 0.15, 1.25, Math.max(3.7, 2.6 + span * 0.9)), target: at(mid, 0.95, reveal[2] / 2), fovV: 70, ap: 4 }] },
  orbit: { make: ({ s, side }) => [
    { pos: at(s[0] - side * 1.1, 1.1, 1.45), target: at(s[0], s[1] - 0.2, 0), fovV: 66, ap: 11 },
    { pos: at(s[0] + side * 0.7, 1.15, 1.7), target: at(s[0], s[1] - 0.2, 0), fovV: 66, ap: 11 }] },
  rise: { make: ({ s, side }) => [
    { pos: at(s[0] + side * 0.4, 0.5, 2.1), target: at(s[0], s[1] - 0.45, 0), fovV: 68, ap: 9 },
    { pos: at(s[0] + side * 0.3, 1.3, 1.7), target: at(s[0], s[1] - 0.2, 0), fovV: 66, ap: 11 }] },
  // from between the characters, along what the set has to show
  sweep: { fast: true, make: ({ mid, reveal, side }) => [
    { pos: at(mid - side * 0.25, 1.25, -0.25), target: at(reveal[0] - side * 1.7, reveal[1], reveal[2]), fovV: 68, ap: 6 },
    { pos: at(mid + side * 0.25, 1.2, -0.35), target: at(reveal[0] + side * 1.7, reveal[1], reveal[2]), fovV: 68, ap: 6 }, reveal] },
};
/** The app's older camera names. */
const ALIAS: Record<string, string> = { medium: 'push', high: 'rise', drift: 'orbit' };
const AUTO = ['close', 'over', 'low', 'two', 'orbit', 'push', 'rise'];

/** Shots that hold more than one person, or nobody in particular. */
const SHARED = ['two', 'wide', 'pull', 'sweep'];

const dist = (a: V3, b: V3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

/** Cut points with every shot 1.3-4 s long (the last may be 1-4 s), chosen to land on as many wanted frames as possible.
 * long(a, f): a shot from a to f may be up to LONG (6 s). */
const cuts = (want: Map<number, number>, frames: number, fps: number, long?: (a: number, f: number) => boolean): number[] => {
  const max = at30(MAX, fps);
  const best: { score: number; prev: number }[] = [{ score: 0, prev: -1 }];
  const reach = (f: number, min: number) => {
    let top = { score: -Infinity, prev: 0 };
    for (let a = Math.max(0, f - (long ? at30(LONG, fps) : max)); a <= f - min; a++) {
      if (long && f - a > max && !long(a, f)) continue;
      const score = (best[a]?.score ?? -Infinity) + (f < frames ? (want.get(f) ?? -0.6) : 0);
      if (score > top.score) top = { score, prev: a };
    }
    return top;
  };
  const min = at30(MIN, fps);
  for (let f = 1; f < frames; f++) best[f] = reach(f, min);
  const out: number[] = [];
  for (let f = reach(frames, at30(LAST, fps)).prev; f > 0; f = best[f].prev) out.unshift(f);
  return [0, ...out];
};

export const planCamera = (t: Timeline, info: SetInfo): Shot[] => {
  const fps = t.fps ?? 30;
  const frame = (s: number) => sec(s, fps);
  // the same lag per second at any frame rate; exactly 0.35 at 30 so 30 fps reels keep their frames
  const lagK = fps === 30 ? LAG : 1 - (1 - LAG) ** (30 / fps);
  const step = at30(6, fps); // how often the shot checks how far apart its people stand
  // a cut belongs on the start of a line; most of all where the beat asks for a camera, above all for a reveal
  const worth = (cam: string | null) => (!cam || cam === 'auto' ? 1 : IDEAS[cam]?.fast ? 5 : cam === 'wide' ? 3 : 2);
  const want = new Map(t.beats.map((b) => [frame(b.t0), worth(b.cam)]));
  const inCast = (id?: string) => !!id && t.cast.some((c) => c.id === id);
  /** Who a beat puts on screen: the speaker; on a narrator line the cast member it shows, or '' (the hero or the world). */
  const who = (x: BeatV4) => (x.narr ? (inCast(x.show) ? x.show! : '') : x.who);
  // narrator lines over the hero may hold an aerial or crane shot up to 6 s
  const zone = new Int32Array(t.frames + 1);
  let anyLong = false;
  t.beats.forEach((b, i) => {
    if (!b.narr || who(b) || (b.cam && b.cam !== 'auto' && !STORY[b.cam]?.long)) return;
    anyLong = true;
    // the first line from the first frame, the last one to the end of the reel
    const [a, z] = [i ? frame(b.t0) : 0, i === t.beats.length - 1 ? t.frames : frame(b.t1)];
    for (let f = Math.max(0, a); f < Math.min(t.frames, z); f++) zone[f + 1] = 1;
  });
  for (let f = 1; f <= t.frames; f++) zone[f] += zone[f - 1];
  const at0 = cuts(want, t.frames, fps, anyLong ? (a, f) => zone[Math.min(f, t.frames)] - zone[a] >= Math.min(f, t.frames) - a : undefined);
  const tracks = planActing(t);
  const hero = t.hero ? { at: (f: number) => heroAt(t.hero!, f / fps), ...heroSize(t.hero) } : null;
  /** The middle of someone's face at a frame. Someone coming in counts as already there, someone leaving as not yet gone. */
  const head = (id: string, f: number): V3 => {
    const i = Math.max(0, t.cast.findIndex((x) => x.id === id));
    const c = t.cast[i];
    const out = (dx: number) => Math.abs(c.x + dx) > offFor(c) - 0.1;
    const { moves } = tracks[i];
    const m = moves.findLast((x) => f >= x.f0);
    let { dx } = walkAt(tracks[i], f);
    if (m && out(m.to)) dx = out(m.from) ? (moves.find((x) => x.f0 > f)?.to ?? 0) : m.from;
    else if (m && out(m.from) && f < m.f1) dx = m.to;
    return [c.x + (out(dx) ? 0 : dx), isThing(c.char) ? thingFaceHeight(c.char) : headHeight(c.char), 0];
  };
  let auto = 0;
  let storyN = 0;
  let prev = '';
  return at0.map((f0, i): Shot => {
    const f1 = at0[i + 1] ?? t.frames;
    // the beats this shot shows; a shot starts a few frames into rounding, so allow one frame of slack
    const on = t.beats.filter((b) => frame(b.t1) > f0 + 1 && frame(b.t0) < f1 - 1);
    // a shot that starts on a narrator line over the hero but holds somebody's line is about that one
    const b = on.find((x) => !x.narr || who(x)) ?? on[0] ?? t.beats.at(-1)!;
    const bw = who(b);
    const s: V3 = bw ? head(bw, f0) : [0, 1, 0];
    // the second person in the shot: whoever spoke just before, or speaks next
    const bi = t.beats.indexOf(b);
    const partner = [t.beats[bi - 1], ...t.beats.slice(bi + 1)].map((x) => x && who(x)).find((x) => x && x !== bw);
    // everybody who says a line in this shot has to be in it
    const speaking = [...new Set(on.filter((x) => !x.narr && x.who !== bw && frame(x.s0 + x.dur * 0.4) < f1).map((x) => x.who))];
    const shared = speaking.length > 0;
    const other = t.cast.find((c) => c.id === (speaking[0] ?? partner)) ?? t.cast.find((c) => c.id !== bw);
    const group = [bw, ...(shared ? speaking : other ? [other.id] : [])];
    const wish = on.map((x) => x.cam).find((c) => c && c !== 'auto') ?? '';
    let name = ALIAS[wish] ?? wish;
    if (!bw) {
      // nobody on screen acts: a story shot of the hero (or the world); longer than 4 s only a moving one
      const moving = hero ? hero.at(f1 - 1).travel - hero.at(f0).travel > 0.3 : false;
      if (f1 - f0 > at30(MAX, fps)) {
        if (!STORY[name]?.long || name === prev) name = STORY_LONG.find((n) => n !== prev)!;
      } else if (!STORY[name] || name === prev) {
        do name = STORY_AUTO[storyN++ % STORY_AUTO.length]; while (name === prev || (name === 'track' && !moving));
      }
    } else if (shared) {
      // a shot on one face must not run over somebody else's line
      const asked = name === 'sweep' && b.cam === 'sweep'; // a reveal may run a little into the next line
      if (!asked && (name === 'sweep' || !SHARED.includes(name) || name === prev)) name = prev === 'two' ? 'wide' : 'two';
    } else if (name === prev && other && (name === 'two' || name === 'wide')) {
      // a group shot asked for twice in a row stays a group shot: a joke that needs everybody must not jump to one face
      name = prev === 'two' ? 'wide' : 'two';
    } else if ((!IDEAS[name] && !STORY[name]) || name === prev) {
      do name = AUTO[auto++ % AUTO.length]; while (name === prev || (!other && (name === 'over' || name === 'two')));
    }
    prev = name;
    if (STORY[name]) {
      // the subject: the hero (or the middle of what the set shows) when nobody acts, else the one who does
      let subj: Subject;
      let at: (f: number) => V3;
      if (!bw && hero) {
        const st = hero.at(f0);
        const end = hero.at(f1 - 1);
        const mid = hero.at(Math.round((f0 + f1) / 2));
        // the people on stage and the props: the wide high shots keep them in the picture with the hero
        const near: V3[] = [
          ...t.cast.map((c, ci): V3 => [c.x + walkAt(tracks[ci], f0).dx, 0, 0]).filter((q, ci) => Math.abs(q[0]) < offFor(t.cast[ci]) - 0.05),
          ...t.props.map((p): V3 => [p.x ?? 0, 0, -(p.y ?? 2)]),
        ];
        subj = { p: [st.x, 0, st.z], h: hero.h, w: hero.w, heading: mid.heading, moves: end.travel - st.travel, wheel: hero.wheel, near,
          face: (c) => heroPoint(st, c, hero.face[0], hero.face[1], hero.view), low: (c) => heroPoint(st, c, hero.low[0], hero.low[1], hero.view) };
        at = (f) => {
          const q = hero.at(f);
          return [q.x, 0, q.z];
        };
      } else if (!bw) {
        const [x, , z] = info.reveal;
        subj = { p: [x, 0, z], h: 2.5, w: 5, heading: [1, 0], moves: 0, face: () => [x, 1.5, z], low: () => [x, 0.5, z] };
        at = () => [x, 0, z];
      } else {
        const hd = head(bw, f0);
        subj = { p: [hd[0], 0, 0], h: hd[1] + 0.25, w: 0.9, heading: [1, 0], moves: Math.abs(head(bw, f1 - 1)[0] - hd[0]),
          face: () => hd, low: () => [hd[0], 0.45, 0] };
        at = (f) => [head(bw, f)[0], 0, 0];
      }
      const idea = STORY[name];
      const { keys, focus } = idea.make(subj, (i % 2 ? 1 : -1), storyN);
      const box = info.openBounds ?? info.bounds;
      const key = (k: RawKey): CamKey => {
        const pos = k.pos.map((v, j) => Math.min(box.max[j], Math.max(box.min[j], v))) as V3;
        pos[1] = Math.max(GROUND, pos[1]);
        return { ...k, pos, focus: dist(pos, focus) };
      };
      const K = keys.map(key);
      // a touch behind the subject as it moves, like a hand on the camera (track: well behind)
      const k3 = fps === 30 ? idea.lag : 1 - (1 - idea.lag) ** (30 / fps);
      const p0 = at(f0);
      const follow3: V3[] = [];
      const lag: V3 = [0, 0, 0];
      let moved = false;
      for (let f = f0; f < f1; f++) {
        const p = at(f);
        for (const j of [0, 2]) lag[j] += (p[j] - p0[j] - lag[j]) * k3;
        moved ||= Math.abs(lag[0]) + Math.abs(lag[2]) > 1e-4;
        follow3.push([Math.round(lag[0] * 1e4) / 1e4, 0, Math.round(lag[2] * 1e4) / 1e4]);
      }
      return { name, f0, f1, from: K[0], to: K.at(-1)!, keys: K, ease: idea.ease, free: true, follow: [], ...(moved ? { follow3 } : {}), fast: false, cut: i > 0, fps };
    }
    const side = (other ? Math.sign(other.x - s[0]) || 1 : i % 2 ? 1 : -1) as -1 | 1;
    // a thing wider than a person stretches the shot to its ends (people count as a point, as always)
    const extra = (id: string) => {
      const c = t.cast.find((x) => x.id === id)?.char;
      return isThing(c) ? Math.max(0, normThing(c).spec.size.w_m / 2 - 0.4) : 0;
    };
    const lo = (f: number) => Math.min(...group.map((id) => head(id, f)[0] - extra(id)));
    const hi = (f: number) => Math.max(...group.map((id) => head(id, f)[0] + extra(id)));
    const apart = (f: number) => hi(f) - lo(f);
    const middle = (f: number) => (hi(f) + lo(f)) / 2;
    // room for the widest they stand during the shot
    const span = Math.max(...Array.from({ length: Math.ceil((f1 - f0) / step) + 1 }, (_, k) => apart(Math.min(f1, f0 + k * step))));
    const o: V3 = other ? head(other.id, f0) : [s[0] + 1, s[1], 0];
    // with a hero, what the set has to show is the hero
    const h0 = hero?.at(f0);
    const heroMid: V3 | undefined = hero && h0 ? [h0.x, hero.h * 0.5, h0.z] : undefined;
    const [from, to, focusOn] = IDEAS[name].make({ s, o, mid: middle(f0), side, span, reveal: heroMid ?? info.reveal, hero: heroMid });
    const where = focusOn ? () => 0 : SHARED.includes(name) ? middle : (f: number) => head(bw, f)[0];
    const follow: number[] = [];
    for (let f = f0, lag = 0; f < f1; f++) {
      lag += (where(f) - where(f0) - lag) * lagK; // a touch behind, like a hand on the camera
      follow.push(Math.round(lag * 1e4) / 1e4);
    }
    const key = (k: Omit<CamKey, 'focus'>, on: V3): CamKey => {
      const pos = k.pos.map((v, j) => Math.min(info.bounds.max[j], Math.max(info.bounds.min[j], v))) as V3;
      pos[1] = Math.min(HIGH, Math.max(LOW, pos[1]));
      return { ...k, pos, focus: dist(pos, on) };
    };
    return { name, f0, f1, from: key(from, focusOn ?? s), to: key(to, focusOn ?? s), follow, fast: !!IDEAS[name].fast, cut: i > 0, fps };
  });
};

/** Catmull-Rom through b and c (a and d are the keys around them), at p 0-1. */
const spline = (a: V3, b: V3, c: V3, d: V3, p: number) =>
  b.map((_, i) => 0.5 * (2 * b[i] + (c[i] - a[i]) * p + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * p * p + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * p * p * p)) as V3;

/** A story shot: smoothly through every key, eased in and out, going along with the subject. */
const keyedAt = (s: Shot & { keys: CamKey[] }, f: number): CamKey => {
  const k = s.keys;
  const m = k.length - 1;
  const u = Math.min(1, Math.max(0, (f - s.f0) / Math.max(1, s.f1 - s.f0 - 1)));
  const x = (s.ease ? u * u * (3 - 2 * u) : u) * m;
  const j = Math.min(m - 1, Math.floor(x));
  const p = x - j;
  const K = (q: number) => k[Math.min(m, Math.max(0, q))];
  const go = (sel: (c: CamKey) => V3) => {
    const v = spline(sel(K(j - 1)), sel(K(j)), sel(K(j + 1)), sel(K(j + 2)), p);
    const o = s.follow3?.[Math.min(f, s.f1 - 1) - s.f0] ?? [0, 0, 0];
    return v.map((w, i) => w + o[i]) as V3;
  };
  const mix = (a: number, b: number) => a + (b - a) * p;
  const pos = go((c) => c.pos);
  pos[1] = Math.max(GROUND, pos[1]);
  const out: CamKey = { pos, target: go((c) => c.target), fovV: mix(K(j).fovV, K(j + 1).fovV), focus: mix(K(j).focus, K(j + 1).focus), ap: mix(K(j).ap, K(j + 1).ap) };
  const [ua, ub] = [K(j).up, K(j + 1).up];
  if (ua && ub) {
    const v = ua.map((w, i) => mix(w, ub[i]));
    const l = Math.hypot(...v) || 1;
    out.up = v.map((w) => w / l) as V3;
  }
  return out;
};

/** Where the camera is at a frame. It drifts all the way to the cut; a fast shot does most of its move in the first third of a second. */
export const camAt = (shots: Shot[], f: number): CamKey => {
  const s = shots.findLast((x) => f >= x.f0) ?? shots[0];
  if (s.keys) return keyedAt(s as Shot & { keys: CamKey[] }, f);
  const n = s.f1 - s.f0;
  const u = (f - s.f0) / n;
  const snap = Math.min(1, (f - s.f0) / at30(14, s.fps ?? 30));
  const p = s.fast ? 0.8 * snap * snap * (3 - 2 * snap) + 0.2 * u : u;
  const mix = (a: number, b: number) => a + (b - a) * p;
  const v = (a: V3, b: V3) => a.map((x, i) => mix(x, b[i])) as V3;
  const x = s.follow[Math.min(f, s.f1 - 1) - s.f0] ?? 0;
  const go = ([a, b, c]: V3): V3 => [a + x, b, c];
  return { pos: go(v(s.from.pos, s.to.pos)), target: go(v(s.from.target, s.to.target)), fovV: mix(s.from.fovV, s.to.fovV), focus: mix(s.from.focus, s.to.focus), ap: mix(s.from.ap, s.to.ap) };
};
