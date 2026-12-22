import { useCallback } from 'react';
import { AbsoluteFill } from 'remotion';
import { type FaceState, MOODS } from '../char/faces';
import { REST, paintChar } from '../char/paint';
import type { CastV4 } from '../timeline';
import { isThing } from '../thing/spec';

const W = 300;
const H = 270;

const Head = ({ who, face }: { who: CastV4; face: FaceState }) => {
  const paint = useCallback((c: HTMLCanvasElement | null) => {
    const ctx = c?.getContext('2d');
    if (!ctx || isThing(who.char)) return;
    // the head only: move the card so the head fills the cell
    ctx.setTransform(1.25, 0, 0, 1.25, W / 2 - 224 * 1.25, 150 - (548 - (who.char.height ?? 1) * 302) * 1.25);
    paintChar(ctx, who.char, REST, face, { side: -1 }, who.id);
  }, [who, face]);
  return <canvas ref={paint} width={W} height={H} />;
};

/** Every mood of the first cast member: mouth at rest, then talking. */
export const FaceSheet = ({ cast }: { cast: CastV4[] }) => (
  <AbsoluteFill style={{ backgroundColor: '#cfd8e3', flexDirection: 'row', flexWrap: 'wrap', alignContent: 'flex-start' }}>
    {MOODS.map((mood) => (
      <div key={mood} style={{ width: 600 }}>
        <div style={{ font: '700 26px Arial', textAlign: 'center', color: '#1b2a52' }}>{mood}</div>
        {cast.slice(0, 1).map((c) => (
          <div key={c.id} style={{ display: 'flex' }}>
            <Head who={c} face={{ mood, open: 0, blink: 0 }} />
            <Head who={c} face={{ mood, open: 0.85, blink: 0 }} />
          </div>
        ))}
      </div>
    ))}
  </AbsoluteFill>
);
