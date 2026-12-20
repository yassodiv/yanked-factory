import { inked, stroke } from '../ink';
import type { CharSpec } from '../spec';
import { tone } from './color';

/** Hats on a head of radius 80 around (0,0). They end above y -46 in the middle, so the brows stay on skin. */
type Hat = (ctx: CanvasRenderingContext2D, spec: CharSpec, turn: number) => void;

const color = (spec: CharSpec, fallback: string) => spec.headwear?.color ?? fallback;

/** A bowl from ear to ear, h high. */
const dome = (ctx: CanvasRenderingContext2D, w: number, h: number, base = -54) => {
  ctx.moveTo(-w, base);
  ctx.bezierCurveTo(-w, base - h * 0.9, -w * 0.55, base - h, 0, base - h);
  ctx.bezierCurveTo(w * 0.55, base - h, w, base - h * 0.9, w, base);
  ctx.quadraticCurveTo(0, base - 9, -w, base);
};

/** The peak of a cap: in the middle from the front, sticking out when the head turns. */
const peak = (ctx: CanvasRenderingContext2D, turn: number, w: number, fill: string, line: string) => {
  const x = turn * 62;
  inked(ctx, () => {
    ctx.moveTo(x - w, -60);
    ctx.quadraticCurveTo(x, -76, x + w, -60);
    ctx.bezierCurveTo(x + w + 7, -46, x + w * 0.6, -50, x, -51);
    ctx.bezierCurveTo(x - w * 0.6, -50, x - w - 7, -46, x - w, -60);
  }, fill, line, 7);
};

/** A band around the head, from y top to y -54. */
const band = (ctx: CanvasRenderingContext2D, top: number, fill: string, line: string) =>
  inked(ctx, () => {
    ctx.moveTo(-85, top);
    ctx.quadraticCurveTo(0, top - 15, 85, top);
    ctx.lineTo(88, -54);
    ctx.quadraticCurveTo(0, -66, -88, -54);
    ctx.closePath();
  }, fill, line, 7);

const cap: Hat = (ctx, spec, turn) => {
  const c = color(spec, '#2b59c3');
  inked(ctx, () => dome(ctx, 89, 66), c, spec.line, 7.5);
  for (const s of [-1, 1]) {
    stroke(ctx, () => {
      ctx.moveTo(turn * 10, -119);
      ctx.quadraticCurveTo(s * 42 + turn * 26, -112, s * 46 + turn * 40, -66);
    }, spec.line, 3.5);
  }
  inked(ctx, () => ctx.ellipse(turn * 8, -121, 10, 5, 0, 0, Math.PI * 2), c, spec.line, 5);
  peak(ctx, turn, 62, spec.headwear?.color2 ?? tone(c, -0.3), spec.line);
};

const army_helmet: Hat = (ctx, spec, turn) => {
  const c = color(spec, '#6f7d45');
  inked(ctx, () => {
    ctx.moveTo(-102, -42);
    ctx.bezierCurveTo(-92, -58, -96, -134, 0, -134);
    ctx.bezierCurveTo(96, -134, 92, -58, 102, -42);
    ctx.quadraticCurveTo(0, -62, -102, -42);
  }, c, spec.line, 7.5, () => {
    ctx.fillStyle = tone(c, -0.32);
    for (const [x, y, rx, ry] of [[-52, -96, 24, 12], [14, -116, 20, 9], [52, -86, 22, 13], [-12, -84, 17, 8]]) {
      ctx.beginPath();
      ctx.ellipse(x + turn * 12, y, rx, ry, 0.3, 0, Math.PI * 2);
      ctx.fill();
    }
  });
  stroke(ctx, () => {
    ctx.moveTo(-90, -61);
    ctx.quadraticCurveTo(0, -80, 90, -61);
  }, spec.line, 4);
};

const hard_hat: Hat = (ctx, spec, turn) => {
  const c = color(spec, '#ffc53d');
  inked(ctx, () => dome(ctx, 88, 74), c, spec.line, 7.5);
  const x = turn * 22;
  inked(ctx, () => {
    ctx.moveTo(x - 15, -62);
    ctx.lineTo(x - 13, -128);
    ctx.quadraticCurveTo(x, -140, x + 13, -128);
    ctx.lineTo(x + 15, -62);
    ctx.closePath();
  }, tone(c, 0.35), spec.line, 5);
  const b = turn * 8;
  inked(ctx, () => {
    ctx.moveTo(b - 100, -50);
    ctx.quadraticCurveTo(-98, -64, -80, -64);
    ctx.quadraticCurveTo(0, -78, 80, -64);
    ctx.quadraticCurveTo(98, -64, b + 100, -50);
    ctx.quadraticCurveTo(0, -58, b - 100, -50);
  }, c, spec.line, 7);
};

const pilot_cap: Hat = (ctx, spec, turn) => {
  inked(ctx, () => {
    ctx.moveTo(-82, -76);
    ctx.bezierCurveTo(-128, -104, -96, -128, -40, -134);
    ctx.quadraticCurveTo(0, -152, 40, -134);
    ctx.bezierCurveTo(96, -128, 128, -104, 82, -76);
    ctx.closePath();
  }, color(spec, '#f7f5f0'), spec.line, 7.5);
  band(ctx, -88, spec.headwear?.color2 ?? '#4a5a94', spec.line);
  peak(ctx, turn, 58, '#3f4a70', spec.line);
  const x = turn * 34;
  inked(ctx, () => {
    ctx.moveTo(x, -122);
    for (const [dx, y] of [[17, -113], [12, -94], [0, -86], [-12, -94], [-17, -113]]) ctx.lineTo(x + dx, y);
    ctx.closePath();
  }, '#ffd23f', spec.line, 5);
};

const chef_hat: Hat = (ctx, spec) => {
  const c = color(spec, '#ffffff');
  inked(ctx, () => {
    ctx.moveTo(-70, -78);
    ctx.bezierCurveTo(-122, -96, -112, -158, -62, -150);
    ctx.bezierCurveTo(-46, -188, 46, -188, 62, -150);
    ctx.bezierCurveTo(112, -158, 122, -96, 70, -78);
    ctx.closePath();
  }, c, spec.line, 7.5);
  for (const x of [-32, 0, 32]) {
    stroke(ctx, () => {
      ctx.moveTo(x, -94);
      ctx.lineTo(x * 1.25, -124);
    }, spec.line, 4);
  }
  band(ctx, -88, tone(c, -0.1), spec.line);
};

const beret: Hat = (ctx, spec, turn) => {
  const x = turn * 8;
  stroke(ctx, () => {
    ctx.moveTo(x + 14, -118);
    ctx.lineTo(x + 20, -136);
  }, spec.line, 9);
  inked(ctx, () => {
    ctx.moveTo(-86, -54);
    ctx.bezierCurveTo(-100, -96, -50, -122, 14, -122);
    ctx.bezierCurveTo(84, -124, 136, -92, 120, -58);
    ctx.bezierCurveTo(112, -40, 96, -46, 84, -54);
    ctx.quadraticCurveTo(0, -68, -86, -54);
  }, color(spec, '#d13b3b'), spec.line, 7.5);
  stroke(ctx, () => {
    ctx.moveTo(-84, -67);
    ctx.quadraticCurveTo(0, -82, 88, -66);
  }, spec.line, 4);
};

const top_hat: Hat = (ctx, spec) => {
  const c = color(spec, '#454b6e');
  inked(ctx, () => {
    ctx.moveTo(-64, -62);
    ctx.quadraticCurveTo(-58, -110, -70, -166);
    ctx.quadraticCurveTo(0, -178, 70, -166);
    ctx.quadraticCurveTo(58, -110, 64, -62);
    ctx.closePath();
  }, c, spec.line, 7.5, () => {
    ctx.fillStyle = spec.headwear?.color2 ?? '#c0392b';
    ctx.fillRect(-90, -100, 180, 30);
    ctx.fillStyle = spec.line;
    ctx.fillRect(-90, -104, 180, 4.5);
  });
  inked(ctx, () => {
    ctx.moveTo(-112, -66);
    ctx.quadraticCurveTo(0, -84, 112, -66);
    ctx.bezierCurveTo(120, -50, 104, -47, 92, -48);
    ctx.quadraticCurveTo(0, -60, -92, -48);
    ctx.bezierCurveTo(-104, -47, -120, -50, -112, -66);
  }, c, spec.line, 7.5);
};

const beanie: Hat = (ctx, spec) => {
  const c = color(spec, '#e8743b');
  const trim = spec.headwear?.color2 ?? tone(c, 0.45);
  inked(ctx, () => ctx.arc(0, -138, 18, 0, Math.PI * 2), trim, spec.line, 7);
  inked(ctx, () => dome(ctx, 86, 72, -62), c, spec.line, 7.5);
  inked(ctx, () => {
    ctx.moveTo(-88, -84);
    ctx.quadraticCurveTo(0, -100, 88, -84);
    ctx.quadraticCurveTo(98, -68, 90, -50);
    ctx.quadraticCurveTo(0, -64, -90, -50);
    ctx.quadraticCurveTo(-98, -68, -88, -84);
  }, trim, spec.line, 7);
  for (const x of [-60, -36, -12, 12, 36, 60]) {
    const up = (1 - (x / 88) ** 2) * 5;
    stroke(ctx, () => {
      ctx.moveTo(x, -82 - up);
      ctx.lineTo(x * 1.03, -65 - up);
    }, spec.line, 3.5);
  }
};

export const HEADWEAR: Record<string, Hat> = { none: () => {}, army_helmet, hard_hat, cap, pilot_cap, chef_hat, beret, top_hat, beanie };
