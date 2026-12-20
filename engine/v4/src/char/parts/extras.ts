import { inked, stroke } from '../ink';
import type { CharSpec } from '../spec';
import { tone } from './color';

/** Small things on the body, in body space (see tops.ts). half = half the body width. */
type Extra = (ctx: CanvasRenderingContext2D, spec: CharSpec, half: number) => void;

const badge: Extra = (ctx, spec, half) => {
  if (spec.kind !== 'robot') {
    const x = half * 0.4;
    inked(ctx, () => ctx.roundRect(x - 13, 46, 26, 20, 4), spec.acc_color ?? '#ffd23f', spec.line, 4.5);
    stroke(ctx, () => {
      ctx.moveTo(x - 6, 56);
      ctx.lineTo(x + 6, 56);
    }, spec.line, 3.5);
    return;
  }
  inked(ctx, () => ctx.roundRect(-31, 20, 34, 24, 4), '#15171c', spec.line, 4);
  ctx.fillStyle = '#f7f5f0';
  ctx.font = 'bold 19px Arial';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('9', -14, 33);
};

const tie: Extra = (ctx, spec) => {
  if (spec.top.type === 'suit') return; // the suit comes with one
  const c = spec.acc_color ?? '#c0392b';
  inked(ctx, () => {
    ctx.moveTo(-5, 24);
    ctx.lineTo(5, 24);
    ctx.lineTo(11, 66);
    ctx.lineTo(0, 79);
    ctx.lineTo(-11, 66);
    ctx.closePath();
  }, c, spec.line, 4.5);
  inked(ctx, () => ctx.roundRect(-8, 13, 16, 13, 4), c, spec.line, 4.5);
};

const bowtie: Extra = (ctx, spec) => {
  const c = spec.acc_color ?? '#c0392b';
  for (const s of [-1, 1]) {
    inked(ctx, () => {
      ctx.moveTo(0, 29);
      ctx.lineTo(s * 25, 18);
      ctx.quadraticCurveTo(s * 30, 30, s * 25, 43);
      ctx.closePath();
    }, c, spec.line, 5);
  }
  inked(ctx, () => ctx.roundRect(-6, 23, 12, 14, 4), c, spec.line, 4.5);
};

const scarf: Extra = (ctx, spec, half) => {
  const c = spec.acc_color ?? '#e64639';
  inked(ctx, () => {
    ctx.moveTo(12, 26);
    ctx.lineTo(34, 24);
    ctx.lineTo(39, 78);
    ctx.lineTo(15, 81);
    ctx.closePath();
  }, c, spec.line, 5.5, () => {
    ctx.fillStyle = tone(c, 0.5);
    ctx.fillRect(0, 60, 60, 9);
  });
  inked(ctx, () => {
    ctx.moveTo(-half * 0.95, 4);
    ctx.lineTo(half * 0.95, 4);
    ctx.bezierCurveTo(half * 1.15, 26, half * 0.8, 35, 0, 39);
    ctx.bezierCurveTo(-half * 0.8, 35, -half * 1.15, 26, -half * 0.95, 4);
  }, c, spec.line, 6);
};

const BAG = '#e0863a';
const backpack: Extra = (ctx, spec, half) => {
  for (const s of [-1, 1]) {
    const strap = () => {
      ctx.moveTo(s * half * 0.6, 4);
      ctx.quadraticCurveTo(s * half * 0.5, 40, s * half * 0.78, 74);
    };
    stroke(ctx, strap, spec.line, 17);
    stroke(ctx, strap, spec.acc_color ?? BAG, 8);
  }
};

/** The bag itself, behind the body. */
export const backpackBack = (ctx: CanvasRenderingContext2D, spec: CharSpec, half: number, turn: number) => {
  const w = half + 27 - Math.abs(turn) * 12;
  inked(ctx, () => ctx.roundRect(-w - turn * 34, -6, w * 2, 104, 26), spec.acc_color ?? BAG, spec.line);
};

export const EXTRAS: Record<string, Extra> = { badge, tie, bowtie, scarf, backpack };
