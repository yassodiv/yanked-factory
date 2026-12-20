import type { CardLight } from './lightkit';

/** Light per time of day: hemisphere fill of the set, violet ambient on the cards, how bright faces read, glow. */
export type Preset = {
  hemi: [sky: string, ground: string, strength: number];
  amb: string;
  ambI: number;
  level: number;
  bloom: number;
};
export type PresetName = 'lamp' | 'day' | 'dusk' | 'night';

export const LIGHT_PRESETS: Record<PresetName, Preset> = {
  lamp: { hemi: ['#5258e8', '#3a2470', 0.5], amb: '#6e6cff', ambI: 0.055, level: 1.65, bloom: 0.42 },
  day: { hemi: ['#8c98ff', '#6a588c', 1], amb: '#dcdcff', ambI: 0.5, level: 1.3, bloom: 0.14 },
  dusk: { hemi: ['#8c98ff', '#6a588c', 1], amb: '#a89cff', ambI: 0.3, level: 1.15, bloom: 0.42 },
  night: { hemi: ['#3a48c0', '#1e1436', 0.5], amb: '#c0b4f0', ambI: 0.14, level: 0.75, bloom: 0.42 },
};

export const MOOD_TO_PRESET: Record<string, PresetName> = {
  indoor_warm: 'lamp', indoor_cool: 'lamp', day: 'day', morning: 'day', overcast: 'day', golden: 'dusk', storm: 'dusk', night: 'night',
};

/** A lamp (pos) or the sun (dir). `shadow` = it also throws the set's shadows; `cardOnly` = lights only the characters. */
export type StageLight = CardLight & { shadow?: boolean; cardOnly?: boolean };
