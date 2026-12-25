import { beforeEach, expect, test, vi } from 'vitest';
import car from '../fixtures/things/car.json';
import monster from '../fixtures/things/monster.json';
import animal from '../fixtures/things/animal.json';
import { travelAt } from '../src/act/motion';
import { OFF, offFor, planActing } from '../src/act/plan';
import { planCamera } from '../src/cam/plan';
import { thingPaintKey } from '../src/char/texCache';
import { SET_INFO } from '../src/sets/data';
import { THING_REST, forgetThingFallbacks, paintThing, thingPose } from '../src/thing/paint';
import { SHAPES, type ThingSpec, abilities, normThing, thingCard, thingFaceHeight } from '../src/thing/spec';
import { type BeatV4, EMPTY, type Timeline } from '../src/timeline';
import { fakeCtx } from './fakeCtx';

beforeEach(forgetThingFallbacks);
const LINE = '#1b2a52';
const one = (shape: string, more: object = {}) => ({
  kind: 'thing', name: 'box', line: LINE, size: { w_m: 1, h_m: 1 }, view: 'side', palette: { main: '#ff8a5b', second: '#3a86ff', accent: '#ffd166', eyes: '#3ef0ff' },
  rig: { type: 'none' }, parts: [{ id: 'p', shape, x: 0, y: 0.5, w: 0.8, h: 0.6, color: 'main', z: 0, pivot: 'center', ...(shape === 'poly' ? { pts: [[0, 0.5], [0.5, 0], [0, -0.5], [-0.5, 0]] } : {}), ...more }],
});
/** Paints and returns the colour of every stroke and fill. */
const painted = (spec: unknown, a = THING_REST) => {
  const { ctx, fills, calls } = fakeCtx();
  const strokes: unknown[] = [];
  (ctx as unknown as Record<string, unknown>).stroke = () => strokes.push(ctx.strokeStyle);
  paintThing(ctx, spec, a, { side: -1 }, 'x');
  return { strokes, fills, calls };
};

test.each(SHAPES)('a %s is filled and outlined in the line colour, like a character', (shape) => {
  const { strokes, fills, calls } = painted(one(shape));
  expect(strokes.length).toBeGreaterThanOrEqual(2); // the outline is laid twice
  expect(strokes.every((s) => s === LINE)).toBe(true);
  expect(fills).toContain('#ff8a5b');
  expect(calls.join()).toContain('createLinearGradient'); // the painted shade
});

test('the story hero is painted with finer ink, so its lines match on screen; ink 1 is unchanged', () => {
  const widths = (ink: number) => {
    const { ctx } = fakeCtx();
    const w: number[] = [];
    (ctx as unknown as Record<string, unknown>).stroke = () => w.push(ctx.lineWidth);
    paintThing(ctx, monster, THING_REST, { side: -1 }, 'x', ink);
    return w;
  };
  const one = widths(1);
  const half = widths(0.5);
  expect(half.length).toBe(one.length);
  // every line is finer (a thin part may keep a little more: it is judged by its size on screen), the outline exactly half
  half.forEach((x, i) => expect(x).toBeLessThanOrEqual(one[i] * 0.5 + 1e-9 + (one[i] < 8.5 ? one[i] * 0.5 : 0)));
  expect(Math.max(...half)).toBeCloseTo(Math.max(...one) * 0.5, 9);
  // and nothing leaks: a thing painted afterwards has the full ink again
  expect(widths(1)).toEqual(one);
});

test('every shape draws a different outline', () => {
  const outlines = SHAPES.map((s) => painted(one(s)).calls.filter((c) => !c.startsWith('create')).join());
  expect(new Set(outlines).size).toBe(SHAPES.length);
});

test('the three example things need no repairs and paint in every state', () => {
  for (const t of [car, monster, animal]) {
    expect(normThing(t).fixes).toEqual([]);
    for (const a of [{}, { travel_m: 0.7, gait: 1, t: 0.4 }, { open: 1, mood: 'laugh' as const }, { facing: -1 as const, turn: -0.7 }]) painted(t, { ...THING_REST, ...a });
  }
});

const pose = (t: unknown, a: Partial<typeof THING_REST>) => thingPose(normThing(t).spec, { ...THING_REST, ...a }).joints;

test('a wheel turns its rim length for every metre rolled', () => {
  expect(pose(car, { travel_m: 0 }).get('wheel_back')!.angle).toBe(0);
  expect(pose(car, { travel_m: 0.6 }).get('wheel_back')!.angle).toBeCloseTo(0.6 / 0.3, 6);
  expect(pose(car, { travel_m: 0.6 }).get('wheel_front')!.angle).toBeCloseTo(2, 6);
});

test('the jaw opens with the mouth, down from its hinge', () => {
  expect(pose(monster, { open: 0 }).get('jaw')!.angle).toBe(0);
  expect(pose(monster, { open: 1 }).get('jaw')!.angle).toBeCloseTo((30 * Math.PI) / 180, 6);
  expect(pose(monster, { open: 0.5 }).get('jaw')!.angle).toBeCloseTo((15 * Math.PI) / 180, 6);
  // hinged on top it drops instead
  const top = one('rrect', { joint: { kind: 'jaw', range: 30 }, pivot: 'top' });
  expect(pose(top, { open: 1 }).get('p')).toMatchObject({ angle: 0 });
  expect(pose(top, { open: 1 }).get('p')!.dy).toBeGreaterThan(0);
});

test('legs swing with the stride only while walking, a tail wags with time', () => {
  expect(pose(animal, { travel_m: 0.15, gait: 0 }).get('leg_front_near')!.angle).toBe(0);
  const a = pose(animal, { travel_m: 0.15, gait: 1 });
  expect(Math.abs(a.get('leg_front_near')!.angle)).toBeGreaterThan(0.3);
  expect(Math.sign(a.get('leg_front_near')!.angle)).toBe(-Math.sign(a.get('leg_back_near')!.angle));
  expect(pose(animal, { t: 0.1 }).get('tail')!.angle).not.toBe(pose(animal, { t: 0.3 }).get('tail')!.angle);
});

test('an unknown shape is painted as a rounded box and reported once', () => {
  const log = vi.spyOn(console, 'log').mockImplementation(() => {});
  const spec = one('star');
  painted(spec);
  painted(spec);
  expect(log.mock.calls).toEqual([['THING_FALLBACK x parts.p.shape=star']]);
  expect(painted(spec).calls.join()).toContain('roundRect');
  log.mockRestore();
});

test('the painting key changes with the wheel angle, not with a whole turn', () => {
  const key = (travel_m: number) => thingPaintKey('putt', car, { ...THING_REST, travel_m }, -1);
  expect(key(0.2)).not.toBe(key(0));
  expect(key(2 * Math.PI * 0.3)).toBe(key(0));
  expect(thingPaintKey('g', monster, { ...THING_REST, open: 0.8 }, -1)).not.toBe(thingPaintKey('g', monster, THING_REST, -1));
});

test('normThing clamps, repairs and names what it changed', () => {
  const { spec, fixes } = normThing({
    kind: 'thing', name: 'Godzilla', line: '#ff0000', size: { w_m: 10, h_m: 'big' }, view: 'top', palette: { main: 'red' },
    rig: { type: 'flying', walk: 99 },
    parts: [
      { id: 'a', parent: 'b', shape: 'ellipse', x: 0, y: 0.5, w: 1, h: 1, color: 'main', z: 0, pivot: 'center' },
      { id: 'b', parent: 'a', shape: 'ellipse', x: 0, y: 0.5, w: 1, h: 1, color: 'pink', z: 0, pivot: 'middle' },
      { id: 'c', parent: 'ghost', shape: 'poly', pts: [[0, 0]], x: 50, y: 0.5, w: 1, h: 1, color: '#123456', z: 0, pivot: 'center', joint: { kind: 'fly', range: 1 } },
    ],
    face: { part: 'nope' },
  });
  expect(spec.line).toBe(LINE);
  expect(spec.name).toBe('thing');
  expect(spec.size).toEqual({ w_m: 6, h_m: 1 });
  expect(spec.view).toBe('side');
  expect(spec.rig).toEqual({ type: 'none', walk: 4 });
  expect(spec.parts.find((p) => p.id === 'c')!.parent).toBeUndefined();
  expect(spec.parts.find((p) => p.id === 'c')!.x).toBe(6);
  expect(spec.parts.find((p) => p.id === 'c')!.joint).toBeUndefined();
  expect(spec.parts.find((p) => p.id === 'c')!.pts!.length).toBe(3);
  expect(spec.parts.filter((p) => p.parent).length).toBeLessThanOrEqual(1); // the a <-> b loop is broken
  expect(spec.parts.find((p) => p.id === 'b')!.color).toBe('main');
  expect(spec.face).toBeUndefined();
  for (const f of ['name=Godzilla', 'line=#ff0000', 'size.w_m=10', 'size.h_m=big', 'view=top', 'palette.main=red', 'rig.type=flying', 'parts.c.parent=ghost', 'parts.c.joint.kind=fly', 'parts.b.pivot=middle', 'face.part=nope'])
    expect(fixes).toContain(f);
  expect(normThing({ kind: 'thing', parts: Array.from({ length: 60 }, (_, i) => ({ id: `p${i}`, shape: 'ellipse' })) }).spec.parts.length).toBe(40);
  expect(normThing(null).spec.parts.length).toBe(1);
});

test('a big thing paints at less than 2x so its texture stays at most 2048 pixels', () => {
  const big = normThing({ ...one('rrect'), size: { w_m: 6, h_m: 4 }, parts: [{ id: 'b', shape: 'rrect', x: 0, y: 2, w: 6, h: 4, color: 'main', z: 0, pivot: 'center' }] }).spec;
  const c = thingCard(big);
  expect(Math.max(c.w, c.h) * c.scale).toBeLessThanOrEqual(2048);
  expect(c.w).toBeGreaterThanOrEqual(6 * 220);
  expect(thingCard(normThing(animal).spec).scale).toBe(2);
});

const beat = (who: string, say: string, t0: number, action = 'talk', o: Partial<BeatV4> = {}): BeatV4 => {
  const ws = say.split(' ');
  const dur = ws.length * 0.3;
  return {
    who, say, action, face: 'smug', cam: null, fx: [], card: '', t0, t1: t0 + dur + 0.3, s0: t0, dur,
    words: ws.map((w, i) => ({ w, t0: (i * dur) / ws.length, t1: ((i + 1) * dur) / ws.length, key: i === ws.length - 1 })),
    env: Array.from({ length: Math.ceil(dur * 30) }, () => 0.6), ...o,
  };
};
const person = { head: 'round' as const, line: LINE, top: { color: '#999999' } };
const tl = (...beats: BeatV4[]): Timeline => ({
  ...EMPTY, set: 'park', beats, frames: Math.ceil(beats.at(-1)!.t1 * 30) + 30,
  cast: [{ id: 'ray', name: 'Ray', color: '#fff', x: -0.9, char: person }, { id: 'putt', name: 'Putt', color: '#fff', x: 1, char: car as ThingSpec }],
});

test('a thing makes no gestures and no head tilts, but walks, rolls and talks', () => {
  const t = tl(beat('ray', 'Whose car is this here', 0.3), beat('putt', 'Mine and I am leaving now', 2, 'point', { move: 0.2 }), beat('putt', 'Bye bye', 4.5, 'walk_out'));
  const k = planActing(t).find((x) => x.id === 'putt')!;
  expect(k.actions).toEqual([]);
  expect(k.faces.every((f) => f.tilt === 0)).toBe(true);
  expect(k.talk.length).toBe(2);
  expect(k.moves.length).toBe(2);
  expect(travelAt(k, 0)).toBe(0);
  expect(travelAt(k, t.frames)).toBeGreaterThan(0.8 + 2); // walked to 0.2, then off the stage
  // travel never goes back, so wheels never spin backwards
  let last = 0;
  for (let f = 0; f < t.frames; f++) {
    expect(travelAt(k, f)).toBeGreaterThanOrEqual(last);
    last = travelAt(k, f);
  }
  expect(planActing(t).find((x) => x.id === 'ray')!.actions.length).toBeGreaterThan(0);
});

test('a thing comes in and leaves with its whole card outside the picture, a person as before', () => {
  // review fix 2026-12-22: a thing was switched on with its middle at OFF, so half its card popped into view
  const half = thingCard(normThing(car).spec).w / (2 * 220);
  expect(offFor({ char: person })).toBe(OFF);
  expect(offFor({ char: car })).toBeCloseTo(OFF + half, 6);
  const t = tl(beat('ray', 'Who is coming in here', 0.3), beat('putt', 'Me I am here now', 2.5, 'walk_in'), beat('putt', 'Bye bye', 5, 'walk_out'));
  const k = planActing(t).find((x) => x.id === 'putt')!;
  expect(k.moves[0].from + 1).toBeCloseTo(OFF + half, 6); // from the right, its mark at x = 1
  expect(k.moves.at(-1)!.to + 1).toBeCloseTo(OFF + half, 6);
});

test('the camera looks at a thing\'s face, and a thing with no lines just stays', () => {
  expect(thingFaceHeight(car)).toBeCloseTo(1.02 + 0.1 * 0.44, 6);
  expect(thingFaceHeight({ kind: 'thing', size: { w_m: 1, h_m: 2 }, parts: [] })).toBeCloseTo(1.2, 6);
  const t = tl(beat('ray', 'Nobody answers me here', 0.3), beat('ray', 'Not even the car', 2));
  expect(planCamera(t, SET_INFO.park).length).toBeGreaterThan(0);
  expect(planActing(t)[1].talk).toEqual([]);
  expect(abilities(person)).toEqual({ hasArms: true, hasHead: true, canTilt: true, gestures: true });
  expect(abilities({ ...person, kind: 'robot' })).toEqual({ hasArms: true, hasHead: true, canTilt: false, gestures: false });
  expect(abilities(car as ThingSpec)).toMatchObject({ hasArms: false, canTilt: false, gestures: false });
});

test('eyeballs behind the eyes of a dark face: a colour is kept, anything else is named', () => {
  const raw = (whites: unknown) => ({ kind: 'thing', name: 'Hole', size: { w_m: 1, h_m: 1 }, view: 'front', parts: [{ id: 'a', shape: 'ellipse', x: 0, y: 0.5, w: 1, h: 1, color: 'main', z: 1 }], face: { part: 'a', whites } });
  expect(normThing(raw('#ffffff')).spec.face?.whites).toBe('#ffffff');
  const bad = normThing(raw('white'));
  expect(bad.spec.face?.whites).toBeUndefined();
  expect(bad.fixes).toContain('face.whites=white');
});
