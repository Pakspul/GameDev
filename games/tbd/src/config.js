// TBD's numbers: how the planet is laid out, how far things are apart, and the first 20 minutes (battery, gathering,
// crawlers, the build grid and what things cost). Tune here, not in the code.
//
// Units are world units (wu). The robot is 24 wu across, about 1.5 m, so 1 m is about 16 wu.
// At full speed the robot drives 125 wu (8 m) a second: 1000 wu is 8 seconds of driving.

/**
 * Rings around the crashed pod. What you find depends on the ring you are in, so the start of the game is quiet and
 * unfolds outward: first only your pod, then only veins, then everything else.
 * Scaled up on 2026-12-12: the Deep Dark was 1 minute from the pod, which left too little room to build.
 */
export const RING = {
  crash: 800,   // the crash site: only the pod and the wreckage of its landing (scrap, the broken-off solar cell)
  veins: 3200,  // from the crash site to here: only iron and copper veins
};
/** Where the Deep Dark starts: past it the zone level rises fast. About 3 minutes 10 seconds of straight driving. */
export const DEEP = 24000;

/** Grids that place things (one candidate per cell), wu per cell. Bigger cells: more empty space between things. */
export const GRID = {
  scenery: 56,  // boulders, pebbles, drifts, cracks (decoration, painted into the ground)
  res: 420,     // veins, crystals, scrap
  place: 1300,  // vents, wrecks, probes, ruins, nests, machines, caves
  crater: 900,
};
/** How many grid cells get something. */
export const FILL = {
  veinRing: 0.09, // resource cells in the vein ring (the ring is much bigger now: about a dozen veins)
  res: 0.15,     // resource cells further out
  place: 0.7,    // place cells further out
};

/** Ore veins: long seams across the ground, not a single point. Lengths and widths in wu. */
export const VEIN = { seg: 22, len: [240, 560], width: [6, 11], branch: 0.55 };
/** No vein reaches further than this from its centre (for looking things up by chunk). */
export const VEIN_REACH = 480;

export const SPEED = 125;          // wu per second at full stick
export const CELL = 64;            // wu per map cell
export const SCAN = { r: 1000, time: 1.8, cooldown: 4 };
export const FIND_R = 150;         // things you drive past within this distance go on the map

// ---- The first 20 minutes ------------------------------------------------------------------------------------------

/**
 * The hero's battery, in percent of a full one. Everything costs charge; the darker the land, the more driving costs.
 * The pod's emergency cell charges you slowly, and only to half; a charging dock charges you fully, and fast.
 */
export const BATTERY = {
  start: 15,       // you wake up nearly empty
  drive: 0.25,     // per second at full speed, near the pod (100% is about 6½ minutes of driving)
  dark: 1.5,       // × (1 + dark × darkness): in the Deep Dark driving costs 2.5× as much
  idle: 0.01,      // per second, standing still
  scan: 2,         // per scan
  gather: 0.05,    // per second of picking up or mining
  zap: 0.35,       // per zap
  pod: { rate: 1.2, max: 50 },   // per second, near the pod: its emergency cell is almost spent
  dock: { rate: 6 },             // per second, on a charging dock
  reboot: { pod: 15, dock: 40 }, // after a shutdown you wake up here with this much
  module: 50,      // a battery module adds this much capacity
};
/** The hero's hull: crawlers bite it. At 0, or with an empty battery, the hero shuts down. */
export const HULL = { max: 100, dockRepair: 5 };
/** Charging, crafting and repairing happen this close to the pod or a dock. */
export const CAMP_R = 150;
/** How long a shutdown takes before you reboot, in seconds. */
export const SHUTDOWN = 2.2;

/** The pack: the most you can carry of each item. No storage yet: what you have is what you carry. */
export const PACK = { scrap: 60, iron: 60, copper: 60, core: 20, cell: 1 };

/** Gathering: how close you stand, and seconds per pile (scrap, the cell) or per ore (a vein, with the hand drill). */
export const GATHER = { r: 34, scrap: 1.2, cell: 1.8, ore: 0.9 };
/** Scrap piles at the crash site, besides the three on the skid mark, and how much a pile holds. */
export const CRASH_SCRAP = { piles: 7, amount: [3, 5] };

/** The arc zapper: fires by itself at the nearest crawler in range. */
export const ZAP = { r: 130, cooldown: 0.5, dmg: 12 };
/** Crawlers: they guard their nest, chase you on a leash, bite, and drop a core when they die. */
export const CRAWLER = {
  speed: 72, leash: 170, aggro: 230, reach: 20, biteCooldown: 1.1, respawn: 90,
  hp: (lvl) => 18 + 8 * lvl,
  bite: (lvl) => 2 + 1.2 * lvl,
};

// ---- Building ------------------------------------------------------------------------------------------------------

/** The build grid: squares of SQ wu, the same as the map cells. A vein's squares take miners only. */
export const SQ = 64;
/** You build around the hero: the square you build on must be this close. */
export const BUILD_R = 380;
/** A machine takes power from a source this many squares away, or closer (between their edges). */
export const POWER_R = 4;

/** Things you make at your camp (the pod, or the charging dock): tools and upgrades for the hero. */
export const CRAFT = {
  drill: { cost: { scrap: 8 } },                      // mine veins by hand
  battery: { cost: { iron: 12, copper: 8, core: 2 } }, // +BATTERY.module capacity
};
/**
 * Buildings, placed on the grid. w × h in squares; on: "free" squares or "ore" squares (a vein runs through them).
 * power: what it gives (+) or needs (-). A miner fills its hopper with the ore of its square while it has power.
 */
export const BUILD = {
  dock: { w: 2, h: 2, on: "free", cost: { cell: 1, scrap: 10 }, power: 1, light: 330, max: 1 },
  solar: { w: 1, h: 1, on: "free", cost: { scrap: 6, copper: 4 }, power: 2, light: 70 },
  miner: { w: 1, h: 1, on: "ore", cost: { iron: 8, copper: 4, core: 1 }, power: -1, rate: 12, hopper: 30, light: 60 },
};
/** Ore in a miner's hopper is picked up when you drive this close. */
export const COLLECT_R = 70;
