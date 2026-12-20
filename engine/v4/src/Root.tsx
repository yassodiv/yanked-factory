import { Composition, Still } from 'remotion';
import { Sketch, type SketchProps } from './Sketch';
import { EMPTY } from './timeline';
import { CharSheet } from './tools/CharSheet';

export const sketchMetadata = ({ props }: { props: SketchProps }) => ({
  durationInFrames: props.timeline.frames,
});

export const Root = () => (
  <>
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
    <Still id="CharSheet" component={CharSheet} width={2700} height={1000} defaultProps={{ cast: [], lines: ['#1b2440'] }} />
  </>
);
