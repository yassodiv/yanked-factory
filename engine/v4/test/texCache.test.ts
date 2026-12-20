import { expect, test } from 'vitest';
import { NEUTRAL } from '../src/char/faces';
import { REST } from '../src/char/paint';
import { LINE_DEFAULT, type CharSpec } from '../src/char/spec';
import { Lru, paintKey } from '../src/char/texCache';

const spec: CharSpec = { head: 'round', line: LINE_DEFAULT, top: { color: '#999999' } };

test('a change too small to see reuses the painting, a visible one does not', () => {
  const key = (armL: number, open = 0) =>
    paintKey('ray', spec, { ...REST, armL: [armL, 0] }, { ...NEUTRAL, open }, -1);
  expect(key(0.3001)).toBe(key(0.3));
  expect(key(0.33)).not.toBe(key(0.3));
  expect(key(0.3, 0.5)).not.toBe(key(0.3));
});

test('the cache drops the painting that was used longest ago', () => {
  const dropped: string[] = [];
  const c = new Lru<string>(2, (v) => dropped.push(v));
  c.get('a', () => 'A');
  c.get('b', () => 'B');
  c.get('a', () => 'never');
  c.get('c', () => 'C');
  expect(dropped).toEqual(['B']);
  expect(c.get('a', () => 'new')).toBe('A');
});
