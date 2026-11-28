// Dust Devil: a wide, fast desert road with long sweeping bends and one S, driven anticlockwise.
// Control points are [x, y, width] in metres (x east, y south), driven in this order; the start line is at the first.
export default {
  id: "dustdevil", theme: "desert", laps: 3, seed: 37,
  points: [[0, 0, 18], [-80, 40, 18], [-90, 120, 18], [-40, 180, 18], [40, 190, 17], [80, 140, 16], [125, 105, 16], [175, 140, 17], [240, 160, 17], [285, 110, 17], [270, 40, 17], [210, -15, 18], [110, -25, 18]],
  pickups: [{ at: 0.12, lat: 0.5, kind: "cash" }, { at: 0.3, lat: -0.4, kind: "ammo" }, { at: 0.45, lat: 0.3, kind: "cash" }, { at: 0.58, lat: -0.5, kind: "repair" }, { at: 0.72, lat: 0.45, kind: "turbo" }, { at: 0.86, lat: -0.3, kind: "cash" }],
};
