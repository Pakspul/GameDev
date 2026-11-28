// Neon Mile: city blocks at night, square corners and short straights.
// Control points are [x, y, width] in metres (x east, y south), driven in this order; the start line is at the first.
export default {
  id: "neonmile", theme: "city", laps: 4, seed: 41,
  points: [[0, 0, 13], [90, 0, 13], [130, 0, 13], [150, 20, 13], [150, 70, 13], [170, 90, 13], [230, 90, 13], [250, 110, 13], [250, 160, 13], [230, 180, 13], [110, 180, 13], [90, 160, 13], [90, 130, 13], [70, 110, 13], [20, 110, 13], [0, 90, 13], [-20, 70, 13], [-20, 20, 13]],
  pickups: [{ at: 0.12, lat: 0.5, kind: "cash" }, { at: 0.3, lat: -0.4, kind: "ammo" }, { at: 0.45, lat: 0.3, kind: "cash" }, { at: 0.58, lat: -0.5, kind: "repair" }, { at: 0.72, lat: 0.45, kind: "turbo" }, { at: 0.86, lat: -0.3, kind: "cash" }],
};
