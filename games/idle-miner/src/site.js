// Idle Miner: the shape of the site, without a browser (docs/IDLE-MINER.md, "The site"). Everything here is a
// function of the game's state, so the simulation (what blocks what, routes) and the renderer (the ground's mesh)
// agree.
//
// A dig site is a round hole with benches: from the floor outward, a wall one bench high, a ledge, a wall … up to
// the rim. It deepens and widens as it is dug; the newest bench grows out of the floor, so the shape never jumps.
// Two holes that touch are joined by a link: a channel along the line between their centres that deepens and
// widens as the ridge between them is dug away, until the two are one pit (m = 1).
import { CONFIG } from "./config.js";

const S = CONFIG.site, H = CONFIG.hole;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => t * t * (3 - 2 * t);
export const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

/** Real depth (m) after so many tonnes dug, and back. */
export const depthOf = (t) => Math.pow(Math.max(0, t) / CONFIG.depth.per, CONFIG.depth.pow);
export const tonnesAt = (m) => CONFIG.depth.per * Math.pow(m, 1 / CONFIG.depth.pow);

/** How deep a hole looks (metres on screen) at a real depth. */
export const shownDepth = (depth) => H.maxShown * (1 - Math.exp(-Math.sqrt(Math.max(0, depth)) / 6));

/** The rim isn't a perfect circle: it wobbles by up to this much. */
const WOBBLE = 0.08;
const wobble = (sh, x, z) => {
  const a = Math.atan2(z - sh.z, x - sh.x);
  return 1 + 0.05 * Math.sin(3 * a + sh.seed) + 0.03 * Math.sin(5 * a + sh.seed * 2.3);
};

/** A hole as it is now: centre, real depth d, shown depth D, floor radius rf and rim radius R. `reach` is the
 *  furthest its rim gets (with the wobble). */
export function holeShape(site) {
  const d = depthOf(site.t), D = shownDepth(d), g = clamp(D / 3, 0, 1);
  const rf = lerp(H.floor[0], H.floor[1], g), R = rf + D * H.step / H.bench;
  return { x: site.x, z: site.z, d, D, rf, R, reach: R * (1 + WOBBLE), seed: site.seed || 0 };
}

/** The radius a hole would have at a real depth (for "how deep can it get before it hits that?"). */
export function radiusAt(d) {
  const D = shownDepth(d), g = clamp(D / 3, 0, 1);
  return (lerp(H.floor[0], H.floor[1], g) + D * H.step / H.bench) * (1 + WOBBLE);
}

/** Benches: the height at a distance e inside the rim of a hole D deep (0 on the rim, -D on the floor). */
function terrace(e, D) {
  if (e <= 0 || D <= 0) return 0;
  const j = Math.floor(e / H.step), v = e - j * H.step;
  return -Math.min(D, H.bench * (j + smooth(Math.min(1, v / H.wall))));
}

/** How far inside a hole's rim a point is (negative outside). */
export function rimDist(sh, x, z) { return sh.R - Math.hypot(x - sh.x, z - sh.z) / wobble(sh, x, z); }

/** A link's channel at a point: t along the line from a to b, and the distance from it. */
function onLine(a, b, x, z) {
  const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1;
  const t = clamp(((x - a.x) * dx + (z - a.z) * dz) / l2, 0, 1);
  return { t, d: Math.hypot(x - a.x - dx * t, z - a.z - dz * t) };
}
/** How wide a link's channel is at t (its radius), at merge m. */
const channelR = (a, b, t, m) => lerp(a.R, b.R, t) * Math.pow(m, 0.75);

/** The world for heights: { holes: [shape], links: [{ a, b, m }] } with a and b indexes into holes. */
export function world(sites, links = []) {
  const holes = sites.map(holeShape);
  return { holes, links: links.filter((l) => l.m > 0.001).map((l) => ({ a: l.a, b: l.b, m: Math.min(1, l.m) })) };
}

/** The ground at (x, z): its height h, and the real depth `d` of the rock there (for its colour), or d = -1 on
 *  untouched ground. `own` is the hole it belongs to (or -1). */
export function probe(w, x, z) {
  let h = 0, d = -1, own = -1;
  for (let i = 0; i < w.holes.length; i++) {
    const sh = w.holes[i], dx = x - sh.x, dz = z - sh.z;
    if (dx * dx + dz * dz > sh.reach * sh.reach) continue;
    const e = rimDist(sh, x, z);
    if (e <= 0) continue;
    const y = terrace(e, sh.D);
    if (y < h || own < 0) { if (y < h) h = y; d = sh.D > 0 ? sh.d * clamp(-y / sh.D, 0, 1) : 0; own = i; }
  }
  for (const l of w.links) {
    const a = w.holes[l.a], b = w.holes[l.b], { t, d: off } = onLine(a, b, x, z);
    const r = channelR(a, b, t, l.m);
    if (off >= r) continue;
    const D = lerp(a.D, b.D, t), y = terrace(r - off, D);
    if (y < h) { h = y; d = lerp(a.d, b.d, t) * clamp(-y / Math.max(1e-6, D), 0, 1); own = t < 0.5 ? l.a : l.b; }
  }
  return { h, d, own };
}
export const heightAt = (w, x, z) => probe(w, x, z).h;

// ---- Wash plants -------------------------------------------------------------------------------------------
// A plant's own layout, from its hopper at (0, 0): the lines run east (+x), more lines are added to the north
// (-z). Haulers come from the south: a truck stops at `turn`, backs up to `tip` and dumps on the stockpile at
// `pile`; a wheelbarrow tips at `byHand` (in the sluice box at first, on the stockpile later).
export const PLANT = { pile: [-4.7, 1.8], tip: [-3.1, 4.0], turn: [0.4, 6.7], byHand0: [0, 2.2], byHand: [-3.6, 2.9], line: 4.4 };

/** The plant's size at a level: lines, how much bigger the machines are, and its footprint (local). */
export function plantLayout(level, rec = 0) {
  if (level <= 0) return { lines: 0, big: 1, x0: -1.6, x1: 1.6, z0: -2.4, z1: 3.2 };
  const lines = level >= 5 ? 3 : level >= 4 ? 2 : 1, big = level >= 6 ? 1.2 : 1;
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

// ---- What stops a hole ---------------------------------------------------------------------------------------
/** How far a hole centred at (x, z) can reach before it hits something, and what: the nearest plant (washer, with
 *  its index), the office or the fence. */
export function limit(x, z, washers, level, rec) {
  let best = { r: Infinity, by: "", i: -1 };
  washers.forEach((w, i) => {
    const r = rectDist(plantRect(w, level, rec), x, z) - S.gap;
    if (r < best.r) best = { r, by: "washer", i };
  });
  const o = Math.hypot(x - S.office[0], z - S.office[1]) - S.officeR;
  if (o < best.r) best = { r: o, by: "office", i: -1 };
  const b = S.bounds, f = Math.min(x - b.x0, b.x1 - x, z - b.z0, b.z1 - z) - S.fenceGap;
  if (f < best.r) best = { r: f, by: "fence", i: -1 };
  return best;
}

/** How wide a link's channel reaches toward a point: does growing it to merge m run into that point (radius r)? */
export function linkHits(a, b, m, x, z, r) {
  const { t, d } = onLine(a, b, x, z);
  return d - r < channelR(a, b, t, m) * (1 + WOBBLE);
}

// ---- Spots for the crew ----------------------------------------------------------------------------------------
/** Where the crew of a hole works: excavators and workers spread round the floor, facing the wall.
 *  Returns { workers: [[x, z, face]], excavators: [[x, z, face]] }. */
export function crewSpots(sh, nw, ne) {
  const out = { workers: [], excavators: [] }, slots = nw + 3 * ne;
  if (!slots) return out;
  const step = (Math.PI * 2) / Math.max(slots, 3), a0 = sh.seed, taken = new Array(slots).fill(false);
  const at = (k, r) => { const a = a0 + k * step; return [sh.x + Math.cos(a) * r, sh.z + Math.sin(a) * r, Math.atan2(Math.cos(a), Math.sin(a))]; };
  // An excavator takes the room of three workers, and they spread evenly round the floor; workers fill the rest.
  for (let j = 0; j < ne; j++) {
    const c = Math.floor((j * slots) / ne);
    taken[c] = taken[c + 1] = taken[c + 2] = true;
    out.excavators.push(at(c + 1.5, Math.max(0.4, sh.rf - 1.0)));
  }
  for (let k = 0; k < slots && out.workers.length < nw; k++) if (!taken[k]) out.workers.push(at(k + 0.5, Math.max(0.3, sh.rf - 0.45)));
  return out;
}

/** Room for workers and excavators in a hole. */
export function room(sh) {
  const E = CONFIG.excavator.needsDepth;
  return {
    workers: Math.min(CONFIG.worker.perSite, 2 + Math.floor(sh.D * 1.5)),
    excavators: E.filter((m) => sh.d >= m).length,
  };
}

/** The spoil heap: on the rim, on the side toward `toward` (a plant), or the nearest free side. */
export function heapSpot(sh, toward, others = []) {
  const a0 = Math.atan2(toward[1] - sh.z, toward[0] - sh.x), r = sh.reach + 1.6;
  for (const da of [0, 0.5, -0.5, 1, -1, 1.5, -1.5, 2.1, -2.1, 2.7, -2.7, Math.PI]) {
    const p = [sh.x + Math.cos(a0 + da) * r, sh.z + Math.sin(a0 + da) * r];
    if (!others.some((o) => rimDist(o, p[0], p[1]) > -1.2)) return p;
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

/** Circles a hauler drives round: every hole, and a merging link as a few circles along its channel. */
export function obstacles(w) {
  const out = w.holes.filter((h) => h.D > 0.2).map((h) => [h.x, h.z, h.reach + 1.1]);
  for (const l of w.links) {
    const a = w.holes[l.a], b = w.holes[l.b];
    for (const t of [0.25, 0.5, 0.75]) out.push([lerp(a.x, b.x, t), lerp(a.z, b.z, t), channelR(a, b, t, l.m) * (1 + WOBBLE) + 1.1]);
  }
  return out;
}

/** A drive from a to b round the holes in the way: at each hole the line crosses, a detour past its side. */
export function route(a, b, circles, depth = 0) {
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
  const r = c[2] + 0.6, B = S.bounds;
  const p = [clamp(c[0] + nx * r, B.x0 + 1, B.x1 - 1), clamp(c[1] + nz * r, B.z0 + 1, B.z1 - 1)];
  const first = route(a, p, circles, depth + 1), second = route(p, b, circles, depth + 1);
  return [...first, ...second.slice(1)];
}
