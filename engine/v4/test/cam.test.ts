import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { expect, test } from 'vitest';
import { walkAt } from '../src/act/motion';
import { planActing } from '../src/act/plan';
import { camAt, planCamera } from '../src/cam/plan';
import { SET_INFO } from '../src/sets/data';
import { type BeatV4, EMPTY, type Timeline } from '../src/timeline';

const spec = { head: 'round' as const, line: '#1b2a52', top: { color: '#999999' } };
/** Alternating speakers: [seconds of speech, camera] per beat, with a small gap. */
const tl = (beats: [number, string | null][], gap = 0.28): Timeline => {
  let t = 0.12;
  const out = beats.map(([dur, cam], i): BeatV4 => {
    const b = { who: i % 2 ? 'bot' : 'ray', say: 'x', action: 'talk', face: null, cam, fx: [], card: '', t0: t, t1: t + dur + gap, s0: t, dur, words: [], env: [] };
    t = b.t1;
    return b;
  });
  return { ...EMPTY, set: 'office', beats: out, frames: Math.ceil((t + 0.45) * 30),
    cast: [{ id: 'ray', name: 'Ray', color: '#fff', x: -0.8, char: { ...spec, height: 1.1 } }, { id: 'bot', name: 'Bot', color: '#fff', x: 0.8, char: { ...spec, height: 0.8 } }] };
};
const info = SET_INFO.office;
const NORMAL = tl([[3.5, 'push'], [2.1, 'pull'], [2.5, null], [2.1, null], [1.3, 'close'], [2.4, 'face'], [3.4, 'over'], [0.5, null], [1.1, 'close'], [2.4, 'low'], [0.9, 'sweep'], [1.6, 'two'], [1.6, null], [3, 'low'], [0.6, 'wide'], [3.6, 'push']]);
const QUICK = tl(Array.from({ length: 24 }, () => [0.45, null] as [number, null]), 0.1);
const LONGLINE = tl([[11, null], [2, null]]);

test.each([['normal', NORMAL], ['quick back and forth', QUICK], ['one long line', LONGLINE]])('%s: 1.3-4 s per shot, no gaps, no double cuts', (_, t) => {
  const shots = planCamera(t, info);
  expect(shots[0].f0).toBe(0);
  expect(shots.at(-1)!.f1).toBe(t.frames);
  shots.forEach((s, i) => {
    if (i) expect(s.f0).toBe(shots[i - 1].f1);
    const n = s.f1 - s.f0;
    expect(n).toBeLessThanOrEqual(120);
    expect(n).toBeGreaterThanOrEqual(i < shots.length - 1 ? 40 : 30);
  });
});

test.each([['normal', NORMAL], ['quick', QUICK]])('%s: the camera never stops, stays in the room, low and wide', (_, t) => {
  const shots = planCamera(t, info);
  for (let f = 0; f < t.frames; f++) {
    const c = camAt(shots, f);
    expect(c.fovV).toBeGreaterThanOrEqual(64);
    expect(c.fovV).toBeLessThanOrEqual(72);
    expect(c.pos[1]).toBeGreaterThanOrEqual(0.5);
    expect(c.pos[1]).toBeLessThanOrEqual(1.3);
    c.pos.forEach((v, i) => {
      expect(v).toBeGreaterThanOrEqual(info.bounds.min[i]);
      expect(v).toBeLessThanOrEqual(info.bounds.max[i]);
    });
    for (const b of info.solids) expect(c.pos.every((v, i) => v > b.min[i] && v < b.max[i])).toBe(false);
    if (f) expect(camAt(shots, f - 1)).not.toEqual(c);
  }
});

test('the camera a beat asks for is used, and the same idea never plays twice in a row', () => {
  const names = planCamera(NORMAL, info).map((s) => s.name);
  for (const n of ['push', 'pull', 'sweep', 'wide']) expect(names).toContain(n);
  names.slice(1).forEach((n, i) => expect(n).not.toBe(names[i]));
});

test('nobody says a whole line while the camera is on someone else alone', () => {
  for (const t of [NORMAL, QUICK, tl([[3, 'push'], [1.5, 'close'], [1.4, 'close'], [0.8, 'face'], [2, null], [1, 'low'], [2.5, null]])]) {
    const shots = planCamera(t, info);
    for (const b of t.beats) {
      const mid = Math.round((b.s0 + b.dur / 2) * 30);
      const s = shots.findLast((x) => mid >= x.f0)!;
      if (['two', 'wide', 'pull', 'sweep'].includes(s.name)) continue;
      const c = camAt(shots, mid);
      const me = t.cast.find((x) => x.id === b.who)!.x;
      const other = t.cast.find((x) => x.id !== b.who)!.x;
      expect(Math.abs(c.target[0] - me)).toBeLessThan(Math.abs(c.target[0] - other));
    }
  }
});

/** Half the width of the 9:16 picture at distance d, for a vertical field of view in degrees. */
const inPicture = (c: ReturnType<typeof camAt>, x: number) => {
  const [dx, dz] = [c.target[0] - c.pos[0], c.target[2] - c.pos[2]];
  const len = Math.hypot(dx, dz);
  const [vx, vz] = [x - c.pos[0], -c.pos[2]];
  const ahead = (vx * dx + vz * dz) / len;
  const aside = Math.abs(vx * dz - vz * dx) / len;
  return ahead > 0 && aside < ahead * Math.tan((c.fovV * Math.PI) / 360) * (9 / 16);
};

test('in any sketch, whoever speaks is in the picture', () => {
  let seed = 7;
  const rnd = (n: number) => (seed = (seed * 16807) % 2147483647) % n;
  const cams = [null, null, 'two', 'wide', 'pull', 'close', 'push', 'low', 'over', 'face'];
  const missed: string[] = [];
  for (let k = 0; k < 250; k++) {
    const n = 1 + rnd(3);
    const marks = [[0], [-0.8, 0.8], [-1.25, 0, 1.25]][n - 1];
    const t = tl(Array.from({ length: 12 }, () => [0.5 + rnd(30) / 10, cams[rnd(cams.length)]] as [number, string | null]));
    t.cast = marks.map((x, i) => ({ ...t.cast[0], id: 'abc'[i], name: 'abc'[i], x }));
    t.beats.forEach((b, i) => {
      b.who = 'abc'[rnd(n)];
      if (rnd(5) === 0) b.move = (rnd(31) - 15) / 10;
      if (i && rnd(9) === 0) b.action = 'walk_in';
      if (rnd(12) === 0) b.action = 'walk_out';
      if (n > 1 && rnd(10) === 0) b.also = [{ who: 'abc'[('abc'.indexOf(b.who) + 1) % n], action: 'walk_out' }];
    });
    const shots = planCamera(t, info);
    const tracks = planActing(t);
    for (const b of t.beats) {
      const mid = Math.round((b.s0 + b.dur * 0.6) * 30);
      const i = t.cast.findIndex((c) => c.id === b.who);
      const s = shots.findLast((x) => mid >= x.f0)!;
      if (!inPicture(camAt(shots, mid), t.cast[i].x + walkAt(tracks[i], mid).dx)) missed.push(`${k}/${t.beats.indexOf(b)} ${s.name} ${b.action} n${n} x${(t.cast[i].x + walkAt(tracks[i], mid).dx).toFixed(1)} cam${camAt(shots, mid).target[0].toFixed(1)} z${camAt(shots, mid).pos[2].toFixed(1)}`);
    }
  }
  expect(missed.length, missed.join('\n')).toBeLessThanOrEqual(2); // of 3000 lines
});

test('the sweep over the chairs has nobody in front of the lens', () => {
  const shots = planCamera(NORMAL, info);
  const s = shots.find((x) => x.name === 'sweep')!;
  for (let f = s.f0; f < s.f1; f++) expect(camAt(shots, f).pos[2]).toBeLessThan(-0.1);
});

test('the camera follows someone who walks', () => {
  const t = tl([[3.5, 'push'], [2, null]]);
  t.beats[0].move = 0.3;
  const shots = planCamera(t, info);
  const ray = planActing(t)[0];
  for (let f = 0; f < shots[0].f1; f++) {
    const x = -0.8 + walkAt(ray, f).dx;
    expect(Math.abs(camAt(shots, f).target[0] - x)).toBeLessThan(0.2); // a face is 0.8 m wide
  }
  expect(camAt(shots, shots[0].f1 - 1).target[0]).toBeCloseTo(0.3, 1);
});

test('plan.mjs writes the shots and a whoosh for every fast one', () => {
  writeFileSync('out/t_cam.json', JSON.stringify(NORMAL));
  execFileSync(process.execPath, ['plan.mjs', 'out/t_cam.json', 'out/t_plan.json']);
  const plan = JSON.parse(readFileSync('out/t_plan.json', 'utf8'));
  const fast = plan.shots.filter((s: { fast: boolean }) => s.fast);
  expect(fast.length).toBeGreaterThan(0);
  expect(plan.whoosh).toEqual(fast.map((s: { f0: number }) => s.f0 / 30));
});
