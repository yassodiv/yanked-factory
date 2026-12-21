// Types for gpuApi.mjs (render.mjs runs it as plain JavaScript; the vitest tests import it from TypeScript).
export type GlApi = 'vulkan' | 'directx' | 'opengl';
export const GL_APIS: GlApi[];
export const DEFAULT_GL: GlApi;
export const FALLBACK_GL: GlApi;
export const NAMES: Record<GlApi, string>;
export const GPU_LOG: string;
export function glApi(v: unknown): GlApi;
export function chromiumFor(api: GlApi): { gl: 'vulkan' | 'angle'; flags?: Record<string, string> };
export function parseRenderer(s: string): { card: string; api: string };
export function isIntel(card: string): boolean;
export function isSoftware(renderer: string): boolean;
export function isDiscrete(name: string): boolean;
export function gpuLines(api: GlApi, renderer: string, adapters?: string[]): string[];
