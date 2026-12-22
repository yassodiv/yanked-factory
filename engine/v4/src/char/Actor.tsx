import * as THREE from 'three';
import { LitCard } from '../light/lightkit';
import type { StageLight } from '../light/kit';
import type { FaceState } from './faces';
import { CARD_H, CARD_PX_PER_M, CARD_SCALE, CARD_W, FOOT_Y, type Pose } from './paint';
import type { CharSpec } from './spec';
import { charTexture, thingTexture } from './texCache';
import { THING_REST, type ThingAnim, thingOf } from '../thing/paint';
import { type ThingSpec, isThing, thingCard } from '../thing/spec';

export type V3 = [number, number, number];
/** spec may be a thing (kind 'thing'): then `thing` moves it and pose is not read. */
export type ActorProps = { id: string; spec: CharSpec | ThingSpec; pose: Pose; face: FaceState; x: number; z: number; y?: number; thing?: ThingAnim;
  /** Things only: drawn this many times their spec's size (the story hero), painted finer, with lines 1/scale as
   * thick so its ink matches everyone else's on screen. */
  scale?: number };

let pool: THREE.Texture | undefined;
const poolTexture = () => {
  if (pool) return pool;
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,0.95)');
  gr.addColorStop(0.45, 'rgba(255,255,255,0.55)');
  gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  pool = new THREE.CanvasTexture(c);
  return pool;
};

/** Which side of the card the first light is on, seen from the camera: the painted shade goes on the other side. */
export const lightSide = (at: V3, cam: V3, light: StageLight | undefined): -1 | 1 => {
  if (!light) return -1;
  const d = light.pos ? [light.pos[0] - at[0], light.pos[2] - at[2]] : [light.dir![0], light.dir![2]];
  const yaw = Math.atan2(cam[0] - at[0], cam[2] - at[2]);
  return d[0] * Math.cos(yaw) - d[1] * Math.sin(yaw) >= 0 ? 1 : -1;
};

/** A painted character standing in the world, with its shadow and the violet pool under its feet. */
export const Actor = (props: ActorProps & { cam: V3; light?: StageLight }) => {
  if (isThing(props.spec)) return <ThingActor {...props} spec={props.spec} />;
  const { id, pose, face, x, z, y = 0, cam, light } = props;
  const spec = props.spec;
  const at: V3 = [x, y, z];
  const pitch = Math.atan2(cam[1] - (y + 0.9), Math.hypot(cam[0] - x, cam[2] - z));
  const tilt = Math.min(0.75, Math.max(0, (pitch - 0.25) * 0.75));
  const tex = charTexture(id, spec, pose, face, lightSide(at, cam, light));
  return (
    <>
      <LitCard
        id={id}
        tex={tex}
        base={at}
        w={CARD_W / CARD_PX_PER_M}
        h={CARD_H / CARD_PX_PER_M}
        yOff={-(CARD_H - FOOT_Y) / CARD_PX_PER_M}
        cam={cam}
        tilt={tilt}
        texPx={[CARD_W * CARD_SCALE, CARD_H * CARD_SCALE]}
      />
      <mesh position={[x, 0.012, z]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={2}>
        <planeGeometry args={[0.85 * (spec.height ?? 1), 0.46 * (spec.height ?? 1)]} />
        <meshBasicMaterial map={poolTexture()} color="#1a0e38" transparent opacity={0.6} depthWrite={false} />
      </mesh>
    </>
  );
};

/** A painted thing: its own card size from the spec, the same lit card and a pool as wide as the thing. */
const ThingActor = ({ id, spec, x, z, y = 0, cam, light, thing, scale = 1 }: ActorProps & { spec: ThingSpec; cam: V3; light?: StageLight }) => {
  const s = thingOf(spec).spec;
  const card = thingCard(s);
  const at: V3 = [x, y, z];
  const k = scale;
  const mid = s.size.h_m * 0.6 * k;
  const pitch = Math.atan2(cam[1] - (y + mid), Math.hypot(cam[0] - x, cam[2] - z));
  const tilt = Math.min(0.75, Math.max(0, (pitch - 0.25) * 0.75));
  const tex = thingTexture(id, spec, thing ?? THING_REST, lightSide(at, cam, light), k === 1 ? 2 : Math.min(4, 2 * k), k === 1 ? 1 : 1 / k);
  const img = tex.image as HTMLCanvasElement;
  return (
    <>
      <LitCard
        id={id}
        tex={tex}
        base={at}
        w={(card.w / CARD_PX_PER_M) * k}
        h={(card.h / CARD_PX_PER_M) * k}
        yOff={(-(card.h - card.foot) / CARD_PX_PER_M) * k}
        cam={cam}
        tilt={tilt}
        texPx={[img.width, img.height]}
      />
      <mesh position={[x, 0.012, z]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={2}>
        <planeGeometry args={[(s.size.w_m * 1.1 + 0.2) * k, Math.min(1.4, 0.3 + 0.2 * s.size.w_m) * k]} />
        <meshBasicMaterial map={poolTexture()} color="#1a0e38" transparent opacity={0.6} depthWrite={false} />
      </mesh>
    </>
  );
};
