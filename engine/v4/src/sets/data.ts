/** Plain numbers about each set, also read by the camera planner outside the browser: no imports here. */
export type Box = { min: [number, number, number]; max: [number, number, number] };
export type SetInfo = {
  /** The camera stays inside this box. */
  bounds: Box;
  /** Furniture the camera must not enter. */
  solids: Box[];
  /** The middle of what the set has to show (in the office: the empty chairs). */
  reveal: [number, number, number];
  /** Open sets: where story shots (cam/story.ts) may take the camera, high above the ground too. */
  openBounds?: Box;
};

export const SET_INFO: Record<string, SetInfo> = {
  office: {
    bounds: { min: [-4.4, 0.4, -0.9], max: [4.4, 2.6, 5.2] },
    solids: [{ min: [-4.6, 0, -4.9], max: [4.6, 1.4, -1.1] }],
    reveal: [0, 0.75, -2.4],
  },
  // the sofa
  living: {
    bounds: { min: [-4.4, 0.4, -0.9], max: [4.4, 2.2, 5.2] },
    solids: [{ min: [-4.6, 0, -4.5], max: [4.6, 1.9, -1.3] }],
    reveal: [0.1, 0.9, -3.4],
  },
  // the counter
  kitchen: {
    bounds: { min: [-4.2, 0.4, -0.9], max: [4.2, 2.2, 5.2] },
    solids: [{ min: [-4.4, 0, -4.2], max: [4.4, 2.2, -1.3] }],
    reveal: [0.2, 1.2, -3.8],
  },
  // the shops on the other side
  street: {
    bounds: { min: [-4.4, 0.4, -0.7], max: [4.4, 2.6, 6] },
    solids: [
      { min: [1.5, 0, -1.6], max: [2.95, 3.3, -1.1] }, // lamp, trash can
      { min: [-3.6, 0, -2.7], max: [-1.1, 3.7, -0.75] }, // tree
      { min: [-1.4, -0.2, -4], max: [2.1, 1.3, -2.3] }, // car
      { min: [-11, 0, -10], max: [12, 7, -6.2] },
    ],
    reveal: [0.4, 2, -5.9],
  },
  // the pond
  park: {
    bounds: { min: [-4.4, 0.4, -0.9], max: [4.4, 2.6, 6] },
    solids: [
      { min: [-1.2, 0, -2.7], max: [0.5, 1, -2.05] }, // bench
      { min: [1.5, 0, -2.3], max: [2.95, 3.3, -1.45] }, // lamp, trash can
      { min: [-4, 0, -4.3], max: [-1.5, 3.7, -1.7] }, // tree
      { min: [2, 0, -5.3], max: [4.7, 4, -2.6] }, // tree
    ],
    reveal: [0.9, 0.8, -5.8],
  },
  // the open field for story reels (sets/field.tsx): the classic shots stay near the stage line, story shots go anywhere
  field: {
    bounds: { min: [-12, 0.4, -12], max: [12, 2.6, 14] },
    solids: [],
    reveal: [0, 1.5, -5.5],
    openBounds: { min: [-80, 0.25, -80], max: [80, 30, 80] },
  },
};
