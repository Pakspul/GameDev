// Every number of Skyloop in one place. The rules (src/core.js) read them, the balance simulation
// (scripts/skyloop-sim.mjs) checks what they add up to, and tests/skyloop/rules.test.mjs keeps them honest.
// See docs/SKYLOOP.md for why they are what they are.
export const CONFIG = {
  /** The apron: 12 stands, 3 across and 4 down. */
  cols: 3,
  rows: 4,
  /** The highest plane. Making it is the end of the road (the game goes on, for collecting). */
  tiers: 30,

  /** Seconds a plane takes for one lap of the loop at normal speed. */
  lap: 6,
  /** Coins one lap of a tier-t plane pays: base × growth^(t-1). Merging two planes always pays more than the two did. */
  value: { base: 1, growth: 2.25 },
  /** Price of a new plane of tier t: base × growth^(t-1) × perBuy^(how many of tier t you bought before). */
  price: { base: 20, growth: 2.8, perBuy: 1.12 },
  /** The shop sells tiers up to (best tier made − back), at least tier 1. */
  shopBack: 3,
  /** Scrapping a plane pays back this part of its tier's first price. */
  sellBack: 0.3,

  /** A gift crate lands on a free stand every `every` seconds, at most `max` unopened at a time.
   *  It holds a plane `back` tiers below the best made (at least tier 1). */
  crate: { every: 40, max: 2, back: 7, first: 6 },

  /** Turbo: every merge charges it by one; full at `need`. It makes the loop `speed` times faster for `secs`. */
  turbo: { need: 10, secs: 20, speed: 2.5 },

  /** A new best plane pays this many of its own laps at once, and fills the turbo. */
  bestLaps: 1,

  /** While the game is closed or in the background, planes earn `rate` of what they earn while you watch,
   *  for at most `max` seconds (one night). Below `min` seconds nothing is shown. */
  offline: { rate: 0.5, max: 8 * 3600, min: 60 },

  /** Airfields: reach `goal` (a tier) to move to the next. Each one adds a plane in the air and multiplies
   *  every lap's pay by `bonus`. Nothing is reset: the apron comes along. */
  airfields: [
    { id: "meadow", goal: 6, slots: 4, bonus: 1 },
    { id: "coast", goal: 10, slots: 5, bonus: 1.2 },
    { id: "canyon", goal: 14, slots: 6, bonus: 1.2 },
    { id: "tundra", goal: 18, slots: 7, bonus: 1.2 },
    { id: "islands", goal: 22, slots: 8, bonus: 1.2 },
    { id: "city", goal: 26, slots: 9, bonus: 1.2 },
    { id: "orbit", goal: 30, slots: 10, bonus: 1.2 },
  ],

  /** Merge chain: merges less than `gap` seconds apart build a chain. From the `from`-th merge of a chain on,
   *  each one pays `laps` × (place in the chain − from + 1) laps of the plane it made, at most `laps` × `cap`.
   *  Rewards quick hands, without running away. */
  chain: { gap: 3, from: 3, laps: 0.5, cap: 4 },

  /** Balloons drift across the sky now and then (from tier `unlock` on): tap one before it's gone (`life`
   *  seconds). The next comes `every` seconds later (a random time between the two). What's in it, by weight:
   *  coins (`coinSecs` seconds of income, at least `floor` coins), a full turbo, or a gift
   *  crate `crateBack` tiers below the best. */
  balloon: { unlock: 3, first: 25, every: [45, 80], life: 12, coinSecs: 15, floor: 30, crateBack: 6, kinds: { coins: 5, turbo: 2, crate: 3 } },

  /** Flight orders: `count` small goals at a time (from tier `unlock` on). Each one done pays `coinSecs`
   *  seconds of income (at least `floor` coins) or, by chance `crateChance`,
   *  a crate `crateBack` tiers below the best. A new order takes its place at once. */
  orders: { count: 3, unlock: 3, coinSecs: 40, floor: 60, crateBack: 5, crateChance: 0.34 },

  /** Seasons: once a plane of tier `unlock` was made, the Flight School opens. Each plane on the apron of
   *  tier `from` or higher is worth (tier − from + 1) stars; starting a new season banks them and resets the
   *  apron, coins and airfields. Stars buy perks that last for good. From season 2 on, each season has weather. */
  season: { unlock: 22, from: 16 },

  /** Perks in the Flight School: level n+1 costs round(cost × grow^n) stars, up to `max` levels. What a level
   *  does is in `perk` below. */
  perks: [
    { id: "tailwind", max: 12, cost: 12, grow: 1.6 },
    { id: "headstart", max: 5, cost: 25, grow: 2 },
    { id: "crew", max: 3, cost: 30, grow: 2.5 },
    { id: "crates", max: 3, cost: 15, grow: 2 },
    { id: "turbo", max: 4, cost: 10, grow: 2 },
    { id: "wingman", max: 2, cost: 60, grow: 3 },
    { id: "lucky", max: 5, cost: 15, grow: 2 },
    { id: "night", max: 4, cost: 8, grow: 2 },
    { id: "haggle", max: 5, cost: 15, grow: 2 },
  ],
  perk: {
    tailwind: 0.25,         // every lap pays 25% more per level (added up: level 4 pays ×2)
    headstart: 3,           // a season starts with two planes of tier 1 + 3 per level
    crew: [0, 10, 6, 3],    // the ground crew opens a crate or merges the best pair every this many seconds
    crateSecs: 6,           // crates come 6 s sooner per level
    turboSecs: 10,          // turbo lasts 10 s longer per level
    wingman: 1,             // one more plane in the air per level
    lucky: 0.03,            // chance per level that a merge skips a tier
    night: 0.1,             // time away pays 10% more per level (of what you'd earn watching)
    haggle: 0.9,            // planes cost ×0.9 per level
  },

  /** Season weather (from season 2 on): one at random, never the same twice in a row. */
  weather: {
    bounty: { crateEvery: 0.5 },     // crates twice as often
    festival: { balloonEvery: 0.5, balloonPay: 2 }, // balloons twice as often, coin balloons pay double
    gusty: { turboSecs: 2 },         // turbo lasts twice as long
    bargain: { price: 0.8 },         // planes cost 20% less
    lucky: { lucky: 0.1 },           // 10% more lucky merges
    tailwind: { pay: 1.25 },         // every lap pays 25% more
  },

  /** How the screen moves (seconds). */
  anim: { pop: 0.9, merge: 0.35, drop: 0.3, takeoff: 0.6 },
};

/** Every airfield's total pay multiplier (the product of the bonuses so far). */
export function fieldMult(field) {
  let m = 1;
  for (let i = 0; i <= field && i < CONFIG.airfields.length; i++) m *= CONFIG.airfields[i].bonus;
  return m;
}
