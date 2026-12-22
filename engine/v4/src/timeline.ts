import type { CharSpec } from './char/spec';
import type { ThingSpec } from './thing/spec';
import type { Fps } from './time';

/** Written by engine/v4bridge.py (build_timeline): keep the two in step. */

/** t0 and t1 are seconds from the start of the line (Beat.s0). */
export type Word = { w: string; t0: number; t1: number; key: boolean };

/** Empty = at the person they talk to, now and then at the camera. */
export type Look = 'camera' | 'other' | 'away' | 'around';

/** t0, t1 and s0 (first sound) are seconds in the reel; env is the mouth opening 0-1, one value per frame at timeline.fps from s0. */
export type BeatV4 = {
  who: string;
  say: string;
  action: string;
  face: string | null;
  cam: string | null;
  fx: { do: string; what?: string; color?: string; stay?: boolean }[];
  card: string;
  /** The A or B choice: the card comes in with the line and stays to the end of the reel. */
  hold?: boolean;
  /** The face everyone else makes at this line. */
  react?: string | null;
  /** The speaker walks to this x (metres, 0 = middle) as the line starts. */
  move?: number | null;
  look?: Look | null;
  /** Stage directions for the others during this line. */
  also?: { who: string; action?: 'walk_out'; move?: number; look?: Look }[];
  t0: number;
  t1: number;
  s0: number;
  dur: number;
  words: Word[];
  env: number[];
};

/** char is a person's look, or a thing (kind 'thing', see src/thing/spec.ts). */
export type CastV4 = { id: string; name: string; color: string; x: number; char: CharSpec | ThingSpec };

export type Timeline = {
  version: 1;
  /** The job's frame rate (job.json "fps", 30 when missing); frames = ceil(seconds * fps). */
  fps: Fps;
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
  /** The thumbnail frame, at this timeline's fps. */
  still?: number;
};

export const EMPTY: Timeline = {
  version: 1, fps: 30, frames: 30, width: 1080, height: 1920, quality: 'final', set: 'living', mood: '',
  props: [], cast: [], beats: [], hookTitle: '', handle: '', draftLabel: '',
};
