// Breaking a pot. The wall (u around, q up, see vessel.js) is cut into cells round scattered points (a Voronoi
// diagram on the unrolled cylinder), denser near the spot where the pot was hit. The straight cuts are then bent
// by a smooth, seeded warp of the whole sheet: every shard edge gets its own wobble and jags, and because both
// neighbours go through the same warp they always fit exactly. No three.js here, so Node can test it.
import { hash32, rng, mix32 } from "./rng.js";
import { dist } from "./vessel.js";

const TAU = Math.PI * 2;
export const FOOT = -1, LIP = -2;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** Gradient noise, repeating every `per` lattice steps along x. */
function noise(x, y, per, seed) {
  const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
  const g = (i, j, dx, dy) => {
    const h = mix32(Math.imul(((i % per) + per) % per, 0x1f1f1f1f) ^ Math.imul(j, 0x5bd1e995) ^ seed) / 4294967296 * TAU;
    return Math.cos(h) * dx + Math.sin(h) * dy;
  };
  const w = (t) => t * t * t * (t * (t * 6 - 15) + 10), sx = w(fx), sy = w(fy);
  const a = g(x0, y0, fx, fy), b = g(x0 + 1, y0, fx - 1, fy), c = g(x0, y0 + 1, fx, fy - 1), d = g(x0 + 1, y0 + 1, fx - 1, fy - 1);
  return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy;
}

/** The warp for a pot broken into n shards. */
function makeWarp(V, n, seed) {
  const h = Math.sqrt((TAU * (V.Q - V.q0)) / n);
  const base = Math.max(3, Math.round(TAU / (h * 1.1)));
  const oct = [[base, 0.17 * h], [base * 3, 0.06 * h], [base * 8, 0.02 * h]];
  return (u, q) => {
    const fade = smooth(0, h * 0.4, V.Q - q); // the lip itself stays whole and round
    let du = 0, dq = 0;
    for (let i = 0; i < oct.length; i++) {
      const [per, amp] = oct[i], s = per / TAU;
      du += amp * noise(u * s, q * s + 40, per, seed + i * 7919);
      dq += amp * noise(u * s, q * s + 90, per, seed + i * 7919 + 101);
    }
    return [u + du * fade, q + dq * fade];
  };
}

/** Keep the part of a convex polygon where a*x + b*y <= c; new edges get `tag`. Points: { x, y, e } with e the
 *  tag of the edge that starts there. */
function clip(poly, a, b, c, tag) {
  const out = [];
  for (let i = 0; i < poly.length; i++) {
    const p = poly[i], r = poly[(i + 1) % poly.length];
    const dp = a * p.x + b * p.y - c, dr = a * r.x + b * r.y - c;
    if (dp <= 0) out.push(p);
    if ((dp < 0 && dr > 0) || (dp > 0 && dr < 0)) {
      const t = dp / (dp - dr);
      out.push({ x: p.x + (r.x - p.x) * t, y: p.y + (r.y - p.y) * t, e: dp < 0 ? tag : p.e });
    }
  }
  return out;
}

function scatter(V, n, R) {
  const hitU = R.float() * TAU, hitQ = V.q0 + (0.35 + 0.6 * R.float()) * (V.Q - V.q0);
  const pts = [];
  const span = V.Q - V.q0, size = Math.sqrt(V.area / n);
  // How far apart shards want to be here (in (u, q) units): smaller near the hit, never so far that fewer than
  // three fit round a narrow neck.
  const want = (u, q) => {
    let du = Math.abs(u - hitU) % TAU; if (du > Math.PI) du = TAU - du;
    const away = Math.min(1, Math.hypot(du, q - hitQ) / 2.2);
    return Math.min(1.9, (size * (0.72 + 0.6 * away)) / V.rAt(q));
  };
  for (let k = 0; k < n; k++) {
    let best = null, bd = -1;
    for (let c = 0; c < 60; c++) {
      const u = R.float() * TAU, q = V.q0 + span * (0.02 + 0.96 * R.float());
      const w = want(u, q);
      let d = Math.min((q - V.q0) * 1.7, (V.Q - q) * 1.9) / w; // not too close to the foot or the lip
      for (const p of pts) {
        let du = Math.abs(u - p[0]); if (du > Math.PI) du = TAU - du;
        d = Math.min(d, Math.hypot(du, q - p[1]) / Math.min(w, want(p[0], p[1])));
        if (d < bd) break;
      }
      if (d > bd) { bd = d; best = [u, q]; }
    }
    pts.push(best);
  }
  return pts;
}

function cellsOf(V, pts) {
  return pts.map(([u, q], i) => {
    let poly = [
      { x: u - Math.PI, y: V.q0, e: { j: FOOT, k: 0 } }, { x: u + Math.PI, y: V.q0, e: { j: i, k: 1 } },
      { x: u + Math.PI, y: V.Q, e: { j: LIP, k: 0 } }, { x: u - Math.PI, y: V.Q, e: { j: i, k: -1 } },
    ];
    for (let j = 0; j < pts.length; j++) for (let k = -1; k <= 1; k++) {
      if (j === i) continue;
      const x = pts[j][0] + k * TAU, y = pts[j][1];
      poly = clip(poly, x - u, y - q, (x * x + y * y - u * u - q * q) / 2, { j, k });
    }
    return poly;
  });
}

/**
 * Break a vessel into n shards. Returns { cells, edges, warp, cellAt }:
 *   cells[i]  { c: [u, q] its middle, ring: [[u, q] …] its outline before the warp, walls: which neighbour each
 *             ring segment touches, home: a frame (vessel.frame) at its middle, size: about its radius,
 *             nb: [{ j, len }] the pieces it touches (FOOT included), longest first }
 *   edges     every crack once: { a, b, pts: [[u, q] …] warped, lip: does it run out at the lip }
 */
export function fracture(V, n, seed) {
  let best = null;
  // A few tries, keep the one with the biggest smallest shard: slivers are no fun to pick up.
  for (let tryN = 0; tryN < 14; tryN++) {
    const pts = scatter(V, n, rng(hash32("goldseam.break", seed, tryN)));
    const polys = cellsOf(V, pts);
    if (polys.some((p, i) => p.length < 3 || p.some((v) => v.e.j === i))) continue; // a shard touching itself round the neck
    let least = Infinity;
    for (const p of polys) {
      let a = 0, qm = 0;
      for (let i = 0; i < p.length; i++) { const r = p[(i + 1) % p.length]; a += p[i].x * r.y - r.x * p[i].y; qm += p[i].y; }
      const rr = V.rAt(qm / p.length);
      // long thin shards count as small
      let w = 0, h = 0;
      for (const v of p) for (const z of p) { w = Math.max(w, Math.abs(v.x - z.x)); h = Math.max(h, Math.abs(v.y - z.y)); }
      least = Math.min(least, (Math.abs(a) / 2) * rr * rr * Math.min(1, 1.6 * Math.min(w, h) / Math.max(w, h)));
    }
    if (!best || least > best.least) best = { least, pts, polys };
  }
  if (!best) throw new Error(`could not break ${V.form} into ${n}`);
  const { pts, polys } = best;
  const warp = makeWarp(V, n, hash32("goldseam.warp", seed) & 0x7fffffff);
  const step = Math.max(0.03, Math.sqrt((TAU * (V.Q - V.q0)) / n) / 13);
  const split = (a, b) => {
    const m = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / step)), out = [];
    for (let k = 0; k < m; k++) out.push([a.x + ((b.x - a.x) * k) / m, a.y + ((b.y - a.y) * k) / m]);
    return out;
  };
  const len3 = (line) => { let l = 0; for (let i = 1; i < line.length; i++) l += dist(V.point(...line[i - 1]), V.point(...line[i])); return l; };

  // Every cut once, from the shard with the lower number; the other takes the same points backwards.
  const cut = new Map(), edges = [];
  const key = (i, j, k) => `${i}:${j}:${k}`;
  const cells = polys.map((poly, i) => {
    const ring = [], walls = [], nb = new Map();
    for (let e = 0; e < poly.length; e++) {
      const a = poly[e], b = poly[(e + 1) % poly.length], { j, k } = a.e;
      if (Math.hypot(b.x - a.x, b.y - a.y) < 1e-7) continue;
      let line;
      const twin = j >= 0 && j < i ? cut.get(key(j, i, -k)) : null;
      if (twin) line = twin.map(([x, y]) => [x + k * TAU, y]).reverse();
      else { line = split(a, b); line.push([b.x, b.y]); cut.set(key(i, j, k), line); }
      const flat = line.map((p) => warp(...p)), l = j === LIP ? 0 : len3(flat);
      if (!twin && j !== LIP) edges.push({ a: i, b: j, pts: flat, len: l, lip: line.some((p) => p[1] > V.Q - 1e-6) });
      if (j !== LIP) nb.set(j, (nb.get(j) || 0) + l);
      for (let p = 0; p < line.length - 1; p++) { ring.push(line[p]); walls.push(j); }
    }
    let cx = 0, cy = 0;
    for (const v of poly) { cx += v.x / poly.length; cy += v.y / poly.length; }
    const c = warp(cx, cy), home = V.frame(...c);
    let size = 0;
    for (const p of ring) size = Math.max(size, dist(V.point(...warp(...p)), home.p));
    return {
      seed: pts[i], mid: [cx, cy], c, ring, walls, home, size,
      nb: [...nb].map(([j, len]) => ({ j, len })).sort((x, y) => y.len - x.len),
    };
  });

  /** Which shard's place is at (u, q)? FOOT below the lowest crack. */
  function cellAt(u, q) {
    let x = u, y = q;
    for (let i = 0; i < 6; i++) { const w = warp(x, y); x += u - w[0]; y += q - w[1]; }
    if (y < V.q0) return FOOT;
    let at = 0, bd = Infinity;
    pts.forEach((p, i) => {
      let du = Math.abs(x - p[0]) % TAU; if (du > Math.PI) du = TAU - du;
      const d = Math.hypot(du, y - p[1]);
      if (d < bd) { bd = d; at = i; }
    });
    return at;
  }
  /** The foot piece's upper edge, all the way round: the foot's cuts of every cell, in order of u. */
  const rim = [];
  cells.forEach((c) => c.ring.forEach((p, i) => { if (c.walls[i] === FOOT) rim.push([((p[0] % TAU) + TAU) % TAU, p[1]]); }));
  rim.sort((a, b) => a[0] - b[0]);
  const footRing = rim.filter((p, i) => !i || p[0] - rim[i - 1][0] > 1e-6);
  return { cells, edges, warp, cellAt, footRing };
}
