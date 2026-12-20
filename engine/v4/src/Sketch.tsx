import { ThreeCanvas } from '@remotion/three';
import { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { poseAt } from './act/motion';
import { planActing } from './act/plan';
import { camAt, planCamera } from './cam/plan';
import { Captions } from './caps/Captions';
import { REST } from './char/paint';
import { Events } from './fx/Events';
import { LIGHT_PRESETS, MOOD_TO_PRESET } from './light/kit';
import { Props } from './props';
import { setFor } from './sets';
import { SET_INFO } from './sets/data';
import { Stage } from './Stage';
import type { Timeline } from './timeline';

export type SketchProps = { timeline: Timeline };

export const Sketch = ({ timeline: t }: SketchProps) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const tracks = useMemo(() => planActing(t), [t]);
  const shots = useMemo(() => (t.beats.length ? planCamera(t, SET_INFO[t.set]) : []), [t]);
  if (!shots.length) return <AbsoluteFill style={{ backgroundColor: '#808080' }} />;

  const set = setFor(t.set, t.mood);
  const draft = t.quality === 'draft';
  const cam = camAt(shots, f);
  // whoever the camera is closest to is metered, so they always read well
  const actors = t.cast
    .map((c, i) => {
      const { pose, face, dx } = poseAt(tracks[i], f, REST);
      return { id: c.id, spec: c.char, pose, face, x: c.x + dx, z: 0 };
    })
    .filter((a) => Math.abs(a.x) < 4)
    .sort((a, b) => Math.abs(a.x - cam.target[0]) - Math.abs(b.x - cam.target[0]));
  return (
    <AbsoluteFill style={{ backgroundColor: set.background }}>
      <ThreeCanvas width={width} height={height} dpr={1} gl={{ antialias: false, preserveDrawingBuffer: true }} shadows>
        <Stage
          cam={draft ? { ...cam, ap: 0 } : cam}
          preset={LIGHT_PRESETS[MOOD_TO_PRESET[t.mood] ?? 'lamp']}
          lights={set.lights}
          floors={draft ? [] : set.floors}
          probe={set.probe}
          setKey={t.set}
          background={set.background}
          actors={actors}
        >
          <set.Build />
          <Props list={t.props} />
          <Events timeline={t} frame={f} />
        </Stage>
      </ThreeCanvas>
      <Captions timeline={t} />
    </AbsoluteFill>
  );
};
