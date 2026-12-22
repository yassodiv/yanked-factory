import { walkAt } from './motion.ts';
import { type Mood, moodFor } from '../char/moods.ts';
import type { BeatV4, Look, Timeline } from '../timeline.ts';
import { at30, sec } from '../time.ts';
import { abilities, isThing, normThing, thingCard } from '../thing/spec.ts';

export type Face = { f: number; mood: Mood; tilt: number };
export type Action = { f: number; name: string; wind: number; move: number; /** back to rest from here */ end: number; side: -1 | 1 };
export type ActTrack = {
  id: string;
  /** The timeline's frame rate: every f here is a frame at this rate. */
  fps: number;
  faces: Face[];
  actions: Action[];
  talk: { f0: number; f1: number; env: number[] }[];
  /** Where the character looks from a frame on: -1 left, 0 the camera, 1 right. */
  looks: { f: number; turn: number }[];
  /** Walks between two places, in metres from the mark. */
  moves: { f0: number; f1: number; from: number; to: number }[];
};

// Timings are tuned as frames at 30 fps (8 = 0.27 s) and turned into frames at the timeline's rate by at30.
const MIN_HOLD = 8;
const MAX_HOLD = 30;
const TILTS = [9, -8, 12, -10, 8, -13].map((d) => (d * Math.PI) / 180);
/** The face an action implies when the beat does not name one. */
export const ACTION_FACE: Record<string, Mood> = {
  laugh: 'laugh', dance: 'happy', groove: 'happy', clap: 'happy', angry: 'angry', sad: 'sad', surprised: 'surprised', facepalm: 'tired',
  think: 'confused', shrug: 'smug', cross_arms: 'bored', jump: 'happy',
};

/** Indexes of the words that start a phrase: after punctuation, or after 6 words. */
export const phraseStarts = (words: { w: string }[]): number[] => {
  const out: number[] = [];
  let n = 0;
  words.forEach((_, i) => {
    if (i === 0 || n >= 6 || /[,.!?;—]$/.test(words[i - 1].w)) {
      out.push(i);
      n = 0;
    }
    n++;
  });
  return out;
};

/** Real dancing (action "groove", also as a direction for the others): two moves that swap on the beat, bending at the knees. */
const GROOVE = 11; // frames at 30 fps between two moves (about 160 beats a minute)
const groove = (k: ActTrack, f0: number, end: number, step: number, move: number) => {
  for (let f = f0, n = 0; f < end - move; f += step, n++) {
    k.actions.push({ f, name: n % 2 ? 'groove_b' : 'groove_a', wind: 1, move: step - 2, end: Math.min(end, f + step), side: n % 4 < 2 ? 1 : -1 });
  }
};

const beatMood = (b: BeatV4): Mood => (b.face ? moodFor(b.face) : (ACTION_FACE[b.action] ?? 'neutral'));

/** Where people wait outside the picture, metres from the middle of the set. */
export const OFF = 3.4;
const offCache = new WeakMap<object, number>();
/** Where this one waits outside the picture: OFF for a person; a thing also needs half its card more, so its far edge
 * (not its middle) is out of the picture when it comes in or leaves (review fix 2026-12-22: a 2.4 m car popped in
 * with 0.4 m already in view). People are unchanged, so old reels are too. */
export const offFor = (c: { char: unknown }) => {
  if (!isThing(c.char)) return OFF;
  const o = c.char as object;
  let v = offCache.get(o);
  if (v === undefined) {
    v = OFF + thingCard(normThing(c.char).spec).w / (2 * 220);
    offCache.set(o, v);
  }
  return v;
};
/** Frames someone gets to come back in when they speak after leaving. */
const RETURN = 26;
const SPEED = 1.5; // metres in 1/30 s: divided by the fps it is metres a frame
const TO_OTHER = 0.65;
const TO_CAMERA = 0.15;
/** Later phrases of a line get their own gesture, so a long line is not one frozen pose. */
const MORE: Record<string, string[]> = { angry: ['jab', 'angry'], default: ['open', 'talk2', 'talk'] };

/** Who makes which face, gesture, step, turn and mouth movement, and when. One face per phrase, on its first word. */
export const planActing = (t: Timeline): ActTrack[] => {
  const fps = t.fps ?? 30;
  const frame = (s: number) => sec(s, fps);
  const fr = (n: number) => at30(n, fps);
  const minHold = fr(MIN_HOLD);
  const maxHold = fr(MAX_HOLD);
  const speed = SPEED / fps;
  /** Who acts a line: the speaker; on a narrator line the cast member it shows (no mouth), or nobody (''). */
  const actor = (b: BeatV4) => (b.narr ? (b.show ?? '') : b.who);
  const people = t.cast.map((c, ci) => {
    const first = t.beats.find((b) => actor(b) === c.id);
    const enters = first?.action === 'walk_in';
    const dir = c.x < 0 ? -1 : 1;
    const off = dir * offFor(c) - c.x;
    const k: ActTrack = {
      id: c.id, fps, actions: [], talk: [], moves: [], looks: [{ f: -minHold, turn: 0 }],
      faces: [{ f: -minHold, mood: first ? beatMood(first) : 'neutral', tilt: 0 }],
    };
    if (enters) k.moves.push({ f0: -2, f1: -1, from: off, to: off });
    return { c, k, off, can: abilities(c.char), n: ci, at: enters ? off : 0, on: !enters };
  });
  type Person = (typeof people)[number];

  const addFace = (p: Person, f: number, mood: Mood) => {
    if (f - p.k.faces.at(-1)!.f < minHold) return false;
    p.k.faces.push({ f, mood, tilt: p.can.canTilt ? TILTS[p.n++ % TILTS.length] : 0 });
    return true;
  };
  const look = (p: Person, f: number, turn: number) => {
    const l = p.k.looks;
    while (l.length > 1 && l.at(-1)!.f >= f) l.pop();
    if (l.at(-1)!.turn !== turn) l.push({ f, turn });
  };
  // who each person has to do with in the current beat: listeners the speaker, the speaker whoever they answer
  let facing = new Map<Person, string[]>();
  /** +1 when the one they look at stands to the right */
  const toward = (p: Person) => {
    const others = people.filter((x) => x !== p && x.on);
    const o = (facing.get(p) ?? []).map((id) => others.find((x) => x.c.id === id)).find(Boolean) ?? others[0];
    return o ? (o.c.x + o.at > p.c.x + p.at ? 1 : -1) : 0;
  };
  /** Walks to an offset from the mark, facing the way it goes; returns the frame it arrives. */
  const walk = (p: Person, f0: number, to: number, arrive?: number) => {
    while (p.k.moves.length && p.k.moves.at(-1)!.f0 >= f0) p.k.moves.pop(); // plans this one overtakes
    const from = walkAt(p.k, f0).dx; // the walk before this one may still be going on
    p.at = to;
    if (Math.abs(to - from) < 0.02) return f0;
    const f1 = arrive ?? f0 + Math.max(fr(10), Math.round(Math.abs(to - from) / speed));
    p.k.moves.push({ f0, f1, from, to });
    look(p, f0, to > from ? 1 : -1);
    return f1;
  };
  /** Leaves by the nearer side of the picture: places are spread by who is on stage, so the mark's side can be the far one. */
  const exit = (p: Person) => (p.c.x + p.at < 0 ? -1 : 1) * offFor(p.c) - p.c.x;
  const glance = (p: Person, f: number, how: Look | null | undefined, turn: number) => {
    const d = toward(p) || 1;
    if (how === 'around') [-0.9, 0.9, -0.6, 0].forEach((v, i) => look(p, f + i * fr(16), v));
    else look(p, f, how === 'camera' ? 0 : how === 'away' ? -d * 0.7 : toward(p) * turn);
  };

  t.beats.forEach((b, i) => {
    const s0 = frame(b.s0);
    const end = frame(b.t1);
    const line = s0 + frame(b.dur);
    const who = actor(b);
    const p = people.find((x) => x.c.id === who);
    const near = [...t.beats.slice(0, i).reverse().slice(0, 3), ...t.beats.slice(i + 1, i + 3)].map(actor).filter(Boolean);
    facing = new Map(people.map((x) => [x, x === p ? near : p ? [who] : []]));
    let ready = s0;
    if (!p) {
      // a narrator line over the hero or the world: nobody acts; the others may still be told to move
    } else if (b.action === 'walk_in' || !p.on) {
      // someone who left and speaks again without a walk_in hurries back before the line
      const f0 = b.action === 'walk_in' && s0 - frame(b.t0) > fr(10) ? frame(b.t0) : Math.max(0, s0 - fr(RETURN));
      p.on = true;
      ready = walk(p, f0, b.move == null ? 0 : b.move - p.c.x, Math.max(f0 + 1, s0));
    } else if (b.move != null) ready = walk(p, s0, b.move - p.c.x);

    // the others
    for (const q of people) {
      if (q === p) continue;
      const told = b.also?.find((a) => a.who === q.c.id);
      let from = s0 + fr(5);
      if (told?.action === 'walk_out') {
        if (q.on) walk(q, s0 + fr(4), exit(q));
        q.on = false;
        continue;
      }
      if (told?.move != null) {
        q.on = true;
        from = walk(q, b.action === 'walk_in' ? frame(b.t0) : s0, told.move - q.c.x);
      }
      if (q.on) glance(q, from, told?.look, 0.75);
      if (q.on && told?.action === 'groove' && q.can.gestures) groove(q.k, s0 + fr(q.n % 4), end, fr(GROOVE), fr(5));
      // a listener reacts on the key word: as told, or with the face of their own next line
      const next = t.beats[i + 1]?.who === q.c.id ? beatMood(t.beats[i + 1]) : null;
      const mood = b.react ? moodFor(b.react) : next;
      const word = b.words.find((w) => w.key) ?? b.words.at(-1);
      if (mood && word && mood !== q.k.faces.at(-1)!.mood && end - frame(b.s0 + word.t0) > minHold) addFace(q, s0 + frame(word.t0) + fr(2), mood);
    }

    if (!p) return;
    // the speaker (on a narrator line: the one it shows, acting without a mouth)
    const { k } = p;
    const mood = beatMood(b);
    const starts = b.words.length ? phraseStarts(b.words).map((w) => s0 + frame(b.words[w].t0)) : [s0];
    // the line's own first face always wins over a reaction that came just before it
    while (k.faces.length > 1 && starts[0] - k.faces.at(-1)!.f < minHold) k.faces.pop();
    starts.forEach((f, j) => {
      if (!addFace(p, f, mood)) return;
      const until = starts[j + 1] ?? line;
      const parts = Math.ceil((until - f) / maxHold);
      for (let q = 1; q < parts; q++) addFace(p, f + Math.round(((until - f) * q) / parts), mood);
    });
    glance(p, ready, b.look, TO_OTHER);
    if (!b.look) {
      starts.forEach((f, j) => {
        if (j && f > ready + fr(8)) look(p, f, toward(p) * (j % 2 ? TO_CAMERA : TO_OTHER));
      });
      if (line > ready + fr(8)) look(p, line, toward(p) * TO_OTHER);
    }
    if (b.words.length && !b.narr) k.talk.push({ f0: s0, f1: s0 + b.env.length, env: b.env });
    if (b.action === 'walk_out') {
      walk(p, line, exit(p));
      p.on = false;
    }

    if (b.action === 'idle' || !p.can.hasArms) return; // things walk, roll and talk, but make no gestures
    if (b.action === 'groove' && p.can.gestures) return groove(k, s0, end, fr(GROOVE), fr(5));
    const side = (toward(p) || (i % 2 ? 1 : -1)) as -1 | 1;
    const more = MORE[b.action] ?? MORE.default;
    const add = (f: number, name: string) => k.actions.push({ f, name, wind: fr(8), move: fr(5), end, side });
    add(starts[0] + fr(12), b.action);
    if (!p.can.gestures) return;
    starts.slice(1).forEach((f) => {
      const last = k.actions.at(-1)!;
      if (f + fr(4) - last.f < fr(24) || line - f < fr(18)) return;
      last.end = f + fr(4);
      add(f + fr(4), more[(k.actions.length - 1) % more.length]);
    });
  });
  return people.map((p) => p.k);
};
