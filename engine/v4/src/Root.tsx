import { Composition } from 'remotion';
import { Sketch, type SketchProps } from './Sketch';
import { EMPTY } from './timeline';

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
    defaultProps={{ timeline: EMPTY }}
    calculateMetadata={sketchMetadata}
  />
);
