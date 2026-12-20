import type { StageLight } from '../light/kit';
import { Armchair, CoffeeTable, FloorLamp, Plant, Sofa, Tv } from '../props/furniture';
import { At, Ball, Block, Bulb, canvasTexture, Panel, rnd, Tube } from '../props/kit';
import { Hanging, Room } from './room';

const WARM = '#ffd29a';
const CREAM = '#f4ead6';
const BACK = -4.5;
const TOP = 3.3;
const KEY: [number, number, number] = [-1.5, 2.4, 1.15];
const RIM: [number, number, number] = [1.65, 2.4, -0.95];

/** Long planks with a little colour change. */
const planks = () =>
  canvasTexture('living-floor', 2048, 2048, (g) => {
    g.fillStyle = '#33184a';
    g.fillRect(0, 0, 2048, 2048);
    for (let x = 0; x < 36; x++) for (let k = 0, y = -rnd(x) * 300; y < 2048; k++, y += 330) {
      g.fillStyle = ['#7d3f3c', '#8a4a40', '#6f3638', '#955244'][Math.floor(rnd(x * 17 + k * 5) * 4)];
      g.fillRect(x * 57, y, 55, 327);
      g.fillStyle = 'rgba(50,12,40,0.16)';
      for (let i = 0; i < 3; i++) g.fillRect(x * 57 + 6 + rnd(x + k * 9 + i) * 42, y, 2, 327);
    }
  });

const paper = () =>
  canvasTexture('living-wall', 2048, 768, (g) => {
    g.fillStyle = '#5b3bb0';
    g.fillRect(0, 0, 2048, 768);
    g.fillStyle = 'rgba(150,120,255,0.2)';
    for (let y = 0; y < 11; y++) for (let x = 0; x < 28; x++) {
      const cx = x * 76 + (y % 2) * 38;
      const cy = y * 74;
      g.beginPath();
      g.moveTo(cx, cy - 17);
      g.quadraticCurveTo(cx + 3, cy - 3, cx + 13, cy);
      g.quadraticCurveTo(cx + 3, cy + 3, cx, cy + 17);
      g.quadraticCurveTo(cx - 3, cy + 3, cx - 13, cy);
      g.quadraticCurveTo(cx - 3, cy - 3, cx, cy - 17);
      g.fill();
    }
  });

const night = () =>
  canvasTexture('living-night', 768, 512, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 512);
    sky.addColorStop(0, '#14226e');
    sky.addColorStop(0.7, '#2f5bc4');
    sky.addColorStop(1, '#58a6e8');
    g.fillStyle = sky;
    g.fillRect(0, 0, 768, 512);
    g.fillStyle = '#ffffff';
    for (let i = 0; i < 46; i++) g.fillRect(rnd(i) * 768, rnd(i + 100) * 300, 3 + rnd(i + 7) * 3, 3 + rnd(i + 7) * 3);
    g.fillStyle = '#fff3c2';
    g.beginPath();
    g.arc(560, 130, 62, 0, 7);
    g.fill();
    g.fillStyle = '#1b2f86';
    g.beginPath();
    g.arc(588, 112, 54, 0, 7);
    g.fill();
    for (const [x, y, r, c] of [[150, 700, 320, '#16307a'], [620, 720, 310, '#112463']] as const) {
      g.fillStyle = c;
      g.beginPath();
      g.arc(x, y, r, 0, 7);
      g.fill();
    }
  });

const rug = () =>
  canvasTexture('living-rug', 1024, 1024, (g) => {
    for (const [r, c] of [[512, CREAM], [480, '#1fa39b'], [390, '#f7ad2b'], [350, '#1fa39b'], [240, CREAM], [205, '#2d55c9'], [90, '#f7ad2b']] as const) {
      g.fillStyle = c;
      g.beginPath();
      g.arc(512, 512, r, 0, 7);
      g.fill();
    }
  });

/** Round shapes in a frame. */
const art = (k: number) =>
  canvasTexture(`living-art-${k}`, 320, 400, (g) => {
    const [bg, a, b] = [['#f7ad2b', '#2d55c9', CREAM], ['#25b3b0', '#f4ead6', '#f7ad2b']][k];
    g.fillStyle = bg;
    g.fillRect(0, 0, 320, 400);
    g.fillStyle = a;
    g.beginPath();
    g.arc(160, 170, 92, 0, 7);
    g.fill();
    g.fillStyle = b;
    g.beginPath();
    g.arc(160, 400, 130, 0, 7);
    g.fill();
  });

const Books = () => (
  <>
    {[-0.62, 0.62].map((x) => <Block key={x} at={[x, 1.2, 0]} size={[0.06, 2.4, 0.34]} color="#c98a4b" />)}
    {[0.06, 0.64, 1.22, 1.8, 2.38].map((y) => <Block key={y} at={[0, y, 0]} size={[1.28, 0.05, 0.34]} color="#c98a4b" />)}
    {[0, 1, 2, 3].map((row) => {
      let x = -0.56;
      return Array.from({ length: 9 }, (_, i) => {
        const k = row * 9 + i;
        const w = 0.07 + rnd(k) * 0.05;
        const h = 0.3 + rnd(k + 50) * 0.16;
        x += w + 0.006;
        if (row === 1 && i > 5) return null;
        return <Block key={k} at={[x - w / 2, 0.09 + row * 0.58 + h / 2, 0.02]} size={[w, h, 0.24]} r={0.008} color={['#25b3b0', '#f7ad2b', '#3d6fe0', '#f4ead6', '#e87fb0', '#2fa36b'][Math.floor(rnd(k + 9) * 6)]} />;
      });
    })}
    <Ball at={[0.34, 0.8, 0.04]} r={0.13} color="#3d6fe0" rough={0.3} />
    <Tube at={[0.34, 0.68, 0.04]} r={0.08} h={0.04} color="#c98a4b" />
  </>
);

/** Little lights across the back wall. */
const Garland = () => (
  <>
    {Array.from({ length: 25 }, (_, i) => {
      const x = -4.2 + i * 0.35;
      const y = 2.98 - 0.24 * Math.sin(((i % 8) / 8) * Math.PI);
      return (
        <group key={i}>
          <Bulb at={[x, y - 0.06, BACK + 0.16]} r={0.042} color={['#ffd29a', '#7ff0e0', '#ffb3d4'][i % 3]} i={4} />
          <Tube at={[x, y, BACK + 0.16]} r={0.02} h={0.05} color="#262a45" />
        </group>
      );
    })}
  </>
);

/** Key in front on the left, a second lamp behind the characters for the rim, the floor lamp by the wall. */
export const livingLights: StageLight[] = [
  { pos: KEY, col: WARM, cardCol: '#fff1dc', i: 26, rim: 2, shadow: true },
  { pos: RIM, col: WARM, i: 22, rim: 4 },
  { pos: [-1.75, 1.75, -3.5], col: WARM, i: 12 },
  { pos: [1.5, 1.8, 1.8], col: '#fff1dc', i: 9, cardOnly: true },
];

export const Living = () => (
  <>
    <Room name="livingFloor" half={4.8} back={BACK} h={TOP} wall={paper()} side="#55379f" ceiling="#3a2c7c" floor={planks()} trim={CREAM} />
    {[-1.2, 1.4].map((z) => <Block key={z} at={[0, TOP - 0.1, z]} size={[9.6, 0.2, 0.24]} color="#8a4a30" />)}

    {/* window on the night, with curtains */}
    <Block at={[0.1, 1.95, BACK + 0.02]} size={[2.1, 1.5, 0.1]} color={CREAM} />
    <Panel at={[0.1, 1.95, BACK + 0.08]} size={[1.94, 1.34]} map={night()} glow={0.85} />
    <Block at={[0.1, 1.95, BACK + 0.1]} size={[0.05, 1.36, 0.04]} color={CREAM} />
    <Block at={[0.1, 2.1, BACK + 0.1]} size={[1.96, 0.05, 0.04]} color={CREAM} />
    <Tube at={[0.1, 2.8, BACK + 0.2]} r={0.022} h={3} rot={[0, 0, Math.PI / 2]} color="#ffc933" metal={0.4} />
    {[-1, 1].flatMap((s) => [0, 1, 2, 3].map((i) => (
      <Tube key={`${s}${i}`} at={[0.1 + s * (1.02 + i * 0.1), 1.8, BACK + 0.2]} r={0.065} r2={0.075} h={1.96} color={i % 2 ? '#1f9d97' : '#25b3b0'} rough={0.9} />
    )))}

    {[[2.05, 2.15, 0], [2.85, 1.95, 1]].map(([x, y, k]) => (
      <group key={x}>
        <Block at={[x, y, BACK + 0.04]} size={[0.62, 0.76, 0.06]} color={CREAM} />
        <Panel at={[x, y, BACK + 0.075]} size={[0.5, 0.64]} map={art(k)} />
      </group>
    ))}
    <Garland />

    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.1, 0.012, -2.15]} receiveShadow>
      <circleGeometry args={[1.45, 64]} />
      <meshStandardMaterial map={rug()} roughness={0.95} />
    </mesh>
    <At x={0.1} z={-3.5}><Sofa /></At>
    <At x={0.1} z={-2.15}><CoffeeTable color={CREAM} /></At>
    <At x={2.1} z={-2.5} rot={-38}><Armchair color="#e64639" /></At>
    <At x={-1.75} z={-3.75}><FloorLamp /></At>
    <At x={-2.85} z={BACK + 0.24}><Books /></At>
    <At x={-2.75} z={-2.1} rot={52}><Tv /></At>
    <At x={3.2} z={-3.7}><Plant color="#25b3b0" /></At>
    <At x={-4.2} z={-3.6}><Plant /></At>
    <Hanging at={KEY} top={TOP} color="#f7ad2b" />
    <Hanging at={RIM} top={TOP} color="#f7ad2b" />
  </>
);
