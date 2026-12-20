import { beforeEach, expect, test, vi } from 'vitest';
import job from '../fixtures/slice_job.json';
import { NEUTRAL } from '../src/char/faces';
import { REST, forgetFallbacks, knownParts, paintChar } from '../src/char/paint';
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
  const spec: CharSpec = { ...ray, top: { type: 'tank', color: '#123456' } };
  const { ctx, fills } = fakeCtx();
  paintChar(ctx, spec, REST, NEUTRAL, { side: -1 }, 'ray');
  paintChar(ctx, spec, REST, NEUTRAL, { side: -1 }, 'ray');
  expect(log.mock.calls).toEqual([['CHAR_FALLBACK ray top.type=tank']]);
  expect(fills).toContain('#123456');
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
