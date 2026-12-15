// TBD's planet: seeded, with no edge, generated in chunks. Pure logic, no browser, so Node tests can run it.
//
// The ground is a height field built from value noise: broad hills, ridges, craters, frozen lakes in the low parts.
// Every point gets a terrain class (ice, frost, rock, ridge, dust). On top of that, three grids place things
// (sizes and amounts in src/config.js):
//   scenery    boulders, pebbles, snow drifts, ice cracks: decoration, painted once into the chunk, never in the way
//   resources  iron and copper veins (long seams, not points), crystals, scrap
//   places     cold vents, wrecks, probes, Forerunner ruins, mob camps, a dormant machine, caves
// What you find depends on the ring around the pod (RING in config.js): the crash site has only the pod and its
// wreckage (scrap, the solar cell that broke off), the next ring only veins, and everything else comes after that.
// A few things are fixed, so every planet starts the same way (the first veins, a crawler nest, the first vent).
// Distance from the pod sets how dark it is and the zone level; past DEEP is the Deep Dark.
// Things can be taken (a scrap pile you picked up): take() removes them for good, also from chunks built later.
//
// Units are world units (wu): the hero is about 24 wu across.
import { RING, DEEP, GRID, FILL, VEIN, VEIN_REACH, CRASH_SCRAP, SQ } from "./config.js";

export const CHUNK = 256;          // wu per chunk side
export const SAMPLE = 2;           // wu between height samples
export const N = CHUNK / SAMPLE;   // cells per chunk side (N + 1 samples, plus a margin of one)
export const T = { ICE: 0, FROST: 1, ROCK: 2, RIDGE: 3, DUST: 4 };
export { DEEP, RING };
export const KINDS = ["pod", "cell", "vent", "wreck", "probe", "ruin", "camp", "machine", "cave", "iron", "copper", "crystal", "scrap"];
/** Things that show on the map once found (passed or scanned). Scrap too: it is rare past the crash site. */
export const MAPPED = new Set(["pod", "cell", "vent", "wreck", "probe", "ruin", "camp", "machine", "cave", "iron", "copper", "crystal", "scrap"]);
/** Kinds that are veins: a seam of lines, found and stood next to anywhere along it. */
export const VEINS = new Set(["iron", "copper"]);
/** The ring a distance from the pod lies in: "crash", "veins", "open" or "deep". */
export const ringOf = (d) => (d < RING.crash ? "crash" : d < RING.veins ? "veins" : d < DEEP ? "open" : "deep");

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

/** How dark the land is at this distance from the pod: 0 near the pod, 1 at the Deep Dark. Quick at first, then slower. */
export function darkness(d) {
  const t = Math.min(1, Math.max(0, (d - 1000) / (DEEP - 1000)));
  return 1 - (1 - t) * (1 - t);
}
/** Zone level at this distance: slow in the starting region, fast in the Deep Dark. */
export function zoneLevel(d) {
  if (d < DEEP) return Math.min(10, 1 + Math.floor(d / 2500));
  return 10 + Math.floor(Math.pow((d - DEEP) / 200, 1.35));
}

// ---- The planet ----------------------------------------------------------------------------------------------------
export const LAKE = 0.37, ROCK = 0.58, RIDGE = 0.955, FLOOR = 0.45;
const CRATER = GRID.crater, G_SCENERY = GRID.scenery, G_RES = GRID.res, G_PLACE = GRID.place;

export class World {
  constructor(seed) {
    this.seed = seed >>> 0;
    this.chunks = new Map();
    this.gone = new Set();   // ids of things taken for good (picked up)
    this.built = new Set();  // build squares "i,j" with a building on them: no scenery there
    this.starters = [...STARTERS, ...crashScrap(this.seed)].map((t) => {
      if (VEINS.has(t.kind)) t = { ...t, ...this.dry(t.x, t.y, t.ox || 0, t.oy || 0) }; // a vein in a frozen lake looks wrong: move it round to dry ground
      const o = { r: RADIUS[t.kind] || 0, v: 0.5, ...t, id: t.id || "start:" + t.kind + ":" + t.x + "," + t.y, lvl: zoneLevel(Math.hypot(t.x, t.y)) };
      if (t.kind === "scrap" && !t.n) o.n = 4;
      if (VEINS.has(t.kind)) Object.assign(o, veinShape(this.seed, t.x, t.y, t.x, t.y, 440)); // the first veins are long: room for miners
      return o;
    });
  }

  /** The nearest point at the same distance from (ox, oy) (the pod), going round, that is not on a frozen lake. */
  dry(x, y, ox = 0, oy = 0) {
    const d = Math.hypot(x - ox, y - oy), a0 = Math.atan2(y - oy, x - ox), step = Math.min(0.13, 130 / d);
    for (let i = 0; i < 24; i++) {
      const a = a0 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * step, px = Math.round(ox + Math.cos(a) * d), py = Math.round(oy + Math.sin(a) * d);
      if (this.sample(px, py).cls !== T.ICE) return { x: px, y: py };
    }
    return { x, y };
  }
  /** Take a thing away for good (a scrap pile you picked up): from its chunk now, and from chunks built later. */
  take(t) {
    this.gone.add(t.id);
    const cx = Math.floor(t.x / CHUNK), cy = Math.floor(t.y / CHUNK), key = cx + "," + cy;
    for (const m of [this.chunks.get(key) && this.chunks.get(key).things, this.loose && this.loose.get(key)]) {
      if (!m) continue;
      const i = m.indexOf(t) >= 0 ? m.indexOf(t) : m.findIndex((o) => o.id === t.id);
      if (i >= 0) m.splice(i, 1);
    }
  }
  /** Mark build squares as built on: the scenery under them is gone. Returns the chunks to paint again. */
  buildOn(squares) {
    const out = new Set();
    for (const [i, j] of squares) {
      this.built.add(i + "," + j);
      for (const [x, y] of [[i * SQ - 24, j * SQ - 24], [(i + 1) * SQ + 24, (j + 1) * SQ + 24], [i * SQ - 24, (j + 1) * SQ + 24], [(i + 1) * SQ + 24, j * SQ - 24]]) out.add(Math.floor(x / CHUNK) + "," + Math.floor(y / CHUNK));
    }
    for (const key of out) { const c = this.chunks.get(key); if (c) c.scenery = this.scenery(c.x0, c.y0); }
    return [...out];
  }

  /** Where the fixed thing of a kind lies on this planet (the pod, the first veins, vent, wreck, probe). */
  starterAt(kind) { const t = this.starters.find((s) => s.kind === kind); return t && { x: t.x, y: t.y }; }

  /** Height (0..1, about), terrain class and the crater floor amount at a point. */
  sample(x, y) {
    const s = this.seed;
    let h = fbm(s, x / 1400, y / 1400, 5);
    let lake = fbm(s + 5, x / 1100, y / 1100, 4);
    const rg = 1 - Math.abs(fbm(s + 7, x / 800, y / 800, 3) * 2 - 1);
    h += Math.pow(rg, 6) * 0.2;
    // Craters: one per cell at most, looked up in the 3×3 cells around the point.
    let floor = 0;
    const gx = Math.floor(x / CRATER), gy = Math.floor(y / CRATER);
    for (let j = gy - 1; j <= gy + 1; j++) for (let i = gx - 1; i <= gx + 1; i++) {
      if (hash2(s + 31, i, j) > 0.4) continue;
      const cx = (i + 0.2 + 0.6 * hash2(s + 32, i, j)) * CRATER, cy = (j + 0.2 + 0.6 * hash2(s + 33, i, j)) * CRATER;
      if (cx * cx + cy * cy < RING.crash * RING.crash) continue; // no crater on top of the pod
      const r = 70 + 180 * hash2(s + 34, i, j);
      const q = Math.hypot(x - cx, y - cy) / r;
      if (q < 1) { h -= (1 - q * q) * 0.14 * (r / 150); floor = Math.max(floor, 1 - q); }
      if (q > 0.8 && q < 1.4) h += 0.06 * Math.max(0, 1 - Math.abs(q - 1.05) / 0.3);
    }
    // The pod lands on flat, firm ground.
    const d = Math.hypot(x, y);
    if (d < 520) { const k = smooth(520, 240, d); h += (0.56 - h) * k; floor *= 1 - k; }
    const rock = fbm(s + 13, x / 600, y / 600, 3);
    // No lake under the pod: lift the lake field smoothly near it.
    if (d < 650 && lake < LAKE + 0.03) lake += (LAKE + 0.03 - lake) * smooth(650, 350, d);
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

  /** Scenery whose centre lies in, or close to, the chunk (a boulder on the edge is drawn into both chunks). Never solid. */
  scenery(x0, y0) {
    const s = this.seed, out = [], m = 20;
    for (let gy = Math.floor((y0 - m) / G_SCENERY); gy <= Math.floor((y0 + CHUNK + m) / G_SCENERY); gy++)
      for (let gx = Math.floor((x0 - m) / G_SCENERY); gx <= Math.floor((x0 + CHUNK + m) / G_SCENERY); gx++) {
        const p = hash2(s + 51, gx, gy);
        const x = (gx + 0.1 + 0.8 * hash2(s + 52, gx, gy)) * G_SCENERY, y = (gy + 0.1 + 0.8 * hash2(s + 53, gx, gy)) * G_SCENERY;
        if (x < x0 - m || x > x0 + CHUNK + m || y < y0 - m || y > y0 + CHUNK + m) continue;
        if (p > 0.3) continue; // most of the ground is bare
        if (Math.hypot(x, y) < 90) continue; // keep the pod clear
        if (this.built.size && this.built.has(Math.floor(x / SQ) + "," + Math.floor(y / SQ))) continue; // built over: cleared
        const { cls } = this.sample(x, y);
        const v = hash2(s + 54, gx, gy);
        let kind = null, r = 0;
        if (cls === T.ROCK || cls === T.RIDGE) { if (p < 0.12) { kind = "boulder"; r = 5 + 10 * v; } else if (p < 0.3) kind = "pebbles"; }
        else if (cls === T.FROST) { if (p < 0.012) { kind = "boulder"; r = 4 + 6 * v; } else if (p < 0.06) kind = "drift"; else if (p < 0.085) kind = "pebbles"; }
        else if (cls === T.ICE) { if (p < 0.08) kind = "crack"; }
        else if (cls === T.DUST) { if (p < 0.1) kind = "pebbles"; }
        if (kind) out.push({ kind, x, y, r: r || 6, v });
      }
    return out;
  }

  /** Resources and places whose position (centre) lies inside the chunk. */
  thingsIn(x0, y0) {
    const s = this.seed, out = [];
    const inside = (t) => t.x >= x0 && t.x < x0 + CHUNK && t.y >= y0 && t.y < y0 + CHUNK;
    const nearStarter = (x, y, r) => this.starters.some((t) => t.kind !== "scrap" && Math.hypot(t.x - x, t.y - y) < r);
    for (const t of this.starters) if (inside(t) && !this.gone.has(t.id)) out.push(t);
    for (let gy = Math.floor(y0 / G_RES); gy <= Math.floor((y0 + CHUNK) / G_RES); gy++)
      for (let gx = Math.floor(x0 / G_RES); gx <= Math.floor((x0 + CHUNK) / G_RES); gx++) {
        const x = (gx + 0.15 + 0.7 * hash2(s + 62, gx, gy)) * G_RES, y = (gy + 0.15 + 0.7 * hash2(s + 63, gx, gy)) * G_RES;
        if (!inside({ x, y })) continue;
        const d = Math.hypot(x, y), ring = ringOf(d);
        if (ring === "crash") continue; // the crash site has only the pod and its wreckage
        if (hash2(s + 61, gx, gy) > (ring === "veins" ? FILL.veinRing : FILL.res)) continue;
        if (nearStarter(x, y, 420)) continue;
        const { cls } = this.sample(x, y);
        const p = hash2(s + 64, gx, gy), deep = darkness(d);
        let kind;
        if (ring === "veins") {
          if (cls === T.ICE) continue; // no veins under the frozen lakes this close to home
          kind = p < 0.55 ? "iron" : "copper";
        } else if (p < 0.2 - 0.1 * deep) kind = "scrap";
        else if ((cls === T.ICE && p > 0.5) || p > 0.86 - 0.05 * deep) kind = "crystal";
        else kind = p < 0.52 ? "iron" : "copper";
        const t = { kind, x, y, r: kind === "crystal" ? 10 : 0, v: hash2(s + 65, gx, gy), id: kind + ":" + gx + "," + gy, lvl: zoneLevel(d) };
        if (this.gone.has(t.id)) continue;
        if (VEINS.has(kind)) Object.assign(t, veinShape(s, gx, gy, x, y));
        if (kind === "scrap") t.n = 3 + Math.floor(t.v * 4);
        out.push(t);
      }
    for (let gy = Math.floor(y0 / G_PLACE); gy <= Math.floor((y0 + CHUNK) / G_PLACE); gy++)
      for (let gx = Math.floor(x0 / G_PLACE); gx <= Math.floor((x0 + CHUNK) / G_PLACE); gx++) {
        const x = (gx + 0.15 + 0.7 * hash2(s + 71, gx, gy)) * G_PLACE, y = (gy + 0.15 + 0.7 * hash2(s + 72, gx, gy)) * G_PLACE;
        if (!inside({ x, y })) continue;
        const d = Math.hypot(x, y);
        if (d < RING.veins + 300 || hash2(s + 73, gx, gy) > FILL.place) continue; // places only past the vein ring
        if (nearStarter(x, y, 700)) continue; // and not on top of the fixed ones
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

  /** Every solid circle near a point, for driving into them. Only things are solid (the pod, wrecks, nests…), never scenery. */
  solidsNear(x, y) {
    const out = [];
    const cx = Math.floor(x / CHUNK), cy = Math.floor(y / CHUNK);
    for (let j = cy - 1; j <= cy + 1; j++) for (let i = cx - 1; i <= cx + 1; i++)
      for (const t of this.thingsOf(i, j)) if (t.r && Math.abs(t.x - x) < 120 && Math.abs(t.y - y) < 120) out.push(t);
    return out;
  }

  /** The things of a chunk, without building its ground if it isn't there yet (kept, so ids and objects stay the same). */
  thingsOf(cx, cy) {
    const c = this.chunks.get(cx + "," + cy);
    if (c) return c.things;
    const key = cx + "," + cy;
    this.loose = this.loose || new Map();
    let t = this.loose.get(key);
    if (!t) { t = this.thingsIn(cx * CHUNK, cy * CHUNK); this.loose.set(key, t); if (this.loose.size > 600) this.loose.delete(this.loose.keys().next().value); }
    return t;
  }

  /** Every resource and place within r of (x, y): a vein counts when any part of it is that close. */
  thingsNear(x, y, r) {
    const out = [], m = r + VEIN_REACH;
    for (let j = Math.floor((y - m) / CHUNK); j <= Math.floor((y + m) / CHUNK); j++)
      for (let i = Math.floor((x - m) / CHUNK); i <= Math.floor((x + m) / CHUNK); i++)
        for (const t of this.thingsOf(i, j)) if ((t.lines ? distTo(t, x, y) : Math.hypot(t.x - x, t.y - y)) <= r) out.push(t);
    return out;
  }
}

/** Distance from a point to the edge of a thing: to the nearest part of a vein's seam, or to the rim of a solid. */
export function distTo(t, x, y) {
  if (!t.lines) return Math.hypot(t.x - x, t.y - y) - (t.r || 0);
  let best = 1e9;
  for (const L of t.lines) for (let i = 1; i < L.length; i++) {
    const [ax, ay, aw] = L[i - 1], [bx, by] = L[i];
    const dx = bx - ax, dy = by - ay, k = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
    best = Math.min(best, Math.hypot(x - ax - dx * k, y - ay - dy * k) - aw / 2);
  }
  return best;
}

/**
 * The shape of a vein around its centre (x, y): a wandering seam, thick in the middle and thin at the ends, sometimes
 * with a branch. Lines are lists of [x, y, width]. (gx, gy) only pick the random numbers.
 */
export function veinShape(seed, gx, gy, x, y, minLen = 0) {
  const h = (k, i = 0) => hash2(seed + 200 + k, gx + i * 7919, gy - i * 104729);
  const len = Math.max(minLen, VEIN.len[0] + (VEIN.len[1] - VEIN.len[0]) * h(0)), W = VEIN.width[0] + (VEIN.width[1] - VEIN.width[0]) * h(1);
  const a0 = h(2) * Math.PI, n = Math.max(3, Math.round(len / 2 / VEIN.seg));
  const arm = (dir, k) => {
    const pts = [];
    let px = x, py = y, a = dir;
    for (let i = 1; i <= n; i++) {
      a += (h(k, i) - 0.5) * 0.7 + (dir - a) * 0.25; // wander, but keep the general direction
      px += Math.cos(a) * VEIN.seg; py += Math.sin(a) * VEIN.seg;
      pts.push([px, py]);
    }
    return pts;
  };
  const pts = [...arm(a0 + Math.PI, 4).reverse(), [x, y], ...arm(a0, 3)];
  const r1 = (v) => Math.round(v * 10) / 10;
  const main = pts.map(([px, py], i) => [r1(px), r1(py), r1(W * Math.max(0.2, Math.sqrt(Math.max(0, Math.sin((Math.PI * i) / (pts.length - 1))))))]);
  const lines = [main];
  if (h(5) < VEIN.branch) {
    // A branch from somewhere in the middle half, off to one side.
    const j = Math.floor(pts.length * (0.25 + 0.5 * h(6)));
    const [bx, by] = pts[j], [nx, ny] = pts[Math.min(pts.length - 1, j + 1)];
    let a = Math.atan2(ny - by, nx - bx) + (h(7) < 0.5 ? -1 : 1) * (0.6 + 0.5 * h(8));
    const m = Math.max(2, Math.round((n * (0.6 + 0.3 * h(9))))), br = [[bx, by, main[j][2] * 0.7]];
    let px = bx, py = by;
    for (let i = 1; i <= m; i++) {
      a += (h(10, i) - 0.5) * 0.6;
      px += Math.cos(a) * VEIN.seg; py += Math.sin(a) * VEIN.seg;
      br.push([r1(px), r1(py), r1(main[j][2] * 0.7 * Math.max(0.25, 1 - i / (m + 1)))]);
    }
    lines.push(br);
  }
  let reach = 0;
  for (const L of lines) for (const [px, py] of L) reach = Math.max(reach, Math.hypot(px - x, py - y));
  return { lines, reach: Math.ceil(reach + W) };
}

/** Solid radius of each kind of place (0: you drive over it). */
export const RADIUS = { pod: 22, wreck: 30, probe: 9, ruin: 0, camp: 18, machine: 16, crystal: 10, cell: 0 };

/** Behind the pod: the way it came in, so the skid mark and its wreckage lie there. */
export const SKID = { a: 0.4, len: 380 };
const skid = (d, off) => {
  const c = Math.cos(SKID.a), s = Math.sin(SKID.a);
  return { x: Math.round(-c * d - s * off), y: Math.round(-s * d + c * off) };
};

/**
 * The fixed things, the same on every planet: the crash site (the pod, wreckage along its skid mark, the solar cell
 * that broke off), a vein of each in the vein ring, and just past it a crawler nest, the first vent, a wreck, a probe.
 */
const STARTERS = [
  { kind: "pod", x: 0, y: 0, reach: SKID.len + 20 },
  { kind: "scrap", ...skid(110, 22) },
  { kind: "scrap", ...skid(205, -26) },
  { kind: "scrap", ...skid(300, 14) },
  { kind: "cell", x: 360, y: -470 },
  { kind: "iron", x: 1250, y: 600 },
  { kind: "copper", x: -1100, y: -1600 },
  { kind: "camp", x: 2000, y: 2870, id: "start:nest" },
  { kind: "vent", x: 3700, y: -1500 },
  // The first vent's own veins, a vein of each just next to it: the first factory starts there.
  { kind: "iron", x: 3400, y: -1180, ox: 3700, oy: -1500, id: "start:iron2" },
  { kind: "copper", x: 4040, y: -1760, ox: 3700, oy: -1500, id: "start:copper2" },
  { kind: "wreck", x: -3800, y: 1900 },
  { kind: "probe", x: -400, y: 4300 },
];

/** More wreckage of the landing, scattered over the crash site: seeded, so it differs from planet to planet. */
function crashScrap(seed) {
  const out = [], [a0, a1] = CRASH_SCRAP.amount;
  for (let k = 0; k < CRASH_SCRAP.piles; k++) {
    const a = hash2(seed + 81, k, 0) * Math.PI * 2, d = 160 + (RING.crash - 260) * hash2(seed + 82, k, 0);
    out.push({ kind: "scrap", x: Math.round(Math.cos(a) * d), y: Math.round(Math.sin(a) * d), v: hash2(seed + 83, k, 0), n: a0 + Math.floor(hash2(seed + 84, k, 0) * (a1 - a0 + 1)), id: "crash:scrap:" + k });
  }
  return out;
}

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
