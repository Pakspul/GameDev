// Every number and every piece of content of Driftlight in one place: resources, places, buildings, research,
// expedition routes, the ship and its modules, finds (relics, crew, blueprints), specialisations, projects, events
// and the Rift. The rules (src/core.js, src/expedition.js) read them, the autoplayer (src/bot.js,
// `npm run driftlight:sim`) checks what they add up to, and tests/driftlight/rules.test.mjs holds the pace to
// bands. See docs/DRIFTLIGHT.md for why they are what they are.
//
// Texts are not here: every id has its name and lines in strings.js.
export const CONFIG = {
  /** The resources, in the order the HUD shows them. Power is not a resource: it's a budget (see `power`).
   *  Exotic matter is only found out there (caches, derelicts, the Rift), until a siphon at a black hole. */
  resources: ["ore", "ice", "alloy", "fuel", "data", "exotic"],

  /** One tap on "Mine" gives this much ore. The first mining drone costs a handful of taps. */
  tap: { ore: 1 },

  /** While the game is closed or hidden everything runs at `rate` of its speed, for at most `max` seconds
   *  (a whole day, so a visit a day loses nothing). Below `min` seconds no card is shown. */
  away: { rate: 0.5, max: 24 * 3600, min: 60 },

  /** A building's output doubles at each of these levels. */
  milestones: [10, 25, 50, 100],

  /** Buildings. Every body can hold one of each building that fits it, grown level by level: nothing to place.
   *  `on`: the kinds of body they can stand on. `make`/`use`: per second per level. `power`: per level,
   *  used (positive) or, for solar and the accretion tap, made (`supply`; `fixed`: not from a star).
   *  `cost`: for level 1; level n costs cost × growth^(n−1).
   *  `needs`: a research, or "reveal" (shown by the story, see UNFOLD in core.js). */
  buildings: {
    mine:     { on: ["rocky", "belt"], make: { ore: 0.6 }, power: 0, cost: { ore: 10 }, growth: 1.38 },
    drill:    { on: ["icy"], make: { ice: 0.4 }, power: 0, cost: { ore: 30 }, growth: 1.38, needs: "reveal" },
    solar:    { on: ["rocky", "icy", "belt"], supply: 4, cost: { ore: 40 }, growth: 1.4, needs: "reveal" },
    refinery: { on: ["rocky"], use: { ore: 1.2 }, make: { alloy: 0.3 }, power: 2, cost: { ore: 90, ice: 10 }, growth: 1.42, needs: "reveal" },
    lab:      { on: ["rocky", "icy", "belt", "ruin"], make: { data: 0.06 }, power: 2, cost: { ore: 120, ice: 40 }, growth: 1.45, needs: "reveal" },
    cracker:  { on: ["icy"], use: { ice: 0.8 }, make: { fuel: 0.25 }, power: 2, cost: { ore: 150, alloy: 15 }, growth: 1.42, needs: "cracking" },
    skimmer:  { on: ["gas"], make: { fuel: 0.3 }, power: 1, cost: { alloy: 40, ore: 200 }, growth: 1.42, needs: "skimmer" },
    tap:      { on: ["disk"], supply: 40, fixed: true, cost: { alloy: 20000, exotic: 4 }, growth: 1.5, needs: "reveal" },
    siphon:   { on: ["disk"], make: { exotic: 0.004 }, power: 10, cost: { alloy: 30000, data: 15000, exotic: 8 }, growth: 1.6, needs: "reveal" },
  },

  /** Specialisations: at these levels a building asks for a choice between two ways to grow. The choice can be
   *  changed any time, for free (an early choice is never wrong for good). Each option: `out` (× what it makes),
   *  `use` (× what it takes), `power` (× the power it uses), `add` (more per level, also doubled at milestones). */
  specLevels: [10, 25],
  specs: {
    mine:     { 10: { deepcore: { out: 1.5 }, sifter: { add: { alloy: 0.1 } } }, 25: { swarm: { out: 1.6 }, prospector: { add: { data: 0.02 } } } },
    drill:    { 10: { deepbore: { out: 1.5 }, vent: { add: { fuel: 0.06 } } }, 25: { swarm: { out: 1.6 }, prospector: { add: { data: 0.02 } } } },
    solar:    { 10: { tracking: { out: 1.5 }, uplink: { add: { data: 0.015 } } }, 25: { mirror: { out: 1.6 }, beam: { add: { fuel: 0.04 } } } },
    refinery: { 10: { smelter: { out: 1.5, use: 1.5 }, recycler: { use: 0.6 } }, 25: { overdrive: { out: 1.6, use: 1.6, power: 2 }, cold: { power: 0.3 } } },
    lab:      { 10: { observatory: { out: 1.5 }, workshop: { add: { alloy: 0.12 } } }, 25: { overdrive: { out: 1.6, power: 2 }, cold: { power: 0.3 } } },
    cracker:  { 10: { hotcrack: { out: 1.5, use: 1.5 }, lean: { use: 0.6 } }, 25: { overdrive: { out: 1.6, use: 1.6, power: 2 }, cold: { power: 0.3 } } },
    skimmer:  { 10: { deepscoop: { out: 1.5 }, condense: { add: { ice: 0.2 } } }, 25: { overdrive: { out: 1.6, power: 2 }, cold: { power: 0.3 } } },
    tap:      { 10: { tracking: { out: 1.5 }, uplink: { add: { data: 0.2 } } }, 25: { mirror: { out: 1.6 }, beam: { add: { fuel: 0.5 } } } },
    siphon:   { 10: { overdrive: { out: 1.6, power: 2 }, cold: { power: 0.3 } }, 25: { swarm: { out: 1.6 }, prospector: { add: { data: 0.5 } } } },
  },

  /** Stars and the bodies around them. `solar`: how much a solar array makes there. `trait`: an output
   *  multiplier for the whole system. Bodies: `kind`, `mod` (output multipliers), the drawing
   *  (`size`, `orbit` radius as a share of the view, `period` in seconds, `of`: the body it circles),
   *  `needs` (a research that reveals it). Systems beyond the Rift are made from a seed (see `rift`). */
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

  /** Claiming a charted system: an outpost. (Beyond the Rift: see `rift.outpost`.) */
  outpost: {
    kestrel: { alloy: 800, fuel: 250 },
    pyre: { alloy: 2600, fuel: 800 },
    gloam: { alloy: 7000, fuel: 2200 },
  },

  /** Research, paid with data (and sometimes more). `after`: what must be done before it is offered. */
  research: [
    { id: "survey", cost: { data: 30 }, after: [] },
    { id: "cracking", cost: { data: 50 }, after: [] },
    { id: "deepdrills", cost: { data: 330, alloy: 220 }, after: ["survey"] },
    { id: "thinfilm", cost: { data: 500 }, after: ["cracking"] },
    { id: "autoscan", cost: { data: 150 }, after: ["repair"] },
    { id: "skimmer", cost: { data: 550, alloy: 440 }, after: ["cracking", "repair"] },
    { id: "refining", cost: { data: 770, alloy: 660 }, after: ["deepdrills"] },
    { id: "modules", cost: { data: 700, alloy: 700 }, after: ["charted"] },
    { id: "drones", cost: { data: 1400, alloy: 1800 }, after: ["charted"] },
    { id: "scanner", cost: { data: 2400, alloy: 2400 }, after: ["drones"] },
    { id: "foundry", cost: { data: 2860, alloy: 3300 }, after: ["refining", "claimed"] },
    { id: "foremen", cost: { data: 2000, alloy: 2600 }, after: ["claimed"] },
    { id: "modframe", cost: { data: 6000, alloy: 8000, exotic: 4 }, after: ["modules", "claimed"] },
    { id: "riftdrive", cost: { data: 25000, alloy: 25000, exotic: 30 }, after: ["archive"] },
    { id: "riftsense", cost: { data: 40000, exotic: 25 }, after: ["riftdrive"] },
    { id: "phasehull", cost: { alloy: 60000, exotic: 40 }, after: ["riftdrive"] },
    { id: "catalysts", cost: { data: 90000, alloy: 90000, exotic: 80 }, after: ["crossed"] },
  ],
  /** What each research does (core.js reads these; texts are in strings.js). `slots`: module slots for the
   *  scout. `ship`: × a ship stat. Auto-scan widens and speeds up the scout's scan beam (see `ship.autoscan`). */
  effects: {
    deepdrills: { mult: { mine: 2, drill: 2 } },
    thinfilm: { mult: { solar: 2 } },
    refining: { useMult: { refinery: 0.6 } },
    foundry: { mult: { refinery: 2, cracker: 2 } },
    modules: { slots: 2, blueprints: ["magnet", "deflector"] },
    modframe: { slots: 1 },
    phasehull: { ship: { hull: 1.5, shield: 1.5 } },
    catalysts: { mult: { refinery: 2, cracker: 2, siphon: 2 } },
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
    /** Wrecked (hull 0): the ship jumps home with this share of its cargo. Finds are logged and always kept. */
    wreckKeep: 0.5,
    /** The Auto-scan research: the scan beam × `band` wider, a scan takes × `time`. */
    autoscan: { band: 1.6, time: 0.7 },
  },

  /** Modules for the scout: fitted in its slots before a launch (slots come from research and the shipyard).
   *  A module is known from a research or a blueprint found out there. Effects on the expedition's `mods`. */
  modules: {
    magnet:    { reach: 2.2 },                   // debris and caches are pulled in from further away
    deflector: { rocks: 0.5 },                   // rocks do half the damage
    scanner:   { band: 1.6, time: 0.6 },         // a wider scan beam, a quicker scan
    drillarm:  { debris: 1.6 },                  // more from every bit of debris
    turret:    { align: 1.6, turret: 0.4 },      // aims wider, and still hits (at 40%) when not lined up
    cargopod:  { cargo: 1.6 },                   // a bigger hold
  },

  /** The expedition, seen from the side. The ship flies right on its own; you steer it up and down.
   *  `half`: the space is 2 × half units high. `steer`: how fast the ship climbs or dives (units a second).
   *  `ship`: its size for hits. `reach`: how close it must pass debris to pick it up. `standoff`: how far ahead
   *  a drone holds. `align`: how close in height the laser must be to hit. `bolt`: a drone's shot (speed, size). */
  exp: { half: 3, steer: 6.5, ship: 0.42, reach: 0.95, standoff: 5, align: 0.75, bolt: { speed: 6, r: 0.42 } },

  /** Expedition routes: one per system you can chart. `from`: a system you must hold. `needs`: research.
   *  `length` in units (the ship flies `speed` units a second), `fuel` to launch, `danger` (how hard rocks hit
   *  and drones fight), `scale` (how rich loot is), `exotic` (how much exotic a cache holds), `mix` (how often
   *  each encounter comes up), `count` (encounters per run), `first` (the fixed first run), `chart` (paid once,
   *  on the first arrival), `survey` (per second, per route, once survey drones are researched). */
  routes: {
    kestrel: {
      from: "wren", length: 48, fuel: 8, danger: 1, scale: 1, exotic: 1, count: 6,
      mix: { debris: 4, anomaly: 2, derelict: 1, rocks: 1 },
      first: ["debris", "anomaly", "derelict", "debris", "rocks", "log"],
      chart: { data: 12 }, survey: { ore: 0.8, ice: 0.4, data: 0.01 },
    },
    pyre: {
      from: "wren", length: 72, fuel: 20, danger: 2, scale: 2.5, exotic: 1, count: 9,
      mix: { rocks: 4, debris: 3, anomaly: 2, derelict: 1, drone: 1 },
      first: ["debris", "rocks", "anomaly", "rocks", "debris", "drone", "log", "rocks", "derelict"],
      chart: { data: 35 }, survey: { ore: 2.5, alloy: 0.15, data: 0.02 },
    },
    gloam: {
      from: "kestrel", also: "pyre", needs: "scanner", length: 96, fuel: 40, danger: 3.2, scale: 5, exotic: 2, count: 11,
      mix: { drone: 3, derelict: 2, anomaly: 2, rocks: 2, debris: 2, cache: 1 },
      first: ["anomaly", "drone", "debris", "rocks", "derelict", "drone", "log", "anomaly", "drone", "rocks", "derelict"],
      chart: { data: 80 }, survey: { alloy: 0.4, data: 0.06 },
    },
  },

  /** Pushing deeper: at the end of a charted route the scout can fly on, leg after leg, each `length` × the
   *  route's length with `count` × its encounters, danger × (1 + `danger` × depth), loot × (1 + `scale` × depth),
   *  and caches (exotic matter) more and more common. At most `max` legs deep. */
  deep: { length: 0.6, count: 0.7, danger: 0.4, scale: 0.6, cache: 1.2, max: 5 },

  /** Encounters: base numbers, multiplied by the route's `scale` (loot) or `danger` (harm).
   *  debris: picked up by flying through it. anomaly: a drifting signal; hold the ship in its beam (`band`
   *  units, either side) for `time` seconds while it's within `window` units. derelict: stop and choose; `explore`
   *  finds something rare, but a drone may wake (`guard` chance). rocks: `count` rocks over `span` units, each
   *  doing `damage`. drone: holds ahead and fires a bolt of `bolt` every `every` seconds; from danger `spread`
   *  on it fires three. cache: exotic matter, picked up by flying through it. */
  encounters: {
    debris: { loot: { ore: 14 }, extra: { alloy: 3 }, extraChance: 0.4 },
    anomaly: { window: 5, band: 0.7, time: 1.6, loot: { data: 3 } },
    derelict: { salvage: { alloy: 10 }, study: { data: 4 }, guard: 0.45 },
    rocks: { span: 9, count: 8, damage: 4.5, r: [0.38, 0.72] },
    drone: { hp: 16, bolt: 4.5, every: 1.6, loot: { alloy: 8 }, spread: 3 },
    cache: { exotic: 1 },
  },
  /** What exploring a derelict (or a cache) can turn up, and how often. */
  finds: { exotic: 5, blueprint: 2, crew: 1, relic: 2 },
  /** Exotic matter a derelict's "exotic" find holds, × the route's `exotic`. */
  findExotic: 2,
  /** Gap between encounters, in units. */
  gap: { lead: 6 },

  /** Relics: Builder artefacts found out there. One can sit on each world; it changes how that world works.
   *  `mult` (× a building's output), `all` (× everything the world makes), `use` (× what converters take),
   *  `nopower` (its buildings need no power), `cost` (× the price of growing there), `add` (each building there
   *  also makes this, per level). Move them freely. */
  relics: {
    sunstone:    { mult: { solar: 2.5, tap: 2 } },
    coldheart:   { nopower: true },
    echolens:    { mult: { lab: 3 } },
    hungryseed:  { mult: { mine: 2, drill: 2, skimmer: 2 } },
    stillengine: { use: 0.5 },
    tideanchor:  { all: 1.5 },
    latticekey:  { cost: 0.6 },
    whispercoil: { add: { data: 0.03 } },
  },
  /** Crew: people found asleep in derelicts. One can oversee each world: × `k` of their resource there
   *  (the engineer: × `k` the power that world's buildings use). */
  crew: {
    kinds: ["geologist", "glaciologist", "metallurgist", "chemist", "archivist", "engineer"],
    res: { geologist: "ore", glaciologist: "ice", metallurgist: "alloy", chemist: "fuel", archivist: "data" },
    k: 1.6, engineer: 0.5,
    names: ["Ada", "Bo", "Cyra", "Dax", "Elin", "Fen", "Gus", "Hale", "Ines", "Jory", "Kit", "Lio", "Mara", "Nils", "Oona", "Pim", "Quill", "Ruth", "Sol", "Tove", "Ulf", "Vera", "Wyn", "Yara", "Zev"],
  },

  /** Foremen: with the research, a world can grow its own buildings (a switch per world, off by default). Every
   *  `every` seconds it grows its cheapest building, but never spends more than `share` of any stock. */
  foremen: { every: 2, share: 0.2 },

  /** Projects: long builds, stage by stage, each stage a fixed price. `sys`: where (it must be yours).
   *  Each stage's effect: `slots` (module slots), `shipMax` (+ upgrade levels), `survey` (× survey drones),
   *  `grow` (× the price of growing in that system), `solar` (× solar in that system), `sysAll` (× everything that
   *  system makes), `mult` (× a building everywhere). */
  projects: {
    shipyard: {
      sys: "wren",
      stages: [
        { cost: { alloy: 3000, ore: 25000 }, fx: { shipMax: 3 } },
        { cost: { alloy: 9000, fuel: 1500 }, fx: { slots: 1 } },
        { cost: { alloy: 20000, data: 5000, exotic: 6 }, fx: { survey: 2 } },
      ],
    },
    elevator: {
      sys: "wren",
      stages: [
        { cost: { ore: 40000, alloy: 4000 }, fx: { grow: 0.85 } },
        { cost: { ore: 120000, alloy: 12000 }, fx: { grow: 0.85 } },
        { cost: { alloy: 30000, data: 9000 }, fx: { grow: 0.8 } },
      ],
    },
    dyson: {
      sys: "pyre",
      stages: [
        { cost: { alloy: 10000, ore: 60000 }, fx: { solar: 1.5 } },
        { cost: { alloy: 22000, fuel: 3000 }, fx: { solar: 1.5 } },
        { cost: { alloy: 45000, data: 12000 }, fx: { solar: 1.5 } },
        { cost: { alloy: 90000, exotic: 12 }, fx: { solar: 1.5 } },
        { cost: { alloy: 160000, exotic: 30 }, fx: { solar: 1.5, sysAll: 1.5 } },
      ],
    },
    lens: {
      sys: "gloam",
      stages: [
        { cost: { alloy: 30000, data: 20000 }, fx: { mult: { lab: 1.5 } } },
        { cost: { alloy: 60000, exotic: 15 }, fx: { mult: { lab: 1.5 } } },
        { cost: { data: 120000, exotic: 40 }, fx: { mult: { lab: 1.5 } } },
      ],
    },
  },

  /** Events: now and then (every `gap` seconds of play, once an outpost stands) something turns up and waits
   *  for you: there is no timer and nothing is lost by leaving it. Amounts are `secs` seconds of what your
   *  worlds make (at least `min`). `value`: what each resource is worth to a trader. */
  events: {
    gap: [300, 540], first: 150,
    kinds: { comet: 3, wreck: 3, trader: 3, cryo: 2, rumor: 2 },
    secs: 240, min: { ore: 200, ice: 120, alloy: 40, fuel: 30, data: 20 },
    value: { ore: 1, ice: 1.5, alloy: 4, fuel: 4, data: 12, exotic: 400 },
    trade: { give: 0.3, bonus: 1.25 },
    cryo: { fuelSecs: 300, minFuel: 60 },
  },

  /** The Rift. Crossing it is a run through a sector of unknown space: columns of places linked like a map,
   *  and you choose the way. Each place is a short leg (see `nodes`); a haven mends the hull. The last column is
   *  the far shore: a new star system, yours to claim. Sector n (the n-th crossing) is longer, harder and
   *  richer. Beyond the Rift, systems are made from a seed. */
  rift: {
    fuel: 150, exotic: 4,   // × the crossing's number
    cols: (n) => 4 + Math.min(3, n),
    leg: (n) => ({ length: 24 + 3 * n, count: 4 + Math.floor(n / 2), danger: 3 + 0.8 * (n - 1), scale: 5 + 3 * (n - 1), exotic: 1 + n }),
    nodes: {
      drift:  { w: 3, mix: { debris: 3, anomaly: 2, cache: 1 } },
      storm:  { w: 2, mix: { rocks: 3, debris: 2, cache: 1 } },
      hunt:   { w: 2, mix: { drone: 3, debris: 1, cache: 1 } },
      wreck:  { w: 2, mix: { derelict: 2, debris: 2, drone: 1 } },
      haven:  { w: 1, mix: { debris: 1 }, mend: 0.5 },
      shore:  { w: 0, mix: { debris: 2, anomaly: 1, cache: 1 } },
    },
    /** Star kinds on the far side. The first crossing always finds a black hole. */
    stars: {
      blackhole: { color: "#ff9a50", size: 22, solar: 0, trait: { exotic: 1.5 } },
      white:     { color: "#e8f0ff", size: 20, solar: 1.6, trait: { alloy: 1.4 } },
      neutron:   { color: "#a0f0ff", size: 10, solar: 0.5, trait: { data: 2.5 } },
      binary:    { color: "#ffe0a0", size: 24, solar: 2.2, trait: { ore: 1.6 } },
    },
    kinds: ["rocky", "icy", "gas", "belt", "ruin"],
    outpost: (n) => ({ alloy: Math.round(40000 * Math.pow(2.5, n - 1)), fuel: Math.round(5000 * Math.pow(2, n - 1)), exotic: 20 * n }),
    route: (n) => ({ length: 60 + 10 * n, fuel: 60 + 20 * n, danger: 3.5 + 0.8 * (n - 1), scale: 6 + 3 * (n - 1), exotic: 2 + n, count: 9 + n,
      mix: { drone: 3, rocks: 2, debris: 3, anomaly: 2, derelict: 2, cache: 2 }, survey: { alloy: 0.5 * n, data: 0.08 * n, exotic: 0.0005 * n } }),
    syllables: ["ka", "ve", "lo", "tir", "en", "or", "sa", "mu", "ry", "xe", "dra", "nol", "ith", "qua", "zan", "pel", "ost", "ul"],
  },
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
