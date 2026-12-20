import type { CharSpec } from './char/spec';

/** Written by engine/v4bridge.py (build_timeline): keep the two in step. */

/** t0 and t1 are seconds from the start of the line (Beat.s0). */
export type Word = { w: string; t0: number; t1: number; key: boolean };

/** t0, t1 and s0 (first sound) are seconds in the reel; env is the mouth opening 0-1, one value per frame from s0. */
export type BeatV4 = {
  who: string;
  say: string;
  action: string;
  face: string | null;
  cam: string | null;
  fx: { do: string; what?: string; color?: string; stay?: boolean }[];
  card: string;
  /** The face everyone else makes at this line. */
  react?: string | null;
  t0: number;
  t1: number;
  s0: number;
  dur: number;
  words: Word[];
  env: number[];
};

export type CastV4 = { id: string; name: string; color: string; x: number; char: CharSpec };

export type Timeline = {
  version: 1;
  fps: 30;
  frames: number;
  width: 1080;
  height: 1920;
  quality: 'draft' | 'final';
  set: string;
  mood: string;
  props: { name: string; x?: number; y?: number; rot?: number; scale?: number; color?: string }[];
  cast: CastV4[];
  beats: BeatV4[];
  hookTitle: string;
  handle: string;
  draftLabel: string;
  still?: number;
};

export const EMPTY: Timeline = {
  version: 1, fps: 30, frames: 30, width: 1080, height: 1920, quality: 'final', set: 'living', mood: '',
  props: [], cast: [], beats: [], hookTitle: '', handle: '', draftLabel: '',
};
