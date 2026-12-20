import { type CSSProperties, useMemo } from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';
import type { Timeline } from '../timeline';
import { bright, wordGroups, wrapTitle } from './groups';

const FONT = '"Arial Black", Arial, sans-serif';
const DARK = '#141414';
const CLAMP = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const HOOK_END = 2.2;

const inkText = (size: number, stroke: number): CSSProperties => ({
  fontFamily: FONT, fontWeight: 900, fontSize: size, lineHeight: 1.08, color: '#ffffff',
  WebkitTextStroke: `${stroke}px ${DARK}`, paintOrder: 'stroke fill', filter: 'drop-shadow(0 5px 3px rgba(0,0,0,0.45))',
});

/** Word-by-word captions: the word being said is yellow and pops, the key word has the speaker's colour. */
const Words = ({ t, now }: { t: Timeline; now: number }) => {
  const groups = useMemo(() => t.beats.flatMap((b) => wordGroups(b.words).map((g) => ({ b, g, from: b.s0 + g[0].t0 }))), [t]);
  const i = groups.findLastIndex((x) => now >= x.from);
  if (i < 0) return null;
  const { b, g } = groups[i];
  if (now > b.s0 + g.at(-1)!.t1 + 0.25) return null;
  const said = g.findLastIndex((w) => now >= b.s0 + w.t0);
  const color = bright(t.cast.find((c) => c.id === b.who)?.color ?? '');
  return (
    <div style={{ position: 'absolute', left: 80, right: 150, bottom: 560, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 26, ...inkText(98, 20) }}>
      {g.map((w, k) => {
        const on = k === said;
        const pop = on ? interpolate(now - b.s0 - w.t0, [0, 0.09], [1.18, 1], CLAMP) : 1;
        return (
          <span key={k} style={{ color: w.key ? color : on ? '#ffe500' : undefined, transform: `scale(${pop})`, display: 'inline-block' }}>
            {w.w.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};

const HookTitle = ({ title, now }: { title: string; now: number }) => {
  if (!title || now > HOOK_END) return null;
  const scale = interpolate(now, [0, 0.15, 0.24], [0.7, 1.08, 1], CLAMP);
  return (
    <div style={{ position: 'absolute', top: 270, left: 60, right: 130, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${scale})`, opacity: interpolate(now, [HOOK_END - 0.2, HOOK_END], [1, 0], CLAMP) }}>
      {wrapTitle(title).map((l) => (
        <div key={l} style={{ background: '#e64639', color: '#ffffff', fontFamily: FONT, fontSize: 74, lineHeight: 1.2, padding: '4px 30px', marginTop: -2, borderRadius: 10 }}>{l}</div>
      ))}
    </div>
  );
};

/** A short number or fact slammed on screen for its beat. It lands on the beat's key word, under the captions, where no face can be. A `hold` card lands with the line and stays. */
const Card = ({ t, now }: { t: Timeline; now: number }) => {
  const b = t.beats.find((x) => {
    if (!x.card) return false;
    const a = from(x, t);
    return now >= a && (x.hold || now < Math.min(x.t1 + 0.5, a + 2.6));
  });
  if (!b) return null;
  const u = now - from(b, t);
  return (
    <div style={{ position: 'absolute', top: 1372, left: 60, right: 60, display: 'flex', justifyContent: 'center' }}>
      <div style={{ background: DARK, border: '9px solid #e64639', borderRadius: 18, color: '#ffe500', fontFamily: FONT, fontSize: Math.min(108, 1150 / b.card.length), lineHeight: 1.1, padding: '10px 38px', whiteSpace: 'nowrap',
        transform: `rotate(-3deg) scale(${interpolate(u, [0, 0.11, 0.19], [1.75, 0.94, 1], { ...CLAMP, easing: Easing.out(Easing.quad) })})`, opacity: interpolate(u, [0, 0.04], [0, 1], CLAMP) }}>
        {b.card.toUpperCase()}
      </div>
    </div>
  );
};
const from = (b: Timeline['beats'][number], t: Timeline) =>
  Math.max(b.s0 + (b.hold ? 0 : b.words.find((w) => w.key)?.t0 ?? 0), t.hookTitle ? HOOK_END + 0.05 : 0);

const tag: CSSProperties = { position: 'absolute', fontFamily: FONT, fontSize: 34, color: 'rgba(255,255,255,0.75)', WebkitTextStroke: '5px rgba(20,20,20,0.6)', paintOrder: 'stroke fill' };

/** All text over the picture. Kept off the top 12%, the bottom 22% and the right 12%, where the apps put their own buttons. */
export const Captions = ({ timeline: t }: { timeline: Timeline }) => {
  const now = useCurrentFrame() / t.fps;
  return (
    <>
      {now > HOOK_END && <div style={{ ...tag, top: 236, left: 0, right: 0, textAlign: 'center' }}>{t.handle}</div>}
      <HookTitle title={t.hookTitle} now={now} />
      <Card t={t} now={now} />
      <Words t={t} now={now} />
      {t.draftLabel && <div style={{ ...tag, top: 70, left: 40, color: '#e64639' }}>{t.draftLabel}</div>}
    </>
  );
};
