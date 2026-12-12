// TBD's numbers: how the planet is laid out and how far things are apart. Tune here, not in the code.
//
// Units are world units (wu). The robot is 24 wu across, about 1.5 m, so 1 m is about 16 wu.
// At full speed the robot drives 125 wu (8 m) a second: 1000 wu is 8 seconds of driving.

/**
 * Rings around the crashed pod. What you find depends on the ring you are in, so the start of the game is quiet and
 * unfolds outward: first only your pod, then only veins, then everything else.
 */
export const RING = {
  crash: 700,   // the crash site: only the pod and the wreckage of its landing (scrap along the skid mark)
  veins: 2000,  // from the crash site to here: only iron and copper veins
};
/** Where the Deep Dark starts: past it the zone level rises fast. */
export const DEEP = 7000;

/** Grids that place things (one candidate per cell), wu per cell. Bigger cells: more empty space between things. */
export const GRID = {
  scenery: 56,  // boulders, pebbles, drifts, cracks (decoration, painted into the ground)
  res: 420,     // veins, crystals, scrap
  place: 1300,  // vents, wrecks, probes, ruins, nests, machines, caves
  crater: 900,
};
/** How many grid cells get something. */
export const FILL = {
  veinRing: 0.17, // resource cells in the vein ring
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
