import { type Mood, moodFor } from '../char/moods.ts';
import type { BeatV4, Timeline } from '../timeline.ts';

export const FPS = 30;
export const frame = (t: number) => Math.round(t * FPS);

export type Face = { f: number; mood: Mood; tilt: number };
export type Action = { f: number; name: string; wind: number; move: number; /** back to rest from here */ end: number; side: -1 | 1 };
export type ActTrack = {
  id: string;
  faces: Face[];
  actions: Action[];
  talk: { f0: number; f1: number; env: number[] }[];
  /** Frames in which the character crosses to or from its mark; dir = the side it is off screen on. */
  walks: { f0: number; f1: number; dir: -1 | 1; out: boolean }[];
};

const MIN_HOLD = 8;
const MAX_HOLD = 30;
const TILTS = [9, -8, 12, -10, 8, -13].map((d) => (d * Math.PI) / 180);
/** The face an action implies when the beat does not name one. */
const ACTION_FACE: Record<string, Mood> = {
  laugh: 'laugh', dance: 'happy', clap: 'happy', angry: 'angry', sad: 'sad', surprised: 'surprised', facepalm: 'tired',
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

const beatMood = (b: BeatV4): Mood => (b.face ? moodFor(b.face) : (ACTION_FACE[b.action] ?? 'neutral'));

/** Who makes which face, gesture and mouth movement, and when. One face per phrase, on its first word. */
export const planActing = (t: Timeline): ActTrack[] =>
  t.cast.map((c, ci) => {
    const robot = c.char.kind === 'robot';
    const k: ActTrack = { id: c.id, faces: [], actions: [], talk: [], walks: [] };
    let n = ci;
    const add = (f: number, mood: Mood) => {
      const last = k.faces.at(-1);
      if (last && f - last.f < MIN_HOLD) return false;
      k.faces.push({ f, mood, tilt: robot ? 0 : TILTS[n++ % TILTS.length] });
      return true;
    };
    const first = t.beats.find((b) => b.who === c.id);
    k.faces.push({ f: -MIN_HOLD, mood: first ? beatMood(first) : 'neutral', tilt: 0 });

    t.beats.forEach((b, i) => {
      const s0 = frame(b.s0);
      const end = frame(b.t1);
      if (b.who !== c.id) {
        // the listener reacts on the key word: as told, or with the face of their own next line
        const next = t.beats[i + 1]?.who === c.id ? beatMood(t.beats[i + 1]) : null;
        const mood = b.react ? moodFor(b.react) : next;
        const word = b.words.find((w) => w.key) ?? b.words.at(-1);
        if (mood && word && mood !== k.faces.at(-1)!.mood && end - frame(b.s0 + word.t0) > MIN_HOLD) add(s0 + frame(word.t0) + 2, mood);
        return;
      }
      const mood = beatMood(b);
      const starts = b.words.length ? phraseStarts(b.words).map((w) => s0 + frame(b.words[w].t0)) : [s0];
      // the line's own first face always wins over a reaction that came just before it
      while (k.faces.length > 1 && starts[0] - k.faces.at(-1)!.f < MIN_HOLD) k.faces.pop();
      const line = s0 + frame(b.dur);
      starts.forEach((f, j) => {
        if (!add(f, mood)) return;
        const until = starts[j + 1] ?? line;
        const parts = Math.ceil((until - f) / MAX_HOLD);
        for (let p = 1; p < parts; p++) add(f + Math.round(((until - f) * p) / parts), mood);
      });
      if (b.words.length) k.talk.push({ f0: s0, f1: s0 + b.env.length, env: b.env });

      const dir = c.x < 0 ? -1 : 1;
      if (b.action === 'walk_in') k.walks.push({ f0: frame(b.t0), f1: s0, dir, out: false });
      else if (b.action === 'walk_out') k.walks.push({ f0: s0 + frame(b.dur), f1: end, dir, out: true });
      if (b.action !== 'idle') {
        const other = t.cast.find((o) => o.id !== c.id);
        k.actions.push({ f: starts[0] + 12, name: b.action, wind: 8, move: 5, end, side: (other ? other.x > c.x : i % 2) ? 1 : -1 });
      }
    });
    return k;
  });
