// Scrap Circuit: every number in one place. See docs/SCRAP-CIRCUIT.md for what they are for.
// Distances are metres, speeds metres per second, times seconds, angles radians, money in cash.
// The race happens on a flat plane: x to the right (east), y down the screen (south).

export const DT = 1 / 120;           // the physics step: fixed, 120 per second

export const CONFIG = {
  // ---- How cars handle (shared by every car; each class scales some of it). The debug panel edits these live.
  handling: {
    steerRate: 6,         // how fast the steering moves to where you hold it (full lock per second × this)
    turnRate: 2.35,       // yaw speed at full lock (rad/s), before the class's own `turn`
    turnSpeed: 8,         // below this speed the car turns less (it has to roll to turn)
    // At speed, full lock turns only as fast as the tyres can hold (grip ÷ speed), times this: a little over
    // 1 gives a controlled drift. So holding a side always means "the tightest curve this car can make now",
    // which a thumb can control; going far past the grip would only throw the car into a slide.
    gripTurn: 1.2,
    yawFollow: 11,        // how fast the car's spin follows the steering
    brake: 26,            // braking (m/s²)
    reverse: 8,           // top speed backwards
    rolling: 2,           // slowing down with no throttle (m/s²)
    drag: 0.05,           // a little air drag (share of speed per second)
    scrub: 0.5,           // speed lost while sliding sideways (per m/s of slide, per second)
    handbrakeGrip: 0.45,  // grip left at the rear while the handbrake is on: the car drifts
    handbrakeTurn: 1.3,
    skidAt: 3.2,          // sliding faster than this sideways leaves skid marks
  },

  // ---- Car classes. top (m/s), accel (m/s²), grip (sideways m/s²), mass (kg), hp, turn (× turnRate), size,
  // what it carries, the price of each upgrade level (up) and of a repair per hp.
  cars: {
    // Each class as bought is about as quick as the one before with two levels of upgrades, and goes further.
    tincan:     { price: 0,     top: 30,   accel: 11,   grip: 21,   mass: 850,  hp: 80,  turn: 1.05, length: 3.8, width: 1.8,  ammo: 80,  mines: 3, oil: 2, turbo: 2, up: 250,  repair: 3 },
    mule:       { price: 3000,  top: 33.5, accel: 13,   grip: 22.5, mass: 1150, hp: 115, turn: 1.04, length: 4.3, width: 2.0,  ammo: 120, mines: 4, oil: 3, turbo: 3, up: 450,  repair: 4 },
    hornet:     { price: 6500,  top: 37,   accel: 15.5, grip: 24,   mass: 950,  hp: 100, turn: 1.12, length: 4.1, width: 1.85, ammo: 120, mines: 4, oil: 3, turbo: 3, up: 750,  repair: 5 },
    brute:      { price: 12000, top: 38,   accel: 15.5, grip: 24.5, mass: 1500, hp: 170, turn: 1.04, length: 4.6, width: 2.15, ammo: 160, mines: 6, oil: 4, turbo: 3, up: 1100, repair: 5 },
    viper:      { price: 20000, top: 41.5, accel: 18.5, grip: 26,   mass: 1050, hp: 125, turn: 1.14, length: 4.3, width: 1.9,  ammo: 160, mines: 5, oil: 4, turbo: 4, up: 1600, repair: 6 },
    juggernaut: { price: 32000, top: 42,   accel: 18,   grip: 26.5, mass: 1750, hp: 220, turn: 1.06, length: 4.8, width: 2.2,  ammo: 200, mines: 8, oil: 5, turbo: 4, up: 2200, repair: 6 },
  },
  carOrder: ["tincan", "mule", "hornet", "brute", "viper", "juggernaut"],

  // ---- Upgrades: four levels (0 = as bought, 1–3 bought). Each level multiplies by (1 + per × level).
  upgrades: {
    engine: { top: 0.05, accel: 0.1 },
    tyres:  { grip: 0.07, turn: 0.03 },
    armour: { hp: 0.2, mass: 0.05, ram: 0.1 },
    gun:    { damage: 0.25, rate: 0.1 },
    max: 3,
    cost: [1, 2, 3.5],          // × the class's `up` for level 1, 2, 3
    ramPlate: 1.2,            // × `up`, bought once
  },
  tradeIn: { car: 0.6, upgrades: 0.5 }, // what the dealer pays back for your car and what you spent on it

  // ---- Weapons
  gun: { rate: 7, speed: 150, life: 0.4, damage: 1.5, spread: 0.025, range: 55 },
  mine: { arm: 0.6, radius: 1.4, blast: 4, damage: 18, push: 11, life: 45 },
  oil: { radius: 3.4, life: 30, grip: 0.3, spin: 1.8, time: 0.7 },
  turbo: { time: 1.6, accel: 1.9, top: 1.32 },

  // ---- Hits and damage
  ram: {
    from: 3.5,            // closing speed (m/s) below which a bump does nothing
    damage: 1,            // hp per m/s of closing speed above `from`, shared out by mass
    plate: 1.9,           // a ram plate's nose hits do this much more, and the rammer takes half
    bounce: 0.3,
  },
  wall: { from: 5, damage: 0.55, bounce: 0.3, friction: 0.35 },
  damage: {
    slowest: 0.72,        // share of top speed left just before the car is wrecked
    smokeAt: 0.65,        // below this share of hp the car smokes
    fireAt: 0.25,         // and below this it burns
  },

  // ---- Things on the track
  pickups: { radius: 2.4, respawn: 14, repair: 0.3, ammo: 30 },

  // ---- A race
  race: {
    countdown: 3,
    gridRow: 8,           // metres between rows on the grid
    gridSide: 0.27,       // share of the track's width either side of the middle
    lapLimit: 80,         // a race that runs longer than laps × this ends (nothing should get there)
    finishWait: 0,        // seconds the race goes on after you finish (the others are placed by distance)
    freeAmmo: 40,         // every race starts with at least this many rounds, free
  },

  // ---- Computer drivers
  ai: {
    refGrip: 20,          // the racing line's speeds are worked out for this grip, then scaled per car
    refBrake: 16,
    lookBase: 7,          // they aim at a point this far ahead on their line…
    lookTime: 0.42,       // …plus this many seconds of their speed
    steerGain: 2.6,
    speedLook: 0.55,      // they brake for the line's speed this many seconds ahead
    stuckTime: 1.3,
    backTime: 1.0,
    fireCone: 0.13,
    fireRange: 48,
    styles: {
      // aim: share of chances they take to shoot; ram: how much they steer into cars; mine: how often they drop
      clean:  { aim: 0.25, ram: 0,   mine: 0.25, line: 0 },
      bully:  { aim: 0.9,  ram: 0.8, mine: 0.3,  line: 0 },
      sneaky: { aim: 0.45, ram: 0,   mine: 1,    line: 1 },
      grudge: { aim: 0.7,  ram: 0.5, mine: 0.5,  line: 0 },
    },
    gentle: 0.93,         // the "gentle rivals" setting: every rival drives at this share of their pace
  },

  // ---- Money and the season. Prize money for 1st–4th, a bonus per car you wreck, each cash pickup, ranking points.
  tiers: {
    easy:     { prize: [750, 450, 200, 0],    wreck: 150, cash: 50,  points: 1 },
    medium:   { prize: [1600, 950, 450, 0],   wreck: 280, cash: 80,  points: 2 },
    hard:     { prize: [3200, 1900, 900, 0],  wreck: 450, cash: 120, points: 3 },
    champion: { prize: [8000, 2000, 1000, 0], wreck: 600, cash: 120, points: 4 },
  },
  placePoints: [8, 4, 2, 0],
  stock: { ammo: { n: 40, price: 60 }, mines: { n: 1, price: 50 }, oil: { n: 1, price: 40 }, turbo: { n: 1, price: 80 } },
  freeRepair: 0.5,         // a car below half its hp can always be patched up to half, free
  startCash: 600,
  season: {
    rivals: 15,
    band: 5,               // rivals ranked 1–5 race in hard races, 6–10 in medium, 11–15 in easy
    startPoints: (rank) => 64 - rank * 4,   // rank 1 starts on 60, rank 15 on 4; you start on 0
    noise: 0.25,           // how much a rival's result in a race you're not in depends on luck
    otherRaces: 0.25,      // the chance a rival who isn't in your race races elsewhere that day
    prizeUp: 0.3,          // each new season pays this much more…
    skillUp: 0.04,         // …and every rival drives this much better
  },

  // ---- The view
  camera: {
    height: 32, tilt: 0.36, fov: 46,
    ahead: 0.6,            // looks this many seconds ahead of the car…
    aheadMax: 18,          // …but no further than this sideways…
    aheadMaxY: 7,          // …and up or down the screen (it is wide, not tall)
    speedLift: 0.32,       // rises this many metres per m/s of speed
    follow: 5,
  },
  touch: {
    zoneSplit: 0.5,        // two zones: the left part of the screen steers left
    stickRadius: 56,
    tiltRange: 0.42,       // radians of tilt for full lock
  },
};
