// A track from its data: a closed centre line through control points (a centripetal Catmull-Rom spline),
// sampled every STEP metres, with a width per point. From that come the walls (both edges of the road),
// the racing line the computer drivers follow (the centre line smoothed as far as the road allows) with a
// target speed per point, the grid, and the pickup spots. Pure maths: Node tests and the renderer share it.
//
// The road is a corridor: a car's distance from the centre line says how close it is to a wall. That is
// cheaper and sturdier than testing against wall pieces, and it can't be tunnelled through.
import { CONFIG } from "../config.js";
import { clamp } from "../rng.js";

export const STEP = 1.5;
// How much grip each kind of place gives (tyres on ice slide).
export const SURFACE = { scrapyard: 1, docks: 1, desert: 0.94, city: 1, factory: 1, ice: 0.72 };

function centripetal(p0, p1, p2, p3, t) {
  const d = (a, b) => Math.max(1e-4, Math.sqrt(Math.hypot(b[0] - a[0], b[1] - a[1])));
  const t0 = 0, t1 = t0 + d(p0, p1), t2 = t1 + d(p1, p2), t3 = t2 + d(p2, p3);
  const u = t1 + (t2 - t1) * t;
  const L = (a, b, ta, tb) => [a[0] * (tb - u) / (tb - ta) + b[0] * (u - ta) / (tb - ta), a[1] * (tb - u) / (tb - ta) + b[1] * (u - ta) / (tb - ta)];
  const A1 = L(p0, p1, t0, t1), A2 = L(p1, p2, t1, t2), A3 = L(p2, p3, t2, t3);
  const B1 = L(A1, A2, t0, t2), B2 = L(A2, A3, t1, t3);
  return L(B1, B2, t1, t2);
}

export function buildTrack(def) {
  const P = def.points, m = P.length;
  // 1. A dense polyline along the spline, with the width eased between control points.
  const dense = [];
  for (let k = 0; k < m; k++) {
    const p0 = P[(k - 1 + m) % m], p1 = P[k], p2 = P[(k + 1) % m], p3 = P[(k + 2) % m];
    for (let s = 0; s < 48; s++) {
      const t = s / 48, q = centripetal(p0, p1, p2, p3, t), e = t * t * (3 - 2 * t);
      dense.push([q[0], q[1], p1[2] + (p2[2] - p1[2]) * e]);
    }
  }
  const cum = [0];
  for (let i = 1; i <= dense.length; i++) {
    const a = dense[i - 1], b = dense[i % dense.length];
    cum.push(cum[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1]));
  }
  const length = cum[dense.length];
  // 2. Resampled evenly, so a sample index is a distance.
  const n = Math.round(length / STEP), step = length / n;
  const X = new Float64Array(n), Y = new Float64Array(n), W = new Float64Array(n);
  for (let i = 0, j = 0; i < n; i++) {
    const s = i * step;
    while (cum[j + 1] < s) j++;
    const f = (s - cum[j]) / (cum[j + 1] - cum[j] || 1), a = dense[j], b = dense[(j + 1) % dense.length];
    X[i] = a[0] + (b[0] - a[0]) * f; Y[i] = a[1] + (b[1] - a[1]) * f; W[i] = (a[2] + (b[2] - a[2]) * f) / 2;
  }
  const idx = (i) => ((i % n) + n) % n;
  // 3. Direction, the normal to the right of it, and how sharply the road bends.
  const TX = new Float64Array(n), TY = new Float64Array(n), NX = new Float64Array(n), NY = new Float64Array(n), K = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const a = idx(i - 1), b = idx(i + 1), dx = X[b] - X[a], dy = Y[b] - Y[a], l = Math.hypot(dx, dy);
    TX[i] = dx / l; TY[i] = dy / l; NX[i] = -TY[i]; NY[i] = TX[i];
  }
  for (let i = 0; i < n; i++) {
    const a = idx(i - 2), b = idx(i + 2);
    let d = Math.atan2(TY[b], TX[b]) - Math.atan2(TY[a], TX[a]);
    d = Math.atan2(Math.sin(d), Math.cos(d));
    K[i] = d / (4 * step);   // + bends right, − bends left
  }

  // 4. The racing line: offsets from the centre, smoothed at several scales, kept clear of the walls.
  const margin = 2.2, O = new Float64Array(n);
  const lx = (i) => X[idx(i)] + NX[idx(i)] * O[idx(i)], ly = (i) => Y[idx(i)] + NY[idx(i)] * O[idx(i)];
  for (const k of [24, 12, 6, 3]) {
    for (let it = 0; it < 90; it++) {
      for (let i = 0; i < n; i++) {
        const mx = (lx(i - k) + lx(i + k)) / 2, my = (ly(i - k) + ly(i + k)) / 2;
        const o = (mx - X[i]) * NX[i] + (my - Y[i]) * NY[i];
        const lim = W[i] - margin;
        O[i] = clamp(O[i] + (o - O[i]) * 0.6, -lim, lim);
      }
    }
  }
  const LX = new Float64Array(n), LY = new Float64Array(n), V = new Float64Array(n);
  for (let i = 0; i < n; i++) { LX[i] = lx(i); LY[i] = ly(i); }
  // Speed: what a car with refGrip can hold in each bend, then braking in time for the next one.
  const grip = CONFIG.ai.refGrip * (SURFACE[def.theme] ?? 1);
  for (let i = 0; i < n; i++) {
    const a = idx(i - 3), b = idx(i + 3), c = i;
    const ax = LX[c] - LX[a], ay = LY[c] - LY[a], bx = LX[b] - LX[c], by = LY[b] - LY[c];
    let d = Math.atan2(by, bx) - Math.atan2(ay, ax);
    d = Math.atan2(Math.sin(d), Math.cos(d));
    const len = Math.hypot(ax, ay) + Math.hypot(bx, by);
    // The two chords turn by d over about half their length (from the middle of one to the middle of the next).
    const curv = Math.abs(d) / Math.max(0.5, len / 2);  // rad per metre
    V[i] = Math.min(70, Math.sqrt(grip / Math.max(1e-4, curv)));
  }
  const brake = CONFIG.ai.refBrake * (SURFACE[def.theme] ?? 1);
  for (let pass = 0; pass < 2; pass++) {
    for (let i = n - 1; i >= 0; i--) {
      const nx = idx(i + 1), ds = Math.hypot(LX[nx] - LX[i], LY[nx] - LY[i]);
      V[i] = Math.min(V[i], Math.sqrt(V[nx] * V[nx] + 2 * brake * ds));
    }
  }

  const track = {
    id: def.id, theme: def.theme, laps: def.laps, def, n, step, length,
    X, Y, W, TX, TY, NX, NY, K, O, LX, LY, V,
    grip: SURFACE[def.theme] ?? 1,
    idx,
    /** Where a point is on the road. hint: the sample it was nearest last time (−1: search everything). */
    locate(x, y, hint = -1, out = {}) {
      let best = 0, bd = Infinity;
      const scan = (from, to) => {
        for (let k = from; k <= to; k++) {
          const i = idx(k), dx = x - X[i], dy = y - Y[i], d = dx * dx + dy * dy;
          if (d < bd) { bd = d; best = i; }
        }
      };
      if (hint >= 0) scan(hint - 14, hint + 14);
      if (hint < 0 || bd > (W[best] + 6) * (W[best] + 6)) { bd = Infinity; scan(0, n - 1); }
      let j = best, dx = x - X[j], dy = y - Y[j], along = dx * TX[j] + dy * TY[j];
      if (along < 0) { j = idx(j - 1); dx = x - X[j]; dy = y - Y[j]; along = dx * TX[j] + dy * TY[j]; }
      const f = clamp(along / step, 0, 1), j2 = idx(j + 1);
      const cx = X[j] + (X[j2] - X[j]) * f, cy = Y[j] + (Y[j2] - Y[j]) * f;
      let nx = NX[j] + (NX[j2] - NX[j]) * f, ny = NY[j] + (NY[j2] - NY[j]) * f;
      const l = Math.hypot(nx, ny); nx /= l; ny /= l;
      out.i = best; out.s = (j + f) * step;
      out.lat = (x - cx) * nx + (y - cy) * ny;
      out.nx = nx; out.ny = ny; out.tx = ny; out.ty = -nx;
      out.half = W[j] + (W[j2] - W[j]) * f;
      return out;
    },
    /** A point at distance s along the road and lat metres to the right of the middle, with the road's heading. */
    at(s, lat = 0) {
      const u = ((s % length) + length) % length / step, j = Math.floor(u) % n, f = u - Math.floor(u), j2 = idx(j + 1);
      const x = X[j] + (X[j2] - X[j]) * f, y = Y[j] + (Y[j2] - Y[j]) * f;
      const nx = NX[j] + (NX[j2] - NX[j]) * f, ny = NY[j] + (NY[j2] - NY[j]) * f;
      return { x: x + nx * lat, y: y + ny * lat, heading: Math.atan2(TY[j] + (TY[j2] - TY[j]) * f, TX[j] + (TX[j2] - TX[j]) * f), half: W[j] + (W[j2] - W[j]) * f, i: j };
    },
  };

  // 5. The grid: two by two behind the start line (s = 0), staggered.
  track.grid = [0, 1, 2, 3].map((k) => {
    const row = Math.floor(k / 2), side = k % 2 ? 1 : -1;
    const s = -(5 + row * CONFIG.race.gridRow + (side > 0 ? CONFIG.race.gridRow / 2 : 0));
    const p = track.at(s);
    return track.at(s, side * p.half * CONFIG.race.gridSide * 2);
  });
  // 6. Pickups, from where the data puts them (a share of the lap, a share of the half width).
  track.pickups = (def.pickups || []).map((p) => {
    const q = track.at(p.at * length);
    return { kind: p.kind, ...track.at(p.at * length, p.lat * q.half) };
  });
  return track;
}
