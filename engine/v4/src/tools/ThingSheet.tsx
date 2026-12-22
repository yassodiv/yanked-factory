import { useCallback } from 'react';
import { AbsoluteFill } from 'remotion';
import type { Mood } from '../char/moods';
import { CARD_H, CARD_W, FOOT_Y, REST, paintChar } from '../char/paint';
import { THING_REST, type ThingAnim, paintThing, thingOf } from '../thing/paint';
import { isThing, thingCard } from '../thing/spec';
import type { CastV4 } from '../timeline';

export type ThingSheetProps = { cast: CastV4[] };

/** The rows: at rest, mid-walk or roll, talking, and going the other way. */
const ROWS: { name: string; a: Partial<ThingAnim> }[] = [
  { name: 'rest', a: {} },
  { name: 'moving', a: { t: 0.4, travel_m: 0.2, gait: 1 } },
  { name: 'talking', a: { t: 0.8, open: 0.8, mood: 'happy' as Mood } },
  { name: 'going left', a: { t: 1.3, travel_m: 0.85, gait: 0.7, mood: 'angry' as Mood, facing: -1, turn: -0.7 } },
];
const HEADER = 90;
const LABEL = 200;

const sizeOf = (c: CastV4) => (isThing(c.char) ? thingCard(thingOf(c.char).spec) : { w: CARD_W, h: CARD_H, foot: FOOT_Y });
/** Every card at one scale (220 card pixels a metre), feet on one line, so sizes compare. */
const cells = (cast: CastV4[]) => {
  const below = Math.max(...cast.map((c) => sizeOf(c).h - sizeOf(c).foot), 30);
  const above = Math.max(...cast.map((c) => sizeOf(c).foot), 300);
  return { above, below, h: above + below };
};

export const thingSheetSize = ({ props }: { props: ThingSheetProps }) => ({
  width: LABEL + props.cast.reduce((s, c) => s + sizeOf(c).w, 0),
  height: HEADER + ROWS.length * cells(props.cast).h,
});

const Cell = ({ who, row, above, h }: { who: CastV4; row: (typeof ROWS)[number]; above: number; h: number }) => {
  const size = sizeOf(who);
  const paint = useCallback((el: HTMLCanvasElement | null) => {
    const ctx = el?.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(1, 0, 0, 1, 0, above - size.foot);
    const a = { ...THING_REST, ...row.a };
    if (isThing(who.char)) paintThing(ctx, who.char, a, { side: -1 }, who.id);
    else {
      const walk = a.gait ? { gait: a.gait, stride: 0.25 } : {};
      paintChar(ctx, who.char, { ...REST, ...walk, turn: a.turn }, { mood: a.mood, open: a.open, blink: 0 }, { side: -1 }, who.id);
    }
  }, [who, row, above, size.foot]);
  return <canvas ref={paint} width={size.w} height={h} style={{ display: 'block' }} />;
};

/** Things next to a character, painted the way a render paints them: same ink, same shade, same scale. */
export const ThingSheet = ({ cast }: ThingSheetProps) => {
  const { above, h } = cells(cast);
  return (
    <AbsoluteFill style={{ backgroundColor: '#cfd8e3', font: '700 34px Arial', color: '#1b2a52' }}>
      <div style={{ display: 'flex', height: HEADER, alignItems: 'center' }}>
        <div style={{ width: LABEL }} />
        {cast.map((c) => <div key={c.id} style={{ width: sizeOf(c).w, textAlign: 'center' }}>{c.name}</div>)}
      </div>
      {ROWS.map((row) => (
        <div key={row.name} style={{ display: 'flex', height: h, borderTop: '2px solid #aab6c6' }}>
          <div style={{ width: LABEL, paddingTop: 20, paddingLeft: 16, font: '600 28px Arial' }}>{row.name}</div>
          {cast.map((c) => <Cell key={c.id} who={c} row={row} above={above} h={h} />)}
        </div>
      ))}
    </AbsoluteFill>
  );
};
