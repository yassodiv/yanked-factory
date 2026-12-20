import { Composition } from 'remotion';
import { Sketch, type SketchProps } from './Sketch';

export const sketchMetadata = ({ props }: { props: SketchProps }) => ({
  durationInFrames: props.timeline.frames,
});

export const Root = () => (
  <Composition
    id="Sketch"
    component={Sketch}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={30}
    defaultProps={{ timeline: { frames: 30 } }}
    calculateMetadata={sketchMetadata}
  />
);
