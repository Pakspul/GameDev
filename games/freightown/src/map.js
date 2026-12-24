// Freightown: the land. One seed makes one map of 800 × 600 units: a river from north to south with two bends, the road that
// comes in from the west and the railway beside it, and what's in the ground, as round patches with a frayed edge. The land
// you start with (300 × 200, on the west edge) has forest, good soil, iron and a little oil, so the first chains are a short
// drive. Stone and sand lie just past its borders, and further out are bigger patches of everything, some over the river.
// Pure maths, no browser.
import { CONFIG as C } from "./config.js";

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

/** The land: { river: { p, half } (the four points of its curve), spots: [{ type, x, z, r }], road and rail (z where they
 *  come in on the west edge), out (z where a second road leaves on the east edge) } */
export function makeLand(seed) {
  const r = rng(seed * 7919 + 13), jit = (n) => (r() - 0.5) * 2 * n, spots = [], [X, Z] = [C.map.x, C.map.z], P = C.map.parcel, K = C.map.core;
  const river = { p: [[195 + jit(45), -400], [60 + jit(25), -130 + jit(20)], [215 + jit(35), 60], [130 + jit(45), 400]], half: 10 };
  const bez = (t) => { const u = 1 - t, p = river.p; return [0, 1].map((k) => u * u * u * p[0][k] + 3 * u * u * t * p[1][k] + 3 * u * t * t * p[2][k] + t * t * t * p[3][k]); }, line = Array.from({ length: 81 }, (_, k) => bez(k / 80));
  const dry = (x, z, q) => line.every(([u, v]) => Math.hypot(u - x, v - z) > q + river.half + 4), apart = (x, z, q) => spots.every((s) => Math.hypot(s.x - x, s.z - z) > s.r + q + 5);
  const put = (type, x, z, q) => { spots.push({ type, x: Math.round(x), z: Math.round(z), r: Math.round(q) }); };
  // What you start with: the road in the middle, wood on one side of it and grain on the other, iron and oil further in.
  const road = Math.round(jit(14)), m = r() < 0.5 ? 1 : -1, rail = road - m * 84;
  put("forest", -322 + jit(12), road + m * 48, 27 + r() * 4); put("fertile", -318 + jit(12), road - m * 46, 27 + r() * 4); put("ore", -166 + jit(16), road - m * (52 + r() * 8), 20 + r() * 4); put("oil", -138 + jit(12), road + m * (56 + r() * 8), 17 + r() * 3);
  // One patch in most of the parcels for sale. Those next to the start come first, with what the start hasn't got.
  const near = [], far = []; for (let i = 0; i < 2 * X / P; i++) for (let j = 0; j < 2 * Z / P; j++) { const x = -X + (i + 0.5) * P, z = -Z + (j + 0.5) * P; if (x > K[0] && x < K[2] && z > K[1] && z < K[3]) continue; (x < K[2] + P && z > K[1] - P && z < K[3] + P ? near : far).push([x, z]); }
  const mix = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }, kinds = ["stone", "sand", "fertile", "forest", "ore", null, "stone", "sand", "oil"]; mix(near); mix(far);
  const fill = (list, first, size) => list.forEach(([x, z], k) => { const type = k < first.length ? first[k] : kinds[Math.floor(r() * kinds.length)]; if (!type) return; for (let n = 0; n < 24; n++) { const q = size + r() * 13 - n * 0.4, u = x + jit(P * 0.32), v = z + jit(P * 0.32); if (Math.abs(u) + q * 0.7 < X && Math.abs(v) + q * 0.7 < Z && dry(u, v, q) && apart(u, v, q)) { put(type, u, v, q); return; } } });
  fill(near, ["stone", "sand", "stone", "forest", "fertile", "sand"], 24); fill(far, ["ore", "oil", "ore", "oil", "sand", "stone", "forest", "fertile"], 30);
  return { river, spots, road, rail, out: Math.round(jit(120)) };
}
