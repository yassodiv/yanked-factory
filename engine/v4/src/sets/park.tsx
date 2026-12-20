import type { StageLight } from '../light/kit';
import { At, Ball, Block, canvasTexture, Lump, rnd, Tube } from '../props/kit';
import { Bench, Bush, Rock, StreetLamp, TrashCan, Tree } from '../props/outdoor';
import { Sky, Sun, SUNS, type Time } from './outside';


const grass = () =>
  canvasTexture('park-grass', 1024, 1024, (g) => {
    for (let i = 0; i < 8; i++) {
      g.fillStyle = i % 2 ? '#5fb850' : '#50a84c';
      g.fillRect(0, i * 128, 1024, 128);
    }
    for (let i = 0; i < 2600; i++) {
      g.fillStyle = rnd(i) > 0.5 ? 'rgba(170,235,90,0.4)' : 'rgba(20,110,60,0.35)';
      g.fillRect(rnd(i + 5000) * 1024, rnd(i + 9000) * 1024, 2, 7 + rnd(i) * 6);
    }
  });

/** The way through the park: sand with a wavy edge. */
const path = () =>
  canvasTexture('park-path', 2048, 512, (g) => {
    const band = (inset: number, c: string) => {
      g.fillStyle = c;
      g.beginPath();
      for (let x = 0; x <= 2048; x += 16) g.lineTo(x, inset + 16 * Math.sin(x * 0.0123) + 9 * Math.sin(x * 0.037));
      for (let x = 2048; x >= 0; x -= 16) g.lineTo(x, 512 - inset + 16 * Math.sin(x * 0.0123 + 2) + 9 * Math.sin(x * 0.031));
      g.fill();
    };
    band(30, '#d79a55');
    band(44, '#f4cf8a');
    for (let i = 0; i < 700; i++) {
      g.fillStyle = rnd(i) > 0.5 ? 'rgba(255,240,200,0.7)' : 'rgba(190,125,70,0.45)';
      g.beginPath();
      g.ellipse(rnd(i + 900) * 2048, 80 + rnd(i + 1900) * 352, 3 + rnd(i + 70) * 5, 2 + rnd(i + 70) * 3, 0, 0, 7);
      g.fill();
    }
  });

const Flowers = ({ x, z, n, color }: { x: number; z: number; n: number; color: string }) => (
  <>
    {Array.from({ length: n }, (_, i) => {
      const at: [number, number] = [x + (rnd(i + x * 9) - 0.5) * 1.3, z + (rnd(i * 3 + z * 5) - 0.5) * 0.6];
      const h = 0.14 + rnd(i + 40) * 0.12;
      return (
        <group key={i} position={[at[0], 0, at[1]]}>
          <Tube at={[0, h / 2, 0]} r={0.008} h={h} color="#2a8f4a" />
          {[0, 1, 2, 3, 4].map((k) => <Ball key={k} at={[Math.cos(k * 1.257) * 0.032, h + Math.sin(k * 1.257) * 0.032, 0]} r={0.025} color={color} />)}
          <Ball at={[0, h, 0.014]} r={0.02} color="#ffc933" />
        </group>
      );
    })}
  </>
);

/** The red thing of this set. */
const Balloon = () => (
  <group position={[0.75, 6.6, -14]}>
    <Ball at={[0, 0, 0]} r={[1.5, 1.6, 1.5]} color="#e64639" rough={0.45} />
    <Tube at={[0, -1.5, 0]} r={0.98} r2={0.36} h={0.94} color="#e64639" rough={0.45} />
    <Tube at={[0, -0.2, 0]} r={1.515} r2={1.5} h={0.34} color="#fff1cf" rough={0.5} />
    {[[-0.25, -0.25], [0.25, -0.25], [-0.25, 0.25], [0.25, 0.25]].map(([x, z]) => <Tube key={`${x}${z}`} at={[x, -2.25, z]} r={0.018} h={0.7} color="#6b4226" />)}
    <Block at={[0, -2.75, 0]} size={[0.66, 0.46, 0.66]} r={0.08} color="#c98a4b" />
  </group>
);

const Duck = ({ x, z, rot }: { x: number; z: number; rot: number }) => (
  <At x={x} z={z} rot={rot} s={1.25}>
    <Ball at={[0, 0.1, 0]} r={[0.22, 0.13, 0.14]} color="#fffaf0" />
    <Ball at={[-0.2, 0.17, 0]} r={[0.09, 0.05, 0.07]} rot={[0, 0, -0.5]} color="#fffaf0" />
    <Ball at={[0.17, 0.29, 0]} r={0.095} color="#fffaf0" />
    <Ball at={[0.28, 0.275, 0]} r={[0.07, 0.025, 0.045]} color="#ff9a2b" />
    {[-1, 1].map((s) => <Ball key={s} at={[0.21, 0.32, s * 0.075]} r={0.016} color="#1b2a52" />)}
  </At>
);

export const parkDayLights: StageLight[] = [
  { dir: SUNS.day.dir, col: '#fff0d2', i: 3.2, rim: 0 },
  { dir: [0.7, 0.6, -0.6], col: '#e4ffd8', i: 1.4, rim: 2 },
];
/** The evening sun from the front left, the park lamp behind for the rim. */
export const parkDuskLights: StageLight[] = [
  { dir: SUNS.dusk.dir, col: '#ffbf8a', cardCol: '#ffe6cc', i: 2.8, rim: 0 },
  { pos: [1.95, 2.94, -1.7], col: '#ffd29a', i: 20, rim: 4 },
  { dir: [-0.6, 0.5, -0.6], col: '#ff9ac0', i: 1.6, rim: 2 },
];
/** Moonlight, the lamp behind, and some lamplight from the front so faces read. */
export const parkNightLights: StageLight[] = [
  { dir: SUNS.night.dir, col: '#b9c8ff', cardCol: '#e4e8ff', i: 2.2, rim: 0 },
  { pos: [1.95, 2.94, -1.7], col: '#ffd29a', i: 26, rim: 4 },
];

const Park = ({ time }: { time: Time }) => {
  const dusk = time !== 'day'; // the lamps are on
  return (
    <>
      <Sky time={time} />
      <Sun time={time} />

      {[-12, 0, 12].map((x) => (
        <mesh key={x} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0, -2]} receiveShadow>
          <planeGeometry args={[12, 16]} />
          <meshStandardMaterial map={grass()} roughness={0.95} />
        </mesh>
      ))}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, -30]} receiveShadow>
        <planeGeometry args={[120, 42]} />
        <meshStandardMaterial color="#54ac4c" roughness={0.95} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.008, 0.35]} receiveShadow>
        <planeGeometry args={[13, 3]} />
        <meshStandardMaterial map={path()} transparent roughness={0.95} />
      </mesh>

      {/* hills and far trees */}
      {[[-17, -30, 15, 5.4, '#2f9e58'], [2, -38, 20, 7, '#3fb36a'], [20, -31, 15, 6, '#2a9450'], [-6, -23, 9, 2.4, '#52bd52'], [10, -22, 9, 2.8, '#46b04c']].map(([x, z, w, h, c]) => (
        <Lump key={x as number} at={[x as number, -0.4, z as number]} r={[w as number, h as number, 6]} color={c as string} shade={false} />
      ))}
      {Array.from({ length: 12 }, (_, i) => {
        const x = (i - 5.5) * 2.5 + rnd(i) * 0.8;
        return Math.abs(x - 0.8) < 1.6 ? null : <At key={i} x={x} z={-13 - rnd(i + 5) * 3} s={0.95 + rnd(i + 9) * 0.5}><Tree color={['#2f9e58', '#58bf4a', '#23884f'][i % 3]} /></At>;
      })}

      {/* pond with ducks */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.9, 0.012, -7]} scale={[3.5, 1.65, 1]} receiveShadow>
        <circleGeometry args={[1, 64]} />
        <meshStandardMaterial color="#f4d79a" roughness={0.95} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.9, 0.02, -7]} scale={[3.25, 1.45, 1]} receiveShadow>
        <circleGeometry args={[1, 64]} />
        <meshStandardMaterial color="#1f8fe0" roughness={0.1} />
      </mesh>
      <Duck x={0.1} z={-6.5} rot={-15} />
      <Duck x={1.5} z={-7.1} rot={190} />
      {[[-2.3, -6.4], [4, -6.2]].map(([x, z]) => <At key={x} x={x} z={z}><Rock /></At>)}

      {/* near the path */}
      <At x={-2.75} z={-3}><Tree /></At>
      <At x={3.3} z={-3.9} s={1.1}><Tree color="#6cc644" /></At>
      <At x={-5} z={-5.6} s={1.25}><Tree color="#2f9e58" /></At>
      <At x={6.2} z={-6} s={1.2}><Tree color="#2f9e58" /></At>
      <At x={-0.35} z={-2.35}><Bench color="#ffb02e" /></At>
      <At x={1.95} z={-1.7}><StreetLamp on={dusk} color="#24386e" /></At>
      <At x={2.6} z={-2}><TrashCan color="#3d6fe0" /></At>
      {[[-1.95, -2.75, '#36a05a'], [2.3, -4.3, '#2f9457'], [-3.9, -2.2, '#44ad4e'], [4.5, -2.4, '#36a05a'], [-1.4, -5.2, '#44ad4e']].map(([x, z, c]) => <At key={x as number} x={x as number} z={z as number}><Bush color={c as string} /></At>)}
      <Flowers x={-1.75} z={-1.8} n={11} color="#ff9ed2" />
      <Flowers x={0.95} z={-2.9} n={10} color="#ffffff" />
      <Flowers x={3.2} z={-1.75} n={9} color="#b48cff" />
      <Flowers x={-1.3} z={-4.1} n={9} color="#b48cff" />
      <Flowers x={-0.9} z={2.5} n={5} color="#ffffff" />
      <Balloon />
    </>
  );
};

export const ParkDay = () => <Park time="day" />;
export const ParkDusk = () => <Park time="dusk" />;
export const ParkNight = () => <Park time="night" />;
