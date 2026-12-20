import { inked } from '../ink';

export type P = [number, number];

/** The first t of a bezier curve, as control points. */
export const firstPart = (pts: P[], t: number): P[] => {
  const out: P[] = [];
  for (let row = pts; row.length;) {
    out.push(row[0]);
    const now = row;
    row = now.slice(1).map((p, i): P => [now[i][0] + (p[0] - now[i][0]) * t, now[i][1] + (p[1] - now[i][1]) * t]);
  }
  return out;
};

/** Starts at the first point and draws the curve through the rest. */
export const trace = (ctx: CanvasRenderingContext2D, [a, b, c, d]: P[]) => {
  ctx.moveTo(...a);
  if (d) ctx.bezierCurveTo(...b, ...c, ...d);
  else ctx.quadraticCurveTo(...b, ...c);
};

/** A wide sleeve, trouser leg or boot shaft over the first t of a limb, with an outlined edge at its end. */
export const cuff = (ctx: CanvasRenderingContext2D, limb: P[], t: number, color: string, line: string, width: number) => {
  const tube = (end: number, c: string, w: number) => {
    ctx.lineCap = 'butt';
    ctx.strokeStyle = c;
    ctx.lineWidth = w;
    ctx.beginPath();
    trace(ctx, firstPart(limb, end));
    ctx.stroke();
  };
  tube(t, line, width);
  tube(t - 0.06, color, width - 13);
};

/** Where a foot stands; toe = which way it points. */
export type Foot = { x: number; y: number; toe: number; leg: P[]; color?: string; line: string };
type Shoe = (ctx: CanvasRenderingContext2D, f: Foot) => void;

const shoes: Shoe = (ctx, { x, y, toe, color, line }) =>
  inked(ctx, () => {
    ctx.moveTo(x - toe * 13, y);
    ctx.bezierCurveTo(x - toe * 15, y - 20, x + toe * 15, y - 22, x + toe * 23, y - 5);
    ctx.quadraticCurveTo(x + toe * 25, y, x + toe * 19, y);
    ctx.closePath();
  }, color ?? '#3a3f52', line, 6);

const boots: Shoe = (ctx, { x, y, toe, leg, color = '#8a5632', line }) => {
  cuff(ctx, [...leg].reverse(), 0.36, color, line, 32);
  inked(ctx, () => {
    ctx.moveTo(x - toe * 15, y);
    ctx.bezierCurveTo(x - toe * 17, y - 28, x + toe * 14, y - 32, x + toe * 25, y - 12);
    ctx.quadraticCurveTo(x + toe * 30, y, x + toe * 22, y);
    ctx.closePath();
  }, color, line, 6);
  ctx.fillStyle = line;
  ctx.beginPath();
  ctx.roundRect(Math.min(x - toe * 18, x + toe * 30), y - 5, 48, 9, 3);
  ctx.fill();
};

const sneakers: Shoe = (ctx, { x, y, toe, color = '#f7f5f0', line }) => {
  inked(ctx, () => {
    ctx.moveTo(x - toe * 16, y);
    ctx.bezierCurveTo(x - toe * 20, y - 14, x - toe * 15, y - 24, x - toe * 10, y - 25);
    ctx.lineTo(x + toe * 6, y - 23);
    ctx.bezierCurveTo(x + toe * 12, y - 14, x + toe * 29, y - 17, x + toe * 29, y);
    ctx.closePath();
  }, color, line, 6, () => {
    ctx.fillStyle = /^#(fff|f7f5)/i.test(color) ? '#b9c4d6' : '#ffffff';
    ctx.fillRect(x - 34, y - 7.5, 68, 12);
  });
  ctx.lineWidth = 3;
  ctx.beginPath();
  for (const d of [5, 11]) {
    ctx.moveTo(x + toe * d, y - 19 + d * 0.3);
    ctx.lineTo(x + toe * (d - 4), y - 12 + d * 0.2);
  }
  ctx.stroke();
};

export const SHOES: Record<string, Shoe> = { shoes, boots, sneakers };
