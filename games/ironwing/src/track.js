// Where Europe's railway and coast run: pure functions of a map feature, a map position (m) and the level's
// seed, shared by the ground painter (render/regions/europe.js), the world (engine.js: a train follows the rails,
// gunboats keep to the sea) and the level generator (generate.js: a train only where a railway runs). No DOM, so
// Node tests can check them.
import { W } from "./config.js";
import { noise1, taper } from "./render/regions/common.js";

/** The railway's middle at map position m. */
export const railX = (seed, f, m) => f.x + noise1(seed + 9, m, 420) * 30;
/** A coast: x of the shoreline at m (the sea is on the coast's `side` of it). */
export function shoreX(seed, f, m) {
  const t = taper(m, f.from, f.to, 260), e = t * t * (3 - 2 * t);
  const reach = e * (f.w + noise1(seed + 31, m, 150) * 22 + noise1(seed + 32, m, 40) * 5);
  return f.side === "left" ? reach - 4 : W + 4 - reach;
}
/** How much open sea there is at m: the width between the field's edge and the shore (0 off the coast). */
export function seaWidth(seed, f, m) {
  if (m < f.from || m > f.to) return 0;
  const s = shoreX(seed, f, m);
  return Math.max(0, f.side === "left" ? s : W - s);
}
/** The railway that runs at m, or null. */
export const railAt = (features, m) => features.find((f) => f.type === "rail" && m >= f.from && m <= f.to) || null;
/** The coast with the most sea at m, or null. */
export function coastAt(seed, features, m) {
  let best = null, bw = 0;
  for (const f of features) if (f.type === "coast") { const w = seaWidth(seed, f, m); if (w > bw) { bw = w; best = f; } }
  return best;
}
