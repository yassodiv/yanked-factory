import { expect, test } from 'vitest';
import { FACE_ALIAS, MOODS, type Mood, moodFor, paintFace } from '../src/char/faces';
import { mouthShape, openShape } from '../src/char/mouth';
import { LINE_DEFAULT, type CharSpec } from '../src/char/spec';
import { fakeCtx } from './fakeCtx';

const APP_FACES = ['neutral', 'happy', 'laugh', 'sad', 'angry', 'scared', 'surprised', 'smug', 'confused', 'tired', 'embarrassed'];
const man: CharSpec = { head: 'round', line: LINE_DEFAULT, top: { color: '#999999' } };
const robot: CharSpec = { ...man, kind: 'robot', head: 'rect' };
const drawn = (spec: CharSpec, mood: Mood, open = 0, blink = 0) => {
  const { ctx, calls } = fakeCtx();
  paintFace(ctx, spec, { mood, open, blink });
  return calls.join(';');
};

test('there are 19 different moods', () => {
  expect(new Set(MOODS).size).toBe(19);
});

test('every face the app offers maps to a mood', () => {
  for (const f of APP_FACES) expect(MOODS).toContain(FACE_ALIAS[f]);
});

test('an unknown or empty face is neutral', () => {
  expect([moodFor(null), moodFor('nonsense'), moodFor('rage')]).toEqual(['neutral', 'neutral', 'rage']);
});

test('the mouth keeps the mood while talking', () => {
  expect([openShape('angry'), openShape('rage')]).toEqual(['snarl', 'snarl']);
  expect([openShape('happy'), openShape('laugh')]).toEqual(['grin', 'grin']);
  expect([openShape('scared'), openShape('shock')]).toEqual(['o', 'o']);
});

test('an angry mouth opens and closes like a mouth: clenched teeth only for silent rage', () => {
  expect(mouthShape('angry')).toBe('leaf');
  expect(mouthShape('rage')).toBe('teeth');
  const grid = 'roundRect(-30,'; // the box of clenched teeth
  expect(drawn(man, 'rage')).toContain(grid);
  for (const open of [0.15, 0.5, 1]) expect(drawn(man, 'rage', open)).not.toContain(grid);
});

test('all moods look different from each other', () => {
  expect(new Set(MOODS.map((m) => drawn(man, m))).size).toBe(19);
});

test.each(MOODS)('%s: voice moves the mouth and a blink closes the eyes, for man and robot', (m) => {
  for (const spec of [man, robot]) {
    expect(drawn(spec, m, 1)).not.toBe(drawn(spec, m, 0));
    expect(drawn(spec, m, 0.4)).not.toBe(drawn(spec, m, 1));
  }
  if (!['laugh', 'sob', 'squint'].includes(m)) expect(drawn(man, m, 0, 1)).not.toBe(drawn(man, m, 0, 0));
});
