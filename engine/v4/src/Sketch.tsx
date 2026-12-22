import { ThreeCanvas } from '@remotion/three';
import { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { poseAt, travelAt } from './act/motion';
import { offFor, planActing } from './act/plan';
import { camAt, planCamera } from './cam/plan';
import { Captions } from './caps/Captions';
import type { ActorProps } from './char/Actor';
import { REST } from './char/paint';
import { Events } from './fx/Events';
import { LIGHT_PRESETS } from './light/kit';
import { Props } from './props';
import { setFor } from './sets';
import { SET_INFO } from './sets/data';
import { Stage } from './Stage';
import { heroAt, heroFacing, heroKeys, heroScale } from './story/hero';
import type { Timeline } from './timeline';
import { isThing } from './thing/spec';

export type SketchProps = { timeline: Timeline };

export const Sketch = ({ timeline: t }: SketchProps) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const tracks = useMemo(() => planActing(t), [t]);
  const shots = useMemo(() => (t.beats.length ? planCamera(t, SET_INFO[t.set]) : []), [t]);
  const heroK = useMemo(() => (t.hero ? heroScale(t.hero) : 1), [t]);
  // the field keeps the hero's ground free of trees, and puts the sun's shadows round the middle of its path
  const ground = useMemo(() => {
    if (!t.hero) return {};
    const pts = heroKeys(t.hero).map((k): [number, number] => [k.x, k.z]);
    const xs = pts.map((p) => p[0]);
    const zs = pts.map((p) => p[1]);
    return { focus: [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...zs) + Math.max(...zs)) / 2] as [number, number], clear: pts };
  }, [t]);
  if (!shots.length) return <AbsoluteFill style={{ backgroundColor: '#808080' }} />;

  const set = setFor(t.set, t.mood);
  const draft = t.quality === 'draft';
  const cam = camAt(shots, f);
  // the light is measured on whoever the shot starts on, and stays that way until the cut
  const lead = camAt(shots, (shots.findLast((s) => f >= s.f0) ?? shots[0]).f0).target[0];
  const actors: ActorProps[] = t.cast
    .map((c, i): ActorProps | null => {
      const { pose, face, dx } = poseAt(tracks[i], f, REST);
      if (Math.abs(c.x + dx) >= offFor(c) - 0.05) return null; // waiting outside the picture (a thing: its whole card)
      if (!isThing(c.char)) return { id: c.id, spec: c.char, pose, face, x: c.x + dx, z: 0 };
      // a side-view thing points where it looks; looking at the camera, toward the middle of the stage
      const facing = (pose.turn < 0 || (pose.turn === 0 && c.x + dx > 0) ? -1 : 1) as -1 | 1;
      const thing = { t: f / (t.fps ?? 30), travel_m: travelAt(tracks[i], f), gait: pose.gait, open: face.open, mood: face.mood, blink: face.blink, turn: pose.turn, facing };
      return { id: c.id, spec: c.char, pose, face, x: c.x + dx, z: 0, thing };
    })
    .filter((a): a is ActorProps => a !== null);
  if (t.hero) {
    // the hero: a thing drawn big, walking or rolling along its path; side-view, it points the way it goes on screen
    const st = heroAt(t.hero, f / (t.fps ?? 30));
    const u = (f * 30) / (t.fps ?? 30);
    const blink = (Math.floor(u) + 41) % 97 < 4 ? 1 : 0;
    const thing = { t: f / (t.fps ?? 30), travel_m: st.travel / heroK, gait: st.gait, open: 0, mood: 'neutral' as const, blink, turn: 0, facing: heroFacing(st, cam.pos) };
    actors.push({ id: t.hero.id, spec: t.hero.char, pose: REST, face: { mood: 'neutral', open: 0, blink }, x: st.x, z: st.z, thing, scale: heroK });
  }
  const metered = t.cast.length ? t.cast.reduce((a, b) => (Math.abs(b.x - lead) < Math.abs(a.x - lead) ? b : a)) : { x: actors[0]?.x ?? 0 };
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
          <set.Build {...ground} />
          <Props list={t.props} />
          <Events timeline={t} frame={f} />
        </Stage>
      </ThreeCanvas>
      <Captions timeline={t} />
    </AbsoluteFill>
  );
};
