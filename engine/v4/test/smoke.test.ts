import { expect, test } from 'vitest';
import { Root, sketchMetadata } from '../src/Root';

test('Root is a component', () => {
  expect(typeof Root).toBe('function');
});

test('the sketch is as long as its timeline', () => {
  expect(sketchMetadata({ props: { timeline: { frames: 1234 } } }).durationInFrames).toBe(1234);
});
