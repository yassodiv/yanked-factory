export const rgba = (hex: string, a: number) =>
  `rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(',')},${a})`;

export const LINE_W = 8.5;

/** Every line width (and the outline's heavier-bottom offset) is multiplied by this while withInk runs. 1 everywhere
 * except the story hero: its card is drawn k times its size, so it is painted with ink 1/k and its lines come out as
 * thick as everyone else's (review fix 2026-12-22: the hero's outline was k times thicker). */
let inkK = 1;
export const withInk = <T>(k: number, fn: () => T): T => {
  const was = inkK;
  inkK = k;
  try {
    return fn();
  } finally {
    inkK = was;
  }
};

/** Fill a shape and outline it. The outline is laid twice, the first pass lower right, so it is heavier at the bottom. */
export const inked = (
  ctx: CanvasRenderingContext2D,
  path: () => void,
  fill: string,
  line: string,
  width = LINE_W,
  shade?: () => void,
) => {
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  ctx.strokeStyle = line;
  ctx.lineWidth = width * inkK;
  ctx.save();
  ctx.translate(1.2 * inkK, 2.8 * inkK);
  ctx.beginPath();
  path();
  ctx.stroke();
  ctx.restore();
  ctx.beginPath();
  path();
  ctx.fillStyle = fill;
  ctx.fill();
  if (shade) {
    ctx.save();
    ctx.clip();
    shade();
    ctx.restore();
  }
  ctx.beginPath();
  path();
  ctx.strokeStyle = line;
  ctx.lineWidth = width * inkK;
  ctx.stroke();
};

/** A plain stroke in one colour. */
export const stroke = (ctx: CanvasRenderingContext2D, path: () => void, color: string, width: number) => {
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  ctx.strokeStyle = color;
  ctx.lineWidth = width * inkK;
  ctx.beginPath();
  path();
  ctx.stroke();
};

/** The painted shade: a violet dark edge on the side away from the light, across a shape of half-width `half`. */
export const shadeAcross = (ctx: CanvasRenderingContext2D, side: -1 | 1, half: number, top: number, h: number) => {
  // dark edge on the side away from the light
  const g = ctx.createLinearGradient(side * half, 0, -side * half, 0);
  g.addColorStop(0.45, 'rgba(255,255,255,0)');
  g.addColorStop(0.95, rgba('#4a4580', 0.42));
  ctx.fillStyle = g;
  ctx.fillRect(-half * 1.3, top, half * 2.6, h);
};
