/** Also read by the planners outside the browser: no imports here. */
export const MOODS = [
  'neutral', 'happy', 'laugh', 'sad', 'angry', 'rage', 'scared', 'shock', 'surprised', 'smug', 'confused', 'tired',
  'embarrassed', 'worried', 'greedy', 'wink', 'squint', 'sob', 'bored',
] as const;
export type Mood = (typeof MOODS)[number];

/** The faces the app offers today. */
export const FACE_ALIAS: Record<string, Mood> = {
  neutral: 'neutral', happy: 'happy', laugh: 'laugh', sad: 'sad', angry: 'angry', scared: 'scared',
  surprised: 'surprised', smug: 'smug', confused: 'confused', tired: 'tired', embarrassed: 'embarrassed',
};

export const moodFor = (face: string | null | undefined): Mood =>
  FACE_ALIAS[face ?? ''] ?? MOODS.find((m) => m === face) ?? 'neutral';
