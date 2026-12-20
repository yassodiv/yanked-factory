// What the Yanked Factory app draws its characters with: the engine's own painter, so the Cast page shows exactly
// what a render shows. build_painter.mjs bundles this file into app/index.html.
import { ACTIONS } from '../act/motion';
import { ACTION_FACE } from '../act/plan';
import { type FaceState, MOODS, moodFor } from '../char/faces';
import { CARD_H, CARD_W, FOOT_Y, type Pose, REST, headHeight, paintChar } from '../char/paint';
import { EXTRAS } from '../char/parts/extras';
import { FACE_EXTRAS, FACIAL, GLASSES } from '../char/parts/facewear';
import { HAIR } from '../char/parts/hair';
import { HEADWEAR } from '../char/parts/headwear';
import { SHOES } from '../char/parts/limbs';
import { TOPS } from '../char/parts/tops';
import { CARD_PX_PER_M } from '../char/size';
import { type CharSpec, LINE_DEFAULT } from '../char/spec';

type Member = { id: string; color?: string; stick?: Partial<CharSpec>; char?: Partial<CharSpec> };
type Look = { turn?: number; mood?: string; open?: number; blink?: number; action?: string; side?: -1 | 1; breath?: number };

/** Every costume part the painter can draw. */
export const PARTS = {
  hair: Object.keys(HAIR),
  headwear: Object.keys(HEADWEAR),
  top: Object.keys(TOPS),
  shoes: Object.keys(SHOES),
  facial_hair: Object.keys(FACIAL),
  glasses: Object.keys(GLASSES),
  extras: [...Object.keys(EXTRAS), ...Object.keys(FACE_EXTRAS), 'earrings'],
};
export { CARD_H, CARD_W, FOOT_Y, MOODS };

/** Same rule as char_from_stick + char in engine/v4bridge.py. */
export const specOf = (m: Member): CharSpec => {
  const s = m.stick ?? {};
  const color = m.color ?? '#ffb703';
  return {
    ...s,
    top: { type: 'tshirt', ...s.top, color: s.top?.color ?? color },
    head: (['round', 'squircle'] as const)[Math.trunc(Number(s.seed) || 0) % 2],
    line: LINE_DEFAULT,
    ...m.char,
  };
};

/** The middle of the head on the card, in card pixels from the top. */
export const headY = (m: Member) => FOOT_Y - headHeight(specOf(m)) * CARD_PX_PER_M;

/** Paints one character on a 2D context that is already scaled to card units (448 x 576, feet at 224, 548). */
export const paint = (ctx: CanvasRenderingContext2D, m: Member, look: Look = {}) => {
  const side = look.side ?? 1;
  const pose: Pose = { ...REST, ...(look.action ? ACTIONS[look.action]?.(side) : {}), turn: look.turn ?? 0, breath: look.breath ?? 0 };
  const face: FaceState = { mood: look.mood ? moodFor(look.mood) : (ACTION_FACE[look.action ?? ''] ?? 'neutral'), open: look.open ?? 0, blink: look.blink ?? 0 };
  paintChar(ctx, specOf(m), pose, face, { side: -1 }, m.id);
};
