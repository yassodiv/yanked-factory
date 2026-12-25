// Paints a ThingSpec with the characters' own ink: the same inked() outline, the same violet shade, the same faces.
import { type FaceState, paintFace } from '../char/faces';
import { LINE_W, inked, shadeAcross, stroke, withInk } from '../char/ink';
import type { Mood } from '../char/moods';
import { clear } from '../char/parts/color';
import { PIVOTS, type Part, type ThingSpec, normThing, thingCard } from './spec';

/** What moves a thing at one frame. t = seconds; travel_m = metres walked or rolled so far (always forward);
 * gait = how much it is walking now, 0-1; open = mouth 0-1; turn = where it looks (-1 left .. 1 right);
 * facing = which way a side-view thing points (-1 left, 1 right). */
export type ThingAnim = { t: number; travel_m: number; gait: number; open: number; mood: Mood; blink: number; turn: number; facing: -1 | 1 };
export const THING_REST: ThingAnim = { t: 0, travel_m: 0, gait: 0, open: 0, mood: 'neutral', blink: 0, turn: 0, facing: 1 };

const PX = 220; // card pixels a metre, the same as characters
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;
const WHITE = '#fcf9f4'; // the characters' skin white
const DARK = '#3a4366'; // the characters' default trousers

type M = [number, number, number, number, number, number];
const I: M = [1, 0, 0, 1, 0, 0];
const mul = (A: M, B: M): M => [
  A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1],
  A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3],
  A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5],
];
const T = (x: number, y: number): M => [1, 0, 0, 1, x, y];
const R = (a: number): M => [Math.cos(a), Math.sin(a), -Math.sin(a), Math.cos(a), 0, 0];
const apply = (m: M, x: number, y: number): [number, number] => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];

const hash = (s: string) => [...s].reduce((h, c) => (Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0), 2166136261);
const rand = (seed: number) => () => {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 4294967296;
};

/** A part's pivot in card pixels (y down), at rest. */
const pivotPx = (p: Part): [number, number] => {
  const [fx, fy] = typeof p.pivot === 'string' ? PIVOTS[p.pivot] : p.pivot;
  const [dx, dy] = apply(R((p.rot ?? 0) * DEG), fx * p.w * PX, -fy * p.h * PX);
  return [p.x * PX + dx, -p.y * PX + dy];
};

/** Metres per stride (two steps): the rig's, or by height. */
const strideOf = (s: ThingSpec) => s.rig.walk ?? Math.min(2.5, Math.max(0.35, s.size.h_m * 0.5));

/** Every joint's angle (radians, clockwise on screen) and drop (card pixels), and how the body bobs. */
export const thingPose = (s: ThingSpec, a: ThingAnim) => {
  const cycles = a.travel_m / strideOf(s);
  const idle = s.rig.idle ?? 1;
  const joints = new Map<string, { angle: number; dy: number }>();
  let swings = 0;
  for (const p of s.parts) {
    const j = p.joint;
    if (!j) continue;
    const rng = j.range * DEG;
    let angle = 0;
    let dy = 0;
    if (j.kind === 'spin') {
      // a wheel turns its own rim's length for every metre it rolls; speed adds a steady turn (fans, propellers)
      angle = a.travel_m / Math.max(0.01, Math.min(p.w, p.h) / 2) + a.t * (j.speed ?? 0) * TAU;
    } else if (j.kind === 'swing') {
      const phase = j.phase ?? (swings++ % 2) * 0.5;
      const still = j.speed ? Math.sin(TAU * (a.t * j.speed + phase)) * idle : 0;
      angle = rng * (a.gait * Math.sin(TAU * (cycles + phase)) + (1 - a.gait) * still);
    } else if (j.kind === 'jaw') {
      const [fx, fy] = typeof p.pivot === 'string' ? PIVOTS[p.pivot] : p.pivot;
      // hinged on a side it swings down, hinged on top or in the middle it drops
      if (Math.abs(fx) >= Math.abs(fy) && fx !== 0) angle = a.open * rng * (fx < 0 ? 1 : -1);
      else dy = a.open * p.h * PX * Math.min(0.7, j.range / 60);
    } else if (j.kind === 'bob') {
      dy = -Math.sin(TAU * (a.t * (j.speed ?? 0.8) + (j.phase ?? 0))) * (j.range / 100) * PX * idle;
    } else {
      angle = Math.sin(TAU * (a.t * (j.speed ?? 1.2) * (1 + a.gait) + (j.phase ?? 0))) * rng * idle;
    }
    joints.set(p.id, { angle, dy });
  }
  // the body breathes standing still, bobs once a step walking, and rocks a little rolling
  const bob = s.rig.bob ?? 1;
  const h = s.size.h_m * PX;
  const rise = Math.sin((a.t * TAU) / 2.8) * 0.008 * h * bob * (1 - a.gait) + Math.abs(Math.cos(TAU * cycles)) * 0.025 * h * a.gait * (s.rig.type === 'wheels' ? 0.3 : 1);
  const rock = s.rig.type === 'wheels' ? (s.rig.roll ?? 0.5) * a.gait * Math.sin(a.travel_m * 9) * 0.02 : 0;
  return { joints, rise, rock };
};

/** Parts on the ground (wheels, legs at the root) do not bob with the body. */
const grounded = (p: Part) => !p.parent && (p.joint?.kind === 'spin' || p.joint?.kind === 'swing');

/** The motion of every part: where its own drawing goes, from its parents' joints, its joint and the body. */
const motions = (s: ThingSpec, pose: ReturnType<typeof thingPose>) => {
  const byId = new Map(s.parts.map((p) => [p.id, p]));
  const body = mul(T(0, -pose.rise), R(pose.rock));
  const out = new Map<string, M>();
  const of = (p: Part): M => {
    const hit = out.get(p.id);
    if (hit) return hit;
    const up = p.parent ? of(byId.get(p.parent)!) : grounded(p) ? I : body;
    const j = pose.joints.get(p.id);
    let m = up;
    if (j) {
      const [px, py] = pivotPx(p);
      m = mul(m, mul(T(px, py + j.dy), mul(R(j.angle), T(-px, -py))));
    }
    out.set(p.id, m);
    return m;
  };
  for (const p of s.parts) of(p);
  return out;
};

/** The outline of a shape part, W x H card pixels around (0, 0). Also draws the free parts on characters. */
export const shapePath = (ctx: CanvasRenderingContext2D, p: Pick<Part, 'id' | 'shape' | 'r' | 'pts'>, W: number, H: number) => {
  const pts = (list: [number, number][], round: number) => {
    const q = list.map(([x, y]) => [x * W, -y * H]);
    const lerp = (a: number[], b: number[], k: number) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
    if (round <= 0) {
      q.forEach(([x, y], i) => ctx[i ? 'lineTo' : 'moveTo'](x, y));
    } else {
      q.forEach((c, i) => {
        const a = lerp(c, q[(i + q.length - 1) % q.length], round / 2);
        const b = lerp(c, q[(i + 1) % q.length], round / 2);
        ctx[i ? 'lineTo' : 'moveTo'](a[0], a[1]);
        ctx.quadraticCurveTo(c[0], c[1], b[0], b[1]);
      });
    }
    ctx.closePath();
  };
  switch (p.shape) {
    case 'ellipse':
      return ctx.ellipse(0, 0, W / 2, H / 2, 0, 0, TAU);
    case 'rrect':
      return ctx.roundRect(-W / 2, -H / 2, W, H, ((p.r ?? 0.35) * Math.min(W, H)) / 2);
    case 'capsule':
      return ctx.roundRect(-W / 2, -H / 2, W, H, Math.min(W, H) / 2);
    case 'tri':
      return pts([[0, 0.5], [0.5, -0.5], [-0.5, -0.5]], p.r ?? 0.15);
    case 'arc':
      // a dome: the top half of an ellipse, flat at the bottom
      ctx.ellipse(0, H / 2, W / 2, H, 0, Math.PI, TAU);
      return ctx.closePath();
    case 'poly':
      return pts(p.pts ?? [[0, 0.5], [0.5, -0.5], [-0.5, -0.5]], p.r ?? 0);
    default: {
      // blob: a lumpy ellipse, the same lumps every frame (seeded by the part's id)
      const next = rand(hash(p.id));
      const n = 9;
      const lump = (p.r ?? 0.5) * 0.22;
      const ring: [number, number][] = Array.from({ length: n }, (_, i) => {
        const ang = (i / n) * TAU + 0.3;
        const k = 1 + lump * (next() * 2 - 1);
        return [(Math.cos(ang) * k) / 2, (Math.sin(ang) * k) / 2];
      });
      return pts(ring, 1);
    }
  }
};

const resolve = (s: ThingSpec, c: string) =>
  c === 'line' ? s.line : clear(c === 'white' ? WHITE : c === 'dark' ? DARK : (s.palette as Record<string, string>)[c] ?? c);

/** The small marks inside a part (stripes, dots, spots, line); res turns a colour name into #rrggbb. */
export const paintDetails = (ctx: CanvasRenderingContext2D, res: (c: string) => string, line: string, p: Pick<Part, 'id' | 'detail'>, W: number, H: number) => {
  for (const d of p.detail ?? []) {
    const col = d.color ? res(d.color) : line;
    if (d.type === 'stripes') {
      const n = d.n ?? 3;
      const v = d.dir === 'v';
      const len = v ? W : H;
      for (let i = 0; i < n; i++) {
        const at = -len / 2 + ((i + 0.5) * len) / n;
        if (d.color) {
          // coloured bands
          const bw = len / (n * 2.2);
          ctx.fillStyle = col;
          if (v) ctx.fillRect(at - bw / 2, -H, bw, H * 2);
          else ctx.fillRect(-W, at - bw / 2, W * 2, bw);
        } else {
          stroke(ctx, () => {
            if (v) {
              ctx.moveTo(at, -H);
              ctx.lineTo(at, H);
            } else {
              ctx.moveTo(-W, at);
              ctx.lineTo(W, at);
            }
          }, col, 4);
        }
      }
    } else if (d.type === 'dots') {
      const n = d.n ?? 3;
      const r = Math.max(2.5, Math.min(W / (3 * n), H * 0.14));
      ctx.fillStyle = col;
      for (let i = 0; i < n; i++) {
        ctx.beginPath();
        ctx.arc(-W / 2 + ((i + 0.5) * W) / n, 0, r, 0, TAU);
        ctx.fill();
      }
    } else if (d.type === 'spots') {
      const next = rand(hash(`${p.id}spots`));
      ctx.fillStyle = d.color ? col : res('second');
      for (let i = 0; i < (d.n ?? 4); i++) {
        const r = Math.min(W, H) * (0.08 + next() * 0.1);
        ctx.beginPath();
        ctx.ellipse((next() - 0.5) * W * 0.8, (next() - 0.5) * H * 0.8, r * 1.2, r, next() * 3, 0, TAU);
        ctx.fill();
      }
    } else {
      stroke(ctx, () => {
        ctx.moveTo((d.x1 ?? -0.4) * W, -(d.y1 ?? 0) * H);
        ctx.lineTo((d.x2 ?? 0.4) * W, -(d.y2 ?? 0) * H);
      }, col, 5);
    }
  }
};

const normed = new WeakMap<object, { spec: ThingSpec; fixes: string[] }>();
/** normThing, once per spec object. */
export const thingOf = (raw: unknown) => {
  if (!raw || typeof raw !== 'object') return normThing(raw);
  let n = normed.get(raw);
  if (!n) normed.set(raw, (n = normThing(raw)));
  return n;
};

const reported = new Set<string>();
export const forgetThingFallbacks = () => reported.clear();

/** Paints a thing into a context already scaled to card units: the card is thingCard(spec), the ground middle at
 * (w / 2, foot). Same ink, shade and faces as the characters; lines stay 8.5 card pixels (220 a metre).
 * ink < 1 (the story hero, drawn 1/ink times its size): every line is that much finer, so on screen it matches. */
export const paintThing = (ctx: CanvasRenderingContext2D, raw: unknown, anim: ThingAnim, light: { side: -1 | 1 }, id = '?', ink = 1) =>
  ink === 1 ? paintThingAt(ctx, raw, anim, light, id, 1) : withInk(ink, () => paintThingAt(ctx, raw, anim, light, id, ink));

const paintThingAt = (ctx: CanvasRenderingContext2D, raw: unknown, anim: ThingAnim, light: { side: -1 | 1 }, id: string, ink: number) => {
  const { spec: s, fixes } = thingOf(raw);
  for (const f of fixes) {
    const msg = `THING_FALLBACK ${id} ${f}`;
    if (reported.has(msg)) continue;
    reported.add(msg);
    console.log(msg);
  }
  const card = thingCard(s);
  const pose = thingPose(s, anim);
  const moved = motions(s, pose);
  const mirror = s.view === 'side' && anim.facing < 0;
  const side = (mirror ? -light.side : light.side) as -1 | 1;
  const hasJaw = s.parts.some((p) => p.joint?.kind === 'jaw');
  const order = s.parts.map((p, i) => ({ p, i })).sort((a, b) => a.p.z - b.p.z || a.i - b.i);

  ctx.save();
  ctx.translate(card.w / 2, card.foot);
  if (mirror) ctx.scale(-1, 1);
  for (const { p } of order) {
    const W = p.w * PX;
    const H = p.h * PX;
    const m = mul(moved.get(p.id)!, mul(T(p.x * PX, -p.y * PX), R((p.rot ?? 0) * DEG)));
    // a thin part gets a thinner line, judged by how big it is on screen (W / ink); inked() multiplies by ink again
    const lw = ink === 1 ? Math.min(LINE_W, Math.max(4, Math.min(W, H) / 3.5)) : Math.min(LINE_W, Math.max(4, Math.min(W, H) / ink / 3.5));
    const path = () => {
      ctx.save();
      ctx.transform(...m);
      shapePath(ctx, p, W, H);
      ctx.restore();
    };
    const shaded = p.shade ?? Math.min(p.w, p.h) >= 0.12;
    inked(ctx, path, resolve(s, p.color), s.line, lw, () => {
      ctx.save();
      ctx.transform(...m);
      paintDetails(ctx, (c) => resolve(s, c), s.line, p, W, H);
      ctx.restore();
      if (!shaded) return;
      // the shade lies across the part as the picture shows it, whatever way the part is turned
      const [cx, cy] = apply(m, 0, 0);
      const a = Math.atan2(m[1], m[0]);
      const hw = (Math.abs(W * Math.cos(a)) + Math.abs(H * Math.sin(a))) / 2;
      const hh = (Math.abs(W * Math.sin(a)) + Math.abs(H * Math.cos(a))) / 2;
      ctx.save();
      ctx.translate(cx, 0);
      shadeAcross(ctx, side, hw, cy - hh - 12, hh * 2 + 24);
      ctx.restore();
    });
    const f = s.face;
    if (f && f.part === p.id && f.style !== 'none') {
      const face: FaceState = { mood: anim.mood, open: anim.open, blink: anim.blink };
      ctx.save();
      ctx.transform(...m);
      ctx.translate(f.x * W, -f.y * H);
      if (s.view === 'front') {
        // like a character's face: slides toward where it looks and gets narrower
        ctx.translate(anim.turn * 25 * f.scale, 0);
        ctx.scale(1 - 0.15 * Math.abs(anim.turn), 1);
      }
      ctx.scale(f.scale, f.scale);
      if (f.whites) {
        for (const k of [-27, 27]) { // where char/faces.ts puts the eyes
          ctx.beginPath();
          ctx.ellipse(k, -8, 22, 24, 0, 0, Math.PI * 2);
          ctx.fillStyle = f.whites;
          ctx.fill();
          ctx.strokeStyle = s.line;
          ctx.lineWidth = 5;
          ctx.stroke();
        }
      }
      paintFace(ctx, { kind: f.style === 'screen' ? 'robot' : undefined, line: s.line, eyes: s.palette.eyes }, face, f.mouth ?? !hasJaw);
      ctx.restore();
    }
  }
  ctx.restore();
};

const r = (v: number, step: number) => Math.round(v / step);

/** Everything that changes a thing's painting at a frame, rounded below what can be seen (for the texture cache):
 * wheel angles mod 2 pi, jaw, wag and leg angles, drops, the body's bob and rock, the face, the facing. */
export const thingKeyParts = (raw: unknown, a: ThingAnim): (string | number | boolean)[] => {
  const { spec: s } = thingOf(raw);
  const pose = thingPose(s, a);
  // angles in 600ths of a turn (0.01 rad), taken mod a whole turn: a wheel that went round once paints the same
  const turn = (v: number) => ((Math.round(v / (TAU / 600)) % 600) + 600) % 600;
  const joints = [...pose.joints.values()].flatMap((j) => [turn(j.angle), r(j.dy, 0.25)]);
  return [...joints, r(pose.rise, 0.25), r(pose.rock, 0.003), s.view === 'front' ? r(a.turn, 0.04) : 0, a.facing, a.mood, r(a.open, 0.1), a.blink > 0.5];
};
