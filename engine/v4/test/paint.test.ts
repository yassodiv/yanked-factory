import { beforeEach, expect, test, vi } from 'vitest';
import cast from '../fixtures/cast.json';
import job from '../fixtures/slice_job.json';
import { NEUTRAL } from '../src/char/faces';
import { REST, forgetFallbacks, headHeight, knownParts, paintChar } from '../src/char/paint';
import { luma } from '../src/char/parts/color';
import { LINE_DEFAULT, type CharSpec } from '../src/char/spec';
import { fakeCtx } from './fakeCtx';

const [ray, clerk] = job.cast.map(
  (c) => ({ head: 'round', line: LINE_DEFAULT, ...c.stick, ...('char' in c ? c.char : {}) }) as CharSpec,
);

beforeEach(forgetFallbacks);

test('every look the slice uses has a drawing', () => {
  for (const spec of [ray, clerk]) expect(knownParts(spec).filter((p) => !p.known)).toEqual([]);
});

test('knownParts lists the set fields and flags a top it cannot draw', () => {
  const parts = knownParts({ ...ray, top: { type: 'tank', color: '#fff' } });
  expect(parts).toContainEqual({ field: 'top.type', value: 'tank', known: false });
  expect(parts).toContainEqual({ field: 'hair.style', value: 'short', known: true });
});

test('an unknown part is painted as a fallback and reported once', () => {
  const log = vi.spyOn(console, 'log').mockImplementation(() => {});
  const spec: CharSpec = { ...ray, top: { type: 'tank', color: '#3a7bd5' } };
  const { ctx, fills } = fakeCtx();
  paintChar(ctx, spec, REST, NEUTRAL, { side: -1 }, 'ray');
  paintChar(ctx, spec, REST, NEUTRAL, { side: -1 }, 'ray');
  expect(log.mock.calls).toEqual([['CHAR_FALLBACK ray top.type=tank']]);
  expect(fills).toContain('#3a7bd5');
  log.mockRestore();
});

test('turning moves the face toward that side, and a step moves the feet', () => {
  const calls = (p: Partial<typeof REST>) => {
    const { ctx, calls } = fakeCtx();
    paintChar(ctx, ray, { ...REST, ...p }, NEUTRAL, { side: -1 }, 'ray');
    return calls;
  };
  const faceX = (t: number) => Number(calls({ turn: t }).filter((c) => c.startsWith('translate(')).map((c) => c.slice(10, -1).split(',')).filter(([, y]) => Number(y) === 0).at(-1)![0]);
  expect(faceX(1)).toBeGreaterThan(15);
  expect(faceX(-1)).toBeLessThan(-15);
  expect(calls({ gait: 1, stride: 0.25 }).join()).not.toBe(calls({}).join());
});

test('the robot is painted with its own eye colour', () => {
  const { ctx, fills } = fakeCtx();
  paintChar(ctx, clerk, REST, NEUTRAL, { side: 1 }, 'clerk9');
  expect(fills).toContain('#3ef0ff');
});

const base = { ...ray, hair: { style: 'short' }, top: { type: 'tshirt', color: '#ff8c42' } } as CharSpec;
const KIT: Record<string, [values: string, wear: (v: string) => Partial<CharSpec>]> = {
  build: ['average slim broad', (build) => ({ build })],
  age: ['adult kid old', (age) => ({ age })],
  hair: ['short none buzz spiky bun ponytail long curly bald', (style) => ({ hair: { style } })],
  headwear: ['none army_helmet hard_hat cap pilot_cap chef_hat beret top_hat beanie', (type) => ({ headwear: { type } })],
  top: ['tshirt shirt sweater hoodie jacket suit uniform coat labcoat overalls dress', (type) => ({ top: { type, color: '#ff8c42' } })],
  bottom: ['pants shorts skirt', (type) => ({ bottom: { type } })],
  shoes: ['shoes boots sneakers', (type) => ({ shoes: { type } })],
  facial_hair: ['none handlebar walrus beard stubble', (facial_hair) => ({ facial_hair })],
  glasses: ['none round square sunglasses', (glasses) => ({ glasses })],
  extras: ['tie bowtie scarf badge backpack blush freckles lashes earrings', (x) => ({ extras: [x] })],
};

const drawn = (spec: CharSpec, turn = 0) => {
  const { ctx, calls, fills } = fakeCtx();
  paintChar(ctx, spec, { ...REST, turn }, NEUTRAL, { side: -1 }, 'kit');
  return [...calls, ...fills].join('\n');
};

test.each(cast.map((c) => [c.id, c] as const))('%s wears only parts that have a drawing', (_, c) => {
  const spec = { head: 'round', line: LINE_DEFAULT, ...c.stick, ...('char' in c ? c.char : {}) } as CharSpec;
  expect(knownParts(spec).filter((p) => !p.known)).toEqual([]);
  for (const turn of [0, 0.65, -0.65]) drawn(spec, turn);
});

test.each(Object.entries(KIT))('every %s is known, paints at every turn and looks different from the others', (_, [values, wear]) => {
  const all = values.split(' ').map((v) => {
    const spec = { ...base, ...wear(v) };
    expect(knownParts(spec).filter((p) => !p.known)).toEqual([]);
    for (const turn of [-1, -0.65, 0.2, 1]) drawn(spec, turn);
    return drawn(spec);
  });
  expect(new Set(all).size).toBe(all.length);
});

test('a black top is painted lighter than the outline', () => {
  const { ctx, fills } = fakeCtx();
  paintChar(ctx, { ...base, top: { type: 'hoodie', color: '#000000' } }, REST, NEUTRAL, { side: -1 }, 'kit');
  const hexes = fills.filter((f): f is string => /^#[0-9a-f]{6}$/i.test(String(f)) && f !== LINE_DEFAULT);
  expect(hexes.length).toBeGreaterThan(3);
  for (const f of hexes) expect(luma(f)).toBeGreaterThanOrEqual(60);
});

test('the head is lower on a kid and a little lower on the old', () => {
  const [adult, kid, old] = ['adult', 'kid', 'old'].map((age) => headHeight({ ...base, height: 1, age }));
  expect(adult).toBeCloseTo(1.37, 2);
  expect(kid).toBeLessThan(1.15);
  expect(old).toBeLessThan(adult);
  expect(old).toBeGreaterThan(1.25);
});
