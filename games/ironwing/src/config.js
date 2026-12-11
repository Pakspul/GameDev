// Ironwing: every number in one place. The field, the ship, every part you can buy (with its ten levels),
// enemies, bullet patterns, bosses and difficulty. The rules (engine.js, weapons.js, shop.js) read only
// from here, and tests/ironwing/rules.test.mjs checks the balance (damage per energy, damage per credit).
//
// Units: the field is 360 × 640 units, time in seconds, speeds in units per second. Energy is made by the
// generator, stored in its capacity, and every shot costs some. "Level" of a part means its upgrade level 1–50:
// levels 1–10 are tuned by hand, past 10 a part keeps its shape and its numbers grow along the curve.

export const W = 360, H = 640;

/** The damage per second a front gun should do at level L when it has all the energy it wants. */
export const CURVE = { base: 7, step: 1.22 };
export const ref = (L) => CURVE.base * Math.pow(CURVE.step, L - 1);
/** The highest level of a part. Levels 1–10 are tuned by hand (`lin` and the tables below); past 10 a part
 *  keeps its shape (`hold`: rate, streams, charge time) and its strength grows by CURVE.step a level (`grow`:
 *  damage, energy, shield, hull), so every level past 10 is worth one curve step more than the one before. */
export const MAX_LV = 50;
/** Damage per hit that puts a gun on `mult` × the curve, from its rate and number of streams per level. */
function perHit(rate, n, mult) { return rate.map((r, i) => +((ref(i + 1) * mult) / (r * n[i])).toFixed(3)); }
const lin = (a, b) => Array.from({ length: 10 }, (_, i) => +(a + ((b - a) * i) / 9).toFixed(3));
/** A ten-level table carried on to MAX_LV: the same as level 10 (hold), or one curve step more a level (grow). */
const hold = (a) => a.concat(Array(MAX_LV - a.length).fill(a[a.length - 1]));
const grow = (a, g = CURVE.step) => a.concat(Array.from({ length: MAX_LV - a.length }, (_, k) => +(a[a.length - 1] * g ** (k + 1)).toFixed(3)));
/** What an upgrade costs past level 10, on top of `up` × level: × this for every level past 9. */
export const PRICE_STEP = 1.3;

export const CONFIG = {
  W, H, hz: 60,
  scroll: 36,              // the ground moves this fast while the level runs; it stops for the boss
  flyIn: 2.2,              // seconds of the ship flying in with the level name
  bossDelay: 2.0,          // seconds between the end of the map and the boss showing
  bossEnter: 3.0,          // seconds the boss takes to fly into place
  winDelay: 2.8,           // seconds between the boss exploding and the result
  loseDelay: 1.6,
  ship: {
    hit: 3, assistHit: 2,  // the real hitbox: a dot in the middle of the ship
    body: 11,              // for touching enemies (they hurt) and pickups
    keySpeed: 290,         // keys and gamepad
    follow: 1500,          // the most the ship moves per second towards your finger
    startY: 560, margin: 12,
    pickup: 26, magnet: 96, magnetSpeed: 420,
    invuln: 0.12,          // a moment after a hit in which nothing else hurts
  },
  shieldFloor: 0.4,        // the shield only recharges while the energy store is above this fraction
  shieldEnergy: 1.4,       // energy per shield point
  contact: { player: 14, enemy: 10 },   // ramming an enemy: damage to you, damage to it
  bullet: { orb: { r: 4, dmg: 5 }, dart: { r: 3.5, dmg: 5 }, big: { r: 7, dmg: 9 } },
  powerMax: 10,            // a power-up raises the front gun by one level until the end of the level, up to this
  repair: { shield: 12, hull: 8 },
  credit: { small: 5, big: 25 },
  specialStart: 0.5,       // the special starts each level half charged
  cell: 48,                // the hit grid's cell size
  pools: { shots: 420, bullets: 700, enemies: 96, pickups: 120, fx: 500, arcs: 24, smoke: 300 },
  // A SAM site's missile: starts slow, speeds up, turns towards the ship at most `turn` radians a second (so a
  // sharp turn always shakes it off), and pops when its fuel runs out. Speed and turn scale like enemy bullets
  // (difficulty, assist). It leaves a puff of smoke every `puff` seconds.
  missile: { speed: 70, accel: 190, vmax: 215, turn: 1.55, fuel: 3.6, dmg: 12, puff: 0.03 },
  // Army bases (levels/bases.js). While a base's radar stands, its SAM sites fire `radarEvery` × as often (the
  // warning stays) and their missiles turn `radarTurn` × as fast. Planes roll down the runway once they're `jet.go`
  // units down the screen, speeding up to `jet.lift`, then fly at `jet.speed` and steer `jet.steer` towards the ship.
  // Helicopters rise for `heli.rise` s once `heli.go` units down, hover `heli.hover` s at y `heli.hy` (± 40) facing
  // the ship, then leave sideways. A fuel tank's blast hurts every ground thing within `blast.r` (× the level's hp).
  base: {
    radarEvery: 0.7, radarTurn: 1.3,
    jet: { go: 80, accel: 160, lift: 150, speed: 175, steer: 55 },
    heli: { go: 70, rise: 1.2, hover: 6, hy: 170, approach: 80, follow: 50, leave: 130 },
  },
  difficulty: {
    easy:   { speed: 0.82, count: 0.65, every: 1.3 },
    normal: { speed: 1,    count: 1,    every: 1 },
    hard:   { speed: 1.18, count: 1.35, every: 0.82 },
  },
  assist: { speed: 0.82 },
  stars: [0.5, 0.75, 0.92], // share of enemies destroyed for 1, 2 and 3 stars
};

// ---- Parts --------------------------------------------------------------------------------------------------
// Every part: slot, price (credits), up (an upgrade from level L to L+1 costs up × L), and its numbers per level.
// Selling gives back everything spent on that part, so a choice is never permanent.
// Guns: rate = volleys per second, n = streams (or missiles, or jumps), dmg = damage per hit, eff = energy per
// point of damage. `mult` is where the gun sits against CURVE (single target, with all the energy it wants);
// spread and seeking guns sit lower because they hit more often or more targets. focus: the share of a volley
// that hits one big target (the fan's outer streams miss); the arc gun's n is its jumps, each to a new enemy
// and each `falloff` × the one before, so its single-target damage is rate × dmg. Energy per volley is
// eff × dmg × n (streams), or eff × dmg × `hits` where a part sets it.
const ONE = Array(MAX_LV).fill(1);
const gun = (rate, n) => ({ rate: hold(rate), n: hold(n) });
const needle = gun(lin(7, 11.5), [1, 1, 2, 2, 2, 3, 3, 3, 4, 4]);
const fan = gun(lin(5, 7), [3, 3, 5, 5, 5, 7, 7, 7, 9, 9]);
const lance = gun(lin(2.2, 3.6), [1, 1, 1, 1, 2, 2, 2, 2, 3, 3]);
const seek = gun(lin(2.4, 3.4), [1, 1, 2, 2, 2, 3, 3, 4, 4, 4]);
const arc = gun(lin(4, 6), [2, 2, 3, 3, 4, 4, 5, 5, 6, 6]);
const wings = gun(lin(4, 6), [2, 2, 2, 2, 4, 4, 4, 4, 6, 6]);
const rockets = gun(lin(2, 3.4), [1, 1, 2, 2, 2, 2, 3, 3, 4, 4]);
const flak = gun(lin(1.1, 2), [1, 1, 1, 2, 2, 2, 2, 3, 3, 3]);
const podgun = gun(lin(5, 8), [1, 1, 1, 1, 2, 2, 2, 2, 2, 2]);
const hunter = gun(lin(2.6, 4.4), [1, 1, 1, 1, 1, 1, 2, 2, 2, 2]);
const twin = gun(lin(3.2, 4.6), [2, 2, 2, 2, 4, 4, 4, 4, 6, 6]);

export const PARTS = {
  // Front guns
  needle: { slot: "front", price: 0, up: 40, eff: 0.6, mult: 1, ...needle, dmg: perHit(needle.rate, needle.n, 1), speed: 900 },
  fan: { slot: "front", price: 350, up: 55, eff: 0.62, mult: 0.85, ...fan, dmg: perHit(fan.rate, fan.n, 0.85 / 0.66), focus: 0.66, arc: hold(lin(0.42, 0.9)), speed: 720 },
  lance: { slot: "front", price: 600, up: 70, eff: 0.55, mult: 1.2, ...lance, dmg: perHit(lance.rate, lance.n, 1.2), speed: 520, pierce: true },
  seekers: { slot: "front", price: 800, up: 80, eff: 0.68, mult: 0.9, ...seek, dmg: perHit(seek.rate, seek.n, 0.9), speed: 260, accel: 700, turn: 6.5 },
  arc: { slot: "front", price: 1000, up: 90, eff: 0.7, mult: 0.8, ...arc, dmg: perHit(arc.rate, ONE, 0.8), range: 240, jump: 120, falloff: 0.7, hits: 1.6 },
  // Blueprint parts (`bp`: the region whose bosses drop the blueprint): can't be bought before that. Europe:
  twin: { slot: "front", bp: "europe", price: 1400, up: 95, eff: 0.52, mult: 1.15, ...twin, dmg: perHit(twin.rate, twin.n, 1.15), speed: 760 },
  // Secondary guns: about half a front gun, firing ahead next to it. Wing guns: streams from the wing tips, wider
  // apart as they grow (`gap`: the first pair's distance from the middle). Rockets: from under the wings in turn,
  // launched slow (`speed`), speeding up by `accel` to `vmax`; few, heavy hits. Flak: shells that burst after `fuse`
  // seconds (or on a hit) and hurt everything within `blast`; `splash`: about how many targets a burst catches,
  // for the ship's power (shop.js), so a flak ship meets levels as hard as it really is.
  wings: { slot: "second", price: 250, up: 35, eff: 0.6, mult: 0.45, ...wings, dmg: perHit(wings.rate, wings.n, 0.45), speed: 820, gap: 13 },
  rockets: { slot: "second", price: 300, up: 40, eff: 0.58, mult: 0.5, ...rockets, dmg: perHit(rockets.rate, rockets.n, 0.5), speed: 120, accel: 1100, vmax: 760 },
  flak: { slot: "second", price: 500, up: 55, eff: 0.6, mult: 0.5, ...flak, dmg: perHit(flak.rate, flak.n, 0.5), speed: 420, fuse: 0.55, blast: hold(lin(34, 56)), splash: 2 },
  // Side pods, one per side: about a third of a front gun each
  podgun: { slot: "pod", price: 200, up: 30, eff: 0.6, mult: 0.3, ...podgun, dmg: perHit(podgun.rate, podgun.n, 0.3), speed: 820 },
  hunter: { slot: "pod", price: 400, up: 45, eff: 0.62, mult: 0.32, ...hunter, dmg: perHit(hunter.rate, hunter.n, 0.32), speed: 600 },
  guard: { slot: "pod", price: 300, up: 40, guard: hold(lin(9, 15)), cool: hold(lin(1.4, 0.55)) },  // blocks a bullet, then cools down
  // Generators: energy per second and how much they store
  cell: { slot: "gen", price: 0, up: 40, rate: grow(lin(7, 25)), cap: grow(lin(24, 50)) },
  reactor: { slot: "gen", price: 700, up: 70, rate: grow(lin(12, 42)), cap: grow(lin(40, 80)) },
  sun: { slot: "gen", price: 1600, up: 110, rate: grow(lin(18, 62)), cap: grow(lin(60, 120)) },
  dynamo: { slot: "gen", bp: "europe", price: 1500, up: 105, rate: grow(lin(21, 70)), cap: grow(lin(34, 78)) }, // more a second than a sun core, a smaller store
  // Shields: points, points back per second (paid in energy), seconds after a hit before it recharges
  film: { slot: "shield", price: 0, up: 35, cap: grow(lin(10, 32)), regen: grow(lin(3, 7)), delay: 2 },
  lattice: { slot: "shield", price: 500, up: 60, cap: grow(lin(18, 54)), regen: grow(lin(5, 11)), delay: 1.6 },
  bastion: { slot: "shield", price: 1200, up: 90, cap: grow(lin(32, 90)), regen: grow(lin(4, 9)), delay: 2.2 },
  // Blueprint parts (`bp`: the region whose bosses hand out the blueprint; until you have it, it can't be bought).
  // The North Pole: a generator built for the cold (stores a lot, so a big volley never runs dry) and a thin shield
  // that's back almost at once.
  frostcore: { slot: "gen", price: 1400, up: 100, bp: "northpole", rate: grow(lin(15, 54)), cap: grow(lin(90, 170)) },
  rime: { slot: "shield", price: 1000, up: 80, bp: "northpole", cap: grow(lin(16, 46)), regen: grow(lin(8, 16)), delay: 0.9 },
  // Blueprints from the Mountains' bosses (bp: the region whose bosses drop it): a generator driven by meltwater
  // and a shield that's thick and comes back quickly.
  torrent: { slot: "gen", price: 2200, up: 125, rate: grow(lin(22, 74)), cap: grow(lin(70, 140)), bp: "mountains" },
  glacier: { slot: "shield", price: 1800, up: 105, cap: grow(lin(40, 110)), regen: grow(lin(6, 13)), delay: 1.8, bp: "mountains" },
  // The hull: the ship's real health, repaired for free in the hangar
  frame: { slot: "hull", price: 0, up: 50, hull: grow(lin(40, 112)) },
  // Specials: one button, a charge time
  pulse: { slot: "special", price: 0, up: 50, charge: hold(lin(24, 14)), dmg: grow(lin(30, 110)) },
  beam: { slot: "special", price: 500, up: 60, charge: hold(lin(22, 13)), dps: grow(lin(55, 150)), dur: 1.8, width: 26 },
  swarm: { slot: "special", price: 650, up: 65, charge: hold(lin(22, 13)), n: hold([8, 8, 9, 10, 10, 11, 12, 13, 14, 16]), dmg: grow(lin(9, 22)), speed: 240, accel: 600, turn: 7 },
};

export const SLOTS = ["front", "second", "podL", "podR", "gen", "shield", "hull", "special"];
/** Which parts fit which slot (both pod slots take pods). */
export const slotKind = (slot) => (slot === "podL" || slot === "podR" ? "pod" : slot);
export const partsFor = (slot) => Object.keys(PARTS).filter((id) => PARTS[id].slot === slotKind(slot));
/** The ship you start with. Empty slots are null. */
export const START_SHIP = {
  front: { id: "needle", lv: 1 }, second: null, podL: null, podR: null,
  gen: { id: "cell", lv: 1 }, shield: { id: "film", lv: 1 }, hull: { id: "frame", lv: 1 }, special: { id: "pulse", lv: 1 },
};
export const START_CREDITS = 150;

// ---- Enemies ------------------------------------------------------------------------------------------------
// hp is multiplied by the level's `hp`; credit is what it drops. ground: sits on the map and moves with it.
export const ENEMIES = {
  dart:   { hp: 3,   r: 11, credit: 5,  fire: "aimed",  shape: "dart", shot: "gsh30" },
  // shot: what its bullets look like, its real weapon instead of an orb or a dart (render.js LOOKS: missiles and rockets
  // "pl10", "hydra", "s8"; tracers by calibre "pkm", "m2", "gsh23", "zu23", "gau22", "gau23", "gsh30", "2a42", "d56t",
  // "ak176", "m256", "rh120"); one for all its guns, or a list with one per gun. Their size and damage stay the
  // pattern's, so a shot changes nothing in the fight
  wasp:   { hp: 6,   r: 12, credit: 8,  fire: "aimed3", shape: "wasp", shot: "pl10" },
  // props: propellers, drawn turning (edge on, a blurred bar) at [x, y, size] on its sprite, nose down (the Shahed-136's
  // behind its tail, the AC-130's in front of its four engines)
  drone:  { hp: 1.5, r: 8,  credit: 2,  fire: null,     shape: "drone", props: [[0, -7.9, 1]] },
  diver:  { hp: 5,   r: 11, credit: 10, fire: null,     shape: "diver", behind: true },
  // A light helicopter (the AH-6 Little Bird): small, in pairs, rocket pods that fire quick bursts. `rotor`: its
  // main rotor is drawn turning on top, at that size of the heli's; `blades`: 5 or 8 (sprite "rotor5", "rotor8"), else 4 ("rotor").
  littlebird: { hp: 4, r: 9, credit: 9, fire: "burst3", shape: "littlebird", rotor: 0.62, blades: 5, shot: "hydra" },
  brute:  { hp: 45,  r: 22, credit: 40, fire: "ring10", shape: "brute", shot: "gau23", props: [[5.8, 10.6, 0.7], [-5.8, 10.6, 0.7], [11.2, 10.6, 0.7], [-11.2, 10.6, 0.7]] },
  turret: { hp: 12,  r: 13, credit: 15, fire: "burst3", shape: "turret", ground: true, shot: "zu23n" },
  tank:   { hp: 16,  r: 13, credit: 18, fire: "aimed",  shape: "tank", ground: true, speed: 20, shot: "m256" },
  bunker: { hp: 34,  r: 18, credit: 30, fire: "fan5",   shape: "bunker", ground: true, shot: "kpvt" },
  // facing "down": always faces down the screen, at you, also when it backs away (the Mi-26, under its rotor)
  warden: { hp: 240, r: 30, credit: 160, fire: ["spiral3", "aimed3"], shape: "warden", mini: true, rotor: 1.65, blades: 8, facing: "down", shot: ["gsh23", "s8"] },
  // SAM sites: no bullets, but a launcher that warns (turns to you, a light blinks for `warn` s), then fires
  // `n` missiles; `every` is the time between launches (scaled by difficulty like a gun's volleys).
  sam:      { hp: 20, r: 13, credit: 22, fire: null, shape: "sam", ground: true, launcher: { every: 3.4, warn: 0.8, n: 1, first: 1.1 } },
  sam2:     { hp: 30, r: 15, credit: 34, fire: null, shape: "sam2", ground: true, launcher: { every: 4.2, warn: 0.8, n: 2, first: 1.4 } },
  samtruck: { hp: 18, r: 13, credit: 26, fire: null, shape: "samtruck", ground: true, speed: 18, launcher: { every: 4, warn: 0.8, n: 1, first: 1.6 } },
  // A missile from a SAM site (numbers in CONFIG.missile). Not counted for stars: it's a shot, not a target.
  missile:  { hp: 2, r: 6, credit: 5, fire: null, shape: "emissile", missile: true },
  // On an army base (levels/bases.js; numbers in CONFIG.base). base: drawn by the renderer's base code. A fuel tank
  // blows up what stands next to it (`blast`); the radar guides the base's SAM sites; hangars and parked planes are
  // secrets: worth credits, counted for the result's "secrets found", not for the stars. Planes and helicopters
  // stand on the base until it comes near, then take off and fight in the air.
  fueltank: { hp: 6,  r: 10, credit: 8,  fire: null, shape: "fueltank", ground: true, base: true, blast: { r: 46, dmg: 40, delay: 0.14 } },
  radar:    { hp: 22, r: 14, credit: 30, fire: null, shape: "radar", ground: true, base: true, radar: true },
  hangar:   { hp: 40, r: 19, credit: 70, fire: null, shape: "hangar", ground: true, base: true, secret: true },
  parked:   { hp: 8,  r: 11, credit: 45, fire: null, shape: "jet", ground: true, base: true, secret: true },
  jet:      { hp: 7,  r: 12, credit: 16, fire: "aimed", shape: "jet", ground: true, base: true, takeoff: "jet", shot: "gau22" },
  heli:     { hp: 14, r: 13, credit: 24, fire: "aimed3", shape: "heli", ground: true, base: true, takeoff: "heli", rotor: 0.94, shot: "hydra" },
  // The North Pole. A hovercraft slides across ice and water at `speed`, turns back at the field's edges and
  // drifts up the map at `drift`. An icebreaker sails a lead of open water (levels/ice.js) at `sail`; where
  // there's no lead it isn't spawned.
  hover:      { hp: 9,  r: 12, credit: 14, fire: "aimed", shape: "hover", ground: true, speed: 62, hover: true, drift: 14, shot: "m2" },
  icebreaker: { hp: 80, r: 24, credit: 70, fire: ["aimed3", "burst3"], shape: "icebreaker", ground: true, water: true, sail: 16, shot: "ak176" },
  // Europe. An armoured train (`rail`): a script line { ground: "loco", cars } brings the locomotive and its cars
  // down the railway that runs there (track.js), at `train.speed` map units a second towards you. Gunboats (`sea`)
  // keep to the open water of a coast and sail slowly up it.
  loco:       { hp: 70, r: 15, credit: 50, fire: "aimed3", shape: "loco", ground: true, rail: true, shot: "zu23" },
  gunwagon:   { hp: 34, r: 14, credit: 26, fire: "burst3", shape: "gunwagon", ground: true, rail: true, shot: "2a42" },
  armorwagon: { hp: 52, r: 14, credit: 40, fire: null, shape: "armorwagon", ground: true, rail: true },
  gunboat:    { hp: 24, r: 13, credit: 28, fire: "aimed3", shape: "gunboat", ground: true, sea: true, shot: "d56t" },
  // Europe's zeppelin: a rigid airship that drifts slowly down the screen (path "drift"), always nose down, firing
  // broadsides from the cannons along both flanks (PATTERNS.broadside, from bow to stern) and a machine gun on top
  // of its nose. `long`: its hit box is a capsule, `r` round a line `long` units either side of its middle along its
  // length (a circle can't cover a body five times as long as it is wide). `from`: where each gun fires from on its
  // sprite (nose down), here the machine gun's platform; the broadside's ports are in its pattern.
  zeppelin:   { hp: 130, r: 13, long: 56, credit: 95, fire: ["broadside", "aimed"], shape: "zeppelin", facing: "down", shot: ["l70", "pkm"],
                from: [null, [0, 57]], props: [[15.5, -31.4, 0.8], [-15.5, -31.4, 0.8]] },
  // The Mountains (W8). A tunnel tank waits in a tunnel's lower mouth and drives out towards you at `drive` (on
  // top of the ground's own movement); the level puts it at the mouth (its event's `y`). A radar post on a
  // summit calls drones down on where you are: every `call.every` seconds while it's on the screen, at most
  // `call.max` times, so shooting it first pays. A gondola rides a cableway across the map at `cable` units a
  // second, along the cable's slope (its event's `slope`), and fires down at you.
  tunneltank: { hp: 22, r: 13, credit: 24, fire: "aimed", shape: "ttank", ground: true, drive: 26, shot: "rh120" },
  radarpost:  { hp: 26, r: 14, credit: 32, fire: null, shape: "radarpost", ground: true, call: { every: 6.5, first: 2.2, max: 3, wave: "drone", path: "dive", n: 4, gap: 0.2 } },
  gondola:    { hp: 14, r: 11, credit: 20, fire: "aimed", shape: "gondola", ground: true, cable: 30, shot: "pkm" },
};
/** The armoured train: its cars behind the locomotive, in order, how far apart (map units) and how fast. */
export const TRAIN = { cars: ["gunwagon", "armorwagon", "gunwagon", "armorwagon", "gunwagon"], gap: 34, speed: 22 };
/** Gunboats: how fast they sail up the coast (map units a second) and how close to the shore they keep. */
export const BOATS = { speed: 10, shore: 16 };

// ---- Enemy bullet patterns ------------------------------------------------------------------------------------
// type: how it fires (patterns.js); every: seconds between volleys; n: bullets (scaled by difficulty);
// speed (scaled by difficulty and assist); kind: the bullet's look and damage (CONFIG.bullet).
export const PATTERNS = {
  aimed:   { type: "aimed", every: 1.25, n: 1, speed: 200, kind: "orb" },
  aimed3:  { type: "aimed", every: 1.5, n: 3, spread: 0.2, speed: 190, kind: "orb" },
  burst3:  { type: "burst", every: 1.6, n: 3, gap: 0.12, speed: 225, kind: "dart" },
  fan5:    { type: "fan", every: 1.8, n: 5, arc: 0.9, speed: 170, kind: "dart" },
  ring10:  { type: "ring", every: 1.7, n: 10, speed: 145, kind: "orb" },
  ring16:  { type: "ring", every: 2.1, n: 16, speed: 130, kind: "big" },
  spiral3: { type: "spiral", every: 0.12, n: 3, turn: 0.29, speed: 150, kind: "orb", run: 3, rest: 1.1 },
  // A broadside: the cannons at `ports` (units along the hull from its middle, nose down: bow first) fire one after
  // the other, `gap` s apart, each one shot straight out of both flanks (`side` units from the middle), `tilt`
  // radians down from square, swung by ± `sway` from one volley to the next. n: the share of the ports that fire
  // (difficulty scales it, never past all of them).
  broadside: { type: "broadside", every: 2.6, n: 1, ports: [45, 27, 9, -9], side: 19, tilt: 0.3, sway: 0.12, gap: 0.11, speed: 135, kind: "orb" },
  wall:    { type: "wall", every: 3.0, n: 15, gaps: 3, speed: 120, kind: "big" },
  sluice:  { type: "wall", every: 2.6, n: 13, gaps: 2, speed: 100, kind: "big" },  // the dam's gates open
};

// ---- Bosses -------------------------------------------------------------------------------------------------
// Parts sit at (x, y) from the boss's middle. Armour parts protect the core: it takes no damage while one is
// left. The core's phases change its fire as its health drops (`at` = core health fraction at or below which
// the phase starts). The boss dies with its core. hp is multiplied by the level's `hp` as well.
export const BOSSES = {
  sentry: {
    y: 150, sway: [70, 7], credit: 260, w: 170, h: 96, shape: "sentry",
    parts: [
      { id: "gunL", x: -56, y: 16, r: 15, hp: 36, fire: "aimed3", shape: "bturret" },
      { id: "gunR", x: 56, y: 16, r: 15, hp: 36, fire: "aimed3", shape: "bturret" },
      { id: "plate", x: 0, y: 30, r: 18, hp: 50, armor: true, shape: "plate" },
      { id: "core", x: 0, y: 0, r: 20, hp: 150, core: true, shape: "core" },
    ],
    phases: [{ at: 1, fire: ["ring10"] }, { at: 0.5, fire: ["spiral3"] }],
  },
  hive: {
    y: 160, sway: [60, 8], credit: 420, w: 210, h: 120, shape: "hive",
    parts: [
      { id: "gunL", x: -78, y: 6, r: 15, hp: 50, fire: "burst3", shape: "bturret" },
      { id: "gunR", x: 78, y: 6, r: 15, hp: 50, fire: "burst3", shape: "bturret" },
      { id: "podL", x: -36, y: 36, r: 16, hp: 60, armor: true, fire: "fan5", shape: "plate" },
      { id: "podR", x: 36, y: 36, r: 16, hp: 60, armor: true, fire: "fan5", shape: "plate" },
      { id: "core", x: 0, y: 4, r: 22, hp: 260, core: true, shape: "core" },
    ],
    phases: [{ at: 1, fire: ["ring16"] }, { at: 0.6, fire: ["spiral3"] }, { at: 0.3, fire: ["spiral3", "aimed3"] }],
  },
  crawler: {
    y: 170, sway: [50, 9], credit: 700, w: 260, h: 150, shape: "crawler",
    parts: [
      { id: "gunL", x: -104, y: -10, r: 16, hp: 70, fire: "aimed3", shape: "bturret" },
      { id: "gunR", x: 104, y: -10, r: 16, hp: 70, fire: "aimed3", shape: "bturret" },
      { id: "gunL2", x: -70, y: 40, r: 15, hp: 60, fire: "burst3", shape: "bturret" },
      { id: "gunR2", x: 70, y: 40, r: 15, hp: 60, fire: "burst3", shape: "bturret" },
      { id: "plateL", x: -24, y: 50, r: 17, hp: 80, armor: true, shape: "plate" },
      { id: "plateR", x: 24, y: 50, r: 17, hp: 80, armor: true, shape: "plate" },
      { id: "core", x: 0, y: 10, r: 26, hp: 420, core: true, shape: "core" },
    ],
    phases: [{ at: 1, fire: ["wall", "aimed"] }, { at: 0.65, fire: ["ring16", "aimed3"] }, { at: 0.35, fire: ["spiral3", "wall"] }],
  },
  // The North Pole's own boss: a submarine that breaks up through the ice instead of flying in. `surface`: the
  // share of CONFIG.bossEnter it stays under the ice (it can't be hit there), then it breaks through. Its two
  // missile hatches (`launch`: seconds between missiles, with a SAM site's warning) are the armour over its core.
  submarine: {
    regions: ["northpole"], surface: 0.55, y: 196, sway: [34, 11], credit: 1000, w: 112, h: 254, shape: "submarine",
    parts: [
      { id: "gunF", x: 0, y: 92, r: 15, hp: 70, fire: "aimed3", shape: "bturret" },
      { id: "gunA", x: 0, y: -90, r: 15, hp: 70, fire: "burst3", shape: "bturret" },
      { id: "hatchL", x: -21, y: 36, r: 13, hp: 80, armor: true, launch: 4.6, shape: "hatch" },
      { id: "hatchR", x: 21, y: 36, r: 13, hp: 80, armor: true, launch: 5.3, shape: "hatch" },
      { id: "core", x: 0, y: -26, r: 22, hp: 480, core: true, shape: "core" },
    ],
    phases: [{ at: 1, fire: ["ring10"] }, { at: 0.6, fire: ["spiral3", "aimed"] }, { at: 0.3, fire: ["wall", "ring16"] }],
  },
  // Europe's own (`regions`): a twin-hulled armoured gunship. Four turrets on the hulls, two armoured gun decks
  // between them, the core in the bridge.
  bulwark: {
    y: 160, sway: [56, 8.5], credit: 560, w: 244, h: 134, shape: "bulwark", regions: ["europe"],
    parts: [
      { id: "gunL", x: -92, y: -24, r: 15, hp: 60, fire: "burst3", shape: "bturret" },
      { id: "gunR", x: 92, y: -24, r: 15, hp: 60, fire: "burst3", shape: "bturret" },
      { id: "gunL2", x: -92, y: 34, r: 15, hp: 60, fire: "aimed3", shape: "bturret" },
      { id: "gunR2", x: 92, y: 34, r: 15, hp: 60, fire: "aimed3", shape: "bturret" },
      { id: "deckL", x: -34, y: 30, r: 17, hp: 75, armor: true, fire: "fan5", shape: "plate" },
      { id: "deckR", x: 34, y: 30, r: 17, hp: 75, armor: true, fire: "fan5", shape: "plate" },
      { id: "core", x: 0, y: -6, r: 24, hp: 340, core: true, shape: "core" },
    ],
    phases: [{ at: 1, fire: ["wall"] }, { at: 0.6, fire: ["ring16", "aimed3"] }, { at: 0.3, fire: ["spiral3", "burst3"] }],
  },
};

// The Mountains' own boss (W8): a dam across the valley. It doesn't fly in: it sits on the ground and comes
// into view with it (`ground`: the ground keeps scrolling until the dam is in place). Its two sluice gates are
// its armour and open in walls of water; its guns sit on the ends of the wall, the turbine hall is the core.
BOSSES.dam = {
  regions: ["mountains"], ground: true, y: 128, sway: [0, 10], credit: 900, w: 360, h: 170, shape: "dam",
  parts: [
    { id: "gunL", x: -136, y: 34, r: 15, hp: 70, fire: "aimed3", shape: "bturret" },
    { id: "gunR", x: 136, y: 34, r: 15, hp: 70, fire: "aimed3", shape: "bturret" },
    { id: "gateL", x: -62, y: 40, r: 18, hp: 95, armor: true, fire: "burst3", shape: "sluice" },
    { id: "gateR", x: 62, y: 40, r: 18, hp: 95, armor: true, fire: "burst3", shape: "sluice" },
    { id: "core", x: 0, y: 30, r: 24, hp: 460, core: true, shape: "core" },
  ],
  phases: [{ at: 1, fire: ["sluice"] }, { at: 0.6, fire: ["sluice", "aimed3"] }, { at: 0.3, fire: ["spiral3", "sluice"] }],
};

// ---- Threat ---------------------------------------------------------------------------------------------------
// Every level has a threat number: how strong a ship it takes (docs/IRONWING.md, "Endless regions"). A ship's
// power (shop.js shipPower) is in the same units: power P handles threat P, and the starting ship is power 1.
// The Sahara's hand-made levels have threat = their hp (1 to 2.3). Past them threat grows by `growth` a level
// (a share, so faster and faster deeper down). A region starts at `gateStep` × the threat of the gate boss that
// opens it (The Furnace for Europe, level `gate` of the region before for the rest): a bit more than you
// needed to get there.
//
// What threat does to a generated level:
//   hp    = threat                                         enemies and bosses take longer to kill
//   fire  = 1 + fireSlope × (threat − 1), at most fireCap   enemies fire more often, up to the bullet cap
//   dmg   = threat ÷ the threat where fire hits its cap, at least 1   past the cap only the hits hurt more
//   pay   = threat ^ payExp                                pay grows slower than threat, so deep down you fall
//                                                          behind and a newer region pays better for the risk
// The bullet cap keeps the screen readable and within the 500-bullet budget however deep you go.
export const THREAT = {
  growth: 1.08, gateStep: 1.25, gate: 10, bossEvery: 5,
  fireSlope: 0.42, fireCap: 2, payExp: 0.7,
};
/** The threat at which `fire` reaches its cap. */
export const FIRE_CAP_AT = 1 + (THREAT.fireCap - 1) / THREAT.fireSlope;
export const fireFor = (t) => Math.min(THREAT.fireCap, 1 + THREAT.fireSlope * Math.max(0, t - 1));
export const dmgFor = (t) => Math.max(1, t / FIRE_CAP_AT);
export const payFor = (t) => Math.pow(t, THREAT.payExp);
