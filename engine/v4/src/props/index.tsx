import type { ReactNode } from 'react';
import type { Timeline } from '../timeline';
import { Armchair, Chair, CoffeeTable, Door, FloorLamp, Fridge, Plant, Sofa, Table, Tv } from './furniture';
import { Block, Tube } from './kit';
import { Bench, Bush, BusStop, Car, Rock, Sign, StreetLamp, TrafficCone, TrashCan, Tree } from './outdoor';
import { BoxStack, Crate, Crowd, MoneyPile } from './things';

/** What a job may say about a prop besides its place. Every prop stands on y = 0 and faces the camera. */
export type Look = { color?: string; text?: string; n?: number };

const OfficeChair = ({ color = '#f2a233' }: Look) => (
  <>
    {[0, 1, 2, 3, 4].map((i) => {
      const a = (i / 5) * Math.PI * 2 + 0.3;
      return (
        <group key={i} rotation={[0, a, 0]}>
          <Block at={[0.15, 0.07, 0]} size={[0.3, 0.035, 0.05]} color="#262a45" rough={0.35} metal={0.6} />
          <mesh position={[0.29, 0.035, 0]} castShadow>
            <sphereGeometry args={[0.035, 16, 12]} />
            <meshStandardMaterial color="#1a1c30" roughness={0.4} />
          </mesh>
        </group>
      );
    })}
    <Tube at={[0, 0.25, 0]} r={0.03} h={0.34} color="#3a3f63" metal={0.7} rough={0.3} />
    <Block at={[0, 0.46, 0]} size={[0.52, 0.11, 0.5]} r={0.05} color={color} rough={0.75} />
    <Block at={[0, 0.62, -0.26]} size={[0.07, 0.34, 0.04]} color="#262a45" rough={0.35} />
    <Block at={[0, 0.95, -0.25]} size={[0.48, 0.52, 0.09]} r={0.045} rot={[-0.1, 0, 0]} color={color} rough={0.75} />
    {[-1, 1].map((s) => (
      <group key={s}>
        <Block at={[s * 0.29, 0.58, -0.02]} size={[0.035, 0.2, 0.04]} color="#262a45" />
        <Block at={[s * 0.29, 0.69, 0]} size={[0.07, 0.04, 0.3]} r={0.02} color="#262a45" />
      </group>
    ))}
  </>
);

export const PROPS: Record<string, (p: Look) => ReactNode> = {
  office_chair: OfficeChair, sofa: Sofa, armchair: Armchair, coffee_table: CoffeeTable, table: Table, chair: Chair, tv: Tv, fridge: Fridge, door: Door,
  plant: Plant, floor_lamp: FloorLamp, bench: Bench, street_lamp: StreetLamp, car: Car, bus_stop: BusStop, sign: Sign, crate: Crate, box_stack: BoxStack,
  trash_can: TrashCan, traffic_cone: TrafficCone, tree: Tree, bush: Bush, rock: Rock, money_pile: MoneyPile, crowd: Crowd,
};

const reported = new Set<string>();

/** The sketch's own props. Job y points away from the camera, so it becomes -z. */
export const Props = ({ list }: { list: Timeline['props'] }) => (
  <>
    {list.map((p, i) => {
      const One = PROPS[p.name];
      const { text, n } = p as Look;
      if (!One) {
        if (!reported.has(p.name)) console.log(`PROP_UNKNOWN ${p.name}`);
        reported.add(p.name);
        return null;
      }
      return (
        <group key={i} position={[p.x ?? 0, 0, -(p.y ?? 2)]} rotation={[0, ((p.rot ?? 0) * Math.PI) / 180, 0]} scale={p.scale ?? 1}>
          <One color={p.color} text={text} n={n} />
        </group>
      );
    })}
  </>
);
