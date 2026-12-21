// node render.mjs <timeline.json> <out.mp4|png> [--still N] [--frames N] [--draft] [--half] [--gl vulkan|directx|opengl]
// Renders the silent picture of a sketch. Prints FRAME <n> per frame, like the Blender engine, and one GPU line.
import childProcess from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { syncBuiltinESMExports } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { FALLBACK_GL, GPU_LOG, NAMES, chromiumFor, glApi, gpuLines, isIntel, parseRenderer } from './gpuApi.mjs';

// Windows gives Chrome the slow Intel graphics. The flag that asks for the NVIDIA card is added where Chrome is started
// (before Remotion loads). Measured: 120 frames 36 s -> 25 s. More than 2 pages at once fills the card's 4 GB and is
// not faster. OpenGL (--gl opengl) still lands on the Intel card with it (measured).
const spawn = childProcess.spawn;
childProcess.spawn = (cmd, args, options) => {
  const chrome = /chrome[^\\/]*\.exe$/i.test(cmd);
  if (chrome && process.env.YF_SHOW_CHROME_ARGS) console.log('CHROME_ARGS ' + args.filter((a) => /^--use-(gl|angle|vulkan)/.test(a)).join(' '));
  return spawn(cmd, chrome ? ['--force_high_performance_gpu', ...args] : args, options);
};
syncBuiltinESMExports();
const { bundle } = await import('@remotion/bundler');
const { renderMedia, renderStill, selectComposition } = await import('@remotion/renderer');

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (n) => (args.includes(n) ? Number(args[args.indexOf(n) + 1]) : undefined);
const [src, out] = args;
const draft = args.includes('--draft');
const half = draft || args.includes('--half');
let api;
try {
  const gv = args.includes('--gl') ? args[args.indexOf('--gl') + 1] : undefined;
  if (args.includes('--gl') && (gv === undefined || gv.startsWith('--'))) throw new Error('--gl needs a value: vulkan, directx or opengl');
  api = glApi(gv);
} catch (e) {
  console.log(`Error: ${e.message}`);
  process.exit(2);
}
const inputProps = { timeline: JSON.parse(readFileSync(src, 'utf8')) };

// the graphics cards Windows lists, asked only when the Intel card drew (to know if an external one was skipped)
const adapters = () => {
  try {
    return childProcess.execFileSync('powershell', ['-NoProfile', '-Command', '(Get-CimInstance Win32_VideoController).Name'],
      { encoding: 'utf8', timeout: 15000, windowsHide: true }).split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
  } catch {
    return [];
  }
};

// the Chrome on the laptop draws on the GPU; without it Remotion downloads its own
const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
let told = false;
const browserFor = (a) => ({
  chromiumOptions: chromiumFor(a),
  timeoutInMilliseconds: 120000,
  ...(existsSync(chrome) ? { browserExecutable: chrome, chromeMode: 'chrome-for-testing' } : {}),
  onBrowserLog: (l) => {
    if (l.text.startsWith(GPU_LOG)) {
      if (told) return;
      told = true;
      const renderer = l.text.slice(GPU_LOG.length).trim();
      if (process.env.YF_SHOW_CHROME_ARGS) console.log('RENDERER ' + renderer);
      for (const line of gpuLines(a, renderer, a !== 'opengl' && isIntel(parseRenderer(renderer).card) ? adapters() : [])) console.log(line);
      return;
    }
    if (l.type === 'error' || /^(CHAR_FALLBACK|PROP_UNKNOWN|FX_UNKNOWN)/.test(l.text)) console.log(l.text.split('\n')[0]);
  },
});

const serveUrl = await bundle({ entryPoint: join(here, 'src', 'index.ts') });
const still = opt('--still');
let last = 0;
const render = async (a) => {
  const browser = browserFor(a);
  const composition = await selectComposition({ serveUrl, id: 'Sketch', inputProps, ...browser });
  if (still !== undefined) {
    await renderStill({ serveUrl, composition, inputProps, frame: Math.max(0, Math.min(composition.durationInFrames - 1, still)), imageFormat: /\.jpe?g$/.test(out) ? 'jpeg' : 'png', output: resolve(out), ...browser });
  } else {
    await renderMedia({
      serveUrl, composition, inputProps, codec: 'h264', muted: true, outputLocation: resolve(out), ...browser,
      frameRange: [0, Math.min(composition.durationInFrames, opt('--frames') ?? Infinity) - 1],
      imageFormat: half ? 'jpeg' : 'png', crf: half ? 23 : 12, scale: half ? 0.5 : 1, concurrency: 2, colorSpace: 'bt709',
      onProgress: ({ renderedFrames }) => { while (last < renderedFrames) console.log(`FRAME ${++last}`); },
    });
  }
};

try {
  await render(api);
} catch (e) {
  // the chosen API did not start (nothing drawn yet): one more try with DirectX 11
  // only a graphics start failure is retried; any other error (bad timeline, missing file...) stops as before
  const gpuFail = /webgl|context|gpu|angle|vulkan|opengl|d3d|direct3d|swiftshader/i.test(String(e?.message ?? e));
  if (api === FALLBACK_GL || last > 0 || told || !gpuFail) throw e;
  console.log(`GPU_FALLBACK ${NAMES[api]} did not start (${String(e?.message ?? e).split('\n')[0].slice(0, 200)}); trying again with ${NAMES[FALLBACK_GL]}`);
  await render(FALLBACK_GL);
}
