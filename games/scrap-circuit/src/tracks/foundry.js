// Foundry: a short, tight track through a factory yard. Four laps, lots of corners.
// Control points are [x, y, width] in metres (x east, y south), driven in this order; the start line is at the first.
export default {
  id: "foundry", theme: "factory", laps: 4, seed: 53,
  points: [[0, 0, 14], [80, 0, 14], [120, 15, 13], [130, 50, 13], [105, 75, 13], [70, 70, 12], [45, 90, 12], [60, 120, 13], [110, 130, 13], [150, 150, 13], [140, 185, 13], [90, 195, 13], [20, 190, 13], [-30, 170, 13], [-45, 120, 13], [-20, 80, 13], [-40, 40, 13], [-30, 10, 14]],
  pickups: [{ at: 0.12, lat: 0.5, kind: "cash" }, { at: 0.3, lat: -0.4, kind: "ammo" }, { at: 0.45, lat: 0.3, kind: "cash" }, { at: 0.58, lat: -0.5, kind: "repair" }, { at: 0.72, lat: 0.45, kind: "turbo" }, { at: 0.86, lat: -0.3, kind: "cash" }],
};
