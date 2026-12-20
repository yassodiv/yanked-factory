import { inked } from '../ink';
import type { CharSpec } from '../spec';

/** Small things on the body, in body space (see tops.ts). */
type Extra = (ctx: CanvasRenderingContext2D, spec: CharSpec) => void;

const badge: Extra = (ctx, spec) => {
  const robot = spec.kind === 'robot';
  inked(ctx, () => ctx.roundRect(robot ? -31 : 4, 20, 34, 24, 4), robot ? '#15171c' : (spec.acc_color ?? '#ffd23f'), spec.line, 4);
  if (!robot) return;
  ctx.fillStyle = '#f7f5f0';
  ctx.font = 'bold 19px Arial';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('9', -14, 33);
};

export const EXTRAS: Record<string, Extra> = { badge };
