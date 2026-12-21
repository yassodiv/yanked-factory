import { describe, expect, test } from 'vitest';
import { chromiumFor, glApi, gpuLines, parseRenderer } from '../gpuApi.mjs';

// real WebGL renderer strings measured on the laptop (Chrome 159, 2026-12-21)
const VK = 'ANGLE (NVIDIA, Vulkan 1.4.341 (NVIDIA NVIDIA GeForce RTX 2050 (0x000025ED)), NVIDIA)';
const DX = 'ANGLE (NVIDIA, NVIDIA GeForce RTX 2050 (0x000025ED) Direct3D11 vs_5_0 ps_5_0, D3D11)';
const GL = 'ANGLE (Intel, Intel(R) UHD Graphics, OpenGL 4.5.0)';
const DX_INTEL = 'ANGLE (Intel, Intel(R) UHD Graphics (0x000046A3) Direct3D11 vs_5_0 ps_5_0, D3D11)';
const WARP = 'ANGLE (Microsoft, Microsoft Basic Render Driver (0x0000008C) Direct3D11 vs_5_0 ps_5_0, D3D11)';
const CARDS = ['Intel(R) UHD Graphics', 'NVIDIA GeForce RTX 2050'];

describe('graphics API choice', () => {
  test('missing = vulkan; known values pass; unknown is an error', () => {
    expect(glApi(undefined)).toBe('vulkan');
    expect(glApi('')).toBe('vulkan');
    expect(glApi('DirectX')).toBe('directx');
    expect(glApi('opengl')).toBe('opengl');
    expect(() => glApi('metal')).toThrow(/not known/);
  });

  test('Chrome options: vulkan, DirectX = ANGLE default (D3D11), OpenGL = ANGLE with exactly one use-angle=gl', () => {
    expect(chromiumFor('vulkan')).toEqual({ gl: 'vulkan' });
    expect(chromiumFor('directx')).toEqual({ gl: 'angle' });
    expect(chromiumFor('opengl')).toEqual({ gl: 'angle', flags: { 'use-angle': 'gl' } });
  });

  test('card and API from the renderer string', () => {
    expect(parseRenderer(VK)).toEqual({ card: 'NVIDIA GeForce RTX 2050', api: 'Vulkan' });
    expect(parseRenderer(DX)).toEqual({ card: 'NVIDIA GeForce RTX 2050', api: 'DirectX' });
    expect(parseRenderer(GL)).toEqual({ card: 'Intel(R) UHD Graphics', api: 'OpenGL' });
  });

  test('log lines: one GPU line; warnings only for Intel with an NVIDIA card, a different API, or the CPU', () => {
    expect(gpuLines('vulkan', VK, CARDS)).toEqual(['GPU NVIDIA GeForce RTX 2050 (Vulkan)']);
    expect(gpuLines('opengl', GL, CARDS)).toEqual(['GPU Intel(R) UHD Graphics (OpenGL)']);
    const intel = gpuLines('directx', DX_INTEL, CARDS);
    expect(intel[0]).toBe('GPU Intel(R) UHD Graphics (DirectX)');
    expect(intel[1]).toMatch(/^WARNING: DirectX .* built-in Intel\(R\) UHD Graphics .* NVIDIA GeForce RTX 2050/);
    expect(gpuLines('directx', DX_INTEL, ['Intel(R) UHD Graphics'])).toHaveLength(1); // no external card: fine
    expect(gpuLines('vulkan', DX, CARDS)[1]).toMatch(/Vulkan was asked for but Chrome drew with DirectX/);
    expect(gpuLines('directx', WARP, CARDS).some((l) => /CPU/.test(l))).toBe(true);
  });
});
