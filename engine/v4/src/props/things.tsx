import type { Look } from './index';
import { Ball, Block, Panel, rnd, Tube, words } from './kit';

const DARK = '#262a45';

export const Crate = ({ color = '#d09350' }: Look) => (
  <>
    <Block at={[0, 0.35, 0]} size={[0.64, 0.64, 0.64]} r={0.01} color="#a86a35" />
    {[0, 1, 2, 3].map((q) => (
      <group key={q} rotation={[0, (q * Math.PI) / 2, 0]}>
        {[0.07, 0.63].map((y) => <Block key={y} at={[0, y, 0.33]} size={[0.7, 0.13, 0.05]} r={0.015} color={color} />)}
        {[-0.285, 0.285].map((x) => <Block key={x} at={[x, 0.35, 0.33]} size={[0.13, 0.46, 0.045]} r={0.015} color={color} />)}
        <Block at={[0, 0.35, 0.325]} size={[0.66, 0.11, 0.04]} r={0.015} rot={[0, 0, 0.78]} color={color} />
      </group>
    ))}
    <Block at={[0, 0.69, 0]} size={[0.68, 0.03, 0.68]} color={color} />
  </>
);

const Box = ({ at, s, rot, color }: { at: [number, number, number]; s: [number, number, number]; rot: number; color: string }) => (
  <group position={at} rotation={[0, rot, 0]}>
    <Block at={[0, s[1] / 2, 0]} size={s} r={0.015} color={color} rough={0.85} />
    <Block at={[0, s[1] / 2, 0]} size={[0.09, s[1] + 0.006, s[2] + 0.006]} r={0.004} color="#f4ddae" rough={0.5} />
  </group>
);

/** Moving boxes; the text goes on the big one. */
export const BoxStack = ({ color = '#d99a58', text = 'STUFF' }: Look) => (
  <>
    <Box at={[-0.28, 0, 0]} s={[0.72, 0.52, 0.56]} rot={0.06} color={color} />
    <Box at={[0.46, 0, 0.06]} s={[0.56, 0.42, 0.5]} rot={-0.2} color={color} />
    <Box at={[-0.16, 0.52, 0]} s={[0.58, 0.42, 0.5]} rot={-0.14} color={color} />
    <Box at={[-0.2, 0.94, 0]} s={[0.4, 0.3, 0.36]} rot={0.3} color={color} />
    <group position={[-0.28, 0, 0]} rotation={[0, 0.06, 0]}><Panel at={[0, 0.25, 0.288]} size={[0.5, 0.2]} map={words(text, 0.5, 0.2)} /></group>
  </>
);

export const MoneyPile = ({ color = '#3fb86a' }: Look) => (
  <>
    {Array.from({ length: 34 }, (_, i) => {
      const level = i < 16 ? 0 : i < 26 ? 1 : i < 32 ? 2 : 3;
      const r = [0.62, 0.42, 0.22, 0.06][level] * Math.sqrt(0.3 + 0.7 * rnd(i + 4));
      const a = i * 2.4;
      return (
        <group key={i} position={[Math.cos(a) * r, 0.07 + level * 0.135, Math.sin(a) * r * 0.8]} rotation={[(rnd(i) - 0.5) * 0.35, rnd(i + 9) * 6, (rnd(i + 50) - 0.5) * 0.35]}>
          <Block at={[0, 0, 0]} size={[0.36, 0.13, 0.18]} r={0.015} color={color} rough={0.75} />
          <Block at={[0, 0, 0]} size={[0.08, 0.136, 0.186]} r={0.008} color="#fff1c4" rough={0.7} />
        </group>
      );
    })}
    {Array.from({ length: 22 }, (_, i) => {
      const r = 0.72 + rnd(i) * 0.3;
      return <Tube key={i} at={[Math.cos(i * 1.7) * r, 0.02 + (i % 3) * 0.028, Math.sin(i * 1.7) * r * 0.75]} r={0.075} h={0.026} rot={[rnd(i + 7) * 0.2, 0, 0]} color="#ffc933" metal={0.35} rough={0.3} />;
    })}
  </>
);

const Person = ({ color }: { color: string }) => (
  <>
    {[-1, 1].map((k) => (
      <group key={k}>
        <Tube at={[k * 0.085, 0.24, 0]} r={0.055} h={0.5} color={DARK} />
        <Ball at={[k * 0.085, 0.045, 0.04]} r={[0.07, 0.05, 0.11]} color={DARK} />
        <mesh position={[k * 0.235, 0.74, 0]} rotation={[0, 0, k * 0.16]} castShadow receiveShadow>
          <capsuleGeometry args={[0.05, 0.36, 8, 16]} />
          <meshStandardMaterial color={color} roughness={0.8} />
        </mesh>
        <Ball at={[k * 0.075, 1.31, 0.212]} r={[0.024, 0.036, 0.02]} color="#1b2a52" />
      </group>
    ))}
    <mesh position={[0, 0.74, 0]} scale={[1, 1, 0.8]} castShadow receiveShadow>
      <capsuleGeometry args={[0.185, 0.34, 10, 24]} />
      <meshStandardMaterial color={color} roughness={0.8} />
    </mesh>
    <Ball at={[0, 1.29, 0]} r={0.235} color="#d5d9e6" rough={0.75} />
  </>
);

/** n simple grey people in staggered rows, looking at the camera. */
export const Crowd = ({ color = '#8f97b3', n = 8 }: Look) => {
  const count = Math.max(1, Math.min(40, Math.round(n)));
  const row = Math.min(count, Math.max(4, Math.ceil(Math.sqrt(count * 2))));
  return (
    <>
      {Array.from({ length: count }, (_, i) => {
        const r = Math.floor(i / row);
        const inRow = Math.min(row, count - r * row);
        const x = ((i % row) - (inRow - 1) / 2 + (r % 2 ? 0.5 : 0)) * 0.6 + (rnd(i) - 0.5) * 0.12;
        return (
          <group key={i} position={[x, 0, -r * 0.6 + (rnd(i + 60) - 0.5) * 0.16]} rotation={[0, (rnd(i + 90) - 0.5) * 0.4, 0]} scale={0.92 + rnd(i + 30) * 0.2}>
            <Person color={color} />
          </group>
        );
      })}
    </>
  );
};
