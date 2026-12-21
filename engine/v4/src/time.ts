/** The frame rates a reel can be rendered at (job.json "fps"); 30 is the default and gives the frames reels always had. */
export const FPS_CHOICES = [24, 30, 60, 120, 144] as const;
export type Fps = (typeof FPS_CHOICES)[number];

/** Seconds to whole frames at a frame rate. */
export const sec = (s: number, fps: number) => Math.round(s * fps);

/** A timing first tuned in frames at 30 fps, in frames at this rate: the same length in seconds (exactly n at 30). */
export const at30 = (n: number, fps: number) => sec(n / 30, fps);
