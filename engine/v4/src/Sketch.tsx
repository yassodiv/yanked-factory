import { ThreeCanvas } from '@remotion/three';
import { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { poseAt } from './act/motion';
import { OFF, planActing } from './act/plan';
import { camAt, planCamera } from './cam/plan';
import { Captions } from './caps/Captions';
import { REST } from './char/paint';
import { Events } from './fx/Events';
import { LIGHT_PRESETS } from './light/kit';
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
  // the light is measured on whoever the shot starts on, and stays that way until the cut
  const lead = camAt(shots, (shots.findLast((s) => f >= s.f0) ?? shots[0]).f0).target[0];
  const actors = t.cast
    .map((c, i) => {
      const { pose, face, dx } = poseAt(tracks[i], f, REST);
      return { id: c.id, spec: c.char, pose, face, x: c.x + dx, z: 0 };
    })
    .filter((a) => Math.abs(a.x) < OFF - 0.05);
  const metered = t.cast.reduce((a, b) => (Math.abs(b.x - lead) < Math.abs(a.x - lead) ? b : a));
  return (
    <AbsoluteFill style={{ backgroundColor: set.background }}>
      <ThreeCanvas width={width} height={height} dpr={1} gl={{ antialias: false, preserveDrawingBuffer: true }} shadows>
        <Stage
          cam={draft ? { ...cam, ap: 0 } : cam}
          preset={LIGHT_PRESETS[set.preset]}
          lights={set.lights}
          floors={draft ? [] : set.floors}
          probe={set.probe}
          setKey={t.set}
          background={set.background}
          actors={actors}
          meterAt={metered.x}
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
