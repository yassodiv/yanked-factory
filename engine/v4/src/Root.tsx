import { Composition, Still } from 'remotion';
import { LINE_DEFAULT } from './char/spec';
import { Sketch, type SketchProps } from './Sketch';
import { EMPTY } from './timeline';
import { CardTest } from './tools/CardTest';
import { CharSheet, charSheetSize } from './tools/CharSheet';
import { FaceSheet } from './tools/FaceSheet';
import { SET_TEST_DEFAULTS, SetTest } from './tools/SetTest';
import { ThingSheet, thingSheetSize } from './tools/ThingSheet';

export const sketchMetadata = ({ props }: { props: SketchProps }) => ({
  durationInFrames: props.timeline.frames,
  fps: props.timeline.fps ?? 30,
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
    <Still id="CharSheet" component={CharSheet} width={2700} height={1000} defaultProps={{ cast: [], lines: [LINE_DEFAULT] }} calculateMetadata={charSheetSize} />
    <Still id="FaceSheet" component={FaceSheet} width={2400} height={1520} defaultProps={{ cast: [] }} />
    <Still id="CardTest" component={CardTest} width={1080} height={1920} defaultProps={{ cast: [], side: 'left' }} />
    <Still id="ThingSheet" component={ThingSheet} width={2400} height={1600} defaultProps={{ cast: [] }} calculateMetadata={thingSheetSize} />
    <Still id="SetTest" component={SetTest} width={1080} height={1920} defaultProps={SET_TEST_DEFAULTS} />
  </>
);
