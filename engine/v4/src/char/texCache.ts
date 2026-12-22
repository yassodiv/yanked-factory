import * as THREE from 'three';
import type { FaceState } from './faces';
import { CARD_H, CARD_SCALE, CARD_W, type Pose, paintChar } from './paint';
import type { CharSpec } from './spec';
import { type ThingAnim, paintThing, thingKeyParts, thingOf } from '../thing/paint';
import { thingCard } from '../thing/spec';

/** Keeps the most recently used values up to `max` in all, each weighing `weight(v)` (1 by default). */
export class Lru<V> {
  private m = new Map<string, V>();
  private total = 0;
  constructor(private max: number, private drop: (v: V) => void, private weight: (v: V) => number = () => 1) {}
  get(key: string, make: () => V): V {
    const hit = this.m.get(key);
    const v = hit ?? make();
    if (hit === undefined) this.total += this.weight(v);
    this.m.delete(key);
    this.m.set(key, v);
    while (this.total > this.max && this.m.size > 1) {
      const [old, gone] = this.m.entries().next().value!;
      this.m.delete(old);
      this.total -= this.weight(gone);
      this.drop(gone);
    }
    return v;
  }
}

const r = (v: number, step: number) => Math.round(v / step);

/** Angles are rounded to 0.005 rad and breath to a quarter pixel: less than half a pixel at the hand. */
export const paintKey = (id: string, spec: CharSpec, p: Pose, f: FaceState, side: -1 | 1) =>
  [id, JSON.stringify(spec), ...[p.lean, p.headTilt, ...p.armL, ...p.armR].map((v) => r(v, 0.005)),
    r(p.legBend, 0.02), r(p.turn, 0.04), r(p.gait && p.stride % 1, 0.03), r(p.gait, 0.05), r(p.breath, 0.25), f.mood, r(f.open, 0.1), f.blink > 0.5, side].join('|');

const cache = new Lru<THREE.CanvasTexture>(40, (t) => t.dispose());

export const charTexture = (id: string, spec: CharSpec, pose: Pose, face: FaceState, side: -1 | 1) =>
  cache.get(paintKey(id, spec, pose, face, side), () => {
    const c = document.createElement('canvas');
    c.width = CARD_W * CARD_SCALE;
    c.height = CARD_H * CARD_SCALE;
    const ctx = c.getContext('2d')!;
    ctx.scale(CARD_SCALE, CARD_SCALE);
    paintChar(ctx, spec, pose, face, { side }, id);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
  });

/** Things: the same painting key idea, with every joint's angle. Big things paint at less than 2x (thingCard),
 * and the cache holds as many pixels as 40 character cards, so a few big cards cannot fill the graphics memory. */
export const thingPaintKey = (id: string, spec: unknown, a: ThingAnim, side: -1 | 1) =>
  [id, JSON.stringify(spec), ...thingKeyParts(spec, a), side].join('|');

const CHAR_PIXELS = CARD_W * CARD_SCALE * CARD_H * CARD_SCALE;
const thingCache = new Lru<THREE.CanvasTexture>(40 * CHAR_PIXELS, (t) => t.dispose(), (t) => {
  const c = t.image as HTMLCanvasElement;
  return c.width * c.height;
});

/** maxScale: paint finer than 2x (a hero drawn several times its size), still at most 2048 pixels on the long side. */
export const thingTexture = (id: string, spec: unknown, a: ThingAnim, side: -1 | 1, maxScale = 2, ink = 1) =>
  thingCache.get(thingPaintKey(id, spec, a, side) + (maxScale === 2 ? '' : `|x${maxScale}`) + (ink === 1 ? '' : `|i${ink}`), () => {
    const card = thingCard(thingOf(spec).spec);
    const scale = maxScale === 2 ? card.scale : Math.min(maxScale, 2048 / Math.max(card.w, card.h));
    const c = document.createElement('canvas');
    c.width = Math.ceil(card.w * scale);
    c.height = Math.ceil(card.h * scale);
    const ctx = c.getContext('2d')!;
    ctx.scale(scale, scale);
    paintThing(ctx, spec, a, { side }, id, ink);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
  });
