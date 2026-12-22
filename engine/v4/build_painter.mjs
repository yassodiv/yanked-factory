// Puts the engine's character painter into the app: bundles src/tools/appPainter.ts and writes it between the
// painter marks in app/index.html. Run after any change in src/char, from any folder: node engine/v4/build_painter.mjs  (--check only compares)
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';

const at = (p) => fileURLToPath(new URL(p, import.meta.url));
const APP = at('../../app/index.html');
const START = '/* PAINTER START: made by engine/v4/build_painter.mjs from engine/v4/src/char, do not edit here */';
const END = '/* PAINTER END */';

const out = await build({
  absWorkingDir: at('../../'), // esbuild writes paths relative to this in comments: the same bundle from any folder
  entryPoints: [at('src/tools/appPainter.ts')],
  bundle: true, write: false, format: 'iife', globalName: 'YFPaint', target: 'es2022', charset: 'utf8', legalComments: 'none',
});
const js = out.outputFiles[0].text.trim();
if (/<\/script/i.test(js)) throw new Error('the bundle would close its own script tag');
const page = readFileSync(APP, 'utf8');
const a = page.indexOf(START);
const b = page.indexOf(END);
if (a < 0 || b < a) throw new Error('painter marks not found in app/index.html');
const next = `${page.slice(0, a + START.length)}\n${js}\n${page.slice(b)}`;
const same = next === page;
if (process.argv.includes('--check')) {
  console.log(same ? 'app painter is up to date' : 'app painter is OLD: run node engine/v4/build_painter.mjs');
  process.exit(same ? 0 : 1);
}
if (!same) writeFileSync(APP, next);
console.log(`painter ${(js.length / 1024).toFixed(0)} KB ${same ? 'already in' : 'written to'} the app`);
