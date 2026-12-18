// An autoplayer for Skyloop, for the balance simulation and the tests: it plays the way an attentive player
// would. Each time it looks at the apron (every `every` seconds) it taps a balloon if one is up, opens crates, merges every pair it can
// (highest first), uses turbo when it's ready, buys the Buy button's plane while it can afford one, and
// scraps the lowest plane when the apron is full with nothing to merge.
import { CONFIG } from "./config.js";

/** One look at the apron: do everything worth doing now. */
export function act(sky) {
  if (sky.balloon) sky.pop();
  for (let i = 0; i < sky.pads.length; i++) if (sky.pads[i] < 0) sky.open(i);
  let merged = true;
  while (merged) {
    merged = false;
    const order = sky.pads.map((t, i) => i).filter((i) => sky.pads[i] > 0).sort((a, b) => sky.pads[b] - sky.pads[a]);
    for (let x = 0; x < order.length && !merged; x++)
      for (let y = x + 1; y < order.length && !merged; y++)
        if (sky.dropKind(order[y], order[x]) === "merge") { sky.drop(order[y], order[x]); merged = true; }
  }
  if (sky.turboReady) sky.turbo();
  while (sky.canBuy()) sky.buy();
  if (sky.full) {
    const pairs = new Set();
    let pair = false;
    for (const t of sky.pads) { if (t > 0 && pairs.has(t)) pair = true; pairs.add(t); }
    if (!pair) {
      let low = -1;
      sky.pads.forEach((t, i) => { if (t > 0 && (low < 0 || t < sky.pads[low])) low = i; });
      if (low >= 0) sky.sell(low);
    }
  }
}

/** Play for `seconds` (looking every `every` seconds), and note when each tier was first made. */
export function autoplay(sky, seconds, every = 2) {
  const reached = { [sky.best]: 0 };
  let t = 0;
  while (t < seconds && !sky.done) {
    act(sky);
    sky.tick(every);
    sky.events.length = 0;
    t += every;
    if (!reached[sky.best]) for (let k = 1; k <= sky.best; k++) if (reached[k] == null) reached[k] = t;
  }
  return { reached, time: t };
}

/** Spend stars in the Flight School: always the cheapest perk it can afford, until none is. */
export function spend(sky) {
  for (;;) {
    let pick = null;
    for (const p of CONFIG.perks) if (sky.canPerk(p.id) && (!pick || sky.perkCost(p.id) < sky.perkCost(pick))) pick = p.id;
    if (!pick) return;
    sky.buyPerk(pick);
  }
}

/** Play whole seasons: each one until the last plane plus `linger` seconds, then a new season and stars spent.
 *  Returns per season how long it took, the stars it gave and the perks it ended with. */
export function seasons(sky, n, every = 2, linger = 1800) {
  const out = [];
  for (let k = 0; k < n; k++) {
    const { reached, time } = autoplay(sky, 30 * 3600, every);
    let t = 0;
    while (t < linger) { act(sky); sky.tick(every); sky.events.length = 0; t += every; }
    const stars = sky.starsPending, weather = sky.weather;
    sky.newSeason();
    spend(sky);
    out.push({ season: sky.season - 1, weather, reached, time, stars, perks: { ...sky.perks } });
    sky.events.length = 0;
  }
  return out;
}

export const TIERS = CONFIG.tiers;
