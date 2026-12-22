// Free parts on characters: anything the costume kit lacks (a tank top, a scar, a knife in the hand, horns, a cape),
// drawn with the same shapes, details and ink as Things and pinned to a point of the body. Also the eye style.
// No browser code here: the planners and tests read it outside the browser; imports end in .ts.
import { PALETTE_KEYS, type Part, type PartRules, normShapePart } from '../thing/spec.ts';

/** Where a free part is pinned. Every x, y is in metres from that point, y up; 1 m = 220 card pixels (the head is
 * 0.73 m across). head: the middle of the head (tilts with it); face: the same point, but it also slides and narrows
 * when the character turns, like the eyes; torso: the middle of the shoulder line (the body goes down to y -0.51; x is
 * for an average build and widens with a broad one); handL / handR: the middle of the hand, turning with the forearm:
 * at rest (arm down) y up points to the elbow and -y away from it, and x points away from the body for both hands, so
 * the same part works in either hand; legs: the ground between the feet (the hips are about 0.56 m up). */
export const ANCHORS = ['head', 'face', 'torso', 'handL', 'handR', 'legs'] as const;
export type Anchor = (typeof ANCHORS)[number];

/** A Thing shape part (shape, x, y, w, h, r, pts, rot, color, shade, detail) pinned to a body point. z < 0 = under
 * what is drawn there (behind the body for head, torso and legs; under the hand, so a fist grips it; on the face skin
 * under the eyes), z >= 0 = over it. clip: kept inside the body (torso) or the head (head, face): clothes, scars.
 * Colours: a #rrggbb or main (the top's colour), second, accent, eyes, white, dark, skin, line. */
export type CharPart = Omit<Part, 'parent' | 'joint' | 'pivot'> & { anchor: Anchor; clip?: boolean };

/** whites: colour of the eye whites (none drawn without it; pink-red for red eyes); pupil: colour of the pupils
 * (the outline navy by default); lids: heavy (a third of the eye covered) or droopy (half, sagging at the outer
 * corner); glow: the pupils glow in their colour; veins: thin red lines in the whites; brow: added to every mood's
 * brows, -0.4..0.4 (positive = always a scowl); frown: 0-1 turns the resting mouth's corners down (a hard mouth). */
export type EyeStyle = { whites?: string; pupil?: string; lids?: 'heavy' | 'droopy'; glow?: boolean; veins?: boolean; brow?: number; frown?: number };

export const MAX_CHAR_PARTS = 24;
export const CHAR_COLORS = [...PALETTE_KEYS, 'skin', 'line'] as const;
export const LIDS = ['heavy', 'droopy'] as const;
const RULES: PartRules = { x: [-1, 1], y: [-1, 1.2], yDefault: 0, maxW: 1.2, colors: CHAR_COLORS };
const HEX = /^#[0-9a-f]{6}$/i;

/** Checks and repairs a character's free parts with the Things' own part rules (shapes, colours, details, clamps),
 * plus the anchor; parents, joints and pivots are dropped (a part follows its anchor). Never throws; every change is
 * named in fixes as "parts.<id>.<field>=<value>". */
export const normCharParts = (raw: unknown): { parts: CharPart[]; fixes: string[] } => {
  const fixes: string[] = [];
  const fix = (field: string, v: unknown) => fixes.push(`${field}=${typeof v === 'object' ? JSON.stringify(v) : String(v)}`);
  if (raw === undefined) return { parts: [], fixes };
  const list = Array.isArray(raw) ? raw : [];
  if (!Array.isArray(raw)) fix('parts', raw);
  if (list.length > MAX_CHAR_PARTS) fix('parts.length', list.length);
  const ids = new Set<string>();
  const parts = list.slice(0, MAX_CHAR_PARTS).map((rp, i) => {
    const p = (rp && typeof rp === 'object' ? rp : {}) as Record<string, unknown>;
    const { parent: _p, joint: _j, pivot: _v, ...shape } = normShapePart(rp, i, ids, fix, RULES);
    const at = `parts.${shape.id}`;
    for (const k of ['parent', 'joint', 'pivot'] as const) if (p[k] !== undefined) fix(`${at}.${k}`, p[k]);
    let anchor: Anchor = 'torso';
    if ((ANCHORS as readonly string[]).includes(p.anchor as string)) anchor = p.anchor as Anchor;
    else fix(`${at}.anchor`, p.anchor);
    const out: CharPart = { ...shape, anchor };
    if (typeof p.clip === 'boolean') out.clip = p.clip;
    else if (p.clip !== undefined) fix(`${at}.clip`, p.clip);
    return out;
  });
  return { parts, fixes };
};

/** Checks and repairs an eye style; unknown or bad fields are dropped and named in fixes ("eye_style.<field>=..."). */
export const normEyeStyle = (raw: unknown): { eye_style?: EyeStyle; fixes: string[] } => {
  const fixes: string[] = [];
  if (raw === undefined) return { fixes };
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return { fixes: [`eye_style=${JSON.stringify(raw)}`] };
  const o = raw as Record<string, unknown>;
  const e: EyeStyle = {};
  const bad = (k: string) => fixes.push(`eye_style.${k}=${typeof o[k] === 'object' ? JSON.stringify(o[k]) : String(o[k])}`);
  for (const k of ['whites', 'pupil'] as const) {
    if (typeof o[k] === 'string' && HEX.test(o[k] as string)) e[k] = o[k] as string;
    else if (o[k] !== undefined) bad(k);
  }
  if ((LIDS as readonly string[]).includes(o.lids as string)) e.lids = o.lids as EyeStyle['lids'];
  else if (o.lids !== undefined && o.lids !== 'none') bad('lids');
  for (const k of ['glow', 'veins'] as const) {
    if (typeof o[k] === 'boolean') e[k] = o[k] as boolean;
    else if (o[k] !== undefined) bad(k);
  }
  for (const [k, lo, hi] of [['brow', -0.4, 0.4], ['frown', 0, 1]] as const) {
    const v = o[k];
    if (typeof v === 'number' && Number.isFinite(v)) {
      e[k] = Math.min(hi, Math.max(lo, v));
      if (e[k] !== v) bad(k);
    } else if (v !== undefined) bad(k);
  }
  for (const k of Object.keys(o)) if (!['whites', 'pupil', 'lids', 'glow', 'veins', 'brow', 'frown'].includes(k)) bad(k);
  return { eye_style: e, fixes };
};
