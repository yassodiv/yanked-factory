import { useMemo } from 'react';
import * as THREE from 'three';
import { canvasTexture, rnd } from '../props/kit';

type V3 = [number, number, number];

/** Sun or moon as a light for the set, with shadows around the place the camera can see. Stage itself makes only lamps. */
export const Sun = ({ time }: { time: Time }) => {
  const { dir, col, i } = SUNS[time];
  const target = useMemo(() => new THREE.Object3D(), []);
  const k = 24 / Math.hypot(...dir);
  return (
    <>
      <primitive object={target} position={[0, 0, -3]} />
      <directionalLight
        target={target}
        position={[dir[0] * k, dir[1] * k, dir[2] * k - 3]}
        color={col}
        intensity={i}
        castShadow
        shadow-mapSize-width={4096}
        shadow-mapSize-height={4096}
        shadow-bias={-0.0004}
        shadow-normalBias={0.025}
        shadow-radius={5}
      >
        <orthographicCamera attach="shadow-camera" args={[-9, 9, 9, -9, 1, 50]} />
      </directionalLight>
    </>
  );
};

type SkyLook = { stops: [number, string][]; cloud: string; under: string; stars?: boolean };

const DAY: SkyLook = { stops: [[0, '#1d6fe0'], [0.55, '#4fb2f5'], [1, '#c9f1ff']], cloud: '#ffffff', under: '#b9dcf8' };
const DUSK: SkyLook = {
  stops: [[0, '#2a2480'], [0.4, '#6c3fb4'], [0.72, '#f0709a'], [0.9, '#ffab6b'], [1, '#ffd98a']], cloud: '#ff9fb0', under: '#a455b8', stars: true,
};
const NIGHT: SkyLook = {
  stops: [[0, '#0b1048'], [0.6, '#1f2f8f'], [1, '#4a6fd0']], cloud: '#4660b8', under: '#2c3f94', stars: true,
};

export type Time = 'day' | 'dusk' | 'night';
const SKIES: Record<Time, SkyLook> = { day: DAY, dusk: DUSK, night: NIGHT };
/** Sun or moon: where it is, and how it lights the set. */
export const SUNS: Record<Time, { dir: V3; col: string; i: number }> = {
  day: { dir: [-0.4, 1, 0.75], col: '#fff0d2', i: 3.1 },
  dusk: { dir: [-0.8, 0.62, 0.75], col: '#ffb37a', i: 2.4 },
  night: { dir: [-0.6, 0.8, 0.75], col: '#8fa8ff', i: 1 },
};

/** Half a cylinder of painted sky with fat clouds. */
export const Sky = ({ time }: { time: Time }) => {
  const look = SKIES[time];
  const map = canvasTexture(`sky-${time}`, 4096, 1536, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 1536);
    for (const [at, c] of look.stops) sky.addColorStop(at, c);
    g.fillStyle = sky;
    g.fillRect(0, 0, 4096, 1536);
    if (look.stars) {
      g.fillStyle = '#fff3d8';
      for (let i = 0; i < 150; i++) g.fillRect(rnd(i) * 4096, rnd(i + 300) * 700, 4, 4);
    }
    const puff = (x: number, y: number, s: number, seed: number) => {
      for (const [c, dy] of [[look.under, 0.16], [look.cloud, 0]] as const) {
        g.fillStyle = c;
        for (let i = 0; i < 7; i++) {
          const r = s * (0.28 + 0.34 * Math.sin(((i + 0.8) / 7.6) * Math.PI) * (0.75 + rnd(seed + i) * 0.4));
          g.beginPath();
          g.arc(x + (i - 3) * s * 0.36, y - r * 0.55 + s * dy, r, 0, 7);
          g.fill();
        }
      }
    };
    for (let i = 0; i < 15; i++) puff(140 + i * 275 + rnd(i) * 90, 1240 - (i % 3) * 270 - rnd(i + 40) * 110, 120 + rnd(i + 80) * 80, i * 11);
  });
  return (
    <mesh position={[0, 32, 0]}>
      <cylinderGeometry args={[70, 70, 72, 64, 1, true, Math.PI / 2, Math.PI]} />
      <meshBasicMaterial map={map} side={THREE.BackSide} fog={false} />
    </mesh>
  );
};
