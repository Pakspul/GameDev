// Icebreak: a frozen lake. Wide and flowing, but the tyres have far less grip.
// Control points are [x, y, width] in metres (x east, y south), driven in this order; the start line is at the first.
export default {
  id: "icebreak", theme: "ice", laps: 3, seed: 67,
  points: [[0, 0, 18], [-50, 20, 18], [-85, 75, 18], [-60, 135, 18], [0, 160, 18], [55, 140, 17], [95, 95, 16], [140, 85, 16], [175, 130, 17], [235, 125, 18], [250, 60, 18], [200, 5, 18], [100, -10, 18]],
  pickups: [{ at: 0.12, lat: 0.5, kind: "cash" }, { at: 0.3, lat: -0.4, kind: "ammo" }, { at: 0.45, lat: 0.3, kind: "cash" }, { at: 0.58, lat: -0.5, kind: "repair" }, { at: 0.72, lat: 0.45, kind: "turbo" }, { at: 0.86, lat: -0.3, kind: "cash" }],
};
