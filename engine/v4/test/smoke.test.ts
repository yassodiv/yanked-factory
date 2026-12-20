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
