/** Plain numbers about each set, also read by the camera planner outside the browser: no imports here. */
export type Box = { min: [number, number, number]; max: [number, number, number] };
export type SetInfo = {
  /** The camera stays inside this box. */
  bounds: Box;
  /** Furniture the camera must not enter. */
  solids: Box[];
  /** The middle of what the set has to show (here: the empty chairs). */
  reveal: [number, number, number];
};

export const SET_INFO: Record<string, SetInfo> = {
  office: {
    bounds: { min: [-4.4, 0.4, -0.9], max: [4.4, 2.6, 5.2] },
    solids: [{ min: [-4.6, 0, -4.9], max: [4.6, 1.4, -1.1] }],
    reveal: [0, 0.75, -2.4],
  },
};
