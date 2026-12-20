import type { StageLight } from '../light/kit';
import { Chair, Fridge, Plant, Table } from '../props/furniture';
import { At, Ball, Block, canvasTexture, Panel, rnd, Tube, words } from '../props/kit';
import { Hanging, Room } from './room';

const WARM = '#ffd29a';
const CREAM = '#f4ead6';
const BLUE = '#2457b8';
const BACK = -4.2;
const TOP = 3.3;
const KEY: [number, number, number] = [-1.5, 2.4, 1.15];
const RIM: [number, number, number] = [1.6, 2.4, -0.95];

const checks = () =>
  canvasTexture('kitchen-floor', 1024, 1024, (g) => {
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
      const v = 0.9 + rnd(x * 31 + y) * 0.2;
      const c = (x + y) % 2 ? [38, 70, 150] : [226, 214, 196];
      g.fillStyle = `rgb(${c.map((n) => Math.round(Math.min(255, n * v))).join()})`;
      g.fillRect(x * 64, y * 64, 64, 64);
    }
    g.fillStyle = 'rgba(20,20,60,0.5)';
    for (let i = 0; i <= 16; i++) {
      g.fillRect(i * 64 - 1, 0, 2, 1024);
      g.fillRect(0, i * 64 - 1, 1024, 2);
    }
  });

/** Yellow paint above, mint tiles behind the counter. */
const tiles = () =>
  canvasTexture('kitchen-wall', 2048, 704, (g) => {
    g.fillStyle = '#ffdc3d';
    g.fillRect(0, 0, 2048, 704);
    const top = 704 * (1 - 1.62 / TOP);
    g.fillStyle = '#e8f3ea';
    g.fillRect(0, top, 2048, 704);
    for (let y = 0; y < 16; y++) for (let x = -1; x < 48; x++) {
      const v = rnd(x * 13 + y * 7);
      g.fillStyle = v > 0.82 ? '#2fb5a8' : v > 0.4 ? '#7fdcc9' : '#93e6d4';
      g.fillRect(x * 44 + (y % 2) * 22 + 2, top + y * 22 + 2, 40, 18);
    }
  });

const morning = () =>
  canvasTexture('kitchen-view', 640, 480, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 480);
    sky.addColorStop(0, '#3f9df0');
    sky.addColorStop(1, '#c4f0ff');
    g.fillStyle = sky;
    g.fillRect(0, 0, 640, 480);
    const dot = (x: number, y: number, r: number, c: string) => {
      g.fillStyle = c;
      g.beginPath();
      g.arc(x, y, r, 0, 7);
      g.fill();
    };
    for (const [x, y, r] of [[120, 120, 34], [165, 104, 46], [214, 122, 32], [450, 190, 28], [490, 178, 38], [530, 192, 26]]) dot(x, y, r, '#ffffff');
    dot(140, 640, 290, '#3fb867');
    dot(520, 660, 300, '#2a9d58');
  });

const Cabinet = ({ x, w, doors }: { x: number; w: number; doors: number }) => (
  <group position={[x, 0, BACK + 0.34]}>
    <Block at={[0, 0.06, -0.03]} size={[w, 0.12, 0.54]} color="#262a45" />
    <Block at={[0, 0.48, 0]} size={[w, 0.74, 0.6]} r={0.015} color={BLUE} />
    {Array.from({ length: doors }, (_, i) => {
      const dw = w / doors;
      const dx = -w / 2 + dw * (i + 0.5);
      return (
        <group key={i}>
          <Block at={[dx, 0.48, 0.305]} size={[dw - 0.05, 0.68, 0.03]} r={0.014} color="#2f68d0" rough={0.45} />
          <Block at={[dx, 0.48, 0.318]} size={[dw - 0.17, 0.54, 0.02]} r={0.01} color={BLUE} rough={0.5} />
          <Ball at={[dx + (i % 2 ? -1 : 1) * (dw / 2 - 0.07), 0.64, 0.335]} r={0.024} color="#ffc933" metal={0.4} rough={0.3} />
        </group>
      );
    })}
  </group>
);

const Stove = ({ x }: { x: number }) => (
  <group position={[x, 0, BACK + 0.34]}>
    <Block at={[0, 0.46, 0]} size={[0.78, 0.88, 0.62]} color={CREAM} rough={0.35} />
    <Block at={[0, 0.42, 0.31]} size={[0.6, 0.44, 0.02]} r={0.01} color="#20233d" rough={0.2} />
    <Tube at={[0, 0.69, 0.36]} r={0.018} h={0.58} rot={[0, 0, Math.PI / 2]} color="#dfe5f5" rough={0.3} />
    {[-0.27, -0.09, 0.09, 0.27].map((k) => <Tube key={k} at={[k, 0.8, 0.325]} r={0.036} h={0.03} rot={[Math.PI / 2, 0, 0]} color="#262a45" />)}
    <Block at={[0, 0.915, 0]} size={[0.74, 0.03, 0.58]} color="#262a45" rough={0.4} />
    {/* pot and lid */}
    <Tube at={[0.17, 1.04, 0.02]} r={0.16} r2={0.145} h={0.22} color="#f7ad2b" rough={0.35} />
    <Ball at={[0.17, 1.15, 0.02]} r={[0.16, 0.05, 0.16]} color="#f7ad2b" rough={0.35} />
    <Ball at={[0.17, 1.22, 0.02]} r={0.03} color="#262a45" />
    {/* hood */}
    <Block at={[0, 1.83, -0.06]} size={[0.92, 0.14, 0.52]} color={CREAM} rough={0.4} />
    <mesh position={[0, 2.12, -0.1]} rotation={[0, Math.PI / 4, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.2, 0.52, 0.46, 4]} />
      <meshStandardMaterial color={CREAM} roughness={0.45} flatShading />
    </mesh>
    <Block at={[0, 2.8, -0.12]} size={[0.3, 1, 0.28]} color={CREAM} rough={0.45} />
  </group>
);

/** A shelf with plates and jars. */
const Shelf = ({ x, w, seed }: { x: number; w: number; seed: number }) => (
  <group position={[x, 0, BACK + 0.16]}>
    {[1.78, 2.28].map((y, row) => (
      <group key={y} position={[0, y, 0]}>
        <Block at={[0, 0, 0]} size={[w, 0.05, 0.3]} color="#c98a4b" />
        {Array.from({ length: Math.floor(w / 0.19) }, (_, i) => {
          const k = seed + row * 10 + i;
          const at = -w / 2 + 0.12 + i * 0.19;
          const c = ['#2fb5a8', '#3d6fe0', '#ffd23d', '#ffffff', '#e87fb0'][Math.floor(rnd(k) * 5)];
          const h = 0.14 + rnd(k + 3) * 0.12;
          return rnd(k + 70) > 0.35
            ? <group key={i}><Tube at={[at, 0.025 + h / 2, 0]} r={0.07} h={h} color={c} rough={0.3} /><Tube at={[at, 0.04 + h, 0]} r={0.055} h={0.04} color="#c98a4b" /></group>
            : <Tube key={i} at={[at, 0.17, -0.03]} r={0.14} h={0.025} rot={[1.4, 0, 0]} color={c} rough={0.3} />;
        })}
      </group>
    ))}
  </group>
);

const Pans = () => (
  <group position={[0.2, 2.88, -2.9]}>
    {[-0.75, 0.75].map((x) => <Tube key={x} at={[x, 0.21, 0]} r={0.01} h={0.42} color="#1a1c30" />)}
    <Tube at={[0, 0, 0]} r={0.025} h={1.9} rot={[0, 0, Math.PI / 2]} color="#262a45" metal={0.4} />
    {[[-0.72, 0.17, '#2f68d0'], [-0.24, 0.13, '#fff1d6'], [0.2, 0.19, '#57606f'], [0.7, 0.14, '#2fb5a8']].map(([x, r, c]) => (
      <group key={x as number} position={[x as number, 0, 0.03]}>
        <Block at={[0, -0.17, 0]} size={[0.04, 0.34, 0.02]} r={0.01} color="#262a45" />
        <Tube at={[0, -0.32 - (r as number), 0]} r={r as number} r2={(r as number) * 0.86} h={0.07} rot={[Math.PI / 2, 0, 0]} color={c as string} metal={0.3} rough={0.3} />
      </group>
    ))}
  </group>
);

/** Key in front on the left, a second lamp behind the characters for the rim, one over the counter. */
export const kitchenLights: StageLight[] = [
  { pos: KEY, col: WARM, cardCol: '#fff1dc', i: 26, rim: 2, shadow: true },
  { pos: RIM, col: WARM, i: 22, rim: 4 },
  { pos: [-1.9, 2.1, -2.1], col: WARM, i: 11 },
  { pos: [1.5, 1.8, 1.8], col: '#fff1dc', i: 9, cardOnly: true },
];

export const Kitchen = () => (
  <>
    <Room name="kitchenFloor" half={4.6} back={BACK} h={TOP} wall={tiles()} side="#f7cf38" ceiling="#2149a0" floor={checks()} trim={CREAM} />
    {[-2.2, 0.2, 2.6].map((z) => <Block key={z} at={[0, TOP - 0.1, z]} size={[9.2, 0.2, 0.22]} color="#c9a47c" />)}

    <Cabinet x={-2.95} w={1.5} doors={3} />
    <Stove x={-1.8} />
    <Cabinet x={0.16} w={3.1} doors={6} />
    {[[-2.95, 1.5], [0.16, 3.1]].map(([x, w]) => <Block key={x} at={[x, 0.89, BACK + 0.36]} size={[w + 0.02, 0.08, 0.68]} r={0.02} color="#fff6e4" rough={0.3} />)}
    <At x={2.3} z={BACK + 0.42} s={1.14}><Fridge color="#e64639" /></At>

    {/* sink under the window */}
    <Block at={[0.2, 0.93, BACK + 0.4]} size={[0.7, 0.03, 0.4]} color="#9fb0d8" rough={0.3} />
    <Tube at={[0.2, 1.06, BACK + 0.14]} r={0.022} h={0.3} color="#dfe5f5" rough={0.25} />
    <Tube at={[0.2, 1.2, BACK + 0.23]} r={0.02} h={0.2} rot={[Math.PI / 2, 0, 0]} color="#dfe5f5" rough={0.25} />
    <Block at={[0.2, 1.95, BACK + 0.03]} size={[1.4, 1.12, 0.1]} color={CREAM} />
    <Panel at={[0.2, 1.95, BACK + 0.09]} size={[1.24, 0.96]} map={morning()} glow={0.8} />
    <Block at={[0.2, 1.95, BACK + 0.11]} size={[0.045, 0.98, 0.04]} color={CREAM} />
    <Block at={[0.2, 1.36, BACK + 0.14]} size={[1.5, 0.06, 0.2]} color={CREAM} />
    {[-0.16, 0.52].map((x) => <At key={x} x={x} y={1.39} z={BACK + 0.15} s={0.26}><Plant color="#ffd23d" /></At>)}

    <Shelf x={-2.85} w={1.1} seed={4} />
    <Shelf x={1.37} w={0.78} seed={31} />
    <Panel at={[-0.96, 2.0, BACK + 0.02]} size={[0.62, 0.76]} map={words('TODAY|SOUP|AGAIN', 0.62, 0.76, '#fdf6e6', '#1f4f46')} />
    <Pans />
    {/* fruit and a board on the counter */}
    <Tube at={[1.2, 0.98, BACK + 0.36]} r={0.19} r2={0.1} h={0.1} color="#3d6fe0" rough={0.3} />
    {[[-0.08, 0, '#ff9a2b'], [0.08, 0.02, '#ffd23d'], [0, 0.09, '#ff9a2b'], [0.01, -0.09, '#8ccf3f']].map(([x, z, c]) => <Ball key={`${x}`} at={[1.2 + (x as number), 1.07, BACK + 0.36 + (z as number)]} r={0.08} color={c as string} />)}
    <Block at={[-0.78, 1.08, BACK + 0.14]} size={[0.3, 0.42, 0.03]} rot={[-0.14, 0, 0]} color="#c98a4b" />

    <At x={-1.95} z={-2.1} rot={8}>
      <Table />
      <At x={0.95} z={0.05} rot={-82}><Chair color="#ffd23d" /></At>
      <At x={-0.3} z={-0.62}><Chair color="#2fb5a8" /></At>
      <Tube at={[0.28, 0.83, 0.05]} r={0.07} r2={0.055} h={0.13} color="#ffffff" rough={0.3} />
      <At x={-0.2} y={0.775} z={0} s={0.42}><Plant color="#3d6fe0" /></At>
    </At>
    <At x={3.6} z={-3.4}><Plant color="#ffd23d" /></At>

    <Hanging at={KEY} top={TOP} color="#2f68d0" />
    <Hanging at={RIM} top={TOP} color="#2f68d0" />
    <Hanging at={[-1.9, 2.1, -2.1]} top={TOP} color="#2f68d0" r={0.26} />
  </>
);
