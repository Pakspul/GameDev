// Freightown: the land. One seed makes one map: a river from north to south with a bend, forest and good soil on
// the side where you start, iron on the other bank, oil far away. So the first chains are a short drive, and the
// later ones ask for a bridge, a railway, or both. Pure maths, no browser.
import { CONFIG, TERRAIN as T } from "./config.js";

export function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
/** Smooth noise, about -1 to 1. */
export function noise2(seed) {
  const h = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(seed, 1442695041); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 2147483648 - 1; };
  return (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), u = x - xi, v = y - yi, s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v);
    return (h(xi, yi) * (1 - s) + h(xi + 1, yi) * s) * (1 - t) + (h(xi, yi + 1) * (1 - s) + h(xi + 1, yi + 1) * s) * t;
  };
}

/** The map: { terrain, depot: [x, y] (its top left tile), gate: [x, y] (the road tile in front of it), railGate } */
export function makeMap(seed) {
  const N = CONFIG.size, r = rng(seed), n = noise2(seed), n2 = noise2(seed + 7);
  const terrain = new Uint8Array(N * N);
  const at = (x, y) => y * N + x;
  // The river: about two thirds across, swinging, with a wider pool somewhere.
  const amp = 2.5 + r() * 2, ph = r() * 6.28, mid = N * (0.57 + r() * 0.05), poolY = N * (0.25 + r() * 0.5);
  const river = (y) => mid + Math.sin(y / N * 5.4 + ph) * amp + n(y * 0.16, 3) * 1.6;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const w = 1.5 + n(9, y * 0.2) * 0.4 + 3.6 * Math.exp(-(((y - poolY) / 4) ** 2));
    if (Math.abs(x - river(y)) < w) terrain[at(x, y)] = T.water;
  }
  // The trade depot on the west edge, about halfway down: the way out to the rest of the world.
  const dy = Math.round(N * (0.44 + r() * 0.1));
  const depot = [0, dy], gate = [2, dy];
  const clear = (x, y) => Math.abs(y - dy) <= 2 && x < 13;       // room to start
  // A patch of ground: a blob with a ragged edge, on grass only.
  const patch = (type, cx, cy, rx, ry, rough = 0.34) => {
    let k = 0;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const d = Math.hypot((x - cx) / rx, (y - cy) / ry) + n2(x * 0.33 + type * 31, y * 0.33) * rough;
      if (d < 1 && terrain[at(x, y)] === T.grass && !clear(x, y) && x > 0 && y > 0 && x < N - 1 && y < N - 1) { terrain[at(x, y)] = type; k++; }
    }
    return k;
  };
  const up = r() < 0.5 ? -1 : 1;                                 // forest above and soil below the start, or the other way
  const cy = (d) => Math.min(N - 5, Math.max(4, dy + d));
  patch(T.forest, 11 + r() * 3, cy(up * 10), 5.6, 4.6);
  patch(T.fertile, 12 + r() * 3, cy(-up * 10), 5.8, 4.4);
  patch(T.ore, N - 9 - r() * 3, cy(-up * (4 + r() * 3)), 4.8, 4.2);
  patch(T.oil, N - 8 - r() * 3, cy(up * (13 + r() * 3)), 4.4, 3.8);
  patch(T.forest, N - 6, cy(up * 4), 3.8, 3.4);
  patch(T.fertile, 24, cy(up * 16), 4.6, 3.6);
  patch(T.forest, 4, cy(-up * 17), 4.6, 4.2);
  // Some lone trees for the look.
  for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++)
    if (terrain[at(x, y)] === T.grass && !clear(x, y) && n(x * 0.21 + 50, y * 0.21) > 0.58 && r() < 0.5) terrain[at(x, y)] = T.forest;
  // The railway to the outside world leaves over the north edge, on the start's side of the river.
  let gx = Math.round(N * 0.36);
  for (let k = 0; k < 8 && terrain[at(gx, 0)] === T.water; k++) gx--;
  for (let y = 0; y < 2; y++) terrain[at(gx, y)] = T.grass;
  return { terrain, depot, gate, railGate: [gx, 0] };
}
