// Freightown: the land. One seed makes one map. The core (48 × 48, on the west edge) is where you start: a river from
// north to south with a bend, forest and good soil on your side, iron on the other bank, oil far away. So the first
// chains are a short drive, and the later ones ask for a bridge, a railway, or both. Round it lies the land you can buy,
// in parcels of 24 × 24: stone right above or below the start, sand on the other side, and further out bigger fields of
// everything, and lakes. Pure maths, no browser.
//
// The core is made exactly as in the first version, so a save from then still fits (City.load moves it into place).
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

/** Where the core's top row is on the map. */
export const CORE_Y = (CONFIG.size - CONFIG.core) / 2;

/** The map: { terrain, depot: [x, y] (its top left tile), gate: [x, y] (the road tile in front of it), railGate (on the
 *  north edge), railEnd (where the main line reaches your land) } */
export function makeMap(seed) {
  const N = CONFIG.size, M = CONFIG.core, P = CONFIG.parcel, Q = N / P, OY = CORE_Y, r = rng(seed), n = noise2(seed), n2 = noise2(seed + 7);
  const terrain = new Uint8Array(N * N);
  // Everything here counts from the core's corner: y from -OY to N - OY.
  const at = (x, y) => (y + OY) * N + x, core = (x, y) => x < M && y >= 0 && y < M;
  const each = (f) => { for (let y = -OY; y < N - OY; y++) for (let x = 0; x < N; x++) f(x, y, at(x, y)); };
  // The river: a bit past the middle of the core, swinging, with a wider pool somewhere.
  const amp = 2.5 + r() * 2, ph = r() * 6.28, mid = M * (0.57 + r() * 0.05), poolY = M * (0.25 + r() * 0.5);
  const river = (y) => mid + Math.sin(y / M * 5.4 + ph) * amp + n(y * 0.16, 3) * 1.6;
  each((x, y, i) => { const w = 1.5 + n(9, y * 0.2) * 0.4 + 3.6 * Math.exp(-(((y - poolY) / 4) ** 2)); if (Math.abs(x - river(y)) < w) terrain[i] = T.water; });
  // The trade depot on the west edge, about halfway down: the way out to the rest of the world.
  const dy = Math.round(M * (0.44 + r() * 0.1));
  const clear = (x, y) => Math.abs(y - dy) <= 2 && x < 13;       // room to start
  // A patch of ground: a blob with a ragged edge, on grass only.
  const patch = (type, cx, cy, rx, ry, rough = 0.34) => each((x, y, i) => {
    if (Math.abs(x - cx) > rx * 1.4 || Math.abs(y - cy) > ry * 1.4) return;
    const d = Math.hypot((x - cx) / rx, (y - cy) / ry) + n2(x * 0.33 + type * 31, y * 0.33) * rough;
    if (d < 1 && terrain[i] === T.grass && !clear(x, y) && x > 0 && y > -OY && x < N - 1 && y < N - OY - 1) terrain[i] = type;
  });
  const up = r() < 0.5 ? -1 : 1;                                 // forest above and soil below the start, or the other way
  const cy = (d) => Math.min(M - 5, Math.max(4, dy + d));
  patch(T.forest, 11 + r() * 3, cy(up * 10), 5.6, 4.6);
  patch(T.fertile, 12 + r() * 3, cy(-up * 10), 5.8, 4.4);
  patch(T.ore, M - 9 - r() * 3, cy(-up * (4 + r() * 3)), 4.8, 4.2);
  patch(T.oil, M - 8 - r() * 3, cy(up * (13 + r() * 3)), 4.4, 3.8);
  patch(T.forest, M - 6, cy(up * 4), 3.8, 3.4);
  patch(T.fertile, 24, cy(up * 16), 4.6, 3.6);
  patch(T.forest, 4, cy(-up * 17), 4.6, 4.2);
  // Some lone trees for the look.
  for (let y = 1; y < M - 1; y++) for (let x = 1; x < M - 1; x++)
    if (terrain[at(x, y)] === T.grass && !clear(x, y) && n(x * 0.21 + 50, y * 0.21) > 0.58 && r() < 0.5) terrain[at(x, y)] = T.forest;

  // The land for sale. Stone next to the start on one side and sand on the other, the rest shuffled over the parcels.
  const q = rng(seed * 31 + 5), swing = (a) => (q() - 0.5) * 2 * a, mx = (p) => (p + 0.5) * P, my = (p) => (p + 0.5) * P - OY;
  const top = q() < 0.5, near = [[0, top ? 0 : Q - 1, T.stone], [0, top ? Q - 1 : 0, T.sand]];
  for (const [px, py, t] of near) patch(t, 8 + q() * 2, my(py) + swing(3) + (py ? -2 : 2), 5.6, 5.4);
  const far = []; for (let py = 0; py < Q; py++) for (let px = 1; px < Q; px++) if (!(px * P < M && py * P >= OY && py * P < OY + M)) far.push([px, py]);
  const theme = [[T.forest], [T.fertile], [T.ore, T.forest], [T.oil], [T.stone, T.forest], [T.sand, T.fertile], [T.ore, "lake"], [T.fertile, "lake"], [T.oil, T.sand], [T.forest, T.stone]];
  for (let k = theme.length - 1; k > 0; k--) { const j = Math.floor(q() * (k + 1)); [theme[k], theme[j]] = [theme[j], theme[k]]; }
  far.forEach(([px, py], k) => {
    const [a, b] = theme[k % theme.length], side = q() < 0.5 ? -1 : 1, tall = q() < 0.5 ? -1 : 1, two = b !== undefined;
    const put = (t, dx, dy2, s) => { const x = mx(px) + dx + swing(1.5), y = my(py) + dy2 + swing(1.5); if (t === "lake") lake(x, y, 4.2 + q() * 1.6, 3.4 + q() * 1.4); else patch(t, x, y, s * (1 + q() * 0.2), s * (0.85 + q() * 0.2)); };
    if (two) put(b, 5.5 * side, 6 * tall, 4.6);
    put(a, two ? -4.5 * side : 0, two ? -4.5 * tall : 0, two ? 5.6 : 7.2);
  });
  function lake(cx, cy2, rx, ry) { each((x, y, i) => { if (Math.hypot((x - cx) / rx, (y - cy2) / ry) + n2(x * 0.22 + 9, y * 0.22) * 0.3 < 1 && !core(x, y)) terrain[i] = T.water; }); }
  each((x, y, i) => { if (!core(x, y) && terrain[i] === T.grass && x > 0 && x < N - 1 && y > -OY && y < N - OY - 1 && n(x * 0.21 + 50, y * 0.21) > 0.52 && q() < 0.5) terrain[i] = T.forest; });

  // The railway to the outside world comes in over the north edge, on the start's side of the river, down to your land.
  let gx = Math.round(M * 0.36);
  for (let k = 0; k < 8 && terrain[at(gx, 0)] === T.water; k++) gx--;
  for (let y = -OY; y < 2; y++) if (terrain[at(gx, y)] !== T.water) terrain[at(gx, y)] = T.grass;
  return { terrain, depot: [0, dy + OY], gate: [2, dy + OY], railGate: [gx, 0], railEnd: [gx, OY] };
}
