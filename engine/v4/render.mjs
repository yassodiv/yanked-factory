// node render.mjs <timeline.json> <out.mp4|png> [--still N] [--frames N] [--draft]
// Renders the silent picture of a sketch. Prints FRAME <n> per frame, like the Blender engine.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (n) => (args.includes(n) ? Number(args[args.indexOf(n) + 1]) : undefined);
const [src, out] = args;
const draft = args.includes('--draft');
const inputProps = { timeline: JSON.parse(readFileSync(src, 'utf8')) };

// the Chrome on the laptop draws on the GPU; without it Remotion downloads its own
const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const browser = {
  chromiumOptions: { gl: 'angle' },
  timeoutInMilliseconds: 120000,
  ...(existsSync(chrome) ? { browserExecutable: chrome, chromeMode: 'chrome-for-testing' } : {}),
  onBrowserLog: (l) => (l.type === 'error' || /^(CHAR_FALLBACK|PROP_UNKNOWN)/.test(l.text)) && console.log(l.text.split('\n')[0]),
};
const serveUrl = await bundle({ entryPoint: join(here, 'src', 'index.ts') });
const composition = await selectComposition({ serveUrl, id: 'Sketch', inputProps, ...browser });
const still = opt('--still');
if (still !== undefined) {
  await renderStill({ serveUrl, composition, inputProps, frame: still, output: resolve(out), ...browser });
} else {
  let last = 0;
  await renderMedia({
    serveUrl, composition, inputProps, codec: 'h264', muted: true, outputLocation: resolve(out), ...browser,
    frameRange: [0, Math.min(composition.durationInFrames, opt('--frames') ?? Infinity) - 1],
    imageFormat: draft ? 'jpeg' : 'png', crf: draft ? 23 : 12, scale: draft ? 0.5 : 1, concurrency: 2, colorSpace: 'bt709',
    onProgress: ({ renderedFrames }) => { while (last < renderedFrames) console.log(`FRAME ${++last}`); },
  });
}
