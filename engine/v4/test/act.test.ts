import { expect, test } from 'vitest';
import job from '../fixtures/slice_job.json';
import { REST } from '../src/char/paint';
import { planActing } from '../src/act/plan';
import { ACTIONS, poseAt } from '../src/act/motion';
import { type BeatV4, EMPTY, type Timeline } from '../src/timeline';

const spec = { head: 'round' as const, line: '#1b2a52', top: { color: '#999999' } };
const beat = (who: string, say: string, t0: number, o: Partial<BeatV4> = {}): BeatV4 => {
  const ws = say.split(' ').filter(Boolean);
  const dur = o.dur ?? Math.max(0.8, ws.length * 0.3);
  return {
    who, say, action: 'talk', face: 'smug', cam: null, fx: [], card: '', t0, t1: t0 + dur + 0.3, s0: t0, dur,
    words: ws.map((w, i) => ({ w, t0: (i * dur) / ws.length, t1: ((i + 1) * dur) / ws.length, key: i === ws.length - 1 })),
    env: ws.length ? Array.from({ length: Math.ceil(dur * 30) }, () => 0.6) : [], ...o,
  };
};
const tl = (...beats: BeatV4[]): Timeline => ({
  ...EMPTY, beats, frames: Math.ceil(beats.at(-1)!.t1 * 30) + 15,
  cast: ['ray', 'bot'].map((id, i) => ({ id, name: id, color: '#fff', x: i ? 0.8 : -0.8, char: id === 'bot' ? { ...spec, kind: 'robot' as const } : spec })),
});
const track = (t: Timeline, id: string) => planActing(t).find((k) => k.id === id)!;
const LONG = beat('ray', 'I fired twelve people today. Best manager in the whole big company here', 0.5);
const deg = (r: number) => (Math.abs(r) * 180) / Math.PI;

test('the face switches on the first word of each phrase', () => {
  const fs = track(tl(LONG), 'ray').faces.map((x) => x.f);
  for (const i of [0, 5]) expect(fs).toContain(Math.round(LONG.words[i].t0 * 30) + 15);
});

test('faces are held 8 to 30 frames while the line runs', () => {
  const t = tl(LONG, beat('ray', 'No, no, no, never do that again you', 5));
  const f = track(t, 'ray').faces.map((x) => x.f);
  f.slice(1).forEach((v, i) => expect(v - f[i]).toBeGreaterThanOrEqual(8));
  const inLine = f.filter((v) => v >= 15 && v <= (LONG.s0 + LONG.dur) * 30);
  inLine.slice(1).forEach((v, i) => expect(v - inLine[i]).toBeLessThanOrEqual(30));
});

test('the head tilts 7 to 17 degrees at each switch and changes side; a robot stays level', () => {
  const t = tl(LONG, beat('bot', 'Your score is zero and I am sorry', 5));
  const said = track(t, 'ray').faces.filter((x) => x.f >= 15);
  for (const x of said) {
    expect(deg(x.tilt)).toBeGreaterThanOrEqual(7);
    expect(deg(x.tilt)).toBeLessThanOrEqual(17);
  }
  said.slice(1).forEach((x, i) => expect(Math.sign(x.tilt)).toBe(-Math.sign(said[i].tilt)));
  expect(new Set(track(t, 'bot').faces.map((x) => x.tilt))).toEqual(new Set([0]));
});

test('the body follows the face about 12 frames later, with a wind-up and a fast move', () => {
  const k = track(tl(LONG), 'ray');
  const a = k.actions[0];
  expect(Math.abs(a.f - k.faces.find((x) => x.f >= 15)!.f - 12)).toBeLessThanOrEqual(2);
  expect(a.wind).toBeGreaterThanOrEqual(6);
  expect(a.wind).toBeLessThanOrEqual(12);
  expect(a.move).toBeGreaterThanOrEqual(3);
  expect(a.move).toBeLessThanOrEqual(7);
});

test('a move never goes past its target, then holds still', () => {
  const k = track(tl(beat('ray', 'You there listen to me now please', 0.5, { action: 'angry', dur: 3 })), 'ray');
  const a = k.actions[0];
  const at = (f: number) => poseAt(k, f, REST).pose.armR[0];
  const end = at(a.f + a.wind + a.move);
  expect(Math.abs(end - REST.armR[0])).toBeGreaterThan(0.3);
  for (let f = a.f; f < a.f + a.wind + a.move + 20; f++) expect(at(f)).toBeLessThanOrEqual(end + 1e-9);
  for (let f = 0; f < 20; f++) expect(at(a.f + a.wind + a.move + f)).toBeCloseTo(end, 9);
});

test('between actions only the breath moves, by at most a pixel', () => {
  const k = track(tl(LONG), 'bot');
  for (let f = 40; f < 100; f++) {
    const { breath, ...rest } = poseAt(k, f, REST).pose;
    const { breath: _, ...base } = REST;
    expect(rest).toEqual({ ...base, turn: poseAt(k, 40, REST).pose.turn });
    expect(Math.abs(breath)).toBeLessThanOrEqual(1);
  }
});

test('mouths move only on their own voice; a silent beat still gets a face', () => {
  const t = tl(LONG, beat('bot', '', 5, { face: 'tired', dur: 1.2 }), beat('ray', 'And?', 7, { dur: 0.5 }));
  const ray = track(t, 'ray');
  const bot = track(t, 'bot');
  expect(bot.talk).toEqual([]);
  expect(bot.faces.some((x) => x.mood === 'tired')).toBe(true);
  expect(ray.talk).toHaveLength(2);
  expect(ray.faces.filter((x) => x.f >= 210)).toHaveLength(1);
  for (let f = 0; f < t.frames; f++) {
    const speaking = ray.talk.some((k) => f >= k.f0 && f < k.f1);
    if (!speaking) expect(poseAt(ray, f, REST).face.open).toBe(0);
    expect(poseAt(bot, f, REST).face.open).toBe(0);
  }
});

test('a listener can be told how to react', () => {
  const t = tl(LONG, beat('bot', 'Done.', 5, { react: 'scared' }));
  expect(track(t, 'ray').faces.at(-1)!.mood).toBe('scared');
});

test('walk_in brings the character from off screen to its mark before the line starts', () => {
  const k = track(tl(LONG, beat('bot', 'Hello Ray', 5, { action: 'walk_in', s0: 5.5, dur: 1 })), 'bot');
  expect(Math.abs(poseAt(k, 100, REST).dx)).toBeGreaterThan(1.9);
  expect(poseAt(k, 166, REST).dx).toBe(0);
});

test('they look at each other, and the speaker also plays to the camera', () => {
  const t = tl(LONG, beat('bot', 'Your score is zero. I am sorry.', 6));
  const [ray, bot] = [track(t, 'ray'), track(t, 'bot')];
  expect(poseAt(bot, 90, REST).pose.turn).toBeLessThan(-0.5); // listens to Ray on the left
  const said = Array.from({ length: 110 }, (_, i) => poseAt(ray, 20 + i, REST).pose.turn);
  expect(Math.max(...said)).toBeGreaterThan(0.5);
  expect(Math.min(...said)).toBeLessThan(0.3);
  expect(poseAt(ray, 230, REST).pose.turn).toBeGreaterThan(0.5);
});

test('with three people, listeners look at the speaker and the speaker at who they answer', () => {
  const t = tl(beat('bot', 'What did you do now', 0.5, { dur: 2 }), beat('ray', 'Nothing at all my friend', 4, { dur: 2 }));
  t.cast.push({ ...t.cast[0], id: 'max', name: 'max', x: -2 }); // left of Ray, the robot is right of him
  expect(poseAt(track(t, 'max'), 60, REST).pose.turn).toBeGreaterThan(0.5);
  expect(poseAt(track(t, 'ray'), 150, REST).pose.turn).toBeGreaterThan(0.5);
  expect(poseAt(track(t, 'bot'), 150, REST).pose.turn).toBeLessThan(-0.5);
  t.cast.reverse(); // whatever the order of the cast list
  expect(poseAt(track(t, 'ray'), 150, REST).pose.turn).toBeGreaterThan(0.5);
});

test('nobody on stage yet: the speaker talks to the camera', () => {
  const t = tl(LONG, beat('bot', 'Hello Ray', 6, { action: 'walk_in', s0: 7, dur: 1 }));
  for (let f = 0; f < 120; f++) expect(poseAt(track(t, 'ray'), f, REST).pose.turn).toBe(0);
});

test('a move walks there: turned that way, stepping, and stays', () => {
  const t = tl(beat('ray', 'Come here right now you', 1, { move: -0.2, look: 'camera', dur: 2 }), beat('bot', 'No.', 4));
  const k = track(t, 'ray');
  const x = (f: number) => -0.8 + poseAt(k, f, REST).dx;
  expect(x(20)).toBeCloseTo(-0.8);
  expect(x(150)).toBeCloseTo(-0.2);
  const steps = Array.from({ length: 40 }, (_, i) => poseAt(k, 30 + i, REST).pose);
  expect(Math.max(...steps.map((p) => p.gait))).toBeGreaterThan(0.8);
  expect(Math.max(...steps.map((p) => p.turn))).toBeGreaterThan(0.8);
  expect(poseAt(k, 150, REST).pose.gait).toBe(0);
});

test('someone who is not speaking can be directed too', () => {
  const t = tl(LONG, beat('bot', 'I fired one person today', 6, { also: [{ who: 'ray', action: 'walk_out', look: 'away' }] }));
  expect(poseAt(track(t, 'ray'), t.frames - 1, REST).dx).toBeLessThan(-1.5);
});

test('someone who walks out leaves by the nearer side, not the side of their mark', () => {
  // bot's mark is right (0.8); it is moved to the far left first, then walks out: it must leave on the left
  const t = tl(beat('bot', 'Over here now', 0.5, { move: -1.4 }), beat('ray', 'Fine, go away', 3, { also: [{ who: 'bot', action: 'walk_out' }] }));
  expect(0.8 + poseAt(track(t, 'bot'), t.frames - 1, REST).dx).toBeLessThan(-3);
  const u = tl(beat('bot', 'Bye', 0.5, { action: 'walk_out' }), beat('ray', 'Good, now it is quiet', 5));
  expect(0.8 + poseAt(track(u, 'bot'), u.frames - 1, REST).dx).toBeGreaterThan(3);
});

test('a long line gets a new gesture for later phrases, without passing through rest', () => {
  const k = track(tl(beat('ray', 'I fired twelve people today. Best manager in the company. Nobody does it better.', 0.5, { dur: 5 })), 'ray');
  expect(k.actions.length).toBeGreaterThanOrEqual(2);
  const [a, b] = k.actions;
  const before = poseAt(k, b.f - 1, REST).pose;
  const after = poseAt(k, b.f, REST).pose;
  expect(a.name).toBe('talk');
  for (const i of [0, 1]) expect(after.armR[i]).toBeCloseTo(before.armR[i], 1);
});

test('someone who left and speaks again comes back to the picture first', () => {
  const t = tl(beat('bot', 'I am leaving now', 0.5, { action: 'walk_out' }), beat('ray', 'Good, now it is quiet', 5), beat('bot', 'I am back', 9));
  const k = track(t, 'bot');
  expect(0.8 + poseAt(k, 140, REST).dx).toBeGreaterThan(3); // out of every shot
  expect(poseAt(k, 271, REST).dx).toBeCloseTo(0);
});

test('a second walk starts from where the first one was', () => {
  const k = track(tl(beat('ray', 'Go', 1, { move: 0.4, dur: 0.3 }), beat('ray', 'No', 1.4, { move: -1.4, dur: 3 })), 'ray');
  for (let f = 20; f < 120; f++) expect(Math.abs(poseAt(k, f + 1, REST).dx - poseAt(k, f, REST).dx)).toBeLessThan(0.25);
});

test('every action of the app has a pose', () => {
  const APP = ['talk', 'wave', 'point', 'shrug', 'jump', 'surprised', 'laugh', 'angry', 'sad', 'facepalm', 'think', 'dance', 'walk_in', 'walk_out', 'idle', 'nod', 'salute', 'clap', 'cross_arms'];
  expect(APP.filter((a) => !(a in ACTIONS))).toEqual([]);
  expect(job.beats.filter((b) => !(b.action in ACTIONS))).toEqual([]);
});
