import type * as THREE from 'three';
import { Block, Bulb, Tube } from '../props/kit';

type V3 = [number, number, number];

/** Floor, three walls and a ceiling, open towards the camera. `back` = z of the back wall, `h` = height. */
export const Room = ({ name, half, back, h, wall, side, ceiling, floor, trim }: {
  name: string; half: number; back: number; h: number; wall: THREE.Texture; side: string; ceiling: string; floor: THREE.Texture; trim: string;
}) => (
  <>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, back + 6]} receiveShadow>
      <planeGeometry args={[half * 2, 12]} />
      <meshStandardMaterial name={name} map={floor} roughness={0.3} />
    </mesh>
    <mesh position={[0, h / 2, back]} receiveShadow>
      <planeGeometry args={[half * 2, h]} />
      <meshStandardMaterial map={wall} roughness={0.9} />
    </mesh>
    {[-1, 1].map((s) => (
      <group key={s}>
        <mesh position={[s * half, h / 2, back + 6]} rotation={[0, (-s * Math.PI) / 2, 0]} receiveShadow>
          <planeGeometry args={[12, h]} />
          <meshStandardMaterial color={side} roughness={0.9} />
        </mesh>
        <Block at={[s * half, 0.09, back + 6]} size={[0.06, 0.18, 12]} color={trim} />
      </group>
    ))}
    <mesh position={[0, h, back + 6]} rotation={[Math.PI / 2, 0, 0]}>
      <planeGeometry args={[half * 2, 12]} />
      <meshStandardMaterial color={ceiling} roughness={1} />
    </mesh>
    <Block at={[0, 0.09, back + 0.03]} size={[half * 2, 0.18, 0.06]} color={trim} />
    <Block at={[0, h - 0.06, back + 0.05]} size={[half * 2, 0.12, 0.1]} color={trim} />
  </>
);

/** A lamp hanging from the ceiling at height `top`; `at` is its bulb. */
export const Hanging = ({ at: [x, y, z], top, color, r = 0.3 }: { at: V3; top: number; color: string; r?: number }) => (
  <group position={[x, y, z]}>
    <Tube at={[0, (top - y + 0.2) / 2, 0]} r={0.012} h={top - y - 0.2} color="#1a1c30" />
    <mesh position={[0, 0.06, 0]}>
      <sphereGeometry args={[r, 36, 18, 0, Math.PI * 2, 0, Math.PI / 2]} />
      <meshStandardMaterial color={color} roughness={0.4} side={2} />
    </mesh>
    <Bulb at={[0, 0.02, 0]} r={0.1} />
  </group>
);
