// The building blocks of generated levels (generate.js): small pieces of a level made by hand, taken from
// what the Sahara's hand-made levels do, so a generated level feels like one of them.
//
// A block: { id, kind, cost, len, min, regions?, events }
//   kind     air | ground | mini (a warden mid-level, at most one) | finale (the fight at the end of a level
//            without a boss) | quiet (a breather)
//   cost     how much of the level's budget it uses (about: how much danger it brings)
//   len      scroll units it takes (36 a second), the gap after it not included
//   min      the lowest threat it may appear at
//   regions  the regions it fits; left out: every region (the enemy army is the same everywhere)
//   group    blocks of one group keep `spacing` scroll units apart (SAM sites: missiles aren't covered by the
//            bullet cap, so they're kept rare)
//   needs    "rail" | "coast": placed only where a railway or a coast with open sea runs (trains, gunboats)
//   events   level-script events (see a level file) with `at` relative to the block's start. Drops are left
//            out: the generator hands out power-ups, shield and hull repairs itself.
//   features map features the block brings along (a tunnel, a cableway, a summit; see levels/ground.js), with
//            m relative to the block's start; the generator adds them to the level's map
//   avoid    feature types that mustn't already be on the map near the block (its own features would clash)
//   weight   how much more often than other blocks it's picked (default 1)
// The generator may mirror a block left ↔ right (paths …L ↔ …R, x → W − x, dir, flip and slope turned round, and
// its features with it).
import { H } from "../config.js";

// A block's map position m is at the bottom of the screen when the block starts (at 0), so a feature at m is at
// screen y = H − (m − at) at time `at`. Enemies that must sit on a feature (a tunnel mouth, a cable, a summit) are
// put there with an event `y`.
const yAt = (m, at) => Math.round(H - (m - at));
/** A tank driving out of a tunnel's lower mouth at m: it starts just inside the mouth. */
const mouthY = (m, at) => yAt(m, at) + 8;
/** A cable at x = 0 over m0 with `slope`: the screen y of its point at x at time `at`. */
const onCable = (m0, slope, x, at) => yAt(m0 + slope * x, at);
const MTN = ["mountains"];
/** The regions of Earth: where army bases stand. */
const EARTH = ["sahara", "europe", "mountains", "northpole"];
export const BLOCKS = [
  // ---- In the air ----
  { id: "swoops", kind: "air", cost: 2, len: 380, min: 0, events: [
    { at: 0, wave: "dart", path: "swoopL", n: 5, gap: 0.35 },
    { at: 200, wave: "dart", path: "swoopR", n: 5, gap: 0.35 },
  ] },
  { id: "swoops7", kind: "air", cost: 3, len: 360, min: 1.8, events: [
    { at: 0, wave: "dart", path: "swoopL", n: 7, gap: 0.26 },
    { at: 140, wave: "dart", path: "swoopR", n: 7, gap: 0.26 },
  ] },
  { id: "loop", kind: "air", cost: 2, len: 300, min: 0, events: [
    { at: 0, wave: "dart", path: "loopL", n: 7, gap: 0.26 },
  ] },
  { id: "loops", kind: "air", cost: 3.5, len: 340, min: 2.2, events: [
    { at: 0, wave: "dart", path: "loopL", n: 8, gap: 0.22 },
    { at: 100, wave: "dart", path: "loopR", n: 8, gap: 0.22 },
  ] },
  { id: "cross", kind: "air", cost: 2.5, len: 330, min: 1.1, events: [
    { at: 0, wave: "dart", path: "crossL", n: 6, gap: 0.3 },
    { at: 110, wave: "dart", path: "crossR", n: 6, gap: 0.3 },
  ] },
  { id: "zigzag", kind: "air", cost: 2, len: 280, min: 0, events: [
    { at: 0, wave: "dart", path: "zigzag", x: 180, n: 6, gap: 0.3 },
  ] },
  { id: "dives", kind: "air", cost: 2, len: 280, min: 0, events: [
    { at: 0, wave: "dart", path: "dive", x: 100, n: 3, gap: 0.5 },
    { at: 60, wave: "dart", path: "dive", x: 260, n: 3, gap: 0.5 },
  ] },
  { id: "dives3", kind: "air", cost: 3, len: 300, min: 1.2, events: [
    { at: 0, wave: "dart", path: "dive", x: 60, n: 5, gap: 0.22 },
    { at: 40, wave: "dart", path: "dive", x: 180, n: 5, gap: 0.22 },
    { at: 80, wave: "dart", path: "dive", x: 300, n: 5, gap: 0.22 },
  ] },
  { id: "drone-zigzag", kind: "air", cost: 1.5, len: 300, min: 0, events: [
    { at: 0, wave: "drone", path: "zigzag", x: 120, n: 8, gap: 0.18 },
    { at: 100, wave: "drone", path: "zigzag", x: 240, n: 8, gap: 0.18, flip: true },
  ] },
  { id: "drone-swarm", kind: "air", cost: 2, len: 380, min: 0, events: [
    { at: 0, wave: "drone", path: "swoopL", n: 10, gap: 0.15 },
    { at: 200, wave: "drone", path: "swoopR", n: 10, gap: 0.15 },
  ] },
  { id: "drone-loops", kind: "air", cost: 2.5, len: 330, min: 1.3, events: [
    { at: 0, wave: "drone", path: "loopL", n: 10, gap: 0.14 },
    { at: 150, wave: "drone", path: "loopR", n: 10, gap: 0.14 },
  ] },
  { id: "drone-dive", kind: "air", cost: 1.5, len: 260, min: 0, events: [
    { at: 0, wave: "drone", path: "dive", x: 90, n: 6, gap: 0.2 },
    { at: 60, wave: "drone", path: "dive", x: 270, n: 6, gap: 0.2 },
  ] },
  { id: "wasp-sweep", kind: "air", cost: 3, len: 360, min: 0.9, events: [
    { at: 0, wave: "wasp", path: "sweepL", n: 5, gap: 0.45 },
    { at: 150, wave: "wasp", path: "sweepR", n: 5, gap: 0.45 },
  ] },
  { id: "wasp-hold", kind: "air", cost: 2.5, len: 300, min: 0, events: [
    { at: 0, wave: "wasp", path: "hold", x: 90 },
    { at: 30, wave: "wasp", path: "hold", x: 270 },
  ] },
  { id: "wasp-hold3", kind: "air", cost: 3.5, len: 320, min: 1.8, events: [
    { at: 0, wave: "wasp", path: "hold", x: 80 },
    { at: 20, wave: "wasp", path: "hold", x: 180 },
    { at: 40, wave: "wasp", path: "hold", x: 280 },
  ] },
  { id: "wasp-zigzag", kind: "air", cost: 3, len: 330, min: 1.4, events: [
    { at: 0, wave: "wasp", path: "zigzag", x: 110, n: 4, gap: 0.5 },
    { at: 50, wave: "wasp", path: "zigzag", x: 250, n: 4, gap: 0.5, flip: true },
  ] },
  { id: "wasp-uturn", kind: "air", cost: 2.5, len: 300, min: 1.1, events: [
    { at: 0, wave: "wasp", path: "uturn", x: 80, n: 3, gap: 0.5 },
    { at: 50, wave: "wasp", path: "uturn", x: 280, n: 3, gap: 0.5, flip: true },
  ] },
  { id: "divers", kind: "air", cost: 2, len: 300, min: 0.9, events: [
    { at: 0, wave: "diver", path: "riseL", n: 3, gap: 0.5 },
    { at: 100, wave: "diver", path: "riseR", n: 3, gap: 0.5 },
  ] },
  { id: "divers-up", kind: "air", cost: 1.5, len: 280, min: 0, events: [
    { at: 0, wave: "diver", path: "rise", x: 110, n: 2, gap: 0.7 },
    { at: 120, wave: "diver", path: "rise", x: 250, n: 2, gap: 0.7 },
  ] },
  // Little Birds (AH-6): light helicopters, always in pairs. They sweep across, or come down and hover a while.
  { id: "littlebirds", kind: "air", cost: 3, len: 420, min: 0.6, events: [
    { at: 0, wave: "littlebird", path: "swoopL", n: 2, gap: 0.3 },
    { at: 130, wave: "littlebird", path: "swoopR", n: 2, gap: 0.3 },
    { at: 260, wave: "littlebird", path: "swoopL", n: 2, gap: 0.3 },
  ] },
  { id: "littlebird-hold", kind: "air", cost: 2.5, len: 300, min: 1.2, events: [
    { at: 0, wave: "littlebird", path: "hold", x: 70 },
    { at: 8, wave: "littlebird", path: "hold", x: 104 },
    { at: 70, wave: "littlebird", path: "hold", x: 256 },
    { at: 78, wave: "littlebird", path: "hold", x: 290 },
  ] },
  { id: "brute", kind: "air", cost: 3, len: 300, min: 0, events: [
    { at: 0, wave: "brute", path: "slow", x: 180 },
  ] },
  { id: "brutes", kind: "air", cost: 4.5, len: 360, min: 1.5, events: [
    { at: 0, wave: "brute", path: "slow", x: 110 },
    { at: 150, wave: "brute", path: "slow", x: 250 },
  ] },
  // ---- Europe's zeppelin: it drifts down the screen for about 25 s, firing broadsides out of both flanks, so the
  // next blocks come while it's still there. With escorts from threat 4. ----
  { id: "zeppelin", kind: "air", regions: ["europe"], cost: 5, len: 600, min: 0, events: [
    { at: 0, wave: "zeppelin", path: "drift", x: 120 },
  ] },
  { id: "zeppelin-escort", kind: "air", regions: ["europe"], cost: 7, len: 640, min: 4, events: [
    { at: 0, wave: "zeppelin", path: "drift", x: 240 },
    { at: 160, wave: "littlebird", path: "swoopL", n: 2, gap: 0.3 },
    { at: 320, wave: "dart", path: "dive", x: 70, n: 3, gap: 0.4 },
  ] },
  // ---- On the ground ----
  { id: "turrets", kind: "ground", cost: 2, len: 240, min: 0, events: [
    { at: 0, ground: "turret", x: 90 },
    { at: 60, ground: "turret", x: 270 },
  ] },
  { id: "turret-row", kind: "ground", cost: 3, len: 240, min: 1.2, events: [
    { at: 0, ground: "turret", x: 70 },
    { at: 30, ground: "turret", x: 180 },
    { at: 60, ground: "turret", x: 290 },
  ] },
  { id: "turret-rims", kind: "ground", cost: 3.5, len: 300, min: 1.4, events: [
    { at: 0, ground: "turret", x: 50 },
    { at: 10, ground: "turret", x: 310 },
    { at: 150, ground: "turret", x: 50 },
    { at: 160, ground: "turret", x: 310 },
  ] },
  { id: "turret-line", kind: "ground", cost: 4, len: 240, min: 2, events: [
    { at: 0, ground: "turret", x: 40 },
    { at: 10, ground: "turret", x: 130 },
    { at: 20, ground: "turret", x: 230 },
    { at: 30, ground: "turret", x: 320 },
  ] },
  { id: "tanks", kind: "ground", cost: 2.5, len: 260, min: 0, events: [
    { at: 0, ground: "tank", x: 20, dir: 1 },
    { at: 60, ground: "tank", x: 20, dir: 1 },
    { at: 120, ground: "tank", x: 340, dir: -1 },
  ] },
  { id: "bunker", kind: "ground", cost: 2, len: 240, min: 0, events: [
    { at: 0, ground: "bunker", x: 180 },
  ] },
  { id: "bunkers", kind: "ground", cost: 3.5, len: 260, min: 1.5, events: [
    { at: 0, ground: "bunker", x: 60 },
    { at: 20, ground: "bunker", x: 300 },
  ] },
  { id: "nest", kind: "ground", cost: 5, len: 320, min: 2.2, events: [
    { at: 0, ground: "turret", x: 60 },
    { at: 10, ground: "turret", x: 300 },
    { at: 120, ground: "bunker", x: 120 },
    { at: 140, ground: "bunker", x: 240 },
  ] },
  // ---- SAM sites (from W5): a launcher warns, then fires a missile that turns slowly. Near the edges, so a site
  // stays on the screen long enough to fire. The generator skips a block whose enemies don't exist. ----
  { id: "sam", kind: "ground", group: "sam", spacing: 1400, cost: 3, len: 280, min: 1.6, events: [
    { at: 0, ground: "sam", x: 40 },
  ] },
  { id: "sam-pair", kind: "ground", group: "sam", spacing: 1400, cost: 4.5, len: 300, min: 2.2, events: [
    { at: 0, ground: "sam", x: 40 },
    { at: 90, ground: "sam", x: 320 },
  ] },
  { id: "sam2-nest", kind: "ground", group: "sam", spacing: 1600, cost: 5, len: 320, min: 2.6, events: [
    { at: 0, ground: "sam2", x: 310 },
    { at: 40, ground: "turret", x: 60 },
    { at: 70, ground: "turret", x: 190 },
  ] },
  { id: "samtruck", kind: "ground", group: "sam", spacing: 1400, cost: 3, len: 260, min: 2, events: [
    { at: 0, ground: "samtruck", x: 20, dir: 1 },
    { at: 80, ground: "tank", x: 340, dir: -1 },
  ] },
  // ---- Army bases (W6, bases.js): one line sets out a whole base: its gate turrets, fuel tanks, radar, SAM
  // sites, helicopters, planes, hangars and parked planes. In the "sam" group, as a base has SAM sites. A base is
  // drawn a screen ahead of where its parts come in: `reach` is how far past the block's start the map must go. ----
  { id: "army-base", kind: "ground", group: "sam", spacing: 1400, cost: 9, len: 560, reach: 1180, min: 1.8, regions: EARTH, events: [
    { at: 0, base: "army", x: 30, w: 300, len: 520, sam: 1, heli: 1, jets: 1 },
  ] },
  { id: "army-base-heavy", kind: "ground", group: "sam", spacing: 1600, cost: 13, len: 640, reach: 1260, min: 3, regions: EARTH, events: [
    { at: 0, base: "army", x: 10, w: 340, len: 600, sam: 2, heli: 2, jets: 2 },
  ] },
  // ---- The North Pole (W9): hovercraft that slide across the ice and turn back at the edges, and icebreakers
  // that sail the leads of open water (the generator puts them on a lead, or leaves them out where there's none:
  // their x here doesn't matter). ----
  { id: "hovers", kind: "ground", regions: ["northpole"], cost: 2.5, len: 280, min: 0, events: [
    { at: 0, ground: "hover", x: 20, dir: 1 },
    { at: 70, ground: "hover", x: 340, dir: -1 },
    { at: 140, ground: "hover", x: 20, dir: 1 },
  ] },
  { id: "hover-pack", kind: "ground", regions: ["northpole"], cost: 4, len: 300, min: 0, events: [
    { at: 0, ground: "hover", x: 20, dir: 1 },
    { at: 30, ground: "hover", x: 340, dir: -1 },
    { at: 60, ground: "hover", x: 20, dir: 1 },
    { at: 90, ground: "hover", x: 340, dir: -1 },
    { at: 120, ground: "turret", x: 180 },
  ] },
  { id: "icebreaker", kind: "ground", regions: ["northpole"], cost: 4, len: 320, min: 0, events: [
    { at: 0, ground: "icebreaker", x: 180 },
    { at: 110, ground: "hover", x: 20, dir: 1 },
  ] },
  { id: "icebreakers", kind: "ground", regions: ["northpole"], cost: 6, len: 380, min: 0, events: [
    { at: 0, ground: "icebreaker", x: 180 },
    { at: 200, ground: "icebreaker", x: 180 },
    { at: 90, ground: "hover", x: 340, dir: -1 },
  ] },
  { id: "station-guard", kind: "ground", regions: ["northpole"], cost: 4, len: 280, min: 0, events: [
    { at: 0, ground: "hover", x: 20, dir: 1 },
    { at: 20, ground: "bunker", x: 290 },
    { at: 60, ground: "turret", x: 70 },
  ] },
  { id: "snow-wasps", kind: "air", regions: ["northpole"], cost: 3, len: 320, min: 0, events: [
    { at: 0, wave: "wasp", path: "sweepL", n: 3, gap: 0.6 },
    { at: 80, ground: "hover", x: 340, dir: -1 },
    { at: 160, wave: "dart", path: "swoopR", n: 5, gap: 0.3 },
  ] },
  // ---- Europe's own: the armoured train on the railway, gunboats on the sea (`needs`: the generator places them
  // only where a railway or a coast runs; the engine puts them on it, so their x doesn't matter) ----
  { id: "train", kind: "ground", regions: ["europe"], needs: "rail", group: "train", spacing: 1200, cost: 4, len: 420, min: 0, events: [
    { at: 0, ground: "loco", cars: 3, x: 180 },
  ] },
  { id: "train-long", kind: "ground", regions: ["europe"], needs: "rail", group: "train", spacing: 1500, cost: 6, len: 480, min: 4, events: [
    { at: 0, ground: "loco", cars: 5, x: 180 },
    { at: 160, wave: "wasp", path: "hold", x: 180 },
  ] },
  { id: "train-escort", kind: "ground", regions: ["europe"], needs: "rail", group: "train", spacing: 1200, cost: 5.5, len: 440, min: 3, events: [
    { at: 0, ground: "loco", cars: 2, x: 180 },
    { at: 60, wave: "drone", path: "swoopL", n: 8, gap: 0.16 },
    { at: 180, wave: "drone", path: "swoopR", n: 8, gap: 0.16 },
  ] },
  { id: "gunboats", kind: "ground", regions: ["europe"], needs: "coast", cost: 3, len: 300, min: 0, events: [
    { at: 0, ground: "gunboat", x: 40 },
    { at: 90, ground: "gunboat", x: 40 },
  ] },
  { id: "gunboats3", kind: "ground", regions: ["europe"], needs: "coast", cost: 4.5, len: 340, min: 3.5, events: [
    { at: 0, ground: "gunboat", x: 40 },
    { at: 70, ground: "gunboat", x: 40 },
    { at: 140, ground: "gunboat", x: 40 },
    { at: 100, ground: "turret", x: 180 },
  ] },
  // ---- The Mountains (W8): tunnels with tanks driving out of them, cableways with armed gondolas, summits with
  // a radar post that calls drones down on you. Each brings its own piece of map. ----
  { id: "tunnel-convoy", kind: "ground", cost: 4, len: 420, min: 0, regions: MTN, weight: 3, avoid: ["road", "tunnel", "lake", "dam", "base"],
    features: [
      { type: "road", from: 150, to: 1000, x: 140, pts: [[150, 110], [600, 110], [800, 150], [1000, 200]] },
      { type: "tunnel", from: 600, to: 800, x0: 110, x1: 150 },
    ],
    events: [
      { at: 40, ground: "turret", x: 270 },
      { at: 70, ground: "tunneltank", x: 110, y: mouthY(600, 70) },
      { at: 135, ground: "tunneltank", x: 110, y: mouthY(600, 135) },
      { at: 200, ground: "tunneltank", x: 110, y: mouthY(600, 200) },
    ] },
  { id: "tunnel-column", kind: "ground", cost: 6.5, len: 520, min: 2.4, regions: MTN, weight: 2, avoid: ["road", "tunnel", "lake", "dam", "base"],
    features: [
      { type: "road", from: 100, to: 1050, x: 200, pts: [[100, 250], [180, 160], [240, 250], [300, 160], [400, 200], [660, 200], [820, 200], [1050, 150]] },
      { type: "tunnel", from: 660, to: 820, x0: 200, x1: 200 },
    ],
    events: [
      { at: 60, ground: "tunneltank", x: 200, y: mouthY(660, 60) },
      { at: 120, ground: "tunneltank", x: 200, y: mouthY(660, 120) },
      { at: 180, ground: "tunneltank", x: 200, y: mouthY(660, 180) },
      { at: 240, ground: "tunneltank", x: 200, y: mouthY(660, 240) },
      { at: 260, wave: "wasp", path: "sweepR", n: 3, gap: 0.5 },
      { at: 300, ground: "tunneltank", x: 200, y: mouthY(660, 300) },
    ] },
  { id: "cableway", kind: "ground", cost: 3.5, len: 380, min: 0, regions: MTN, weight: 3, avoid: ["cable"],
    features: [{ type: "cable", from: 500, to: 680, m0: 560, slope: 0.12 }],
    events: [
      { at: 80, ground: "gondola", x: 2, dir: 1, slope: 0.12, y: onCable(560, 0.12, 2, 80) },
      { at: 150, ground: "gondola", x: 358, dir: -1, slope: 0.12, y: onCable(560, 0.12, 358, 150) },
      { at: 230, ground: "gondola", x: 2, dir: 1, slope: 0.12, y: onCable(560, 0.12, 2, 230) },
    ] },
  { id: "cableway-busy", kind: "ground", cost: 5, len: 420, min: 2, regions: MTN, weight: 2, avoid: ["cable"],
    features: [{ type: "cable", from: 480, to: 700, m0: 620, slope: -0.14 }],
    events: [
      { at: 70, ground: "gondola", x: 358, dir: -1, slope: -0.14, y: onCable(620, -0.14, 358, 70) },
      { at: 120, ground: "gondola", x: 2, dir: 1, slope: -0.14, y: onCable(620, -0.14, 2, 120) },
      { at: 170, ground: "gondola", x: 358, dir: -1, slope: -0.14, y: onCable(620, -0.14, 358, 170) },
      { at: 220, ground: "gondola", x: 2, dir: 1, slope: -0.14, y: onCable(620, -0.14, 2, 220) },
      { at: 200, wave: "dart", path: "swoopL", n: 5, gap: 0.3 },
    ] },
  { id: "radar-peak", kind: "ground", cost: 3, len: 320, min: 1.2, regions: MTN, weight: 2, avoid: ["peak", "lake", "dam"],
    features: [{ type: "peak", from: 600, to: 760, cx: 70, cm: 680, r: 80 }],
    events: [
      { at: 40, ground: "radarpost", x: 70, y: yAt(680, 40) },
      { at: 110, ground: "turret", x: 150 },
    ] },
  { id: "radar-pair", kind: "ground", cost: 6, len: 420, min: 3, regions: MTN, weight: 1, avoid: ["peak", "lake", "dam"],
    features: [
      { type: "peak", from: 580, to: 740, cx: 60, cm: 660, r: 80 },
      { type: "peak", from: 800, to: 960, cx: 300, cm: 880, r: 80 },
    ],
    events: [
      { at: 20, ground: "radarpost", x: 60, y: yAt(660, 20) },
      { at: 240, ground: "radarpost", x: 300, y: yAt(880, 240) },
      { at: 150, ground: "bunker", x: 180 },
    ] },
  // ---- A mini-boss halfway ----
  { id: "warden", kind: "mini", cost: 6, len: 460, min: 1.5, events: [
    { at: 0, wave: "warden", path: "holdLong", x: 180 },
  ] },
  // ---- The end of a level without a boss: placed just before the map ends ----
  { id: "end-warden", kind: "finale", cost: 6, len: 300, min: 0, events: [
    { at: 0, wave: "warden", path: "holdLong", x: 180 },
  ] },
  { id: "end-guarded", kind: "finale", cost: 8, len: 300, min: 2.5, events: [
    { at: 0, wave: "warden", path: "holdLong", x: 180 },
    { at: 80, wave: "wasp", path: "hold", x: 70 },
    { at: 100, wave: "wasp", path: "hold", x: 290 },
  ] },
  { id: "end-brutes", kind: "finale", cost: 7, len: 300, min: 0, events: [
    { at: 0, wave: "brute", path: "slow", x: 100 },
    { at: 0, wave: "brute", path: "slow", x: 260 },
    { at: 90, wave: "drone", path: "swoopL", n: 12, gap: 0.12 },
  ] },
  // ---- A breather ----
  { id: "quiet", kind: "quiet", cost: 0, len: 220, min: 0, events: [] },
];
/** The enemy types SAM blocks use (they come with W5's enemies). */
export const SAM_TYPES = ["sam", "sam2", "samtruck"];
export const BLOCK = Object.fromEntries(BLOCKS.map((b) => [b.id, b]));
