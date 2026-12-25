// "Things": any object (monster, car, machine, animal, prop) painted in the character style.
// Also read by the planners outside the browser (act/plan.ts, cam/plan.ts): no browser code here, imports end in .ts.
// The whitelists below are copied in engine/make_job.py (THING_*): keep the two in step.
import type { CharSpec } from '../char/spec.ts';

export const THING_LINE = '#1b2a52';
export const SHAPES = ['ellipse', 'rrect', 'poly', 'capsule', 'blob', 'tri', 'arc'] as const;
export const JOINTS = ['spin', 'swing', 'jaw', 'bob', 'wag'] as const;
export const RIGS = ['none', 'wheels', 'walker', 'creature', 'machine'] as const;
export const FACE_STYLES = ['human', 'screen', 'none'] as const;
export const DETAILS = ['stripes', 'dots', 'spots', 'line'] as const;
export const PIVOTS = { center: [0, 0], top: [0, 0.5], bottom: [0, -0.5], left: [-0.5, 0], right: [0.5, 0] } as const;
export const PALETTE_KEYS = ['main', 'second', 'accent', 'eyes', 'white', 'dark'] as const;
export const MAX_PARTS = 40;
export const MAX_PTS = 12;
export const MAX_DETAILS = 8;
export const SIZE_LIMITS = { w: [0.3, 6], h: [0.3, 4] } as const;
/** A backstop only (the generator's prompt is the real rule): names of known characters, monsters and brands. */
const BLOCKED = /godzilla|king ?kong|pikachu|pok[eé]mon|mickey|minnie|shrek|sonic|mario|luigi|yoda|grogu|groot|minion|stitch|totoro|sully|mike wazowski|cookie monster|elmo|transformer|optimus|bumblebee|mcqueen|herbie|batmobile|ferrari|lamborghini|porsche|tesla|bmw|mercedes|toyota|honda|nissan|ford|chevrolet|volkswagen|audi|lego|disney|pixar|marvel|nintendo/i;

export type Shape = (typeof SHAPES)[number];
export type JointKind = (typeof JOINTS)[number];
export type RigType = (typeof RIGS)[number];
export type Pivot = keyof typeof PIVOTS | [number, number];

/** Small marks drawn inside a part, clipped to it, in the outline colour unless a colour is given.
 * stripes: n parallel bands (dir 'h' or 'v'); dots: n dots in a row (rivets, buttons); spots: n seeded patches;
 * line: one line from (x1,y1) to (x2,y2), fractions of the part's box (-0.5..0.5, y up). */
export type Detail = { type: (typeof DETAILS)[number]; n?: number; dir?: 'h' | 'v'; color?: string; x1?: number; y1?: number; x2?: number; y2?: number };

/** range: degrees (bob: centimetres). speed: turns or swings a second. phase: 0-1 of a cycle. */
export type Joint = { kind: JointKind; range: number; speed?: number; phase?: number };

/** Every x, y is in metres in the thing's own frame at rest: x from the middle, y up from the ground.
 * x, y = the middle of the shape; w, h = its size; rot = degrees, clockwise on screen.
 * A part with a parent goes wherever its parent's joints take it; z = drawing order (low first). */
export type Part = {
  id: string;
  parent?: string;
  shape: Shape;
  x: number;
  y: number;
  w: number;
  h: number;
  /** rrect: corner roundness 0-1; poly: smoothing 0-1; blob: lumpiness 0-1 */
  r?: number;
  /** poly: [x, y] as fractions of w, h around the middle (-0.5..0.5, y up), 3-12 points */
  pts?: [number, number][];
  rot?: number;
  /** a palette key or #rrggbb */
  color: string;
  shade?: boolean;
  z: number;
  /** where a joint turns it: a named side or [fx, fy], fractions of the part's box */
  pivot: Pivot;
  joint?: Joint;
  detail?: Detail[];
};

export type ThingSpec = {
  kind: 'thing';
  name: string;
  line: string;
  size: { w_m: number; h_m: number };
  /** side = drawn facing right (mirrored when it goes left); front = drawn facing the camera */
  view: 'side' | 'front';
  palette: { main: string; second: string; accent: string; eyes: string };
  parts: Part[];
  /** walk: metres per stride (two steps); roll: body rock while rolling 0-1; bob: idle breathing 0-2; idle: idle motion 0-2 */
  rig: { type: RigType; walk?: number; roll?: number; bob?: number; idle?: number };
  /** x, y: fractions of the face part's box; scale 1 = a character's face */
  face?: { part: string; x: number; y: number; scale: number; style: (typeof FACE_STYLES)[number]; mouth?: boolean;
    /** colour of round eyeballs behind the eyes, for a face on a dark part (they move with the look) */ whites?: string };
};

export type AnySpec = CharSpec | ThingSpec;

export const isThing = (s: unknown): s is ThingSpec => !!s && typeof s === 'object' && (s as { kind?: unknown }).kind === 'thing';

/** What the acting planner may ask of someone. Robots keep exactly what they had: arms, no head tilt, one gesture a line. */
export const abilities = (s: AnySpec) => {
  if (isThing(s)) return { hasArms: false, hasHead: !!s.face && s.face.style !== 'none', canTilt: false, gestures: false };
  const robot = s.kind === 'robot';
  return { hasArms: true, hasHead: true, canTilt: !robot, gestures: !robot };
};

const HEX = /^#[0-9a-f]{6}$/i;
const num = (v: unknown): number | undefined => (typeof v === 'number' && Number.isFinite(v) ? v : undefined);
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
const DEFAULT_PALETTE = { main: '#ffb703', second: '#3a86ff', accent: '#e63946', eyes: '#3ef0ff' };

/** How one shape part may be placed: x, y ranges and their defaults, the biggest w or h, and the colour names allowed. */
export type PartRules = { x: [number, number]; y: [number, number]; yDefault: number; maxW: number; colors: readonly string[] };

/** Checks and repairs one shape part (the same rules for things and for the free parts on characters).
 * ids = the ids taken so far (the part's own id is added); every change is passed to fix(field, value). */
export const normShapePart = (rp: unknown, i: number, ids: Set<string>, fix: (field: string, v: unknown) => void, rules: PartRules): Part => {
  const color = (v: unknown, field: string, dflt: string) => {
    if (typeof v === 'string' && (HEX.test(v) || rules.colors.includes(v))) return v;
    if (v !== undefined) fix(field, v);
    return dflt;
  };
  const p = (rp && typeof rp === 'object' ? rp : {}) as Record<string, unknown>;
  let id = typeof p.id === 'string' && p.id.trim() ? p.id.trim().slice(0, 30) : `part${i + 1}`;
  while (ids.has(id)) id = `${id}_${i + 1}`;
  ids.add(id);
  const at = `parts.${id}`;
  let shape: Shape = 'rrect';
  if ((SHAPES as readonly string[]).includes(p.shape as string)) shape = p.shape as Shape;
  else fix(`${at}.shape`, p.shape);
  const n = (k: string, dflt: number, lo: number, hi: number) => {
    const v = num(p[k]);
    if (v === undefined) {
      if (p[k] !== undefined) fix(`${at}.${k}`, p[k]);
      return dflt;
    }
    const c = clamp(v, lo, hi);
    if (c !== v) fix(`${at}.${k}`, v);
    return c;
  };
  const part: Part = {
    id,
    shape,
    x: n('x', 0, rules.x[0], rules.x[1]),
    y: n('y', rules.yDefault, rules.y[0], rules.y[1]),
    w: n('w', 0.3, 0.02, rules.maxW),
    h: n('h', 0.3, 0.02, rules.maxW),
    color: color(p.color, `${at}.color`, 'main'),
    z: n('z', i, -50, 50),
    pivot: 'center',
  };
  if (typeof p.parent === 'string') part.parent = p.parent;
  if (p.r !== undefined) part.r = n('r', 0.3, 0, 1);
  if (p.rot !== undefined) part.rot = n('rot', 0, -180, 180);
  if (typeof p.shade === 'boolean') part.shade = p.shade;
  if (shape === 'poly') {
    const pts = Array.isArray(p.pts) ? p.pts.filter((q): q is [number, number] => Array.isArray(q) && num(q[0]) !== undefined && num(q[1]) !== undefined) : [];
    if (pts.length < 3 || pts.length > MAX_PTS) fix(`${at}.pts`, pts.length);
    part.pts = pts.length >= 3 ? pts.slice(0, MAX_PTS).map(([x, y]) => [clamp(x, -0.5, 0.5), clamp(y, -0.5, 0.5)]) : [[0, 0.5], [0.5, -0.5], [-0.5, -0.5]];
  }
  if (typeof p.pivot === 'string' && p.pivot in PIVOTS) part.pivot = p.pivot as Pivot;
  else if (Array.isArray(p.pivot) && num(p.pivot[0]) !== undefined && num(p.pivot[1]) !== undefined) part.pivot = [clamp(p.pivot[0], -1, 1), clamp(p.pivot[1], -1, 1)];
  else if (p.pivot !== undefined) fix(`${at}.pivot`, p.pivot);
  if (p.joint !== undefined) {
    const j = (p.joint ?? {}) as Record<string, unknown>;
    if ((JOINTS as readonly string[]).includes(j.kind as string)) {
      const kind = j.kind as JointKind;
      const jn = (k: string, dflt: number, lo: number, hi: number) => {
        const v = num(j[k]);
        return v === undefined ? dflt : clamp(v, lo, hi);
      };
      part.joint = { kind, range: jn('range', kind === 'bob' ? 3 : kind === 'jaw' ? 25 : 20, 0, kind === 'bob' ? 50 : 180) };
      if (j.speed !== undefined) part.joint.speed = jn('speed', 1, 0, 5);
      if (j.phase !== undefined) part.joint.phase = jn('phase', 0, 0, 1);
    } else fix(`${at}.joint.kind`, j.kind);
  }
  if (p.detail !== undefined) {
    const ds = Array.isArray(p.detail) ? p.detail : [];
    if (ds.length > MAX_DETAILS) fix(`${at}.detail.length`, ds.length);
    part.detail = ds.slice(0, MAX_DETAILS).flatMap((rd, k) => {
      const d = (rd ?? {}) as Record<string, unknown>;
      if (!(DETAILS as readonly string[]).includes(d.type as string)) {
        fix(`${at}.detail.${k}.type`, d.type);
        return [];
      }
      const out: Detail = { type: d.type as Detail['type'] };
      const dn = num(d.n);
      if (dn !== undefined) out.n = Math.round(clamp(dn, 1, 12));
      if (d.dir === 'h' || d.dir === 'v') out.dir = d.dir;
      if (d.color !== undefined) out.color = color(d.color, `${at}.detail.${k}.color`, 'dark');
      for (const c of ['x1', 'y1', 'x2', 'y2'] as const) {
        const v = num(d[c]);
        if (v !== undefined) out[c] = clamp(v, -0.5, 0.5);
      }
      return [out];
    });
  }
  return part;
};

/** Checks and repairs a thing: whitelists, clamps, parents that exist, no loops, the outline colour forced.
 * Never throws; every value it had to change is named in `fixes` ("field=value"). */
export const normThing = (raw: unknown): { spec: ThingSpec; fixes: string[] } => {
  const fixes: string[] = [];
  const fix = (field: string, v: unknown) => fixes.push(`${field}=${typeof v === 'object' ? JSON.stringify(v) : String(v)}`);
  const o = (raw && typeof raw === 'object' ? raw : {}) as Record<string, unknown>;
  if (o.kind !== 'thing') fix('kind', o.kind);

  let name = typeof o.name === 'string' && o.name.trim() ? o.name.trim().slice(0, 40) : 'thing';
  if (BLOCKED.test(name)) {
    fix('name', name);
    name = 'thing';
  }
  const sz = (o.size ?? {}) as Record<string, unknown>;
  const dim = (k: 'w' | 'h') => {
    const v = num(sz[`${k}_m`]);
    if (v === undefined) {
      fix(`size.${k}_m`, sz[`${k}_m`]);
      return 1;
    }
    const c = clamp(v, SIZE_LIMITS[k][0], SIZE_LIMITS[k][1]);
    if (c !== v) fix(`size.${k}_m`, v);
    return c;
  };
  const size = { w_m: dim('w'), h_m: dim('h') };
  let view: ThingSpec['view'] = 'side';
  if (o.view === 'front' || o.view === 'side') view = o.view;
  else if (o.view !== undefined) fix('view', o.view);

  const pal = (o.palette ?? {}) as Record<string, unknown>;
  const palette = { ...DEFAULT_PALETTE };
  for (const k of Object.keys(DEFAULT_PALETTE) as (keyof typeof DEFAULT_PALETTE)[]) {
    if (typeof pal[k] === 'string' && HEX.test(pal[k] as string)) palette[k] = pal[k] as string;
    else if (pal[k] !== undefined) fix(`palette.${k}`, pal[k]);
  }
  const maxW = Math.max(size.w_m, size.h_m) * 1.5;
  const rawParts = Array.isArray(o.parts) ? o.parts : [];
  if (!Array.isArray(o.parts)) fix('parts', o.parts);
  if (rawParts.length > MAX_PARTS) fix('parts.length', rawParts.length);
  const ids = new Set<string>();
  const rules: PartRules = { x: [-size.w_m, size.w_m], y: [-0.1, size.h_m * 1.5], yDefault: size.h_m / 2, maxW, colors: PALETTE_KEYS };
  const parts: Part[] = rawParts.slice(0, MAX_PARTS).map((rp, i) => normShapePart(rp, i, ids, fix, rules));
  if (!parts.length) {
    fix('parts', 'none');
    parts.push({ id: 'body', shape: 'blob', x: 0, y: size.h_m / 2, w: size.w_m, h: size.h_m, color: 'main', z: 0, pivot: 'center' });
  }
  // parents must exist, and following parents must never come back to the same part
  const byId = new Map(parts.map((p) => [p.id, p]));
  for (const p of parts) {
    if (p.parent === undefined) continue;
    if (!byId.has(p.parent) || p.parent === p.id) {
      fix(`parts.${p.id}.parent`, p.parent);
      delete p.parent;
    }
  }
  for (const p of parts) {
    const seen = new Set([p.id]);
    for (let q = p.parent && byId.get(p.parent); q; q = q.parent ? byId.get(q.parent) : undefined) {
      if (seen.has(q.id)) {
        fix(`parts.${p.id}.parent`, p.parent);
        delete p.parent;
        break;
      }
      seen.add(q.id);
    }
  }

  const rg = (o.rig ?? {}) as Record<string, unknown>;
  let type: RigType = 'none';
  if ((RIGS as readonly string[]).includes(rg.type as string)) type = rg.type as RigType;
  else if (rg.type !== undefined) fix('rig.type', rg.type);
  const rig: ThingSpec['rig'] = { type };
  const rn = (k: 'walk' | 'roll' | 'bob' | 'idle', lo: number, hi: number) => {
    const v = num(rg[k]);
    if (v !== undefined) rig[k] = clamp(v, lo, hi);
    else if (rg[k] !== undefined) fix(`rig.${k}`, rg[k]);
  };
  rn('walk', 0.2, 4);
  rn('roll', 0, 1);
  rn('bob', 0, 2);
  rn('idle', 0, 2);

  const spec: ThingSpec = { kind: 'thing', name, line: THING_LINE, size, view, palette, parts, rig };
  if (o.line !== undefined && o.line !== THING_LINE) fix('line', o.line);
  if (o.face !== undefined) {
    const f = (o.face ?? {}) as Record<string, unknown>;
    const part = typeof f.part === 'string' && byId.has(f.part) ? f.part : undefined;
    if (!part) fix('face.part', f.part);
    else {
      let style: (typeof FACE_STYLES)[number] = 'human';
      if ((FACE_STYLES as readonly string[]).includes(f.style as string)) style = f.style as typeof style;
      else if (f.style !== undefined) fix('face.style', f.style);
      spec.face = {
        part,
        x: clamp(num(f.x) ?? 0, -0.5, 0.5),
        y: clamp(num(f.y) ?? 0, -0.5, 0.5),
        scale: clamp(num(f.scale) ?? 1, 0.2, 3),
        style,
      };
      if (typeof f.mouth === 'boolean') spec.face.mouth = f.mouth;
      if (typeof f.whites === 'string' && HEX.test(f.whites)) spec.face.whites = f.whites;
      else if (f.whites !== undefined) fix('face.whites', f.whites);
    }
  }
  return { spec, fixes };
};

const C = 220; // card pixels a metre, the same as characters (CARD_PX_PER_M)

/** The card a thing is painted on, in card pixels: width, height, where the ground middle is, and the paint scale
 * (2 like characters, less for big things so the texture stays at most 2048 pixels on its long side). */
export const thingCard = (s: ThingSpec) => {
  const pos = (p: Part) => {
    const [fx, fy] = typeof p.pivot === 'string' ? PIVOTS[p.pivot] : p.pivot;
    return { px: p.x + fx * p.w, py: p.y + fy * p.h };
  };
  let half = s.size.w_m / 2;
  let top = s.size.h_m;
  let low = 0;
  for (const p of s.parts) {
    const diag = Math.hypot(p.w, p.h) / 2;
    // a part with a joint can swing anywhere around its pivot
    const { px, py } = pos(p);
    const reach = p.joint && p.joint.kind !== 'bob' && p.joint.kind !== 'spin' ? Math.hypot(p.x - px, p.y - py) + diag : diag;
    const cx = p.joint && p.joint.kind !== 'bob' && p.joint.kind !== 'spin' ? px : p.x;
    const cy = p.joint && p.joint.kind !== 'bob' && p.joint.kind !== 'spin' ? py : p.y;
    half = Math.max(half, Math.abs(cx) + reach);
    top = Math.max(top, cy + reach + (p.joint?.kind === 'bob' ? p.joint.range / 100 : 0));
    low = Math.min(low, cy - reach);
  }
  const pad = 0.12;
  half = Math.min(half, s.size.w_m * 1.1 + 0.5) + pad;
  top = Math.min(top, s.size.h_m * 1.6 + 0.5) + pad;
  low = Math.max(low, -0.15) - pad;
  const w = Math.ceil(half * 2 * C);
  const h = Math.ceil((top - low) * C);
  const foot = Math.round(h + low * C);
  return { w, h, foot, scale: Math.min(2, 2048 / Math.max(w, h)) };
};

/** The middle of the face above the ground at rest, in metres: where the camera looks. Without a face, 60% up. */
export const thingFaceHeight = (raw: unknown) => {
  const s = normThing(raw).spec;
  const p = s.face && s.parts.find((x) => x.id === s.face!.part);
  return p ? p.y + s.face!.y * p.h : s.size.h_m * 0.6;
};
