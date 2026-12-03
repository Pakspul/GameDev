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

  /** How the screen moves (seconds). */
  anim: { pop: 0.9, merge: 0.35, drop: 0.3, takeoff: 0.6 },
};

/** Every airfield's total pay multiplier (the product of the bonuses so far). */
export function fieldMult(field) {
  let m = 1;
  for (let i = 0; i <= field && i < CONFIG.airfields.length; i++) m *= CONFIG.airfields[i].bonus;
  return m;
}
