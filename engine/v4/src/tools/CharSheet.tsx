import { useCallback } from 'react';
import { AbsoluteFill } from 'remotion';
import type { CastV4 } from '../timeline';
import { NEUTRAL } from '../char/faces';
import { CARD_H, CARD_SCALE, CARD_W, REST, paintChar } from '../char/paint';

export type CharSheetProps = { cast: CastV4[]; lines: string[] };

const Card = ({ who, line }: { who: CastV4; line: string }) => {
  const paint = useCallback((c: HTMLCanvasElement | null) => {
    const ctx = c?.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(CARD_SCALE, 0, 0, CARD_SCALE, 0, 0);
    ctx.clearRect(0, 0, CARD_W, CARD_H);
    paintChar(ctx, { ...who.char, line }, REST, NEUTRAL, { side: -1 }, who.id);
  }, [who, line]);
  return <canvas ref={paint} width={CARD_W * CARD_SCALE} height={CARD_H * CARD_SCALE} style={{ width: 620, marginInline: -105 }} />;
};

/** Every cast member at rest, once per candidate outline colour. */
export const CharSheet = ({ cast, lines }: CharSheetProps) => (
  <AbsoluteFill style={{ flexDirection: 'row', backgroundColor: '#cfd8e3' }}>
    {lines.map((line, i) => (
      <div key={line} style={{ flex: 1, textAlign: 'center' }}>
        <div style={{ font: '800 64px Arial', color: line, paddingTop: 40 }}>{i + 1}</div>
        <div style={{ font: '600 30px Arial', color: line }}>{line}</div>
        <div style={{ display: 'flex', justifyContent: 'center' }}>
          {cast.map((c) => <Card key={c.id} who={c} line={line} />)}
        </div>
      </div>
    ))}
  </AbsoluteFill>
);
