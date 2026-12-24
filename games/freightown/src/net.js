// Freightown: free roads and rails. A network is nodes joined by edges; an edge is a curve at any angle, with its own
// width, and a height at both ends (so it can climb over another one). No browser and no three.js: tests run it in Node.
//
// x is east, z is south, y is up; lengths are in the models' units (a car is 0.95 long, a house stands on 3.8 × 3.8).
// `right` of a direction (dx, dz) is (-dz, dx). Traffic keeps right.
export const HIGH = 2.75;                             // from one level to the next: a flyover (and the metro) lies at level 1, the first tunnel at -1
const PASS = 1.7;                                     // two ways this far apart in height don't meet
export const COVER = 1.75;                            // from this deep a way lies in a tunnel; until there it's an open cutting
export const levelOf = (h) => Math.round(h / HIGH);
/** How steep a way may be: roads climb better than trains. */
export const slopeOf = (K) => (K.net === "road" ? 0.25 : 0.16);

// half: from the middle to the outside, pavement included. asph: to the edge of the asphalt. off: the middle of each lane,
// counted from the outside. speed in units a second. front: buildings may stand along it. levels: how
// deep and how high it may lie. Roads and rails share -2 to 2; subways have -3 to -5 for themselves.
export const KINDS = {
  street: { net: "road", half: 1.42, asph: 0.64, off: [0.32], speed: 4.6, front: true, levels: [-2, 2] },
  avenue: { net: "road", half: 2.42, asph: 1.56, off: [1.24, 0.62], speed: 6.4, front: true, levels: [-2, 2] },
  highway: { net: "road", half: 2.05, asph: 1.86, off: [1.3, 0.6], speed: 11, fast: true, levels: [-2, 2] },
  ramp: { net: "road", half: 0.68, asph: 0.54, off: [0], speed: 6.5, fast: true, oneway: true, levels: [-2, 2] },
  rail: { net: "rail", half: 0.8, asph: 0.7, off: [0], speed: 11, levels: [-2, 2] },
  metro: { net: "metro", half: 1, asph: 0.95, off: [0.46], speed: 9, levels: [1, 2] },
  // A tunnel of its own from end to end: no branches, no crossings, wide bends. So trains never slow down for one another.
  subway: { net: "metro", half: 1, asph: 0.95, off: [0.46], speed: 16, levels: [-5, -3], whole: true },
  // Metro track in a road. Never drawn by hand: Town.trams() makes it from the roads that have `tram`.
  tramway: { net: "metro", half: 0.62, asph: 0.6, off: [0.32], speed: 4.6, levels: [-2, 2], tram: true },
};
/** The lanes of a road that's one way (`one`), or has metro track in it (`tram`: "lane" shares lanes with the cars, "mid" has
 *  a strip of its own). Lanes left of the middle have a minus. On a road that's one way the metro still runs both ways, so
 *  the lane against the traffic is the metro's alone. toff: where the track lies; tlane: the lane it shares. */
const LANES = {
  street: { one: [0.32, -0.32], lane: [0.32], lane1: [0.32], toff: { lane: 0.32 }, tlane: 0 },
  avenue: { one: [1.24, 0.62, -0.62, -1.24], lane: [1.24, 0.62], lane1: [1.24, 0.62, -1.24], mid: [1.21], mid1: [1.21, -1.21], toff: { lane: 0.62, mid: 0.43 }, tlane: 1 },
  highway: { one: [1.3, 0.6, -0.6, -1.3] },
};
const VARIANT = new Map();
/** Which ways a road can have metro track in it. */
export const TRAMS = { street: ["lane"], avenue: ["lane", "mid"] };
/** What a kind is like with these extras: the same object every time. */
export function kindOf(kind, { one = false, tram = null } = {}) {
  const K = KINDS[kind], L = LANES[kind]; if (!L || (!one && !tram)) return K; const key = kind + (one ? 1 : 0) + (tram || ""); let v = VARIANT.get(key);
  if (!v) VARIANT.set(key, (v = { ...K, off: tram ? L[tram + (one ? "1" : "")] : L.one, oneway: !!one, ...(tram ? { tram, toff: L.toff[tram], tlane: tram === "lane" ? L.tlane : -1 } : {}) })); return v;
}
/** What an edge has besides its kind, for a new edge in its place. */
export const extras = (e) => { const o = {}; for (const k of ["one", "tram", "pref", "fixed"]) if (e[k]) o[k] = e[k]; return o; };
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const mix = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
export const turnOf = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };

/** A cubic Bézier, cut into even steps so that a place along it (s, in units) is found at once. */
export class Curve {
  constructor(p) {
    this.p = p;
    const n = 48, X = [], Z = [], S = [0];
    for (let k = 0; k <= n; k++) { const q = Curve.bez(p, k / n); X.push(q[0]); Z.push(q[1]); if (k) S.push(S[k - 1] + Math.hypot(X[k] - X[k - 1], Z[k] - Z[k - 1])); }
    this.len = Math.max(1e-4, S[n]); const m = this.n = clamp(Math.ceil(this.len), 2, 260); this.ds = this.len / m;
    this.x = new Float64Array(m + 1); this.z = new Float64Array(m + 1); this.t = new Float64Array(m + 1); this.tx = new Float64Array(m + 1); this.tz = new Float64Array(m + 1);
    for (let i = 0, k = 1; i <= m; i++) {
      const s = i * this.ds; while (k < n && S[k] < s) k++;
      const t = i === m ? 1 : clamp((k - 1 + (s - S[k - 1]) / Math.max(1e-9, S[k] - S[k - 1])) / n, 0, 1), q = Curve.bez(p, t); this.t[i] = t; this.x[i] = q[0]; this.z[i] = q[1];
    }
    for (let i = 0; i <= m; i++) { const a = Math.max(0, i - 1), b = Math.min(m, i + 1), dx = this.x[b] - this.x[a], dz = this.z[b] - this.z[a], l = Math.hypot(dx, dz) || 1; this.tx[i] = dx / l; this.tz[i] = dz / l; }
    // The ends point where their handles point, so that roads that go on from one another don't kink.
    for (const [i, a, b] of [[0, p[0], p[1]], [m, p[2], p[3]]]) { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); if (l > 0.05) { this.tx[i] = dx / l; this.tz[i] = dz / l; } }
    this.x0 = Math.min(...this.x); this.x1 = Math.max(...this.x); this.z0 = Math.min(...this.z); this.z1 = Math.max(...this.z);
  }
  static bez(p, t) { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t; return [a * p[0][0] + b * p[1][0] + c * p[2][0] + d * p[3][0], a * p[0][1] + b * p[1][1] + c * p[2][1] + d * p[3][1]]; }
  /** Straight, or bent towards a point c. */
  static make(a, b, c = null) { return c ? new Curve([a, mix(a, c, 2 / 3), mix(b, c, 2 / 3), b]) : new Curve([a, mix(a, b, 1 / 3), mix(a, b, 2 / 3), b]); }
  /** Leaves a in direction da and arrives at b going in direction db. */
  static join(a, da, b, db, k = 0.42) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) * k; return new Curve([a, [a[0] + da[0] * l, a[1] + da[1] * l], [b[0] - db[0] * l, b[1] - db[1] * l], b]); }
  at(s, o = {}) {
    const f = clamp(s / this.ds, 0, this.n), i = Math.min(this.n - 1, f | 0), u = f - i, v = 1 - u; o.x = this.x[i] * v + this.x[i + 1] * u; o.z = this.z[i] * v + this.z[i + 1] * u;
    const tx = this.tx[i] * v + this.tx[i + 1] * u, tz = this.tz[i] * v + this.tz[i + 1] * u, l = Math.hypot(tx, tz) || 1; o.tx = tx / l; o.tz = tz / l; return o;
  }
  /** The nearest place on it: how far (d), where (s), and on which side (1 is right). */
  near(x, z) {
    let best = { d: Infinity, s: 0, side: 1 };
    for (let i = 0; i < this.n; i++) {
      const ax = this.x[i], az = this.z[i], bx = this.x[i + 1] - ax, bz = this.z[i + 1] - az, u = clamp(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz || 1), 0, 1), dx = x - ax - bx * u, dz = z - az - bz * u, d = Math.hypot(dx, dz);
      if (d < best.d) best = { d, s: (i + u) * this.ds, side: -bz * dx + bx * dz >= 0 ? 1 : -1 };
    }
    return best;
  }
  /** The same from the other end. */
  get back() { return new Curve([...this.p].reverse()); }
  sub(s0, s1) {
    const t = (s) => { const f = clamp(s / this.ds, 0, this.n), i = Math.min(this.n - 1, f | 0); return this.t[i] + (this.t[i + 1] - this.t[i]) * (f - i); }, t0 = t(s0), t1 = t(s1);
    const cut = (p, k) => { const a = mix(p[0], p[1], k), b = mix(p[1], p[2], k), c = mix(p[2], p[3], k), d = mix(a, b, k), e = mix(b, c, k), f = mix(d, e, k); return [[p[0], a, d, f], [f, e, c, p[3]]]; };
    const right = t0 > 0 ? cut(this.p, t0)[1] : this.p; return new Curve(t1 < 1 ? cut(right, (t1 - t0) / Math.max(1e-9, 1 - t0))[0] : right);
  }
  /** The same with its ends moved onto a and b. */
  pinned(a, b) { const p = this.p; return new Curve([a, [p[1][0] + a[0] - p[0][0], p[1][1] + a[1] - p[0][1]], [p[2][0] + b[0] - p[3][0], p[2][1] + b[1] - p[3][1]], b]); }
  touches(o, pad = 0) { return this.x0 - pad < o.x1 && this.x1 + pad > o.x0 && this.z0 - pad < o.z1 && this.z1 + pad > o.z0; }
  /** Where two curves cross: [[s here, s there], …] */
  crossings(o) {
    const out = []; if (!this.touches(o, 0.01)) return out;
    for (let i = 0; i < this.n; i++) {
      const ax = this.x[i], az = this.z[i], bx = this.x[i + 1], bz = this.z[i + 1], lx = Math.min(ax, bx), hx = Math.max(ax, bx), lz = Math.min(az, bz), hz = Math.max(az, bz); if (hx < o.x0 || lx > o.x1 || hz < o.z0 || lz > o.z1) continue;
      for (let j = 0; j < o.n; j++) {
        const cx = o.x[j], cz = o.z[j], dx = o.x[j + 1], dz = o.z[j + 1]; if (Math.max(cx, dx) < lx || Math.min(cx, dx) > hx || Math.max(cz, dz) < lz || Math.min(cz, dz) > hz) continue;
        const k = (bx - ax) * (dz - cz) - (bz - az) * (dx - cx); if (Math.abs(k) < 1e-9) continue;
        const u = ((cx - ax) * (dz - cz) - (cz - az) * (dx - cx)) / k, v = ((cx - ax) * (bz - az) - (cz - az) * (bx - ax)) / k;
        if (u >= 0 && u <= 1 && v >= 0 && v <= 1) { const s = (i + u) * this.ds; if (!out.some((q) => Math.abs(q[0] - s) < 0.5)) out.push([s, (j + v) * o.ds]); }
      }
    }
    return out;
  }
  /** The sharpest bend in it, as a radius. */
  get radius() { let m = 0; for (let i = 1; i < this.n; i++) m = Math.max(m, Math.abs(turnOf(Math.atan2(this.tz[i - 1], this.tx[i - 1]), Math.atan2(this.tz[i + 1] ?? this.tz[i], this.tx[i + 1] ?? this.tx[i]))) / (2 * this.ds)); return m ? 1 / m : Infinity; }
}

export class Net {
  constructor(name) { this.name = name; this.nodes = new Map(); this.edges = new Map(); this.next = 1; this.ver = 1; }
  node(x, z, h = 0, more = {}) { const n = { id: this.next++, x, z, h, edges: [], ...more }; this.nodes.set(n.id, n); return n; }
  edge(kind, a, b, curve, more = {}) { const e = { id: this.next++, kind, k: kindOf(kind, more), a: a.id, b: b.id, curve, ta: 0, tb: 0, ...more }; this.edges.set(e.id, e); a.edges.push(e.id); b.edges.push(e.id); this.ver++; return e; }
  drop(e) { for (const n of [this.nodes.get(e.a), this.nodes.get(e.b)]) if (n) { n.edges = n.edges.filter((i) => i !== e.id); if (!n.edges.length && !n.gate) this.nodes.delete(n.id); } this.edges.delete(e.id); this.ver++; }
  /** The height at a place on an edge: level at both ends (that's where it joins others), an even slope between. Track eases into its slope. */
  h(e, s) { if (e.road) { const r = this.base.edges.get(e.road); if (r) return this.base.h(r, e.at + s); } const a = this.nodes.get(e.a).h, b = this.nodes.get(e.b).h; if (a === b) return a; const l = e.curve.len, t = clamp((s - e.ta) / Math.max(0.5, l - e.ta - e.tb), 0, 1); return a + (b - a) * (this.name === "road" ? t : t * t * (3 - 2 * t)); }
  cut(e, s) {
    const o = e.curve.at(s), n = this.node(o.x, o.z, this.h(e, s)), a = this.nodes.get(e.a), b = this.nodes.get(e.b), { id, kind, k, a: _a, b: _b, curve, ta, tb, ...more } = e;
    this.edge(kind, a, n, curve.sub(0, s), more); this.edge(kind, n, b, curve.sub(s, curve.len), e.road ? { ...more, at: e.at + s } : more); this.drop(e); return n;
  }
  /** Does e run away from node n? Its direction there, leaving the node. */
  leave(e, n, far = 1.2) { const c = e.curve, o = c.at(e.a === n.id ? Math.min(far, c.len / 2) : Math.max(c.len - far, c.len / 2)), dx = o.x - n.x, dz = o.z - n.z, l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; }

  // ---- Junctions ------------------------------------------------------------------------------------------------
  /** Works out every junction: its arms by angle, and how far each stays back so that the corners fit. */
  refresh() {
    for (const n of this.nodes.values()) {
      const arms = n.arms = n.edges.map((id) => { const e = this.edges.get(id), d = this.leave(e, n); return { e, out: e.a === n.id, d, a: Math.atan2(d[1], d[0]), trim: 0 }; }).sort((p, q) => p.a - q.a);
      n.main = null; n.smooth = false; const m = arms.length; if (this.name !== "road") { for (const r of arms) this.keep(r, 0); continue; }
      if (m === 1) { arms[0].trim = arms[0].e.k.fast ? 0 : arms[0].e.k.asph + 0.9; if (n.gate) arms[0].trim = 0; }
      // A motorway runs straight on past its ramps.
      const fast = arms.filter((r) => r.e.kind === "highway"), side = arms.filter((r) => r.e.kind === "ramp");
      if (fast.length === 2 && side.length === m - 2 && Math.abs(turnOf(fast[0].a, fast[1].a)) > 2.5) {
        n.main = fast; for (const r of fast) r.trim = side.length ? 2.5 : 0;
        for (const r of side) { const c = r.e.curve, o = {}; let s = 2; for (; s < Math.min(22, c.len * 0.6); s += 0.5) { c.at(r.out ? s : c.len - s, o); if (Math.min(...fast.map((f) => f.e.curve.near(o.x, o.z).d)) > 2.35) break; } r.trim = s; }
      } else if (m === 2 && arms[0].e.k === arms[1].e.k && Math.abs(turnOf(arms[0].a, arms[1].a)) > 2.72) n.smooth = true;
      else if (m > 1) for (let i = 0; i < m; i++) {
        const p = arms[i], q = arms[(i + 1) % m]; let t = q.a - p.a; if (t <= 0) t += 2 * Math.PI; if (t > Math.PI - 0.25) { for (const r of [p, q]) r.trim = Math.max(r.trim, m === 2 || p.e.k !== q.e.k ? 1.4 : 0.9); continue; }
        const f = (w, v) => (v + w * Math.cos(t)) / Math.sin(t), P = p.e.k, Q = q.e.k;
        p.trim = Math.max(p.trim, Math.min(13, Math.max(f(P.asph, Q.asph) + 0.7, f(P.half, Q.half) + 0.12))); q.trim = Math.max(q.trim, Math.min(13, Math.max(f(Q.asph, P.asph) + 0.7, f(Q.half, P.half) + 0.12)));
      }
      for (const r of arms) this.keep(r, r.trim);
    }
    // A short edge between two junctions shares its length out.
    for (const e of this.edges.values()) { const l = e.curve.len, t = e.ta + e.tb; if (t > l - 0.6) { const k = Math.max(0, l - 0.6) / t; e.ta *= k; e.tb *= k; } }
    for (const n of this.nodes.values()) for (const r of n.arms) r.trim = r.out ? r.e.ta : r.e.tb;
  }
  keep(r, t) { if (r.out) r.e.ta = t; else r.e.tb = t; }

  // ---- What's under your finger --------------------------------------------------------------------------------------
  /** The node or edge near a point, or the point itself. `lo`, `hi`: only what lies between these heights. `want`: of two
   *  above each other the one nearest this height, and none further from it than `tol`. `loose`: only ends that go nowhere yet. */
  snap(x, z, r = 2.4, { lo = -1e9, hi = 1e9, want = null, tol = 1e9, loose = false } = {}) {
    const fits = (h) => h >= lo && h <= hi && (want === null || Math.abs(h - want) <= tol), cost = (q, h) => q + (want === null ? 0 : Math.abs(h - want) * 0.6);
    let best = null, d = Infinity; for (const n of this.nodes.values()) { const q = Math.hypot(n.x - x, n.z - z); if (q >= r || n.tram || !fits(n.h) || (loose && n.edges.length !== 1)) continue; const c = cost(q, n.h); if (c < d) { d = c; best = n; } }
    const free = { x, z, h: null }; if (best && (want === null || Math.abs(best.h - want) < 1)) return { node: best, x: best.x, z: best.z, h: best.h }; if (loose) return best ? { node: best, x: best.x, z: best.z, h: best.h } : free;
    let e = null, s = 0, eh = 0, dn = d; d = Infinity;
    for (const g of this.edges.values()) { const c = g.curve; if (g.own || g.k.tram === true || x < c.x0 - r || x > c.x1 + r || z < c.z0 - r || z > c.z1 + r) continue; const q = c.near(x, z), h = this.h(g, q.s); if (q.d >= r + (g.k.half - 1.4) * 0.5 || !fits(h)) continue; const w = cost(q.d - (g.k.half - 1.4) * 0.5, h); if (w < d) { d = w; e = g; s = q.s; eh = h; } }
    if (best && (!e || dn <= d)) return { node: best, x: best.x, z: best.z, h: best.h }; if (!e) return free;
    const l = e.curve.len, near = s < 2.2 ? e.a : l - s < 2.2 ? e.b : 0; if (near) { const n = this.nodes.get(near); return { node: n, x: n.x, z: n.z, h: n.h }; }
    const o = e.curve.at(s); return { edge: e, s, x: o.x, z: o.z, h: eh };
  }
  /** The nearest edge a building can stand along. A tunnel (below `lo`) is no street. */
  front(x, z, r = 9, lo = -0.3) { let best = null; for (const e of this.edges.values()) { if (!e.k.front) continue; const c = e.curve; if (x < c.x0 - r || x > c.x1 + r || z < c.z0 - r || z > c.z1 + r) continue; const q = c.near(x, z); if (q.d < r && (!best || q.d - e.k.half < best.d - best.e.k.half) && this.h(e, q.s) >= lo) best = { e, ...q }; } return best; }

  // ---- Laying one -------------------------------------------------------------------------------------------------------
  /** What laying `kind` along the path of a finger ([[x, z], …]) would do. The road follows the bow you draw, goes on
   *  smoothly from a loose end, and joins what it touches. Give `curve` to lay exactly that. `ends`: the heights where it
   *  joins nothing. `snaps`: what its ends join, when that's known (as snap() gives it). `via`: a place it goes through
   *  halfway. `straight`: no bow, at a neat angle, in whole units. `exact`: no help with the angle.
   *  `again`: something that lay there already, so its size and bends are fine.
   *  What's wrong is in `why`, and `flaw` says where along the curve. */
  plan(kind, path, { high = 0, r = 2.4, curve = null, world = null, ends = null, snaps = null, via = null, straight = false, exact = false, again = false } = {}) {
    const K = KINDS[kind], A = path[0], B = path[path.length - 1], lo = K.levels[0] * HIGH - 0.6, hi = K.levels[1] * HIGH + 0.6, end0 = (p, k) => (snaps && snaps[k] ? { ...snaps[k] } : this.snap(p[0], p[1], r, { lo, hi, want: ends && ends[k] !== undefined ? ends[k] : null, loose: !!K.whole })), a = end0(A, 0), b = end0(B, 1); let why = null, flaw = null; const no = (w, s = null) => { if (!why) { why = w; flaw = s; } };
    if (ends) { if (a.h === null && ends[0] !== undefined) a.h = ends[0]; if (b.h === null && ends[1] !== undefined) b.h = ends[1]; } if (a.h === null) a.h = high; if (b.h === null) b.h = high;
    if (a.node && a.node === b.node) no("short");
    const p = [a.x, a.z]; let q = [b.x, b.z], L = Math.hypot(q[0] - p[0], q[1] - p[1]), c = null; if (L < 0.5) return { kind, ok: false, why: "short", flaw: null, tied: false, a, b, curve: Curve.make(p, [p[0] + 0.5, p[1]]), joins: [], passes: [] };
    let tied = false; if (!curve) {
      // How far the finger strayed from the straight line, halfway.
      const n = [-(q[1] - p[1]) / L, (q[0] - p[0]) / L]; let run = 0; for (let k = 1; k < path.length; k++) run += Math.hypot(path[k][0] - path[k - 1][0], path[k][1] - path[k - 1][1]);
      let off = 0, w = 0, sum = 0; for (let k = 1; k < path.length; k++) { const l = Math.hypot(path[k][0] - path[k - 1][0], path[k][1] - path[k - 1][1]); sum += l; const u = sum / run, g = 6 * u * (1 - u); off += ((path[k][0] - p[0]) * n[0] + (path[k][1] - p[1]) * n[1]) * l * g; w += l * g; }
      off = w ? clamp(off / w * 1.25, -L * 0.55, L * 0.55) : 0; const bent = !straight && Math.abs(off) > L * 0.07;
      const way = (s, from, to) => { const o = s.edge.curve.at(s.s), k = o.tx * (to[0] - from[0]) + o.tz * (to[1] - from[1]) >= 0 ? 1 : -1; return [o.tx * k, o.tz * k]; };
      const end = (s, from, to) => { const m = s.node; if (s.edge && (kind === "ramp" ? s.edge.k.fast : K.net !== "road")) return way(s, from, to); if (m && m.edges.length > 1 && (kind === "ramp" ? m.edges.some((i) => this.edges.get(i).kind === "highway") : K.net !== "road")) { let top = 0, out = null; for (const i of m.edges) { const d = this.leave(this.edges.get(i), m), k = -(d[0] * (to[0] - from[0]) + d[1] * (to[1] - from[1])); if (k > top) { top = k; out = [-d[0], -d[1]]; } } return out; } if (!m || m.edges.length !== 1) return null; const d = this.leave(this.edges.get(m.edges[0]), m); return [-d[0], -d[1]]; }, da = end(a, p, q), db = end(b, q, p);
      const ch = [(q[0] - p[0]) / L, (q[1] - p[1]) / L], ca = da ? da[0] * ch[0] + da[1] * ch[1] : 0, cb = db ? -(db[0] * ch[0] + db[1] * ch[1]) : 0;
      const base = a.node && a.node.edges.length ? Math.atan2(...this.leave(this.edges.get(a.node.edges[0]), a.node).reverse()) : a.edge ? Math.atan2(a.edge.curve.at(a.s).tz, a.edge.curve.at(a.s).tx) : 0, st = Math.PI / 12, g = Math.atan2(ch[1], ch[0]); tied = !!(da || db);
      const aim = (t, l) => { q = [p[0] + Math.cos(t) * l, p[1] + Math.sin(t) * l]; b.x = q[0]; b.z = q[1]; };
      if (via) {
        // Through that place halfway, still going on smoothly from what it starts from and ends on.
        const w = [8 * via[0] - 4 * p[0] - 4 * q[0], 8 * via[1] - 4 * p[1] - 4 * q[1]], P = (m, d, l) => [m[0] + d[0] * l, m[1] + d[1] * l];
        // The curve is at its middle for (a + 3 P1 + 3 P2 + b) / 8, so the two handles' offsets from the ends add up to w / 3.
        const u = [w[0] / 3, w[1] / 3]; if (da && db) { const k = da[0] * db[1] - da[1] * db[0]; let m = L * 0.42, n = L * 0.42; if (Math.abs(k) > 0.05) { m = clamp((u[0] * db[1] - u[1] * db[0]) / k, L * 0.12, L * 1.2); n = clamp((da[0] * u[1] - da[1] * u[0]) / k, L * 0.12, L * 1.2); } curve = new Curve([p, P(p, da, m), P(q, db, n), q]); }
        else if (da) { const m = [da[0] * L * 0.42, da[1] * L * 0.42]; curve = new Curve([p, [p[0] + m[0], p[1] + m[1]], [q[0] + u[0] - m[0], q[1] + u[1] - m[1]], q]); }
        else if (db) { const m = [db[0] * L * 0.42, db[1] * L * 0.42]; curve = new Curve([p, [p[0] + u[0] - m[0], p[1] + u[1] - m[1]], [q[0] + m[0], q[1] + m[1]], q]); }
        else c = [2 * via[0] - (p[0] + q[0]) / 2, 2 * via[1] - (p[1] + q[1]) / 2];
      } else if (straight) { if (!b.node && !b.edge) { const l = Math.max(1, Math.round(L)); if (da && K.net !== "road") aim(Math.atan2(da[1], da[0]), Math.max(1, Math.round(L * ca))); else aim(base + Math.round((g - base) / st) * st, l); } }
      else if (da && db && ca > 0.3 && cb > 0.3) curve = Curve.join(p, da, q, [-db[0], -db[1]]);
      else if (da && ca > 0.42) c = [p[0] + da[0] * L / (2 * ca), p[1] + da[1] * L / (2 * ca)];
      else if (db && cb > 0.42) c = [q[0] + db[0] * L / (2 * cb), q[1] + db[1] * L / (2 * cb)];
      else if (bent) c = [(p[0] + q[0]) / 2 + n[0] * off * 2, (p[1] + q[1]) / 2 + n[1] * off * 2];
      else if (!b.node && !b.edge && !exact) {                                  // straight: help it to a neat angle with what it starts from
        const t = base + Math.round((g - base) / st) * st; if (Math.abs(turnOf(g, t)) < 0.075) aim(t, L);
      }
      curve = curve || Curve.make(p, q, c);
    } else curve = curve.pinned(p, q);
    L = curve.len; const plan = { kind, a, b, curve, joins: [], passes: [], ok: true, why: null, flaw: null, tied }, hs = (s) => a.h + (b.h - a.h) * clamp(s / L, 0, 1);
    const rail = K.net === "rail", loose = K.fast || rail, track = rail || K.whole; for (const [s, u] of [[a, 0], [b, L]]) if (s.h < lo || s.h > hi) no("depth", u);
    if (L < (again ? 1.5 : 3.6)) no("short"); if (L > 240 && !again) no("long"); if (!again && curve.radius < (rail ? 7 : K.whole ? 11 : K.net === "metro" ? 5 : kind === "highway" ? 12 : 3)) no("sharp"); if (Math.abs(a.h - b.h) / L > slopeOf(K)) no("steep");
    // The angle at which it leaves what it starts from and ends on. `clear`: how far from there it may lie close to it.
    const o1 = curve.at(0), o2 = curve.at(L), clear = [0, 0];
    [[a, [o1.tx, o1.tz]], [b, [-o2.tx, -o2.tz]]].forEach(([s, d], k) => {
      const arms = s.node ? s.node.edges.map((i) => { const e = this.edges.get(i); return [e, this.leave(e, s.node)]; }) : s.edge ? [1, -1].map((m) => { const o = s.edge.curve.at(s.s); return [s.edge, [o.tx * m, o.tz * m]]; }) : [];
      for (const [e, v] of arms) { const t = Math.acos(clamp(d[0] * v[0] + d[1] * v[1], -1, 1)); if (t < 0.55 && !loose && !again && !e.k.fast) no("angle", k ? L : 0); clear[k] = Math.max(clear[k], Math.min(26, (K.half + e.k.half) / Math.max(0.09, Math.sin(Math.min(t, Math.PI / 2))) + 1.2)); }
      // A train can't turn a corner; a motorway takes only ramps, and those on the right of the way they go.
      if (track && arms.length && !arms.some(([, v]) => d[0] * v[0] + d[1] * v[1] < -0.8)) no("switch", k ? L : 0); if (K.whole && arms.length > 1) no("cross", k ? L : 0);
      const fast = arms.filter(([e]) => e.kind === "highway"); if (fast.length > 1) {
        if (!K.fast) no("fast"); if (kind === "highway") no("angle");
        if (kind === "ramp") { const m = Math.min(7, L / 2), o = curve.at(k ? L - m : m), v = [o.x - s.x, o.z - s.z], g = fast.map(([, w]) => w).sort((w, u) => u[0] * v[0] + u[1] * v[1] - w[0] * v[0] - w[1] * v[1])[0], go = k ? [-g[0], -g[1]] : g; if (-go[1] * v[0] + go[0] * v[1] <= 0) no("side"); }
      }
      if (s.node && s.node.edges.length > 5) no("angle"); if (s.node && s.node.shut) no("taken");
    });
    if (rail && [a, b].some((s) => s.edge && s.edge.own)) no("taken");
    const spots = [];
    for (const e of this.edges.values()) {
      if (e.k.tram === true) continue; const c2 = e.curve; if (!curve.touches(c2, K.half + e.k.half)) continue;
      const mine = (s) => (s.edge === e || (s.node && (s.node.id === e.a || s.node.id === e.b)));
      for (const [s, t] of curve.crossings(c2)) {
        if ((mine(a) && s < 1.6) || (mine(b) && L - s < 1.6)) continue; const dh = Math.abs(hs(s) - this.h(e, t)); if (dh > PASS) { spots.push(s); continue; }
        const o = curve.at(s), v = c2.at(t), ang = Math.asin(Math.min(1, Math.abs(o.tx * v.tz - o.tz * v.tx)));
        if (K.whole) no("cross", s); else if (dh > 0.6) no("low", s); else if (e.own || ang < (loose ? 0.3 : 0.55)) no("angle", s); else if (K.fast || e.k.fast) no("fast", s); plan.joins.push({ s, e, t }); spots.push(s);
      }
      for (let i = 0; i <= curve.n; i++) {
        const s = i * curve.ds; if (s < clear[0] || L - s < clear[1] || spots.some((u) => Math.abs(u - s) < 6)) continue; const x = curve.x[i], z = curve.z[i], R = (K.half + e.k.half) * (rail ? 0.85 : 0.94);
        if (x < c2.x0 - R || x > c2.x1 + R || z < c2.z0 - R || z > c2.z1 + R) continue; const f = c2.near(x, z); if (f.d < R && Math.abs(hs(s) - this.h(e, f.s)) < PASS) { no("close", s); break; }
      }
    }
    if (world) { const w = world.blocks(plan, K, hs); if (w) no(...w); }
    plan.joins.sort((u, v) => u.s - v.s); plan.ok = !why; plan.why = why; plan.flaw = flaw; return plan;
  }
  /** Lays a plan. Gives back the new edges. */
  build(plan, more = {}) {
    const { kind, a, b, curve } = plan, L = curve.len, hs = (s) => a.h + (b.h - a.h) * clamp(s / L, 0, 1), marks = [];
    const place = (s) => { if (s.node) return s.node; if (s.edge) { const e = this.edges.has(s.edge.id) ? { e: s.edge, s: s.s } : this.find(s.x, s.z, s.h); return this.cutNear(e.e, e.s); } return this.node(s.x, s.z, s.h); };
    marks.push([0, place(a)]);
    for (const j of plan.joins) { const o = curve.at(j.s), f = this.edges.has(j.e.id) ? { e: j.e, s: j.t } : this.find(o.x, o.z, hs(j.s)); const n = this.cutNear(f.e, f.s); if (!marks.some((m) => m[1] === n)) marks.push([j.s, n]); }
    const end = place(b); if (marks[marks.length - 1][1] !== end) marks.push([L, end]);
    const made = []; for (let k = 1; k < marks.length; k++) { const [s0, n0] = marks[k - 1], [s1, n1] = marks[k]; made.push(this.edge(kind, n0, n1, curve.sub(s0, s1).pinned([n0.x, n0.z], [n1.x, n1.z]), more)); }
    this.refresh(); return made;
  }
  find(x, z, h) { let best = null; for (const e of this.edges.values()) { if (e.own || e.k.tram === true) continue; const q = e.curve.near(x, z); if ((!best || q.d < best.d) && Math.abs(this.h(e, q.s) - h) < PASS) best = { e, ...q }; } return best; }
  cutNear(e, s) { const l = e.curve.len; return s < 1.8 ? this.nodes.get(e.a) : l - s < 1.8 ? this.nodes.get(e.b) : this.cut(e, s); }
  /** Two edges of one kind that meet at a node with nothing else become one again, after something was cleared there. */
  mend(n) {
    if (!n || !this.nodes.has(n.id) || n.edges.length !== 2 || n.gate) return; let [e, f] = n.edges.map((i) => this.edges.get(i)); if (e.kind !== f.kind || e.k !== f.k || e.own || f.own || !e.fixed !== !f.fixed || e.kind === "ramp") return;
    if (e.one || e.pref) { if (e.b !== n.id) [e, f] = [f, e]; if (e.b !== n.id || f.a !== n.id || e.pref !== f.pref || e.one !== f.one) return; }
    const p = this.leave(e, n), q = this.leave(f, n); if (p[0] * q[0] + p[1] * q[1] > -0.995) return;
    const A = this.nodes.get(e.a === n.id ? e.b : e.a), B = this.nodes.get(f.a === n.id ? f.b : f.a); if (A === B || Math.abs(n.h - (A.h + B.h) / 2) > 0.3 || (A.h !== B.h)) return;
    const d = this.leave(e, A), g = this.leave(f, B), c = Curve.join([A.x, A.z], d, [B.x, B.z], [-g[0], -g[1]], 0.35); if (c.near(n.x, n.z).d > 0.25) return;
    for (const o of [e, f]) for (const k of [0.25, 0.5, 0.75]) { const m = o.curve.at(o.curve.len * k); if (c.near(m.x, m.z).d > 0.3) return; }
    const { kind } = e, more = extras(e); this.drop(e); this.drop(f); this.nodes.set(A.id, A); this.nodes.set(B.id, B); return this.edge(kind, A, B, c, more);
  }

  // ---- Changing what lies there -------------------------------------------------------------------------------------------------
  /** Remembers the network as it is; the function it gives back puts everything back, the very same objects. */
  mark() { const N = [...this.nodes.values()].map((n) => [n, { ...n, edges: [...n.edges] }]), E = [...this.edges.values()].map((e) => [e, { ...e }]), { ver } = this; return () => { this.nodes = new Map(N.map(([n, o]) => [n.id, Object.assign(n, o)])); this.edges = new Map(E.map(([e, o]) => [e.id, Object.assign(e, o)])); this.ver = ver; }; }
  /** An edge of another kind in the place of e, the other way round with `flip`. */
  swap(e, kind, more = {}, flip = false) {
    const a = this.nodes.get(e.a), b = this.nodes.get(e.b), n = flip ? this.edge(kind, b, a, e.curve.back, more) : this.edge(kind, a, b, e.curve, more); this.drop(e); return n;
  }
  /** Which edge goes on from `e` over node n. `far`: over junctions too, as long as it's straight on. */
  onward(n, e, far) {
    if (!n || n.gate) return null; const all = n.edges.filter((i) => i !== e.id).map((i) => this.edges.get(i)), d = this.leave(e, n, 2.5), on = (f) => { const g = this.leave(f, n, 2.5); return d[0] * g[0] + d[1] * g[1]; }; let best = null, top = all.length === 1 ? (this.name === "road" ? 0.2 : -0.5) : -0.85;
    if (all.length > 1 && !far) return null; for (const f of all) if (f.kind === e.kind && !f.own) { const k = on(f); if (k < top) { top = k; best = f; } } return best;
  }
  /** The stretch of road or track that e belongs to: from junction to junction, or with `far` as long as it goes straight on.
   *  As [[edge, dir], …], where dir is 1 when it's passed from a to b. */
  run(e, far = false) {
    const out = [[e, 1]], got = new Set([e.id]); for (const end of [1, -1]) { let c = e, n = this.nodes.get(end > 0 ? e.b : e.a); for (;;) { const f = this.onward(n, c, far); if (!f || got.has(f.id)) break; got.add(f.id); const fwd = f.a === n.id; if (end > 0) out.push([f, fwd ? 1 : -1]); else out.unshift([f, fwd ? -1 : 1]); n = this.nodes.get(fwd ? f.b : f.a); c = f; } } return out;
  }
  /** A stretch as one line: its pieces with where each starts, how long it is, and the height along it. */
  line(list) { let len = 0; const segs = list.map(([e, dir]) => { const q = { e, dir, c: dir > 0 ? e.curve : e.curve.back, at: len }; len += e.curve.len; return q; }), seg = (s) => { let k = segs.length - 1; while (k && segs[k].at > s) k--; return segs[k]; }; return { segs, len, seg, at: (s, o = {}) => { const q = seg(s); return q.c.at(s - q.at, o); } }; }
  /** The edges that lie along a line now, at the heights `hs` says. */
  trace(L, hs) {
    const out = [], o = {}; for (let s = Math.min(1, L.len / 2); s < L.len; s += 1.2) { L.at(s, o); let best = null, d = 0.5; for (const e of this.edges.values()) { const c = e.curve; if (e.own || e.k.tram === true || o.x < c.x0 - 1 || o.x > c.x1 + 1 || o.z < c.z0 - 1 || o.z > c.z1 + 1) continue; const q = c.near(o.x, o.z); if (q.d >= d || Math.abs(this.h(e, q.s) - hs(s)) > 1) continue; const t = c.at(q.s), k = t.tx * o.tx + t.tz * o.tz; if (Math.abs(k) < 0.85) continue; d = q.d; best = [e, k > 0 ? 1 : -1]; } if (best && !out.some(([e]) => e === best[0])) out.push(best); } return out;
  }
  /** Lays a stretch again with its middle on height Y. An end that others join stays where it is, and a slope leads from there;
   *  a loose end goes along. What crossed it on its old level goes its own way, what lies on the new one joins it.
   *  Gives { ok, list, hs, line } or { ok: false, why, x, z, h, need, have }, and then nothing changed. `check(plan)` may refuse. */
  relevel(list, Y, world) {
    const L = this.line(list), K = list[0][0].k, kind = list[0][0].kind, back = this.mark(), mine = new Set(list.map(([e]) => e.id)), [e0, d0] = list[0], [e1, d1] = list[list.length - 1], n0 = this.nodes.get(d0 > 0 ? e0.a : e0.b), n1 = this.nodes.get(d1 > 0 ? e1.b : e1.a);
    const no = (why, s = L.len / 2, h = Y, more = {}) => { back(); const o = L.at(clamp(s, 0, L.len)); return { ok: false, why, x: o.x, z: o.z, h, ...more }; }, held = (n) => n.gate || n.edges.some((i) => !mine.has(i)); if (Y < K.levels[0] * HIGH - 0.1 || Y > K.levels[1] * HIGH + 0.1) return no("depth");
    const inner = []; for (let k = 1; k < list.length; k++) { const [e, d] = list[k]; inner.push(this.nodes.get(d > 0 ? e.a : e.b)); } if (K.fast) for (const [k, n] of inner.entries()) if (n.edges.length > 2) return no("ramps", L.segs[k + 1].at);
    const h0 = held(n0) ? n0.h : Y, h1 = held(n1) ? n1.h : Y, slope = slopeOf(K) * 0.97, up = (h, t) => (Math.abs(h - Y) < 0.05 ? 0 : Math.abs(h - Y) / slope + t); let r0 = up(h0, d0 > 0 ? e0.ta : e0.tb), r1 = up(h1, d1 > 0 ? e1.tb : e1.ta); const need = Math.ceil(r0 + r1), len = L.len; if (r0 + r1 > len) return no("ramps2", len / 2, Y, { need, have: Math.floor(len) });
    // Where it's cut: where its pieces met, and at the foot of each slope. Not two cuts close to each other.
    const cuts = L.segs.slice(1).map((q) => ({ s: q.at })), foot = (r, dir) => { if (!r) return r; let s = dir > 0 ? r : len - r; for (const c of [{ s: 0 }, ...cuts, { s: len }]) if (Math.abs(c.s - s) < 2.2) s = (c.s - s) * dir >= 0 ? c.s : c.s + 2.2 * dir; return dir > 0 ? s : len - s; }; r0 = foot(r0, 1); r1 = foot(r1, -1); if (r0 + r1 > len + 0.01) return no("ramps2", len / 2, Y, { need: need + 5, have: Math.floor(len) }); if (len - r1 - r0 > 0 && len - r1 - r0 < 2.2) { if (h0 !== Y) r0 = len - r1; else r1 = len - r0; }
    const hs = (s) => (s < r0 ? h0 + (Y - h0) * s / r0 : s > len - r1 ? h1 + (Y - h1) * (len - s) / r1 : Y); for (const s of [r0, len - r1]) if (s > 0.1 && s < len - 0.1 && !cuts.some((c) => Math.abs(c.s - s) < 0.05)) cuts.push({ s });
    for (const [e] of list) this.drop(e); for (const n of inner) if (this.nodes.has(n.id)) this.mend(n);
    // What stands on the line at its new height is joined there: a side street, say, when a bridge comes down again.
    const o = {}; for (const n of this.nodes.values()) { if (n === n0 || n === n1 || n.tram) continue; let s = -1, d = 0.6; for (const q of L.segs) { if (n.x < q.c.x0 - 1 || n.x > q.c.x1 + 1 || n.z < q.c.z0 - 1 || n.z > q.c.z1 + 1) continue; const f = q.c.near(n.x, n.z); if (f.d < d) { d = f.d; s = q.at + f.s; } } if (s < 0 || Math.abs(hs(s) - n.h) > 0.3) continue; const c = cuts.find((q) => !q.node && Math.abs(q.s - s) < 2.2); if (c) c.node = n; else if (s > 2.2 && s < len - 2.2) cuts.push({ s, node: n }); }
    this.refresh(); cuts.sort((p, q) => p.s - q.s); const P = [{ s: 0, node: this.nodes.has(n0.id) ? n0 : null }, ...cuts, { s: len, node: this.nodes.has(n1.id) ? n1 : null }]; if (n0 === n1 && !P[0].node) P[0].node = P[P.length - 1].node = this.node(n0.x, n0.z, Y);
    for (let k = 1; k < P.length; k++) {
      const A = P[k - 1], B = P[k], q = L.seg((A.s + B.s) / 2), end = (p) => { if (p.node) return { node: p.node, x: p.node.x, z: p.node.z, h: p.node.h }; L.at(p.s, o); if (p.s <= q.at) q.c.at(0, o); else if (p.s >= q.at + q.c.len) q.c.at(q.c.len, o); return { x: o.x, z: o.z, h: hs(p.s) }; }, a = end(A), b = end(B), from = q.at;
      const curve = A.s - from < 0.02 && B.s - from > q.c.len - 0.02 ? q.c : q.c.sub(Math.max(0, A.s - from), B.s - from), flip = q.dir < 0 && (q.e.one || q.e.pref || kind === "ramp"), p = this.plan(kind, [[a.x, a.z], [b.x, b.z]], { curve, snaps: [a, b], world, again: true }); if (!p.ok) return no(p.why, A.s + (p.flaw ?? p.curve.len / 2), hs(A.s + (p.flaw ?? p.curve.len / 2)));
      let made = this.build(p, flip ? {} : extras(q.e)); const last = made[made.length - 1], end1 = this.nodes.get(last.b); if (!A.node) A.node = this.nodes.get(made[0].a); B.node = end1; if (flip) { made = made.map((e) => this.swap(e, kind, extras(q.e), true)); this.refresh(); }
    }
    for (const c of cuts) if (c.node) this.mend(c.node); this.refresh(); return { ok: true, line: L, hs, list: this.trace(L, hs) };
  }
  // ---- Bends --------------------------------------------------------------------------------------------------------------------
  /** Do two edges run on into one another at n, near enough for a train? */
  runs(n, e, f, far = 0.6) { if (e === f) return false; const a = this.leave(e, n, far), b = this.leave(f, n, far); return a[0] * b[0] + a[1] * b[1] < -0.94; }
  /** Makes bends of the corners in metro track: a train can't turn on the spot. Where two pieces meet the corner goes; where
   *  a third runs on, it stays and a curve is added. `fits(curve, h)` says whether a bend has room, `keep(e)` gives places [s, …]
   *  on an edge that have to stay straight (stops). In a road the bend stays within the junction. */
  bend(fits = () => true, keep = () => []) {
    for (const n of [...this.nodes.values()]) {
      if (!this.nodes.has(n.id) || n.edges.length < 2) continue; const arms = n.edges.map((i) => this.edges.get(i)), pairs = []; if (arms[0].k.whole) continue;
      if (arms.length === 2) { if (!this.runs(n, ...arms, 0.4)) pairs.push(arms); } else for (const e of arms) if (!arms.some((f) => this.runs(n, e, f))) for (const f of arms) if (f !== e && !pairs.some((p) => p.includes(e) && p.includes(f))) pairs.push([e, f]);
      for (const [e0, f0] of pairs) {
        // An earlier cut may have given these arms new pieces: find them again by their direction.
        const now = (e) => { if (this.edges.has(e.id)) return e; const d = e.dirAt; return n.edges.map((i) => this.edges.get(i)).find((q) => { const l = this.leave(q, n, 0.4); return l[0] * d[0] + l[1] * d[1] > 0.99; }); };
        for (const e of [e0, f0]) if (this.edges.has(e.id)) e.dirAt = this.leave(e, n, 0.4);
        const e = now(e0), f = now(f0); if (!e || !f) continue; const p = this.leave(e, n, 0.4), q = this.leave(f, n, 0.4), dot = clamp(p[0] * q[0] + p[1] * q[1], -1, 1), turn = Math.PI - Math.acos(dot); if (turn > 2.5) continue;
        const other = (g) => (g.a === n.id ? g.b : g.a); if (arms.length > 2 && this.nodes.get(other(e)).edges.some((i) => { const g = this.edges.get(i); return g !== e && (g.a === other(f) || g.b === other(f)); })) continue;
        const joint = (g) => arms.length > 2 && g.curve.len < 20 && this.nodes.get(other(g)).edges.length > 2, je = joint(e), jf = joint(f), room = (g) => { let r = g.curve.len - 2; for (const s of keep(g)) r = Math.min(r, (g.a === n.id ? s : g.curve.len - s) - 2.6); return r; }, top = Math.min(room(e), room(f)), k = 4 / 3 * Math.tan(turn / 4) / (2 * Math.sin(turn / 2)); let best = null;
        for (const d of e.k.tram ? [e.off > 0.4 ? 4 : 2.8] : [18, 15, 12.5, 10.5, 8.5, 7, 5.5, 4.5, 3.5]) {
          if (d > Math.max(3.5, top) && !(je || jf)) continue; const at = (g, m) => { const w0 = (g === e ? je : jf) ? g.curve.len : Math.min(je ? e.curve.len : jf ? f.curve.len : d, g.curve.len - 2), s = g.a === n.id ? w0 : g.curve.len - w0, o = g.curve.at(s), w = (g.a === n.id ? -1 : 1) * m; return { s, p: [o.x, o.z], d: [o.tx * w, o.tz * w], h: this.h(g, s) }; }, a = at(e, 1), b = at(f, -1), c = Curve.join(a.p, a.d, b.p, b.d, k); best = { a, b, c };
          if (c.radius > 4 && fits(c, (a.h + b.h) / 2)) break;
        }
        if (!best || (!je && e.curve.len < 5.6) || (!jf && f.curve.len < 5.6)) continue; const A = this.cutNear(e, best.a.s), B = this.cutNear(f, best.b.s), kind = e.kind; if (A === n || B === n) continue;
        if (arms.length === 2) { for (const i of [...n.edges]) this.drop(this.edges.get(i)); this.nodes.set(A.id, A); this.nodes.set(B.id, B); } this.edge(kind, A, B, best.c.pinned([A.x, A.z], [B.x, B.z]), e.k.tram ? { off: Math.min(e.off, f.off), over: n.over } : {});
      }
    }
    this.refresh();
  }
  // ---- Undo keeps whole networks -------------------------------------------------------------------------------------------------
  keepAll() { return { next: this.next, nodes: [...this.nodes.values()].map((n) => ({ ...n, edges: [...n.edges], arms: null, main: null })), edges: [...this.edges.values()].map((e) => ({ ...e })) }; }
  restore(o) { this.next = Math.max(this.next, o.next); this.nodes = new Map(o.nodes.map((n) => [n.id, { ...n, edges: [...n.edges] }])); this.edges = new Map(o.edges.map((e) => [e.id, { ...e }])); this.ver++; this.refresh(); }
}
