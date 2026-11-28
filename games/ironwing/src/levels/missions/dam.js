// The Mountains, level 10: The Dam. A hand-made mission and the gate to the North Pole. Up a valley past
// tunnels that tanks drive out of, two cableways with armed gondolas and radar posts on the summits that call
// drones down on you, to the dam that powers the enemy army. The dam (config.js BOSSES.dam) doesn't fly in: it
// comes into view with the ground at the head of the valley. Threat sets hp, fire, damage and pay (missions/).
//
// Where an enemy must sit on a piece of the map, its event has a `y`: a feature at map position m is at screen
// y = H − (m − at) when the event fires at `at` (H = 640).
const H = 640;
const yAt = (m, at) => H - (m - at);
const mouthY = (m, at) => yAt(m, at) + 8; // a tank starts just inside a tunnel mouth

export default {
  name: "dam", region: "mountains", n: 10, length: 5600, seed: 3310, boss: "dam",
  map: { features: [
    { type: "road", from: 300, to: 2200, x: 170, pts: [[300, 150], [1100, 150], [1300, 190], [1500, 190], [1560, 120], [1620, 200], [1680, 120], [1760, 200], [2200, 230]] },
    { type: "tunnel", from: 1100, to: 1300, x0: 150, x1: 190 },
    { type: "cable", from: 1720, to: 1880, m0: 1800, slope: 0.1 },
    { type: "peak", from: 2415, to: 2585, cx: 290, cm: 2500, r: 85 },
    { type: "road", from: 2300, to: 3600, x: 200, pts: [[2300, 230], [2900, 230], [3100, 190], [3350, 150], [3600, 120]] },
    { type: "tunnel", from: 2900, to: 3100, x0: 230, x1: 190 },
    { type: "lake", from: 3000, to: 3260, x: 24, w: 130 },
    { type: "base", from: 3700, to: 4050, x: 190, w: 150 },
    { type: "cable", from: 3990, to: 4210, m0: 4100, slope: -0.12 },
    { type: "peak", from: 4220, to: 4380, cx: 60, cm: 4300, r: 80 },
    { type: "peak", from: 4520, to: 4680, cx: 300, cm: 4600, r: 80 },
    { type: "road", from: 4700, to: 5550, x: 180, pts: [[4700, 120], [4900, 180], [5550, 180]] },
    { type: "peak", from: 5200, to: 5400, cx: 34, cm: 5300, r: 100 },
    { type: "peak", from: 5350, to: 5550, cx: 326, cm: 5450, r: 100 },
  ] },
  script: [
    { at: 200, wave: "dart", path: "swoopL", n: 5, gap: 0.35 },
    { at: 380, wave: "dart", path: "swoopR", n: 5, gap: 0.35, drop: "power" },
    // The first tunnel: tanks drive out of its lower mouth (map 1100) towards you.
    { at: 520, say: "tip.tunnel" },
    { at: 570, ground: "tunneltank", x: 150, y: mouthY(1100, 570) },
    { at: 635, ground: "tunneltank", x: 150, y: mouthY(1100, 635) },
    { at: 700, ground: "tunneltank", x: 150, y: mouthY(1100, 700), drop: "shield" },
    { at: 760, ground: "turret", x: 300 },
    { at: 900, wave: "wasp", path: "sweepL", n: 4, gap: 0.55 },
    // The first cableway (over map 1800).
    { at: 1300, ground: "gondola", x: 2, dir: 1, slope: 0.1, y: Math.round(yAt(1800 + 0.1 * 2, 1300)) },
    { at: 1370, ground: "gondola", x: 358, dir: -1, slope: 0.1, y: Math.round(yAt(1800 + 0.1 * 358, 1370)) },
    { at: 1450, ground: "gondola", x: 2, dir: 1, slope: 0.1, y: Math.round(yAt(1800 + 0.1 * 2, 1450)) },
    { at: 1600, wave: "drone", path: "dive", x: 90, n: 6, gap: 0.2 },
    { at: 1660, wave: "drone", path: "dive", x: 270, n: 6, gap: 0.2 },
    { at: 1750, ground: "turret", x: 60 },
    { at: 1770, ground: "turret", x: 300 },
    // A radar post on the summit at map 2500.
    { at: 1840, say: "tip.radar" },
    { at: 1860, ground: "radarpost", x: 290, y: yAt(2500, 1860) },
    { at: 2000, wave: "wasp", path: "hold", x: 100 },
    { at: 2150, wave: "brute", path: "slow", x: 180 },
    // The second tunnel (mouth at map 2900).
    { at: 2370, ground: "tunneltank", x: 230, y: mouthY(2900, 2370) },
    { at: 2435, ground: "tunneltank", x: 230, y: mouthY(2900, 2435) },
    { at: 2500, ground: "tunneltank", x: 230, y: mouthY(2900, 2500) },
    { at: 2565, ground: "tunneltank", x: 230, y: mouthY(2900, 2565) },
    { at: 2620, ground: "sam", x: 40 },
    { at: 2800, wave: "warden", path: "holdLong", x: 180, drop: "power" },
    { at: 3300, ground: "sam2", x: 320 },
    { at: 3400, wave: "dart", path: "loopL", n: 6, gap: 0.3, drop: "power" },
    // The second cableway (over map 4100, sloping the other way).
    { at: 3600, ground: "gondola", x: 358, dir: -1, slope: -0.12, y: Math.round(yAt(4100 - 0.12 * 358, 3600)) },
    { at: 3660, ground: "radarpost", x: 60, y: yAt(4300, 3660) },
    { at: 3680, ground: "gondola", x: 2, dir: 1, slope: -0.12, y: Math.round(yAt(4100 - 0.12 * 2, 3680)) },
    { at: 3760, ground: "gondola", x: 358, dir: -1, slope: -0.12, y: Math.round(yAt(4100 - 0.12 * 358, 3760)) },
    { at: 3960, ground: "radarpost", x: 300, y: yAt(4600, 3960) },
    { at: 4100, ground: "bunker", x: 260, drop: "shield" },
    { at: 4250, wave: "wasp", path: "sweepR", n: 5, gap: 0.5 },
    { at: 4450, wave: "drone", path: "dive", x: 90, n: 6, gap: 0.2 },
    { at: 4500, wave: "drone", path: "dive", x: 270, n: 6, gap: 0.2 },
    { at: 4700, wave: "dart", path: "crossL", n: 5, gap: 0.35 },
    { at: 4820, wave: "dart", path: "crossR", n: 5, gap: 0.35 },
    { at: 5000, ground: "turret", x: 70 },
    { at: 5020, ground: "turret", x: 290 },
    { at: 5150, wave: "brute", path: "slow", x: 120 },
    { at: 5150, wave: "brute", path: "slow", x: 240, drop: "hull" },
    { at: 5450, say: "tip.boss" },
  ],
};
