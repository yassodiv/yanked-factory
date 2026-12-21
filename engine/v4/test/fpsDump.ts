// Everything the planners and the per-frame motion give for a timeline, as one JSON string: the fps test hashes it
// to prove a 30 fps reel still gets exactly the frames it got before the frame-rate choice.
import { poseAt } from '../src/act/motion';
import { planActing } from '../src/act/plan';
import { camAt, planCamera } from '../src/cam/plan';
import { REST } from '../src/char/paint';
import { type FxKind, fxAt } from '../src/fx/timing';
import { SET_INFO } from '../src/sets/data';
import type { Timeline } from '../src/timeline';

/** fps rides on the plans now; leave it out so the dump matches the one made before it existed. */
const skip = (k: string, v: unknown) => (k === 'fps' ? undefined : v);

export const dump = (t: Timeline): string => {
  const fps = t.fps ?? 30;
  const tracks = planActing(t);
  const shots = planCamera(t, SET_INFO[t.set]);
  const frames = [];
  for (let f = 0; f < t.frames; f++) frames.push({ cam: camAt(shots, f), people: tracks.map((k) => poseAt(k, f, REST)) });
  const fx = t.beats.flatMap((b) => b.fx.filter((e) => e.do === 'appear' || e.do === 'drop').map((e) => {
    const f0 = Math.round(b.s0 * fps);
    const f1 = Math.round(b.t1 * fps);
    const out = [];
    for (let f = f0 - 1; f < f1 + fps; f++) out.push(fxAt(e.do as FxKind, f, f0, f1, !!e.stay, fps));
    return out;
  }));
  return JSON.stringify({ tracks, shots, frames, fx }, skip);
};
