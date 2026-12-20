import { inked } from '../ink';
import type { CharSpec } from '../spec';

/** Hair over a head of radius 80 around (0,0). */
type Hair = (ctx: CanvasRenderingContext2D, spec: CharSpec) => void;

const short: Hair = (ctx, spec) => {
  inked(ctx, () => {
    ctx.moveTo(-79, -14);
    ctx.bezierCurveTo(-94, -78, -44, -104, 6, -97);
    ctx.bezierCurveTo(62, -96, 92, -62, 79, -14);
    ctx.quadraticCurveTo(71, -30, 66, -46);
    ctx.quadraticCurveTo(22, -44, -18, -62);
    ctx.quadraticCurveTo(-42, -50, -65, -46);
    ctx.quadraticCurveTo(-71, -30, -79, -14);
  }, spec.hair?.color ?? '#4a3a33', spec.line, 7);
};

export const HAIR: Record<string, Hair> = { short, bald: () => {} };
