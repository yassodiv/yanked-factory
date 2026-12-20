import { rgba } from './ink';
import type { CharSpec } from './spec';

/** Task 5 adds the other moods and the open mouths; until then every mood paints the resting face. */
export type FaceState = { mood: string; open: number; blink: number };

export const NEUTRAL: FaceState = { mood: 'neutral', open: 0, blink: 0 };

/** Paints around (0,0) = the middle of a head of radius 80. */
export const paintFace = (ctx: CanvasRenderingContext2D, spec: CharSpec, _face: FaceState) => {
  if (spec.kind === 'robot') return paintScreen(ctx, spec);
  ctx.fillStyle = spec.line;
  for (const s of [-1, 1]) {
    // flat-topped half-oval eye
    ctx.beginPath();
    ctx.moveTo(s * 27 - 11.5, -12);
    ctx.lineTo(s * 27 + 11.5, -12);
    ctx.bezierCurveTo(s * 27 + 11.5, 11, s * 27 - 11.5, 11, s * 27 - 11.5, -12);
    ctx.fill();
    // tapered brow, inner end a touch lower
    ctx.save();
    ctx.translate(s * 28, -29);
    ctx.rotate(s * -0.12);
    ctx.beginPath();
    ctx.moveTo(-22, 2);
    ctx.quadraticCurveTo(0, -12, 22, 2);
    ctx.quadraticCurveTo(0, 2, -22, 2);
    ctx.fill();
    ctx.restore();
  }
  // leaf mouth
  ctx.beginPath();
  ctx.moveTo(-17, 27);
  ctx.quadraticCurveTo(0, 25, 17, 27);
  ctx.quadraticCurveTo(0, 38, -17, 27);
  ctx.fill();
};

/** Robot face: a dark screen with lit eyes. */
const paintScreen = (ctx: CanvasRenderingContext2D, spec: CharSpec) => {
  const lit = spec.eyes ?? '#3ef0ff';
  ctx.fillStyle = spec.line;
  ctx.beginPath();
  ctx.roundRect(-66, -42, 132, 84, 18);
  ctx.fill();
  ctx.shadowColor = rgba(lit, 0.8);
  ctx.shadowBlur = 22;
  ctx.fillStyle = lit;
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.roundRect(s * 29 - 10, -24, 20, 34, 7);
    ctx.fill();
  }
  ctx.beginPath();
  ctx.roundRect(-13, 22, 26, 6, 3);
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.shadowColor = 'transparent';
};
