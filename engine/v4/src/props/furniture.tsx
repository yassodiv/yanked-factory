import type { Look } from './index';
import { Ball, Block, Bulb, canvasTexture, Panel, Tube, words } from './kit';

const WOOD = '#c98a4b';
const DARK = '#262a45';
const CREAM = '#f4ead6';

const Legs = ({ x, z, h, r = 0.028, color = DARK }: { x: number; z: number; h: number; r?: number; color?: string }) => (
  <>{[[-x, -z], [x, -z], [-x, z], [x, z]].map(([a, b]) => <Tube key={`${a},${b}`} at={[a, h / 2, b]} r={r} r2={r * 0.7} h={h} color={color} />)}</>
);

/** Sofa and armchair: the same soft shape, `seats` cushions wide. */
const Soft = ({ color, seats, pillows }: { color: string; seats: number; pillows: string[] }) => {
  const w = seats * 0.66;
  return (
    <>
      <Legs x={w / 2 + 0.06} z={0.32} h={0.14} color={WOOD} />
      <Block at={[0, 0.25, 0]} size={[w + 0.3, 0.24, 0.86]} r={0.06} color={color} rough={0.85} />
      <Block at={[0, 0.62, -0.36]} size={[w + 0.22, 0.72, 0.24]} r={0.11} rot={[-0.08, 0, 0]} color={color} rough={0.85} />
      {[-1, 1].map((s) => <Block key={s} at={[s * (w / 2 + 0.11), 0.42, 0.02]} size={[0.24, 0.48, 0.88]} r={0.11} color={color} rough={0.85} />)}
      {Array.from({ length: seats }, (_, i) => {
        const x = (i - (seats - 1) / 2) * 0.66;
        return (
          <group key={i}>
            <Block at={[x, 0.43, 0.08]} size={[0.645, 0.18, 0.7]} r={0.07} color={color} rough={0.85} />
            <Block at={[x, 0.71, -0.22]} size={[0.62, 0.44, 0.18]} r={0.085} rot={[-0.16, 0, 0]} color={color} rough={0.85} />
          </group>
        );
      })}
      {pillows.map((c, i) => (
        <Block key={c} at={[(i ? 1 : -1) * (w / 2 - 0.26), 0.72, 0.02]} size={[0.4, 0.4, 0.14]} r={0.07} rot={[-0.3, 0, (i ? -1 : 1) * 0.22]} color={c} rough={0.9} />
      ))}
    </>
  );
};

export const Sofa = ({ color = '#f7ad2b' }: Look) => <Soft color={color} seats={3} pillows={['#25b3b0', CREAM]} />;
export const Armchair = ({ color = '#22a6a1' }: Look) => <Soft color={color} seats={1} pillows={[]} />;

export const CoffeeTable = ({ color = WOOD }: Look) => (
  <>
    <Legs x={0.42} z={0.2} h={0.36} />
    <Block at={[0, 0.38, 0]} size={[1.1, 0.06, 0.58]} color={color} rough={0.4} />
    <Block at={[-0.24, 0.43, 0.02]} size={[0.3, 0.04, 0.22]} r={0.01} rot={[0, 0.3, 0]} color="#3d6fe0" />
    <Block at={[-0.23, 0.468, 0.02]} size={[0.26, 0.035, 0.2]} r={0.01} rot={[0, -0.1, 0]} color={CREAM} />
    <Tube at={[0.26, 0.465, 0.06]} r={0.05} r2={0.04} h={0.1} color="#ffffff" rough={0.3} />
  </>
);

export const Table = ({ color = WOOD }: Look) => (
  <>
    <Legs x={0.62} z={0.32} h={0.72} r={0.04} color={CREAM} />
    <Block at={[0, 0.65, 0]} size={[1.3, 0.1, 0.7]} r={0.02} color={CREAM} />
    <Block at={[0, 0.74, 0]} size={[1.5, 0.07, 0.86]} color={color} rough={0.45} />
  </>
);

export const Chair = ({ color = '#22a6a1' }: Look) => (
  <>
    <Legs x={0.18} z={0.17} h={0.44} r={0.022} color={WOOD} />
    <Block at={[0, 0.46, 0]} size={[0.46, 0.06, 0.44]} color={color} />
    {[-0.19, 0.19].map((x) => <Tube key={x} at={[x, 0.7, -0.2]} r={0.018} h={0.46} rot={[-0.08, 0, 0]} color={WOOD} />)}
    <Block at={[0, 0.84, -0.215]} size={[0.46, 0.24, 0.045]} r={0.022} rot={[-0.08, 0, 0]} color={color} />
  </>
);

const show = () =>
  canvasTexture('tv-show', 640, 384, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 384);
    sky.addColorStop(0, '#1f7fe0');
    sky.addColorStop(1, '#7fe3ff');
    g.fillStyle = sky;
    g.fillRect(0, 0, 640, 384);
    for (const [x, y, r, c] of [[470, 130, 62, '#ffd23d'], [130, 480, 230, '#22a35f'], [480, 510, 260, '#178a56']] as const) {
      g.fillStyle = c;
      g.beginPath();
      g.arc(x, y, r, 0, 7);
      g.fill();
    }
  });

export const Tv = ({ color = '#5a3d8f', text }: Look) => (
  <>
    <Legs x={0.62} z={0.14} h={0.16} color={WOOD} />
    <Block at={[0, 0.32, 0]} size={[1.5, 0.34, 0.42]} color={color} rough={0.5} />
    {[-0.37, 0.37].map((x) => <Block key={x} at={[x, 0.32, 0.21]} size={[0.68, 0.26, 0.02]} r={0.01} color={WOOD} rough={0.5} />)}
    <Block at={[0, 0.52, 0]} size={[0.4, 0.06, 0.2]} color={DARK} />
    <Block at={[0, 0.96, 0]} size={[1.34, 0.82, 0.07]} color={DARK} rough={0.3} />
    <Panel at={[0, 0.96, 0.038]} size={[1.24, 0.72]} map={text ? words(text, 1.24, 0.72, '#ffffff', '#1c55c8') : show()} glow={0.9} />
  </>
);

export const Fridge = ({ color = '#57c7b6' }: Look) => (
  <>
    <Block at={[0, 0.05, 0]} size={[0.74, 0.1, 0.6]} color={DARK} />
    <Block at={[0, 0.96, -0.03]} size={[0.84, 1.8, 0.66]} r={0.1} color={color} rough={0.3} />
    <Block at={[0, 0.68, 0.31]} size={[0.8, 1.14, 0.09]} r={0.045} color={color} rough={0.28} />
    <Block at={[0, 1.55, 0.31]} size={[0.8, 0.54, 0.09]} r={0.045} color={color} rough={0.28} />
    {[[1, 0.34], [1.48, 0.24]].map(([y, h]) => <Block key={y} at={[-0.3, y, 0.385]} size={[0.045, h, 0.05]} r={0.02} color="#eef2fb" rough={0.25} />)}
    <Block at={[0.14, 1.58, 0.36]} size={[0.15, 0.19, 0.01]} r={0.004} rot={[0, 0, 0.1]} color="#fff3b0" />
    <Block at={[0.17, 0.98, 0.36]} size={[0.2, 0.15, 0.01]} r={0.004} rot={[0, 0, -0.08]} color="#ffffff" />
    <Ball at={[0.14, 1.66, 0.37]} r={0.022} color="#3d6fe0" />
    <Ball at={[0.17, 1.04, 0.37]} r={0.022} color="#f7ad2b" />
  </>
);

export const Door = ({ color = '#2f8f9c', text }: Look) => (
  <>
    {[-0.52, 0.52].map((x) => <Block key={x} at={[x, 1.06, 0]} size={[0.12, 2.12, 0.16]} color={CREAM} />)}
    <Block at={[0, 2.14, 0]} size={[1.18, 0.14, 0.18]} color={CREAM} />
    <Block at={[0, 1.04, 0]} size={[0.92, 2.06, 0.07]} r={0.02} color={color} rough={0.45} />
    {[[0.56, 0.66], [1.5, 0.74]].map(([y, h]) => <Block key={y} at={[0, y, 0.035]} size={[0.6, h, 0.03]} r={0.014} color={color} />)}
    <Ball at={[0.36, 1.02, 0.09]} r={0.045} color="#ffc933" rough={0.25} metal={0.4} />
    {text && <Panel at={[0, 1.52, 0.055]} size={[0.52, 0.26]} map={words(text, 0.52, 0.26)} />}
  </>
);

/** Fat leaves out of a pot. */
export const Plant = ({ color = '#f0a13a' }: Look) => (
  <>
    <Tube at={[0, 0.22, 0]} r={0.24} r2={0.17} h={0.44} color={color} />
    <Tube at={[0, 0.41, 0]} r={0.26} h={0.07} color={color} />
    {Array.from({ length: 13 }, (_, i) => {
      const a = i * 2.4;
      const lean = 0.2 + (i % 4) * 0.2;
      return (
        <mesh key={i} position={[Math.cos(a) * lean * 0.55, 0.88 + (i % 3) * 0.16, Math.sin(a) * lean * 0.55]} rotation={[Math.sin(a) * lean, 0, -Math.cos(a) * lean]} scale={[0.11, 0.48, 0.04]} castShadow receiveShadow>
          <sphereGeometry args={[1, 18, 14]} />
          <meshStandardMaterial color={i % 2 ? '#2fa36b' : '#1f7f5c'} roughness={0.6} />
        </mesh>
      );
    })}
  </>
);

export const FloorLamp = ({ color = '#ffb84a' }: Look) => (
  <>
    <Tube at={[0, 0.025, 0]} r={0.17} h={0.05} color={DARK} />
    <Tube at={[0, 0.8, 0]} r={0.018} h={1.55} color={DARK} metal={0.4} />
    <mesh position={[0, 1.66, 0]}>
      <cylinderGeometry args={[0.17, 0.29, 0.36, 36, 1, true]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.75} roughness={0.8} side={2} />
    </mesh>
    <Bulb at={[0, 1.6, 0]} r={0.075} i={14} />
  </>
);
