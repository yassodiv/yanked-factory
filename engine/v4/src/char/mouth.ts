import type { Mood } from './faces';
import { stroke } from './ink';

export type MouthShape = 'leaf' | 'smirk' | 'o' | 'squiggle' | 'teeth' | 'grin' | 'open' | 'snarl';

const SHUT: Partial<Record<Mood, MouthShape>> = {
  happy: 'grin', greedy: 'grin', laugh: 'open', sob: 'open', shock: 'open', smug: 'smirk', wink: 'smirk',
  rage: 'teeth', surprised: 'o', scared: 'squiggle', confused: 'squiggle', embarrassed: 'squiggle',
};
const OPEN: Partial<Record<Mood, MouthShape>> = {
  angry: 'snarl', rage: 'snarl', happy: 'grin', laugh: 'grin', greedy: 'grin', smug: 'grin', wink: 'grin',
  scared: 'o', shock: 'o', surprised: 'o',
};

/** The mouth at rest. */
export const mouthShape = (m: Mood): MouthShape => SHUT[m] ?? 'leaf';
/** The mouth while the voice sounds. */
export const openShape = (m: Mood): MouthShape => OPEN[m] ?? 'open';

const INSIDE = '#6a1e2c';
const TONGUE = '#e0708a';
const TEETH = '#fffdf8';
/** Corners of the resting leaf: positive = turned down. */
const DROOP: Partial<Record<Mood, number>> = { sad: 10, tired: 5, worried: 6, angry: 9, bored: 2, squint: 0, neutral: 0 };

const hole = (ctx: CanvasRenderingContext2D, line: string, path: () => void, tongueY: number, teeth: boolean) => {
  ctx.beginPath();
  path();
  ctx.fillStyle = INSIDE;
  ctx.fill();
  ctx.save();
  ctx.clip();
  ctx.fillStyle = TONGUE;
  ctx.beginPath();
  ctx.ellipse(0, tongueY, 17, 10, 0, 0, Math.PI * 2);
  ctx.fill();
  if (teeth) {
    ctx.fillStyle = TEETH;
    ctx.fillRect(-40, 10, 80, 22);
  }
  ctx.restore();
  stroke(ctx, path, line, 6);
};

/** Paints the mouth of a face around (0,0), head radius 80. open 0-1 follows the voice. frown (card pixels) turns
 * the resting mouth's corners further down (eye_style.frown). */
export const paintMouth = (ctx: CanvasRenderingContext2D, line: string, mood: Mood, open: number, frown = 0) => {
  const talking = open > 0.1;
  const shape = talking ? openShape(mood) : mouthShape(mood);
  const o = talking ? open : 0.75;
  if (shape === 'leaf') {
    const d = frown ? (DROOP[mood] ?? 0) + frown : (DROOP[mood] ?? 0);
    ctx.fillStyle = line;
    ctx.beginPath();
    ctx.moveTo(-19, 29 + d);
    ctx.quadraticCurveTo(0, 27 - d, 19, 29 + d);
    ctx.quadraticCurveTo(0, 41 - d, -19, 29 + d);
    ctx.fill();
  } else if (shape === 'smirk') {
    ctx.fillStyle = line;
    ctx.beginPath();
    ctx.moveTo(-14, 36);
    ctx.quadraticCurveTo(8, 34, 25, 20);
    ctx.quadraticCurveTo(14, 45, -14, 36);
    ctx.fill();
  } else if (shape === 'squiggle') {
    stroke(ctx, () => {
      ctx.moveTo(-24, 30);
      [-14, -5, 5, 14, 24].forEach((x, i) => ctx.lineTo(x, i % 2 ? 29 : 39));
    }, line, 6);
  } else if (shape === 'teeth') {
    const h = 18;
    const box = () => ctx.roundRect(-30, 37 - h / 2, 60, h, 7);
    ctx.fillStyle = TEETH;
    ctx.beginPath();
    box();
    ctx.fill();
    stroke(ctx, () => {
      for (const x of [-15, 0, 15]) {
        ctx.moveTo(x, 37 - h / 2);
        ctx.lineTo(x, 37 + h / 2);
      }
      ctx.moveTo(-30, 37);
      ctx.lineTo(30, 37);
    }, line, 3.2);
    stroke(ctx, box, line, 6);
  } else if (shape === 'snarl') {
    // a shout: corners pulled down and out, teeth along the top and the bottom, dark in between
    const h = 9 + 33 * o;
    const top = 33 - h * 0.42;
    const path = () => {
      ctx.moveTo(-20, top);
      ctx.quadraticCurveTo(0, top - 5, 20, top);
      ctx.bezierCurveTo(31, top + 2, 33 , top + h * 0.8, 27, top + h);
      ctx.quadraticCurveTo(0, top + h * 0.86, -27, top + h);
      ctx.bezierCurveTo(-33, top + h * 0.8, -31, top + 2, -20, top);
      ctx.closePath();
    };
    ctx.beginPath();
    path();
    ctx.fillStyle = INSIDE;
    ctx.fill();
    ctx.save();
    ctx.clip();
    ctx.fillStyle = TONGUE;
    ctx.beginPath();
    ctx.ellipse(0, top + h * 0.92, 15, h * 0.3, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = TEETH;
    ctx.fillRect(-36, top - 6, 72, 6 + Math.min(10, h * 0.3));
    ctx.fillRect(-36, top + h - Math.min(6, h * 0.16), 72, 12);
    ctx.restore();
    stroke(ctx, path, line, 6);
  } else if (shape === 'grin' && !talking) {
    stroke(ctx, () => {
      ctx.moveTo(-31, 22);
      ctx.quadraticCurveTo(0, 54, 31, 22);
    }, line, 7);
  } else if (shape === 'grin') {
    hole(ctx, line, () => {
      ctx.moveTo(-29, 19);
      ctx.quadraticCurveTo(0, 25, 29, 19);
      ctx.bezierCurveTo(26, 34 + 24 * o, -26, 34 + 24 * o, -29, 19);
      ctx.closePath();
    }, 28 + 20 * o, true);
  } else {
    // 'o' is tall and narrow, 'open' is wide
    const w = shape === 'o' ? 11 + 5 * o : 17 + 5 * o;
    const h = shape === 'o' ? 8 + 15 * o : 6 + 14 * o;
    hole(ctx, line, () => ctx.ellipse(0, 36, w, h, 0, 0, Math.PI * 2), 36 + h * 0.8, false);
  }
};
