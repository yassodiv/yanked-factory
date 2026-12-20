import type { ReactNode } from 'react';
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

type V3 = [number, number, number];
const boxes = new Map<string, THREE.BufferGeometry>();

/** A box with soft edges. */
export const Block = ({ at, size, color, r = 0.03, rot, rough = 0.6, metal = 0, children }: {
  at: V3; size: V3; color?: string; r?: number; rot?: V3; rough?: number; metal?: number; children?: ReactNode;
}) => {
  const key = [...size, r].join();
  if (!boxes.has(key)) boxes.set(key, new RoundedBoxGeometry(...size, 3, Math.min(r, ...size.map((v) => v / 2.01))));
  return (
    <mesh position={at} rotation={rot} geometry={boxes.get(key)} castShadow receiveShadow>
      {children ?? <meshStandardMaterial color={color} roughness={rough} metalness={metal} />}
    </mesh>
  );
};

export const Tube = ({ at, r, r2 = r, h, color, rot, rough = 0.5, metal = 0 }: {
  at: V3; r: number; r2?: number; h: number; color: string; rot?: V3; rough?: number; metal?: number;
}) => (
  <mesh position={at} rotation={rot} castShadow receiveShadow>
    <cylinderGeometry args={[r, r2, h, 28]} />
    <meshStandardMaterial color={color} roughness={rough} metalness={metal} />
  </mesh>
);

const painted = new Map<string, THREE.CanvasTexture>();
/** A texture painted once with the canvas API. */
export const canvasTexture = (key: string, w: number, h: number, paint: (g: CanvasRenderingContext2D) => void) => {
  let t = painted.get(key);
  if (!t) {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    paint(c.getContext('2d')!);
    t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    painted.set(key, t);
  }
  return t;
};
