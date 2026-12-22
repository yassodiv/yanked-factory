import { useMemo } from 'react';
import * as THREE from 'three';
import type { StageLight } from '../light/kit';
import { At, Ball, canvasTexture, Lump, rnd, tone, Tube } from '../props/kit';
import { Bush, Rock, Tree } from '../props/outdoor';
import { SUNS, type Time } from './outside';

/** What the field needs to know about the story: the hero's middle (the sun's shadows sit round it) and the ground
 * its path covers (kept free of trees and rocks). */
export type FieldProps = { focus?: [number, number]; clear?: [number, number][] };

/** Half the ground's side; the sky is a whole sphere a little inside it, the fog hides the edge. */
const HALF = 100;
const SKY_R = 95;
/** The sun's shadows reach this far round the hero (metres). */
const SHADOW_R = 25;

type Look = { stops: [number, string][]; horizon: string; cloud: string; under: string; stars?: boolean; fog: [number, number]; grass: [string, string, string] };
const LOOKS: Record<Time, Look> = {
  day: { stops: [[0, '#1458c8'], [0.3, '#2f8fe8'], [0.44, '#8fd3fb'], [0.5, '#d4f3ff']], horizon: '#d4f3ff', cloud: '#ffffff', under: '#b9dcf8',
    fog: [28, 90], grass: ['#5cae4c', '#4f9f46', '#6dbd55'] },
  dusk: { stops: [[0, '#2a2480'], [0.22, '#6c3fb4'], [0.38, '#f0709a'], [0.46, '#ffab6b'], [0.5, '#ffd59a']], horizon: '#ffd59a', cloud: '#ff9fb0', under: '#a455b8',
    stars: true, fog: [26, 88], grass: ['#6a9e48', '#5b8f42', '#7aac4e'] },
  night: { stops: [[0, '#070b38'], [0.32, '#14206e'], [0.5, '#3a5cb8']], horizon: '#3a5cb8', cloud: '#4660b8', under: '#2c3f94', stars: true,
    fog: [22, 85], grass: ['#2f6a4a', '#285e44', '#3a7a52'] },
};

/** The whole sky round the field: zenith at the top of the picture, the horizon in the middle, haze below it. */
const SkyDome = ({ time }: { time: Time }) => {
  const look = LOOKS[time];
  const map = canvasTexture(`field-sky-${time}`, 4096, 2048, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 2048);
    for (const [at, c] of look.stops) sky.addColorStop(at, c);
    sky.addColorStop(1, look.horizon);
    g.fillStyle = sky;
    g.fillRect(0, 0, 4096, 2048);
    if (look.stars) {
      g.fillStyle = '#fff3d8';
      for (let i = 0; i < 320; i++) g.fillRect(rnd(i) * 4096, rnd(i + 300) * 760, 4, 4);
    }
    const puff = (x: number, y: number, s: number, seed: number) => {
      for (const [c, dy] of [[look.under, 0.16], [look.cloud, 0]] as const) {
        g.fillStyle = c;
        for (let i = 0; i < 7; i++) {
          const r = s * (0.28 + 0.34 * Math.sin(((i + 0.8) / 7.6) * Math.PI) * (0.75 + rnd(seed + i) * 0.4));
          g.beginPath();
          g.ellipse(x + (i - 3) * s * 0.36, y - r * 0.4 + s * dy * 0.6, r, r * 0.62, 0, 0, 7);
          g.fill();
        }
      }
    };
    // clouds in a band above the horizon (squashed: they are far), a few higher up
    for (let i = 0; i < 26; i++) puff(80 + i * 158 + rnd(i) * 70, 990 - (i % 3) * 60 - rnd(i + 40) * 90, 70 + rnd(i + 80) * 55, i * 11);
    for (let i = 0; i < 8; i++) puff(200 + i * 512 + rnd(i + 7) * 200, 560 + rnd(i + 70) * 220, 90 + rnd(i + 90) * 50, i * 17 + 3);
  });
  return (
    <mesh>
      <sphereGeometry args={[SKY_R, 64, 32]} />
      <meshBasicMaterial map={map} side={THREE.BackSide} fog={false} depthWrite={false} />
    </mesh>
  );
};

/** Grass seen from anywhere: no mown stripes, so its tiles do not show from above. */
const grassMap = (time: Time) => {
  const [base, dark, light] = LOOKS[time].grass;
  const t = canvasTexture(`field-grass-${time}`, 512, 512, (g) => {
    g.fillStyle = base;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 40; i++) {
      g.fillStyle = i % 2 ? dark : light;
      g.globalAlpha = 0.35;
      g.beginPath();
      g.ellipse(rnd(i + 3) * 512, rnd(i + 70) * 512, 30 + rnd(i + 9) * 50, 20 + rnd(i + 19) * 40, rnd(i) * 3, 0, 7);
      g.fill();
    }
    g.globalAlpha = 1;
    for (let i = 0; i < 2200; i++) {
      g.fillStyle = rnd(i) > 0.5 ? 'rgba(190,240,110,0.35)' : 'rgba(20,90,50,0.3)';
      g.fillRect(rnd(i + 5000) * 512, rnd(i + 9000) * 512, 2, 5 + rnd(i) * 5);
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set((HALF * 2) / 4, (HALF * 2) / 4); // a tile every 4 m
  return t;
};

/** A dirt trail with a wavy edge, along x. */
const trailMap = () =>
  canvasTexture('field-trail', 4096, 256, (g) => {
    const band = (inset: number, c: string) => {
      g.fillStyle = c;
      g.beginPath();
      for (let x = 0; x <= 4096; x += 16) g.lineTo(x, inset + 14 * Math.sin(x * 0.006) + 8 * Math.sin(x * 0.021));
      for (let x = 4096; x >= 0; x -= 16) g.lineTo(x, 256 - inset + 14 * Math.sin(x * 0.005 + 2) + 8 * Math.sin(x * 0.019));
      g.fill();
    };
    band(26, '#b9884f');
    band(38, '#dcb27a');
    for (let i = 0; i < 900; i++) {
      g.fillStyle = rnd(i) > 0.5 ? 'rgba(255,235,190,0.6)' : 'rgba(150,100,60,0.45)';
      g.beginPath();
      g.ellipse(rnd(i + 900) * 4096, 60 + rnd(i + 1900) * 136, 2 + rnd(i + 70) * 4, 1.5 + rnd(i + 70) * 2, 0, 0, 7);
      g.fill();
    }
  });

/** A small far tree: a trunk and three lumps (the near ones are the full Tree). */
const FarTree = ({ color }: { color: string }) => (
  <>
    <Tube at={[0, 0.9, 0]} r={0.12} r2={0.2} h={1.8} color="#7a4a2c" rough={0.9} />
    <Lump at={[0, 2.5, 0]} r={[1.05, 0.95, 1]} color={color} shade={false} />
    <Lump at={[0.55, 2.1, 0.2]} r={0.65} color={tone(color, 0.88)} shade={false} />
    <Lump at={[-0.5, 2.2, -0.1]} r={0.7} color={tone(color, 1.12)} shade={false} />
  </>
);

const Flowers = ({ x, z, n, color }: { x: number; z: number; n: number; color: string }) => (
  <>
    {Array.from({ length: n }, (_, i) => {
      const h = 0.14 + rnd(i + 40) * 0.12;
      return (
        <group key={i} position={[x + (rnd(i + x * 9) - 0.5) * 1.6, 0, z + (rnd(i * 3 + z * 5) - 0.5) * 0.9]}>
          <Tube at={[0, h / 2, 0]} r={0.008} h={h} color="#2a8f4a" />
          {[0, 1, 2, 3, 4].map((k) => <Ball key={k} at={[Math.cos(k * 1.257) * 0.032, h + Math.sin(k * 1.257) * 0.032, 0]} r={0.025} color={color} />)}
          <Ball at={[0, h, 0.014]} r={0.02} color="#ffc933" />
        </group>
      );
    })}
  </>
);

/** Where trees and rocks may go: not on the stage line and its cameras, not where the hero walks. */
const freeAt = (x: number, z: number, clear: [number, number][]) => {
  if (Math.abs(x) < 7 && z > -3 && z < 10) return false;
  return clear.every(([cx, cz]) => Math.hypot(x - cx, z - cz) > 7);
};

/** The path's keys, with a point every 2 m in between. */
const along = (pts: [number, number][]) =>
  pts.flatMap((p, i) => {
    const q = pts[i + 1];
    if (!q) return [p];
    const n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 2));
    return Array.from({ length: n }, (_, k): [number, number] => [p[0] + ((q[0] - p[0]) * k) / n, p[1] + ((q[1] - p[1]) * k) / n]);
  });

/** Sun or moon round the hero: its shadow box is 2 x SHADOW_R across, centred on the hero. */
const FieldSun = ({ time, at }: { time: Time; at: [number, number] }) => {
  const { dir, col, i } = SUNS[time];
  const target = useMemo(() => new THREE.Object3D(), []);
  const k = 40 / Math.hypot(...dir);
  return (
    <>
      <primitive object={target} position={[at[0], 0, at[1]]} />
      <directionalLight
        target={target}
        position={[at[0] + dir[0] * k, dir[1] * k, at[1] + dir[2] * k]}
        color={col}
        intensity={i}
        castShadow
        shadow-mapSize-width={4096}
        shadow-mapSize-height={4096}
        shadow-bias={-0.0005}
        shadow-normalBias={0.04}
        shadow-radius={5}
      >
        <orthographicCamera attach="shadow-camera" args={[-SHADOW_R, SHADOW_R, SHADOW_R, -SHADOW_R, 1, 100]} />
      </directionalLight>
    </>
  );
};

export const fieldDayLights: StageLight[] = [
  { dir: SUNS.day.dir, col: '#fff0d2', i: 3.2, rim: 0 },
  { dir: [0.7, 0.6, -0.6], col: '#e4ffd8', i: 1.4, rim: 2 },
];
export const fieldDuskLights: StageLight[] = [
  { dir: SUNS.dusk.dir, col: '#ffbf8a', cardCol: '#ffe6cc', i: 2.8, rim: 0 },
  { dir: [0.6, 0.5, -0.6], col: '#ff9ac0', i: 1.6, rim: 2 },
];
/** Moonlight, and a faint warm light from the front so faces read (there are no lamps in a field). The cards get a
 * cool moon and the darker 'moonlit' meter (review fix 2026-12-22: they read nearly as bright as golden hour). */
export const fieldNightLights: StageLight[] = [
  { dir: SUNS.night.dir, col: '#b9c8ff', cardCol: '#c4cef8', i: 2.2, rim: 0 },
  { dir: [0.3, 0.4, 1], col: '#ffd29a', i: 0.5, rim: 0 },
  { dir: [0.6, 0.5, -0.7], col: '#8fa8ff', i: 1.2, rim: 2 },
];

const GREENS = ['#2f9e58', '#58bf4a', '#23884f', '#3fae52', '#6cc644'];

const Field = ({ time, focus = [0, -6], clear = [] }: FieldProps & { time: Time }) => {
  const look = LOOKS[time];
  const key = JSON.stringify([focus, clear]);
  const keep = useMemo(() => along([focus, ...clear]), [key]); // eslint-disable-line react-hooks/exhaustive-deps
  // rings round the middle of the world: a few full trees near, more simple ones further, many far in the haze
  const things = useMemo(() => {
    const out: { kind: 'tree' | 'far' | 'bush' | 'rock' | 'flowers'; x: number; z: number; s: number; c: string; seed: number }[] = [];
    const ring = (n: number, r0: number, r1: number, kind: (typeof out)[number]['kind'], s0: number, s1: number, seed: number) => {
      for (let i = 0; i < n; i++) {
        const a = ((i + rnd(seed + i) * 0.8) / n) * Math.PI * 2;
        const r = r0 + rnd(seed + i + 500) * (r1 - r0);
        const [x, z] = [Math.cos(a) * r, Math.sin(a) * r];
        if (!freeAt(x, z, keep)) continue;
        out.push({ kind, x, z, s: s0 + rnd(seed + i + 900) * (s1 - s0), c: GREENS[(i + seed) % GREENS.length], seed: seed + i });
      }
    };
    ring(10, 9, 16, 'flowers', 1, 1, 10);
    ring(9, 8, 20, 'rock', 0.8, 1.6, 40);
    ring(12, 10, 22, 'bush', 0.9, 1.4, 80);
    ring(11, 15, 26, 'tree', 0.95, 1.35, 120);
    ring(26, 30, 50, 'far', 1.1, 1.6, 200);
    ring(44, 55, 85, 'far', 1.4, 2.3, 300);
    ring(10, 30, 60, 'rock', 1.5, 3, 400);
    return out;
  }, [keep]);
  return (
    <>
      <fog attach="fog" args={[look.horizon, look.fog[0], look.fog[1]]} />
      <SkyDome time={time} />
      <FieldSun time={time} at={focus} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[HALF * 2, HALF * 2]} />
        <meshStandardMaterial map={grassMap(time)} roughness={0.95} />
      </mesh>
      {/* darker and lighter meadows, so the ground has shapes seen from above */}
      {Array.from({ length: 14 }, (_, i) => {
        const a = rnd(i + 31) * Math.PI * 2;
        const r = 8 + rnd(i + 61) * 40;
        return (
          <mesh key={i} rotation={[-Math.PI / 2, 0, rnd(i) * 3]} position={[Math.cos(a) * r, 0.01 + i * 0.0015, Math.sin(a) * r]} scale={[6 + rnd(i + 5) * 9, 4 + rnd(i + 8) * 6, 1]} receiveShadow>
            <circleGeometry args={[1, 40]} />
            <meshStandardMaterial color={look.grass[i % 2 ? 1 : 2]} transparent opacity={0.55} roughness={0.95} depthWrite={false} />
          </mesh>
        );
      })}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.035, focus[1] + 2.2]} receiveShadow>
        <planeGeometry args={[150, 3.2]} />
        <meshStandardMaterial map={trailMap()} transparent roughness={0.95} depthWrite={false} />
      </mesh>
      {/* low hills on the horizon */}
      {Array.from({ length: 9 }, (_, i) => {
        const a = (i / 9) * Math.PI * 2 + 0.3;
        return <Lump key={i} at={[Math.cos(a) * 78, -2, Math.sin(a) * 78]} r={[16 + rnd(i) * 10, 6 + rnd(i + 3) * 5, 9]} rot={[0, -a, 0]} color={tone(look.grass[1], 0.9)} shade={false} />;
      })}
      {things.map((o, i) => (
        <At key={i} x={o.x} z={o.z} s={o.s} rot={rnd(o.seed) * 360}>
          {o.kind === 'tree' ? <Tree color={o.c} /> : o.kind === 'far' ? <FarTree color={o.c} /> : o.kind === 'bush' ? <Bush color={o.c} /> : o.kind === 'rock' ? <Rock /> : <Flowers x={0} z={0} n={9} color={['#ff9ed2', '#ffffff', '#b48cff'][o.seed % 3]} />}
        </At>
      ))}
    </>
  );
};

export const FieldDay = (p: FieldProps) => <Field time="day" {...p} />;
export const FieldDusk = (p: FieldProps) => <Field time="dusk" {...p} />;
export const FieldNight = (p: FieldProps) => <Field time="night" {...p} />;
/** The horizon colour of each time of day (the set's background). */
export const FIELD_HORIZON: Record<Time, string> = { day: LOOKS.day.horizon, dusk: LOOKS.dusk.horizon, night: LOOKS.night.horizon };
