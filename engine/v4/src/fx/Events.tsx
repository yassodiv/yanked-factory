import { type Look, PROPS } from '../props';
import type { Timeline } from '../timeline';
import { fxAt, type FxKind } from './timing';

/** What a job can say about an event; timeline.ts types only a part of it. */
type Fx = Look & { do: string; what?: string; x?: number; y?: number; rot?: number; scale?: number; stay?: boolean };

const reported = new Set<string>();
const unknown = (e: Fx) => {
  const line = `FX_UNKNOWN ${e.do} ${e.what ?? ''}`.trim();
  if (!reported.has(line)) console.log(line);
  reported.add(line);
  return null;
};

/** The story events at frame f: props that pop up or fall in on a line. */
export const Events = ({ timeline: t, frame: f }: { timeline: Timeline; frame: number }) => (
  <>
    {t.beats.flatMap((b, i) => (b.fx as Fx[]).map((e, k) => {
      const One = PROPS[e.what ?? ''];
      if (!One || (e.do !== 'appear' && e.do !== 'drop')) return unknown(e);
      const s = fxAt(e.do as FxKind, f, Math.round(b.s0 * t.fps), Math.round(b.t1 * t.fps), !!e.stay, t.fps);
      if (!s) return null;
      const size = e.scale ?? 1;
      return (
        <group key={`${i}-${k}`} position={[e.x ?? 0, s.y, -(e.y ?? 1.8)]} rotation={[0, ((e.rot ?? 0) * Math.PI) / 180, 0]} scale={[s.sx * size, s.sy * size, s.sx * size]}>
          <One color={e.color} text={e.text} n={e.n} />
        </group>
      );
    }))}
  </>
);
