// The graphics API Chrome draws the frames with (a laptop setting, not part of the reel: the picture is the same,
// Vulkan vs DirectX SSIM 0.994). job.json "gl" -> sketch.py -> render.mjs --gl <api>.
// Measured on this laptop (RTX 2050 + Intel UHD, Chrome 159): Vulkan and DirectX 11 draw on the RTX with
// --force_high_performance_gpu; OpenGL (ANGLE's GL backend) always draws on the Intel card.

export const GL_APIS = ['vulkan', 'directx', 'opengl'];
export const DEFAULT_GL = 'vulkan';
export const FALLBACK_GL = 'directx';
export const NAMES = { vulkan: 'Vulkan', directx: 'DirectX', opengl: 'OpenGL' };
/** The page prints this once with the WebGL renderer string (src/Stage.tsx). */
export const GPU_LOG = 'GPU_RENDERER ';

/** The API from the command line value: missing = vulkan; anything else is an error. */
export const glApi = (v) => {
  if (v === undefined || v === null || v === '') return DEFAULT_GL;
  const s = String(v).toLowerCase();
  if (!GL_APIS.includes(s)) throw new Error(`Graphics API '${v}' is not known: use ${GL_APIS.join(', ')}`);
  return s;
};

/** Remotion chromiumOptions for an API. 'angle' = Chrome's default ANGLE backend, D3D11 on Windows. For OpenGL the
 * ANGLE backend is switched with Remotion's flags option, which removes any other --use-angle and adds this one, so
 * Chrome gets exactly one. */
export const chromiumFor = (api) =>
  api === 'vulkan' ? { gl: 'vulkan' } : api === 'opengl' ? { gl: 'angle', flags: { 'use-angle': 'gl' } } : { gl: 'angle' };

/** Card and API from the WebGL UNMASKED_RENDERER string, e.g.
 *  ANGLE (NVIDIA, Vulkan 1.4.341 (NVIDIA GeForce RTX 2050 (0x000025A9)), NVIDIA)
 *  ANGLE (NVIDIA, NVIDIA GeForce RTX 2050 (0x000025A9) Direct3D11 vs_5_0 ps_5_0, D3D11)
 *  ANGLE (Intel, Intel(R) UHD Graphics (0x00009A68) OpenGL 4.5, OpenGL 4.5.0 - Build ...) */
export const parseRenderer = (s) => {
  const r = String(s ?? '');
  const api = /swiftshader/i.test(r) ? 'SwiftShader (CPU)' : /vulkan/i.test(r) ? 'Vulkan' : /direct3d|d3d11|d3d9/i.test(r) ? 'DirectX' : /opengl/i.test(r) ? 'OpenGL' : 'unknown API';
  const m = r.match(/^ANGLE \(([^,]*),\s*(.*)\)$/);
  let card = m ? m[2] : r;
  const vk = card.match(/^Vulkan [\d.]+ \((.*)\)/);
  if (vk) card = vk[1];
  card = card.replace(/\s*\(0x[0-9a-f]+\).*$/i, '').replace(/\s+(Direct3D|OpenGL|D3D).*$/i, '').replace(/,.*$/, '').trim();
  card = card.replace(/^(\S+)\s+\1\b/i, '$1'); // Vulkan says "NVIDIA NVIDIA GeForce RTX 2050"
  return { card: card || r || 'unknown card', api };
};

export const isIntel = (card) => /intel/i.test(card);
/** Chrome's software drawing: SwiftShader, or Windows' WARP ("Microsoft Basic Render Driver", seen when ANGLE was given
 * a backend that does not exist). */
export const isSoftware = (renderer) => /swiftshader|basic render|\bwarp\b|llvmpipe/i.test(String(renderer ?? ''));
export const isDiscrete = (name) => /nvidia|geforce|quadro|rtx|radeon rx|\bamd\b/i.test(name) && !/intel/i.test(name);

/** The render log lines for the renderer string: the GPU line and, when Vulkan/DirectX were asked for but the Intel
 * card drew while an external card is there, a warning. */
export const gpuLines = (api, renderer, adapters = []) => {
  const { card, api: used } = parseRenderer(renderer);
  const lines = [`GPU ${card} (${used})`];
  if (api !== 'opengl' && isIntel(card)) {
    const ext = adapters.find(isDiscrete);
    if (ext) lines.push(`WARNING: ${NAMES[api]} was asked for but the built-in ${card} drew the frames, not the ${ext}`);
  }
  if (used !== 'SwiftShader (CPU)' && used !== 'unknown API' && used !== NAMES[api]) lines.push(`WARNING: ${NAMES[api]} was asked for but Chrome drew with ${used}`);
  if (isSoftware(renderer)) lines.push(`WARNING: Chrome drew on the CPU (${card}), not on a graphics card: slow`);
  return lines;
};
