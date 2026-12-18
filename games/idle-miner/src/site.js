// Idle Miner: the shape of the site, without a browser (docs/IDLE-MINER.md, "The site"). Everything here is a
// function of the real depth, so the simulation (walking, paths) and the renderer (the ground's mesh) agree.
//
// The pit is a rounded rectangle with benches: from the floor outward, a wall one bench high, a ledge, a wall …
// up to the rim. It deepens and widens as it is dug; the newest bench grows out of the floor, so the shape never
// jumps. A straight ramp runs down the north wall from the north-east rim to the floor's north-west corner.
import { CONFIG } from "./config.js";

const S = CONFIG.site, B = S.bench;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => t * t * (3 - 2 * t);
export const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

/** How deep the pit looks (metres on screen) at a real depth. */
export const shownDepth = (depth) => S.maxShown * (1 - Math.exp(-Math.sqrt(Math.max(0, depth)) / 6));

/** The pit at a real depth: shown depth D, floor and rim half sizes, corner radius, the ramp (A on top, B on the floor). */
export function pitShape(depth) {
  const D = shownDepth(depth), g = clamp(D / 3, 0, 1);
  const fx = lerp(S.floor.x[0], S.floor.x[1], g), fz = lerp(S.floor.z[0], S.floor.z[1], g);
  const wide = D * B.step / B.h, ox = fx + wide, oz = fz + wide;
  const r = Math.min(fx, fz) * 0.7;
  const A = [ox * 0.72 + 0.6, -(oz + 0.9)], Bp = [-fx + 1.3, -fz + 1.05];
  return { depth, D, fx, fz, ox, oz, r, wide, A, B: Bp, rampLen: dist(A, Bp) };
}

/** Distance from the floor's rounded rectangle (negative inside). */
function floorDist(sh, x, z) {
  const qx = Math.abs(x) - (sh.fx - sh.r), qz = Math.abs(z) - (sh.fz - sh.r);
  const ax = Math.max(qx, 0), az = Math.max(qz, 0);
  return Math.hypot(ax, az) + Math.min(Math.max(qx, qz), 0) - sh.r;
}

/** How far inside the rim a point is (negative outside). */
export const rimDist = (sh, x, z) => sh.wide - floorDist(sh, x, z);

/** The pit's own height at a point: 0 on the grass, -D on the floor, terraces between. */
function pitHeight(sh, x, z) {
  const e = rimDist(sh, x, z);
  if (e <= 0 || sh.D <= 0) return 0;
  const j = Math.floor(e / B.step), v = e - j * B.step;
  return -Math.min(sh.D, B.h * (j + smooth(Math.min(1, v / B.wall))));
}

/** Where a point is along the ramp: t (0 at the top, 1 at the bottom) and its distance from the centre line. */
export function onRamp(sh, x, z) {
  const ax = sh.A[0], az = sh.A[1], dx = sh.B[0] - ax, dz = sh.B[1] - az, l2 = dx * dx + dz * dz || 1;
  const t = clamp(((x - ax) * dx + (z - az) * dz) / l2, 0, 1);
  return { t, d: Math.hypot(x - ax - dx * t, z - az - dz * t) };
}

/** The ground's height at (x, z): the pit with the ramp cut into it (and built up where it crosses deeper ground). */
export function height(sh, x, z) {
  const h = pitHeight(sh, x, z);
  if (sh.D <= 0) return h;
  const { t, d } = onRamp(sh, x, z), w = CONFIG.site.ramp.w / 2, m = CONFIG.site.ramp.margin;
  if (d >= w + m) return h;
  const rh = -sh.D * t;
  if (d <= w) return rh;
  return lerp(rh, h, smooth((d - w) / m));
}

/** Is (x, z) on the pit floor (where you can dig)? Before there's a pit, the floor is the staked-out patch. */
export function onFloor(sh, x, z) { return Math.abs(x) < sh.fx - 0.2 && Math.abs(z) < sh.fz - 0.2; }

// ---- Spots on the floor ----------------------------------------------------------------------------------------
/** Where miner i digs: along the walls of the floor (not in the corners, not at the ramp's foot), facing the wall.
 *  Returns [x, z, facing]. */
export function minerSpot(sh, i) {
  const ix = sh.fx - 0.5, iz = sh.fz - 0.45;
  // The usable stretches: the south wall, the east wall and the south part of the west wall (the ramp comes down
  // the north wall).
  const runs = [
    { a: [-ix + 1.6, iz], b: [ix - 1.6, iz], face: 0 },
    { a: [ix, iz - 1.4], b: [ix, -iz + 1.4], face: Math.PI / 2 },
    { a: [-ix, iz - 1.3], b: [-ix, 0.2], face: -Math.PI / 2 },
  ];
  const lens = runs.map((r) => Math.max(0.01, dist(r.a, r.b))), total = lens.reduce((a, b) => a + b, 0);
  // Evenly spread for a full crew, and the first few far apart too.
  const order = [0, 3, 1, 4, 2, 5], n = CONFIG.worker.max, k = i < n ? order[i % order.length] % n : i;
  let u = (((k + 0.5) / n) % 1) * total;
  for (let k = 0; k < runs.length; k++) {
    if (u <= lens[k] || k === runs.length - 1) {
      const f = clamp(u / lens[k], 0, 1), r = runs[k];
      return [lerp(r.a[0], r.b[0], f), lerp(r.a[1], r.b[1], f), r.face];
    }
    u -= lens[k];
  }
  return [0, iz, 0];
}

/** Excavator i's corner: south-west, south-east, north-east. [x, z, facing] (facing the corner it digs). */
export function excavatorSpot(sh, i) {
  const c = [[-1, 1], [1, 1], [1, -1]][i % 3], x = c[0] * (sh.fx - 1.05), z = c[1] * (sh.fz - 0.95);
  return [x, z, Math.atan2(c[0], c[1])];
}

/** The muck pile in the middle of the floor, and the spot a miner tips at (on the pile's edge, toward them). */
export const muckAt = () => [0, -0.15];
export function tipSpot(sh, from) {
  const m = muckAt(), d = dist(from, m) || 1, r = 0.9;
  return [m[0] + (from[0] - m[0]) / d * r, m[1] + (from[1] - m[1]) / d * r];
}

/** The loop trucks drive on the floor: an ellipse round the muck pile; they stop on its south side to load. */
function loopPoint(sh, a) {
  const rx = Math.max(0.6, sh.fx - 1.45), rz = Math.max(0.5, sh.fz - 1.25), m = muckAt();
  return [m[0] + rx * Math.cos(a), m[1] + rz * Math.sin(a)];
}
export const loadSpot = (sh) => loopPoint(sh, Math.PI / 2);

// ---- Paths ---------------------------------------------------------------------------------------------------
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

/** Is a straight walk on the surface clear of the pit? */
function clear(sh, a, b) {
  const n = Math.ceil(dist(a, b) / 0.5);
  for (let i = 0; i <= n; i++) {
    const x = lerp(a[0], b[0], i / n), z = lerp(a[1], b[1], i / n);
    if (rimDist(sh, x, z) > -0.9 && onRamp(sh, x, z).d > CONFIG.site.ramp.w / 2) return false;
  }
  return true;
}

/** A walk on the surface from a to b, round the pit if it's in the way (via the corners of its bounding box). */
export function surfacePath(sh, a, b) {
  if (sh.D <= 0.05 || clear(sh, a, b)) return [a, b];
  const m = 2.4, nodes = [[sh.ox + m, sh.oz + m], [sh.ox + m, -sh.oz - m], [-sh.ox - m, -sh.oz - m], [-sh.ox - m, sh.oz + m]];
  const all = [a, b, ...nodes], n = all.length, best = Array(n).fill(Infinity), prev = Array(n).fill(-1), done = Array(n).fill(false);
  best[0] = 0;
  for (;;) {
    let u = -1;
    for (let i = 0; i < n; i++) if (!done[i] && best[i] < Infinity && (u < 0 || best[i] < best[u])) u = i;
    if (u < 0 || u === 1) break;
    done[u] = true;
    for (let v = 0; v < n; v++) {
      if (done[v] || v === u || !clear(sh, all[u], all[v])) continue;
      const d = best[u] + dist(all[u], all[v]);
      if (d < best[v]) { best[v] = d; prev[v] = u; }
    }
  }
  if (prev[1] < 0) return [a, b];
  const out = [];
  for (let i = 1; i >= 0; i = prev[i]) out.unshift(all[i]);
  return out;
}

/** On foot from the floor (or the surface) to anywhere: down or up the ramp as needed. */
export function walkPath(sh, from, to, fromPit, toPit) {
  const top = [sh.A[0] + 0.4, sh.A[1] - 0.5];
  if (fromPit && toPit) return path([from, to]);
  if (fromPit) return path([from, sh.B, sh.A, ...surfacePath(sh, top, to).slice(1)]);
  if (toPit) return path([...surfacePath(sh, from, top), sh.A, sh.B, to]);
  return path(surfacePath(sh, from, to));
}

/** Offset a path to the right of its direction (so trucks keep to their lane). */
function lane(points, off) {
  return points.map((p, i) => {
    const a = points[Math.max(0, i - 1)], b = points[Math.min(points.length - 1, i + 1)];
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
    return [p[0] - dz / l * off, p[1] + dx / l * off];
  });
}

/** The haul road from the top of the ramp to the pad (and the same back, in the other lane). */
function haulRoad(sh) {
  const A = sh.A, j = S.roadJoin;
  return [A, [A[0] + 1.2, A[1] - 0.8], [lerp(A[0], j[0], 0.6), Math.min(A[1] - 1.2, j[1] + 0.3)], j];
}
export const roadPoints = haulRoad;

/** A truck's legs. down: from the pad's exit to the loading spot; up: from there to the turn at the pad;
 *  back: reversing from the turn to the tip (a straight line); out: from the tip back to the road. */
export function truckPaths(sh) {
  const road = haulRoad(sh), N = 12, loop = [];
  // Round the floor loop: from its north-west point the long way round to the south (to load) …
  const a0 = -0.75 * Math.PI + 2 * Math.PI, a1 = 0.5 * Math.PI;
  for (let i = 0; i <= N; i++) loop.push(loopPoint(sh, lerp(a0, a1, i / N)));
  // … and on round the east and north back to the ramp's foot.
  const back = [];
  for (let i = 0; i <= N; i++) back.push(loopPoint(sh, lerp(a1, -0.75 * Math.PI, i / N)));
  const ramp = [sh.A, sh.B];
  const roadIn = lane([...road].reverse(), 0.8), roadOut = lane(road, 0.8);
  return {
    down: path([...roadIn, ...lane(ramp, 0.5), ...loop]),
    up: path([...back, ...lane([...ramp].reverse(), 0.5), ...roadOut, [S.roadJoin[0] + 3.5, S.roadJoin[1] + 0.6], S.turn]),
    back: path([S.turn, S.tip]),
    out: path([S.tip, S.turn, [S.turn[0] + 1.5, S.turn[1] + 2.5], [S.roadJoin[0] + 2, S.roadJoin[1] + 1.4], roadIn[0]]),
    rampLen: sh.rampLen,
  };
}

/** How much of a path's length runs on the ramp (slower going) — roughly the ramp's own length. */
export const rampShare = (sh) => sh.rampLen;
