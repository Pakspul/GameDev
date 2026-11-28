// The North Pole's open water, as pure functions of the map: where a lead (a channel of open water along the
// map) runs and how wide it is at map position m. Shared by the painter (render/regions/northpole.js), the
// engine (an icebreaker sails along a lead) and the generator (it puts icebreakers only where there is water),
// so the ship you see and the water you see always agree. No DOM: the tests run this in Node.
//
// A lead: { type: "lead", from, to, x, w }: its middle wanders up to LEAD_SWAY from x + w/2, and its half-width
// breathes between 0.65 and 1 × w/2, narrowing to nothing over its last LEAD_RAMP units at each end.
import { hashUnit } from "../rng.js";

export const LEAD_SWAY = 24;
export const LEAD_RAMP = 140;
/** How far from a lead's ends an icebreaker keeps (the water is too narrow there). */
export const LEAD_KEEP = 150;

function noise1(seed, m, step) {
  const f = m / step, i = Math.floor(f), k = f - i, e = k * k * (3 - 2 * k);
  const a = hashUnit(seed, i) * 2 - 1, b = hashUnit(seed, i + 1) * 2 - 1;
  return a + (b - a) * e;
}
const clamp01 = (v) => Math.max(0, Math.min(1, v));

/** The middle of lead f at map position m (seed: the level's seed). */
export const leadX = (seed, f, m) => f.x + f.w / 2 + noise1(seed + 13 + f.from, m, 240) * LEAD_SWAY;
/** Half the lead's width at m (0 past its ends). */
export function leadHalf(seed, f, m) {
  const t = clamp01(Math.min(m - f.from, f.to - m) / LEAD_RAMP);
  return (f.w / 2) * (0.65 + 0.35 * noise1(seed + 17 + f.from, m, 110)) * Math.sqrt(t);
}
/** The lead an icebreaker can sail at map position m (not too near its ends), or null. */
export function leadAt(features, m) {
  for (const f of features) if (f.type === "lead" && m >= f.from + LEAD_KEEP && m <= f.to - LEAD_KEEP) return f;
  return null;
}
/** Where on the field there's water for a ship at m: the middle of a lead, or null. */
export function waterX(features, seed, m) {
  const f = leadAt(features, m);
  return f ? leadX(seed, f, m) : null;
}
