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

/** Stands something at x, z, turned by `rot` degrees. */
export const At = ({ x, z, y = 0, rot = 0, s = 1, children }: { x: number; z: number; y?: number; rot?: number; s?: number; children: ReactNode }) => (
  <group position={[x, y, z]} rotation={[0, (rot * Math.PI) / 180, 0]} scale={s}>{children}</group>
);

export const Ball = ({ at, r, color, rough = 0.6, metal = 0, rot }: { at: V3; r: number | V3; color: string; rough?: number; metal?: number; rot?: V3 }) => (
  <mesh position={at} rotation={rot} scale={r} castShadow receiveShadow>
    <sphereGeometry args={[1, 28, 20]} />
    <meshStandardMaterial color={color} roughness={rough} metalness={metal} />
  </mesh>
);

/** A bulb that shines; the light it gives is in the set's lights. */
export const Bulb = ({ at, r, color = '#ffd29a', i = 22 }: { at: V3; r: number; color?: string; i?: number }) => (
  <mesh position={at}>
    <sphereGeometry args={[r, 20, 16]} />
    <meshStandardMaterial color="#000000" emissive={color} emissiveIntensity={i} />
  </mesh>
);

/** A flat picture: paper under the light, or shining by itself when `glow` is set. */
export const Panel = ({ at, size, map, color = '#ffffff', glow, rot }: { at: V3; size: [number, number]; map?: THREE.Texture; color?: string; glow?: number; rot?: V3 }) => (
  <mesh position={at} rotation={rot} receiveShadow={glow === undefined}>
    <planeGeometry args={size} />
    {glow === undefined
      ? <meshStandardMaterial map={map ?? null} color={color} roughness={0.8} />
      : <meshStandardMaterial color="#000000" emissive={color} emissiveMap={map ?? null} emissiveIntensity={glow} />}
  </mesh>
);

/** The same "random" number from 0 to 1 in every frame. */
export const rnd = (i: number) => {
  const v = Math.sin(i * 127.1 + 11.7) * 43758.5453;
  return v - Math.floor(v);
};

/** A colour made lighter or darker. */
export const tone = (hex: string, k: number) =>
  `#${[1, 3, 5].map((i) => Math.round(Math.min(255, parseInt(hex.slice(i, i + 2), 16) * k)).toString(16).padStart(2, '0')).join('')}`;

let lump: THREE.BufferGeometry | undefined;
/** A ball with soft bumps. Its normals are the ball's, so it shades softly. */
const lumpy = () => {
  if (lump) return lump;
  lump = new THREE.IcosahedronGeometry(1, 10);
  const p = lump.getAttribute('position');
  lump.setAttribute('normal', p.clone());
  for (let i = 0; i < p.count; i++) {
    const [x, y, z] = [p.getX(i), p.getY(i), p.getZ(i)];
    const k = 1 + 0.08 * Math.sin(x * 7 + y * 3) * Math.sin(y * 6 - z * 4) + 0.05 * Math.sin(z * 9 + x * 5);
    p.setXYZ(i, x * k, y * k, z * k);
  }
  return lump;
};

/** For leaves, hills, clouds and stones. */
export const Lump = ({ at, r, color, rough = 0.85, rot, shade = true }: { at: V3; r: number | V3; color: string; rough?: number; rot?: V3; shade?: boolean }) => (
  <mesh position={at} rotation={rot} scale={r} geometry={lumpy()} castShadow={shade} receiveShadow={shade}>
    <meshStandardMaterial color={color} roughness={rough} />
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

/** Words painted on a board of w x h metres, as big as fits. `|` starts a new line. */
export const words = (text: string, w: number, h: number, ink = '#1b2a52', paper = '#fdf6e6') =>
  canvasTexture(['words', text, w, h, ink, paper].join('~'), Math.round(w * 400), Math.round(h * 400), (g) => {
    const [W, H] = [w * 400, h * 400];
    g.fillStyle = paper;
    g.fillRect(0, 0, W, H);
    const lines = text.toUpperCase().split('|');
    const font = (px: number) => { g.font = `900 ${px}px "Arial Black", Arial`; };
    font(100);
    const wide = Math.max(1, ...lines.map((l) => g.measureText(l).width));
    const px = Math.min((W * 86) / wide, (H * 0.8) / lines.length);
    font(px);
    g.fillStyle = ink;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    lines.forEach((l, i) => g.fillText(l, W / 2, H / 2 + (i - (lines.length - 1) / 2) * px * 1.05 + px * 0.04));
  });
