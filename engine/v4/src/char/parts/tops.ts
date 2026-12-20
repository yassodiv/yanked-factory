import { stroke } from '../ink';
import type { CharSpec } from '../spec';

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

const tshirt: Top = (ctx, spec) => {
  stroke(ctx, () => ctx.arc(0, -8, 22, 0.15, Math.PI - 0.15), spec.line, 4.5);
};

export const TOPS: Record<string, Top> = { suit, tshirt };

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
