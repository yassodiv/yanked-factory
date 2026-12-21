import { expect, test } from 'vitest';
import { fxAt, landFrames } from '../src/fx/timing';
import { PROPS } from '../src/props';
import { SETS, setFor } from '../src/sets';
import { type Box, SET_INFO } from '../src/sets/data';

const LAND = landFrames(30); // frames a drop falls at 30 fps

const names = Object.keys(SETS);
const hits = (a: Box, b: Box) => [0, 1, 2].every((i) => a.min[i] < b.max[i] && b.min[i] < a.max[i]);

test('the sets a sketch can ask for', () => {
  expect(names).toEqual(expect.arrayContaining(['office', 'living', 'kitchen', 'street', 'park']));
  expect(Object.keys(SET_INFO).sort()).toEqual([...names].sort());
  expect(() => setFor('moon')).toThrow(/no set "moon"/);
});

test.each(names)('%s: room for the people and the camera', (name) => {
  const { bounds, solids, reveal } = SET_INFO[name];
  for (const s of solids) {
    s.min.forEach((v, i) => expect(v).toBeLessThan(s.max[i]));
    // everyone stands and walks in along z = 0, and every shot is taken from inside the bounds
    expect(hits(s, { min: [-3.6, 0, -0.5], max: [3.6, 1.8, 0.5] })).toBe(false);
    expect(hits(s, bounds)).toBe(false);
  }
  expect(bounds.min[2]).toBeLessThanOrEqual(-0.35);
  expect(bounds.max[2]).toBeGreaterThanOrEqual(4.3);
  // what the sweep looks at is behind the people and inside the set
  expect(reveal[2]).toBeLessThan(-1.2);
  expect(reveal[2]).toBeGreaterThan(-6);
  expect(Math.abs(reveal[0])).toBeLessThan(2);
  expect(reveal[1]).toBeGreaterThan(0);
  expect(reveal[1]).toBeLessThan(3);
});

test.each(names.flatMap((n) => ['', 'day', 'golden', 'night'].map((m) => [n, m])))('%s %s: at most 4 lights, the key first and in front', (name, mood) => {
  const { lights } = setFor(name, mood);
  expect(lights.length).toBeLessThanOrEqual(4);
  const key = lights[0];
  expect((key.pos ?? key.dir)![2]).toBeGreaterThan(0);
  if (key.pos) expect(key.shadow).toBe(true);
});

test('outdoor sets follow the time of day', () => {
  for (const n of ['street', 'park']) expect(setFor(n, 'day').lights).not.toBe(setFor(n, 'golden').lights);
  expect(setFor('office', 'day')).toBe(setFor('office', 'night'));
});

test('every prop of the library is there', () => {
  expect(Object.keys(PROPS).sort()).toEqual(['armchair', 'bench', 'box_stack', 'bus_stop', 'bush', 'car', 'chair', 'coffee_table', 'crate', 'crowd', 'door',
    'floor_lamp', 'fridge', 'money_pile', 'office_chair', 'plant', 'rock', 'sign', 'sofa', 'street_lamp', 'table', 'traffic_cone', 'trash_can', 'tree', 'tv']);
});

const STILL = { y: 0, sx: 1, sy: 1 };

test('appear: nothing before the line, pops past full size, settles', () => {
  const at = (f: number) => fxAt('appear', f, 100, 160, false);
  expect(at(99)).toBeNull();
  expect(at(100)!.sy).toBeGreaterThan(0);
  expect(at(100)!.sy).toBeLessThan(0.5);
  expect(Math.max(...[...Array(12)].map((_, i) => at(100 + i)!.sy))).toBeGreaterThan(1.05);
  expect(at(112)).toEqual(STILL);
});

test('drop: falls faster and faster, squashes once, stands still', () => {
  const at = (f: number) => fxAt('drop', f, 100, 160, false)!;
  const ys = [...Array(LAND + 1)].map((_, i) => at(100 + i).y);
  expect(ys[0]).toBeGreaterThan(4);
  expect(ys[LAND]).toBe(0);
  for (let i = 2; i <= LAND; i++) expect(ys[i - 1] - ys[i]).toBeGreaterThan(ys[i - 2] - ys[i - 1]);
  const after = [...Array(20)].map((_, i) => at(100 + LAND + i));
  const low = Math.min(...after.map((s) => s.sy));
  expect(low).toBeLessThan(0.85);
  expect(low).toBeGreaterThan(0.6);
  expect(after.at(-1)).toEqual(STILL);
});

test.each(['appear', 'drop'] as const)('%s: gone after the beat, unless it stays', (kind) => {
  expect(fxAt(kind, 159, 100, 160, false)).not.toBeNull();
  expect(fxAt(kind, 160, 100, 160, false)).toBeNull();
  expect(fxAt(kind, 900, 100, 160, true)).toEqual(STILL);
});

test('outdoor sets without a mood, or with an indoor one, keep their own light', () => {
  expect(setFor('park').preset).toBe('day');
  expect(setFor('park', 'indoor_warm').preset).toBe('day');
  expect(setFor('street').preset).toBe('dusk');
  expect(setFor('street', 'night').preset).toBe('night');
  expect(setFor('office', 'day').preset).toBe('lamp');
});
