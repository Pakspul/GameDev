// Rustyard: laps of a scrapyard, between heaps of crushed cars. A gentle first track with one tight hairpin.
// Control points are [x, y, width] in metres (x east, y south), driven in this order; the start line is at the first.
export default {
  id: "rustyard", theme: "scrapyard", laps: 4, seed: 11,
  points: [[0, 0, 16], [70, -5, 16], [130, 0, 15], [175, 25, 14], [190, 70, 14], [175, 115, 14], [135, 125, 14], [116, 98, 13], [108, 60, 13], [101.6, 43.4, 13], [86, 37, 13], [70.4, 43.4, 13], [64, 60, 13], [56, 95, 13], [40, 122, 14], [-5, 128, 15], [-45, 105, 15], [-60, 60, 15], [-45, 20, 16]],
  pickups: [{ at: 0.12, lat: 0.5, kind: "cash" }, { at: 0.3, lat: -0.4, kind: "ammo" }, { at: 0.45, lat: 0.3, kind: "cash" }, { at: 0.58, lat: -0.5, kind: "repair" }, { at: 0.72, lat: 0.45, kind: "turbo" }, { at: 0.86, lat: -0.3, kind: "cash" }],
};
