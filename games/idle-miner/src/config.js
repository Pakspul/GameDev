// Idle Miner: every number in one place (docs/IDLE-MINER.md). Metres, seconds, tonnes (t) and dollars.
//
// One site, seen from the south: x to the east, z to the south (toward the camera). You don't walk around: you
// run the company. You choose where to dig (a dig site starts as a ring of stakes and becomes a hole that gets
// deeper and wider), who digs where (workers, later excavators), and where the wash plants stand. Haulers drive on
// their own between the sites' spoil heaps and the plants. Holes that touch become one pit. A hole can't grow into
// a wash plant (or the office, or the fence): move the plant to keep digging. A site can be told how deep to go:
// there it widens instead, and when it can't, its crew goes home and the site is mothballed (its label goes).
//
// The game is a chain of three steps, and the slowest one sets the pace (the HUD shows all three):
//   dig  (workers, excavators)  →  haul  (wheelbarrows, later trucks)  →  wash  (the plants: $ per tonne)
export const CONFIG = {
  site: {
    bounds: { x0: -85, x1: 95, z0: -67, z1: 57 },   // the fence at first: 180 × 124 m, round the office and the first plant
    office: [19, 13], workshop: [27, 16.5], fuel: [24.5, 9.5],
    yard: [13, 9],               // where free workers and machines wait
    start: [0.5, 0.5],           // where the first hint suggests digging
    washer: [7, -4],             // where the first wash plant (a sluice box) stands
    officeR: 4.2,                // the office's yard: a hole stops at it
    fenceGap: 1.2,               // a hole stops this far from the fence
    gap: 0.6,                    // a hole stops this far from a wash plant
    clear: 2,                    // a new dig site must start this far from a plant, the office and the fence
    apart: 2.5,                  // … and this far outside another site's floor
    maxSites: 32,                // working at once (mothballed sites don't count); more with every plot of land
    maxRecords: 320,             // sites kept at all, mothballed ones included
  },

  // Land next to the fence, for sale once the site fills up: a strip so many metres deep along a whole side, at
  // most `max` a side. All of it is about 960 × 664 m, ten times the land there used to be
  // (two plots a side, one to the south). A plot costs `price` dollars a square metre, ×`grow` for every plot
  // bought before it (so a long strip late in the game costs more than a short one early), and adds room for
  // `sites` more working sites.
  land: {
    plot: { e: 30, w: 30, n: 30, s: 20 }, max: { e: 13, w: 13, n: 10, s: 12 },
    price: 60, grow: 1.28, sites: 2,
  },

  // The ground is a grid of real depths (metres), `cell` metres apart. It covers the most land there can be.
  // A dig site is a cone: a round floor `rf` wide at depth d, and walls up to the grass whose slope depends on the
  // rock (each layer's `slope`: metres down per metre across). The ground is the deepest of all the cones, so a new
  // site in an old pit starts where the pit is, holes that touch become one pit, and a site pays only for what it
  // really takes out: `density` tonnes for each square metre of ground and metre of depth.
  ground: { cell: 0.5, margin: 5, density: 0.09 },
  // A site's floor: from `rf[0]` wide, growing by `grow` a metre of depth up to `rf[1]` (more by widening). It
  // goes down in steps of `step` (+`stepK` × depth) metres, or out by `widen` metres at its target depth.
  floor: { rf: [1.2, 7], grow: 0.14, step: 0.06, stepK: 0.005, widen: 0.5 },
  // How deep it looks: metres on screen for a real depth (nearly straight: every 5 m is a metre, a bit more near
  // the top so a new hole shows), and the benches cut into the walls, `bench` metres (on screen) high.
  shown: { per: 5, top: 2.5, topK: 3, bench: 1.5, wall: 0.4 },

  // Groundwater: below `table` metres the pits fill with water unless the pumps keep up. A working site lets in
  // `inflow` m³ an hour for each metre below the table; the pumps (a ladder in the shop) take out `pumps` m³ an
  // hour. When they can't keep up, every wet site digs slower: ×(min + (1 − min) × pumped share).
  water: {
    table: 20, inflow: 6, min: 0.2,
    pumps: [0, 80, 300, 1000, 3500, 12000, 40000, 140000],
    price: [0, 2500, 25000, 250000, 2.5e6, 2.5e7, 2.5e8, 2.5e9],
  },

  // Orders: a buyer at the gate wants so many tonnes of one layer and pays more for it (no deadline). From the
  // first plant upgrade, once a site has reached clay. `need` is so many hours of all your digging; `beat` how much
  // better than your deepest layer the order's layer pays per second of digging (at least ×`min`).
  orders: { need: 0.3, beat: 1.4, min: 1.5, max: 60, pause: 45 },

  // What a tonne is worth depends on how deep it was dug (before washing): a site sells the layer at its floor.
  // `from` in metres. Deeper rock is harder (`hard` multiplies the time it takes to dig) and stands steeper
  // (`slope`: metres down for each metre across, so a pit in soft ground spreads out, one in rock goes down).
  layers: [
    { id: "topsoil", from: 0, value: 200, hard: 1, slope: 2.5, color: "#7b5131" },
    { id: "clay", from: 5, value: 400, hard: 1.3, slope: 3, color: "#b8673b" },
    { id: "gravel", from: 15, value: 600, hard: 1.6, slope: 3.5, color: "#9a8e7d" },
    { id: "stone", from: 30, value: 1000, hard: 2, slope: 6, color: "#767a82" },
    { id: "copper", from: 60, value: 1800, hard: 2.5, slope: 7, color: "#c77a45" },
    { id: "iron", from: 100, value: 3000, hard: 3.2, slope: 8, color: "#8e5546" },
    { id: "silver", from: 160, value: 5200, hard: 4, slope: 9, color: "#b9c0cc" },
    { id: "gold", from: 250, value: 9000, hard: 5, slope: 10, color: "#d9ad3c" },
    { id: "gems", from: 400, value: 16000, hard: 6.5, slope: 11, color: "#45b9c9" },
    { id: "crystal", from: 650, value: 28000, hard: 8, slope: 12, color: "#a77be0" },
  ],

  // Workers dig by hand: so many tonnes a second each (before hardness and tools). A site has room for a few,
  // more as its floor gets wider: 1 + 1.3 per metre of floor radius, up to `perSite`. The price grows by `grow`
  // for each one hired up to `soft`, and by `grow2` after that (a mine with 30 sites needs a big payroll).
  worker: {
    walk: 2.6, rate: 0.0075, perSite: 10,
    start: 1, price: 20, grow: 1.42, soft: 24, grow2: 1.2, max: 80,
  },
  tools: { name: ["shovel", "pick", "jackhammer", "drill"], power: [1, 1.6, 2.6, 4.2], price: [0, 150, 2500, 40000] },

  // Excavators: the heavy work. One fits a site from 3 m deep, a second from 15 m, a third from 40 m, a fourth
  // from 100 m, and one more for every `wide` metres of floor radius past `wideFrom` (a widened floor), up to
  // `perSite`. The price grows by `grow` up to `soft` excavators, by `grow2` after that.
  excavator: {
    drive: 2.2, price: 1500, grow: 2.1, soft: 9, grow2: 1.22, max: 40, needsDepth: [3, 15, 40, 100],
    wideFrom: 7, wide: 3.5, perSite: 8,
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

  // Mining shovels: the biggest machines that dig, each bought on its own (no brands: each is "in the class of" a
  // real one, docs/IDLE-MINER.md). They have their own room on a site: one from `needsDepth` (the model's), and
  // one more for every `wide` metres of floor radius past `wideFrom`, up to `perSite`. They come once the
  // excavators are big (`needsTier`). `bucket` tonnes every `cycle` seconds, before hardness.
  big: {
    drive: 1.1, needsTier: 3, wideFrom: 7, wide: 6, perSite: 4,
    models: [
      { id: "backhoe", bucket: 60, cycle: 6, needsDepth: 30, price: 2.5e6, grow: 1.45, max: 12, scale: 1 },
      { id: "shovel", bucket: 150, cycle: 6.5, needsDepth: 60, price: 2.5e7, grow: 1.45, max: 12, scale: 1.08 },
      { id: "eshovel", bucket: 180, cycle: 5.5, needsDepth: 100, price: 1.5e8, grow: 1.45, max: 12, scale: 1.12 },
    ],
  },

  // The bucket-wheel excavator: one a site, from `needsDepth`. It doesn't dig down: it widens the site it stands
  // on (the floor grows outward, `widen` metres a step) while the rest of the crew digs down, and at a target
  // depth it widens with them. `rate` tonnes a second, before hardness, while the wheel turns.
  wheel: { drive: 0.7, needsDepth: 15, needsTier: 2, rate: 90, price: 1.2e7, grow: 2.2, max: 6, scale: 1 },

  // Drilling and blasting: loosens hard rock, so everyone digs it faster. `cut` takes that share off the hardness.
  blasting: { needsDepth: 30, cut: [0, 0.35, 0.55, 0.7, 0.8], price: [0, 15000, 200000, 2.5e6, 3e7], every: 45 },

  // The spoil heap next to each site: what's dug waits there for a hauler. It holds so many loads, or `secs`
  // seconds of the crew's digging if that's more, up to `most` loads (with big machines far from a plant, 3 loads
  // went in a minute, and the machines stood still while the trucks drove).
  heap: { loads: 3, most: 12, min: 1.5, secs: 90 },

  // Haulers: on their own they take the fullest heap to the plant with the most room. The fleet's model is one
  // upgrade for every hauler: from a wheelbarrow to a 320 t mining truck. `speed` in m/s empty; loaded a bit slower.
  hauler: {
    start: 1, price: 50, grow: 1.6, soft: 12, grow2: 1.14, max: 96,   // 96: the hauls get long on big land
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
    rate: [30, 150, 500, 1500, 4500, 13000, 40000, 120000, 360000],     // t/h
    ratePrice: [0, 250, 3000, 20000, 120000, 700000, 4e6, 3e7, 2e10],
    recovery: [0.5, 0.6, 0.7, 0.8, 0.88, 0.94, 0.98],
    recoveryPrice: [0, 600, 8000, 100000, 1.2e6, 1.5e7, 2e8],
    feed: 90,                               // the stockpile holds this many seconds of washing (or 4 loads)
    extra: [0, 25000, 2e6, 1e8, 2.5e9, 1e10, 3e10, 8e10],   // a second, third, ... eighth plant (the land is big)
    move: 6,
  },

  // Time away: the site keeps working while the game is closed, up to this long.
  away: { cap: 12 * 3600, step: 1, min: 60 },
};
