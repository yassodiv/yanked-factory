// What the Yanked Factory app draws its characters with: the engine's own painter, so the Cast page shows exactly
// what a render shows. build_painter.mjs bundles this file into app/index.html.
import { ACTIONS } from '../act/motion';
import { ACTION_FACE } from '../act/plan';
import { type FaceState, MOODS, moodFor } from '../char/faces';
import { ANCHORS, CHAR_COLORS, LIDS, MAX_CHAR_PARTS, normCharParts, normEyeStyle } from '../char/free';
import { CARD_H, CARD_W, FOOT_Y, type Pose, REST, headHeight, paintChar } from '../char/paint';
import { EXTRAS } from '../char/parts/extras';
import { FACE_EXTRAS, FACIAL, GLASSES } from '../char/parts/facewear';
import { HAIR } from '../char/parts/hair';
import { HEADWEAR } from '../char/parts/headwear';
import { SHOES } from '../char/parts/limbs';
import { TOPS } from '../char/parts/tops';
import { CARD_PX_PER_M } from '../char/size';
import { type CharSpec, LINE_DEFAULT } from '../char/spec';
import { THING_REST, type ThingAnim, paintThing, thingOf } from '../thing/paint';
import { DETAILS, FACE_STYLES, JOINTS, RIGS, SHAPES, type ThingSpec, isThing, normThing, thingCard } from '../thing/spec';

type Member = { id: string; color?: string; stick?: Partial<CharSpec>; char?: Partial<CharSpec> | ThingSpec };
/** walk: a walk cycle for the app's moving preview (stride = steps so far, 2 a cycle; gait 0-1 = how much walking). */
type Look = { turn?: number; mood?: string; open?: number; blink?: number; action?: string; side?: -1 | 1; breath?: number; walk?: { stride: number; gait: number }; thing?: Partial<ThingAnim> };

/** Every costume part the painter can draw. */
export const PARTS = {
  hair: Object.keys(HAIR),
  headwear: Object.keys(HEADWEAR),
  top: Object.keys(TOPS),
  shoes: Object.keys(SHOES),
  facial_hair: Object.keys(FACIAL),
  glasses: Object.keys(GLASSES),
  extras: [...Object.keys(EXTRAS), ...Object.keys(FACE_EXTRAS), 'earrings'],
  sleeves: ['long', 'short', 'none'],
};
/** Free parts on characters (char.parts, char.eye_style): the Things' shapes and details pinned to a body point.
 * normCharParts / normEyeStyle are the validators (the same rules as normThing for the shapes). */
export { normCharParts, normEyeStyle };
export const CHAR_PART_KINDS = { anchors: ANCHORS, colors: CHAR_COLORS, lids: LIDS, max: MAX_CHAR_PARTS, shapes: SHAPES, details: DETAILS };
export { CARD_H, CARD_W, FOOT_Y, MOODS };
/** Things: the same painter for any object. normThing is the validator (its rules are the generator's rules). */
export { paintThing, normThing, thingCard, isThing };
export const THING_KINDS = { shapes: SHAPES, joints: JOINTS, rigs: RIGS, faces: FACE_STYLES, details: DETAILS };

/** The card a member is painted on, in card units: 448 x 576 (feet at 224, 548) for people, its own size for things. */
export const cardOf = (m: Member) => {
  if (!isThing(m.char)) return { w: CARD_W, h: CARD_H, foot: FOOT_Y, scale: 2 };
  return thingCard(thingOf(m.char).spec);
};

/** Same rule as char_from_stick + char in engine/v4bridge.py. */
export const specOf = (m: Member): CharSpec => {
  if (isThing(m.char)) throw new Error(`${m.id} is a thing: use cardOf / paint`);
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
export const headY = (m: Member) => isThing(m.char) ? thingHeadY(m.char) : FOOT_Y - headHeight(specOf(m)) * CARD_PX_PER_M;

const thingHeadY = (t: ThingSpec) => {
  const s = thingOf(t).spec;
  const p = s.face && s.parts.find((x) => x.id === s.face!.part);
  return thingCard(s).foot - (p ? p.y + s.face!.y * p.h : s.size.h_m * 0.6) * CARD_PX_PER_M;
};

/** Paints one member on a 2D context that is already scaled to card units: cardOf(m) (448 x 576, feet at 224, 548
 * for people). A thing (char.kind 'thing') goes to paintThing; look.thing moves its joints (t, travel_m, gait, open). */
export const paint = (ctx: CanvasRenderingContext2D, m: Member, look: Look = {}) => {
  if (isThing(m.char)) {
    const mood = look.mood ? moodFor(look.mood) : 'neutral';
    const turn = look.turn ?? 0;
    paintThing(ctx, m.char, { ...THING_REST, mood, open: look.open ?? 0, blink: look.blink ?? 0, turn, facing: turn < 0 ? -1 : 1, ...look.thing }, { side: -1 }, m.id);
    return;
  }
  const side = look.side ?? 1;
  const pose: Pose = { ...REST, ...(look.action ? ACTIONS[look.action]?.(side) : {}), turn: look.turn ?? 0, breath: look.breath ?? 0, ...(look.walk ? { stride: look.walk.stride, gait: Math.min(1, Math.max(0, look.walk.gait)) } : {}) };
  const face: FaceState = { mood: look.mood ? moodFor(look.mood) : (ACTION_FACE[look.action ?? ''] ?? 'neutral'), open: look.open ?? 0, blink: look.blink ?? 0 };
  paintChar(ctx, specOf(m), pose, face, { side: -1 }, m.id);
};
