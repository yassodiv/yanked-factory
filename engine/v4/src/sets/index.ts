import type { ReactNode } from 'react';
import { MOOD_TO_PRESET, type PresetName, type StageLight } from '../light/kit';
import { Kitchen, kitchenLights } from './kitchen';
import { Living, livingLights } from './living';
import { Office, officeLights } from './office';
import { ParkDay, parkDayLights, ParkDusk, parkDuskLights, ParkNight, parkNightLights } from './park';
import { StreetDay, streetDayLights, StreetDusk, streetDuskLights, StreetNight, streetNightLights } from './street';

export type SetDef = { Build: () => ReactNode; lights: StageLight[]; floors: string[]; probe: [number, number, number]; background: string; preset: PresetName };

const streetDay: SetDef = { Build: StreetDay, lights: streetDayLights, floors: [], probe: [0, 1.4, -1], background: '#1d6fe0', preset: 'day' };
const streetDusk: SetDef = { ...streetDay, Build: StreetDusk, lights: streetDuskLights, background: '#2a2480', preset: 'dusk' };
const streetNight: SetDef = { ...streetDay, Build: StreetNight, lights: streetNightLights, background: '#0b1048', preset: 'night' };
const parkDay: SetDef = { Build: ParkDay, lights: parkDayLights, floors: [], probe: [0.9, 0.6, -5], background: '#1d6fe0', preset: 'day' };
const parkDusk: SetDef = { ...parkDay, Build: ParkDusk, lights: parkDuskLights, background: '#2a2480', preset: 'dusk' };
const parkNight: SetDef = { ...parkDay, Build: ParkNight, lights: parkNightLights, background: '#0b1048', preset: 'night' };

/** Every set in the light it looks best in. */
export const SETS: Record<string, SetDef> = {
  office: { Build: Office, lights: officeLights, floors: ['officeFloor'], probe: [0, 1.2, 0], background: '#191433', preset: 'lamp' },
  living: { Build: Living, lights: livingLights, floors: ['livingFloor'], probe: [0, 1.2, 0], background: '#1d1238', preset: 'lamp' },
  kitchen: { Build: Kitchen, lights: kitchenLights, floors: ['kitchenFloor'], probe: [0, 1.2, 0], background: '#1a1f3d', preset: 'lamp' },
  street: streetDusk,
  park: parkDay,
};

/** Outdoor sets at another time of day. */
const AT_TIME: Record<string, Partial<Record<PresetName, SetDef>>> = {
  street: { day: streetDay, night: streetNight },
  park: { dusk: parkDusk, night: parkNight },
};

/** Without a mood the set comes in its best light. */
export const setFor = (name: string, mood = ''): SetDef => {
  const s = SETS[name];
  if (!s) throw new Error(`Engine v4 has no set "${name}" yet (it has: ${Object.keys(SETS).join(', ')})`);
  return AT_TIME[name]?.[MOOD_TO_PRESET[mood]] ?? s;
};
