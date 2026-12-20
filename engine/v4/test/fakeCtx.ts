/** A 2D context that accepts every call and remembers the fill colours and the calls it was given. */
export const fakeCtx = () => {
  const fills: unknown[] = [];
  const calls: string[] = [];
  const ctx = new Proxy({} as Record<string, unknown>, {
    get: (t, k: string) =>
      k in t
        ? t[k]
        : (...a: unknown[]) => {
            calls.push(`${k}(${a.join()})`);
            if (a.some((v) => typeof v === 'number' && !Number.isFinite(v))) throw new Error(`${k}(${a.join()})`);
            return k.startsWith('create') ? { addColorStop: () => {} } : undefined;
          },
    set: (t, k: string, v) => {
      if (k === 'fillStyle') fills.push(v);
      t[k] = v;
      return true;
    },
  }) as unknown as CanvasRenderingContext2D;
  return { ctx, fills, calls };
};
