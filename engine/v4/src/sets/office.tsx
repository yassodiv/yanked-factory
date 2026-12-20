import type { StageLight } from '../light/kit';
import { Block, Tube, canvasTexture } from '../props/kit';

const WARM = '#ffd29a';
const PENDANTS: [number, number, number][] = [[-1.5, 2.45, 1.15], [1.7, 2.45, -0.75], [-2.4, 2.45, -2.6]];

const floor = () =>
  canvasTexture('office-floor', 1024, 1024, (g) => {
    g.fillStyle = '#35558f';
    g.fillRect(0, 0, 1024, 1024);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
      const v = Math.sin(x * 12.9 + y * 78.2) * 0.5 + 0.5;
      g.fillStyle = `rgba(${v > 0.5 ? '120,170,255' : '20,16,70'},${0.05 + 0.07 * Math.abs(v - 0.5)})`;
      g.fillRect(x * 128, y * 128, 128, 128);
    }
    g.strokeStyle = 'rgba(16,14,54,0.55)';
    g.lineWidth = 5;
    for (let i = 0; i <= 8; i++) {
      g.beginPath();
      g.moveTo(i * 128, 0);
      g.lineTo(i * 128, 1024);
      g.moveTo(0, i * 128);
      g.lineTo(1024, i * 128);
      g.stroke();
    }
  });

const city = () =>
  canvasTexture('office-city', 1024, 512, (g) => {
    const sky = g.createLinearGradient(0, 0, 0, 512);
    sky.addColorStop(0, '#1d1f6b');
    sky.addColorStop(0.6, '#6a3fa8');
    sky.addColorStop(1, '#e0708a');
    g.fillStyle = sky;
    g.fillRect(0, 0, 1024, 512);
    for (let i = 0; i < 22; i++) {
      const h = 120 + ((i * 73) % 230);
      const x = i * 48 - 10;
      g.fillStyle = i % 2 ? '#251f5c' : '#1b1848';
      g.fillRect(x, 512 - h, 54, h);
      g.fillStyle = '#ffcf7a';
      for (let y = 512 - h + 14; y < 500; y += 22) for (let k = 0; k < 3; k++) {
        if ((i * 7 + y * 3 + k * 5) % 4 === 0) g.fillRect(x + 8 + k * 14, y, 8, 11);
      }
    }
  });

/** The poster that plants the last line. */
const award = () =>
  canvasTexture('office-award', 512, 640, (g) => {
    g.fillStyle = '#fdf6e6';
    g.fillRect(0, 0, 512, 640);
    g.fillStyle = '#1b2a52';
    g.textAlign = 'center';
    g.font = '900 74px "Arial Black", Arial';
    g.fillText('BEST', 256, 96);
    g.font = '900 60px "Arial Black", Arial';
    g.fillText('MANAGER', 256, 168);
    g.fillStyle = '#ffc933';
    g.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 ? 84 : 190;
      const a = -Math.PI / 2 + (i * Math.PI) / 5;
      g.lineTo(256 + Math.cos(a) * r, 400 + Math.sin(a) * r);
    }
    g.closePath();
    g.fill();
    g.lineWidth = 12;
    g.strokeStyle = '#1b2a52';
    g.stroke();
  });

const board = () =>
  canvasTexture('office-board', 768, 448, (g) => {
    g.fillStyle = '#f4f8ff';
    g.fillRect(0, 0, 768, 448);
    g.fillStyle = '#1b2a52';
    g.textAlign = 'center';
    g.font = '900 78px "Arial Black", Arial';
    g.fillText('STAFF', 384, 110);
    g.font = '900 200px "Arial Black", Arial';
    g.fillText('12', 230, 330);
    g.fillText('1', 590, 330);
    g.strokeStyle = '#e64639';
    g.lineWidth = 26;
    g.lineCap = 'round';
    g.beginPath();
    g.moveTo(90, 350);
    g.lineTo(370, 180);
    g.stroke();
  });

const Desk = ({ at }: { at: [number, number, number] }) => (
  <group position={at}>
    <Block at={[0, 0.72, 0]} size={[1.5, 0.06, 0.6]} color="#c98a4b" rough={0.5} />
    {[-0.66, 0.66].map((x) => <Block key={x} at={[x, 0.35, 0]} size={[0.06, 0.7, 0.5]} color="#e9edf7" />)}
    <Block at={[0, 0.8, -0.05]} size={[0.2, 0.1, 0.14]} color="#262a45" />
    <Block at={[0, 1.08, -0.07]} size={[0.72, 0.46, 0.05]} color="#20233d" rough={0.25} />
    <Block at={[0, 1.08, -0.04]} size={[0.66, 0.4, 0.01]} r={0.005} color="#11142b" rough={0.12} />
  </group>
);

const Pendant = ({ at: [x, y, z] }: { at: [number, number, number] }) => (
  <group position={[x, y, z]}>
    <Tube at={[0, 0.62, 0]} r={0.012} h={0.9} color="#1a1c30" />
    <mesh position={[0, 0.14, 0]}>
      <coneGeometry args={[0.3, 0.26, 36, 1, true]} />
      <meshStandardMaterial color="#2a3f86" roughness={0.4} side={2} />
    </mesh>
    <mesh>
      <sphereGeometry args={[0.1, 24, 20]} />
      <meshStandardMaterial color="#000000" emissive={WARM} emissiveIntensity={22} />
    </mesh>
  </group>
);

/** Key in front on the left, a second pendant behind the characters for the rim. Both hang in the room and can be seen. */
export const officeLights: StageLight[] = [
  { pos: PENDANTS[0], col: WARM, cardCol: '#fff1dc', i: 26, rim: 2, shadow: true },
  { pos: PENDANTS[1], col: WARM, i: 24, rim: 4 },
  { pos: PENDANTS[2], col: WARM, i: 13 },
  { pos: [1.5, 1.8, 1.8], col: '#fff1dc', i: 9, cardOnly: true }, // whoever stands on the right, far from the key
];

export const Office = () => (
  <>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
      <planeGeometry args={[11, 12]} />
      <meshStandardMaterial name="officeFloor" map={floor()} roughness={0.3} />
    </mesh>
    <mesh position={[0, 1.7, -5]} receiveShadow>
      <planeGeometry args={[11, 3.6]} />
      <meshStandardMaterial color="#2b8fa6" roughness={0.9} />
    </mesh>
    {[-1, 1].map((s) => (
      <mesh key={s} position={[s * 5, 1.7, 0.5]} rotation={[0, (-s * Math.PI) / 2, 0]} receiveShadow>
        <planeGeometry args={[12, 3.6]} />
        <meshStandardMaterial color="#277f9a" roughness={0.9} />
      </mesh>
    ))}
    <mesh position={[0, 3.45, 0]} rotation={[Math.PI / 2, 0, 0]}>
      <planeGeometry args={[11, 12]} />
      <meshStandardMaterial color="#27356f" roughness={1} />
    </mesh>
    <Block at={[0, 0.09, -4.96]} size={[10, 0.18, 0.06]} color="#e9edf7" />

    {/* window on the city */}
    <Block at={[0.1, 1.95, -4.97]} size={[3.5, 1.72, 0.08]} color="#e9edf7" />
    <mesh position={[0.1, 1.95, -4.92]}>
      <planeGeometry args={[3.3, 1.52]} />
      <meshStandardMaterial color="#000000" emissiveMap={city()} emissive="#ffffff" emissiveIntensity={0.75} />
    </mesh>
    {[-0.55, 0.55].map((x) => <Block key={x} at={[0.1 + x, 1.95, -4.9]} size={[0.05, 1.56, 0.04]} color="#e9edf7" />)}

    {/* the red award and the staff board */}
    <Block at={[-2.75, 2, -4.95]} size={[0.98, 1.2, 0.07]} color="#e64639" rough={0.4} />
    <mesh position={[-2.75, 2, -4.905]}>
      <planeGeometry args={[0.82, 1.03]} />
      <meshStandardMaterial map={award()} roughness={0.8} />
    </mesh>
    <Block at={[3.2, 1.95, -4.95]} size={[1.75, 1.06, 0.05]} color="#9fb0d8" metal={0.5} rough={0.35} />
    <mesh position={[3.2, 1.95, -4.915]}>
      <planeGeometry args={[1.64, 0.95]} />
      <meshStandardMaterial map={board()} roughness={0.5} />
    </mesh>

    {[-3.3, -1.1, 1.1, 3.3].map((x) => <Desk key={x} at={[x, 0, -4.35]} />)}

    {/* plants in the corners */}
    {[[-4.45, -1], [4.45, -1.4]].map(([x, z]) => (
      <group key={x} position={[x, 0, z]}>
        <Tube at={[0, 0.22, 0]} r={0.24} r2={0.17} h={0.44} color="#f0a13a" />
        {Array.from({ length: 11 }, (_, i) => {
          const a = i * 2.4;
          const lean = 0.25 + (i % 4) * 0.17;
          return (
            <mesh key={i} position={[Math.cos(a) * lean * 0.5, 0.85 + (i % 3) * 0.16, Math.sin(a) * lean * 0.5]} rotation={[Math.sin(a) * lean, 0, -Math.cos(a) * lean]} scale={[0.1, 0.46, 0.04]} castShadow>
              <sphereGeometry args={[1, 14, 12]} />
              <meshStandardMaterial color={i % 2 ? '#2fa36b' : '#1f7f5c'} roughness={0.6} />
            </mesh>
          );
        })}
      </group>
    ))}
    {PENDANTS.map((p) => <Pendant key={p.join()} at={p} />)}
  </>
);
