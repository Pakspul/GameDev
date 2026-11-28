// "Just the ground": a long level with no enemies, made from a region's own mix of map features and a
// seed, so a region's look can be judged in the level selector before any level for it exists. The same
// region and seed give the same ground every time. One maker per region whose ground can be drawn
// (render/background.js); a region without one can't be flown yet.
import { W } from "../config.js";
import { rng } from "../rng.js";

/** How far "just the ground" goes: about 18 minutes at the normal scroll speed. */
export const GROUND_LENGTH = 40000;

const round = Math.round;

/** The desert: roads that come and go, and between stretches of sand one big piece at a time
 *  (salt flats, a mesa, a canyon, a base, a river to cross, a dry riverbed). r: a seeded rng. */
function sahara(r, length) {
  const out = [];
  for (let m = 300 + r.int(500); m < length - 600;) {
    const len = r.range(900, 3200);
    out.push({ type: "road", from: round(m), to: round(Math.min(length - 100, m + len)), x: round(r.range(50, W - 50)) });
    m += len + r.range(200, 1400);
  }
  // The big pieces come from a shuffled deck, so every kind shows up every few thousand units.
  const DECK = ["flats", "mesa", "canyon", "canyon", "base", "base", "river", "dry"];
  let deck = [];
  for (let m = 500 + r.int(400); m < length - 800;) {
    if (!deck.length) { deck = DECK.slice(); for (let i = deck.length - 1; i > 0; i--) { const j = r.int(i + 1); [deck[i], deck[j]] = [deck[j], deck[i]]; } }
    const k = deck.pop();
    let f;
    if (k === "flats") f = { type: "flats", len: r.range(1200, 2200) };
    else if (k === "mesa") f = { type: "mesa", len: r.range(1200, 2200) };
    else if (k === "canyon") { const w = round(r.range(130, 300)); f = { type: "canyon", len: r.range(500, 1600), x: round(r.range(20, W - w - 20)), w }; }
    else if (k === "base") { const w = round(r.range(140, 320)); f = { type: "base", len: r.range(300, 650), x: round(r.range(10, W - w - 10)), w }; }
    else if (k === "river") f = { type: "river", len: r.range(250, 330) };
    else f = { type: "river", len: r.range(1200, 2600), x: round(r.range(40, W - 160)), w: 120, dry: true };
    const { len, ...rest } = f;
    out.push({ ...rest, from: round(m), to: round(m + len) });
    m += len + r.range(250, 800);
  }
  return out.sort((a, b) => a.from - b.from);
}

export const GROUND = { sahara };

/** The ground-only level for a region ({ id, world }), or null if its ground can't be drawn yet. */
export function groundLevel(region, seed = 1) {
  const make = GROUND[region.id];
  if (!make) return null;
  const s = (seed * 7919 + region.id.length * 104729) >>> 0;
  return {
    id: "ground-" + region.id, world: region.world, region: region.id, ground: true,
    length: GROUND_LENGTH, hp: 1, pay: 1, fire: 1, seed: s, boss: null,
    map: { features: make(rng(s), GROUND_LENGTH) }, script: [],
  };
}
