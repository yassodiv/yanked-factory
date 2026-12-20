import type { Look } from './index';
import { Ball, Block, Bulb, Lump, Panel, rnd, tone, Tube, words } from './kit';

const DARK = '#262a45';
const PLANK = '#d98a3d';
const BARK = '#8a5130';

export const Bench = ({ color = PLANK }: Look) => (
  <>
    {[-0.62, 0.62].map((x) => (
      <group key={x}>
        <Block at={[x, 0.22, 0]} size={[0.07, 0.44, 0.42]} color={DARK} />
        <Block at={[x, 0.66, -0.23]} size={[0.07, 0.5, 0.06]} rot={[-0.16, 0, 0]} color={DARK} />
        <Block at={[x, 0.64, 0.02]} size={[0.08, 0.04, 0.42]} color={DARK} />
      </group>
    ))}
    {[-0.15, 0, 0.15].map((z) => <Block key={z} at={[0, 0.46, z]} size={[1.6, 0.05, 0.13]} r={0.02} color={color} />)}
    {[0.62, 0.8].map((y) => <Block key={y} at={[0, y, -0.2 - (y - 0.62) * 0.17]} size={[1.6, 0.13, 0.05]} r={0.02} rot={[-0.16, 0, 0]} color={color} />)}
  </>
);

/** `on` = it shines; the light it gives is in the set's lights. The lantern hangs at 2.94 m. */
export const StreetLamp = ({ color = '#2d3a78', on = true }: Look & { on?: boolean }) => (
  <>
    <Tube at={[0, 0.16, 0]} r={0.09} r2={0.15} h={0.32} color={color} />
    <Tube at={[0, 1.5, 0]} r={0.035} r2={0.055} h={2.5} color={color} metal={0.2} />
    <Ball at={[0, 2.68, 0]} r={0.07} color={color} />
    <Tube at={[0, 2.74, 0]} r={0.17} r2={0.09} h={0.06} color={color} />
    <Ball at={[0, 3.14, 0]} r={[0.21, 0.09, 0.21]} color={color} />
    <Ball at={[0, 3.25, 0]} r={0.04} color={color} />
    {on ? <Bulb at={[0, 2.94, 0]} r={0.17} i={7} /> : <Ball at={[0, 2.94, 0]} r={0.17} color="#fff6df" rough={0.3} />}
  </>
);

/** Seen from the side, nose to the right. */
export const Car = ({ color = '#3d7be0' }: Look) => (
  <>
    <Block at={[0, 0.52, 0]} size={[3.3, 0.5, 1.45]} r={0.2} color={color} rough={0.3} />
    <Block at={[0, 0.33, 0]} size={[3.1, 0.16, 1.4]} r={0.07} color={DARK} />
    <Block at={[-0.18, 0.98, 0]} size={[1.85, 0.62, 1.24]} r={0.25} color={color} rough={0.3} />
    {[-1, 1].map((s) => (
      <group key={s}>
        {[-0.62, 0.24].map((x) => (
          <group key={x}>
            <Block at={[x, 0.99, s * 0.62]} size={[0.74, 0.38, 0.03]} r={0.014} color="#243a78" rough={0.16} />
            <Block at={[x - 0.14, 0.99, s * 0.637]} size={[0.09, 0.3, 0.004]} r={0.002} rot={[0, 0, -0.4]} color="#8fb4f2" rough={0.3} />
          </group>
        ))}
        <Block at={[-0.18, 0.64, s * 0.725]} size={[0.2, 0.04, 0.03]} color="#eef2fb" />
        {[-1.02, 1.02].map((x) => (
          <group key={x}>
            <Tube at={[x, 0.32, s * 0.64]} r={0.32} h={0.22} rot={[Math.PI / 2, 0, 0]} color="#1a1c30" rough={0.8} />
            <Tube at={[x, 0.32, s * 0.755]} r={0.18} h={0.02} rot={[Math.PI / 2, 0, 0]} color="#dfe5f5" rough={0.35} />
          </group>
        ))}
        <Ball at={[1.62, 0.6, s * 0.48]} r={[0.07, 0.12, 0.14]} color="#fff1c4" rough={0.2} />
        <Block at={[-1.63, 0.62, s * 0.5]} size={[0.06, 0.14, 0.24]} color="#ff9d3d" />
      </group>
    ))}
    {[-1.66, 1.66].map((x) => <Block key={x} at={[x, 0.38, 0]} size={[0.1, 0.13, 1.3]} r={0.05} color="#dfe5f5" rough={0.3} />)}
  </>
);

export const BusStop = ({ color = '#2f7fd0', text = 'BUS|LATER' }: Look) => (
  <>
    {[-1.05, 1.05].flatMap((x) => [-0.45, 0.4].map((z) => <Tube key={`${x},${z}`} at={[x, 1.1, z]} r={0.035} h={2.2} color={DARK} />))}
    <Block at={[0, 2.26, 0]} size={[2.5, 0.12, 1.2]} r={0.05} color={color} rough={0.4} />
    <Block at={[0, 1.25, -0.47]} size={[2.04, 1.5, 0.03]} r={0.01} color="#8fd0e6" rough={0.18} />
    <Block at={[0, 0.46, -0.2]} size={[1.6, 0.06, 0.36]} color={PLANK} />
    {[-0.6, 0.6].map((x) => <Block key={x} at={[x, 0.23, -0.2]} size={[0.06, 0.44, 0.3]} color={DARK} />)}
    <Panel at={[0.52, 1.45, -0.44]} size={[0.66, 0.84]} map={words(text, 0.66, 0.84, '#1b2a52', '#ffd23d')} />
  </>
);

/** A board on two posts. `|` in the text starts a new line. */
export const Sign = ({ color = '#ffc933', text = 'NOPE' }: Look) => (
  <>
    {[-0.36, 0.36].map((x) => <Block key={x} at={[x, 0.5, -0.04]} size={[0.07, 1, 0.06]} color="#a86a35" />)}
    <Block at={[0, 1.16, 0]} size={[1.2, 0.72, 0.07]} color={color} />
    <Panel at={[0, 1.16, 0.037]} size={[1.06, 0.58]} map={words(text, 1.06, 0.58)} />
  </>
);

export const TrashCan = ({ color = '#2f9d72' }: Look) => (
  <>
    <Tube at={[0, 0.36, 0]} r={0.25} r2={0.2} h={0.7} color={color} />
    {[0.2, 0.5].map((y) => <Tube key={y} at={[0, y, 0]} r={0.22 + y * 0.055} h={0.04} color={DARK} />)}
    <Tube at={[0, 0.73, 0]} r={0.27} h={0.06} color={DARK} />
    <Ball at={[0, 0.76, 0]} r={[0.24, 0.12, 0.24]} color={color} />
    <Ball at={[0, 0.89, 0]} r={0.04} color={DARK} />
  </>
);

/** Radius of the cone at height y. */
const cone = (y: number) => 0.15 - (y / 0.58) * 0.115;

export const TrafficCone = ({ color = '#ff8a1f' }: Look) => (
  <>
    <Block at={[0, 0.025, 0]} size={[0.42, 0.05, 0.42]} r={0.02} color={color} />
    <Tube at={[0, 0.33, 0]} r={cone(0.58)} r2={cone(0)} h={0.58} color={color} />
    {[0.2, 0.38].map((y) => <Tube key={y} at={[0, y + 0.08, 0]} r={cone(y + 0.04) + 0.006} r2={cone(y - 0.04) + 0.006} h={0.08} color="#ffffff" />)}
  </>
);

/** About 3.6 m high. */
export const Tree = ({ color = '#3fae52' }: Look) => (
  <>
    <Tube at={[0, 0.8, 0]} r={0.1} r2={0.17} h={1.7} color={BARK} rough={0.9} />
    <Tube at={[0.22, 1.5, 0]} r={0.045} r2={0.07} h={0.75} rot={[0, 0, -0.6]} color={BARK} rough={0.9} />
    <Tube at={[-0.2, 1.6, 0]} r={0.04} r2={0.06} h={0.7} rot={[0, 0, 0.55]} color={BARK} rough={0.9} />
    <Lump at={[0, 2.55, 0]} r={[0.85, 0.8, 0.8]} color={color} />
    {Array.from({ length: 13 }, (_, i) => {
      const a = i * 2.4;
      const up = i / 12;
      const out = 0.82 * Math.sqrt(1 - (up * 1.7 - 0.7) ** 2 * 0.75);
      return <Lump key={i} at={[Math.cos(a) * out, 1.95 + up * 1.25, Math.sin(a) * out * 0.85]} r={0.4 + rnd(i) * 0.14} color={tone(color, 0.8 + up * 0.36)} rot={[i, i * 2, 0]} />;
    })}
  </>
);

export const Bush = ({ color = '#36a05a' }: Look) => (
  <>
    {Array.from({ length: 8 }, (_, i) => (
      <Lump key={i} at={[(i / 7 - 0.5) * 1.15, 0.24 + rnd(i + 20) * 0.22, (rnd(i + 40) - 0.5) * 0.5]} r={0.27 + rnd(i + 60) * 0.1} color={tone(color, 0.85 + rnd(i + 80) * 0.3)} rot={[i, i, 0]} />
    ))}
  </>
);

export const Rock = ({ color = '#8d94b5' }: Look) => (
  <>
    <Lump at={[0, 0.22, 0]} r={[0.48, 0.36, 0.38]} rot={[0.2, 0.5, 0.1]} color={color} rough={0.95} />
    <Lump at={[0.44, 0.12, 0.12]} r={[0.24, 0.2, 0.22]} rot={[1, 0.5, 0.1]} color={tone(color, 0.86)} rough={0.95} />
  </>
);
