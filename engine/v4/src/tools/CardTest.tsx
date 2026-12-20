import { ThreeCanvas } from '@remotion/three';
import { AbsoluteFill } from 'remotion';
import { NEUTRAL } from '../char/faces';
import { REST } from '../char/paint';
import { LIGHT_PRESETS, type StageLight } from '../light/kit';
import { Stage } from '../Stage';
import type { CastV4 } from '../timeline';

const AT = { left: [-1.7, 2.1, 0.9], right: [1.7, 2.1, 0.9], back: [0.9, 2.3, -1.1] } as const;

/** One character in a bare room with a single lamp: left, right or behind. */
export const CardTest = ({ cast, side }: { cast: CastV4[]; side: keyof typeof AT }) => {
  const pos = [...AT[side]] as [number, number, number];
  const lamp: StageLight = { pos, col: '#ffcf8a', cardCol: '#fff1d6', i: 22, rim: side === 'back' ? 4 : 2.4, shadow: true };
  // a lamp behind needs a soft front light on the character, or the face goes dark
  const lights: StageLight[] = side === 'back' ? [lamp, { pos: [-1.4, 1.9, 2.2], col: '#ffe9cf', i: 8, cardOnly: true }] : [lamp];
  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920} dpr={1} gl={{ antialias: false, preserveDrawingBuffer: true }} shadows>
        <Stage
          cam={{ pos: [0.3, 1.2, 3.6], target: [0, 1.1, 0], fovV: 60, focus: 3.6, ap: 8 }}
          preset={LIGHT_PRESETS.lamp}
          lights={lights}
          floors={['floor']}
          setKey="cardtest"
          background="#191433"
          actors={cast.slice(0, 1).map((c) => ({ id: c.id, spec: c.char, pose: REST, face: NEUTRAL, x: 0, z: 0 }))}
        >
          <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[12, 12]} />
            <meshStandardMaterial name="floor" color="#4f6fa8" roughness={0.3} />
          </mesh>
          <mesh position={[0, 2, -1.8]} receiveShadow>
            <planeGeometry args={[12, 6]} />
            <meshStandardMaterial color="#5a86b8" roughness={0.9} />
          </mesh>
          <mesh position={pos}>
            <sphereGeometry args={[0.09, 24, 24]} />
            <meshStandardMaterial color="#000000" emissive="#ffb35c" emissiveIntensity={40} />
          </mesh>
        </Stage>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
