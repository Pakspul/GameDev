// The shapes of the pots, as pure maths (no three.js, so Node can test it).
//
// Every pot is a surface of revolution. Its wall is addressed by two numbers:
//   u   the angle around the pot (0 .. 2π, u = 0 faces the camera, growing to the right)
//   q   how far up the wall, measured so that a small square in (u, q) is a small square on the pot
//       (q = ∫ ds / r, the "Mercator" height). Cracks and paintings are made in (u, q), so they look
//       undistorted on the pot, only smaller where the pot is narrow.
//
// Two kinds: a *vessel* (bowl, vase, jar, mug: painted on the outside, seen from the side) and a *dish*
// (a plate: painted on top, seen from above). "Front" is always the painted side.
const TAU = Math.PI * 2;

// Outer profile from the foot to the lip as [radius, height]; `t` wall thickness, `foot` the part of the wall
// (0..1 of its length) that stays in one piece with the foot, `lobes` a rim that isn't quite round.
export const FORMS = {
  chawan:   { t: 0.075, foot: 0.16, pts: [[0.4, 0], [0.44, 0.1], [0.74, 0.2], [0.93, 0.44], [0.98, 0.76], [0.96, 1.06], [0.97, 1.16]], lobes: [3, 0.012] },
  bowl:     { t: 0.055, foot: 0.17, pts: [[0.36, 0], [0.37, 0.12], [0.66, 0.24], [0.94, 0.5], [1.12, 0.84], [1.24, 1.02]] },
  deepbowl: { t: 0.06, foot: 0.15, pts: [[0.42, 0], [0.43, 0.09], [0.78, 0.2], [1.02, 0.5], [1.06, 0.86], [0.98, 1.1]] },
  mallow:   { t: 0.055, foot: 0.17, pts: [[0.38, 0], [0.39, 0.1], [0.7, 0.24], [0.96, 0.52], [1.1, 0.86], [1.16, 1.0]], lobes: [6, 0.035] },
  tokkuri:  { t: 0.06, foot: 0.12, pts: [[0.52, 0], [0.6, 0.12], [0.78, 0.5], [0.76, 0.92], [0.5, 1.3], [0.27, 1.58], [0.25, 1.78], [0.38, 1.98]] },
  waterjar: { t: 0.07, foot: 0.12, pts: [[0.6, 0], [0.7, 0.08], [0.86, 0.4], [0.9, 0.84], [0.8, 1.2], [0.7, 1.34], [0.76, 1.46]] },
  ginger:   { t: 0.055, foot: 0.12, pts: [[0.5, 0], [0.54, 0.14], [0.7, 0.5], [0.92, 0.98], [0.9, 1.3], [0.62, 1.56], [0.46, 1.64], [0.46, 1.8]] },
  baluster: { t: 0.055, foot: 0.12, pts: [[0.52, 0], [0.46, 0.14], [0.5, 0.5], [0.72, 1.0], [0.84, 1.36], [0.66, 1.7], [0.4, 1.86], [0.38, 2.04], [0.52, 2.2]] },
  albarello:{ t: 0.06, foot: 0.12, pts: [[0.58, 0], [0.68, 0.1], [0.66, 0.24], [0.56, 0.6], [0.56, 1.1], [0.68, 1.5], [0.66, 1.62], [0.54, 1.7], [0.6, 1.84]] },
  tulipvase:{ t: 0.05, foot: 0.13, pts: [[0.5, 0], [0.44, 0.1], [0.34, 0.24], [0.56, 0.56], [0.78, 0.9], [0.64, 1.28], [0.42, 1.52], [0.5, 1.82], [0.76, 2.06]] },
  amphora:  { t: 0.055, foot: 0.13, pts: [[0.46, 0], [0.4, 0.1], [0.36, 0.2], [0.68, 0.68], [0.9, 1.16], [0.82, 1.5], [0.46, 1.78], [0.38, 1.98], [0.42, 2.16], [0.56, 2.26]] },
  krater:   { t: 0.06, foot: 0.17, pts: [[0.5, 0], [0.44, 0.1], [0.32, 0.22], [0.62, 0.44], [0.8, 0.84], [0.82, 1.24], [0.96, 1.5], [1.12, 1.6]] },
  stamnos:  { t: 0.055, foot: 0.12, pts: [[0.46, 0], [0.42, 0.1], [0.62, 0.44], [0.92, 0.92], [0.96, 1.22], [0.74, 1.5], [0.56, 1.58], [0.62, 1.7]] },
  meiping:  { t: 0.055, foot: 0.12, pts: [[0.48, 0], [0.46, 0.2], [0.58, 0.74], [0.84, 1.36], [0.84, 1.7], [0.54, 1.98], [0.28, 2.08], [0.26, 2.16], [0.34, 2.24]] },
  gourd:    { t: 0.055, foot: 0.12, pts: [[0.5, 0], [0.64, 0.12], [0.86, 0.5], [0.76, 0.92], [0.42, 1.16], [0.48, 1.38], [0.52, 1.6], [0.34, 1.86], [0.22, 2.0], [0.24, 2.14]] },
  tagine:   { t: 0.06, foot: 0.17, pts: [[0.58, 0], [0.6, 0.08], [0.9, 0.2], [1.12, 0.44], [1.14, 0.7], [1.06, 0.92]] },
  mug:      { t: 0.06, foot: 0.12, pts: [[0.6, 0], [0.68, 0.06], [0.71, 0.3], [0.71, 0.8], [0.71, 1.26], [0.73, 1.36]] },
  cookie:   { t: 0.06, foot: 0.12, pts: [[0.62, 0], [0.74, 0.08], [0.92, 0.42], [0.96, 0.84], [0.84, 1.22], [0.72, 1.32], [0.74, 1.44]] },
  jug:      { t: 0.055, foot: 0.12, pts: [[0.56, 0], [0.62, 0.08], [0.8, 0.42], [0.76, 0.84], [0.52, 1.24], [0.46, 1.5], [0.56, 1.76]] },
  flowerpot:{ t: 0.07, foot: 0.13, pts: [[0.56, 0], [0.62, 0.3], [0.71, 0.8], [0.77, 1.14], [0.86, 1.17], [0.89, 1.32], [0.9, 1.44]] },
  // Dishes: from the middle outwards along the top.
  plate:    { dish: true, t: 0.06, foot: 0.24, pts: [[0.16, 0.1], [0.5, 0.1], [0.82, 0.115], [0.96, 0.17], [1.12, 0.23], [1.36, 0.28]] },
  saucer:   { dish: true, t: 0.055, foot: 0.24, pts: [[0.14, 0.1], [0.46, 0.11], [0.8, 0.17], [1.08, 0.3], [1.28, 0.44]] },
  charger:  { dish: true, t: 0.06, foot: 0.22, pts: [[0.16, 0.1], [0.6, 0.1], [0.98, 0.14], [1.2, 0.23], [1.42, 0.26]], lobes: [12, 0.012] },
};

const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const N = 256;

/** A pot's wall: `at(u, q)` gives a point on the front with its directions, `back()` the point across the wall. */
export class Vessel {
  constructor(formName) {
    const f = FORMS[formName];
    if (!f) throw new Error("unknown form " + formName);
    this.form = formName; this.dish = !!f.dish; this.t = f.t; this.lobes = f.lobes || null;
    // A Catmull-Rom curve through the points, then resampled to even steps of q.
    const P = f.pts, fine = [];
    for (let i = 0; i < P.length - 1; i++) {
      const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)];
      for (let k = 0; k < 40; k++) fine.push([0, 1].map((x) => {
        const t = k / 40, m1 = (c[x] - a[x]) / 2, m2 = (d[x] - b[x]) / 2, t2 = t * t, t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * b[x] + (t3 - 2 * t2 + t) * m1 + (3 * t2 - 2 * t3) * c[x] + (t3 - t2) * m2;
      }));
    }
    fine.push(P[P.length - 1].slice());
    const q = [0], s = [0];
    for (let i = 1; i < fine.length; i++) {
      const ds = Math.hypot(fine[i][0] - fine[i - 1][0], fine[i][1] - fine[i - 1][1]);
      s.push(s[i - 1] + ds);
      q.push(q[i - 1] + ds / ((fine[i][0] + fine[i - 1][0]) / 2));
    }
    this.Q = q[q.length - 1];
    this.r = new Float64Array(N + 1); this.y = new Float64Array(N + 1);
    const sq = new Float64Array(N + 1);
    for (let k = 0, i = 0; k <= N; k++) {
      const want = (k / N) * this.Q;
      while (i < q.length - 2 && q[i + 1] < want) i++;
      const w = Math.min(1, Math.max(0, (want - q[i]) / (q[i + 1] - q[i])));
      this.r[k] = fine[i][0] + (fine[i + 1][0] - fine[i][0]) * w;
      this.y[k] = fine[i][1] + (fine[i + 1][1] - fine[i][1]) * w;
      sq[k] = s[i] + (s[i + 1] - s[i]) * w;
    }
    // Where the foot piece ends: `foot` of the wall's length.
    let k = 0;
    while (sq[k] < f.foot * s[s.length - 1]) k++;
    this.q0 = (k / N) * this.Q;
    this.height = Math.max(...this.y);
    this.radius = Math.max(...this.r);
    // the wall's area, from the foot piece to the lip
    this.area = 0;
    for (let i = Math.ceil((this.q0 / this.Q) * N); i < N; i++) this.area += TAU * this.r[i] * this.r[i] * (this.Q / N);
  }
  look(arr, q) {
    const x = Math.min(N, Math.max(0, (q / this.Q) * N)), i = Math.min(N - 1, Math.floor(x));
    return arr[i] + (arr[i + 1] - arr[i]) * (x - i);
  }
  rAt(q) { return this.look(this.r, q); }
  yAt(q) { return this.look(this.y, q); }
  /** The q at height y (vessels; the first time the wall passes it). */
  qAt(y) {
    for (let k = 0; k < N; k++) if (this.y[k + 1] >= y) return ((k + (y - this.y[k]) / Math.max(1e-9, this.y[k + 1] - this.y[k])) / N) * this.Q;
    return this.Q;
  }
  point(u, q) {
    let r = this.rAt(q);
    if (this.lobes) r *= 1 + this.lobes[1] * smooth(0.15, 0.8, q / this.Q) * Math.cos(this.lobes[0] * u);
    return [r * Math.sin(u), this.yAt(q), r * Math.cos(u)];
  }
  /** { p: a point on the front, n: its normal (out of the painted side), eu, eq: along u and q } */
  at(u, q) {
    const h = 0.008, a = this.point(u - h, q), b = this.point(u + h, q);
    const c = this.point(u, Math.max(0, q - h)), d = this.point(u, Math.min(this.Q, q + h));
    const eu = norm(sub(b, a)), v = norm(sub(d, c));
    let n = norm(cross(eu, v));
    const eq = norm(cross(n, eu));
    if (this.dish) n = n.map((x) => -x);
    return { p: this.point(u, q), n, eu, eq };
  }
  /** The point on the other side of the wall. A vessel's floor is never thinner than its wall. */
  back(f) {
    const p = [0, 1, 2].map((i) => f.p[i] - f.n[i] * this.t);
    if (!this.dish) p[1] = Math.max(p[1], this.t * 0.95);
    return p;
  }
  /** How a shard lies when you look at its painted side: columns right, up, out. A vessel's shard has the lip
   *  up; a dish's has the top of the picture up, wherever on the dish it comes from. */
  frame(u, q) {
    const f = this.at(u, q);
    if (!this.dish) return { p: f.p, x: f.eu, y: f.eq, z: f.n };
    const x = norm(cross([0, 0, -1], f.n).map((v) => v)), y = norm(cross(f.n, x));
    return { p: f.p, x, y, z: f.n };
  }
}

export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
