// TBD's planet: seeded, with no edge, generated in chunks. Pure logic, no browser, so Node tests can run it.
//
// The ground is a height field built from value noise: broad hills, ridges, craters, frozen lakes in the low parts.
// Every point gets a terrain class (ice, frost, rock, ridge, dust). On top of that, three grids place things:
//   scenery    every 40 wu: boulders, pebbles, snow drifts, ice cracks (drawn once into the chunk)
//   resources  every 170 wu: scrap, iron and copper veins, crystals
//   places     every 720 wu: cold vents, wrecks, probes, Forerunner ruins, mob camps, a dormant machine, caves
// A few places near the crashed pod are fixed, so every planet starts with something to find close by.
// Distance from the pod sets how dark it is and the zone level; past DEEP you are in the Deep Dark.
//
// Units are world units (wu): the hero is about 24 wu across.

export const CHUNK = 256;          // wu per chunk side
export const SAMPLE = 2;           // wu between height samples
export const N = CHUNK / SAMPLE;   // cells per chunk side (N + 1 samples, plus a margin of one)
export const T = { ICE: 0, FROST: 1, ROCK: 2, RIDGE: 3, DUST: 4 };
export const DEEP = 3600;          // distance from the pod where the Deep Dark starts
export const KINDS = ["pod", "vent", "wreck", "probe", "ruin", "camp", "machine", "cave", "iron", "copper", "crystal", "scrap"];
/** Places that show on the map once found (scrap is too common to be worth an icon). */
export const MAPPED = new Set(["pod", "vent", "wreck", "probe", "ruin", "camp", "machine", "cave", "iron", "copper", "crystal"]);

// ---- Noise -------------------------------------------------------------------------------------------------------
export function hash2(seed, x, y) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(seed | 0, 1103515245);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  h = Math.imul(h, 2246822519);
  h ^= h >>> 13;
  return (h >>> 0) / 4294967296;
}
function vnoise(seed, x, y) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(seed, xi, yi), b = hash2(seed, xi + 1, yi), c = hash2(seed, xi, yi + 1), d = hash2(seed, xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(seed, x, y, oct) {
  let s = 0, a = 0.5, f = 1, n = 0;
  for (let i = 0; i < oct; i++) { s += a * vnoise(seed + i * 1013, x * f, y * f); n += a; a *= 0.5; f *= 2.03; }
  return s / n;
}
const smooth = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };

/** How dark the land is at this distance from the pod: 0 near the pod, 1 at the Deep Dark. */
export const darkness = (d) => smooth(500, DEEP, d);
/** Zone level at this distance: slow in the starting region, fast in the Deep Dark. */
export function zoneLevel(d) {
  if (d < DEEP) return Math.min(10, 1 + Math.floor(d / 360));
  return 10 + Math.floor(Math.pow((d - DEEP) / 200, 1.35));
}

// ---- The planet ----------------------------------------------------------------------------------------------------
export const LAKE = 0.37, ROCK = 0.58, RIDGE = 0.955, FLOOR = 0.45;
const CRATER = 520, G_SCENERY = 40, G_RES = 170, G_PLACE = 720;

export class World {
  constructor(seed) {
    this.seed = seed >>> 0;
    this.chunks = new Map();
  }

  /** Height (0..1, about), terrain class and the crater floor amount at a point. */
  sample(x, y) {
    const s = this.seed;
    let h = fbm(s, x / 900, y / 900, 5);
    let lake = fbm(s + 5, x / 700, y / 700, 4);
    const rg = 1 - Math.abs(fbm(s + 7, x / 520, y / 520, 3) * 2 - 1);
    h += Math.pow(rg, 6) * 0.2;
    // Craters: one per cell at most, looked up in the 3×3 cells around the point.
    let floor = 0;
    const gx = Math.floor(x / CRATER), gy = Math.floor(y / CRATER);
    for (let j = gy - 1; j <= gy + 1; j++) for (let i = gx - 1; i <= gx + 1; i++) {
      if (hash2(s + 31, i, j) > 0.4) continue;
      const cx = (i + 0.2 + 0.6 * hash2(s + 32, i, j)) * CRATER, cy = (j + 0.2 + 0.6 * hash2(s + 33, i, j)) * CRATER;
      if (cx * cx + cy * cy < 450 * 450) continue; // no crater on top of the pod
      const r = 50 + 120 * hash2(s + 34, i, j);
      const q = Math.hypot(x - cx, y - cy) / r;
      if (q < 1) { h -= (1 - q * q) * 0.14 * (r / 150); floor = Math.max(floor, 1 - q); }
      if (q > 0.8 && q < 1.4) h += 0.06 * Math.max(0, 1 - Math.abs(q - 1.05) / 0.3);
    }
    // The pod lands on flat, firm ground.
    const d = Math.hypot(x, y);
    if (d < 340) { const k = smooth(340, 150, d); h += (0.56 - h) * k; floor *= 1 - k; }
    const rock = fbm(s + 13, x / 380, y / 380, 3);
    // No lake under the pod: lift the lake field smoothly near it.
    if (d < 420 && lake < LAKE + 0.03) lake += (LAKE + 0.03 - lake) * smooth(420, 220, d);
    let cls;
    if (lake < LAKE) cls = T.ICE;
    else if (floor > FLOOR) cls = T.DUST;
    else if (rg > RIDGE && h > 0.45) cls = T.RIDGE;
    else if (rock > ROCK) cls = T.ROCK;
    else cls = T.FROST;
    return { h, cls, lake, rock, rg, floor };
  }

  /** The chunk at chunk coordinates (cx, cy): height, shading and class per sample, scenery and things. */
  chunk(cx, cy) {
    const key = cx + "," + cy;
    let c = this.chunks.get(key);
    if (c) return c;
    const M = N + 3; // samples -1 .. N+1
    const hs = new Float32Array(M * M), cl = new Uint8Array(M * M);
    const S = N + 1;
    // The continuous fields behind the classes, for styles that blend or outline them.
    const f = { lake: new Float32Array(S * S), rock: new Float32Array(S * S), rg: new Float32Array(S * S), floor: new Float32Array(S * S) };
    const x0 = cx * CHUNK, y0 = cy * CHUNK;
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) {
      const p = this.sample(x0 + (i - 1) * SAMPLE, y0 + (j - 1) * SAMPLE);
      hs[j * M + i] = p.h; cl[j * M + i] = p.cls;
      if (i > 0 && j > 0 && i <= S && j <= S) { const k = (j - 1) * S + (i - 1); f.lake[k] = p.lake; f.rock[k] = p.rock; f.rg[k] = p.h > 0.45 ? p.rg : 0; f.floor[k] = p.floor; }
    }
    // (N+1)² samples on the chunk's corners, with a shade from the slope (light from the top left).
    const h = new Float32Array(S * S), shade = new Float32Array(S * S), cls = new Uint8Array(S * S);
    for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
      const k = (j + 1) * M + (i + 1);
      h[j * S + i] = hs[k]; cls[j * S + i] = cl[k];
      const dx = hs[k + 1] - hs[k - 1], dy = hs[k + M] - hs[k - M];
      shade[j * S + i] = Math.max(0, Math.min(1, 0.55 - (dx + dy) * 30));
    }
    const loose = this.loose && this.loose.get(key);
    c = { cx, cy, x0, y0, h, shade, cls, f, scenery: this.scenery(x0, y0), things: loose || this.thingsIn(x0, y0) };
    this.chunks.set(key, c);
    // Keep memory in check on long walks: forget the oldest chunks (they're rebuilt on the way back).
    if (this.chunks.size > 160) this.chunks.delete(this.chunks.keys().next().value);
    return c;
  }

  /** Scenery whose centre lies in, or close to, the chunk (a boulder on the edge is drawn into both chunks). */
  scenery(x0, y0) {
    const s = this.seed, out = [], m = 20;
    for (let gy = Math.floor((y0 - m) / G_SCENERY); gy <= Math.floor((y0 + CHUNK + m) / G_SCENERY); gy++)
      for (let gx = Math.floor((x0 - m) / G_SCENERY); gx <= Math.floor((x0 + CHUNK + m) / G_SCENERY); gx++) {
        const p = hash2(s + 51, gx, gy);
        const x = (gx + 0.1 + 0.8 * hash2(s + 52, gx, gy)) * G_SCENERY, y = (gy + 0.1 + 0.8 * hash2(s + 53, gx, gy)) * G_SCENERY;
        if (x < x0 - m || x > x0 + CHUNK + m || y < y0 - m || y > y0 + CHUNK + m) continue;
        if (Math.hypot(x, y) < 70) continue; // keep the pod clear
        const { cls } = this.sample(x, y);
        const v = hash2(s + 54, gx, gy);
        let kind = null, r = 0;
        if (cls === T.ROCK || cls === T.RIDGE) { if (p < 0.34) { kind = "boulder"; r = 5 + 10 * v; } else if (p < 0.55) kind = "pebbles"; }
        else if (cls === T.FROST) { if (p < 0.05) { kind = "boulder"; r = 4 + 6 * v; } else if (p < 0.15) kind = "drift"; else if (p < 0.2) kind = "pebbles"; }
        else if (cls === T.ICE) { if (p < 0.12) kind = "crack"; }
        else if (cls === T.DUST) { if (p < 0.18) kind = "pebbles"; }
        if (kind) out.push({ kind, x, y, r: r || 6, v, solid: kind === "boulder" && r > 7 });
      }
    return out;
  }

  /** Resources and places whose position lies inside the chunk. */
  thingsIn(x0, y0) {
    const s = this.seed, out = [];
    const inside = (t) => t.x >= x0 && t.x < x0 + CHUNK && t.y >= y0 && t.y < y0 + CHUNK;
    for (const t of STARTERS) if (inside(t)) out.push({ ...t, id: "start:" + t.kind + ":" + t.x + "," + t.y, v: 0.5, lvl: zoneLevel(Math.hypot(t.x, t.y)) });
    for (let gy = Math.floor(y0 / G_RES); gy <= Math.floor((y0 + CHUNK) / G_RES); gy++)
      for (let gx = Math.floor(x0 / G_RES); gx <= Math.floor((x0 + CHUNK) / G_RES); gx++) {
        if (hash2(s + 61, gx, gy) > 0.22) continue;
        const x = (gx + 0.15 + 0.7 * hash2(s + 62, gx, gy)) * G_RES, y = (gy + 0.15 + 0.7 * hash2(s + 63, gx, gy)) * G_RES;
        if (!inside({ x, y })) continue;
        const d = Math.hypot(x, y);
        if (d < 150) continue;
        const { cls } = this.sample(x, y);
        const p = hash2(s + 64, gx, gy), deep = darkness(d);
        let kind;
        if (p < 0.3 - 0.15 * deep) kind = "scrap";
        else if (p < 0.6 - 0.1 * deep) kind = cls === T.ICE ? "crystal" : "iron";
        else if (p < 0.82 - 0.05 * deep) kind = cls === T.ICE ? "crystal" : "copper";
        else kind = "crystal";
        out.push({ kind, x, y, r: kind === "crystal" ? 10 : 0, v: hash2(s + 65, gx, gy), id: kind + ":" + gx + "," + gy, lvl: zoneLevel(d) });
      }
    for (let gy = Math.floor(y0 / G_PLACE); gy <= Math.floor((y0 + CHUNK) / G_PLACE); gy++)
      for (let gx = Math.floor(x0 / G_PLACE); gx <= Math.floor((x0 + CHUNK) / G_PLACE); gx++) {
        const x = (gx + 0.15 + 0.7 * hash2(s + 71, gx, gy)) * G_PLACE, y = (gy + 0.15 + 0.7 * hash2(s + 72, gx, gy)) * G_PLACE;
        if (!inside({ x, y })) continue;
        const d = Math.hypot(x, y);
        if (d < 1300 || hash2(s + 73, gx, gy) > 0.72) continue; // the fixed starters cover the first stretch
        const deep = darkness(d), p = hash2(s + 74, gx, gy);
        const { cls } = this.sample(x, y);
        const w = [["vent", 0.18], ["wreck", 0.14], ["probe", 0.06], ["ruin", 0.12 + 0.06 * deep], ["camp", 0.22 + 0.2 * deep], ["machine", 0.08], ["cave", 0.12]];
        const sum = w.reduce((a, [, n]) => a + n, 0);
        let acc = 0, kind = "vent";
        for (const [k, n] of w) { acc += n / sum; if (p < acc) { kind = k; break; } }
        if (cls === T.ICE && (kind === "vent" || kind === "cave")) kind = "wreck";
        out.push({ kind, x, y, r: RADIUS[kind] || 0, v: hash2(s + 75, gx, gy), id: kind + ":" + gx + "," + gy, lvl: zoneLevel(d) });
      }
    return out;
  }

  /** Every solid circle near a point (boulders and solid things), for walking into them. */
  solidsNear(x, y) {
    const out = [];
    const cx = Math.floor(x / CHUNK), cy = Math.floor(y / CHUNK);
    for (let j = cy - 1; j <= cy + 1; j++) for (let i = cx - 1; i <= cx + 1; i++) {
      const c = this.chunk(i, j);
      for (const s of c.scenery) if (s.solid && Math.abs(s.x - x) < 60 && Math.abs(s.y - y) < 60) out.push(s);
      for (const t of c.things) if (t.r && Math.abs(t.x - x) < 120 && Math.abs(t.y - y) < 120) out.push(t);
    }
    return out;
  }

  /** The things of a chunk, without building its ground if it isn't there yet (kept, so ids and objects stay the same). */
  thingsOf(cx, cy) {
    const c = this.chunks.get(cx + "," + cy);
    if (c) return c.things;
    const key = cx + "," + cy;
    this.loose = this.loose || new Map();
    let t = this.loose.get(key);
    if (!t) { t = this.thingsIn(cx * CHUNK, cy * CHUNK); this.loose.set(key, t); if (this.loose.size > 400) this.loose.delete(this.loose.keys().next().value); }
    return t;
  }

  /** Every resource and place within r of (x, y). */
  thingsNear(x, y, r) {
    const out = [];
    for (let j = Math.floor((y - r) / CHUNK); j <= Math.floor((y + r) / CHUNK); j++)
      for (let i = Math.floor((x - r) / CHUNK); i <= Math.floor((x + r) / CHUNK); i++)
        for (const t of this.thingsOf(i, j)) if (Math.hypot(t.x - x, t.y - y) <= r) out.push(t);
    return out;
  }
}

/** Solid radius of each kind of place (0: you walk over it). */
export const RADIUS = { pod: 22, wreck: 30, probe: 9, ruin: 0, camp: 18, machine: 16, crystal: 10 };

/** The fixed places near the pod, the same on every planet. */
const STARTERS = [
  { kind: "pod", x: 0, y: 0, r: RADIUS.pod },
  { kind: "scrap", x: 70, y: 60, r: 0 },
  { kind: "scrap", x: -90, y: -40, r: 0 },
  { kind: "iron", x: 210, y: 130, r: 0 },
  { kind: "vent", x: 360, y: -260, r: 0 },
  { kind: "copper", x: -260, y: -230, r: 0 },
  { kind: "probe", x: -520, y: 300, r: RADIUS.probe },
  { kind: "wreck", x: 640, y: 430, r: RADIUS.wreck },
  { kind: "crystal", x: 120, y: -560, r: RADIUS.crystal },
  { kind: "machine", x: -760, y: -380, r: RADIUS.machine },
  { kind: "ruin", x: -980, y: 720, r: 0 },
  { kind: "camp", x: 1050, y: -280, r: RADIUS.camp },
  { kind: "cave", x: 300, y: 1050, r: 0 },
];

/** Where the crawlers of a mob camp are at time t (seconds): wandering on a leash, turning toward the hero when close. */
export function crawlers(camp, t, hx, hy) {
  const n = 3 + Math.floor(camp.v * 3), out = [];
  const near = Math.hypot(hx - camp.x, hy - camp.y) < 190;
  for (let i = 0; i < n; i++) {
    const ph = i * 2.4 + camp.v * 10;
    let a = ph + t * (0.25 + 0.1 * i) + Math.sin(t * 0.7 + ph) * 0.8;
    let rr = 40 + 30 * Math.sin(t * 0.5 + ph * 1.7);
    let x = camp.x + Math.cos(a) * rr, y = camp.y + Math.sin(a) * rr;
    let face = a + Math.PI / 2;
    if (near) {
      // Drift toward the hero, but never beyond the leash.
      const dx = hx - x, dy = hy - y, dd = Math.hypot(dx, dy) || 1;
      x += (dx / dd) * 18; y += (dy / dd) * 18;
      const lx = x - camp.x, ly = y - camp.y, ld = Math.hypot(lx, ly);
      if (ld > 95) { x = camp.x + (lx / ld) * 95; y = camp.y + (ly / ld) * 95; }
      face = Math.atan2(dy, dx);
    }
    out.push({ x, y, face, i });
  }
  return out;
}

/** Name of the terrain class, for the zone label. */
export const ZONE = { [T.ICE]: "ice", [T.FROST]: "frost", [T.ROCK]: "rock", [T.RIDGE]: "ridge", [T.DUST]: "dust" };
