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
  veinRing: 0.035, // resource cells in the vein ring: a handful of veins besides the two starters (was 0.09: too many)
  res: 0.07,       // resource cells further out (was 0.15): fewer veins and crystals, more room to build
  place: 0.7,      // place cells further out
};

/** Ore veins: long seams across the ground, not a single point. Lengths and widths in wu. */
export const VEIN = { seg: 22, len: [240, 560], width: [6, 11], branch: 0.55 };
/** No vein reaches further than this from its centre (for looking things up by chunk). */
export const VEIN_REACH = 480;

export const SPEED = 125;          // wu per second at full stick
export const CELL = 64;            // wu per map cell
export const SCAN = { r: 1000, time: 1.8, cooldown: 4, wide: 1.6 }; // wide: the wide scanner (a fabricator upgrade) reaches this much further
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
export const HULL = { max: 100, dockRepair: 5, plating: 50 };
/** Charging, crafting and repairing happen this close to the pod or a dock. */
export const CAMP_R = 150;
/** How long a shutdown takes before you reboot, in seconds. */
export const SHUTDOWN = 2.2;

/** The pack: the most you can carry of each item (anything else: PACK_DEFAULT). Storage at a base holds the rest. */
export const PACK = { scrap: 60, iron: 60, copper: 60, core: 20, cell: 1, ironbar: 60, copperbar: 60, plate: 60, wire: 80, circuit: 40, frame: 20, drone: 6 };
export const PACK_DEFAULT = 40;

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

/**
 * Scrap is the side branch: it pays for the hero's upgrades (tools, the fabricator's upgrades, the hero's endless
 * research), never for the factory. Power and factory buildings are paid in what miners dig up, so the factory grows
 * through automation and never waits on how much scrap you found. Only the crash-site start (the first dock, the drill)
 * uses scrap, because the wreckage of the landing is all you have then. See docs/games/tbd/SCRAP.md.
 */
/** Things you make at your camp (the pod, or any charging dock): tools and upgrades for the hero. */
export const CRAFT = {
  drill: { cost: { scrap: 8 } },                        // mine veins by hand
  battery: { cost: { scrap: 12, copper: 8, core: 2 } }, // +BATTERY.module capacity
};
/**
 * Mid-tier things the quantum fabricator (a base building) makes for you, from your pack and the base's storage.
 * tool: made once (an upgrade for the hero); otherwise an item that goes into the pack. needs: a research first.
 */
export const FAB = {
  drone: { cost: { frame: 1, circuit: 2, core: 1 } },                       // a logistics drone, for a drone hub
  plating: { cost: { scrap: 25, plate: 20, frame: 2 }, tool: true },          // +HULL.plating hull
  scanner: { cost: { scrap: 20, wire: 10, circuit: 2 }, tool: true },         // the scan reaches SCAN.wide times further
  missiles: { cost: { scrap: 20, circuit: 12, frame: 4, core: 4 }, tool: true, needs: "missiles" }, // a missile rack on the hero
};

/**
 * Buildings, placed on the grid. w × h in squares; on: "free" squares, "ore" squares (a vein runs through them) or
 * "vent" squares. power: what it gives (+) or needs (-). cat: what it is for, which also sets where it may go:
 *   base     only inside a base: within BASE.r squares of a charging dock (the dock is the base's main building)
 *   power, factory, logistics   anywhere you can build
 * needs: a research before you can build it. Costs are paid from the pack, then from the storage of the base you are in.
 */
export const BUILD = {
  dock: { w: 2, h: 2, on: "free", cat: "base", cost: { cell: 1, scrap: 10 }, costMore: { iron: 25, copper: 15, core: 1 }, power: 2, light: 330 },
  storage: { w: 1, h: 1, on: "free", cat: "base", cost: { iron: 16, copper: 4 }, power: 0, light: 60, cap: 240 },
  portal: { w: 2, h: 2, on: "free", cat: "base", cost: { iron: 20, copper: 16, core: 3 }, power: -2, light: 180 },
  fab: { w: 2, h: 2, on: "free", cat: "base", cost: { ironbar: 10, copperbar: 10, core: 2 }, power: -2, light: 110 },
  solar: { w: 1, h: 1, on: "free", cat: "power", cost: { iron: 6, copper: 4 }, power: 2, light: 70 },
  thermal: { w: 1, h: 1, on: "vent", cat: "power", cost: { iron: 26, copper: 16 }, power: 30, light: 160 },
  pylon: { w: 1, h: 1, on: "free", cat: "power", cost: { iron: 4, copper: 4 }, power: 0, light: 50, reach: 10 },
  miner: { w: 1, h: 1, on: "ore", cat: "factory", cost: { iron: 8, copper: 4, core: 1 }, power: -1, rate: 12, hopper: 30, light: 60 },
  smelter: { w: 2, h: 2, on: "free", cat: "factory", cost: { iron: 22, copper: 8 }, power: -2, light: 140, recipes: ["ironbar", "copperbar"] },
  press: { w: 2, h: 2, on: "free", cat: "factory", cost: { ironbar: 10, copperbar: 4 }, power: -2, light: 90, recipes: ["plate", "wire"] },
  assembler: { w: 2, h: 2, on: "free", cat: "factory", cost: { plate: 12, wire: 16, ironbar: 6 }, power: -3, light: 100, recipes: ["circuit", "frame"], needs: "automation" },
  lab: { w: 2, h: 2, on: "free", cat: "factory", cost: { ironbar: 12, copperbar: 12, core: 4 }, power: -4, light: 120 },
  hub: { w: 2, h: 2, on: "free", cat: "logistics", cost: { ironbar: 12, copperbar: 8, core: 2 }, power: -2, light: 110 },
};
/** The order of the build panel, by category. */
export const BUILD_CATS = [["base", ["dock", "storage", "portal", "fab"]], ["power", ["solar", "thermal", "pylon"]], ["factory", ["miner", "smelter", "press", "assembler", "lab"]], ["logistics", ["hub"]]];

/**
 * A base: a charging dock is its main building. Base buildings (storage, portal, fabricator) go within BASE.r squares
 * of a dock's centre. A new dock goes at least BASE.apart squares from any other dock: bases don't overlap.
 */
export const BASE = { r: 8, apart: 12 };

/**
 * Recipes: what a factory building makes. in: what one run uses, out: what it makes, time: seconds per run at full
 * power (less power: slower). A machine keeps BUFFER runs of input, and stops when OUT_CAP of its product waits.
 */
export const RECIPES = {
  ironbar: { by: "smelter", in: { iron: 1 }, out: 1, time: 3 },
  copperbar: { by: "smelter", in: { copper: 1 }, out: 1, time: 3 },
  plate: { by: "press", in: { ironbar: 1 }, out: 1, time: 2 },
  wire: { by: "press", in: { copperbar: 1 }, out: 2, time: 2 },
  circuit: { by: "assembler", in: { plate: 1, wire: 3 }, out: 1, time: 5 },
  frame: { by: "assembler", in: { plate: 4, ironbar: 2 }, out: 1, time: 8 },
};
export const BUFFER = 4;
export const OUT_CAP = 20;

/**
 * Drone hubs: drones carry items between buildings inside a hub's reach (squares, from the hub's centre to a
 * building's centre). Hubs whose reach overlaps make one network. A drone flies hub → source → destination → hub;
 * the hub nearest to the source (the one the source belongs to) does the delivery.
 */
export const HUB = { reach: 6, reachMore: 9, drones: 3, max: 6, maxMore: 10 };
export const DRONE = { speed: 150, cargo: 5, handle: 0.5 };

/**
 * Research, in research centers: a tech takes `units` runs; every run uses `unit` (delivered by drones, or loaded by
 * hand) and takes `time` seconds per center at full power. Endless techs never end: every level costs more
 * (units × grow^level) and gives `per` more (battery capacity, weapon damage, drone speed). The hero's endless techs
 * (battery, weapons) run on scrap; the factory's (drones) don't.
 */
export const RESEARCH = {
  automation: { unit: { plate: 1, wire: 1 }, units: 20, time: 4 },
  logistics: { unit: { circuit: 1, plate: 1 }, units: 25, time: 5, after: "automation" },
  missiles: { unit: { circuit: 1, frame: 1 }, units: 20, time: 6, after: "automation" },
  battery: { unit: { circuit: 1, scrap: 2 }, units: 10, time: 5, after: "automation", endless: true, grow: 1.35, per: 0.25 },
  weapons: { unit: { circuit: 1, scrap: 2 }, units: 10, time: 5, after: "automation", endless: true, grow: 1.35, per: 0.2 },
  drones: { unit: { circuit: 1, wire: 2 }, units: 10, time: 5, after: "automation", endless: true, grow: 1.35, per: 0.15 },
};
/** The hero's battery in energy: a full battery without module or research is this many kWh. */
export const KWH = 2;
/** The missile rack (research, then made in the fabricator): fires by itself now and then, hits around where it lands. */
export const MISSILE = { r: 300, cooldown: 2.6, dmg: 34, splash: 46, speed: 420, cost: 1.2 };
/** Portals: travelling costs this much battery (%). */
export const PORTAL = { cost: 2 };
/** Ore in a miner's hopper is picked up when you drive this close. */
export const COLLECT_R = 70;
