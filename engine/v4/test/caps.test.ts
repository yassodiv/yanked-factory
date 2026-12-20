import { expect, test } from 'vitest';
import { bright, wordGroups, wrapTitle } from '../src/caps/groups';

const LINES = ['Yes. I did all their work in four minutes. Then I looked for yours.', 'Zero?! I fired twelve people today!', 'I am still looking.', "Hello, Ray. Your performance review is ready.", "I'm the manager! I tell people what to do!"];
const g = (s: string) => wordGroups(s.split(' ').map((w) => ({ w }))).map((x) => x.map((y) => y.w));

// what engine/sketch.py word_groups returned for these lines on 2026-12-20
const EXPECTED: string[][][] = [[["Yes."], ["I", "did", "all"], ["their", "work", "in"], ["four", "minutes."], ["Then", "I", "looked"], ["for", "yours."]], [["Zero?!"], ["I", "fired", "twelve"], ["people", "today!"]], [["I", "am", "still", "looking."]], [["Hello,", "Ray."], ["Your"], ["performance"], ["review", "is", "ready."]], [["I'm", "the"], ["manager!"], ["I", "tell", "people"], ["what", "to", "do!"]]];

test.each(LINES.map((l, i) => [l, EXPECTED[i]] as const))('%s', (line, want) => {
  expect(g(line)).toEqual(want);
});

test('a title breaks near its middle', () => {
  expect(wrapTitle('12 people out. 1 robot in.')).toEqual(['12 PEOPLE OUT.', '1 ROBOT IN.']);
  expect(wrapTitle('Short one')).toEqual(['SHORT ONE']);
});

test('a grey speaker gets the amber key word, a dark one is brightened', () => {
  expect(bright('#9aa5b1')).toBe('#ffb703');
  expect(bright('#0f7c80')).not.toBe('#0f7c80');
});
