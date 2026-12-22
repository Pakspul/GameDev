// From a broken vessel to triangles (three.js r186): a geometry per shard, the foot, the ghost of the whole pot,
// and a vein of gold per crack. All in the pot's own space, so a shard in its place has no transform at all.
import * as THREE from "../../../shared/vendor/three-r186/three.module.js";
import { FOOT, LIP } from "./fracture.js";
import { norm, sub, cross } from "./vessel.js";
import { hash32 } from "./rng.js";

const TAU = Math.PI * 2;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// The sheet of paintSheet(): the front is the upper two thirds, the back the lower third.
const F0 = 1 / 3 + 0.004, F1 = 0.996, B0 = 0.01, B1 = 1 / 3 - 0.01;
function uvFront(V, u, q, p) { return V.dish ? [0.5 + p[0] / V.radius / 2.04, F0 + (F1 - F0) * (0.5 - p[2] / V.radius / 2.04)] : [u / TAU, F0 + (F1 - F0) * (q / V.Q)]; }
function uvBack(V, u, q) { return [u / TAU, B0 + (B1 - B0) * (q / V.Q)]; }

class Mesh {
  constructor() { this.p = []; this.n = []; this.uv = []; this.c = []; this.glaze = []; this.clay = []; }
  add(p, n, uv, shade = 1) { this.p.push(...p); this.n.push(...n); this.uv.push(...uv); this.c.push(shade, shade, shade); return this.p.length / 3 - 1; }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute("color", new THREE.Float32BufferAttribute(this.c, 3));
    g.setIndex(this.glaze.concat(this.clay));
    g.addGroup(0, this.glaze.length, 0);
    g.addGroup(this.glaze.length, this.clay.length, 1);
    g.computeBoundingSphere();
    return g;
  }
}
/** Light that finds its way inside: a bowl's floor is a little darker than its rim, a bottle's a lot. */
function insideShade(V, q) {
  if (V.dish) return 0.82;
  const mouth = V.rAt(V.Q) / V.radius, f = V.yAt(q) / V.height;
  return 0.3 + 0.55 * mouth * smooth(-0.3, 1, f) + 0.15 * smooth(0.7, 1, f);
}
/** The rounded lip: points across the wall from the front to the back. */
function lipArc(V, u, k) {
  const f = V.at(u, V.Q), b = V.back(f), r = V.t / 2, m = [0, 1, 2].map((i) => (f.p[i] + b[i]) / 2);
  const up = V.dish ? norm(cross(f.eu, f.n)).map((x) => -x) : f.eq; // out over the edge
  const a = (k / 5) * Math.PI, c = Math.cos(a), s = Math.sin(a), n = [0, 1, 2].map((i) => f.n[i] * c + up[i] * s);
  return { p: [0, 1, 2].map((i) => m[i] + n[i] * r), n: norm(n) };
}

/** A shard. */
export function shardGeometry(V, F, i) {
  const cell = F.cells[i], M = new Mesh(), B = cell.ring, m = B.length, K = 6, flip = V.dish;
  const tri = (list, a, b, c, rev) => (rev ? list.push(a, c, b) : list.push(a, b, c));
  const front = [], back = [];
  for (let k = 0; k <= K; k++) for (let j = 0; j < (k ? m : 1); j++) {
    const t = Math.sqrt(k / K) * (k === K ? 1 : 0.985);
    const [u, q] = F.warp(cell.mid[0] + (B[j][0] - cell.mid[0]) * t, cell.mid[1] + (B[j][1] - cell.mid[1]) * t);
    const f = V.at(u, q);
    front.push(M.add(f.p, f.n, uvFront(V, u, q, f.p)));
    back.push(M.add(V.back(f), f.n.map((x) => -x), uvBack(V, u, q), insideShade(V, q)));
  }
  const at = (k, j) => (k ? 1 + (k - 1) * m + (j % m) : 0);
  for (let k = 1; k <= K; k++) for (let j = 0; j < m; j++) {
    const a = at(k - 1, j), b = at(k, j), c = at(k, j + 1), d = at(k - 1, j + 1);
    tri(M.glaze, front[a], front[b], front[c], flip); tri(M.glaze, back[a], back[b], back[c], !flip);
    if (k > 1) { tri(M.glaze, front[a], front[c], front[d], flip); tri(M.glaze, back[a], back[c], back[d], !flip); }
  }
  // The broken edges (bare clay), and the lip where the shard has some of it.
  let along = 0;
  for (let j = 0; j < m; j++) {
    const a = F.warp(...B[j]), b = F.warp(...B[(j + 1) % m]), A = V.at(...a), Z = V.at(...b);
    if (cell.walls[j] === LIP) { lipStrip(V, M, a[0], b[0]); continue; }
    const e = sub(Z.p, A.p), n = norm(flip ? cross(A.n, e).map((x) => x) : cross(e, A.n)), l = Math.hypot(...e);
    const pb = V.back(A), qb = V.back(Z), s = 2.2;
    const v = [M.add(A.p, n, [along * s, 0]), M.add(Z.p, n, [(along + l) * s, 0]), M.add(qb, n, [(along + l) * s, V.t * s], 0.86), M.add(pb, n, [along * s, V.t * s], 0.86)];
    along += l;
    tri(M.clay, v[0], v[3], v[1], flip); tri(M.clay, v[3], v[2], v[1], flip);
  }
  return M.build();
}
function lipStrip(V, M, u0, u1) {
  const A = [], Z = [];
  for (let k = 0; k <= 5; k++) {
    const front = k < 3, a = lipArc(V, u0, k), b = lipArc(V, u1, k), q = V.Q * (front ? 1 : 0.995);
    const uv = (u, p) => (front ? uvFront(V, u, q, V.dish ? V.point(u, q) : p) : uvBack(V, u, q));
    A.push(M.add(a.p, a.n, uv(u0, a.p))); Z.push(M.add(b.p, b.n, uv(u1, b.p)));
  }
  for (let k = 0; k < 5; k++) {
    if (k === 2) { // a join between the painted side and the back: give the back's side its own uv
      const a = lipArc(V, u0, 2), b = lipArc(V, u1, 2), i = M.add(a.p, a.n, uvBack(V, u0, V.Q * 0.995)), j = M.add(b.p, b.n, uvBack(V, u1, V.Q * 0.995));
      quad(M.glaze, i, A[3], Z[3], j); continue;
    }
    quad(M.glaze, A[k], A[k + 1], Z[k + 1], Z[k]);
  }
}
function quad(list, a, b, c, d) { list.push(a, b, c, a, c, d); }

/** The foot: the part that never broke off. */
export function footGeometry(V, F) {
  const M = new Mesh(), R = F.footRing.map((p) => F.warp(...p)), m = R.length, K = 5, flip = V.dish, front = [], back = [];
  const tri = (list, a, b, c, rev) => (rev ? list.push(a, c, b) : list.push(a, b, c));
  R.push([R[0][0] + TAU, R[0][1]]);
  for (let k = 0; k <= K; k++) for (let j = 0; j <= m; j++) {
    const [u, q1] = R[j], q = (q1 * k) / K, f = V.at(u, q);
    front.push(M.add(f.p, f.n, uvFront(V, u, q, f.p)));
    back.push(M.add(V.back(f), f.n.map((x) => -x), uvBack(V, u, q), insideShade(V, q)));
  }
  const at = (k, j) => k * (m + 1) + j;
  for (let k = 0; k < K; k++) for (let j = 0; j < m; j++) {
    const a = at(k, j), b = at(k, j + 1), c = at(k + 1, j + 1), d = at(k + 1, j);
    for (const [s, f] of [[front, flip], [back, !flip]]) { tri(M.glaze, s[a], s[b], s[c], f); tri(M.glaze, s[a], s[c], s[d], f); }
  }
  for (let j = 0; j < m; j++) { // its broken upper edge
    const A = V.at(...R[j]), Z = V.at(...R[j + 1]), e = sub(Z.p, A.p), n = norm(flip ? cross(e, A.n) : cross(A.n, e)), pb = V.back(A), qb = V.back(Z), u = j * 0.05;
    const v = [M.add(A.p, n, [u, 0]), M.add(Z.p, n, [u + 0.05, 0]), M.add(qb, n, [u + 0.05, V.t * 2], 0.86), M.add(pb, n, [u, V.t * 2], 0.86)];
    tri(M.clay, v[0], v[1], v[3], flip); tri(M.clay, v[3], v[1], v[2], flip);
  }
  // Close the middle: rings of [radius, height, normal y, on the painted sheet?]
  const S = 48, rf = V.rAt(0), y0 = V.yAt(0);
  const lathe = (prof, list, uvf, rev, shade) => {
    const rows = prof.map(([r, y, nr, ny]) => { const row = []; for (let j = 0; j <= S; j++) { const u = (j / S) * TAU, p = [r * Math.sin(u), y, r * Math.cos(u)]; row.push(M.add(p, norm([nr * Math.sin(u), ny, nr * Math.cos(u)]), uvf(u, p), shade)); } return row; });
    for (let k = 0; k < rows.length - 1; k++) for (let j = 0; j < S; j++) { tri(list, rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rev); tri(list, rows[k][j], rows[k + 1][j + 1], rows[k + 1][j], rev); }
  };
  if (V.dish) {
    lathe([[rf, y0, 0, 1], [0.0001, y0, 0, 1]], M.glaze, (u, p) => uvFront(V, u, 0, p), false, 1);
    const yb = y0 - V.t, r1 = V.radius * 0.52; // the foot ring a plate stands on
    lathe([[rf + 0.02, yb, 0, -1], [0.0001, yb, 0, -1]], M.glaze, (u) => uvBack(V, u, 0.1), true, 0.7);
    lathe([[r1 * 1.05, V.yAt(V.q0) - V.t * 0.8, 1, -0.2], [r1, 0.005, 1, -0.3], [r1 * 0.96, 0, 0, -1], [r1 * 0.9, 0.006, -1, -0.3], [r1 * 0.88, yb + 0.01, -1, 0]], M.clay, (u, p) => [u * 2, p[1]], true, 0.8);
  } else {
    const b = V.back(V.at(0, 0)), ri = Math.hypot(b[0], b[2]);
    lathe([[ri, b[1], 0, 1], [0.0001, b[1] - 0.004, 0, 1]], M.glaze, (u) => uvBack(V, u, 0.02), false, insideShade(V, 0));
    lathe([[rf, y0, 0.4, -1], [rf * 0.86, y0, -0.2, -1], [rf * 0.8, y0 + 0.035, -0.6, -1], [0.0001, y0 + 0.045, 0, -1]], M.clay, (u, p) => [p[0] * 2, p[2] * 2], true, 0.9);
  }
  return M.build();
}

/** The whole pot as it was, one thin sheet in the middle of the wall: for the ghost and for finding (u, q) under
 *  a finger. uv holds u and q themselves. */
export function ghostGeometry(V) {
  const g = new THREE.BufferGeometry(), P = [], N = [], T = [], I = [], S = 72, K = 40;
  for (let k = 0; k <= K; k++) for (let j = 0; j <= S; j++) { const u = (j / S) * TAU, q = (k / K) * V.Q, f = V.at(u, q), b = V.back(f); P.push(...f.p.map((x, i) => (x + b[i]) / 2)); N.push(...f.n); T.push(u, q); }
  for (let k = 0; k < K; k++) for (let j = 0; j < S; j++) { const a = k * (S + 1) + j, b = a + 1, c = a + S + 2, d = a + S + 1; if (V.dish) I.push(a, c, b, a, d, c); else I.push(a, b, c, a, c, d); }
  g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I);
  return g;
}

/** A shard's outline as line segments just off the painted side, for the guide lines and the hint. */
export function outline(V, F, i, lift = 0.012) {
  const P = [], c = F.cells[i], m = c.ring.length;
  for (let j = 0; j < m; j++) for (const p of [c.ring[j], c.ring[(j + 1) % m]]) { const f = V.at(...F.warp(...p)); P.push(...f.p.map((x, a) => x + f.n[a] * lift)); }
  return new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
}

/** The gold in one crack: a raised, uneven bead along both sides of the wall (and over the lip, where the crack
 *  runs out there), with round ends. The triangles run in the order the gold flows; `rev` starts at the far end. */
export function seamGeometry(V, F, e, rev) {
  const edge = F.edges[e];
  let pts = edge.pts;
  // One line of { p, n } for the front, one for the back; joined over the lip if there is one.
  const side = (list, back) => list.map(([u, q]) => { const f = V.at(u, q); return back ? { p: V.back(f), n: f.n.map((x) => -x) } : { p: f.p, n: f.n }; });
  const lines = [];
  if (edge.lip) {
    if (pts[0][1] > pts[pts.length - 1][1]) pts = pts.slice().reverse(); // the lip last
    const u = pts[pts.length - 1][0], arc = [1, 2, 3, 4].map((k) => lipArc(V, u, k));
    lines.push([...side(pts, false), ...arc, ...side(pts, true).reverse()]);
  } else {
    if (rev) pts = pts.slice().reverse();
    lines.push(side(pts, false), side(pts, true));
  }
  const P = [], N = [], I = [], W0 = 0.021, prof = [[-1, -0.15], [-0.72, 0.62], [0, 1], [0.72, 0.62], [1, -0.15]];
  let seed = hash32("goldseam.vein", e) % 1000;
  const parts = lines.map((line) => {
    const idx = []; let len = 0; const cum = [0];
    for (let i = 1; i < line.length; i++) { len += Math.hypot(...sub(line[i].p, line[i - 1].p)); cum.push(len); }
    const n = line.length - 1, start = P.length / 3;
    const row = (o, t, off, s) => {
      const b = norm(cross(o.n, t));
      const c = o.p.map((x, a) => x + t[a] * off);
      for (const [x, y] of prof) { const w = W0 * s * x, h = W0 * 0.62 * s * y + 0.0015; P.push(...c.map((v, a) => v + b[a] * w + o.n[a] * h)); N.push(...norm([0, 1, 2].map((a) => b[a] * x * 0.8 + o.n[a] * (1.05 - Math.abs(x) * 0.55)))); }
    };
    const tan = (i) => norm(sub(line[Math.min(n, i + 1)].p, line[Math.max(0, i - 1)].p));
    const wob = (l) => 1 + 0.26 * Math.sin(l * 21 + seed) + 0.16 * Math.sin(l * 47 + seed * 1.7) + 0.1 * Math.sin(l * 9 + seed * 2.3);
    // round ends, a little fatter: where three cracks meet the ends make a drop together
    for (const [f, s] of [[1.25, 0.05], [0.98, 0.7], [0.5, 1.12]]) row(line[0], tan(0), -W0 * f, s);
    for (let i = 0; i <= n; i++) row(line[i], tan(i), 0, Math.max(wob(cum[i]), 1.32 - cum[i] * 6, 1.32 - (len - cum[i]) * 6));
    for (const [f, s] of [[0.5, 1.12], [0.98, 0.7], [1.25, 0.05]]) row(line[n], tan(n), W0 * f, s);
    const rows = n + 1 + 6;
    for (let k = 0; k < rows - 1; k++) { const q = []; for (let j = 0; j < 4; j++) { const a = start + k * 5 + j, b = a + 1, c = a + 6, d = a + 5; q.push(a, c, b, a, d, c); } idx.push(q); }
    seed += 77;
    return idx;
  });
  // Front and back flow together: weave their rows.
  const L = Math.max(...parts.map((p) => p.length));
  for (let k = 0; k < L; k++) for (const p of parts) if (p[k]) I.push(...p[k]);
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I);
  return g;
}
export { FOOT };
