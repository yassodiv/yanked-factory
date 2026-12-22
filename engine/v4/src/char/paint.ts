import { paintDetails, shapePath } from '../thing/paint';
import { type FaceState, paintFace } from './faces';
import { type Anchor, type CharPart, type EyeStyle, normCharParts, normEyeStyle } from './free';
import { LINE_W, inked, rgba, shadeAcross, stroke } from './ink';
import { clear } from './parts/color';
import { EXTRAS, backpackBack } from './parts/extras';
import { FACE_EXTRAS, FACIAL, GLASSES, GLASSES_BACK, ON_JAW, earrings, wrinkles } from './parts/facewear';
import { HAIR, HAIR_BACK } from './parts/hair';
import { HEADWEAR } from './parts/headwear';
import { type P, SHOES, cuff, firstPart, trace } from './parts/limbs';
import { HEM, SHORT_SLEEVES, TOPS, shell } from './parts/tops';
import { BODY, R, byAge } from './size';
import type { CharSpec } from './spec';

export { CARD_PX_PER_M, headHeight } from './size';

/** The card is 448x576, painted at 2x; feet stand at (224, 548). */
export const CARD_W = 448;
export const CARD_H = 576;
export const CARD_SCALE = 2;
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

const KNOWN: Record<string, string[]> = {
  'top.type': Object.keys(TOPS),
  'top.sleeves': ['long', 'short', 'none'],
  'bottom.type': ['pants', 'shorts', 'skirt'],
  'shoes.type': Object.keys(SHOES),
  'headwear.type': Object.keys(HEADWEAR),
  'hair.style': Object.keys(HAIR),
  facial_hair: Object.keys(FACIAL),
  glasses: Object.keys(GLASSES),
  build: ['slim', 'average', 'broad'],
  age: ['adult', 'kid', 'old'],
  kind: ['robot'],
  head: ['round', 'squircle', 'rect'],
  extras: [...Object.keys(EXTRAS), ...Object.keys(FACE_EXTRAS), 'earrings'],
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




type Free = { at: Record<Anchor, { back: CharPart[]; front: CharPart[] }>; eye_style?: EyeStyle; fixes: string[] };
const freeCache = new WeakMap<object, Free>();
/** The free parts (checked by normCharParts) sorted into their anchors, under (z < 0) and over, by z; the eye style. */
const freeOf = (look: CharSpec): Free | undefined => {
  if (look.parts === undefined && look.eye_style === undefined) return undefined;
  const hit = freeCache.get(look);
  if (hit) return hit;
  const ps = normCharParts(look.parts);
  const es = normEyeStyle(look.eye_style);
  const at = Object.fromEntries((['head', 'face', 'torso', 'handL', 'handR', 'legs'] as const).map((a) => [a, { back: [], front: [] }])) as unknown as Free['at'];
  ps.parts.map((p, i) => ({ p, i })).sort((a, b) => a.p.z - b.p.z || a.i - b.i).forEach(({ p }) => at[p.anchor][p.z < 0 ? 'back' : 'front'].push(p));
  const free: Free = { at, eye_style: es.eye_style, fixes: [...ps.fixes, ...es.fixes] };
  freeCache.set(look, free);
  return free;
};

const PX = 220; // card pixels a metre (CARD_PX_PER_M)
const DEG = Math.PI / 180;
const DARK = '#3a4366';

/** Paints free parts around (0, 0) of the current frame, y up, with the Things' shapes and details and the same
 * inked() outline and violet shade as the rest of the character. */
const paintFree = (ctx: CanvasRenderingContext2D, list: CharPart[], res: (c: string) => string, line: string, side: -1 | 1) => {
  for (const p of list) {
    const W = p.w * PX;
    const H = p.h * PX;
    const a = (p.rot ?? 0) * DEG;
    const lw = Math.min(LINE_W, Math.max(4, Math.min(W, H) / 3.5));
    const place = () => {
      ctx.translate(p.x * PX, -p.y * PX);
      ctx.rotate(a);
    };
    const path = () => {
      ctx.save();
      place();
      shapePath(ctx, p, W, H);
      ctx.restore();
    };
    inked(ctx, path, res(p.color), line, lw, () => {
      ctx.save();
      place();
      paintDetails(ctx, res, line, p, W, H);
      ctx.restore();
      if (!(p.shade ?? Math.min(p.w, p.h) >= 0.12)) return;
      const hw = (Math.abs(W * Math.cos(a)) + Math.abs(H * Math.sin(a))) / 2;
      const hh = (Math.abs(W * Math.sin(a)) + Math.abs(H * Math.cos(a))) / 2;
      ctx.save();
      ctx.translate(p.x * PX, -p.y * PX);
      shadeAcross(ctx, side, hw, -hh - 12, hh * 2 + 24);
      ctx.restore();
    });
  }
};

/** The same look, with every colour that is too close to the outline made lighter. */
const readable = (spec: CharSpec): CharSpec => {
  const part = <T extends { color?: string; color2?: string }>(p: T | undefined) =>
    p && { ...p, ...(p.color && { color: clear(p.color) }), ...(p.color2 && { color2: clear(p.color2) }) };
  return {
    ...spec,
    top: part(spec.top)!,
    bottom: part(spec.bottom),
    shoes: part(spec.shoes),
    headwear: part(spec.headwear),
    hair: part(spec.hair),
    acc_color: spec.acc_color && clear(spec.acc_color),
  };
};

/** Paints the whole character, feet at (224, 548), into a context already scaled to card units. */
export const paintChar = (
  ctx: CanvasRenderingContext2D,
  look: CharSpec,
  pose: Pose,
  face: FaceState,
  light: { side: -1 | 1 },
  id = '?',
) => {
  for (const p of knownParts(look)) {
    const msg = `CHAR_FALLBACK ${id} ${p.field}=${p.value}`;
    if (p.known || reported.has(msg)) continue;
    reported.add(msg);
    console.log(msg);
  }
  const free = freeOf(look);
  for (const f of free?.fixes ?? []) {
    const msg = `CHAR_FALLBACK ${id} ${f}`;
    if (reported.has(msg)) continue;
    reported.add(msg);
    console.log(msg);
  }
  const spec = readable(look);
  if (look.eye_style !== undefined) spec.eye_style = free?.eye_style;
  const robot = spec.kind === 'robot';
  const line = spec.line;
  const half = { slim: 44, average: 49, broad: 57 }[spec.build ?? 'average'] ?? 49;
  const age = byAge(spec);
  const old = spec.age === 'old';
  const size = (spec.height ?? 1) * age.size;
  const legLen = age.leg - pose.legBend * 18;
  const bottom = spec.bottom?.color ?? '#3a4366';
  const top = spec.top.type ?? 'tshirt';
  const [hem, flare] = (!robot && HEM[top]) || [0, 1];
  const shorts = !robot && spec.bottom?.type === 'shorts';
  const skirt = !robot && spec.bottom?.type === 'skirt';
  const bareLegs = shorts || skirt || (!robot && top === 'dress');
  const res = (c: string) => {
    if (c === 'line') return line;
    const named: Record<string, string | undefined> = {
      main: spec.top.color, second: spec.top.color2 ?? spec.bottom?.color ?? DARK, accent: spec.acc_color ?? '#e63946',
      eyes: spec.eye_style?.pupil ?? '#d62828', white: SKIN, skin: SKIN, dark: DARK,
    };
    return clear(named[c] ?? c);
  };
  /** Free parts at one anchor, under or over; clipTo keeps the clipped ones inside a shape of the current frame. */
  const parts = (anchor: Anchor, layer: 'back' | 'front', lightSide: -1 | 1 = light.side, clipTo?: () => void) => {
    const list = free?.at[anchor][layer];
    if (!list?.length) return;
    const open = clipTo ? list.filter((p) => !p.clip) : list;
    paintFree(ctx, open, res, line, lightSide);
    if (!clipTo || open.length === list.length) return;
    ctx.save();
    ctx.beginPath();
    clipTo();
    ctx.clip();
    paintFree(ctx, list.filter((p) => p.clip), res, line, lightSide);
    ctx.restore();
  };

  ctx.save();
  ctx.translate(CARD_W / 2, FOOT_Y);
  ctx.scale(size, size);

  const turn = pose.turn;
  const side = Math.abs(turn);
  const way: -1 | 1 = turn < 0 ? -1 : 1;
  const thin = 1 - 0.2 * side; // a turned body is narrower

  parts('legs', 'back');
  // legs: thin noodles planted on the ground (or stepping), then shoes; turned shoes point the same way
  for (const s of side > 0.3 ? [way, -way] : [-1, 1]) {
    const phase = pose.stride * Math.PI * 2 + (s > 0 ? Math.PI : 0);
    const fx = s * 25 * (1 - 0.45 * side) + way * Math.sin(phase) * 26 * pose.gait;
    const fy = -Math.max(0, Math.cos(phase)) * 15 * pose.gait;
    const knee = way * 12 * pose.gait;
    const leg: P[] = [
      [s * half * 0.46 * thin, -legLen - 6],
      [s * (half * 0.5 * thin + pose.legBend * 26) + knee, -legLen * 0.62],
      [fx + s * pose.legBend * 16 + knee, -legLen * 0.35 + fy],
      [fx, fy - 10],
    ];
    stroke(ctx, () => trace(ctx, leg), line, 21);
    stroke(ctx, () => trace(ctx, leg), bareLegs ? SKIN : bottom, 9);
    if (shorts) cuff(ctx, leg, 0.5, bottom, line, 38);
    (SHOES[spec.shoes?.type ?? 'shoes'] ?? SHOES.shoes)(ctx, { x: fx, y: fy, toe: side > 0.3 ? way : s, leg, color: spec.shoes?.color, line });
  }

  parts('legs', 'front');

  // everything above the hips leans together
  ctx.translate(0, -legLen);
  ctx.rotate(pose.lean);
  ctx.translate(0, -BODY - pose.breath);

  // the head of the old hangs lower and forward
  const toHead = () => {
    ctx.translate(age.stoop * turn * 1.6, (robot ? -54 : -66) - R * (age.head - 1) + age.stoop);
    ctx.rotate(pose.headTilt);
    ctx.scale(age.head, age.head);
  };
  const style = spec.hair?.style ?? 'short';
  const hat = (spec.headwear?.type ?? 'none') !== 'none';

  // things behind the body
  if (!robot) {
    if (spec.extras?.includes('backpack')) backpackBack(ctx, spec, half, turn);
    ctx.save();
    toHead();
    HAIR_BACK[style]?.(ctx, spec, { turn, hat });
    ctx.restore();
  }
  if (free) {
    // free parts behind the body: a cape or wings on the torso, a long braid or horns behind the head
    ctx.save();
    ctx.scale(thin * (half / 49), 1);
    parts('torso', 'back');
    ctx.restore();
    ctx.save();
    toHead();
    parts('head', 'back');
    ctx.restore();
  }
  if (skirt) {
    inked(ctx, () => {
      ctx.moveTo(-half * 0.9 * thin, BODY - 14);
      ctx.lineTo(half * 0.9 * thin, BODY - 14);
      ctx.lineTo(half * 1.32 * thin, BODY + 46);
      ctx.quadraticCurveTo(0, BODY + 60, -half * 1.32 * thin, BODY + 46);
      ctx.closePath();
    }, bottom, line, LINE_W, () => {
      stroke(ctx, () => {
        for (const s of [-1, 0, 1]) {
          ctx.moveTo(s * 17, BODY + 18);
          ctx.lineTo(s * 24, BODY + 60);
        }
      }, line, 4);
    });
  }

  // arms: noodles that bow outward, with a small round mitten
  const seg = robot ? 36 : 47;
  const sleeve = !robot && top === 'overalls' ? (spec.top.color2 ?? '#f7f5f0') : spec.top.color;
  const sleeves = spec.top.sleeves;
  const bareArms = !robot && (sleeves ? sleeves !== 'long' : SHORT_SLEEVES.includes(top));
  const noSleeves = !robot && sleeves === 'none';
  const arm = (s: -1 | 1) => {
    const [lift, bend] = s < 0 ? pose.armL : pose.armR;
    const sx = s * half * 0.86 * (1 - 0.45 * side);
    const sy = 16;
    const ex = sx + s * Math.sin(lift) * seg;
    const ey = sy + Math.cos(lift) * seg;
    const hx = ex + s * Math.sin(lift + bend) * seg;
    const hy = ey + Math.cos(lift + bend) * seg;
    const bow = 18 * Math.max(0, 1 - Math.abs(bend));
    const limb: P[] = [
      [sx, sy],
      [2 * ex - (sx + hx) / 2 + s * Math.cos(lift) * bow, 2 * ey - (sy + hy) / 2 - Math.sin(lift) * bow],
      [hx, hy],
    ];
    stroke(ctx, () => trace(ctx, limb), line, 20);
    stroke(ctx, () => trace(ctx, limb), noSleeves ? SKIN : sleeve, 8.5);
    if (bareArms && !noSleeves) {
      stroke(ctx, () => trace(ctx, firstPart([...limb].reverse(), 0.6)), SKIN, 8.5);
      cuff(ctx, limb, 0.46, sleeve, line, 28);
    }
    // what the hand holds turns with the forearm; x points away from the body for both hands
    const hand = s < 0 ? 'handL' : 'handR';
    const toHand = () => {
      ctx.translate(hx, hy);
      ctx.rotate(-s * (lift + bend));
      ctx.scale(s, 1);
    };
    if (free?.at[hand].back.length) {
      ctx.save();
      toHand();
      parts(hand, 'back', (light.side * s) as -1 | 1);
      ctx.restore();
    }
    ctx.fillStyle = line;
    ctx.beginPath();
    ctx.arc(hx, hy, robot ? 13 : 15, 0, Math.PI * 2);
    ctx.fill();
    if (free?.at[hand].front.length) {
      ctx.save();
      toHand();
      parts(hand, 'front', (light.side * s) as -1 | 1);
      ctx.restore();
    }
  };
  // turned, the arm on the side it looks to is behind the body
  const behind = side > 0.3;
  if (behind) arm(way);

  // body
  ctx.save();
  ctx.scale(thin, 1);
  inked(ctx, () => {
    ctx.moveTo(-half * 0.8, -6);
    ctx.bezierCurveTo(-half * 1.04, 22, -half * 1.1, 76, -half * flare, BODY + hem);
    ctx.quadraticCurveTo(0, BODY + hem + 12, half * flare, BODY + hem);
    ctx.bezierCurveTo(half * 1.1, 76, half * 1.04, 22, half * 0.8, -6);
    ctx.closePath();
  }, spec.top.color, line, LINE_W, () => {
    ctx.translate(turn * 17, 0);
    (robot ? shell : TOPS[top])?.(ctx, spec);
    if (free?.at.torso.front.some((p) => p.clip)) {
      // clothes cut to the body (a tank top's neck, a vest), under the body's shade
      ctx.save();
      ctx.scale(half / 49, 1);
      paintFree(ctx, free.at.torso.front.filter((p) => p.clip), res, line, light.side);
      ctx.restore();
    }
    ctx.translate(-turn * 17, 0);
    shadeAcross(ctx, light.side, half * flare, -12, BODY + hem + 30);
  });
  ctx.translate(turn * 15, 0);
  for (const x of spec.extras ?? []) EXTRAS[x]?.(ctx, spec, half);
  if (free?.at.torso.front.some((p) => !p.clip)) {
    ctx.save();
    ctx.scale(half / 49, 1);
    paintFree(ctx, free.at.torso.front.filter((p) => !p.clip), res, line, light.side);
    ctx.restore();
  }
  ctx.restore();

  arm(behind ? (-way as -1 | 1) : -1);
  if (!behind) arm(1);

  // head sits straight on the body, no neck
  toHead();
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
  }
  const toFace = () => {
    ctx.translate(turn * (robot ? 11 : 25), 0);
    ctx.scale(1 - 0.15 * side, 1);
  };
  const beard = FACIAL[spec.facial_hair ?? 'none'];
  const onJaw = ON_JAW.includes(spec.facial_hair ?? '');
  if (!robot) {
    const behindEyes = GLASSES_BACK[spec.glasses ?? 'none'];
    if (onJaw || behindEyes) {
      ctx.save();
      ctx.beginPath();
      headPath(ctx, spec.head);
      ctx.clip();
      toFace();
      if (onJaw) beard(ctx, spec);
      behindEyes?.(ctx, spec);
      ctx.restore();
      stroke(ctx, () => headPath(ctx, spec.head), line, LINE_W);
    }
    ctx.save();
    if (hat) {
      // only the hair below the hat shows
      ctx.beginPath();
      ctx.rect(-150, -70, 300, 250);
      ctx.clip();
    }
    HAIR[style]?.(ctx, spec, { turn, hat });
    ctx.restore();
    HEADWEAR[spec.headwear?.type ?? 'none']?.(ctx, spec, turn);
    if (spec.extras?.includes('earrings')) earrings(ctx, spec, turn);
  }
  parts('head', 'front', light.side, () => headPath(ctx, spec.head));
  // the face slides to the side it looks to and gets narrower, like a drawing on a ball
  toFace();
  if (!robot) {
    if (old) wrinkles(ctx, spec);
    for (const x of spec.extras ?? []) FACE_EXTRAS[x]?.(ctx, spec);
    if (!onJaw) beard?.(ctx, spec);
  }
  // clipped face parts stay inside the head: the clip is the head as drawn, before the face slid with the turn
  const faceX = turn * (robot ? 11 : 25);
  const faceK = 1 - 0.15 * side;
  const headClip = () => {
    ctx.scale(1 / faceK, 1);
    ctx.translate(-faceX, 0);
    headPath(ctx, spec.head);
    ctx.translate(faceX, 0);
    ctx.scale(faceK, 1);
  };
  parts('face', 'back', light.side, headClip);
  paintFace(ctx, spec, face);
  if (!robot) GLASSES[spec.glasses ?? 'none']?.(ctx, spec);
  parts('face', 'front', light.side, headClip);
  ctx.restore();
};
