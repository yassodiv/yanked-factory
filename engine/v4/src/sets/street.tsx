import type { StageLight } from '../light/kit';
import { At, Block, canvasTexture, Panel, rnd, tone, Tube, words } from '../props/kit';
import { Bench, Bush, BusStop, Car, StreetLamp, TrafficCone, TrashCan, Tree } from '../props/outdoor';
import { Sky, Sun, SUNS, type Time } from './outside';

const WARM = '#ffd29a';
const CREAM = '#f4ead6';
const FRONT = -7.4; // z of the shop fronts

/** Big stone plates. */
const paving = () =>
  canvasTexture('street-paving', 1024, 1024, (g) => {
    g.fillStyle = '#5a4f86';
    g.fillRect(0, 0, 1024, 1024);
    for (let y = 0; y < 8; y++) for (let x = -1; x < 8; x++) {
      const v = rnd(x * 7 + y * 19);
      g.fillStyle = ['#9d8fc4', '#a89bcd', '#9385ba', '#b0a3d2'][Math.floor(v * 4)];
      g.fillRect(x * 128 + (y % 2) * 64 + 3, y * 128 + 3, 122, 122);
    }
  });

/** Far houses as dark shapes with lit windows. */
const skyline = (dusk: boolean) =>
  canvasTexture(`street-skyline-${dusk}`, 2048, 640, (g) => {
    for (let i = 0; i < 30; i++) {
      const h = 200 + rnd(i) * 360;
      const x = i * 70 - 10;
      g.fillStyle = dusk ? (i % 2 ? '#5b3a96' : '#6c44a6') : i % 2 ? '#7cb6e8' : '#8fc6f0';
      g.fillRect(x, 640 - h, 82, h);
      g.fillStyle = dusk ? '#ffd98a' : '#c9ecff';
      for (let y = 640 - h + 18; y < 620; y += 30) for (let k = 0; k < 3; k++) if (rnd(i * 50 + y + k) > 0.55) g.fillRect(x + 14 + k * 21, y, 11, 15);
    }
  });

/** Inside a shop: lamps at the top, shelves with things. */
const goods = (seed: number, dusk: boolean) =>
  canvasTexture(`street-goods-${seed}-${dusk}`, 512, 352, (g) => {
    const light = g.createLinearGradient(0, 0, 0, 352);
    light.addColorStop(0, dusk ? '#ffe09a' : '#c9f0ff');
    light.addColorStop(1, dusk ? '#e8743a' : '#5aa9d8');
    g.fillStyle = light;
    g.fillRect(0, 0, 512, 352);
    for (let row = 0; row < 2; row++) {
      const y = 190 + row * 145;
      for (let i = 0; i < 7; i++) {
        const k = seed * 30 + row * 8 + i;
        const h = 50 + rnd(k) * 60;
        g.fillStyle = ['#22a6a1', '#3d4fb8', '#8a55d0', '#fff3d0', '#3a2a6a'][Math.floor(rnd(k + 3) * 5)];
        g.beginPath();
        g.roundRect(18 + i * 70, y - h, 46, h, rnd(k + 5) > 0.5 ? 22 : 5);
        g.fill();
      }
      g.fillStyle = '#5a2f52';
      g.fillRect(0, y, 512, 12);
    }
  });

type House = { x: number; w: number; h: number; color: string; shop: string; awning: string };
const HOUSES: House[] = [
  { x: -8.3, w: 3.6, h: 5.6, color: '#3d6fe0', shop: 'HATS', awning: '#ffd23d' },
  { x: -4.65, w: 3.5, h: 4.7, color: '#22a6a1', shop: 'NAPS 2 FOR 1', awning: '#ffffff' },
  { x: -1.1, w: 3.4, h: 6.1, color: '#f2a233', shop: 'SOUP?', awning: '#25b3b0' },
  { x: 2.4, w: 3.4, h: 5, color: '#8a55d0', shop: 'MAYBE OPEN', awning: '#ffd23d' },
  { x: 6, w: 3.6, h: 6.4, color: '#e87fb0', shop: 'LOST SOCKS', awning: '#3d6fe0' },
  { x: 9.8, w: 3.8, h: 5.2, color: '#2fa36b', shop: 'BREAD', awning: '#ffffff' },
];

const Building = ({ x, w, h, color, shop, awning, dusk, seed }: House & { dusk: boolean; seed: number }) => {
  const cols = 3;
  const rows = Math.floor((h - 2.9) / 1.15);
  return (
    <group position={[x, 0, FRONT]}>
      <Block at={[0, h / 2, -1.2]} size={[w, h, 2.4]} color={color} rough={0.85} />
      <Block at={[0, h, -1.15]} size={[w + 0.2, 0.22, 2.6]} r={0.06} color={CREAM} />
      <Block at={[0, 2.62, 0.02]} size={[w + 0.06, 0.12, 0.16]} color={CREAM} />
      {Array.from({ length: rows * cols }, (_, i) => {
        const at: [number, number] = [((i % cols) - 1) * (w / 3.2), 3.35 + Math.floor(i / cols) * 1.15];
        const lit = dusk && rnd(seed * 40 + i) > 0.35;
        return (
          <group key={i} position={[at[0], at[1], 0]}>
            <Block at={[0, 0, 0]} size={[0.66, 0.84, 0.1]} color={CREAM} />
            {lit ? <Panel at={[0, 0, 0.06]} size={[0.52, 0.7]} color="#ffc56b" glow={0.95} /> : <Panel at={[0, 0, 0.06]} size={[0.52, 0.7]} color={dusk ? '#4a3f9a' : '#5fa4e0'} />}
            <Block at={[0, 0, 0.07]} size={[0.04, 0.7, 0.02]} r={0.005} color={CREAM} />
            <Block at={[0, 0.08, 0.07]} size={[0.52, 0.04, 0.02]} r={0.005} color={CREAM} />
            <Block at={[0, -0.46, 0.06]} size={[0.78, 0.07, 0.2]} color={CREAM} />
          </group>
        );
      })}
      {/* the shop: window, door, striped awning and a sign */}
      <Block at={[0, 1.12, 0.03]} size={[w - 0.3, 2.24, 0.1]} color={tone(color, 0.6)} />
      <Panel at={[-0.42, 1.2, 0.09]} size={[w - 1.5, 1.3]} map={goods(seed, dusk)} glow={dusk ? 0.95 : 0.6} />
      <Block at={[-0.42, 0.5, 0.12]} size={[w - 1.4, 0.1, 0.2]} color={CREAM} />
      <Block at={[w / 2 - 0.66, 0.98, 0.1]} size={[0.74, 1.94, 0.08]} color={CREAM} />
      <Panel at={[w / 2 - 0.66, 1.2, 0.15]} size={[0.5, 1.2]} color={dusk ? '#ffc979' : '#a5e0f5'} glow={dusk ? 0.9 : 0.5} />
      {Array.from({ length: 8 }, (_, i) => {
        const s = (w - 0.2) / 8;
        return <Block key={i} at={[(i - 3.5) * s, 2.02, 0.42]} size={[s, 0.05, 0.86]} r={0.01} rot={[0.42, 0, 0]} color={i % 2 ? '#fffaf0' : awning === '#ffffff' ? tone(color, 0.75) : awning} />;
      })}
      <Block at={[0, 2.5, 0.1]} size={[w - 0.5, 0.52, 0.08]} color={CREAM} />
      <Panel at={[0, 2.5, 0.145]} size={[w - 0.62, 0.42]} map={words(shop, w - 0.62, 0.42, '#fff3d0', '#1b2a52')} glow={dusk ? 1 : 0.8} />
    </group>
  );
};

/** The evening sun from the front left, the lamp behind for the rim, light from the shops. */
export const streetDuskLights: StageLight[] = [
  { dir: SUNS.dusk.dir, col: '#ffbf8a', cardCol: '#ffe6cc', i: 2.8, rim: 0 },
  { pos: [1.95, 2.94, -1.4], col: WARM, i: 20, rim: 4 },
  { pos: [-1.2, 1.5, -5.9], col: '#ffb45e', i: 9 },
  { dir: [-0.6, 0.5, -0.6], col: '#ff9ac0', i: 1.6, rim: 2 },
];
export const streetDayLights: StageLight[] = [
  { dir: SUNS.day.dir, col: '#fff0d2', i: 3.2, rim: 0 },
  { dir: [0.7, 0.6, -0.6], col: '#d4e8ff', i: 1.4, rim: 2 },
];
/** Moonlight, the lamp behind, and some lamplight from the front so faces read. */
export const streetNightLights: StageLight[] = [
  { dir: SUNS.night.dir, col: '#b9c8ff', cardCol: '#e4e8ff', i: 2.2, rim: 0 },
  { pos: [1.95, 2.94, -1.4], col: '#ffd29a', i: 26, rim: 4 },
  { pos: [-1.2, 1.5, -5.9], col: '#ffb45e', i: 12 },
];

const Street = ({ time }: { time: Time }) => {
  const dusk = time !== 'day'; // the lamps are on
  return (
    <>
      <Sky time={time} />
      <Sun time={time} />

      {/* pavement, road, the other side */}
      {[-12, -6, 0, 6, 12].flatMap((x) => [1.2, 7.2].map((z) => (
        <mesh key={`${x},${z}`} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0, z]} receiveShadow>
          <planeGeometry args={[6, 6]} />
          <meshStandardMaterial map={paving()} roughness={0.9} />
        </mesh>
      )))}
      <Block at={[0, -0.06, -1.9]} size={[40, 0.14, 0.22]} color="#d9cdf0" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.13, -4]} receiveShadow>
        <planeGeometry args={[60, 5]} />
        <meshStandardMaterial color="#4a4780" roughness={0.9} />
      </mesh>
      {Array.from({ length: 11 }, (_, i) => <Block key={i} at={[(i - 5) * 2, -0.128, -4.5]} size={[1.1, 0.02, 0.12]} r={0.005} color="#fff0c4" />)}
      <Block at={[0, -0.06, -6.75]} size={[40, 0.14, 1.5]} color="#b7a9dc" />

      {HOUSES.map((h, i) => <Building key={h.x} {...h} dusk={dusk} seed={i + 1} />)}
      <mesh position={[0, 5.4, -26]}>
        <planeGeometry args={[52, 16]} />
        <meshBasicMaterial map={skyline(dusk)} transparent />
      </mesh>

      <At x={1.95} z={-1.4}><StreetLamp on={dusk} /></At>
      {[-6, -2.9, 4.2].map((x) => <At key={x} x={x} z={-6.3}><StreetLamp on={dusk} /></At>)}
      <At x={-2.35} z={-1.45}><Tree color="#35a866" /></At>
      <Tube at={[-2.35, 0.02, -1.45]} r={0.42} h={0.06} color="#6f4a8a" />
      <At x={0.35} y={-0.13} z={-3.15}><Car color="#e64639" /></At>
      <At x={2.65} z={-1.45}><TrashCan /></At>
      <At x={-1.55} y={-0.13} z={-2.5} rot={20}><TrafficCone /></At>
      <At x={5.4} z={-1.2}><BusStop /></At>
      <At x={-4.4} z={-1.4}><Bench /></At>
      {[-3, 0.65, 4.2].map((x) => (
        <At key={x} x={x} z={-6.85} s={0.7}>
          <Block at={[0, 0.2, 0]} size={[1.5, 0.4, 0.5]} color={CREAM} />
          <At x={0} y={0.25} z={0}><Bush /></At>
        </At>
      ))}
    </>
  );
};

export const StreetDay = () => <Street time="day" />;
export const StreetDusk = () => <Street time="dusk" />;
export const StreetNight = () => <Street time="night" />;
