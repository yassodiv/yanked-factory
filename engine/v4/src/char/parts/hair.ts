import { inked, stroke } from '../ink';
import type { CharSpec } from '../spec';
import { tone } from './color';

/** How the head is seen: turn as in Pose, hat = something covers the top of the hair. */
export type HeadView = { turn: number; hat: boolean };
/** Hair over a head of radius 80 around (0,0). */
type Hair = (ctx: CanvasRenderingContext2D, spec: CharSpec, view: HeadView) => void;

export const HAIR_COLOR = '#4a3a33';
const color = (spec: CharSpec) => spec.hair?.color ?? HAIR_COLOR;

const short: Hair = (ctx, spec) => {
  inked(ctx, () => {
    ctx.moveTo(-79, -14);
    ctx.bezierCurveTo(-94, -78, -44, -104, 6, -97);
    ctx.bezierCurveTo(62, -96, 92, -62, 79, -14);
    ctx.quadraticCurveTo(71, -30, 66, -46);
    ctx.quadraticCurveTo(22, -44, -18, -62);
    ctx.quadraticCurveTo(-42, -50, -65, -46);
    ctx.quadraticCurveTo(-71, -30, -79, -14);
  }, color(spec), spec.line, 7);
};

const bald: Hair = (ctx, spec) => {
  if (spec.age === 'old') {
    for (const s of [-1, 1]) {
      inked(ctx, () => {
        ctx.moveTo(s * 76, -44);
        ctx.bezierCurveTo(s * 98, -44, s * 102, -8, s * 80, 6);
        ctx.quadraticCurveTo(s * 70, -16, s * 76, -44);
      }, color(spec), spec.line, 6);
    }
  }
  stroke(ctx, () => ctx.arc(0, 0, 63, Math.PI * 1.2, Math.PI * 1.36), '#ffffff', 8);
};

/** Cropped close: follows the skull, with a straight hairline and square corners. */
const buzz: Hair = (ctx, spec) => {
  inked(ctx, () => {
    ctx.moveTo(-80, -20);
    ctx.bezierCurveTo(-86, -66, -48, -88, 0, -88);
    ctx.bezierCurveTo(48, -88, 86, -66, 80, -20);
    ctx.lineTo(67, -26);
    ctx.lineTo(60, -52);
    ctx.quadraticCurveTo(0, -62, -60, -52);
    ctx.lineTo(-67, -26);
    ctx.closePath();
  }, tone(color(spec), 0.22), spec.line, 6);
};

const spiky: Hair = (ctx, spec) => {
  inked(ctx, () => {
    ctx.moveTo(-79, -14);
    for (const [x, y, bx, by] of [[-112, -58, -84, -60], [-92, -108, -54, -90], [-46, -138, -18, -100], [14, -146, 26, -100], [66, -130, 62, -84], [108, -92, 83, -54]]) {
      ctx.lineTo(x, y);
      ctx.lineTo(bx, by);
    }
    ctx.lineTo(79, -14);
    ctx.lineTo(64, -48);
    ctx.lineTo(40, -50);
    ctx.lineTo(20, -60);
    ctx.lineTo(-4, -48);
    ctx.lineTo(-28, -60);
    ctx.lineTo(-64, -48);
    ctx.closePath();
  }, color(spec), spec.line, 7);
};

/** Combed back from the forehead, for hair that is tied up. */
const tied: Hair = (ctx, spec, { turn }) => {
  inked(ctx, () => {
    ctx.moveTo(-80, -8);
    ctx.bezierCurveTo(-92, -72, -50, -97, 0, -97);
    ctx.bezierCurveTo(50, -97, 92, -72, 80, -8);
    ctx.bezierCurveTo(70, -42, 44, -62, turn * 12, -62);
    ctx.bezierCurveTo(-44, -62, -70, -42, -80, -8);
  }, color(spec), spec.line, 7);
  for (const s of [-1, 1]) {
    stroke(ctx, () => {
      ctx.moveTo(s * 30 + turn * 12, -70);
      ctx.quadraticCurveTo(s * 22 + turn * 6, -82, s * 10, -88);
    }, spec.line, 3.5);
  }
};

const long: Hair = (ctx, spec, { turn }) => {
  const part = -10 + turn * 22;
  inked(ctx, () => {
    ctx.moveTo(-88, 34);
    ctx.bezierCurveTo(-100, -70, -56, -101, 0, -100);
    ctx.bezierCurveTo(56, -101, 100, -70, 88, 34);
    ctx.quadraticCurveTo(72, 30, 66, 8);
    ctx.quadraticCurveTo(70, -38, part, -68);
    ctx.quadraticCurveTo(-64, -42, -66, 8);
    ctx.quadraticCurveTo(-72, 30, -88, 34);
  }, color(spec), spec.line, 7);
  stroke(ctx, () => {
    ctx.moveTo(part, -68);
    ctx.lineTo(part * 0.8, -84);
  }, spec.line, 4);
};

const CURLS = [[-84, -22, 20], [-84, -56, 24], [-58, -88, 26], [-20, -104, 27], [22, -104, 27], [60, -88, 26], [85, -56, 24], [84, -22, 20], [-44, -62, 17], [-15, -68, 18], [16, -68, 18], [45, -62, 17]];
const curly: Hair = (ctx, spec, { hat }) => {
  const puffs = (fill: string, grow: number) => {
    ctx.fillStyle = fill;
    ctx.beginPath();
    for (const [x, y, r] of CURLS) {
      if (hat && y < -30) continue; // only the sides stick out
      ctx.moveTo(x + r + grow, y);
      ctx.arc(x, y, r + grow, 0, Math.PI * 2);
    }
    ctx.fill();
  };
  puffs(spec.line, 3.5);
  puffs(color(spec), -3.5);
  if (hat) return;
  ctx.beginPath();
  ctx.ellipse(0, -80, 66, 19, 0, 0, Math.PI * 2);
  ctx.fill();
  for (const [x, y] of [[-52, -78], [-12, -92], [30, -82], [62, -62]]) {
    stroke(ctx, () => ctx.arc(x, y, 10, Math.PI * 0.9, Math.PI * 1.75), spec.line, 3.5);
  }
};

export const HAIR: Record<string, Hair> = { short, none: () => {}, buzz, spiky, bun: tied, ponytail: tied, long, curly, bald };

const bunBack: Hair = (ctx, spec, { turn, hat }) => {
  // under a hat the bun sits low, at the neck
  const [x, y] = hat ? [(turn > 0 ? Math.max(-1, 1 - turn * 5) : 1) * 84, 10] : [-turn * 34, -112];
  inked(ctx, () => ctx.ellipse(x, y, 31, 27, 0, 0, Math.PI * 2), color(spec), spec.line, 7);
  stroke(ctx, () => ctx.arc(x, y + 3, 15, Math.PI * 1.1, Math.PI * 1.8), spec.line, 3.5);
};

const ponytailBack: Hair = (ctx, spec, { turn }) => {
  // swings behind the head to the side the face looks away from
  const k = turn > 0 ? Math.max(-1, 1 - turn * 5) : 1;
  inked(ctx, () => {
    ctx.moveTo(k * 48, -66);
    ctx.bezierCurveTo(k * 98, -104, k * 142, -66, k * 130, -10);
    ctx.bezierCurveTo(k * 126, 22, k * 128, 38, k * 112, 58);
    ctx.bezierCurveTo(k * 96, 40, k * 90, 0, k * 64, -30);
    ctx.closePath();
  }, color(spec), spec.line, 7);
  inked(ctx, () => ctx.ellipse(k * 82, -64, 9, 16, k * 0.6, 0, Math.PI * 2), spec.acc_color ?? '#e64639', spec.line, 5);
};

const longBack: Hair = (ctx, spec, { turn }) => {
  const x = -turn * 12;
  inked(ctx, () => {
    ctx.moveTo(-84, -20);
    ctx.bezierCurveTo(-98 + x, 40, -96 + x, 84, -90 + x, 112);
    ctx.quadraticCurveTo(x, 132, 90 + x, 112);
    ctx.bezierCurveTo(96 + x, 84, 98 + x, 40, 84, -20);
    ctx.closePath();
  }, tone(color(spec), -0.16), spec.line, 7);
};

/** The hair behind the body and the head. */
export const HAIR_BACK: Record<string, Hair> = { bun: bunBack, ponytail: ponytailBack, long: longBack };
