import { rgba, stroke } from './ink';
import { paintMouth } from './mouth';
import { FACE_ALIAS, MOODS, type Mood, moodFor } from './moods';
import type { EyeStyle } from './free';
import type { CharSpec } from './spec';

export { FACE_ALIAS, MOODS, type Mood, moodFor };

/** open = mouth opening 0-1, blink = 1 when the eyes are shut */
export type FaceState = { mood: Mood; open: number; blink: number };

export const NEUTRAL: FaceState = { mood: 'neutral', open: 0, blink: 0 };

type Eye = 'half' | 'low' | 'dot' | 'ring' | 'arc' | 'line' | 'shut' | 'star' | 'wedge';
type Extra = 'sweat' | 'blush' | 'steam' | 'tears';
/** brow: positive = angry (inner ends down), negative = worried. browR overrides the right one. */
type Look = { eyes: Eye; brow: number; browR?: number; lift?: number; extra?: Extra };

const LOOKS: Record<Mood, Look> = {
  neutral: { eyes: 'half', brow: 0.06 },
  happy: { eyes: 'arc', brow: -0.12, lift: 3 },
  laugh: { eyes: 'shut', brow: -0.25, lift: 3, extra: 'blush' },
  sad: { eyes: 'dot', brow: -0.55 },
  angry: { eyes: 'half', brow: 0.48 },
  rage: { eyes: 'half', brow: 0.66, extra: 'steam' },
  scared: { eyes: 'ring', brow: -0.42 },
  shock: { eyes: 'ring', brow: -0.62, lift: 3, extra: 'sweat' },
  surprised: { eyes: 'ring', brow: -0.1 },
  smug: { eyes: 'half', brow: 0.22, browR: -0.12 },
  confused: { eyes: 'dot', brow: 0.3, browR: -0.35 },
  tired: { eyes: 'low', brow: -0.4 },
  embarrassed: { eyes: 'dot', brow: -0.4, extra: 'blush' },
  worried: { eyes: 'dot', brow: -0.5, extra: 'sweat' },
  greedy: { eyes: 'star', brow: -0.2, lift: 3 },
  wink: { eyes: 'wedge', brow: 0.1, browR: -0.1 },
  squint: { eyes: 'line', brow: 0.36 },
  sob: { eyes: 'shut', brow: -0.6, lift: 7, extra: 'tears' },
  bored: { eyes: 'low', brow: 0 },
};

const EX = 27; // eye distance from the middle
const EY = -8;
const BROW_Y: Record<Eye, number> = { half: -27, low: -25, dot: -32, ring: -38, arc: -32, line: -24, shut: -31, star: -35, wedge: -30 };

const paintEye = (ctx: CanvasRenderingContext2D, line: string, eye: Eye, s: -1 | 1) => {
  const x = s * EX;
  if (eye === 'wedge') return paintEye(ctx, line, s < 0 ? 'dot' : 'shut', s);
  ctx.fillStyle = line;
  if (eye === 'half' || eye === 'low') {
    const [top, drop] = eye === 'half' ? [EY - 5, 25] : [EY + 1, 15];
    ctx.beginPath();
    ctx.moveTo(x - 12, top);
    ctx.lineTo(x + 12, top);
    ctx.bezierCurveTo(x + 12, top + drop, x - 12, top + drop, x - 12, top);
    ctx.fill();
    if (eye === 'low') stroke(ctx, () => { ctx.moveTo(x - 16, top); ctx.lineTo(x + 16, top); }, line, 5);
  } else if (eye === 'dot') {
    ctx.beginPath();
    ctx.ellipse(x, EY, 10, 14, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(x + 3, EY - 5, 3, 0, Math.PI * 2);
    ctx.fill();
  } else if (eye === 'ring') {
    const disc = () => ctx.arc(x, EY, 18.5, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    disc();
    ctx.fill();
    stroke(ctx, disc, line, 5);
    ctx.fillStyle = line;
    ctx.beginPath();
    ctx.arc(x, EY, 6, 0, Math.PI * 2);
    ctx.fill();
  } else if (eye === 'arc') {
    stroke(ctx, () => ctx.arc(x, EY + 6, 12, Math.PI * 1.08, Math.PI * 1.92), line, 7.5);
  } else if (eye === 'line') {
    stroke(ctx, () => { ctx.moveTo(x - 13, EY); ctx.lineTo(x + 13, EY); }, line, 7.5);
  } else if (eye === 'shut') {
    stroke(ctx, () => {
      ctx.moveTo(x + s * 11, EY - 10);
      ctx.lineTo(x - s * 10, EY);
      ctx.lineTo(x + s * 11, EY + 10);
    }, line, 7);
  } else {
    const star = () => {
      for (let i = 0; i < 10; i++) {
        const r = i % 2 ? 7.5 : 17;
        const a = -Math.PI / 2 + (i * Math.PI) / 5;
        ctx[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * r, EY + Math.sin(a) * r);
      }
      ctx.closePath();
    };
    ctx.fillStyle = '#ffc933';
    ctx.beginPath();
    star();
    ctx.fill();
    stroke(ctx, star, line, 4.5);
  }
};

const paintBrow = (ctx: CanvasRenderingContext2D, line: string, s: -1 | 1, y: number, tilt: number) => {
  ctx.save();
  ctx.translate(s * (EX + 1), y);
  ctx.rotate(-s * tilt);
  ctx.fillStyle = line;
  ctx.beginPath();
  ctx.moveTo(-22, 2);
  ctx.quadraticCurveTo(0, -13, 22, 2);
  ctx.quadraticCurveTo(0, 2.5, -22, 2);
  ctx.fill();
  ctx.restore();
};

const drop = (ctx: CanvasRenderingContext2D, line: string, x: number, y: number, k: number) => {
  const path = () => {
    ctx.moveTo(x, y - 15 * k);
    ctx.bezierCurveTo(x + 11 * k, y, x + 8 * k, y + 10 * k, x, y + 10 * k);
    ctx.bezierCurveTo(x - 8 * k, y + 10 * k, x - 11 * k, y, x, y - 15 * k);
  };
  ctx.fillStyle = '#8ed3f5';
  ctx.beginPath();
  path();
  ctx.fill();
  stroke(ctx, path, line, 3.5);
};

const paintExtra = (ctx: CanvasRenderingContext2D, line: string, extra: Extra) => {
  if (extra === 'blush') {
    ctx.fillStyle = rgba('#f08a8a', 0.42);
    for (const s of [-1, 1]) {
      ctx.beginPath();
      ctx.ellipse(s * 50, 20, 13, 9, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  } else if (extra === 'sweat') {
    drop(ctx, line, 62, -24, 1);
  } else if (extra === 'tears') {
    for (const s of [-1, 1]) drop(ctx, line, s * 45, 18, 1.05);
  } else {
    for (const s of [-1, 1]) {
      for (const [x, y, r] of [[90, -58, 13], [107, -73, 9]]) {
        const puff = () => ctx.arc(s * x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        puff();
        ctx.fill();
        stroke(ctx, puff, line, 4.5);
      }
    }
  }
};

/** An eye with an eye style (char/free.ts): whites behind it, coloured or glowing pupils, a lid over its top.
 * Shut and closed eyes (shut, line, arc, a blink) are drawn as always. */
const paintStyledEye = (ctx: CanvasRenderingContext2D, line: string, eye: Eye, s: -1 | 1, st: EyeStyle) => {
  if (eye === 'wedge') return paintStyledEye(ctx, line, s < 0 ? 'dot' : 'shut', s, st);
  if (eye === 'shut' || eye === 'line' || eye === 'arc') return paintEye(ctx, line, eye, s);
  const x = s * EX;
  // wide-open eyes (scared, shock, surprised): the same whites and veins in a bigger round eye, the lids pulled up
  // so the small pupil shows
  const wide = eye === 'ring';
  const cover = st.lids === 'droopy' ? (wide ? 0.27 : 0.5) : st.lids === 'heavy' ? (wide ? 0.18 : 0.32) : 0;
  const top = wide ? EY - 18.5 : EY + 1 - 15;
  const lidY = top + (wide ? 37 : 30) * cover;
  // a droopy lid sags toward the outer corner
  const sag = st.lids === 'droopy' ? 5 : 0;
  const lid = () => {
    ctx.moveTo(x - s * 19, lidY - sag * 0.4);
    ctx.quadraticCurveTo(x, lidY - 3, x + s * 19, lidY + sag);
  };
  const almond = () => (wide ? ctx.arc(x, EY, 18.5, 0, Math.PI * 2) : ctx.ellipse(x, EY + 1, 17, 15, 0, 0, Math.PI * 2));
  const whites = st.whites ?? (wide ? '#ffffff' : undefined);
  const pupil = st.pupil ?? line;
  ctx.save();
  if (cover) {
    ctx.beginPath();
    lid();
    ctx.lineTo(x + s * 40, EY + 60);
    ctx.lineTo(x - s * 40, EY + 60);
    ctx.closePath();
    ctx.clip();
  }
  if (whites) {
    ctx.fillStyle = whites;
    ctx.beginPath();
    almond();
    ctx.fill();
    if (st.veins) {
      stroke(ctx, () => {
        for (const k of [-1, 1]) {
          ctx.moveTo(x + k * 16, EY + 2);
          ctx.lineTo(x + k * 10, EY + 4 + k * 2);
          ctx.lineTo(x + k * 7, EY + 1);
        }
      }, '#d0342c', 1.6);
    }
  }
  if (st.glow) {
    ctx.shadowColor = rgba(pupil, 0.9);
    ctx.shadowBlur = 16;
  }
  // with whites, the solid half eyes become round pupils, so the whites show around them
  if (wide || (st.whites && (eye === 'half' || eye === 'low'))) {
    ctx.fillStyle = pupil;
    ctx.beginPath();
    ctx.arc(x, wide ? EY : EY + 3, wide ? 6 : 9.5, 0, Math.PI * 2);
    ctx.fill();
  } else paintEye(ctx, pupil, eye, s);
  ctx.shadowBlur = 0;
  if (whites) stroke(ctx, almond, line, wide ? 5 : 4);
  ctx.restore();
  if (cover) stroke(ctx, lid, line, 6.5);
};

/** Paints around (0,0) = the middle of a head of radius 80. mouth = false leaves the mouth out (a thing with a jaw). */
export const paintFace = (ctx: CanvasRenderingContext2D, spec: Pick<CharSpec, 'kind' | 'line' | 'eyes' | 'eye_style'>, face: FaceState, mouth = true) => {
  if (spec.kind === 'robot') return paintScreen(ctx, spec, face, mouth);
  const k = LOOKS[face.mood];
  const shut = face.blink > 0.5 && k.eyes !== 'shut' && k.eyes !== 'line';
  const st = spec.eye_style;
  const scowl = st?.brow ?? 0;
  if (k.extra === 'blush') paintExtra(ctx, spec.line, 'blush');
  for (const s of [-1, 1] as const) {
    const eye = shut ? 'line' : k.eyes;
    if (st) paintStyledEye(ctx, spec.line, eye, s, st);
    else paintEye(ctx, spec.line, eye, s);
    const y = BROW_Y[k.eyes] - (k.lift ?? 0);
    const tilt = s > 0 ? (k.browR ?? k.brow) : k.brow;
    // brows sit a little lower on heavy lids; old faces (no eye style) take exactly the old numbers
    if (st) paintBrow(ctx, spec.line, s, y + (st.lids ? 3 : 0), tilt + scowl);
    else paintBrow(ctx, spec.line, s, y, tilt);
  }
  if (mouth) {
    if (st?.frown) paintMouth(ctx, spec.line, face.mood, face.open, st.frown * 10);
    else paintMouth(ctx, spec.line, face.mood, face.open);
  }
  if (k.extra && k.extra !== 'blush') paintExtra(ctx, spec.line, k.extra);
};

/** Robot face: a dark screen with lit eyes that slant or curve with the mood, and a bar for a mouth. */
const paintScreen = (ctx: CanvasRenderingContext2D, spec: Pick<CharSpec, 'line' | 'eyes'>, face: FaceState, mouth = true) => {
  const lit = spec.eyes ?? '#3ef0ff';
  const k = LOOKS[face.mood];
  ctx.fillStyle = spec.line;
  ctx.beginPath();
  ctx.roundRect(-66, -42, 132, 84, 18);
  ctx.fill();
  ctx.save();
  ctx.shadowColor = rgba(lit, 0.8);
  ctx.shadowBlur = 22;
  for (const s of [-1, 1]) {
    ctx.save();
    ctx.translate(s * 29, -8);
    if (k.eyes === 'arc' || k.eyes === 'shut') {
      stroke(ctx, () => ctx.arc(0, 8, 13, Math.PI * 1.1, Math.PI * 1.9), lit, 8);
    } else {
      const h = face.blink > 0.5 ? 5 : k.eyes === 'ring' ? 40 : k.eyes === 'low' || k.eyes === 'line' ? 12 : 34;
      ctx.rotate(s * (Math.abs(k.brow) > 0.3 ? k.brow * 0.5 : 0));
      ctx.fillStyle = lit;
      ctx.beginPath();
      ctx.roundRect(-10, -h / 2, 20, h, Math.min(7, h / 2));
      ctx.fill();
    }
    ctx.restore();
  }
  const mh = 6 + 12 * face.open;
  if (mouth) {
    ctx.fillStyle = lit;
    ctx.beginPath();
    ctx.roundRect(-14, 26 - mh / 2, 28, mh, 3);
    ctx.fill();
  }
  ctx.restore();
};
