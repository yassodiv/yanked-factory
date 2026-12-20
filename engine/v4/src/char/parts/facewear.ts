import { inked, rgba, stroke } from '../ink';
import type { CharSpec } from '../spec';
import { HAIR_COLOR } from './hair';

/** Things on the face, around (0,0) = the middle of a head of radius 80, already moved with the turn. */
type Wear = (ctx: CanvasRenderingContext2D, spec: CharSpec) => void;

const color = (spec: CharSpec) => spec.hair?.color ?? HAIR_COLOR;

/** The jaw from ear to ear. Wider than the head: the caller clips it to the head. */
const jaw = (ctx: CanvasRenderingContext2D) => {
  ctx.moveTo(-130, -60);
  ctx.lineTo(-96, -50);
  ctx.bezierCurveTo(-74, -20, -70, 18, -34, 16);
  ctx.quadraticCurveTo(-14, 9, 0, 14);
  ctx.quadraticCurveTo(14, 9, 34, 16);
  ctx.bezierCurveTo(70, 18, 74, -20, 96, -50);
  ctx.lineTo(130, -60);
  ctx.lineTo(130, 120);
  ctx.lineTo(-130, 120);
  ctx.closePath();
};
/** The bare skin around the mouth. */
const lips = (ctx: CanvasRenderingContext2D) => ctx.ellipse(0, 37, 31, 14, 0, 0, Math.PI * 2);

const beard: Wear = (ctx, spec) => {
  inked(ctx, () => jaw(ctx), color(spec), spec.line, 5.5);
  ctx.fillStyle = '#fcf9f4';
  ctx.beginPath();
  lips(ctx);
  ctx.fill();
  stroke(ctx, () => lips(ctx), spec.line, 4);
};

const stubble: Wear = (ctx, spec) => {
  ctx.fillStyle = rgba(HAIR_COLOR, 0.24); // dyed hair still has a dark stubble
  ctx.beginPath();
  jaw(ctx);
  ctx.moveTo(31, 37);
  lips(ctx);
  ctx.fill('evenodd');
};

const walrus: Wear = (ctx, spec) => {
  inked(ctx, () => {
    ctx.moveTo(0, 11);
    ctx.bezierCurveTo(22, 6, 54, 14, 59, 50);
    ctx.quadraticCurveTo(47, 58, 38, 46);
    ctx.quadraticCurveTo(30, 19, 0, 20);
    ctx.quadraticCurveTo(-30, 19, -38, 46);
    ctx.quadraticCurveTo(-47, 58, -59, 50);
    ctx.bezierCurveTo(-54, 14, -22, 6, 0, 11);
  }, color(spec), spec.line, 5);
};

const handlebar: Wear = (ctx, spec) => {
  inked(ctx, () => {
    ctx.moveTo(0, 9);
    ctx.bezierCurveTo(16, 4, 30, 18, 46, 16);
    ctx.bezierCurveTo(58, 14, 58, 2, 50, 1);
    ctx.bezierCurveTo(68, -6, 74, 23, 54, 28);
    ctx.bezierCurveTo(36, 31, 18, 18, 0, 18);
    ctx.bezierCurveTo(-18, 18, -36, 31, -54, 28);
    ctx.bezierCurveTo(-74, 23, -68, -6, -50, 1);
    ctx.bezierCurveTo(-58, 2, -58, 14, -46, 16);
    ctx.bezierCurveTo(-30, 18, -16, 4, 0, 9);
  }, color(spec), spec.line, 4.5);
};

export const FACIAL: Record<string, Wear> = { none: () => {}, stubble, beard, walrus, handlebar };
/** These cover the jaw and are cut off at the edge of the head. */
export const ON_JAW = ['stubble', 'beard'];

const X = 27;
const Y = -7;
type Lens = { half: number; path: (ctx: CanvasRenderingContext2D, x: number) => void; dark?: boolean };
const LENS: Record<string, Lens> = {
  round: { half: 22, path: (ctx, x) => ctx.arc(x, Y, 22, 0, Math.PI * 2) },
  square: { half: 22, path: (ctx, x) => ctx.roundRect(x - 22, Y - 18, 44, 37, 7) },
  sunglasses: {
    half: 24,
    dark: true,
    path: (ctx, x) => {
      ctx.moveTo(x - 24, Y - 16);
      ctx.lineTo(x + 24, Y - 16);
      ctx.bezierCurveTo(x + 25, Y + 24, x - 25, Y + 24, x - 24, Y - 16);
      ctx.closePath();
    },
  },
};

/** Behind the eyes and the hair: the tint of the glass, and the arms back to the edge of the head. */
const glassesBack = ({ half, path }: Lens): Wear => (ctx, { line }) => {
  for (const s of [-1, 1]) {
    ctx.fillStyle = '#dcecf6';
    ctx.beginPath();
    path(ctx, s * X);
    ctx.fill();
    stroke(ctx, () => {
      ctx.moveTo(s * (X + half), Y - 5);
      ctx.lineTo(s * 130, Y - 14);
    }, line, 5);
  }
};

/** In front of the eyes: the frame, and dark glass. */
const glassesFront = ({ half, path, dark }: Lens): Wear => (ctx, { line }) => {
  stroke(ctx, () => {
    ctx.moveTo(-X + half, Y - 4);
    ctx.quadraticCurveTo(0, Y - 10, X - half, Y - 4);
  }, line, 5);
  for (const x of [-X, X]) {
    if (dark) {
      ctx.save();
      ctx.fillStyle = '#3d4a78';
      ctx.beginPath();
      path(ctx, x);
      ctx.fill();
      ctx.clip();
      stroke(ctx, () => {
        ctx.moveTo(x - 14, Y + 16);
        ctx.lineTo(x + 10, Y - 22);
      }, '#8fa3dd', 7);
      ctx.restore();
    }
    stroke(ctx, () => path(ctx, x), line, dark ? 6.5 : 5);
  }
};

const each = (make: (l: Lens) => Wear) => Object.fromEntries(Object.entries(LENS).map(([k, l]) => [k, make(l)]));
export const GLASSES_BACK: Record<string, Wear> = each(glassesBack);
export const GLASSES: Record<string, Wear> = { none: () => {}, ...each(glassesFront) };

const freckles: Wear = (ctx) => {
  ctx.fillStyle = '#d08a5a';
  for (const s of [-1, 1]) {
    for (const [x, y] of [[42, 21], [53, 17], [51, 28]]) {
      ctx.beginPath();
      ctx.arc(s * x, y, 3.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }
};

const blush: Wear = (ctx) => {
  ctx.fillStyle = rgba('#f08a8a', 0.5);
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(s * 50, 22, 13, 9, 0, 0, Math.PI * 2);
    ctx.fill();
  }
};

const lashes: Wear = (ctx, spec) => {
  // with glasses: one lash past the corner of the frame
  const glasses = spec.glasses && spec.glasses !== 'none';
  stroke(ctx, () => {
    for (const s of [-1, 1]) {
      ctx.moveTo(s * (glasses ? 44 : 38), glasses ? -22 : -13);
      ctx.lineTo(s * (glasses ? 56 : 49), glasses ? -31 : -20);
      if (glasses) continue;
      ctx.moveTo(s * 38, -7);
      ctx.lineTo(s * 51, -9);
    }
  }, spec.line, 4.5);
};

/** Extras that belong to the face; the others are in extras.ts. */
export const FACE_EXTRAS: Record<string, Wear> = { freckles, blush, lashes };

/** Lines under the eyes of the old. */
export const wrinkles: Wear = (ctx, spec) => {
  for (const s of [-1, 1]) {
    stroke(ctx, () => {
      ctx.moveTo(s * 20, 17);
      ctx.quadraticCurveTo(s * 30, 21, s * 39, 15);
    }, rgba(spec.line, 0.45), 3);
  }
};

/** On the sides of the head, so they move less than the face and the far one hides. */
export const earrings = (ctx: CanvasRenderingContext2D, spec: CharSpec, turn: number) => {
  for (const s of [-1, 1]) {
    if (s * turn > 0.25) continue;
    inked(ctx, () => ctx.arc(s * 78 + turn * 12, 33, 8.5, 0, Math.PI * 2), spec.acc_color ?? '#f0b93a', spec.line, 4.5);
  }
};
