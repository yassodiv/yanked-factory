import { inked, stroke } from '../ink';
import type { CharSpec } from '../spec';
import { second, tone } from './color';

/** Details painted on the body, clipped to it. The body runs from y 0 (shoulders) to y 112, about 96 wide. */
type Top = (ctx: CanvasRenderingContext2D, spec: CharSpec) => void;

const suit: Top = (ctx, spec) => {
  const line = spec.line;
  ctx.fillStyle = spec.top.color2 ?? '#f7f5f0';
  ctx.beginPath();
  ctx.moveTo(-21, -8);
  ctx.lineTo(21, -8);
  ctx.lineTo(0, 62);
  ctx.fill();
  ctx.fillStyle = spec.acc_color ?? '#c0392b';
  ctx.beginPath();
  ctx.moveTo(-7, 2);
  ctx.lineTo(7, 2);
  ctx.lineTo(4, 13);
  ctx.lineTo(8, 44);
  ctx.lineTo(0, 55);
  ctx.lineTo(-8, 44);
  ctx.lineTo(-4, 13);
  ctx.fill();
  for (const s of [-1, 1]) {
    // lapel
    stroke(ctx, () => {
      ctx.moveTo(s * 22, -8);
      ctx.lineTo(s * 31, 24);
      ctx.lineTo(s * 22, 29);
      ctx.lineTo(0, 63);
    }, line, 4.5);
  }
  stroke(ctx, () => {
    ctx.moveTo(0, 63);
    ctx.lineTo(0, 116);
  }, line, 4.5);
  stroke(ctx, () => {
    ctx.moveTo(18, 80);
    ctx.lineTo(36, 78);
  }, line, 4);
  ctx.fillStyle = line;
  ctx.beginPath();
  ctx.arc(-9, 76, 3.6, 0, Math.PI * 2);
  ctx.fill();
};

const SKIN = '#fcf9f4';
const CLOTH = '#f7f5f0';

type Pts = [number, number][];
const run = (ctx: CanvasRenderingContext2D, pts: Pts) => {
  ctx.moveTo(...pts[0]);
  for (const p of pts.slice(1)) ctx.lineTo(...p);
};
const shape = (ctx: CanvasRenderingContext2D, fill: string, pts: Pts) => {
  ctx.fillStyle = fill;
  ctx.beginPath();
  run(ctx, pts);
  ctx.fill();
};
const patch = (ctx: CanvasRenderingContext2D, fill: string, line: string, pts: Pts) =>
  inked(ctx, () => {
    run(ctx, pts);
    ctx.closePath();
  }, fill, line, 4.5);
const lines = (ctx: CanvasRenderingContext2D, color: string, width: number, ...runs: Pts[]) =>
  stroke(ctx, () => {
    for (const r of runs) run(ctx, r);
  }, color, width);
const dots = (ctx: CanvasRenderingContext2D, color: string, r: number, at: Pts) => {
  ctx.fillStyle = color;
  for (const [x, y] of at) {
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }
};
/** Two collar points under the chin. */
const collar = (ctx: CanvasRenderingContext2D, fill: string, line: string) => {
  for (const s of [-1, 1]) patch(ctx, fill, line, [[0, 14], [s * 32, 4], [s * 28, 43]]);
};
/** Bare skin at the neck. */
const neck = (ctx: CanvasRenderingContext2D, line: string) =>
  inked(ctx, () => ctx.ellipse(0, 8, 27, 20, 0, 0, Math.PI * 2), SKIN, line, 4.5);

const tshirt: Top = (ctx, spec) => {
  if (spec.top.color2) {
    ctx.fillStyle = spec.top.color2;
    ctx.fillRect(-90, 56, 180, 20);
  }
  neck(ctx, spec.line);
};

const shirt: Top = (ctx, spec) => {
  const { line } = spec;
  lines(ctx, line, 4, [[0, 20], [0, 130]]);
  dots(ctx, line, 3.4, [[8, 52], [8, 74], [8, 96]]);
  inked(ctx, () => ctx.roundRect(19, 50, 20, 21, 3), spec.top.color, line, 3.5);
  collar(ctx, spec.top.color2 ?? tone(spec.top.color, 0.55), line);
};

const sweater: Top = (ctx, spec) => {
  const trim = spec.top.color2 ?? second(spec.top.color);
  lines(ctx, trim, 10, [-70, -56, -42, -28, -14, 0, 14, 28, 42, 56, 70].map((x, i) => [x, i % 2 ? 54 : 68]));
  ctx.fillStyle = trim;
  ctx.fillRect(-90, 94, 180, 40);
  lines(ctx, spec.line, 4, [[-90, 92], [0, 96], [90, 92]]);
  lines(ctx, spec.line, 3, ...[-36, -18, 0, 18, 36].map((x): Pts => [[x, 102], [x, 112]]));
  inked(ctx, () => ctx.ellipse(0, 8, 32, 21, 0, 0, Math.PI * 2), trim, spec.line, 4.5);
};

const hoodie: Top = (ctx, spec) => {
  const trim = second(spec.top.color);
  patch(ctx, trim, spec.line, [[-22, 72], [22, 72], [36, 92], [36, 108], [-36, 108], [-36, 92]]);
  inked(ctx, () => {
    ctx.moveTo(-60, 0);
    ctx.bezierCurveTo(-48, 26, -22, 34, 0, 44);
    ctx.bezierCurveTo(22, 34, 48, 26, 60, 0);
    ctx.closePath();
  }, trim, spec.line, 5);
  lines(ctx, CLOTH, 4.5, [[-11, 41], [-13, 62]], [[11, 41], [13, 58]]);
};

const jacket: Top = (ctx, spec) => {
  const { line } = spec;
  const trim = second(spec.top.color);
  shape(ctx, spec.top.color2 ?? CLOTH, [[-17, -8], [17, -8], [11, 130], [-11, 130]]);
  lines(ctx, line, 4.5, [[-17, 14], [-11, 130]], [[17, 14], [11, 130]]);
  for (const s of [-1, 1]) {
    shape(ctx, trim, [[s * 12, 98], [s * 80, 94], [s * 80, 130], [s * 11, 130]]);
    lines(ctx, line, 4, [[s * 12, 97], [s * 80, 93]], [[s * 24, 68], [s * 37, 76]]);
    patch(ctx, trim, line, [[s * 14, 8], [s * 40, 2], [s * 36, 31], [s * 17, 39]]);
  }
};

const uniform: Top = (ctx, spec) => {
  const { line } = spec;
  const trim = spec.top.color2 ?? CLOTH;
  lines(ctx, line, 4, [[0, 20], [0, 94]]);
  dots(ctx, trim, 3.6, [[7, 58], [7, 78]]);
  inked(ctx, () => ctx.roundRect(-40, 58, 23, 21, 3), spec.top.color, line, 3.5);
  lines(ctx, line, 3.5, [[-40, 65], [-17, 65]]);
  shape(ctx, line, [[-90, 92], [90, 92], [90, 107], [-90, 107]]);
  inked(ctx, () => ctx.roundRect(-9, 91, 18, 16, 3), '#ffd23f', line, 3.5);
  collar(ctx, trim, line);
};

const coat: Top = (ctx, spec) => {
  const { line } = spec;
  const trim = spec.top.color2 ?? second(spec.top.color);
  lines(ctx, line, 4.5, [[0, 48], [0, 170]]);
  dots(ctx, line, 4, [[-13, 64], [13, 64], [-13, 114], [13, 114]]);
  shape(ctx, trim, [[-90, 80], [90, 80], [90, 95], [-90, 95]]);
  lines(ctx, line, 4, [[-90, 79], [90, 79]], [[-90, 96], [90, 96]]);
  inked(ctx, () => ctx.roundRect(-10, 77, 20, 21, 3), spec.top.color, line, 4);
  for (const s of [-1, 1]) patch(ctx, trim, line, [[0, 50], [s * 12, 8], [s * 42, 2], [s * 39, 33]]);
};

const labcoat: Top = (ctx, spec) => {
  const { line } = spec;
  shape(ctx, spec.top.color2 ?? '#7fb6e6', [[-21, -8], [21, -8], [9, 88], [-9, 88]]);
  shape(ctx, spec.bottom?.color ?? '#3a4366', [[-9, 88], [9, 88], [14, 170], [-14, 170]]);
  lines(ctx, line, 4, [[-9, 88], [9, 88]]);
  for (const s of [-1, 1]) {
    lines(ctx, line, 4.5, [[s * 21, 10], [s * 9, 72], [s * 14, 170]], [[s * 21, 96], [s * 41, 94]]);
    patch(ctx, spec.top.color, line, [[s * 19, 8], [s * 37, 6], [s * 34, 36], [s * 12, 60]]);
  }
};

const overalls: Top = (ctx, spec) => {
  const { line } = spec;
  const { color } = spec.top;
  shape(ctx, spec.top.color2 ?? CLOTH, [[-90, -12], [90, -12], [90, 80], [-90, 80]]);
  neck(ctx, line);
  for (const s of [-1, 1]) {
    lines(ctx, line, 16, [[s * 36, -4], [s * 24, 48]]);
    lines(ctx, color, 8, [[s * 36, -4], [s * 24, 48]]);
  }
  patch(ctx, color, line, [[-30, 44], [30, 44], [33, 74], [90, 78], [90, 150], [-90, 150], [-90, 78], [-33, 74]]);
  inked(ctx, () => ctx.roundRect(-15, 60, 30, 22, 4), second(color), line, 4);
  for (const s of [-1, 1]) inked(ctx, () => ctx.arc(s * 23, 49, 4.5, 0, Math.PI * 2), '#ffd23f', line, 3.5);
};

const dress: Top = (ctx, spec) => {
  const trim = spec.top.color2 ?? tone(spec.top.color, 0.5);
  shape(ctx, trim, [[-90, 62], [90, 62], [90, 76], [-90, 76]]);
  lines(ctx, spec.line, 4, [[-90, 61], [90, 61]], [[-90, 77], [90, 77]], [[-20, 98], [-27, 150]], [[20, 98], [27, 150]]);
  neck(ctx, spec.line);
};

export const TOPS: Record<string, Top> = { tshirt, shirt, sweater, hoodie, jacket, suit, uniform, coat, labcoat, overalls, dress };

/** How far a long top hangs below the hips, and how much wider it gets there. */
export const HEM: Record<string, [drop: number, flare: number]> = { coat: [46, 1.16], labcoat: [46, 1.14], dress: [52, 1.4] };
/** Tops with short sleeves and bare arms. */
export const SHORT_SLEEVES = ['tshirt', 'overalls', 'dress'];

/** Robot shell: a panel seam and a status light. */
export const shell: Top = (ctx, spec) => {
  stroke(ctx, () => {
    ctx.moveTo(-60, 82);
    ctx.lineTo(60, 82);
  }, spec.line, 4);
  ctx.fillStyle = spec.eyes ?? '#3ef0ff';
  ctx.beginPath();
  ctx.arc(19, 32, 6, 0, Math.PI * 2);
  ctx.fill();
};
