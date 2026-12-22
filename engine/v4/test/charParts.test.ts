import { createHash } from 'node:crypto';
import { beforeEach, expect, test, vi } from 'vitest';
import cast from '../fixtures/cast.json';
import thug from '../fixtures/chars/thug.json';
import { ACTIONS } from '../src/act/motion';
import { MOODS, NEUTRAL } from '../src/char/faces';
import { MAX_CHAR_PARTS, normCharParts, normEyeStyle } from '../src/char/free';
import { type Pose, REST, forgetFallbacks, paintChar } from '../src/char/paint';
import { type CharSpec, LINE_DEFAULT } from '../src/char/spec';
import { paintKey } from '../src/char/texCache';
import { fakeCtx } from './fakeCtx';

beforeEach(forgetFallbacks);

/** Every character in the cast fixture as the bridge builds it (char_from_stick + char). */
const people = cast.map((c) => {
  const s = (c as { stick?: Record<string, unknown> }).stick ?? {};
  const top = { type: 'tshirt', ...(s.top as object), color: (s.top as { color?: string } | undefined)?.color ?? c.color };
  return { id: c.id, spec: { ...s, top, head: (['round', 'squircle'] as const)[Math.trunc(Number(s.seed) || 0) % 2], line: LINE_DEFAULT, ...(c as { char?: object }).char } as CharSpec };
});

/** sha256 of every canvas call and colour for all cast characters in many poses, turns and faces, taken from the
 * painter before free parts existed (git 559a67f). If it changes, old characters would look different. */
const OLD_PAINT = '332ce39f917ef46ecf816e48e63f077e092bf813d89b0ddf59741a807e44d4c2';

const paintLog = () => {
  const h = createHash('sha256');
  for (const { id, spec } of people) {
    for (const action of ['idle', 'point', 'jab', 'wave', 'facepalm', 'cross_arms']) {
      for (const turn of [0, 0.65, -1]) {
        for (const mood of ['neutral', 'angry', 'scared', 'happy'] as const) {
          const { ctx, calls, fills } = fakeCtx();
          paintChar(ctx, spec, { ...REST, ...ACTIONS[action](1), turn, gait: turn ? 0.6 : 0, stride: 0.3 }, { mood, open: 0.5, blink: 0 }, { side: -1 }, id);
          h.update(calls.join('\n')).update(fills.join(','));
        }
      }
    }
  }
  return h.digest('hex');
};

test('old characters paint exactly as before free parts existed', () => {
  const log = vi.spyOn(console, 'log').mockImplementation(() => {});
  expect(paintLog()).toBe(OLD_PAINT);
  log.mockRestore();
});

type M = [number, number, number, number, number, number];
const mul = (A: M, B: M): M => [
  A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1],
  A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3],
  A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5],
];
/** A context that follows the transform and remembers it each time a fill colour is set. */
const trackingCtx = () => {
  const base = fakeCtx();
  let m: M = [1, 0, 0, 1, 0, 0];
  const stack: M[] = [];
  const at: { color: unknown; m: M }[] = [];
  const t = base.ctx as unknown as Record<string, unknown>;
  t.save = () => stack.push(m);
  t.restore = () => (m = stack.pop() ?? m);
  t.translate = (x: number, y: number) => (m = mul(m, [1, 0, 0, 1, x, y]));
  t.rotate = (a: number) => (m = mul(m, [Math.cos(a), Math.sin(a), -Math.sin(a), Math.cos(a), 0, 0]));
  t.scale = (x: number, y: number) => (m = mul(m, [x, 0, 0, y, 0, 0]));
  t.transform = (...v: number[]) => (m = mul(m, v as M));
  const ctx = new Proxy(t, {
    get: (o, k: string) => o[k],
    set: (o, k: string, v) => {
      if (k === 'fillStyle') at.push({ color: v, m });
      o[k] = v;
      return true;
    },
  }) as unknown as CanvasRenderingContext2D;
  return { ctx, at, fills: base.fills };
};

const BLADE = '#dfe4ec';
const thugSpec = thug as unknown as CharSpec;
/** The frame the blade is filled in (the hand's frame): where the hand is and the angle of its x axis. */
const bladeFrame = (pose: Partial<Pose>, spec: CharSpec = thugSpec) => {
  const { ctx, at } = trackingCtx();
  paintChar(ctx, spec, { ...REST, ...pose }, NEUTRAL, { side: -1 }, 'thug');
  const f = at.find((a) => a.color === BLADE);
  if (!f) throw new Error('no blade');
  return { x: f.m[4], y: f.m[5], angle: Math.atan2(f.m[1], f.m[0]), det: f.m[0] * f.m[3] - f.m[1] * f.m[2] };
};

test('a part on a hand follows that hand and turns with the forearm (a held knife moves with the gesture)', () => {
  const rest = bladeFrame({});
  const point = bladeFrame(ACTIONS.point(1));
  // pointing lifts the right hand up and out
  expect(point.x).toBeGreaterThan(rest.x + 40);
  expect(point.y).toBeLessThan(rest.y - 60);
  // the frame turns by the change in the forearm's angle (lift + bend), counter-clockwise for the right arm
  const forearm = (p: Pose) => p.armR[0] + p.armR[1];
  const p = { ...REST, ...ACTIONS.point(1) } as Pose;
  // (the whole upper body also leans with the gesture, turning everything above the hips by lean)
  expect(rest.angle - point.angle).toBeCloseTo(forearm(p) - forearm(REST) - p.lean, 5);
  // the left arm pointing does not move it (only the small lean of that gesture does)
  expect(Math.abs(bladeFrame(ACTIONS.point(-1)).x - rest.x)).toBeLessThan(3);
});

test('a part on the left hand is mirrored, so x points away from the body in both hands', () => {
  const left = { ...thugSpec, parts: thugSpec.parts!.map((p) => (p.anchor === 'handR' ? { ...p, anchor: 'handL' as const } : p)) };
  const l = bladeFrame({}, left);
  const r = bladeFrame({});
  expect(l.det).toBeLessThan(0);
  expect(r.det).toBeGreaterThan(0);
  expect(l.x).toBeLessThan(224);
  expect(r.x).toBeGreaterThan(224);
});

const box = (id: string, anchor: string, color: string, z: number, more: object = {}) =>
  ({ id, anchor, shape: 'rrect', x: 0, y: 0, w: 0.2, h: 0.2, color, z, shade: false, ...more });
const plain: CharSpec = { head: 'round', line: LINE_DEFAULT, top: { type: 'tshirt', color: '#ff8c42' } };
const fillsOf = (spec: CharSpec) => {
  const { ctx, fills } = fakeCtx();
  paintChar(ctx, spec, REST, NEUTRAL, { side: -1 }, 'z');
  return fills;
};

test('z < 0 goes under (behind the body, under the face), z >= 0 over; clipped torso parts sit on the body', () => {
  const f = fillsOf({
    ...plain,
    parts: [box('cape', 'torso', '#00ff01', -1), box('badge', 'torso', '#00ff02', 1), box('vest', 'torso', '#00ff05', 2, { clip: true }),
      box('mark', 'face', '#00ff03', -1, { clip: true }), box('patch', 'face', '#00ff04', 1)] as CharSpec['parts'],
  });
  const first = (c: string) => f.indexOf(c);
  const body = first('#ff8c42');
  expect(first('#00ff01')).toBeGreaterThan(-1);
  expect(first('#00ff01')).toBeLessThan(body);
  expect(first('#00ff05')).toBeGreaterThan(body);
  expect(first('#00ff02')).toBeGreaterThan(first('#00ff05'));
  // the face: the mark is under the eyes, the patch over them (the neutral eyes are filled in the outline colour)
  const eye = f.indexOf(LINE_DEFAULT, first('#00ff03'));
  expect(eye).toBeGreaterThan(first('#00ff03'));
  expect(first('#00ff04')).toBeGreaterThan(eye);
});

test('under the hand the fist covers the part; over the hand it covers the fist', () => {
  // the mitten is the fill in the outline colour right after the part (z < 0), or right before it (z >= 0)
  const under = fillsOf({ ...plain, parts: [box('k', 'handR', '#00ff07', -1)] as CharSpec['parts'] });
  const over = fillsOf({ ...plain, parts: [box('k', 'handR', '#00ff07', 1)] as CharSpec['parts'] });
  expect(under[under.indexOf('#00ff07') + 1]).toBe(LINE_DEFAULT);
  expect(over[over.indexOf('#00ff07') - 1]).toBe(LINE_DEFAULT);
});

test('free parts use the same ink: filled, outlined twice in the line colour, named colours resolved', () => {
  const { ctx, fills } = fakeCtx();
  const strokes: unknown[] = [];
  (ctx as unknown as Record<string, unknown>).stroke = () => strokes.push(ctx.strokeStyle);
  paintChar(ctx, { ...plain, parts: [box('s', 'legs', 'skin', 1), box('m', 'torso', 'main', 1)] as CharSpec['parts'] }, REST, NEUTRAL, { side: -1 }, 'ink');
  expect(fills.filter((c) => c === '#fcf9f4').length).toBeGreaterThan(fillsOf(plain).filter((c) => c === '#fcf9f4').length);
  expect(fills.filter((c) => c === '#ff8c42').length).toBe(fillsOf(plain).filter((c) => c === '#ff8c42').length + 1);
  const plainStrokes: unknown[] = [];
  const { ctx: c2 } = fakeCtx();
  (c2 as unknown as Record<string, unknown>).stroke = () => plainStrokes.push(c2.strokeStyle);
  paintChar(c2, plain, REST, NEUTRAL, { side: -1 }, 'ink');
  const lines = (l: unknown[]) => l.filter((x) => x === LINE_DEFAULT).length;
  expect(lines(strokes)).toBe(lines(plainStrokes) + 4); // two parts, each outlined twice
});

test('normCharParts uses the Things rules: shapes, colours, clamps and caps; anchors checked; joints dropped', () => {
  const { parts, fixes } = normCharParts([
    { id: 'a', anchor: 'hat', shape: 'sword', x: 9, y: 0, w: 0.2, h: 0.2, color: 'purple', z: 1 },
    { id: 'a', anchor: 'face', shape: 'ellipse', x: 0, y: 0, w: 0.1, h: 0.1, color: 'skin', z: -1, joint: { kind: 'wag', range: 9 }, clip: 'yes' },
    ...Array.from({ length: MAX_CHAR_PARTS + 3 }, (_, i) => box(`p${i}`, 'legs', 'line', 0)),
  ]);
  expect(parts).toHaveLength(MAX_CHAR_PARTS);
  expect(parts[0]).toMatchObject({ id: 'a', anchor: 'torso', shape: 'rrect', x: 1, color: 'main' });
  expect(parts[1]).toMatchObject({ id: 'a_2', anchor: 'face', color: 'skin', z: -1 });
  expect(parts[1]).not.toHaveProperty('joint');
  expect(parts[1]).not.toHaveProperty('pivot');
  expect(fixes).toEqual(expect.arrayContaining(['parts.a.shape=sword', 'parts.a.x=9', 'parts.a.color=purple', 'parts.a.anchor=hat',
    'parts.a_2.joint={"kind":"wag","range":9}', 'parts.a_2.clip=yes', `parts.length=${MAX_CHAR_PARTS + 5}`]));
  expect(normCharParts(undefined)).toEqual({ parts: [], fixes: [] });
  expect(normCharParts('knife').fixes).toEqual(['parts=knife']);
});

test('normEyeStyle keeps good fields, clamps the scowl and names the rest', () => {
  expect(normEyeStyle({ whites: '#f3b0a6', lids: 'droopy', veins: true, brow: 0.9, frown: 0.5, glow: 'yes', pupil: 'red', sparkle: 1 })).toEqual({
    eye_style: { whites: '#f3b0a6', lids: 'droopy', veins: true, brow: 0.4, frown: 0.5 },
    fixes: ['eye_style.pupil=red', 'eye_style.glow=yes', 'eye_style.brow=0.9', 'eye_style.sparkle=1'],
  });
  expect(normEyeStyle({ lids: 'none' })).toEqual({ eye_style: {}, fixes: [] });
  expect(normEyeStyle(7).fixes).toEqual(['eye_style=7']);
});

test('bad parts are painted with fallbacks and reported once, like CHAR_FALLBACK', () => {
  const log = vi.spyOn(console, 'log').mockImplementation(() => {});
  const spec = { ...plain, parts: [{ ...box('k', 'tail', 'main', 1) }], eye_style: { lids: 'sleepy' } } as unknown as CharSpec;
  fillsOf(spec);
  fillsOf(spec);
  expect(log.mock.calls).toEqual([['CHAR_FALLBACK z parts.k.anchor=tail'], ['CHAR_FALLBACK z eye_style.lids=sleepy']]);
  log.mockRestore();
});

test('the eye style draws whites, lids and a frown; robots and things keep their own faces', () => {
  const f = fillsOf({ ...plain, eye_style: { whites: '#f3b0a6', pupil: '#ff2a2a', lids: 'heavy' } });
  expect(f).toContain('#f3b0a6');
  expect(f).toContain('#ff2a2a');
  expect(fillsOf({ ...plain, eye_style: { frown: 1 } }).join()).toBe(fillsOf(plain).join()); // a frown moves the mouth, not colours
  const { ctx, calls } = fakeCtx();
  paintChar(ctx, { ...plain, eye_style: { frown: 1 } }, REST, NEUTRAL, { side: -1 }, 'f');
  const { ctx: c2, calls: plainCalls } = fakeCtx();
  paintChar(c2, plain, REST, NEUTRAL, { side: -1 }, 'f');
  expect(calls.join()).not.toBe(plainCalls.join());
});

test('sleeves none gives bare arms; sleeves long covers a short-sleeved top', () => {
  const arms = (top: CharSpec['top']) => {
    const { ctx } = fakeCtx();
    const strokes: unknown[] = [];
    (ctx as unknown as Record<string, unknown>).stroke = () => strokes.push(ctx.strokeStyle);
    paintChar(ctx, { ...plain, top }, REST, NEUTRAL, { side: -1 }, 's');
    return strokes;
  };
  const sleeved = arms({ type: 'tshirt', color: '#88aaee' }).filter((s) => s === '#88aaee').length;
  expect(sleeved).toBeGreaterThan(0);
  expect(arms({ type: 'tshirt', color: '#88aaee', sleeves: 'none' }).filter((s) => s === '#88aaee').length).toBe(0);
  // a t-shirt has short sleeves: 'short' changes nothing, 'long' covers the forearm too
  expect(arms({ type: 'tshirt', color: '#88aaee', sleeves: 'short' }).join()).toBe(arms({ type: 'tshirt', color: '#88aaee' }).join());
  expect(arms({ type: 'tshirt', color: '#88aaee', sleeves: 'long' }).filter((s) => s === '#fcf9f4').length)
    .toBeLessThan(arms({ type: 'tshirt', color: '#88aaee' }).filter((s) => s === '#fcf9f4').length);
});

test('the painting key changes with the parts and the eye style, and is the same as before for old characters', () => {
  const k = (s: CharSpec) => paintKey('x', s, REST, NEUTRAL, -1);
  expect(k(thugSpec)).not.toBe(k({ ...thugSpec, parts: thugSpec.parts!.slice(1) }));
  expect(k(thugSpec)).not.toBe(k({ ...thugSpec, eye_style: { lids: 'heavy' } }));
  expect(k(plain)).toBe(['x', JSON.stringify(plain), 0, 0, 84, -40, 84, -40, 0, 0, 0, 0, 0, 'neutral', 0, false, -1].join('|'));
});

test('the thug proof sheet character paints in every mood and gesture without fallbacks', () => {
  const log = vi.spyOn(console, 'log').mockImplementation(() => {});
  for (const mood of MOODS) for (const a of Object.keys(ACTIONS)) paintChar(fakeCtx().ctx, thugSpec, { ...REST, ...ACTIONS[a](1) }, { mood, open: 0.6, blink: 0 }, { side: 1 }, 'thug');
  expect(log).not.toHaveBeenCalled();
  log.mockRestore();
});

test('wide-open eyes (scared, shock, surprised) keep the eye style: its whites, veins and a pupil the lids do not hide', () => {
  for (const mood of ['scared', 'shock', 'surprised'] as const) {
    const fills = (spec: CharSpec) => {
      const { ctx } = fakeCtx();
      const out: unknown[] = [];
      const lines: unknown[] = [];
      (ctx as unknown as Record<string, unknown>).fill = () => out.push(ctx.fillStyle);
      (ctx as unknown as Record<string, unknown>).stroke = () => lines.push(ctx.strokeStyle);
      paintChar(ctx, spec, REST, { ...NEUTRAL, mood }, { side: -1 }, 'w');
      return { out, lines };
    };
    const styled = fills({ ...plain, eye_style: { whites: '#f3b0a6', pupil: '#ff2a2a', lids: 'droopy', veins: true } });
    expect(styled.out.filter((c) => c === '#f3b0a6')).toHaveLength(2);
    expect(styled.out.filter((c) => c === '#ff2a2a')).toHaveLength(2);
    expect(styled.lines.filter((c) => c === '#d0342c')).toHaveLength(2);
    // no plain white disc over the coloured whites
    expect(styled.out.filter((c) => c === '#ffffff').length).toBe(fills(plain).out.filter((c) => c === '#ffffff').length - 2);
  }
});
