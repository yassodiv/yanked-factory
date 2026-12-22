import { useCallback } from 'react';
import { AbsoluteFill } from 'remotion';
import type { CastV4 } from '../timeline';
import { NEUTRAL } from '../char/faces';
import { CARD_H, CARD_SCALE, CARD_W, FOOT_Y, REST, paintChar } from '../char/paint';
import { THING_REST, paintThing, thingOf } from '../thing/paint';
import { isThing, thingCard } from '../thing/spec';

export type CharSheetProps = { cast: CastV4[]; lines: string[] };

/** Each row shows everybody turned this much. */
const TURNS = [0, 0.65];
const CELL = 410;
const ROW = 797;
const HEADER = 150;

export const charSheetSize = ({ props }: { props: CharSheetProps }) => ({
  width: Math.max(1, props.cast.length * props.lines.length) * CELL,
  height: HEADER + TURNS.length * ROW,
});

const Card = ({ who, line, turn }: { who: CastV4; line: string; turn: number }) => {
  const paint = useCallback((c: HTMLCanvasElement | null) => {
    const ctx = c?.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(CARD_SCALE, 0, 0, CARD_SCALE, 0, 0);
    ctx.clearRect(0, 0, CARD_W, CARD_H);
    if (isThing(who.char)) {
      // a thing on a character card: scaled down to fit when it is bigger
      const card = thingCard(thingOf(who.char).spec);
      const k = Math.min(1, CARD_W / card.w, CARD_H / card.h);
      ctx.translate(CARD_W / 2 - (card.w * k) / 2, FOOT_Y - card.foot * k);
      ctx.scale(k, k);
      paintThing(ctx, who.char, { ...THING_REST, turn, facing: turn < 0 ? -1 : 1 }, { side: -1 }, who.id);
    } else paintChar(ctx, { ...who.char, line }, { ...REST, turn }, NEUTRAL, { side: -1 }, who.id);
  }, [who, line, turn]);
  return <canvas ref={paint} width={CARD_W * CARD_SCALE} height={CARD_H * CARD_SCALE} style={{ width: 620, marginInline: -105 }} />;
};

/** Every cast member at rest, to the camera and turned, once per candidate outline colour. */
export const CharSheet = ({ cast, lines }: CharSheetProps) => (
  <AbsoluteFill style={{ flexDirection: 'row', backgroundColor: '#cfd8e3' }}>
    {lines.map((line) => (
      <div key={line} style={{ width: cast.length * CELL, textAlign: 'center' }}>
        <div style={{ height: HEADER, boxSizing: 'border-box', paddingTop: 24, color: line }}>
          <div style={{ font: '600 30px Arial' }}>{line}</div>
          <div style={{ display: 'flex', font: '800 48px Arial', paddingTop: 12 }}>
            {cast.map((c) => <div key={c.id} style={{ width: CELL }}>{c.name}</div>)}
          </div>
        </div>
        {TURNS.map((turn) => (
          <div key={turn} style={{ display: 'flex', height: ROW }}>
            {cast.map((c) => <Card key={c.id} who={c} line={line} turn={turn} />)}
          </div>
        ))}
      </div>
    ))}
  </AbsoluteFill>
);
