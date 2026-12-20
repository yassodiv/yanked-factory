import type { ReactNode } from 'react';
import type { StageLight } from '../light/kit';
import { Office, officeLights } from './office';

export type SetDef = { Build: () => ReactNode; lights: StageLight[]; floors: string[]; probe: [number, number, number]; background: string };

export const SETS: Record<string, SetDef> = {
  office: { Build: Office, lights: officeLights, floors: ['officeFloor'], probe: [0, 1.2, 0], background: '#191433' },
};

export const setFor = (name: string): SetDef => {
  const s = SETS[name];
  if (!s) throw new Error(`Engine v4 has no set "${name}" yet (it has: ${Object.keys(SETS).join(', ')})`);
  return s;
};
