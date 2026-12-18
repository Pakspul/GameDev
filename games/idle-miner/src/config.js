// Idle Miner: every number in one place (docs/IDLE-MINER.md). Metres, seconds, tonnes (t) and dollars.
//
// One site, seen from the south: x to the east, z to the south (toward the camera). The pit starts as a patch of
// grass marked with stakes around (0, 0) and grows deeper and wider as it is dug, with benches and a ramp. The
// haul road runs from the top of the ramp to the wash plant in the north-east. The office is south-east.
//
// The game is a chain of three steps, and the slowest one sets the pace (the HUD shows all three):
//   dig  (you, miners, excavators)  →  haul  (carried by hand, later trucks)  →  wash  (the plant: $ per tonne)
export const CONFIG = {
  site: {
    bounds: { x0: -24, x1: 40, z0: -30, z1: 20 },   // the fence
    spawn: [5, 5],           // where you start: next to the stakes (the pit grows over it later)
    // The pit, as it looks: never deeper than `maxShown` on screen, whatever the real depth.
    bench: { h: 1, wall: 0.6, step: 1.6 },          // bench height, the wall's width, wall plus ledge
    maxShown: 6.5,
    floor: { x: [2, 4.5], z: [1.6, 3.4] },          // half sizes of the floor: a fresh hole … from 3 m shown
    ramp: { w: 2.4, margin: 1.4 },
    // The plant's pad: trucks drive past the stockpile to the turn, back up to the tip and dump on the pile.
    turn: [22, -14.5], tip: [18.5, -17.2], pile: [16.9, -19.4],
    hopper: [21.6, -21.2],       // the plant's feed; by hand you tip at its front
    tipByHand: [21.6, -19.2],
    roadJoin: [14.5, -15.4],     // where the haul road leaves for the pad
    office: [19, 3], workshop: [27, 4], fuel: [24.5, 8.5],
    zone: 1.1,                   // how close you must come to a spot to use it
  },

  // Real depth from the tonnes dug: deeper metres take more digging, as a real pit does (it widens as it deepens).
  depth: { per: 0.12, pow: 0.4 },                   // depth = (tonnes / per) ^ pow

  // What a tonne is worth depends on how deep it was dug (before washing). `from` in metres. Deeper rock is
  // harder: `hard` multiplies the time it takes to dig (by hand or machine).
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

  // You, the boss. A load is a shovelful: 10 kg.
  load: 0.01,
  player: {
    walk: 3.6, dig: 0.9, maxSlope: 1.1,
    upgrades: {
      tool: { name: ["shovel", "pick", "jackhammer", "drill"], power: [1, 1.6, 2.6, 4.2], price: [0, 120, 3000, 90000] },
      bag: { size: [5, 8, 12, 18, 25], price: [0, 60, 900, 12000, 200000] },
      boots: { speed: [1, 1.25, 1.5, 1.8], price: [0, 200, 5000, 120000] },
    },
  },

  // Hired miners: they dig by hand and carry up the ramp to the plant, until a truck does the carrying.
  worker: {
    walk: 2.6, dig: 1.3, bag: 4,
    price: 20, grow: 1.6, max: 6,
  },
  tools: { name: ["shovel", "pick", "jackhammer", "drill"], power: [1, 1.6, 2.6, 4.2], price: [0, 150, 2500, 40000] },

  // Trucks: load on the pit floor, drive up the ramp and the haul road, back up to the stockpile and tip.
  // The fleet's model is one upgrade for every truck. `speed` in m/s empty; loaded a bit slower, slower still up the ramp.
  truck: {
    price: 200, grow: 1.8, max: 8, needsDepth: 3,
    load: 3, dump: 3, wait: 8,              // seconds to load and to tip; a truck leaves half-empty after `wait`
    loaded: 0.8, ramp: 0.75,                // speed factors: carrying, and on the ramp
    tiers: [
      { id: "dumper", t: 3, speed: 4, model: "dumper", scale: 1, price: 0 },
      { id: "hauler12", t: 12, speed: 4.5, model: "hauler", scale: 0.8, price: 8000 },
      { id: "hauler30", t: 30, speed: 5, model: "hauler", scale: 0.88, price: 70000 },
      { id: "hauler60", t: 60, speed: 5, model: "hauler", scale: 0.95, price: 600000 },
      { id: "rigid150", t: 150, speed: 5.5, model: "rigid", scale: 0.98, price: 6e6 },
      { id: "rigid320", t: 320, speed: 6, model: "rigid", scale: 1.1, price: 6e7 },
    ],
  },

  // The haul road: wider, harder and watered against dust, so the trucks go faster.
  road: { speed: [1, 1.25, 1.5, 1.8, 2.2], price: [0, 4000, 50000, 600000, 8e6] },

  // Excavators: one in each free corner of the pit floor; they fill the trucks (or the muck pile while none is there).
  excavator: {
    price: 1500, grow: 3, max: 3, needsDepth: [3, 15, 40],
    cycle: 5,                               // seconds per bucket, before hardness
    tiers: [
      { bucket: 0.4, scale: 0.78, price: 0 },
      { bucket: 1.2, scale: 0.88, price: 12000 },
      { bucket: 3.5, scale: 1, price: 120000 },
      { bucket: 10, scale: 1.08, price: 1.2e6 },
      { bucket: 28, scale: 1.15, price: 1.2e7 },
      { bucket: 70, scale: 1.22, price: 1.5e8 },
    ],
  },

  // Drilling and blasting: loosens hard rock, so everyone digs it faster. `cut` takes that share off the hardness.
  blasting: { needsDepth: 30, cut: [0, 0.35, 0.55, 0.7, 0.8], price: [0, 15000, 200000, 2.5e6, 3e7], every: 45 },

  // The wash plant: how many tonnes an hour it washes, and how much of the value it recovers.
  plant: {
    rate: [30, 150, 500, 1500, 4500, 13000, 40000, 120000],     // t/h
    ratePrice: [0, 250, 3000, 20000, 120000, 700000, 4e6, 3e7],
    recovery: [0.5, 0.6, 0.7, 0.8, 0.88, 0.94, 0.98],
    recoveryPrice: [0, 600, 8000, 100000, 1.2e6, 1.5e7, 2e8],
    feed: 90,                               // the stockpile holds this many seconds of washing (or 4 truckloads)
  },

  // The muck pile on the pit floor, where miners tip and trucks load: so many truckloads.
  muck: 3,

  // Time away: the site keeps working while the game is closed, up to this long.
  away: { cap: 12 * 3600, step: 1, min: 60 },
};
