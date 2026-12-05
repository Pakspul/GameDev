// Every number and every piece of content of Driftlight in one place: resources, places, buildings, research,
// expedition routes and the ship. The rules (src/core.js, src/expedition.js) read them, the autoplayer
// (src/bot.js, `npm run driftlight:sim`) checks what they add up to, and tests/driftlight/rules.test.mjs holds
// the pace to bands. See docs/DRIFTLIGHT.md for why they are what they are.
//
// Texts are not here: every id has its name and lines in strings.js.
export const CONFIG = {
  /** The resources, in the order the HUD shows them. Power is not a resource: it's a budget (see `power`). */
  resources: ["ore", "ice", "alloy", "fuel", "data"],

  /** One tap on "Mine" gives this much ore. The first mining drone costs a handful of taps. */
  tap: { ore: 1 },

  /** While the game is closed or hidden everything runs at `rate` of its speed, for at most `max` seconds
   *  (a whole day, so a visit a day loses nothing). Below `min` seconds no card is shown. */
  away: { rate: 0.5, max: 24 * 3600, min: 60 },

  /** A building's output doubles at each of these levels. */
  milestones: [10, 25, 50, 100],

  /** Buildings. Every body can hold one of each building that fits it, grown level by level: nothing to place.
   *  `on`: the kinds of body they can stand on. `make`/`use`: per second per level. `power`: per level,
   *  used (positive) or, for solar, made (`supply`). `cost`: for level 1; level n costs cost × growth^(n−1).
   *  `needs`: a research, or "reveal" (shown by the story, see UNFOLD in core.js). */
  buildings: {
    mine:     { on: ["rocky", "belt"], make: { ore: 0.6 }, power: 0, cost: { ore: 10 }, growth: 1.38 },
    drill:    { on: ["icy"], make: { ice: 0.4 }, power: 0, cost: { ore: 30 }, growth: 1.38, needs: "reveal" },
    solar:    { on: ["rocky", "icy", "belt"], supply: 4, cost: { ore: 40 }, growth: 1.4, needs: "reveal" },
    refinery: { on: ["rocky"], use: { ore: 1.2 }, make: { alloy: 0.3 }, power: 2, cost: { ore: 90, ice: 10 }, growth: 1.42, needs: "reveal" },
    lab:      { on: ["rocky", "icy", "belt", "ruin"], make: { data: 0.06 }, power: 2, cost: { ore: 120, ice: 40 }, growth: 1.45, needs: "reveal" },
    cracker:  { on: ["icy"], use: { ice: 0.8 }, make: { fuel: 0.25 }, power: 2, cost: { ore: 150, alloy: 15 }, growth: 1.42, needs: "cracking" },
    skimmer:  { on: ["gas"], make: { fuel: 0.3 }, power: 1, cost: { alloy: 40, ore: 200 }, growth: 1.42, needs: "skimmer" },
  },

  /** Stars and the bodies around them. `solar`: how much a solar array makes there. `trait`: an output
   *  multiplier for the whole system. Bodies: `kind`, `mod` (output multipliers), the drawing
   *  (`size`, `orbit` radius as a share of the view, `period` in seconds, `of`: the body it circles),
   *  `needs` (a research that reveals it). */
  systems: {
    wren: {
      star: { color: "#ffd27a", size: 26 }, solar: 1, map: [0.5, 0.82],
      bodies: [
        { id: "cinder", kind: "rocky", size: 15, orbit: 0.34, period: 140, color: "#c0673f" },
        { id: "rime", kind: "icy", size: 6, orbit: 0.075, period: 24, of: "cinder", color: "#cfe7f5", needs: "rime" },
        { id: "scatter", kind: "belt", orbit: 0.52, period: 300, mod: { ore: 1.5 }, needs: "survey" },
        { id: "vastra", kind: "gas", size: 24, orbit: 0.7, period: 420, color: "#d9b27c", ring: true, needs: "skimmer" },
        { id: "hush", kind: "icy", size: 7, orbit: 0.9, period: 700, color: "#9fb8d6", mod: { ice: 1.5 }, needs: "scanner" },
      ],
    },
    kestrel: {
      star: { color: "#ff8a5c", size: 18 }, solar: 0.6, trait: { ice: 1.5 }, map: [0.22, 0.6],
      bodies: [
        { id: "tarn", kind: "icy", size: 12, orbit: 0.36, period: 160, color: "#b6dcef" },
        { id: "flint", kind: "rocky", size: 10, orbit: 0.62, period: 260, color: "#8e8a86", mod: { ore: 1.2 } },
      ],
    },
    pyre: {
      star: { color: "#9fd0ff", size: 34 }, solar: 2.5, trait: { ore: 1.3 }, map: [0.8, 0.58],
      bodies: [
        { id: "glass", kind: "rocky", size: 11, orbit: 0.4, period: 120, color: "#e0a050" },
        { id: "ashbelt", kind: "belt", orbit: 0.64, period: 320, mod: { ore: 2 } },
      ],
    },
    gloam: {
      star: { color: "#b9a2ff", size: 16 }, solar: 0.8, trait: { data: 2 }, map: [0.48, 0.34],
      bodies: [
        { id: "veil", kind: "rocky", size: 13, orbit: 0.38, period: 180, color: "#6f6a8a" },
        { id: "spire", kind: "ruin", size: 9, orbit: 0.64, period: 260, color: "#c9b8ff" },
      ],
    },
  },
  /** The home system. */
  home: "wren",

  /** Systems seen on the map but out of reach for now: the horizon. `[x, y]` on the map (0..1). */
  beyond: [
    { id: "rift", map: [0.5, 0.08], rift: true },
    { id: "far1", map: [0.16, 0.2] },
    { id: "far2", map: [0.84, 0.18] },
    { id: "far3", map: [0.3, 0.06] },
    { id: "far4", map: [0.72, 0.04] },
  ],

  /** Claiming a charted system: an outpost. */
  outpost: {
    kestrel: { alloy: 800, fuel: 250 },
    pyre: { alloy: 2600, fuel: 800 },
    gloam: { alloy: 7000, fuel: 2200 },
  },

  /** Research, paid with data (and sometimes more). `after`: what must be done before it is offered.
   *  `teaser`: shown locked, as a glimpse of what's beyond (never offered in this part of the game). */
  research: [
    { id: "survey", cost: { data: 30 }, after: [] },
    { id: "cracking", cost: { data: 50 }, after: [] },
    { id: "deepdrills", cost: { data: 330, alloy: 220 }, after: ["survey"] },
    { id: "thinfilm", cost: { data: 500 }, after: ["cracking"] },
    { id: "autoscan", cost: { data: 150 }, after: ["repair"] },
    { id: "skimmer", cost: { data: 550, alloy: 440 }, after: ["cracking", "repair"] },
    { id: "refining", cost: { data: 770, alloy: 660 }, after: ["deepdrills"] },
    { id: "drones", cost: { data: 1400, alloy: 1800 }, after: ["charted"] },
    { id: "scanner", cost: { data: 2400, alloy: 2400 }, after: ["drones"] },
    { id: "foundry", cost: { data: 2860, alloy: 3300 }, after: ["refining", "claimed"] },
    { id: "riftdrive", cost: { data: 25000, alloy: 25000 }, after: ["archive"], teaser: true },
  ],
  /** What each research does (core.js reads these; texts are in strings.js). */
  effects: {
    deepdrills: { mult: { mine: 2, drill: 2 } },
    thinfilm: { mult: { solar: 2 } },
    refining: { useMult: { refinery: 0.6 } },
    foundry: { mult: { refinery: 2, cracker: 2 } },
  },

  /** The scout ship. Base stats, and per upgrade level: what it adds, and its price for level 1
   *  (level n costs cost × growth^(n−1)). */
  ship: {
    repair: { alloy: 50, ore: 400 },
    base: { hull: 30, shield: 10, regen: 2, laser: 4, cargo: 60, speed: 1.6 },
    upgrades: {
      hull:   { add: { hull: 15 }, cost: { alloy: 110 }, growth: 1.55, max: 12 },
      shield: { add: { shield: 6, regen: 1 }, cost: { alloy: 160 }, growth: 1.55, max: 12 },
      laser:  { add: { laser: 3 }, cost: { alloy: 140 }, growth: 1.55, max: 12 },
      cargo:  { add: { cargo: 40 }, cost: { alloy: 90 }, growth: 1.5, max: 12 },
      engine: { add: { speed: 0.25 }, cost: { alloy: 200, fuel: 45 }, growth: 1.6, max: 8 },
    },
    /** Brace: incoming damage × `factor` for `secs`; ready again `cooldown` seconds after it started. */
    brace: { secs: 4, cooldown: 10, factor: 0.35 },
    /** Shields start coming back this long after the last hit. */
    regenDelay: 1.5,
    /** Wrecked (hull 0): the ship jumps home with this share of its cargo. */
    wreckKeep: 0.5,
  },

  /** Expedition routes: one per system you can chart. `from`: a system you must hold. `needs`: research.
   *  `length` in units (the ship flies `speed` units a second), `fuel` to launch, `danger` (how hard rocks hit
   *  and drones fight), `scale` (how rich loot is), `mix` (how often each encounter comes up), `count`
   *  (encounters per run), `first` (the fixed first run), `chart` (paid once, on the first arrival),
   *  `survey` (per second, per route, once survey drones are researched). */
  routes: {
    kestrel: {
      from: "wren", length: 48, fuel: 8, danger: 1, scale: 1, count: 6,
      mix: { debris: 4, anomaly: 2, derelict: 1, rocks: 1 },
      first: ["debris", "anomaly", "derelict", "debris", "rocks", "log"],
      chart: { data: 12 }, survey: { ore: 0.8, ice: 0.4, data: 0.01 },
    },
    pyre: {
      from: "wren", length: 72, fuel: 20, danger: 2, scale: 2.5, count: 9,
      mix: { rocks: 4, debris: 3, anomaly: 2, derelict: 1, drone: 1 },
      first: ["debris", "rocks", "anomaly", "rocks", "debris", "drone", "log", "rocks", "derelict"],
      chart: { data: 35 }, survey: { ore: 2.5, alloy: 0.15, data: 0.02 },
    },
    gloam: {
      from: "kestrel", also: "pyre", needs: "scanner", length: 96, fuel: 40, danger: 3.2, scale: 5, count: 11,
      mix: { drone: 3, derelict: 2, anomaly: 2, rocks: 2, debris: 2 },
      first: ["anomaly", "drone", "debris", "rocks", "derelict", "drone", "log", "anomaly", "drone", "rocks", "derelict"],
      chart: { data: 80 }, survey: { alloy: 0.4, data: 0.06 },
    },
  },

  /** Encounters: base numbers, multiplied by the route's `scale` (loot) or `danger` (harm). */
  encounters: {
    debris: { loot: { ore: 14 }, extra: { alloy: 3 }, extraChance: 0.4 },
    anomaly: { window: 3.5, loot: { data: 3 } },
    derelict: { salvage: { alloy: 10 }, study: { data: 4 } },
    rocks: { span: 6, damage: 9 },
    drone: { hp: 16, dps: 3.5, loot: { alloy: 8 } },
  },
  /** Gap between encounters, in units. */
  gap: { min: 5, max: 9, lead: 6 },
};

/** The total multiplier from milestone levels: ×2 for each one reached. */
export function milestoneMult(level) {
  let m = 1;
  for (const l of CONFIG.milestones) if (level >= l) m *= 2;
  return m;
}
/** The price of level `level` (1-based) of something with a base cost and a growth factor. */
export function priceAt(cost, growth, level) {
  const out = {};
  const f = Math.pow(growth, level - 1);
  for (const r in cost) out[r] = Math.ceil(cost[r] * f);
  return out;
}
