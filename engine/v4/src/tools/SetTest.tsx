import { ThreeCanvas } from '@remotion/three';
import { AbsoluteFill } from 'remotion';
import { type FaceState, NEUTRAL } from '../char/faces';
import { type Pose, REST } from '../char/paint';
import { Events } from '../fx/Events';
import { LIGHT_PRESETS, MOOD_TO_PRESET } from '../light/kit';
import { Props } from '../props';
import { setFor } from '../sets';
import { type CamState, Stage } from '../Stage';
import { EMPTY, type Timeline } from '../timeline';

export const SHOTS: Record<string, CamState> = {
  wide: { pos: [0.4, 1.25, 4.3], target: [0, 1.0, 0], fovV: 68, focus: 4.3, ap: 7 },
  medium: { pos: [-0.3, 1.15, 2.2], target: [-0.5, 1.15, 0], fovV: 66, focus: 2.3, ap: 10 },
  low: { pos: [-1.5, 0.5, 2.0], target: [-0.3, 1.2, 0], fovV: 70, focus: 2.2, ap: 10 },
  close: { pos: [0.4, 0.95, 1.35], target: [0.75, 0.95, 0], fovV: 64, focus: 1.35, ap: 14 },
  // not in the pictures of a set: the empty set as a sweep sees it
  sweep: { pos: [0.2, 1.25, -0.3], target: [0, 1, -3.4], fovV: 68, focus: 3.2, ap: 6 },
};

type Who = { pose?: Pose; face?: FaceState };

/** The sketch's set with its cast standing at their marks, and its story events as they are at `frame`. */
export const SetTest = ({ timeline: t, shot, who = {}, frame = 0 }: { timeline: Timeline; shot: string; who?: Record<string, Who>; frame?: number }) => {
  const set = setFor(t.set, t.mood);
  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920} dpr={1} gl={{ antialias: false, preserveDrawingBuffer: true }} shadows>
        <Stage
          cam={SHOTS[shot]}
          preset={LIGHT_PRESETS[MOOD_TO_PRESET[t.mood] ?? 'lamp']}
          lights={set.lights}
          floors={set.floors}
          probe={set.probe}
          setKey={t.set}
          background={set.background}
          actors={t.cast.map((c) => ({ id: c.id, spec: c.char, pose: who[c.id]?.pose ?? REST, face: who[c.id]?.face ?? NEUTRAL, x: c.x, z: 0 }))}
        >
          <set.Build />
          <Props list={t.props} />
          <Events timeline={t} frame={frame} />
        </Stage>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

export const SET_TEST_DEFAULTS = { timeline: { ...EMPTY, set: 'office' }, shot: 'wide' };
