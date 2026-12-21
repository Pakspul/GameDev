// Idle Miner: the shape of the site, without a browser (docs/IDLE-MINER.md, "The ground"). Everything here is a
// function of the game's state, so the simulation (what it costs to dig, what blocks what, routes) and the renderer
// (the ground's mesh) agree.
//
// The ground is a grid of real depths. Every dig site is a cone: a round floor of radius rf at depth d, and walls
// up to the grass whose slope depends on the rock they cut through (CONFIG.layers[].slope). The ground is the
// deepest of all the cones, so it never has to be saved: it is stamped again from the sites when a game loads.
// Digging a site deeper (or wider) costs the tonnes between the ground as it is and the cone it grows into, so an
// old pit costs nothing to dig into again, a slope is dug level first, and holes that touch simply become one pit.
import { CONFIG } from "./config.js";

const S = CONFIG.site, G = CONFIG.ground, F = CONFIG.floor, SH = CONFIG.shown, L = CONFIG.land;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
export const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

// ---- Depth: real and on screen ---------------------------------------------------------------------------------
/** How deep a real depth looks on screen (metres): nearly straight, a little more near the top. */
export const shownDepth = (d) => (d <= 0 ? 0 : d / SH.per + SH.top * (1 - Math.exp(-d / SH.topK)));

/** The benches: going down from the grass, a short steep wall, then a ledge, every `bench` metres (on screen). */
export function terrace(y) {
  if (y <= 0) return 0;
  const b = SH.bench, j = Math.floor(y / b), v = y - j * b;
  const t = clamp(v / (b * SH.wall), 0, 1);
  return b * j + b * (1 - (1 - t) * (1 - t));     // sharp at the top edge, rounded at the foot
}

/** The height of the ground on screen (0 on the grass, negative in a pit) for a real depth. */
export const heightOf = (d) => -terrace(shownDepth(d));

// ---- The walls -------------------------------------------------------------------------------------------------
// W(d): how far across a wall reaches to climb from depth d to the grass, layer by layer (each its own slope).
const LAY = CONFIG.layers.map((l, i, a) => ({ from: l.from, to: i + 1 < a.length ? a[i + 1].from : Infinity, slope: l.slope }));
export function wallWidth(d) {
  let w = 0;
  for (const l of LAY) { if (d <= l.from) break; w += (Math.min(d, l.to) - l.from) / l.slope; }
  return w;
}
// Where each layer starts across a wall (metres in from the grass), at what depth, and its slope.
const WALL_W = Float64Array.from(LAY, (l) => wallWidth(l.from)), WALL_D = Float64Array.from(LAY, (l) => l.from), WALL_S = Float64Array.from(LAY, (l) => l.slope);
const WALL_LAST = LAY.length - 1;
let wallK = 0;                  // the layer found last: the next point asked about is nearly always in the same one
/** The depth a wall has reached `w` metres in from the grass (the inverse of wallWidth). */
function wallDepth(w) {
  while (wallK > 0 && w < WALL_W[wallK]) wallK--;
  while (wallK < WALL_LAST && w >= WALL_W[wallK + 1]) wallK++;
  return WALL_D[wallK] + (w - WALL_W[wallK]) * WALL_S[wallK];
}

/** A site's floor radius for a depth, before any widening. */
export const floorFor = (d) => Math.min(F.rf[1], F.rf[0] + d * F.grow);

/** The rim isn't a perfect circle: it wobbles by up to this much. */
const WOBBLE = 0.08;
/** 1 + 0.05 sin(3a + seed) + 0.03 sin(5a + 2.3 seed) in the direction (dx, dz), `r` long. Worked out without the
 *  angle a (sin 3a and the rest are polynomials of sin a and cos a): this runs for every point of a pit, over
 *  100,000 times for one 800 m deep. */
function wobble(sh, dx, dz, r) {
  if (r < 1e-9) return 1 + 0.05 * sh.s3 + 0.03 * sh.s5;
  const c = dx / r, s = dz / r, c2 = c * c, s2 = s * s;
  return 1 + 0.05 * (s * (3 - 4 * s2) * sh.c3 + c * (4 * c2 - 3) * sh.s3)
    + 0.03 * (s * ((16 * s2 - 20) * s2 + 5) * sh.c5 + c * ((16 * c2 - 20) * c2 + 5) * sh.s5);
}

/** How far the rim of shape `sh` reaches in direction `a` (radians, from +x toward +z). */
export const rimAt = (sh, a) => sh.R * wobble(sh, Math.cos(a), Math.sin(a), 1);

/** A site as it is now: centre, real floor depth d, shown depth D, floor radius rf and rim radius R. `reach` is the
 *  furthest its rim gets (with the wobble). */
export function holeShape(site, d = site.d || 0, rf = site.rf || F.rf[0]) {
  const R = rf + wallWidth(d), seed = site.seed || 0;
  return { x: site.x, z: site.z, d, D: shownDepth(d), rf, R, reach: R * (1 + WOBBLE), seed, off: !!site.off,
    s3: Math.sin(seed), c3: Math.cos(seed), s5: Math.sin(seed * 2.3), c5: Math.cos(seed * 2.3) };
}

/** The deepest the cone of shape `sh` gets at a distance from its centre, in any direction (where the wobble
 *  reaches furthest). 0 beyond its reach. */
export function coneMax(sh, dist) {
  const r = dist / (1 + WOBBLE);
  if (r <= sh.rf) return sh.d;
  const w = sh.R - r;
  return w <= 0 ? 0 : wallDepth(w);
}

/** The depth the cone of shape `sh` wants at (x, z), or 0 outside it. */
export function coneAt(sh, x, z) {
  const dx = x - sh.x, dz = z - sh.z, r2 = dx * dx + dz * dz;
  if (r2 > sh.reach * sh.reach) return 0;
  const l = Math.sqrt(r2), r = l / wobble(sh, dx, dz, l);
  if (r <= sh.rf) return sh.d;
  const w = sh.R - r;
  return w <= 0 ? 0 : wallDepth(w);
}

// ---- The land ----------------------------------------------------------------------------------------------
/** The fence with the plots bought ({ e, w, n, s }: plots on each side; north is -z). */
export function fenceFor(land = {}) {
  const b = S.bounds, p = L.plot;
  return { x0: b.x0 - (land.w || 0) * p.w, x1: b.x1 + (land.e || 0) * p.e, z0: b.z0 - (land.n || 0) * p.n, z1: b.z1 + (land.s || 0) * p.s };
}
/** The most land there can be. */
export const MAX_FENCE = fenceFor(L.max);

// ---- The ground: a grid of real depths ---------------------------------------------------------------------
const BLOCK = 3;                  // 2^3 = 8 grid points (4 m) along a block
export class Ground {
  constructor() {
    const b = MAX_FENCE, m = G.margin, c = this.cell = G.cell;
    this.x0 = b.x0 - m; this.z0 = b.z0 - m;
    this.nx = Math.round((b.x1 - b.x0 + 2 * m) / c) + 1;
    this.nz = Math.round((b.z1 - b.z0 + 2 * m) / c) + 1;
    this.g = new Float32Array(this.nx * this.nz);
    this.ver = 0;                 // bumped whenever the ground changes
    this.dirty = [];              // the boxes that changed since the renderer last looked
    this.tonnes = c * c * G.density;     // tonnes in a metre of depth at one grid point
    this.blocks = { t: new Float64Array(0), i0: 0, j0: 0, n: 0, m: 0, q: 1 };   // what the last stamp dug, per block
    this.coarse = false; this.rough = new Map();   // digging roughly, for time away (below)
  }

  /** Real depth at grid point (i, j). */
  at(i, j) { return i < 0 || j < 0 || i >= this.nx || j >= this.nz ? 0 : this.g[j * this.nx + i]; }

  /** Real depth at (x, z), between the grid points. */
  depth(x, z) {
    const fx = (x - this.x0) / this.cell, fz = (z - this.z0) / this.cell;
    const i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j;
    return lerp(lerp(this.at(i, j), this.at(i + 1, j), u), lerp(this.at(i, j + 1), this.at(i + 1, j + 1), u), v);
  }

  /** The ground's height on screen at (x, z). */
  height(x, z) { return heightOf(this.depth(x, z)); }

  /** The grid points in a box: [i0, i1, j0, j1]. */
  range(x0, x1, z0, z1) {
    const c = this.cell;
    return [clamp(Math.floor((x0 - this.x0) / c), 0, this.nx - 1), clamp(Math.ceil((x1 - this.x0) / c), 0, this.nx - 1),
      clamp(Math.floor((z0 - this.z0) / c), 0, this.nz - 1), clamp(Math.ceil((z1 - this.z0) / c), 0, this.nz - 1)];
  }

  /** Tonnes it takes to dig the ground down to the cone `sh` (what's already deeper costs nothing). */
  cost(sh) {
    const s = this.strideFor(sh);
    this.settle(sh, s);
    return this.pass(sh, null, sh, null, s).cost;
  }

  /** Dig the ground down to the cone `sh`. Returns the tonnes that came out (0: it was that deep already). `next`
   *  and `wide`: bigger cones of the same site whose cost is wanted right after; they're priced in the same go
   *  over the ground (into `costs`: [next, wide]). `key`: whose cone it is (the site), needed to dig roughly. */
  stamp(sh, next = null, wide = null, costs = null, key = null) {
    const area = this.bigger(this.bigger(sh, next), wide), s = key ? this.strideFor(sh) : 1;
    this.settle(area, s);
    const p = this.pass(area, sh, next, wide, s);
    if (s > 1) this.rough.set(key, { sh, s });
    if (costs) { costs[0] = p.cost; costs[1] = p.wide; }
    if (p.dug > 0) {
      // A cone's box, once: the one of a site that dug before grows with it.
      const r = sh.reach + 1, had = this.dirty.find((d) => d.x === sh.x && d.z === sh.z);
      const b = had || { x: sh.x, z: sh.z };
      b.x0 = sh.x - r; b.x1 = sh.x + r; b.z0 = sh.z - r; b.z1 = sh.z + r;
      this.ver++;
      if (!had) this.dirty.push(b);
    }
    return p.dug;
  }
  bigger(a, b) { return b && b.reach > a.reach ? b : a; }

  // ---- Digging roughly, for time away ----
  // Twelve hours of a big mine is tens of thousands of steps, each over a pit of 100,000 points or more. While
  // `coarse` is on, a wide pit is dug and priced at every 2nd or 4th grid point only (the tonnes come out within a
  // fraction of a percent), and `rough` remembers which cones still have to be dug at every point: once each, by
  // finish(), whatever number of steps it took to get there. A small pit is always done at every point, and what
  // it overlaps is first dug properly there (settle).
  /** Every how many grid points the cone `sh` is dug and priced. */
  strideFor(sh) { return !this.coarse || sh.reach < 20 ? 1 : sh.reach < 45 ? 2 : 4; }
  /** Dig at every point the cones that were dug more roughly than every `s` points and overlap `area`. */
  settle(area, s) {
    for (const [k, r] of this.rough) {
      if (r.s <= s || Math.hypot(r.sh.x - area.x, r.sh.z - area.z) > r.sh.reach + area.reach) continue;
      this.pass(r.sh, r.sh, null);
      this.rough.delete(k);
    }
  }
  /** Back to every point: dig what was only dug roughly. */
  finish() {
    this.coarse = false;
    for (const r of this.rough.values()) this.pass(r.sh, r.sh, null);
    this.rough.clear();
  }

  /** Once over every grid point within reach of `area`: dig down to the cone `dig` (if any), and add up what the
   *  cones `next` and `wide` would then cost. All of them are cones of one site (the same centre and seed), so
   *  what's slow (how far out a point is, with the wobble) is worked out once. What was dug is also kept per block
   *  of BLOCK × BLOCK points (dugNear). `s`: only every s-th point of the grid, each counting for s × s. */
  pass(area, dig, next, wide = null, s = 1) {
    const g = this.g, nx = this.nx, c = this.cell, reach = area.reach, reach2 = reach * reach, X = area.x, Z = area.z;
    const [i0, i1, j0, j1] = this.range(X - reach, X + reach, Z - reach, Z + reach);
    const none = -1;                  // a cone that isn't asked for: never reaches anything
    const Rd = dig ? dig.R : none, fd = dig ? dig.rf : none, dd = dig ? dig.d : 0;
    const Rn = next ? next.R : none, fn = next ? next.rf : none, dn = next ? next.d : 0;
    const Rw = wide ? wide.R : none, fw = wide ? wide.rf : none, dw = wide ? wide.d : 0;
    const B = this.blocks, bi0 = i0 >> BLOCK, bj0 = j0 >> BLOCK, bn = (i1 >> BLOCK) - bi0 + 1, bm = (j1 >> BLOCK) - bj0 + 1;
    if (dig) {
      if (B.t.length < bn * bm) B.t = new Float64Array(bn * bm); else B.t.fill(0, 0, bn * bm);
      B.i0 = bi0; B.j0 = bj0; B.n = bn; B.m = bm;
    }
    const bt = B.t;
    let dug = 0, tn = 0, tw = 0;
    for (let j = Math.ceil(j0 / s) * s; j <= j1; j += s) {
      const dz = this.z0 + j * c - Z, half = reach2 - dz * dz;
      if (half < 0) continue;
      // The part of this row inside the circle.
      const w = Math.sqrt(half), a = Math.max(i0, Math.ceil((X - w - this.x0) / c)), b = Math.min(i1, Math.floor((X + w - this.x0) / c));
      const row = j * nx, br = ((j >> BLOCK) - bj0) * bn - bi0;
      for (let i = Math.ceil(a / s) * s; i <= b; i += s) {
        const dx = this.x0 + i * c - X, l = Math.sqrt(dx * dx + dz * dz), r = l / wobble(area, dx, dz, l), k = row + i;
        let y = g[k];
        if (r < Rd) {
          const want = r <= fd ? dd : wallDepth(Rd - r);
          if (want > y) { const t = want - y; dug += t; bt[br + (i >> BLOCK)] += t; g[k] = want; y = g[k]; }
        }
        if (r < Rn) { const want = r <= fn ? dn : wallDepth(Rn - r); if (want > y) tn += want - y; }
        if (r < Rw) { const want = r <= fw ? dw : wallDepth(Rw - r); if (want > y) tw += want - y; }
      }
    }
    const q = this.tonnes * s * s;
    if (dig) B.q = q;
    return { dug: dug * q, cost: tn * q, wide: tw * q };
  }

  /** At most how many tonnes the last stamp took out within reach of the cone `sh`. */
  dugNear(sh) {
    const B = this.blocks, s = this.cell * (1 << BLOCK), r2 = sh.reach * sh.reach;
    let t = 0;
    for (let j = 0; j < B.m; j++) {
      const z = this.z0 + (B.j0 + j) * s, dz = Math.max(z - sh.z, 0, sh.z - z - s);
      for (let i = 0; i < B.n; i++) {
        const v = B.t[j * B.n + i];
        if (!v) continue;
        const x = this.x0 + (B.i0 + i) * s, dx = Math.max(x - sh.x, 0, sh.x - x - s);
        if (dx * dx + dz * dz <= r2) t += v;
      }
    }
    return t * B.q;
  }

  /** The shallowest ground on a disc (where a new site's floor starts). */
  lowest(x, z, r) {
    const [i0, i1, j0, j1] = this.range(x - r, x + r, z - r, z + r), c = this.cell;
    let m = Infinity;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      if (Math.hypot(this.x0 + i * c - x, this.z0 + j * c - z) <= r) m = Math.min(m, this.g[j * this.nx + i]);
    }
    return m === Infinity ? 0 : m;
  }

  /** The depth of the ground in a box (a plant's footprint), if it's level there: everywhere within `tol` metres
   *  of the same depth (0 on the grass, or a pit's floor). -1 if it isn't (a slope, a wall, a rim). */
  levelIn(r, pad = 0, tol = 0.05) {
    const [i0, i1, j0, j1] = this.range(r.x0 - pad, r.x1 + pad, r.z0 - pad, r.z1 + pad), g = this.g;
    let lo = Infinity, hi = -Infinity;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const v = g[j * this.nx + i];
      if (v < lo) lo = v;
      if (v > hi) hi = v;
      if (hi - lo > tol) return -1;
    }
    return lo === Infinity ? 0 : lo;
  }

  /** The boxes that changed since the last call (for the renderer): one for each site that dug. */
  takeDirty() { const d = this.dirty; this.dirty = []; return d; }
}

// ---- Wash plants -------------------------------------------------------------------------------------------
// A plant's own layout, from its hopper at (0, 0): the lines run east (+x), more lines are added to the north
// (-z). Haulers come from the south: a truck stops at `turn`, backs up to `tip` and dumps on the stockpile at
// `pile`; a wheelbarrow tips at `byHand` (in the sluice box at first, on the stockpile later).
export const PLANT = { pile: [-4.7, 1.8], tip: [-3.1, 4.0], turn: [0.4, 6.7], byHand0: [0, 2.2], byHand: [-3.6, 2.9], line: 4.4 };

/** The plant's size at a level: lines, how much bigger the machines are, and its footprint (local). */
export function plantLayout(level, rec = 0) {
  if (level <= 0) return { lines: 0, big: 1, x0: -1.6, x1: 1.6, z0: -2.4, z1: 3.2 };
  const lines = level >= 5 ? 3 : level >= 4 ? 2 : 1, big = level >= 8 ? 1.35 : level >= 6 ? 1.2 : 1;
  const end = 4.6 + 3.6 * big + (level >= 3 ? 2.5 * big : 0) + 4.4 * big;
  return { lines, big, end, x0: -6.4, x1: Math.max(end + 0.4, 8.6), z0: -(lines - 1) * PLANT.line - 1.9, z1: rec >= 2 ? 6.4 : 6.0 };
}

/** A plant's footprint on the site: { x0, x1, z0, z1 }. */
export function plantRect(w, level, rec, at = [w.x, w.z]) {
  const L = plantLayout(level, rec);
  return { x0: at[0] + L.x0, x1: at[0] + L.x1, z0: at[1] + L.z0, z1: at[1] + L.z1 };
}
export const rectDist = (r, x, z) => Math.hypot(Math.max(r.x0 - x, 0, x - r.x1), Math.max(r.z0 - z, 0, z - r.z1));
export const local = (w, p) => [w.x + p[0], w.z + p[1]];

// ---- The office ---------------------------------------------------------------------------------------------
// The office comes with a toilet, the yard where free crews wait, and (once there are trucks) a fuel tank, a light
// tower and the workshop: one compound that moves as one. Its layout, from the office at (0, 0), is the one in
// CONFIG.site; `box` holds all of it. A hole stops at the office's own yard (officeR round the office).
export const OFFICE = {
  yard: [S.yard[0] - S.office[0], S.yard[1] - S.office[1]],
  workshop: [S.workshop[0] - S.office[0], S.workshop[1] - S.office[1]],
  fuel: [S.fuel[0] - S.office[0], S.fuel[1] - S.office[1]],
  light: [S.yard[0] - 6 - S.office[0], S.yard[1] - 3 - S.office[1]],
  box: { x0: -14, x1: 12, z0: -9, z1: 7.5 },
};
/** The compound's footprint with the office at `o` ([x, z]). */
export const officeRect = (o) => ({ x0: o[0] + OFFICE.box.x0, x1: o[0] + OFFICE.box.x1, z0: o[1] + OFFICE.box.z0, z1: o[1] + OFFICE.box.z1 });

// ---- What stops a hole ---------------------------------------------------------------------------------------
/** How far a hole centred at (x, z) can reach before it hits something, and what: the nearest plant (washer, with
 *  its index), the office (at `office`) or the fence. Plants on a pit's floor (`floors[i]` > 0) aren't counted
 *  here, nor the office when it's on one (`officeFloor` > 0): a hole stops at those only where it would dig under
 *  them (see Sim.blocker). */
export function limit(x, z, washers, level, rec, fence = S.bounds, floors = [], office = S.office, officeFloor = 0) {
  let best = { r: Infinity, by: "", i: -1 };
  washers.forEach((w, i) => {
    if (floors[i] > 0) return;
    const r = rectDist(plantRect(w, level, rec), x, z) - S.gap;
    if (r < best.r) best = { r, by: "washer", i };
  });
  const o = Math.hypot(x - office[0], z - office[1]) - S.officeR;
  if (!(officeFloor > 0) && o < best.r) best = { r: o, by: "office", i: -1 };
  const f = Math.min(x - fence.x0, fence.x1 - x, z - fence.z0, fence.z1 - z) - S.fenceGap;
  if (f < best.r) best = { r: f, by: "fence", i: -1 };
  return best;
}

// ---- Spots for the crew ----------------------------------------------------------------------------------------
/** Where the crew of a site works: spread over its floor (a sunflower pattern, so nobody stands in a ring), the
 *  machines toward the edge, facing the wall (the bucket wheel first, then the mining shovels, then the
 *  excavators), the workers between them. Returns { workers, excavators, big, wheel }: [[x, z, face]]. */
export function crewSpots(sh, nw, ne, nb = 0, nwh = 0) {
  const out = { workers: [], excavators: [], big: [], wheel: [] };
  const at = (r, a) => [sh.x + Math.cos(a) * r, sh.z + Math.sin(a) * r, Math.atan2(Math.cos(a), Math.sin(a))];
  const edge = Math.max(0.4, sh.rf - 1.1), n = ne + nb + nwh, ang = (j) => sh.seed + (j * Math.PI * 2) / Math.max(n, 1) + 0.6;
  // The big machines stand further in: their bodies are long, their booms reach the wall.
  const bigEdge = Math.max(0.4, sh.rf - 2.6), wheelEdge = Math.max(0.3, sh.rf - 3.2);
  for (let j = 0; j < ne; j++) out.excavators.push(at(edge, ang(j)));
  for (let j = 0; j < nb; j++) out.big.push(at(bigEdge, ang(ne + j)));
  for (let j = 0; j < nwh; j++) out.wheel.push(at(wheelEdge, ang(ne + nb + j)));
  const machines = [...out.excavators.map((p) => [p, 1.6]), ...out.big.map((p) => [p, 3]), ...out.wheel.map((p) => [p, 4])];
  // Workers on the rest of the floor, clear of the machines.
  const m = Math.max(nw, 2), R = Math.max(0.3, sh.rf - 0.45), golden = 2.39996;
  for (let k = 0; out.workers.length < nw && k < m * 4; k++) {
    const r = R * Math.sqrt((k + 0.5) / (m + 0.6)), a = sh.seed + k * golden;
    const p = at(Math.min(r, R), a);
    if (machines.some(([e, d]) => Math.hypot(e[0] - p[0], e[1] - p[1]) < d)) continue;
    // Face out, toward the nearest wall.
    out.workers.push(p);
  }
  while (out.workers.length < nw) out.workers.push(at(R * 0.5, sh.seed + out.workers.length * golden));
  return out;
}

/** Room on a site's floor: workers, excavators, mining shovels (`big`, any model that may go this deep) and the
 *  bucket wheel. A wider floor (widened) makes room for more machines. */
export function room(sh) {
  const E = CONFIG.excavator, B = CONFIG.big, extra = (from, per) => Math.max(0, Math.floor((sh.rf - from) / per));
  const exc = E.needsDepth.filter((m) => sh.d >= m).length;
  const big = sh.d >= B.models[0].needsDepth ? 1 + extra(B.wideFrom, B.wide) : 0;
  return {
    workers: Math.min(CONFIG.worker.perSite, Math.floor(1 + sh.rf * 1.3)),
    excavators: exc ? Math.min(E.perSite, exc + extra(E.wideFrom, E.wide)) : 0,
    big: Math.min(B.perSite, big),
    wheel: sh.d >= CONFIG.wheel.needsDepth ? 1 : 0,
  };
}

/** The spoil heap: on the rim, on the side toward `toward` (a plant), or the nearest free side. */
export function heapSpot(sh, toward, others = []) {
  const a0 = Math.atan2(toward[1] - sh.z, toward[0] - sh.x), r = sh.reach + 1.6;
  const inside = (o, p) => Math.hypot(p[0] - o.x, p[1] - o.z) < o.reach + 1.2;
  for (const da of [0, 0.5, -0.5, 1, -1, 1.5, -1.5, 2.1, -2.1, 2.7, -2.7, Math.PI]) {
    const p = [sh.x + Math.cos(a0 + da) * r, sh.z + Math.sin(a0 + da) * r];
    if (!others.some((o) => o.D > 0.05 && inside(o, p))) return p;
  }
  return [sh.x + Math.cos(a0) * r, sh.z + Math.sin(a0) * r];
}

// ---- Routes ------------------------------------------------------------------------------------------------
/** A path as a list of points, with its length. */
export function path(points) {
  const pts = points.filter((p, i) => i === 0 || dist(p, points[i - 1]) > 1e-3);
  let len = 0;
  for (let i = 1; i < pts.length; i++) len += dist(pts[i - 1], pts[i]);
  return { pts, len };
}

/** The point a distance s along a path (and the direction there). */
export function along(p, s) {
  const pts = p.pts;
  if (pts.length < 2) return { x: pts[0][0], z: pts[0][1], dx: 0, dz: 1 };
  s = clamp(s, 0, p.len);
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i], l = dist(a, b);
    if (s <= l || i === pts.length - 1) {
      const f = l > 0 ? clamp(s / l, 0, 1) : 1;
      return { x: lerp(a[0], b[0], f), z: lerp(a[1], b[1], f), dx: (b[0] - a[0]) / (l || 1), dz: (b[1] - a[1]) / (l || 1) };
    }
    s -= l;
  }
  const b = pts[pts.length - 1];
  return { x: b[0], z: b[1], dx: 0, dz: 1 };
}

/** Circles a hauler drives round: every hole (working or mothballed). */
export function obstacles(shapes) {
  return shapes.filter((h) => h.D > 0.2).map((h) => [h.x, h.z, h.reach + 1.1]);
}

/** A drive from a to b round the holes in the way: at each hole the line crosses, a detour past its side. */
export function route(a, b, circles, fence = S.bounds, depth = 0) {
  if (depth > 3) return [a, b];
  let hit = null, best = Infinity;
  const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz;
  if (l2 < 1e-6) return [a, b];
  for (const c of circles) {
    const t = clamp(((c[0] - a[0]) * dx + (c[1] - a[1]) * dz) / l2, 0, 1);
    if (t >= best) continue;
    const px = a[0] + dx * t, pz = a[1] + dz * t, ex = px - c[0], ez = pz - c[1];
    if (ex * ex + ez * ez >= c[2] * c[2]) continue;
    if (dist(a, c) < c[2] || dist(b, c) < c[2]) continue;      // starts or ends inside it
    best = t; hit = { c, px, pz, d: Math.sqrt(ex * ex + ez * ez) };
  }
  if (!hit) return [a, b];
  const { c, px, pz, d } = hit, l = Math.sqrt(l2);
  let nx = px - c[0], nz = pz - c[1];
  if (d < 1e-3) { nx = -dz / l; nz = dx / l; } else { nx /= d; nz /= d; }
  const r = c[2] + 0.6, B = fence;
  const p = [clamp(c[0] + nx * r, B.x0 + 1, B.x1 - 1), clamp(c[1] + nz * r, B.z0 + 1, B.z1 - 1)];
  const first = route(a, p, circles, fence, depth + 1), second = route(p, b, circles, fence, depth + 1);
  return [...first, ...second.slice(1)];
}
