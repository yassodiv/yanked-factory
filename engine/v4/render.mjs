// node render.mjs <timeline.json> <out.mp4|png> [--still N] [--frames N] [--draft] [--half]
// Renders the silent picture of a sketch. Prints FRAME <n> per frame, like the Blender engine.
import childProcess from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { syncBuiltinESMExports } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Windows gives Chrome the slow Intel graphics. Remotion has no option for extra Chrome flags, so the one that asks
// for the NVIDIA card is added where Chrome is started (before Remotion loads). Measured: 120 frames 36 s -> 25 s.
// More than 2 pages at once fills the card's 4 GB and is not faster.
const spawn = childProcess.spawn;
childProcess.spawn = (cmd, args, options) =>
  spawn(cmd, /chrome[^\\/]*\.exe$/i.test(cmd) ? ['--force_high_performance_gpu', ...args] : args, options);
syncBuiltinESMExports();
const { bundle } = await import('@remotion/bundler');
const { renderMedia, renderStill, selectComposition } = await import('@remotion/renderer');

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (n) => (args.includes(n) ? Number(args[args.indexOf(n) + 1]) : undefined);
const [src, out] = args;
const draft = args.includes('--draft');
const half = draft || args.includes('--half');
const inputProps = { timeline: JSON.parse(readFileSync(src, 'utf8')) };

// the Chrome on the laptop draws on the GPU; without it Remotion downloads its own
const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const browser = {
  chromiumOptions: { gl: 'angle' },
  timeoutInMilliseconds: 120000,
  ...(existsSync(chrome) ? { browserExecutable: chrome, chromeMode: 'chrome-for-testing' } : {}),
  onBrowserLog: (l) => (l.type === 'error' || /^(CHAR_FALLBACK|PROP_UNKNOWN|FX_UNKNOWN)/.test(l.text)) && console.log(l.text.split('\n')[0]),
};
const serveUrl = await bundle({ entryPoint: join(here, 'src', 'index.ts') });
const composition = await selectComposition({ serveUrl, id: 'Sketch', inputProps, ...browser });
const still = opt('--still');
if (still !== undefined) {
  await renderStill({ serveUrl, composition, inputProps, frame: Math.max(0, Math.min(composition.durationInFrames - 1, still)), imageFormat: /\.jpe?g$/.test(out) ? 'jpeg' : 'png', output: resolve(out), ...browser });
} else {
  let last = 0;
  await renderMedia({
    serveUrl, composition, inputProps, codec: 'h264', muted: true, outputLocation: resolve(out), ...browser,
    frameRange: [0, Math.min(composition.durationInFrames, opt('--frames') ?? Infinity) - 1],
    imageFormat: half ? 'jpeg' : 'png', crf: half ? 23 : 12, scale: half ? 0.5 : 1, concurrency: 2, colorSpace: 'bt709',
    onProgress: ({ renderedFrames }) => { while (last < renderedFrames) console.log(`FRAME ${++last}`); },
  });
}
