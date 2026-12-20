import { ThreeCanvas } from '@remotion/three';
import { AbsoluteFill, useVideoConfig } from 'remotion';

// Task 3 replaces this with the full Timeline from timeline.ts.
export type SketchProps = { timeline: { frames: number } };

export const Sketch = (_: SketchProps) => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: '#808080' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 0, 6], fov: 50 }}>
        <ambientLight intensity={0.8} />
        <directionalLight position={[3, 4, 5]} intensity={2.5} />
        <mesh rotation={[0.5, 0.7, 0]}>
          <boxGeometry args={[1.5, 1.5, 1.5]} />
          <meshStandardMaterial color="#e64639" />
        </mesh>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
