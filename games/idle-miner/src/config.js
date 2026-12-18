// Idle Miner: every number in one place (docs/IDLE-MINER.md). Metres, seconds, tonnes (t) and dollars.
//
// One site, seen from the south: x to the east, z to the south (toward the camera). You don't walk around: you
// run the company. You choose where to dig (a dig site starts as a ring of stakes and becomes a hole that gets
// deeper and wider), who digs where (workers, later excavators), and where the wash plants stand. Haulers drive on
// their own between the sites' spoil heaps and the plants. Holes that touch slowly merge into one pit. A hole
// can't grow into a wash plant (or the office, or the fence): move the plant to keep digging.
//
// The game is a chain of three steps, and the slowest one sets the pace (the HUD shows all three):
//   dig  (workers, excavators)  →  haul  (wheelbarrows, later trucks)  →  wash  (the plants: $ per tonne)
export const CONFIG = {
  site: {
    bounds: { x0: -85, x1: 95, z0: -67, z1: 57 },   // the fence: 180 × 124 m, round the office and the first plant
    office: [19, 13], workshop: [27, 16.5], fuel: [24.5, 9.5],
    yard: [13, 9],               // where free workers and machines wait
    start: [0.5, 0.5],           // where the first hint suggests digging
    washer: [7, -4],             // where the first wash plant (a sluice box) stands
    officeR: 4.2,                // the office's yard: a hole stops at it
    fenceGap: 1.2,               // a hole stops this far from the fence
    gap: 0.6,                    // a hole stops this far from a wash plant
    clear: 2,                    // a new dig site must start this far from a plant, the office and the fence
    maxSites: 32,
  },

  // A hole: real depth from the tonnes dug there (deeper metres take more digging), and how it looks. On screen
  // it's never deeper than `maxShown`; its floor grows from `floor[0]` to `floor[1]` (radius) by 3 m shown, and
  // each bench (1 m high) adds `step` to the radius: a hole is never much more than 22 m across.
  depth: { per: 0.12, pow: 0.4 },                    // depth = (tonnes / per) ^ pow
  hole: { maxShown: 6.5, floor: [1, 3.5], step: 1.2, bench: 1, wall: 0.55 },

  // Holes that touch merge: a share of what each digs goes into the ridge between them until it's gone. How much
  // the ridge holds depends on how big the holes were when they met.
  merge: { share: 0.3, need: 0.6, min: 3 },

  // What a tonne is worth depends on how deep it was dug (before washing). `from` in metres. Deeper rock is
  // harder: `hard` multiplies the time it takes to dig.
  layers: [
    { id: "topsoil", from: 0, value: 200, hard: 1, color: "#7b5131" },
    { id: "clay", from: 5, value: 400, hard: 1.3, color: "#b8673b" },
    { id: "gravel", from: 15, value: 600, hard: 1.6, color: "#9a8e7d" },
    { id: "stone", from: 30, value: 1000, hard: 2, color: "#767a82" },
    { id: "copper", from: 60, value: 1800, hard: 2.5, color: "#c77a45" },
    { id: "iron", from: 100, value: 3000, hard: 3.2, color: "#8e5546" },
    { id: "silver", from: 160, value: 5200, hard: 4, color: "#b9c0cc" },
    { id: "gold", from: 250, value: 9000, hard: 5, color: "#d9ad3c" },
    { id: "gems", from: 400, value: 16000, hard: 6.5, color: "#45b9c9" },
    { id: "crystal", from: 650, value: 28000, hard: 8, color: "#a77be0" },
  ],

  // Workers dig by hand: so many tonnes a second each (before hardness and tools). A site has room for a few,
  // more as it gets wider: 2 + 1.5 per metre shown, up to `perSite`.
  worker: {
    walk: 2.6, rate: 0.0075, perSite: 10,
    start: 1, price: 20, grow: 1.42, max: 24,
  },
  tools: { name: ["shovel", "pick", "jackhammer", "drill"], power: [1, 1.6, 2.6, 4.2], price: [0, 150, 2500, 40000] },

  // Excavators: the heavy work. One fits a site from 3 m deep, a second from 15 m, a third from 40 m.
  excavator: {
    drive: 2.2, price: 1500, grow: 2.1, max: 9, needsDepth: [3, 15, 40],
    cycle: 5,                               // seconds per bucket, before hardness
    tiers: [
      { bucket: 0.4, scale: 0.7, price: 0 },
      { bucket: 1.2, scale: 0.8, price: 12000 },
      { bucket: 3.5, scale: 0.9, price: 120000 },
      { bucket: 10, scale: 0.98, price: 1.2e6 },
      { bucket: 28, scale: 1.05, price: 1.2e7 },
      { bucket: 70, scale: 1.12, price: 1.5e8 },
    ],
  },

  // Drilling and blasting: loosens hard rock, so everyone digs it faster. `cut` takes that share off the hardness.
  blasting: { needsDepth: 30, cut: [0, 0.35, 0.55, 0.7, 0.8], price: [0, 15000, 200000, 2.5e6, 3e7], every: 45 },

  // The spoil heap next to each site: what's dug waits there for a hauler. It holds so many loads.
  heap: { loads: 3, min: 1.5 },

  // Haulers: on their own they take the fullest heap to the plant with the most room. The fleet's model is one
  // upgrade for every hauler: from a wheelbarrow to a 320 t mining truck. `speed` in m/s empty; loaded a bit slower.
  hauler: {
    start: 1, price: 50, grow: 1.6, max: 12,
    load: [1, 3], dump: [1, 3], wait: 8,    // seconds to load and to tip (by hand, by truck); leaves half-empty after `wait`
    loaded: 0.8,
    tiers: [
      { id: "barrow", t: 0.08, speed: 2.2, model: "barrow", scale: 1, price: 0 },
      { id: "dumper", t: 1, speed: 4, model: "dumper", scale: 1, price: 1000 },
      { id: "hauler12", t: 12, speed: 4.5, model: "hauler", scale: 0.8, price: 12000 },
      { id: "hauler30", t: 30, speed: 5, model: "hauler", scale: 0.88, price: 90000 },
      { id: "hauler60", t: 60, speed: 5, model: "hauler", scale: 0.95, price: 700000 },
      { id: "rigid150", t: 150, speed: 5.5, model: "rigid", scale: 0.98, price: 6e6 },
      { id: "rigid320", t: 320, speed: 6, model: "rigid", scale: 1.1, price: 6e7 },
    ],
  },

  // The roads: wider, harder and watered against dust, so the haulers go faster.
  road: { speed: [1, 1.25, 1.5, 1.8, 2.2], price: [0, 4000, 50000, 600000, 8e6] },

  // The wash plants: how many tonnes an hour each washes, and how much of the value it recovers. Every plant has
  // the same size; a second plant doubles the washing. Moving one takes `move` seconds (it doesn't wash meanwhile).
  plant: {
    rate: [30, 150, 500, 1500, 4500, 13000, 40000, 120000],     // t/h
    ratePrice: [0, 250, 3000, 20000, 120000, 700000, 4e6, 3e7],
    recovery: [0.5, 0.6, 0.7, 0.8, 0.88, 0.94, 0.98],
    recoveryPrice: [0, 600, 8000, 100000, 1.2e6, 1.5e7, 2e8],
    feed: 90,                               // the stockpile holds this many seconds of washing (or 4 loads)
    extra: [0, 25000, 2e6],                 // a second and a third plant
    move: 6,
  },

  // Time away: the site keeps working while the game is closed, up to this long.
  away: { cap: 12 * 3600, step: 1, min: 60 },
};
