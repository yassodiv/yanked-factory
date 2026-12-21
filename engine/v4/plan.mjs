// node plan.mjs <timeline.json> <plan.json>: the camera plan, and when its fast moves need a whoosh
import { readFileSync, writeFileSync } from 'node:fs';
import { planCamera } from './src/cam/plan.ts';
import { SET_INFO } from './src/sets/data.ts';

const [src, out] = process.argv.slice(2);
const timeline = JSON.parse(readFileSync(src, 'utf8'));
const info = SET_INFO[timeline.set];
if (!info) throw new Error(`Engine v4 has no set "${timeline.set}" yet (it has: ${Object.keys(SET_INFO).join(', ')})`);
const shots = planCamera(timeline, info);
writeFileSync(out, JSON.stringify({ shots, whoosh: shots.filter((s) => s.fast).map((s) => s.f0 / (timeline.fps ?? 30)) }));
for (const s of shots) console.log(`SHOT ${s.f0}-${s.f1} ${s.name}`);
