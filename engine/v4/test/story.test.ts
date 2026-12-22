import { readFileSync } from 'node:fs';
import { expect, test } from 'vitest';
import { planActing } from '../src/act/plan';
import { type CamKey, camAt, planCamera } from '../src/cam/plan';
import { MAX_PITCH, STORY, STORY_LONG } from '../src/cam/story';
import { SET_INFO } from '../src/sets/data';
import { heroAt, heroFacing, heroPoint, heroScale, heroSize } from '../src/story/hero';
import { type BeatV4, EMPTY, type HeroV4, type Timeline } from '../src/timeline';

const monster = JSON.parse(readFileSync('fixtures/things/monster.json', 'utf8'));
const car = JSON.parse(readFileSync('fixtures/things/car.json', 'utf8'));
const spec = { head: 'round' as const, line: '#1b2a52', top: { color: '#999999' } };
const info = SET_INFO.field;

/** Narrator lines (and character lines for ids in the cast): [who, seconds, camera, show]. */
const story = (beats: [string, number, string | null, string?][], hero?: Partial<HeroV4>, cast = ['ray']): Timeline => {
  let t = 0.12;
  const out = beats.map(([who, dur, cam, show]): BeatV4 => {
    const narr = who === 'narrator';
    const b: BeatV4 = { who, say: 'x', action: 'talk', face: null, cam, fx: [], card: '', t0: t, t1: t + dur + 0.28, s0: t, dur, words: [{ w: 'x', t0: 0, t1: dur, key: true }],
      env: narr ? [] : Array.from({ length: Math.ceil(dur * 30) }, () => 0.5), ...(narr ? { narr: true, show: show ?? '' } : {}) };
    t = b.t1;
    return b;
  });
  return {
    ...EMPTY, set: 'field', beats: out, frames: Math.ceil((t + 0.45) * 30),
    cast: cast.map((id, i) => ({ id, name: id, color: '#ffffff', x: i ? 0.8 : -0.8, char: { ...spec, height: 1 } })),
    ...(hero ? { hero: { id: 'grumbo', name: 'Grumbo', char: monster, x: -3, z: -4, h: 4.4, ...hero } } : {}),
  };
};

/** Where a point lands in the 9:16 picture: [x, y] from -1 to 1 inside it, or null behind the camera. */
const project = (c: CamKey, p: number[]) => {
  const sub = (a: number[], b: number[]) => a.map((v, i) => v - b[i]);
  const dot = (a: number[], b: number[]) => a.reduce((s, v, i) => s + v * b[i], 0);
  const cross = (a: number[], b: number[]) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = (a: number[]) => a.map((v) => v / Math.hypot(...a));
  const f = norm(sub(c.target, c.pos));
  const r = norm(cross(f, c.up ?? [0, 1, 0]));
  const u = cross(r, f);
  const d = sub(p, c.pos);
  const z = dot(d, f);
  if (z <= 0) return null;
  const tv = Math.tan((c.fovV * Math.PI) / 360);
  return [dot(d, r) / z / (tv * (9 / 16)), dot(d, u) / z / tv];
};
const inFrame = (c: CamKey, p: number[], margin = 1) => {
  const q = project(c, p);
  return !!q && Math.abs(q[0]) <= margin && Math.abs(q[1]) <= margin;
};

test('the hero stands, walks through its path with a start and a stop, and travels forward', () => {
  const h: HeroV4 = { id: 'g', name: 'G', char: monster, x: -10, z: -6, h: 4, path: [{ t: 4, x: 0, z: -6 }, { t: 6, x: 0, z: -6 }, { t: 8, x: 0, z: -2 }] };
  expect(heroAt(h, 0)).toMatchObject({ x: -10, z: -6, gait: 0, travel: 0 });
  expect(heroAt(h, 2).gait).toBeCloseTo(1, 5);
  expect(heroAt(h, 2).heading).toEqual([1, 0]);
  expect(heroAt(h, 4)).toMatchObject({ x: 0, z: -6, gait: 0 });
  expect(heroAt(h, 5).travel).toBeCloseTo(10, 5);
  expect(heroAt(h, 5).heading).toEqual([1, 0]); // standing, it still faces the way it went
  expect(heroAt(h, 7).heading[1]).toBeCloseTo(1, 5);
  expect(heroAt(h, 99)).toMatchObject({ x: 0, z: -2, travel: 14 });
  let last = -1;
  for (let t = 0; t <= 9; t += 1 / 30) {
    const s = heroAt(h, t);
    expect(s.travel).toBeGreaterThanOrEqual(last - 1e-9);
    last = s.travel;
  }
  // 4 m tall whatever the spec's size; the scale is kept inside 0.5-9 m
  expect(heroSize(h).h).toBeCloseTo(4, 5);
  expect(heroScale({ ...h, h: 50 }) * 2).toBeCloseTo(9, 5);
  expect(heroScale({ ...h, h: undefined, scale: 2 })).toBe(2);
});

test('a side-view hero points the way it goes as the camera sees it', () => {
  const st = { x: 0, z: 0, heading: [1, 0] as [number, number], travel: 0, gait: 1 };
  expect(heroFacing(st, [0, 2, 10])).toBe(1); // seen from the front it goes right
  expect(heroFacing(st, [0, 2, -10])).toBe(-1); // from behind, left
});

test.each(Object.keys(STORY))('%s: never under the ground, inside the open bounds, not too steep, the hero in the picture', (name) => {
  for (const path of [undefined, [{ t: 1, x: -3, z: -4 }, { t: 6, x: 6, z: -6 }]]) {
    for (const char of [monster, car]) {
      const t = story([['narrator', 4, name], ['narrator', 3, name === 'aerial' ? 'crane' : 'aerial']], { path, char, x: -3, z: -4 });
      const shots = planCamera(t, info);
      const s = shots.find((x) => x.name === name)!;
      expect(s, `${name} was not used`).toBeTruthy();
      expect(s.free).toBe(true);
      const size = heroSize(t.hero!);
      for (let f = s.f0; f < s.f1; f++) {
        const c = camAt(shots, f);
        expect(c.pos[1]).toBeGreaterThanOrEqual(0.25);
        c.pos.forEach((v, i) => {
          expect(v).toBeGreaterThanOrEqual(info.openBounds!.min[i]);
          expect(v).toBeLessThanOrEqual(info.openBounds!.max[i]);
        });
        const pitch = (Math.atan2(c.pos[1] - c.target[1], Math.hypot(c.pos[0] - c.target[0], c.pos[2] - c.target[2])) * 180) / Math.PI;
        expect(pitch).toBeLessThanOrEqual(MAX_PITCH + 0.5);
        const h = heroAt(t.hero!, f / 30);
        if (name === 'closeobj') {
          // one part up close: what it looks at is on the hero
          expect(Math.hypot(c.target[0] - h.x, c.target[2] - h.z)).toBeLessThan(size.w / 2 + 0.3);
          expect(c.target[1]).toBeGreaterThan(0);
          // and it is the face (or the wheel) as this camera sees it, not where it would be for another camera
          const seen = [size.face, size.low].map(([x, y]) => heroPoint(h, c.pos, x, y, size.view));
          if (!path) expect(Math.min(...seen.map((q) => Math.hypot(...q.map((v, i) => v - c.target[i]))))).toBeLessThan(0.25);
          expect(c.target[1]).toBeLessThan(size.h);
          expect(Math.hypot(...c.pos.map((v, i) => v - c.target[i]))).toBeLessThan(2.1);
        } else {
          expect(inFrame(c, [h.x, size.h / 2, h.z]), `${name} f${f} ${JSON.stringify(c)}`).toBe(true);
        }
      }
    }
  }
});

test('the top shot carries its own up vector and the camera is never straight above the hero', () => {
  const t = story([['narrator', 3, 'top']], {});
  const shots = planCamera(t, info);
  for (let f = 0; f < shots[0].f1; f++) {
    const c = camAt(shots, f);
    expect(c.up).toBeTruthy();
    expect(Math.hypot(c.pos[0] - c.target[0], c.pos[2] - c.target[2])).toBeGreaterThan(3);
  }
});

test('narrator lines on auto get story shots; only moving ones hold longer than 4 s, up to 6 s', () => {
  const t = story([['narrator', 7.5, null], ['narrator', 3, null], ['narrator', 5.5, null], ['narrator', 2.5, null], ['narrator', 3.5, 'auto'], ['narrator', 9, null]], {});
  const shots = planCamera(t, info);
  for (const s of shots) {
    expect(STORY[s.name], s.name).toBeTruthy();
    const n = s.f1 - s.f0;
    expect(n).toBeLessThanOrEqual(180);
    if (n > 120) expect(STORY_LONG).toContain(s.name); // on auto: aerial or crane
  }
  expect(shots.some((s) => s.f1 - s.f0 > 120)).toBe(true);
  shots.slice(1).forEach((s, i) => expect(s.name).not.toBe(shots[i].name));
});

test('an asked-for track or orbit over a 5 s narrator line is one shot; lowhero and closeobj stay under 4 s', () => {
  for (const cam of ['track', 'orbithero', 'top']) {
    const shots = planCamera(story([['narrator', 4.6, cam], ['narrator', 3, 'aerial']], { path: [{ t: 5, x: 4, z: -4 }] }), info);
    expect(shots[0].name).toBe(cam);
    expect(shots[0].f1 - shots[0].f0).toBeGreaterThan(120);
  }
  for (const cam of ['lowhero', 'closeobj']) {
    const shots = planCamera(story([['narrator', 4.6, cam], ['narrator', 3, 'aerial']], {}), info);
    for (const s of shots) expect(s.f1 - s.f0).toBeLessThanOrEqual(120);
  }
});

test('track only when the hero moves, and then it goes along with it', () => {
  const still = planCamera(story(Array.from({ length: 10 }, () => ['narrator', 2, null] as [string, number, null]), {}), info);
  expect(still.map((s) => s.name)).not.toContain('track');
  const t = story([['narrator', 3, 'track']], { path: [{ t: 0.1, x: -3, z: -4 }, { t: 3, x: 5, z: -4 }] });
  const shots = planCamera(t, info);
  expect(shots[0].follow3).toBeTruthy();
  const a = camAt(shots, 10).pos[0];
  const b = camAt(shots, shots[0].f1 - 1).pos[0];
  expect(b - a).toBeGreaterThan(3);
});

test('a narrator line puts nobody on stage and moves no mouth; the one it shows acts without a mouth', () => {
  const t = story([['ray', 2, null], ['narrator', 3, null, ''], ['narrator', 3, null, 'ray'], ['bot', 2, null]], {}, ['ray', 'bot']);
  const [ray, bot] = planActing(t);
  expect(ray.talk).toHaveLength(1); // only its own line
  expect(bot.talk).toHaveLength(1);
  expect(ray.moves).toHaveLength(0);
  const s0 = Math.round(t.beats[2].s0 * 30);
  expect(ray.faces.some((f) => f.f >= s0 && f.f < Math.round(t.beats[2].t1 * 30))).toBe(true); // it acts
  expect(ray.actions.some((a) => a.f >= s0)).toBe(true);
});

test('on a narrator line that shows someone the camera is on them; over the hero, on the hero', () => {
  const t = story([['narrator', 3, null, 'bot'], ['narrator', 3, null, '']], {}, ['ray', 'bot']);
  const shots = planCamera(t, info);
  const mid = (b: BeatV4) => Math.round((b.s0 + b.dur / 2) * 30);
  expect(Math.abs(camAt(shots, mid(t.beats[0])).target[0] - 0.8)).toBeLessThan(0.5);
  const c = camAt(shots, mid(t.beats[1]));
  expect(inFrame(c, [-3, heroSize(t.hero!).h / 2, -4])).toBe(true);
});

test('a story without a hero looks at what the set shows; a story with no cast at all still plans', () => {
  const t = story([['narrator', 3, null], ['narrator', 3, 'aerial']]);
  const shots = planCamera(t, info);
  for (const s of shots) expect(STORY[s.name]).toBeTruthy();
  const alone = story([['narrator', 3, null], ['narrator', 3, 'lowhero']], {}, []);
  expect(planActing(alone)).toEqual([]);
  expect(planCamera(alone, info).length).toBeGreaterThan(0);
});

test('character lines in a story keep the old shots (people stay between 0.5 and 1.3 m)', () => {
  const t = story([['ray', 2.5, 'close'], ['bot', 2.5, null], ['ray', 2, 'low']], {}, ['ray', 'bot']);
  for (const s of planCamera(t, info)) {
    expect(STORY[s.name]).toBeFalsy();
    for (let f = s.f0; f < s.f1; f++) {
      const c = camAt(planCamera(t, info), f);
      expect(c.pos[1]).toBeGreaterThanOrEqual(0.5);
      expect(c.pos[1]).toBeLessThanOrEqual(1.3);
    }
  }
});

test('aerial, top and the end of crane keep the people on stage and the props near the hero in the picture', () => {
  // review fix 2026-12-22: these shots framed the hero alone, so the bench and the person talked about fell out
  for (const cam of ['aerial', 'top', 'crane']) {
    const t = { ...story([['narrator', 4, cam]], { x: -4, z: -3.5 }), props: [{ name: 'bench', x: 1.2, y: 1.1 }] };
    const shot = planCamera(t, info)[0];
    const last = shot.keys!.at(-1)!;
    const k = camAt([shot], shot.f1 - 1);
    for (const p of [[-4, 2, -3.5], [-0.8, 1, 0], [1.2, 0.5, -1.1]]) expect(inFrame({ ...last, up: last.up }, p, 0.98), `${cam} ${p}`).toBe(true);
    expect(k.pos[1]).toBeGreaterThan(0.25);
  }
  // without near points the shot is the same as before (the hero alone)
  const s = { p: [0, 0, -4] as [number, number, number], h: 4, w: 2, heading: [1, 0] as [number, number], moves: 0, face: () => [0, 3, -4] as [number, number, number], low: () => [0, 0.5, -4] as [number, number, number] };
  expect(STORY.aerial.make({ ...s, near: [] }, 1, 0)).toEqual(STORY.aerial.make(s, 1, 0));
  expect(STORY.top.make({ ...s, near: [[40, 0, 40]] }, 1, 0)).toEqual(STORY.top.make(s, 1, 0)); // too far: left out
});
