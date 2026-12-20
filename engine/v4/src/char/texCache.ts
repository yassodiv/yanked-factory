import * as THREE from 'three';
import type { FaceState } from './faces';
import { CARD_H, CARD_SCALE, CARD_W, type Pose, paintChar } from './paint';
import type { CharSpec } from './spec';

export class Lru<V> {
  private m = new Map<string, V>();
  constructor(private max: number, private drop: (v: V) => void) {}
  get(key: string, make: () => V): V {
    const hit = this.m.get(key);
    const v = hit ?? make();
    this.m.delete(key);
    this.m.set(key, v);
    if (this.m.size > this.max) {
      const [old, gone] = this.m.entries().next().value!;
      this.m.delete(old);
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
