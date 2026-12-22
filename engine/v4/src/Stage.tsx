import { useThree } from '@react-three/fiber';
import { type ReactNode, useMemo } from 'react';
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { Actor, type ActorProps, type V3 } from './char/Actor';
import type { Preset, StageLight } from './light/kit';
import { LightPost, setCardLights } from './light/lightkit';

/** Vertical field of view in degrees, focus distance in metres, aperture as blur size in pixels. */
export type CamState = { pos: V3; target: V3; fovV: number; focus: number; ap: number; /** story shots looking steeply down */ up?: V3 };

let toldGpu = false;
/** Prints the card and API the page draws with, once per page; render.mjs reads it (GPU line in the render log). */
const tellGpu = (gl: THREE.WebGLRenderer) => {
  if (toldGpu) return;
  toldGpu = true;
  const c = gl.getContext();
  const ext = c.getExtension('WEBGL_debug_renderer_info');
  console.log('GPU_RENDERER ' + String(c.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : c.RENDERER)));
};

const Setup = ({ cam }: { cam: CamState }) => {
  const { gl, scene, camera } = useThree();
  tellGpu(gl);
  gl.toneMapping = THREE.NoToneMapping; // LightPost does the tone curve
  gl.shadowMap.enabled = true;
  gl.shadowMap.type = THREE.PCFSoftShadowMap;
  useMemo(() => {
    scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.15;
  }, [gl, scene]);
  const c = camera as THREE.PerspectiveCamera;
  c.position.set(...cam.pos);
  c.up.set(...(cam.up ?? [0, 1, 0]));
  c.lookAt(...cam.target);
  c.near = 0.05;
  c.far = 200;
  c.fov = cam.fovV;
  c.updateProjectionMatrix();
  return null;
};

export type StageProps = {
  cam: CamState;
  preset: Preset;
  /** The first light throws the characters' shadows. */
  lights: StageLight[];
  actors: ActorProps[];
  /** Where the light on the characters is measured; without it, at the first one. */
  meterAt?: number;
  /** Names of the polished floor materials. */
  floors: string[];
  /** A point in the room for what metal reflects, and a key that changes with the set. */
  probe?: V3;
  setKey: string;
  background: string;
  children: ReactNode;
};

/** The 3D world of one frame: set, lights, painted characters and the light kit's camera effects. */
export const Stage = ({ cam, preset, lights, actors, meterAt, floors, probe, setKey, background, children }: StageProps) => {
  const lead = actors[0];
  setCardLights(lights, { amb: preset.amb, ambI: preset.ambI, level: preset.level, at: [meterAt ?? lead?.x ?? 0, 0, lead?.z ?? 0] });
  return (
    <>
      <Setup cam={cam} />
      <color attach="background" args={[background]} />
      <hemisphereLight args={preset.hemi} />
      {lights.filter((l) => l.pos && !l.cardOnly).map((l, i) => (
        <pointLight
          key={i}
          position={l.pos}
          color={l.col}
          intensity={l.i}
          decay={2}
          castShadow={l.shadow}
          shadow-mapSize-width={2048}
          shadow-mapSize-height={2048}
          shadow-bias={-0.0015}
          shadow-radius={4}
          shadow-camera-near={0.1}
          shadow-camera-far={30}
        />
      ))}
      {children}
      {actors.map((a) => <Actor key={a.id} {...a} cam={cam.pos} light={lights[0]} />)}
      <LightPost fd={cam.focus} ap={cam.ap} bloom={preset.bloom} floors={floors} probe={probe} pkey={setKey} />
    </>
  );
};
