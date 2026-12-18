// Idle Miner: every number in one place (docs/IDLE-MINER.md). Metres and seconds; money in dollars.
//
// A plot is a 20 × 20 m square of land with a pit in the middle. Plot k (0, 1, 2, …) lies north of the
// one before it, at z = -k * plot.size. Local coordinates inside a plot: x to the east, z to the south
// (toward the camera), the pit's opening centred on (0, 0).
export const CONFIG = {
  plot: {
    size: 20,
    // The pit: the opening at ground level, and the floor you walk on at the bottom (smaller: the walls slope).
    opening: { x0: -5, x1: 5, z0: -4, z1: 4 },
    floor: { x0: -3.2, x1: 3.2, z0: -2.4, z1: 2.6 },
    // Spots on the north rim (the wall that faces the camera) and on the floor below them.
    ladderTop: [-2.6, -4.7], ladderFoot: [-2.6, -1.9],
    liftTop: [2.6, -4.8], liftFoot: [2.6, -1.9],
    bin: [0, -6.4],
    binFront: [0, -5.35],    // where you stand to tip into the bin
    blast: [6.6, -6.2],      // the dynamite shed
    office: [-7, -7.2],
    spawn: [0, 6.5],
    zone: 0.75,              // how close you must come to a ladder, lift or bin to use it
    loadsPerMeter: 20,        // loads dug out for the pit to go a metre deeper
  },

  // Each plot's ground is worth more than the one before. Plot 0 is yours from the start.
  plots: [
    { price: 0, value: 1 },
    { price: 12000, value: 3 },
    { price: 450000, value: 9 },
    { price: 18e6, value: 27 },
  ],

  // What a load is worth depends on how deep it was dug. `from` in metres; `value` per load on plot 0.
  // Deeper rock is harder: `hard` multiplies the time it takes to dig a load (by hand or machine).
  layers: [
    { id: "topsoil", from: 0, value: 1, hard: 1, color: "#7b5131" },
    { id: "clay", from: 5, value: 2, hard: 1.3, color: "#b8673b" },
    { id: "gravel", from: 15, value: 3, hard: 1.6, color: "#9a8e7d" },
    { id: "stone", from: 30, value: 5, hard: 2, color: "#767a82" },
    { id: "copper", from: 60, value: 9, hard: 2.5, color: "#c77a45" },
    { id: "iron", from: 100, value: 15, hard: 3.2, color: "#8e5546" },
    { id: "silver", from: 160, value: 26, hard: 4, color: "#b9c0cc" },
    { id: "gold", from: 250, value: 45, hard: 5, color: "#d9ad3c" },
    { id: "gems", from: 400, value: 80, hard: 6.5, color: "#45b9c9" },
    { id: "crystal", from: 650, value: 140, hard: 8, color: "#a77be0" },
  ],

  // You, the boss. You walk, dig and carry; your own upgrades are in "You".
  player: {
    walk: 3.6, climb: 1.6, dig: 0.9, bag: 5,
    // How deep the ladder feels: the climb always takes at least this long.
    minClimb: 1.2,
    upgrades: {
      tool: { name: ["shovel", "pick", "jackhammer", "drill"], power: [1, 1.6, 2.6, 4.2], price: [0, 120, 3000, 90000] },
      bag: { size: [5, 8, 12, 18, 25], price: [0, 60, 900, 12000, 200000] },
      boots: { speed: [1, 1.25, 1.5, 1.8], price: [0, 200, 5000, 120000] },
    },
  },

  // Hired miners. They walk, climb, dig and carry like you, a bit slower, until the lift does their climbing.
  worker: {
    walk: 2.6, climb: 1.1, dig: 1.3, bag: 4,
    price: 20, grow: 1.55,           // the n-th worker on a plot costs price * grow^n * the plot's value
    max: 8,
  },

  // Tools for everyone on a plot (the workers): each tier digs faster.
  tools: { power: [1, 1.6, 2.6, 4.2], price: [0, 300, 6000, 150000] },

  // The lift: carries ore up for the workers, who then stay down and only dig. Also takes you up and down.
  lift: {
    price: 400,
    speed: [4, 6, 9, 14, 20, 30],      // m/s per level
    load: [20, 35, 60, 100, 160, 250],     // loads per trip
    levelPrice: [0, 1500, 9000, 50000, 300000, 2e6],
    stop: 1.2,                          // seconds to load or tip at each end
    heap: 3,                            // the heap at its foot holds this many lift loads; diggers wait when it's full
  },

  // Excavators: dig on the floor and tip into the lift's heap. They need the lift.
  excavator: {
    price: 2500, grow: 3, max: 3,
    loads: 3, cycle: 4.2,               // loads per bucket, seconds per bucket at level 0
    power: [1, 1.5, 2.2, 3.2],
    levelPrice: [0, 25000, 200000, 1.5e6],
    needsDepth: 12,
  },

  // Dynamite: a charge every so often blows loose a heap of rock (and takes the pit deeper). Needs stone.
  dynamite: {
    price: 8000, needsDepth: 30,
    every: [40, 30, 22, 15],            // seconds between blasts per level
    loads: [40, 60, 90, 140],           // loads blown loose per blast
    levelPrice: [0, 80000, 500000, 4e6],
  },

  // Time away: the site keeps working while the game is closed, up to this long.
  away: { cap: 12 * 3600, step: 1, min: 60 },

  // Prices are rounded to "nice" numbers.
  round: [1, 5, 10, 25, 50, 100],
};
