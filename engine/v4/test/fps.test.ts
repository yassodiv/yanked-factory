import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { describe, expect, test } from 'vitest';
import { poseAt } from '../src/act/motion';
import { type ActTrack, planActing } from '../src/act/plan';
import { camAt, planCamera } from '../src/cam/plan';
import { REST } from '../src/char/paint';
import { fxAt, LAND_SEC, landFrames } from '../src/fx/timing';
import { sketchMetadata } from '../src/Root';
import { SET_INFO } from '../src/sets/data';
import { type Fps, FPS_CHOICES, sec } from '../src/time';
import { type BeatV4, EMPTY, type Timeline } from '../src/timeline';
import { dump } from './fpsDump';

const load = (name: string): Timeline => JSON.parse(readFileSync(`test/fixtures/tl_${name}.json`, 'utf8'));

/** sha256 of dump() for real 30 fps reels, made before the frame-rate choice existed (2026-12-21). A change here
 * means already approved reels would render differently: do not update the hash unless that is what is wanted. */
const BEFORE: Record<string, string> = {
  test_phase1_ab: '46045b6a7b1d09fad00c5495bc29a6e200be14208dc49708bbcb09877f087bdf',
  v4_free_park: '55b5d6dc5ca2a38e2b39ced9ecb48a773fdff76f95413dbee5be683aa735c68d',
  v4_one_chair: '89c8b03fb993427d2380d32f6a9ded011e88246dbda53dc5ea66c8f1324cc3dd',
};

test.each(Object.keys(BEFORE))('%s at 30 fps: every plan and frame exactly as before', (name) => {
  const t = load(name);
  expect(t.fps).toBe(30);
  expect(createHash('sha256').update(dump(t)).digest('hex')).toBe(BEFORE[name]);
});

test('a timeline without fps plays at 30', () => {
  const t = load('test_phase1_ab');
  const { fps: _, ...old } = t;
  expect(dump(old as Timeline)).toBe(dump(t));
});

/** The same reel at another frame rate, the way the Python side writes it: frames = ceil(seconds * fps), env per frame. */
const atFps = (t: Timeline, fps: Fps): Timeline => ({
  ...t, fps, frames: Math.ceil((t.frames / t.fps) * fps),
  beats: t.beats.map((b) => ({ ...b, env: Array.from({ length: Math.ceil((b.env.length * fps) / t.fps) }, (_, i) => b.env[Math.floor((i * t.fps) / fps)]) })),
});

const spec = { head: 'round' as const, line: '#1b2a52', top: { color: '#999999' } };
const beat = (who: string, say: string, t0: number, fps: number): BeatV4 => {
  const ws = say.split(' ');
  const dur = ws.length * 0.3;
  return {
    who, say, action: 'talk', face: 'smug', cam: null, fx: [], card: '', t0, t1: t0 + dur + 0.3, s0: t0, dur,
    words: ws.map((w, i) => ({ w, t0: (i * dur) / ws.length, t1: ((i + 1) * dur) / ws.length, key: i === ws.length - 1 })),
    env: Array.from({ length: Math.ceil(dur * fps) }, () => 0.6),
  };
};
const synth = (fps: Fps): Timeline => {
  const beats = [beat('ray', 'I fired twelve people today. Best manager in the whole big company here', 0.5, fps), beat('ray', 'No, no, no, never do that again you', 5, fps)];
  return {
    ...EMPTY, fps, beats, frames: Math.ceil((beats.at(-1)!.t1 + 0.5) * fps),
    cast: ['ray', 'bot'].map((id, i) => ({ id, name: id, color: '#fff', x: i ? 0.8 : -0.8, char: spec })),
  };
};

describe.each([24, 60, 144] as const)('at %i fps the timings stay the same in seconds', (fps) => {
  const one = 1 / fps; // a frame of rounding

  test('faces are held 0.27 to 1 s while the line runs', () => {
    const t = synth(fps);
    const k = planActing(t).find((x) => x.id === 'ray')!;
    expect(k.fps).toBe(fps);
    const f = k.faces.map((x) => x.f);
    f.slice(1).forEach((v, i) => expect((v - f[i]) / fps).toBeGreaterThanOrEqual(8 / 30 - one));
    const s0 = sec(t.beats[0].s0, fps);
    const inLine = f.filter((v) => v >= s0 && v <= (t.beats[0].s0 + t.beats[0].dur) * fps);
    expect(inLine.length).toBeGreaterThan(2);
    inLine.slice(1).forEach((v, i) => expect((v - inLine[i]) / fps).toBeLessThanOrEqual(1 + one));
  });

  test('the body follows the face about 0.4 s later and lands its move in about 0.43 s', () => {
    const k = planActing(synth(fps)).find((x) => x.id === 'ray')!;
    const a = k.actions[0];
    const face = k.faces.find((x) => x.f >= sec(0.5, fps))!;
    expect(Math.abs((a.f - face.f) / fps - 0.4)).toBeLessThanOrEqual(2 / 30);
    expect(Math.abs((a.wind + a.move) / fps - 13 / 30)).toBeLessThanOrEqual(2 * one);
  });

  test('a blink lasts about 0.13 s and comes every 3.2 s', () => {
    const k: ActTrack = { id: 'ray', fps, faces: [{ f: -10, mood: 'neutral', tilt: 0 }], actions: [], talk: [], looks: [{ f: -10, turn: 0 }], moves: [] };
    const runs: { at: number; n: number }[] = [];
    for (let f = 0; f < 20 * fps; f++) {
      if (!poseAt(k, f, REST).face.blink) continue;
      const last = runs.at(-1);
      if (last && last.at + last.n === f) last.n++;
      else runs.push({ at: f, n: 1 });
    }
    expect(runs.length).toBeGreaterThanOrEqual(5);
    for (const r of runs) expect(Math.abs(r.n / fps - 4 / 30)).toBeLessThanOrEqual(one);
    runs.slice(1).forEach((r, i) => expect(Math.abs((r.at - runs[i].at) / fps - 97 / 30)).toBeLessThanOrEqual(2 * one));
  });

  test('the breath goes at the same speed in seconds', () => {
    const k: ActTrack = { id: 'ray', fps, faces: [{ f: -10, mood: 'neutral', tilt: 0 }], actions: [], talk: [], looks: [{ f: -10, turn: 0 }], moves: [] };
    const k30: ActTrack = { ...k, fps: 30 };
    for (const s of [0, 0.5, 1, 2.5]) expect(poseAt(k, s * fps, REST).pose.breath).toBeCloseTo(poseAt(k30, s * 30, REST).pose.breath, 9);
  });

  test('every shot is 1.33-4 s (the last at least 1 s), no gaps', () => {
    const t = atFps(load('test_phase1_ab'), fps);
    const shots = planCamera(t, SET_INFO[t.set]);
    expect(shots[0].f0).toBe(0);
    expect(shots.at(-1)!.f1).toBe(t.frames);
    shots.forEach((s, i) => {
      expect(s.fps).toBe(fps);
      if (i) expect(s.f0).toBe(shots[i - 1].f1);
      const n = (s.f1 - s.f0) / fps;
      expect(n).toBeLessThanOrEqual(4 + one);
      expect(n).toBeGreaterThanOrEqual(i < shots.length - 1 ? 40 / 30 - one : 1 - one);
      expect(s.follow.length).toBe(s.f1 - s.f0);
    });
    // a fast shot does 80% of its move in the first 14/30 s
    const key = { ...shots[0].from, fovV: 60 };
    const fast = { ...shots[0], fast: true, f1: shots[0].f0 + 3 * fps, from: key, to: { ...key, fovV: 70 }, follow: [] };
    const p = (s: number) => (camAt([fast], fast.f0 + sec(s, fps)).fovV - 60) / 10;
    expect(p(14 / 30)).toBeCloseTo(0.8 + (0.2 * 14) / 30 / 3, 2);
    expect(p(0.2)).toBeGreaterThan(0.3);
  });

  test('the camera follows a walk with the same lag in seconds', () => {
    const base = load('v4_free_park');
    const a = planCamera(base, SET_INFO[base.set]);
    const t = atFps(base, fps);
    const b = planCamera(t, SET_INFO[t.set]);
    // compare the follow of shots that start at the same time
    let checked = 0;
    for (const s of a) {
      const o = b.find((x) => Math.abs(x.f0 / fps - s.f0 / 30) < 0.02 && x.name === s.name);
      if (!o || !s.follow.some((v) => Math.abs(v) > 0.05)) continue;
      for (let k = 0; k < s.follow.length; k += 6) {
        const j = Math.min(o.follow.length - 1, Math.round((k / 30) * fps));
        expect(Math.abs(o.follow[j] - s.follow[k])).toBeLessThan(0.08);
      }
      checked++;
    }
    expect(checked).toBeGreaterThan(0);
  });

  test('a drop falls for 1/3 s, an appear pops in 1/3 s', () => {
    const land = landFrames(fps);
    expect(land / fps).toBeCloseTo(LAND_SEC, 1);
    expect(fxAt('drop', 100 + land, 100, 100 + 2 * fps, false, fps)!.y).toBe(0);
    expect(fxAt('drop', 100 + land - 1, 100, 100 + 2 * fps, false, fps)!.y).toBeGreaterThan(0);
    expect(fxAt('appear', 100 + sec(1, fps), 100, 100 + 2 * fps, false, fps)).toEqual({ y: 0, sx: 1, sy: 1 });
  });

  test('plan.mjs gives the whoosh in seconds: f0 / fps', () => {
    const t = atFps(load('v4_one_chair'), fps);
    writeFileSync(`out/t_fps${fps}.json`, JSON.stringify(t));
    execFileSync(process.execPath, ['plan.mjs', `out/t_fps${fps}.json`, `out/t_fps${fps}_plan.json`]);
    const plan = JSON.parse(readFileSync(`out/t_fps${fps}_plan.json`, 'utf8'));
    expect(plan.whoosh).toEqual(plan.shots.filter((s: { fast: boolean }) => s.fast).map((s: { f0: number }) => s.f0 / fps));
  });
});

test('the frame rates a reel can have', () => {
  expect([...FPS_CHOICES]).toEqual([24, 30, 60, 120, 144]);
  expect(landFrames(30)).toBe(10);
});

test('the sketch takes its frame rate from the timeline', () => {
  const t = atFps(load('test_phase1_ab'), 144);
  expect(sketchMetadata({ props: { timeline: t } })).toEqual({ durationInFrames: t.frames, fps: 144 });
  expect(sketchMetadata({ props: { timeline: load('test_phase1_ab') } }).fps).toBe(30);
});
