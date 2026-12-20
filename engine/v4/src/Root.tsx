import { Composition, Still } from 'remotion';
import { LINE_DEFAULT } from './char/spec';
import { Sketch, type SketchProps } from './Sketch';
import { EMPTY } from './timeline';
import { CharSheet } from './tools/CharSheet';
import { FaceSheet } from './tools/FaceSheet';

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
    <Still id="CharSheet" component={CharSheet} width={2700} height={1000} defaultProps={{ cast: [], lines: [LINE_DEFAULT] }} />
    <Still id="FaceSheet" component={FaceSheet} width={2400} height={1520} defaultProps={{ cast: [] }} />
  </>
);
