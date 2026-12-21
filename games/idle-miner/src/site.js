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
/** The depth a wall has reached `w` metres in from the grass (the inverse of wallWidth). */
function wallDepth(w) {
  for (const l of LAY) {
    const span = (l.to - l.from) / l.slope;
    if (w <= span) return l.from + w * l.slope;
    w -= span;
  }
  return LAY[LAY.length - 1].from;
}

/** A site's floor radius for a depth, before any widening. */
export const floorFor = (d) => Math.min(F.rf[1], F.rf[0] + d * F.grow);

/** The rim isn't a perfect circle: it wobbles by up to this much. */
const WOBBLE = 0.08;
function wobble(seed, dx, dz) {
  const a = Math.atan2(dz, dx);
  return 1 + 0.05 * Math.sin(3 * a + seed) + 0.03 * Math.sin(5 * a + seed * 2.3);
}

/** How far the rim of shape `sh` reaches in direction `a` (radians, from +x toward +z). */
export const rimAt = (sh, a) => sh.R * wobble(sh.seed, Math.cos(a), Math.sin(a));

/** A site as it is now: centre, real floor depth d, shown depth D, floor radius rf and rim radius R. `reach` is the
 *  furthest its rim gets (with the wobble). */
export function holeShape(site, d = site.d || 0, rf = site.rf || F.rf[0]) {
  const R = rf + wallWidth(d);
  return { x: site.x, z: site.z, d, D: shownDepth(d), rf, R, reach: R * (1 + WOBBLE), seed: site.seed || 0, off: !!site.off };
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
  const r = Math.sqrt(r2) / wobble(sh.seed, dx, dz);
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
export class Ground {
  constructor() {
    const b = MAX_FENCE, m = G.margin, c = this.cell = G.cell;
    this.x0 = b.x0 - m; this.z0 = b.z0 - m;
    this.nx = Math.round((b.x1 - b.x0 + 2 * m) / c) + 1;
    this.nz = Math.round((b.z1 - b.z0 + 2 * m) / c) + 1;
    this.g = new Float32Array(this.nx * this.nz);
    this.ver = 0;                 // bumped whenever the ground changes
    this.dirty = null;            // the box that changed since the renderer last looked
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
    const [i0, i1, j0, j1] = this.range(sh.x - sh.reach, sh.x + sh.reach, sh.z - sh.reach, sh.z + sh.reach);
    const c = this.cell, g = this.g;
    let t = 0;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const want = coneAt(sh, this.x0 + i * c, this.z0 + j * c), k = j * this.nx + i;
      if (want > g[k]) t += want - g[k];
    }
    return t * c * c * G.density;
  }

  /** Dig the ground down to the cone `sh`. */
  stamp(sh) {
    const r = sh.reach, [i0, i1, j0, j1] = this.range(sh.x - r, sh.x + r, sh.z - r, sh.z + r);
    const c = this.cell, g = this.g;
    let changed = false;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const want = coneAt(sh, this.x0 + i * c, this.z0 + j * c), k = j * this.nx + i;
      if (want > g[k]) { g[k] = want; changed = true; }
    }
    if (changed) {
      this.ver++;
      const d = this.dirty, x0 = sh.x - r - 1, x1 = sh.x + r + 1, z0 = sh.z - r - 1, z1 = sh.z + r + 1;
      this.dirty = d ? { x0: Math.min(d.x0, x0), x1: Math.max(d.x1, x1), z0: Math.min(d.z0, z0), z1: Math.max(d.z1, z1) } : { x0, x1, z0, z1 };
    }
    return changed;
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

  /** The changed box since the last call (for the renderer), or null. */
  takeDirty() { const d = this.dirty; this.dirty = null; return d; }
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
    if (Math.hypot(a[0] - c[0], a[1] - c[1]) < c[2] || Math.hypot(b[0] - c[0], b[1] - c[1]) < c[2]) continue;
    const t = clamp(((c[0] - a[0]) * dx + (c[1] - a[1]) * dz) / l2, 0, 1);
    const px = a[0] + dx * t, pz = a[1] + dz * t, d = Math.hypot(px - c[0], pz - c[1]);
    if (d < c[2] && t < best) { best = t; hit = { c, px, pz, d }; }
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
