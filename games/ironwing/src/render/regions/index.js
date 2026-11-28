// Every region's ground painter, by region id. A painter is a class:
//
//   new Painter(seed, features)   the level's seed and its map.features (each { type, from, to, … })
//   painter.paint(c, m0, m1)      paint the ground for map positions [m0, m1) into c, which is already in
//                                 field units with y = m1 − m (so m1 is at the top of the strip)
//   Painter.FEATURES              the feature types it can draw (levels/ground.js makes only these)
//   Painter.TINT (optional)       a colour the clouds are tinted with in this region
//   Painter.WEATHER (optional)    what falls over the field in this region ("snow"), drawn by render.js
//
// Painters only draw. They keep no state between strips other than what they compute from the seed, so any
// strip can be painted in any order. Terrain (../background.js) caches the strips; decals painted on top of
// a strip after the painter (wrecks, craters) are Terrain's business, not the painter's.
import { SaharaGround } from "./sahara.js";
import { EuropeGround } from "./europe.js";
import { MountainsGround } from "./mountains.js";
import { NorthPoleGround } from "./northpole.js";

export const GROUNDS = { sahara: SaharaGround, europe: EuropeGround, mountains: MountainsGround, northpole: NorthPoleGround };

/** What falls over the field in a region ("snow"), or null. */
export const weatherOf = (region) => (GROUNDS[region] && GROUNDS[region].WEATHER) || null;

/** The painter for a region (the Sahara for a level without one). */
export function groundPainter(region, seed, features) {
  const P = GROUNDS[region] || GROUNDS.sahara;
  return new P(seed, features);
}
