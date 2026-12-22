import { walkAt } from '../act/motion.ts';
import { OFF, planActing } from '../act/plan.ts';
import { headHeight } from '../char/size.ts';
import { isThing, normThing, thingFaceHeight } from '../thing/spec.ts';
import type { SetInfo } from '../sets/data.ts';
import type { Timeline } from '../timeline.ts';
import { at30, sec } from '../time.ts';

export type V3 = [number, number, number];
/** fovV = vertical degrees, focus = metres, ap = how much the rest blurs (pixels). */
export type CamKey = { pos: V3; target: V3; fovV: number; focus: number; ap: number };
export type Shot = { name: string; f0: number; f1: number; from: CamKey; to: CamKey; fast: boolean; cut: boolean;
  /** The timeline's frame rate: f0, f1 and follow are in frames at this rate. */
  fps: number;
  /** How far the people in the shot have walked since it began, per frame: the camera goes with them. */
  follow: number[] };

// frames at 30 fps (1.33 s and 4 s), turned into frames at the timeline's rate by at30
const MIN = 40;
const MAX = 120;
const LAST = 30;
const LOW = 0.5; // camera height, metres
const HIGH = 1.3;
/** How much of the gap the camera closes each 1/30 s when it goes with someone walking. */
const LAG = 0.35;

/** s = the one the shot is about, o = the other one (or a spot beside s when alone) */
type Ctx = { s: V3; o: V3; mid: number; side: -1 | 1; span: number; reveal: V3 };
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

/** Cut points with every shot 1.3-4 s long (the last may be 1-4 s), chosen to land on as many wanted frames as possible. */
const cuts = (want: Map<number, number>, frames: number, fps: number): number[] => {
  const max = at30(MAX, fps);
  const best: { score: number; prev: number }[] = [{ score: 0, prev: -1 }];
  const reach = (f: number, min: number) => {
    let top = { score: -Infinity, prev: 0 };
    for (let a = Math.max(0, f - max); a <= f - min; a++) {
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
  const at0 = cuts(want, t.frames, fps);
  const tracks = planActing(t);
  /** The middle of someone's face at a frame. Someone coming in counts as already there, someone leaving as not yet gone. */
  const head = (id: string, f: number): V3 => {
    const i = Math.max(0, t.cast.findIndex((x) => x.id === id));
    const c = t.cast[i];
    const out = (dx: number) => Math.abs(c.x + dx) > OFF - 0.1;
    const { moves } = tracks[i];
    const m = moves.findLast((x) => f >= x.f0);
    let { dx } = walkAt(tracks[i], f);
    if (m && out(m.to)) dx = out(m.from) ? (moves.find((x) => x.f0 > f)?.to ?? 0) : m.from;
    else if (m && out(m.from) && f < m.f1) dx = m.to;
    return [c.x + (out(dx) ? 0 : dx), isThing(c.char) ? thingFaceHeight(c.char) : headHeight(c.char), 0];
  };
  let auto = 0;
  let prev = '';
  return at0.map((f0, i) => {
    const f1 = at0[i + 1] ?? t.frames;
    // the beats this shot shows; a shot starts a few frames into rounding, so allow one frame of slack
    const on = t.beats.filter((b) => frame(b.t1) > f0 + 1 && frame(b.t0) < f1 - 1);
    const b = on[0] ?? t.beats.at(-1)!;
    const s = head(b.who, f0);
    // the second person in the shot: whoever spoke just before, or speaks next
    const bi = t.beats.indexOf(b);
    const partner = [t.beats[bi - 1], ...t.beats.slice(bi + 1)].find((x) => x && x.who !== b.who)?.who;
    // everybody who says a line in this shot has to be in it
    const speaking = [...new Set(on.filter((x) => x.who !== b.who && frame(x.s0 + x.dur * 0.4) < f1).map((x) => x.who))];
    const shared = speaking.length > 0;
    const other = t.cast.find((c) => c.id === (speaking[0] ?? partner)) ?? t.cast.find((c) => c.id !== b.who);
    const group = [b.who, ...(shared ? speaking : other ? [other.id] : [])];
    const wish = on.map((x) => x.cam).find((c) => c && c !== 'auto') ?? '';
    let name = ALIAS[wish] ?? wish;
    // a shot on one face must not run over somebody else's line
    if (shared) {
      const asked = name === 'sweep' && b.cam === 'sweep'; // a reveal may run a little into the next line
      if (!asked && (name === 'sweep' || !SHARED.includes(name) || name === prev)) name = prev === 'two' ? 'wide' : 'two';
    } else if (!IDEAS[name] || name === prev) {
      do name = AUTO[auto++ % AUTO.length]; while (name === prev || (!other && (name === 'over' || name === 'two')));
    }
    prev = name;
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
    const [from, to, focusOn] = IDEAS[name].make({ s, o, mid: middle(f0), side, span, reveal: info.reveal });
    const where = focusOn ? () => 0 : SHARED.includes(name) ? middle : (f: number) => head(b.who, f)[0];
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

/** Where the camera is at a frame. It drifts all the way to the cut; a fast shot does most of its move in the first third of a second. */
export const camAt = (shots: Shot[], f: number): CamKey => {
  const s = shots.findLast((x) => f >= x.f0) ?? shots[0];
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
