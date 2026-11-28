// Harbour Run: a long straight along the quay, then a twisty way back between the containers.
// Control points are [x, y, width] in metres (x east, y south), driven in this order; the start line is at the first.
export default {
  id: "harbour", theme: "docks", laps: 4, seed: 23,
  points: [[0, 0, 15], [110, 0, 15], [180, 0, 14], [220, 20, 13], [230, 60, 13], [205, 90, 13], [165, 80, 13], [128, 100, 13], [138, 140, 14], [130, 175, 14], [60, 170, 15], [0, 170, 15], [-50, 150, 15], [-62, 95, 14], [-50, 45, 14], [-28, 8, 15]],
  pickups: [{ at: 0.12, lat: 0.5, kind: "cash" }, { at: 0.3, lat: -0.4, kind: "ammo" }, { at: 0.45, lat: 0.3, kind: "cash" }, { at: 0.58, lat: -0.5, kind: "repair" }, { at: 0.72, lat: 0.45, kind: "turbo" }, { at: 0.86, lat: -0.3, kind: "cash" }],
};
