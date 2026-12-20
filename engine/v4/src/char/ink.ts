export const rgba = (hex: string, a: number) =>
  `rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(',')},${a})`;

export const LINE_W = 8.5;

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
  ctx.lineWidth = width;
  ctx.save();
  ctx.translate(1.2, 2.8);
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
  ctx.lineWidth = width;
  ctx.stroke();
};

/** A plain stroke in one colour. */
export const stroke = (ctx: CanvasRenderingContext2D, path: () => void, color: string, width: number) => {
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  path();
  ctx.stroke();
};
