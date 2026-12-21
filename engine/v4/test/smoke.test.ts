import { expect, test } from 'vitest';
import empty from '../fixtures/empty.json';
import { Root, sketchMetadata } from '../src/Root';
import type { Timeline } from '../src/timeline';

test('Root is a component', () => {
  expect(typeof Root).toBe('function');
});

test('the sketch is as long as its timeline', () => {
  expect(sketchMetadata({ props: { timeline: { ...(empty.timeline as unknown as Timeline), frames: 1234 } } }).durationInFrames).toBe(1234);
});

test('the sketch plays at its timeline\'s frame rate, 30 when it has none', () => {
  const t = empty.timeline as unknown as Timeline;
  expect(sketchMetadata({ props: { timeline: { ...t, fps: 144 } } }).fps).toBe(144);
  expect(sketchMetadata({ props: { timeline: { ...t, fps: undefined } as unknown as Timeline } }).fps).toBe(30);
});
