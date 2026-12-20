import { type FaceState, paintFace } from './faces';
import { LINE_W, inked, rgba, stroke } from './ink';
import { EXTRAS } from './parts/extras';
import { HAIR } from './parts/hair';
import { TOPS, shell } from './parts/tops';
import type { CharSpec } from './spec';

/** The card is 448x576, painted at 2x; feet stand at (224, 548). */
export const CARD_W = 448;
export const CARD_H = 576;
export const CARD_SCALE = 2;
export const CARD_PX_PER_M = 220;
export const FOOT_Y = 548;

/** Angles in radians. Arm: [how far it is lifted out from the side, how much the elbow bends]. breath and legBend are 0-1. */
export type Pose = {
  lean: number;
  headTilt: number;
  armL: [number, number];
  armR: [number, number];
  legBend: number;
  breath: number;
  /** -1 = turned to the left of the picture, 0 = to the camera, 1 = to the right */
  turn: number;
  /** Walking: where in the step (1 = two steps) and how big the steps are, 0-1. */
  stride: number;
  gait: number;
};

export const REST: Pose = { lean: 0, headTilt: 0, armL: [0.42, -0.2], armR: [0.42, -0.2], legBend: 0, breath: 0, turn: 0, stride: 0, gait: 0 };

const SKIN = '#fcf9f4';
const SHADE = '#d9d6ea';
const R = 80;
const LEG = 124;
const BODY = 112;

const KNOWN: Record<string, string[]> = {
  'top.type': Object.keys(TOPS),
  'bottom.type': ['pants'],
  'shoes.type': ['shoes'],
  'headwear.type': ['none'],
  'hair.style': Object.keys(HAIR),
  facial_hair: ['none'],
  glasses: ['none'],
  build: ['slim', 'average', 'broad'],
  age: ['adult'],
  kind: ['robot'],
  head: ['round', 'squircle', 'rect'],
  extras: Object.keys(EXTRAS),
};

export const knownParts = (spec: CharSpec): { field: string; value: string; known: boolean }[] =>
  Object.entries(KNOWN).flatMap(([field, values]) => {
    const v = field.split('.').reduce<unknown>((o, k) => (o as Record<string, unknown> | undefined)?.[k], spec);
    return (Array.isArray(v) ? v : v ? [v] : []).map((x) => ({ field, value: String(x), known: values.includes(String(x)) }));
  });

const reported = new Set<string>();
export const forgetFallbacks = () => reported.clear();

const headPath = (ctx: CanvasRenderingContext2D, head: CharSpec['head']) => {
  if (head === 'round') return ctx.ellipse(0, 0, R * 1.02, R * 0.98, 0, 0, Math.PI * 2);
  if (head === 'rect') return ctx.roundRect(-R, -R * 0.76, R * 2, R * 1.52, 24);
  // soft squircle: a superellipse
  for (let i = 0; i <= 64; i++) {
    const a = (i / 64) * Math.PI * 2;
    const p = (v: number) => Math.sign(v) * Math.abs(v) ** (2 / 2.7);
    ctx[i ? 'lineTo' : 'moveTo'](p(Math.cos(a)) * R * 0.98, p(Math.sin(a)) * R * 0.97);
  }
  ctx.closePath();
};

const shadeAcross = (ctx: CanvasRenderingContext2D, side: -1 | 1, half: number, top: number, h: number) => {
  // dark edge on the side away from the light
  const g = ctx.createLinearGradient(side * half, 0, -side * half, 0);
  g.addColorStop(0.45, 'rgba(255,255,255,0)');
  g.addColorStop(0.95, rgba('#4a4580', 0.42));
  ctx.fillStyle = g;
  ctx.fillRect(-half * 1.3, top, half * 2.6, h);
};

/** Paints the whole character, feet at (224, 548), into a context already scaled to card units. */
export const paintChar = (
  ctx: CanvasRenderingContext2D,
  spec: CharSpec,
  pose: Pose,
  face: FaceState,
  light: { side: -1 | 1 },
  id = '?',
) => {
  for (const p of knownParts(spec)) {
    const msg = `CHAR_FALLBACK ${id} ${p.field}=${p.value}`;
    if (p.known || reported.has(msg)) continue;
    reported.add(msg);
    console.log(msg);
  }
  const robot = spec.kind === 'robot';
  const line = spec.line;
  const half = { slim: 44, average: 49, broad: 57 }[spec.build ?? 'average'] ?? 49;
  const legLen = LEG - pose.legBend * 18;
  const bottom = spec.bottom?.color ?? '#3a4366';

  ctx.save();
  ctx.translate(CARD_W / 2, FOOT_Y);
  ctx.scale(spec.height ?? 1, spec.height ?? 1);

  const turn = pose.turn;
  const side = Math.abs(turn);
  const way: -1 | 1 = turn < 0 ? -1 : 1;
  const thin = 1 - 0.2 * side; // a turned body is narrower

  // legs: thin noodles planted on the ground (or stepping), then shoes; turned shoes point the same way
  for (const s of side > 0.3 ? [way, -way] : [-1, 1]) {
    const phase = pose.stride * Math.PI * 2 + (s > 0 ? Math.PI : 0);
    const fx = s * 25 * (1 - 0.45 * side) + way * Math.sin(phase) * 26 * pose.gait;
    const fy = -Math.max(0, Math.cos(phase)) * 15 * pose.gait;
    const knee = way * 12 * pose.gait;
    const leg = () => {
      ctx.moveTo(s * half * 0.46 * thin, -legLen - 6);
      ctx.bezierCurveTo(s * (half * 0.5 * thin + pose.legBend * 26) + knee, -legLen * 0.62, fx + s * pose.legBend * 16 + knee, -legLen * 0.35 + fy, fx, fy - 10);
    };
    stroke(ctx, leg, line, 21);
    stroke(ctx, leg, bottom, 9);
    const toe = side > 0.3 ? way : s;
    inked(ctx, () => {
      ctx.moveTo(fx - toe * 13, fy);
      ctx.bezierCurveTo(fx - toe * 15, fy - 20, fx + toe * 15, fy - 22, fx + toe * 23, fy - 5);
      ctx.quadraticCurveTo(fx + toe * 25, fy, fx + toe * 19, fy);
      ctx.closePath();
    }, spec.shoes?.color ?? '#3a3f52', line, 6);
  }

  // everything above the hips leans together
  ctx.translate(0, -legLen);
  ctx.rotate(pose.lean);
  ctx.translate(0, -BODY - pose.breath);

  // arms: noodles that bow outward, with a small round mitten
  const seg = robot ? 36 : 47;
  const arm = (s: -1 | 1) => {
    const [lift, bend] = s < 0 ? pose.armL : pose.armR;
    const sx = s * half * 0.86 * (1 - 0.45 * side);
    const sy = 16;
    const ex = sx + s * Math.sin(lift) * seg;
    const ey = sy + Math.cos(lift) * seg;
    const hx = ex + s * Math.sin(lift + bend) * seg;
    const hy = ey + Math.cos(lift + bend) * seg;
    const bow = 18 * Math.max(0, 1 - Math.abs(bend));
    const path = () => {
      ctx.moveTo(sx, sy);
      ctx.quadraticCurveTo(2 * ex - (sx + hx) / 2 + s * Math.cos(lift) * bow, 2 * ey - (sy + hy) / 2 - Math.sin(lift) * bow, hx, hy);
    };
    stroke(ctx, path, line, 20);
    stroke(ctx, path, spec.top.color, 8.5);
    ctx.fillStyle = line;
    ctx.beginPath();
    ctx.arc(hx, hy, robot ? 13 : 15, 0, Math.PI * 2);
    ctx.fill();
  };
  // turned, the arm on the side it looks to is behind the body
  const behind = side > 0.3;
  if (behind) arm(way);

  // body
  ctx.save();
  ctx.scale(thin, 1);
  inked(ctx, () => {
    ctx.moveTo(-half * 0.8, -6);
    ctx.bezierCurveTo(-half * 1.04, 22, -half * 1.1, 76, -half, BODY);
    ctx.quadraticCurveTo(0, BODY + 12, half, BODY);
    ctx.bezierCurveTo(half * 1.1, 76, half * 1.04, 22, half * 0.8, -6);
    ctx.closePath();
  }, spec.top.color, line, LINE_W, () => {
    ctx.translate(turn * 17, 0);
    (robot ? shell : TOPS[spec.top.type ?? 'tshirt'])?.(ctx, spec);
    ctx.translate(-turn * 17, 0);
    shadeAcross(ctx, light.side, half, -12, BODY + 30);
  });
  ctx.translate(turn * 15, 0);
  for (const x of spec.extras ?? []) EXTRAS[x]?.(ctx, spec);
  ctx.restore();

  arm(behind ? (-way as -1 | 1) : -1);
  if (!behind) arm(1);

  // head sits straight on the body, no neck
  ctx.translate(0, robot ? -54 : -66);
  ctx.rotate(pose.headTilt);
  inked(ctx, () => headPath(ctx, spec.head), SKIN, line, LINE_W, () => {
    ctx.fillStyle = SHADE;
    ctx.fillRect(-R * 1.2, -R * 1.2, R * 2.4, R * 2.4);
    const g = ctx.createRadialGradient(light.side * R * 0.32, -R * 0.22, R * 0.75, light.side * R * 0.32, -R * 0.22, R * 1.28);
    g.addColorStop(0, SKIN);
    g.addColorStop(1, rgba(SKIN, 0));
    ctx.fillStyle = g;
    ctx.fillRect(-R * 1.2, -R * 1.2, R * 2.4, R * 2.4);
  });
  if (robot) {
    inked(ctx, () => ctx.roundRect(-5, -R * 0.76 - 22, 10, 20, 4), '#c9d1da', line, 5);
    inked(ctx, () => ctx.arc(0, -R * 0.76 - 26, 8, 0, Math.PI * 2), '#e64639', line, 5);
  } else {
    HAIR[spec.hair?.style ?? 'short']?.(ctx, spec);
  }
  // the face slides to the side it looks to and gets narrower, like a drawing on a ball
  ctx.translate(turn * (robot ? 11 : 25), 0);
  ctx.scale(1 - 0.15 * side, 1);
  paintFace(ctx, spec, face);
  ctx.restore();
};
