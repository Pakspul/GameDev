// The paintings on the pots, all drawn in code on a canvas. Two kinds of sheet:
//   a vessel's   x = the angle round the pot (0 .. 2π, it repeats), y = q up the wall (0 .. V.Q): see vessel.js.
//                Shapes drawn here keep their shape on the pot.
//   a dish's     x, y from -1 to 1, the dish seen from straight above, y up.
// Every painter gets a Brush `b` (the canvas in those units plus helpers), the vessel and the colours.
import { rng, hash32 } from "./rng.js";

const TAU = Math.PI * 2;

export class Brush {
  constructor(ctx, x0, y0, w, h, V, seed) {
    this.c = ctx; this.V = V; this.R = rng(seed);
    this.w = V.dish ? 2 : TAU; this.h = V.dish ? 2 : V.Q;
    ctx.save();
    ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip();
    if (V.dish) { ctx.translate(x0 + w / 2, y0 + h / 2); ctx.scale(w / 2, -h / 2); }
    else { ctx.translate(x0, y0 + h); ctx.scale(w / TAU, -h / V.Q); }
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    this.px = this.w / w;
  }
  done() { this.c.restore(); }
  /** q at a share of the pot's height (0 foot .. 1 lip). */
  y(f) { return this.V.qAt(f * this.V.height); }
  fill(col) { this.c.fillStyle = col; this.c.fillRect(-4, -4, 16, 16); }
  /** Draw something that may cross the sheet's edge: once here and once a full turn away on either side. */
  wrap(fn) {
    if (this.V.dish) return fn();
    for (const d of [0, -TAU, TAU]) { this.c.save(); this.c.translate(d, 0); fn(); this.c.restore(); }
  }
  /** At (x, y), turned by a and scaled by s. */
  at(x, y, s, a, fn) { const c = this.c; c.save(); c.translate(x, y); c.rotate(a || 0); c.scale(s, s); fn(c); c.restore(); }
  /** n times round the pot (or round the dish, at radius y). */
  round(n, y, s, fn, off = 0) {
    for (let i = 0; i < n; i++) {
      const a = ((i + off) / n) * TAU;
      if (this.V.dish) this.at(Math.sin(a) * y, Math.cos(a) * y, s, -a, (c) => fn(c, i));
      else this.wrap(() => this.at(a, y, s, 0, (c) => fn(c, i)));
    }
  }
  /** A line all the way round at height (or radius) y. */
  ring(y, w, col) {
    const c = this.c; c.strokeStyle = col; c.lineWidth = w; c.beginPath();
    if (this.V.dish) c.arc(0, 0, y, 0, TAU); else { c.moveTo(-0.5, y); c.lineTo(TAU + 0.5, y); }
    c.stroke();
  }
  band(y0, y1, col) {
    const c = this.c; c.fillStyle = col;
    if (this.V.dish) { c.beginPath(); c.arc(0, 0, y1, 0, TAU); c.arc(0, 0, y0, 0, TAU, true); c.fill(); }
    else c.fillRect(-0.1, y0, TAU + 0.2, y1 - y0);
  }
  /** A brush stroke through points, w0 wide at the start, w1 in the middle, w2 at the end. */
  stroke(pts, w0, w1, w2, col) {
    const c = this.c, line = curve(pts, 10), n = line.length - 1, L = [], R = [];
    for (let i = 0; i <= n; i++) {
      const a = line[Math.max(0, i - 1)], b = line[Math.min(n, i + 1)], t = i / n;
      const w = (t < 0.5 ? w0 + (w1 - w0) * Math.sin(t * Math.PI) : w2 + (w1 - w2) * Math.sin(t * Math.PI)) / 2;
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l;
      L.push([line[i][0] + nx * w, line[i][1] + ny * w]); R.push([line[i][0] - nx * w, line[i][1] - ny * w]);
    }
    c.fillStyle = col; poly(c, L.concat(R.reverse())); c.fill();
    c.beginPath(); c.arc(...line[0], w0 / 2, 0, TAU); c.arc(...line[n], w2 / 2, 0, TAU); c.fill();
  }
  /** Soft clouds of colour, so a glaze isn't flat. */
  cloud(col, n, r, alpha) {
    const c = this.c;
    for (let i = 0; i < n; i++) {
      const x = this.R.float() * this.w - (this.V.dish ? 1 : 0), y = this.R.float() * this.h - (this.V.dish ? 1 : 0), rr = r * (0.5 + this.R.float());
      this.wrap(() => {
        const g = c.createRadialGradient(x, y, 0, x, y, rr);
        g.addColorStop(0, rgba(col, alpha)); g.addColorStop(1, rgba(col, 0));
        c.fillStyle = g; c.fillRect(x - rr, y - rr, rr * 2, rr * 2);
      });
    }
  }
  speckle(col, n, r, alpha = 0.6) {
    const c = this.c; c.fillStyle = rgba(col, alpha);
    for (let i = 0; i < n; i++) {
      c.beginPath();
      c.arc(this.R.float() * this.w - (this.V.dish ? 1 : 0), this.R.float() * this.h - (this.V.dish ? 1 : 0), r * (0.3 + this.R.float() ** 3), 0, TAU); c.fill();
    }
  }
  /** Up the wall from colour to colour: [[0..1 of the height, colour], …]. */
  shade(stops) {
    const c = this.c;
    const g = this.V.dish ? c.createRadialGradient(0, 0, 0, 0, 0, 1) : c.createLinearGradient(0, 0, 0, this.V.Q);
    for (const [f, col] of stops) g.addColorStop(this.V.dish ? f : this.y(f) / this.V.Q, col);
    c.fillStyle = g; c.fillRect(-4, -4, 16, 16);
  }
}

export function rgba(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }
export function mix(a, b, t) {
  const p = parseInt(a.slice(1), 16), q = parseInt(b.slice(1), 16);
  return "#" + [16, 8, 0].map((s) => Math.round(((p >> s) & 255) * (1 - t) + ((q >> s) & 255) * t).toString(16).padStart(2, "0")).join("");
}
function poly(c, pts) { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); }
function curve(P, k) {
  const out = [];
  for (let i = 0; i < P.length - 1; i++) {
    const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)];
    for (let j = 0; j < k; j++) out.push([0, 1].map((x) => {
      const t = j / k, m1 = (c[x] - a[x]) / 2, m2 = (d[x] - b[x]) / 2, t2 = t * t, t3 = t2 * t;
      return (2 * t3 - 3 * t2 + 1) * b[x] + (t3 - 2 * t2 + t) * m1 + (3 * t2 - 2 * t3) * c[x] + (t3 - t2) * m2;
    }));
  }
  out.push(P[P.length - 1]);
  return out;
}
const disc = (c, x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
const hoop = (c, x, y, r, w) => { c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); };
/** A leaf (or petal) from (0,0) to (0,1), `w` wide. */
function leaf(c, w, tip = 1) { c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(w, 0.25, w * 0.8, 0.75, 0, tip); c.bezierCurveTo(-w * 0.8, 0.75, -w, 0.25, 0, 0); c.fill(); }
function path(c, pts, close) { const l = curve(close ? [...pts, pts[0]] : pts, 8); c.beginPath(); l.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); if (close) c.closePath(); }
function petals(c, n, r, w, off = 0) { for (let i = 0; i < n; i++) { c.save(); c.rotate(((i + off) / n) * TAU); c.scale(r, r); leaf(c, w); c.restore(); } }
/** A round blossom, five overlapping petals with a dent. */
function blossom(c, r, col, core, line) {
  c.fillStyle = col;
  for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU; disc(c, Math.sin(a) * r * 0.52, Math.cos(a) * r * 0.52, r * 0.47); }
  if (line) { c.strokeStyle = line; for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU; hoop(c, Math.sin(a) * r * 0.52, Math.cos(a) * r * 0.52, r * 0.45, r * 0.06); } c.fillStyle = col; disc(c, 0, 0, r * 0.5); }
  c.strokeStyle = core; c.fillStyle = core; c.lineWidth = r * 0.05;
  for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU, l = r * (i % 2 ? 0.42 : 0.55); c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.sin(a) * l, Math.cos(a) * l); c.stroke(); disc(c, Math.sin(a) * l, Math.cos(a) * l, r * 0.055); }
  disc(c, 0, 0, r * 0.12);
}
function spiral(c, r, turns, w, dir = 1) {
  c.lineWidth = w; c.beginPath();
  for (let i = 0; i <= 40; i++) { const t = i / 40, a = dir * t * turns * TAU, rr = r * (1 - t * 0.92); const x = Math.cos(a) * rr, y = Math.sin(a) * rr; i ? c.lineTo(x, y) : c.moveTo(x, y); }
  c.stroke();
}
/** Meander (Greek key) between y and y + h, n units round. */
function meander(b, y, h, n, col, w = 0.16) {
  const c = b.c, u = TAU / n;
  c.strokeStyle = col; c.lineWidth = h * w; c.lineCap = "butt"; c.lineJoin = "miter";
  for (let i = -1; i <= n; i++) {
    const x = i * u, p = [[0, 0.08], [0.86, 0.08], [0.86, 0.92], [0.22, 0.92], [0.22, 0.36], [0.6, 0.36], [0.6, 0.64], [0.42, 0.64]];
    c.beginPath(); c.moveTo(x - 0.14 * u, y + 0.08 * h); p.forEach(([a, d]) => c.lineTo(x + a * u, y + d * h)); c.stroke();
    c.beginPath(); c.moveTo(x + 0.86 * u, y + 0.08 * h); c.lineTo(x + 1.02 * u, y + 0.08 * h); c.stroke();
  }
  c.lineCap = "round"; c.lineJoin = "round";
}
/** Fine cracks in the glaze, as celadon has. */
function crackle(b, n, col, w) {
  const c = b.c, R = b.R;
  c.strokeStyle = col; c.lineWidth = w;
  for (let i = 0; i < n; i++) {
    let x = R.float() * b.w - (b.V.dish ? 1 : 0), y = R.float() * b.h - (b.V.dish ? 1 : 0), a = R.float() * TAU;
    const pts = [[x, y]];
    for (let k = 0; k < 7; k++) { a += (R.float() - 0.5) * 1.5; x += Math.cos(a) * 0.09; y += Math.sin(a) * 0.09; pts.push([x, y]); }
    b.wrap(() => { c.beginPath(); pts.forEach((p, k) => (k ? c.lineTo(...p) : c.moveTo(...p))); c.stroke(); });
  }
}

// ---- The paintings ------------------------------------------------------------------------------------------
// pal: { bg, ink, ... } with defaults per painter below (PALS): the first is the one the pot had, the others
// are for the parcels that come after the last chapter.
const P = {
  // Kyoto
  plum(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 26, 0.7, 0.28); b.speckle(p.ink, 260, 0.012, 0.45);
    const Q = b.V.Q, y0 = b.y(0.16), c = b.c;
    const branch = (x, dir) => b.wrap(() => {
      b.stroke([[x, y0], [x + 0.35 * dir, y0 + 0.3 * (Q - y0)], [x + 0.95 * dir, y0 + 0.42 * (Q - y0)], [x + 1.5 * dir, y0 + 0.72 * (Q - y0)], [x + 2.1 * dir, y0 + 0.8 * (Q - y0)]], 0.13, 0.09, 0.02, p.ink);
      b.stroke([[x + 0.5 * dir, y0 + 0.34 * (Q - y0)], [x + 0.6 * dir, y0 + 0.6 * (Q - y0)], [x + 0.45 * dir, y0 + 0.93 * (Q - y0)]], 0.06, 0.05, 0.015, p.ink);
      b.stroke([[x + 1.2 * dir, y0 + 0.56 * (Q - y0)], [x + 1.6 * dir, y0 + 0.44 * (Q - y0)], [x + 2 * dir, y0 + 0.48 * (Q - y0)]], 0.05, 0.04, 0.012, p.ink);
      for (const [dx, f, s] of [[0.42, 0.62, 0.17], [0.62, 0.8, 0.13], [0.95, 0.47, 0.19], [1.35, 0.7, 0.16], [1.62, 0.4, 0.14], [1.85, 0.8, 0.18], [0.22, 0.2, 0.15], [2.05, 0.52, 0.1], [0.48, 0.96, 0.09]])
        b.at(x + dx * dir, y0 + f * (Q - y0), s, dx * 7, (k) => blossom(k, 1, p.petal, p.core));
      c.fillStyle = p.petal; for (const [dx, f] of [[1.05, 0.62], [0.75, 0.66], [2.2, 0.84], [1.5, 0.58]]) disc(c, x + dx * dir, y0 + f * (Q - y0), 0.045);
    });
    branch(5.4, 1); branch(3.6, -1);
    b.band(b.y(0.955), Q, rgba(p.ink, 0.55));
  },
  seigaiha(b, p) {
    b.fill(p.bg);
    const n = p.n || 12, r = TAU / n / 2, c = b.c, rows = Math.ceil(b.V.Q / (r * 0.52)) + 2;
    for (let k = rows; k >= -1; k--) for (let i = -1; i <= n; i++) {
      const x = (i + (k & 1 ? 0.5 : 0)) * r * 2, y = k * r * 0.52 - r * 0.5;
      for (const [f, col] of [[1, p.ink], [0.92, p.bg], [0.74, p.ink], [0.64, p.bg], [0.45, p.ink], [0.36, p.bg], [0.18, p.ink]]) { c.fillStyle = col; disc(c, x, y, r * f); }
    }
    b.band(b.y(0.93), b.V.Q, p.ink); b.ring(b.y(0.9), 0.02, p.ink); b.cloud(p.bg, 10, 0.9, 0.12);
  },
  moon(b, p) {
    b.shade([[0, p.low], [0.4, p.mid], [1, p.top]]); b.cloud(p.top, 14, 0.9, 0.25); b.speckle("#fff6dc", 120, 0.012, 0.6);
    const c = b.c, ym = b.y(0.66);
    b.wrap(() => {
      const g = c.createRadialGradient(0.2, ym, 0.3, 0.2, ym, 0.95); g.addColorStop(0, "rgba(255,240,200,.55)"); g.addColorStop(1, "rgba(255,240,200,0)");
      c.fillStyle = g; c.fillRect(-1, ym - 1, 2.4, 2); c.fillStyle = p.moon; disc(c, 0.2, ym, 0.34);
      c.fillStyle = rgba(p.low, 0.18); disc(c, 0.1, ym + 0.08, 0.08); disc(c, 0.3, ym - 0.1, 0.055); disc(c, 0.28, ym + 0.12, 0.04);
    });
    for (let i = 0; i < 46; i++) {
      const x = b.R.float() * TAU, l = 0.5 + b.R.float() * 0.75, s = (b.R.float() - 0.35) * 0.9;
      b.wrap(() => { b.stroke([[x, -0.05], [x + s * 0.2, l * 0.5], [x + s * 0.6, l]], 0.035, 0.022, 0.006, i % 3 ? p.grass : p.grass2);
        if (i % 4 === 0) for (let k = 0; k < 7; k++) b.stroke([[x + s * (0.42 + k * 0.03), l * (0.78 + k * 0.035)], [x + s * (0.42 + k * 0.03) + 0.09, l * (0.84 + k * 0.035)]], 0.012, 0.014, 0.004, p.moon); });
    }
    // geese
    c.strokeStyle = p.grass; c.lineWidth = 0.022;
    [[2.2, 0.8, 0.12], [2.5, 0.74, 0.1], [2.8, 0.82, 0.09], [3.15, 0.72, 0.11], [4.4, 0.78, 0.1], [4.75, 0.84, 0.08]].forEach(([x, f, s]) => { const y = b.y(f); c.beginPath(); c.moveTo(x - s, y + s * 0.6); c.quadraticCurveTo(x - s * 0.4, y + s * 0.7, x, y); c.quadraticCurveTo(x + s * 0.4, y + s * 0.7, x + s, y + s * 0.6); c.stroke(); });
  },
  asanoha(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 14, 0.8, 0.3);
    const n = p.n || 10, w = TAU / n, h = w * Math.sqrt(3) / 2, c = b.c;
    c.strokeStyle = p.ink; c.lineWidth = 0.022;
    const L = (...q) => { c.beginPath(); c.moveTo(q[0], q[1]); for (let i = 2; i < q.length; i += 2) c.lineTo(q[i], q[i + 1]); c.stroke(); };
    for (let r = -1; r * h < b.V.Q + h; r++) for (let i = -1; i <= n; i++) {
      const x = (i + (r & 1 ? 0.5 : 0)) * w, y = r * h;
      L(x, y, x + w, y); L(x, y, x + w / 2, y + h); L(x + w, y, x + w / 2, y + h);
      const gx = x + w / 2, gy = y + h / 3; L(x, y, gx, gy); L(x + w, y, gx, gy); L(x + w / 2, y + h, gx, gy);
      const kx = x + w, ky = y + (h * 2) / 3; L(x + w / 2, y + h, kx, ky); L(x + (3 * w) / 2, y + h, kx, ky); L(x + w, y, kx, ky);
    }
    b.band(b.y(0.92), b.V.Q, p.ink); b.band(0, b.y(0.16), p.ink);
  },
  maple(b, p) {
    b.shade([[0, p.low], [0.55, p.bg], [1, p.bg]]); b.cloud(p.warm, 20, 0.8, 0.3); b.speckle(p.ink, 200, 0.01, 0.4);
    const Q = b.V.Q, leafM = (c) => { for (const [a, l] of [[0, 1], [0.7, 0.85], [-0.7, 0.85], [1.45, 0.62], [-1.45, 0.62], [2.2, 0.36], [-2.2, 0.36]]) { c.save(); c.rotate(a); c.scale(l, l); leaf(c, 0.24); c.restore(); } };
    const n = Math.round(Q * 11);
    for (let i = 0; i < n; i++) {
      const x = b.R.float() * TAU, y = ((i + b.R.float()) / n) * Q, s = 0.15 + b.R.float() * 0.17, a = b.R.float() * TAU, col = b.R.pick([p.a, p.a, p.b, p.d]);
      b.wrap(() => b.at(x, y, s, a, (c) => { c.fillStyle = col; leafM(c); c.strokeStyle = col; c.lineWidth = 0.05; c.beginPath(); c.moveTo(0, 0); c.lineTo(0.08, -0.5); c.stroke(); c.strokeStyle = rgba(p.bg, 0.6); c.lineWidth = 0.03; for (const [q, l] of [[0, 0.8], [0.7, 0.6], [-0.7, 0.6]]) { c.beginPath(); c.moveTo(0, 0); c.lineTo(-Math.sin(q) * l, Math.cos(q) * l); c.stroke(); } }));
    }
    b.band(b.y(0.97), Q, p.a);
  },
  enso(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 40, 0.6, 0.35); b.cloud("#000000", 20, 0.5, 0.35); b.speckle(p.warm, 700, 0.014, 0.5);
    const ym = (b.y(0.2) + b.V.Q) / 2, r = 0.46, c = b.c;
    const circle = (x) => b.wrap(() => {
      for (let k = 0; k < 26; k++) { // a dry brush: many hairs, some of which run out
        const rr = r + (k / 26 - 0.5) * 0.17, a0 = 1.9 + b.R.float() * 0.12, a1 = a0 + 5.1 + b.R.float() * 0.9 - Math.abs(k - 10) * 0.05;
        c.strokeStyle = rgba(p.ink, 0.5 + b.R.float() * 0.5); c.lineWidth = 0.012; c.beginPath(); c.arc(x, ym, rr, -a0, -a1, true); c.stroke();
      }
    });
    circle(0.1); circle(0.1 + Math.PI);
    b.stroke([[1.6, ym + 0.3], [1.72, ym - 0.05], [1.58, ym - 0.36]], 0.07, 0.04, 0.02, p.ink); b.stroke([[1.4, ym + 0.02], [1.65, ym + 0.08], [1.95, ym - 0.04]], 0.03, 0.05, 0.02, p.ink);
    b.at(1.68, ym - 0.52, 0.09, 0.05, (k) => { k.fillStyle = "#b23a26"; k.fillRect(-0.8, -0.8, 1.6, 1.6); k.fillStyle = p.ink; k.fillRect(-0.5, -0.1, 1, 0.2); k.fillRect(-0.1, -0.5, 0.2, 1); });
  },
  // Delft
  tulips(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 16, 0.6, 0.25);
    const Q = b.V.Q, c = b.c, lo = b.y(0.12), hi = b.y(0.8);
    const tulip = (k, s) => { k.fillStyle = p.pale; for (const a of [0.42, -0.42]) { k.save(); k.rotate(a); k.scale(s, s); leaf(k, 0.42); k.restore(); } k.fillStyle = p.mid; k.save(); k.scale(s, s * 1.05); leaf(k, 0.42); k.restore(); k.strokeStyle = p.ink; k.lineWidth = 0.05;
      for (const a of [0.42, -0.42, 0]) { k.save(); k.rotate(a); k.scale(s, s); k.beginPath(); k.moveTo(0, 0); k.bezierCurveTo(0.42, 0.25, 0.34, 0.75, 0, 1); k.bezierCurveTo(-0.34, 0.75, -0.42, 0.25, 0, 0); k.stroke(); k.beginPath(); k.moveTo(0, 0.15); k.lineTo(0, 0.7); k.moveTo(0.1, 0.2); k.lineTo(0.12, 0.55); k.stroke(); k.restore(); } };
    const n = 4;
    for (let i = 0; i < n; i++) { const x = (i / n) * TAU + 0.05, H = hi - lo, big = 0.5;
      b.wrap(() => {
        b.stroke([[x, lo], [x + 0.05, lo + H * 0.35], [x - 0.02, lo + H * 0.66]], 0.05, 0.035, 0.03, p.ink);
        b.at(x - 0.02, lo + H * 0.64, big, 0.03, (k) => tulip(k, 1));
        for (const d of [1, -1]) {
          b.stroke([[x, lo + H * 0.06], [x + 0.34 * d, lo + H * 0.22], [x + 0.46 * d, lo + H * 0.44]], 0.04, 0.03, 0.02, p.ink);
          b.at(x + 0.46 * d, lo + H * 0.42, 0.3, -0.25 * d, (k) => tulip(k, 1));
          b.at(x + 0.03 * d, lo + H * 0.12, 0.62, -0.95 * d, (k) => { k.fillStyle = p.mid; leaf(k, 0.17); k.strokeStyle = p.ink; k.lineWidth = 0.03; k.beginPath(); k.moveTo(0, 0.05); k.lineTo(0, 0.9); k.stroke(); });
          b.at(x + 0.02 * d, lo + H * 0.3, 0.42, -0.6 * d, (k) => { k.fillStyle = p.pale; leaf(k, 0.2); k.strokeStyle = p.ink; k.lineWidth = 0.04; k.beginPath(); k.moveTo(0, 0.05); k.lineTo(0, 0.85); k.stroke(); });
        }
        b.at(x + Math.PI / n, lo + H * 0.78, 0.13, 0, (k) => blossom(k, 1, p.mid, p.bg, p.ink)); b.at(x + Math.PI / n, lo + H * 0.12, 0.1, 0, (k) => blossom(k, 1, p.pale, p.ink, p.ink));
      });
    }
    b.band(0, lo * 0.6, p.ink); b.ring(lo * 0.82, 0.02, p.ink);
    b.band(b.y(0.84), Q, p.mid); b.ring(b.y(0.835), 0.03, p.ink); b.ring(b.y(0.975), 0.05, p.ink);
    b.round(16, (b.y(0.84) + b.y(0.97)) / 2, 0.11, (k) => { k.fillStyle = p.bg; petals(k, 4, 0.9, 0.35); k.fillStyle = p.ink; disc(k, 0, 0, 0.2); });
  },
  windmill(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 12, 0.5, 0.25); const c = b.c;
    delftRim(b, p, 0.72);
    c.save(); c.beginPath(); c.arc(0, 0, 0.66, 0, TAU); c.clip();
    c.fillStyle = rgba(p.pale, 0.55); c.fillRect(-1, -0.18, 2, 1);
    for (const [x, y, s] of [[-0.4, 0.34, 0.15], [0.42, 0.42, 0.12], [-0.12, 0.52, 0.1], [0.3, 0.18, 0.09]]) { c.fillStyle = p.bg; disc(c, x, y, s); disc(c, x + s, y - 0.02, s * 0.75); disc(c, x - s * 0.9, y - 0.03, s * 0.6); c.fillRect(x - s * 1.4, y - s * 0.75, s * 3, s * 0.5); }
    c.fillStyle = p.mid; c.fillRect(-1, -0.7, 2, 0.5); c.fillStyle = p.bg; for (let i = 0; i < 20; i++) c.fillRect(-0.6 + b.R.float() * 1.1, -0.62 + b.R.float() * 0.28, 0.1 + b.R.float() * 0.15, 0.012);
    c.fillStyle = p.ink; path(c, [[-0.7, -0.2], [-0.3, -0.17], [0.1, -0.2], [0.5, -0.16], [0.8, -0.2], [0.8, -0.27], [0, -0.28], [-0.7, -0.27]], true); c.fill();
    // the mill
    c.fillStyle = p.bg; poly(c, [[-0.17, -0.2], [0.17, -0.2], [0.09, 0.22], [-0.09, 0.22]]); c.fill(); c.strokeStyle = p.ink; c.lineWidth = 0.014; c.stroke();
    c.fillStyle = p.ink; poly(c, [[-0.11, 0.21], [0.11, 0.21], [0.05, 0.33], [-0.05, 0.33]]); c.fill(); c.fillRect(-0.04, -0.2, 0.08, 0.12); c.fillRect(-0.23, -0.05, 0.46, 0.022);
    for (let k = 0; k < 9; k++) c.fillRect(-0.22 + k * 0.053, -0.09, 0.008, 0.05);
    for (const y of [0.02, 0.1]) for (let k = -1; k <= 1; k++) c.fillRect(k * 0.05 - 0.012, y, 0.024, 0.035);
    for (let i = 0; i < 4; i++) b.at(0, 0.24, 1, 0.5 + (i * Math.PI) / 2, (k) => { k.fillStyle = p.ink; k.fillRect(-0.009, 0, 0.018, 0.42); k.fillStyle = p.pale; k.fillRect(0.009, 0.08, 0.085, 0.33); k.strokeStyle = p.ink; k.lineWidth = 0.007; for (let q = 0; q <= 6; q++) { k.beginPath(); k.moveTo(0, 0.08 + q * 0.055); k.lineTo(0.094, 0.08 + q * 0.055); k.stroke(); } k.beginPath(); k.moveTo(0.05, 0.08); k.lineTo(0.05, 0.41); k.moveTo(0.094, 0.08); k.lineTo(0.094, 0.41); k.stroke(); });
    c.fillStyle = p.ink; disc(c, 0, 0.24, 0.022);
    // trees, a church, a boat, birds
    for (const [x, s] of [[-0.5, 0.11], [-0.4, 0.08], [0.46, 0.1], [0.56, 0.07]]) { c.fillStyle = p.mid; disc(c, x, -0.1, s); disc(c, x + s * 0.6, -0.13, s * 0.7); c.fillStyle = p.ink; c.fillRect(x - 0.008, -0.2, 0.016, 0.1); c.fillStyle = rgba(p.ink, 0.5); disc(c, x - s * 0.2, -0.13, s * 0.4); }
    c.fillStyle = p.ink; poly(c, [[0.28, -0.2], [0.33, -0.2], [0.33, -0.05], [0.305, 0.08], [0.28, -0.05]]); c.fill(); poly(c, [[0.33, -0.2], [0.4, -0.2], [0.4, -0.13], [0.365, -0.09], [0.33, -0.13]]); c.fill();
    c.fillStyle = p.ink; path(c, [[-0.45, -0.4], [-0.15, -0.4], [-0.2, -0.46], [-0.4, -0.46]], true); c.fill(); c.fillStyle = p.bg; poly(c, [[-0.3, -0.38], [-0.3, -0.1], [-0.14, -0.36]]); c.fill(); c.strokeStyle = p.ink; c.lineWidth = 0.01; c.stroke();
    c.lineWidth = 0.012; for (const [x, y] of [[-0.3, 0.2], [-0.22, 0.26], [0.2, 0.5]]) { c.beginPath(); c.arc(x - 0.03, y - 0.02, 0.035, 0.4, 2.4); c.stroke(); c.beginPath(); c.arc(x + 0.03, y - 0.02, 0.035, 0.7, 2.7); c.stroke(); }
    c.restore(); b.ring(0.665, 0.018, p.ink); b.ring(0.695, 0.008, p.ink);
  },
  ship(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 18, 0.6, 0.25); const c = b.c, Q = b.V.Q, sea = b.y(0.3), H = b.y(0.82) - sea;
    c.fillStyle = p.pale; c.fillRect(-1, b.y(0.12), 9, sea - b.y(0.12));
    for (let r = 0; r < 4; r++) { const n = 14, y = sea - r * (sea - b.y(0.12)) * 0.25; c.strokeStyle = r % 2 ? p.mid : p.ink; c.lineWidth = 0.028; for (let i = -1; i <= n; i++) { const x = ((i + (r & 1 ? 0.5 : 0)) / n) * TAU; c.beginPath(); c.arc(x, y - 0.03, 0.16, 0.5, 2.64); c.stroke(); } }
    const ship = (x, s) => b.wrap(() => b.at(x, sea - 0.02, s, 0, (k) => {
      k.fillStyle = p.ink; path(k, [[-0.8, 0.36], [-0.62, 0.02], [0, -0.08], [0.6, 0.02], [0.86, 0.42], [0.62, 0.3], [0, 0.18], [-0.5, 0.24]], true); k.fill();
      k.fillStyle = p.bg; for (let i = 0; i < 6; i++) k.fillRect(-0.5 + i * 0.18, 0.06, 0.07, 0.06);
      k.fillStyle = p.ink; for (const [mx, h] of [[-0.42, 1.25], [0.05, 1.6], [0.5, 1.2]]) k.fillRect(mx - 0.018, 0.1, 0.036, h);
      const sail = (mx, y, w, h) => { k.fillStyle = p.pale; k.strokeStyle = p.ink; k.lineWidth = 0.03; path(k, [[mx - w, y], [mx - w * 1.1, y + h * 0.5], [mx - w * 0.8, y + h], [mx + w * 0.8, y + h], [mx + w * 1.25, y + h * 0.5], [mx + w, y]], true); k.fill(); k.stroke(); k.beginPath(); k.moveTo(mx - w * 0.3, y + h * 0.15); k.quadraticCurveTo(mx, y + h * 0.5, mx - w * 0.2, y + h * 0.9); k.moveTo(mx + w * 0.4, y + h * 0.15); k.quadraticCurveTo(mx + w * 0.7, y + h * 0.5, mx + w * 0.4, y + h * 0.9); k.stroke(); };
      sail(-0.42, 0.36, 0.19, 0.4); sail(-0.42, 0.82, 0.14, 0.32); sail(0.05, 0.36, 0.24, 0.5); sail(0.05, 0.94, 0.18, 0.4); sail(0.5, 0.36, 0.19, 0.38); sail(0.5, 0.8, 0.13, 0.3);
      k.fillStyle = p.mid; for (const [mx, h] of [[-0.42, 1.33], [0.05, 1.68], [0.5, 1.28]]) { k.beginPath(); k.moveTo(mx, h); k.quadraticCurveTo(mx + 0.15, h + 0.1, mx + 0.32, h); k.quadraticCurveTo(mx + 0.15, h - 0.05, mx, h - 0.08); k.fill(); }
    }));
    ship(0.1, H * 0.58); ship(0.1 + Math.PI, H * 0.58); for (const x of [1.67, 4.81]) ship(x, H * 0.32);
    for (const [x, f] of [[1.3, 0.72], [1.95, 0.78], [4.4, 0.75], [5.1, 0.7]]) { const y = b.y(f); c.strokeStyle = p.ink; c.lineWidth = 0.02; c.beginPath(); c.arc(x - 0.06, y, 0.065, 0.4, 2.4); c.stroke(); c.beginPath(); c.arc(x + 0.06, y, 0.065, 0.7, 2.7); c.stroke(); }
    b.band(0, b.y(0.1), p.ink); b.band(b.y(0.87), Q, p.ink); b.ring(b.y(0.845), 0.02, p.ink);
    b.round(20, (b.y(0.87) + Q) / 2, 0.09, (k) => { k.fillStyle = p.bg; petals(k, 4, 1, 0.4); });
  },
  tiles(b, p) {
    b.fill(p.bg); const n = p.n || 8, w = TAU / n, c = b.c, y0 = b.y(0.08);
    for (let r = 0; y0 + r * w < b.V.Q; r++) for (let i = 0; i < n; i++) {
      const x = (i + 0.5) * w, y = y0 + (r + 0.5) * w, what = (i * 3 + r * 2) % 4;
      c.fillStyle = b.R.chance(0.4) ? mix(p.bg, p.pale, 0.25) : p.bg; c.fillRect(i * w, y0 + r * w, w, w);
      for (const [sx, sy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) b.at(x + sx * w * 0.5, y + sy * w * 0.5, w * 0.24, 0, (k) => { k.scale(-sx, -sy); k.strokeStyle = p.ink; k.fillStyle = p.mid; k.lineWidth = 0.13; k.beginPath(); k.moveTo(0.95, 0.1); k.quadraticCurveTo(0.25, 0.25, 0.1, 0.95); k.stroke(); disc(k, 0.5, 0.5, 0.16); k.beginPath(); k.arc(0.95, 0.25, 0.14, 0, 5); k.arc(0.25, 0.95, 0.14, 0, 5); k.stroke(); });
      b.at(x, y, w * 0.3, 0, (k) => {
        if (what === 0) { k.strokeStyle = p.ink; k.lineWidth = 0.08; k.beginPath(); k.moveTo(0, -0.8); k.lineTo(0, 0.1); k.stroke(); k.fillStyle = p.mid; for (const a of [0.45, -0.45, 0]) { k.save(); k.translate(0, 0.05); k.rotate(a); k.scale(0.85, 0.85); leaf(k, 0.36); k.stroke(); k.restore(); } k.fillStyle = p.ink; for (const d of [1, -1]) { k.save(); k.translate(0, -0.7); k.rotate(-0.8 * d); k.scale(0.75, 0.75); leaf(k, 0.18); k.restore(); } }
        else if (what === 1) { blossom(k, 0.85, p.mid, p.bg, p.ink); }
        else if (what === 2) { k.fillStyle = p.ink; path(k, [[-0.8, -0.1], [-0.5, -0.45], [0.5, -0.45], [0.8, -0.1]], true); k.fill(); k.fillRect(-0.04, -0.2, 0.08, 1); k.fillStyle = p.mid; poly(k, [[0.08, -0.05], [0.08, 0.75], [0.62, -0.05]]); k.fill(); poly(k, [[-0.08, -0.05], [-0.08, 0.6], [-0.5, -0.05]]); k.fill(); }
        else { k.fillStyle = p.mid; path(k, [[-0.75, 0], [-0.2, 0.36], [0.4, 0.12], [0.8, 0.36], [0.72, 0], [0.8, -0.36], [0.4, -0.12], [-0.2, -0.36]], true); k.fill(); k.strokeStyle = p.ink; k.lineWidth = 0.07; k.stroke(); k.fillStyle = p.ink; disc(k, -0.45, 0.08, 0.07); k.beginPath(); k.arc(-0.45, 0, 0.32, -1, 1); k.stroke(); }
      });
    }
    c.strokeStyle = rgba(p.ink, 0.35); c.lineWidth = 0.016;
    for (let i = 0; i <= n; i++) { c.beginPath(); c.moveTo(i * w, y0); c.lineTo(i * w, b.V.Q); c.stroke(); }
    for (let r = 0; y0 + r * w < b.V.Q; r++) b.ring(y0 + r * w, 0.016, rgba(p.ink, 0.35));
    b.band(0, y0, p.ink); b.band(b.y(0.965), b.V.Q, p.ink);
  },
  lace(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 14, 0.6, 0.2); const c = b.c, V = b.V, n = 8;
    const drape = (y, h, up) => b.round(n, y, 1, (k) => { k.scale(TAU / n / 2, up ? h : -h); k.fillStyle = p.ink; k.beginPath(); k.moveTo(-1, 0); k.bezierCurveTo(-0.85, 0.5, -0.45, 0.45, -0.4, 0.7); k.bezierCurveTo(-0.3, 1, 0.3, 1, 0.4, 0.7); k.bezierCurveTo(0.45, 0.45, 0.85, 0.5, 1, 0); k.fill(); k.fillStyle = p.bg; for (const [x, yy, s] of [[0, 0.55, 0.22], [-0.38, 0.3, 0.12], [0.38, 0.3, 0.12]]) { k.save(); k.translate(x, yy); k.scale(s, s); petals(k, 6, 1, 0.3); k.restore(); } k.strokeStyle = p.mid; k.lineWidth = 0.05; k.beginPath(); k.moveTo(-1, 0.12); k.bezierCurveTo(-0.7, 0.75, -0.5, 0.6, -0.42, 0.86); k.bezierCurveTo(-0.3, 1.14, 0.3, 1.14, 0.42, 0.86); k.bezierCurveTo(0.5, 0.6, 0.7, 0.75, 1, 0.12); k.stroke(); });
    drape(b.y(0.9), 0.62, false); drape(b.y(0.2), 0.55, true); b.band(b.y(0.9), V.Q, p.ink); b.band(0, b.y(0.2), p.ink); b.band(b.y(0.925), b.y(0.95), p.bg); b.band(b.y(0.1), b.y(0.125), p.bg);
    const ym = (b.y(0.2) + b.y(0.9)) / 2 + 0.02;
    b.round(n, ym, 0.3, (k) => { k.fillStyle = p.mid; petals(k, 8, 0.95, 0.2); k.fillStyle = p.ink; petals(k, 8, 0.6, 0.16, 0.5); k.fillStyle = p.bg; disc(k, 0, 0, 0.17); k.fillStyle = p.ink; disc(k, 0, 0, 0.09); }, 0.5);
    b.round(n, ym, 0.24, (k) => { k.strokeStyle = p.ink; k.fillStyle = p.ink; for (const s of [1, -1]) { k.save(); k.scale(s, 1); k.translate(0.05, 0.3); spiral(k, 0.42, 1.4, 0.09); k.restore(); k.save(); k.scale(s, -1); k.translate(0.05, 0.3); spiral(k, 0.42, 1.4, 0.09); k.restore(); } disc(k, 0, 0.95, 0.1); disc(k, 0, -0.95, 0.1); });
  },
  herring(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 14, 0.5, 0.3); const fish = (k) => { k.fillStyle = p.mid; path(k, [[-0.9, 0], [-0.4, 0.26], [0.3, 0.17], [0.62, 0.05], [0.95, 0.27], [0.86, 0], [0.95, -0.27], [0.62, -0.05], [0.3, -0.17], [-0.4, -0.26]], true); k.fill(); k.strokeStyle = p.ink; k.lineWidth = 0.045; k.stroke(); k.fillStyle = p.bg; disc(k, -0.64, 0.06, 0.07); k.fillStyle = p.ink; disc(k, -0.64, 0.06, 0.04); k.beginPath(); k.arc(-0.62, 0, 0.2, -1.1, 1.1); k.stroke(); k.lineWidth = 0.03; for (let i = 0; i < 4; i++) for (const y of [-0.08, 0.06]) { k.beginPath(); k.arc(-0.28 + i * 0.18, y, 0.075, -1.2, 1.2); k.stroke(); } k.fillStyle = p.ink; poly(k, [[-0.1, 0.24], [0.15, 0.4], [0.18, 0.2]]); k.fill(); };
    const c = b.c;
    b.round(9, 0.5, 0.2, (k) => { k.rotate(0.12); fish(k); }); b.round(5, 0.21, 0.13, (k) => { k.rotate(0.12); fish(k); }, 0.4);
    for (const r of [0.34, 0.37]) b.ring(r, 0.008, p.ink);
    c.strokeStyle = p.mid; b.round(24, 0.7, 0.07, (k) => { k.lineWidth = 0.22; k.beginPath(); k.arc(0, -0.6, 1, 0.4, 2.7); k.stroke(); });
    b.ring(0.76, 0.012, p.ink); b.band(0.8, 1.05, p.ink); b.round(18, 0.89, 0.06, (k) => { k.fillStyle = p.bg; petals(k, 4, 1, 0.4); }); b.band(0.965, 1.05, p.mid);
  },
  // The Aegean
  octopus(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 24, 0.7, 0.35); b.speckle(p.ink, 160, 0.012, 0.3); const ym = b.y(0.62), c = b.c;
    const octo = (x) => b.wrap(() => {
      const arm = (pts, dx) => { b.stroke(pts.map(([a, d]) => [x + a * dx, ym + d]), 0.16, 0.1, 0.02, p.ink); const l = curve(pts, 9); for (let i = 4; i < l.length - 4; i += 3) { c.fillStyle = p.bg; disc(c, x + l[i][0] * dx, ym + l[i][1], 0.024 * (1 - i / l.length) + 0.009); } };
      for (const s of [1, -1]) {
        arm([[0.1, -0.1], [0.5, -0.05], [0.86, 0.22], [0.98, 0.56], [0.74, 0.7], [0.62, 0.5], [0.76, 0.42]], s);
        arm([[0.1, -0.18], [0.6, -0.26], [1.08, -0.1], [1.36, 0.2], [1.3, 0.5], [1.12, 0.42], [1.16, 0.28]], s);
        arm([[0.08, -0.22], [0.5, -0.5], [1.0, -0.52], [1.3, -0.3], [1.42, -0.52], [1.24, -0.66], [1.16, -0.54]], s);
        arm([[0.04, -0.24], [0.2, -0.6], [0.55, -0.82], [0.86, -0.76], [0.8, -0.62], [0.68, -0.68]], s);
      }
      c.fillStyle = p.ink; path(c, [[x, ym + 0.62], [x + 0.25, ym + 0.42], [x + 0.2, ym + 0.05], [x + 0.17, ym - 0.22], [x - 0.17, ym - 0.22], [x - 0.2, ym + 0.05], [x - 0.25, ym + 0.42]], true); c.fill();
      for (const s of [1, -1]) { c.fillStyle = p.bg; disc(c, x + 0.11 * s, ym + 0.02, 0.095); c.fillStyle = p.ink; disc(c, x + 0.11 * s, ym + 0.02, 0.06); c.fillStyle = p.bg; disc(c, x + 0.11 * s, ym + 0.02, 0.025); }
    });
    octo(0.05); octo(0.05 + Math.PI);
    for (let i = 0; i < 26; i++) { const x = b.R.float() * TAU, y = b.y(0.12) + b.R.float() * (b.y(0.9) - b.y(0.12)); let far = 9; for (const o of [0.05, 0.05 + Math.PI, 0.05 + TAU]) far = Math.min(far, Math.abs(x - o)); if (far > 1.42) b.at(x, y, 0.07, b.R.float() * 6, (k) => { k.fillStyle = p.ink; for (let j = 0; j < 6; j++) { k.save(); k.rotate(j * 1.05); leaf(k, 0.24); k.restore(); } }); }
    b.band(0, b.y(0.1), p.ink); b.ring(b.y(0.13), 0.03, p.ink); b.band(b.y(0.93), b.V.Q, p.ink); b.ring(b.y(0.905), 0.03, p.ink);
  },
  meander(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 24, 0.7, 0.3); const V = b.V, c = b.c;
    b.band(0, b.y(0.09), p.ink); b.round(18, b.y(0.09), 1, (k) => { k.fillStyle = p.ink; k.beginPath(); k.moveTo(-0.12, 0); k.lineTo(0, b.y(0.26) - b.y(0.09)); k.lineTo(0.12, 0); k.fill(); });
    b.ring(b.y(0.28), 0.04, p.ink); b.ring(b.y(0.31), 0.02, p.ink);
    // runners on the belly
    const y0 = b.y(0.33), H = b.y(0.6) - y0, L = (k, w, ...q) => { k.lineWidth = w; k.beginPath(); k.moveTo(q[0], q[1]); for (let i = 2; i < q.length; i += 2) k.lineTo(q[i], q[i + 1]); k.stroke(); };
    b.round(7, y0, H / 1.05, (k) => { k.strokeStyle = p.ink; k.fillStyle = p.ink; path(k, [[-0.1, 0.42], [-0.08, 0.72], [0.12, 0.74], [0.08, 0.42]], true); k.fill(); disc(k, 0.09, 0.88, 0.09); k.beginPath(); k.moveTo(0.14, 0.92); k.lineTo(0.22, 0.86); k.lineTo(0.14, 0.82); k.fill();
      L(k, 0.1, 0, 0.44, 0.26, 0.34, 0.16, 0.06, 0.26, 0.03); L(k, 0.1, -0.03, 0.44, -0.16, 0.22, -0.42, 0.24, -0.46, 0.17); L(k, 0.06, 0.05, 0.68, 0.28, 0.56, 0.4, 0.72); L(k, 0.06, -0.04, 0.68, -0.26, 0.6, -0.28, 0.42); L(k, 0.022, -0.36, 0.82, 0.42, 0.72); });
    b.ring(b.y(0.62), 0.03, p.ink);
    const a = b.y(0.64), z = b.y(0.77); b.band(a, z, p.ink); meander(b, a + (z - a) * 0.14, (z - a) * 0.72, Math.round(TAU / ((z - a) * 1.0)), p.bg);
    b.band(b.y(0.79), V.Q, p.ink); const y1 = b.y(0.8), y2 = b.y(0.95); b.round(12, y1 + 0.08, (y2 - y1) * 0.8, (k) => { k.fillStyle = p.bg; for (const r of [0, 0.42, -0.42, 0.85, -0.85]) { k.save(); k.rotate(r); k.scale(0.8, 1 - Math.abs(r) * 0.35); leaf(k, 0.13); k.restore(); } });
    b.ring(b.y(0.97), 0.05, p.bg);
  },
  olive(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 24, 0.7, 0.3); const V = b.V, ys = b.y(0.3), H = b.y(0.8) - ys, c = b.c;
    b.band(0, b.y(0.12), p.ink); b.ring(b.y(0.15), 0.03, p.ink); b.ring(b.y(0.24), 0.02, p.ink); b.round(26, b.y(0.195), 0.05, (k) => { k.fillStyle = p.ink; disc(k, 0, 0, 0.8); });
    const n = 3, W = TAU / n;
    b.round(n, ys, 1, (k) => {
      b.stroke([[-W * 0.45, H * 0.12], [-W * 0.2, H * 0.5], [W * 0.1, H * 0.62], [W * 0.42, H * 0.95]], 0.06, 0.045, 0.015, p.ink);
      const l = curve([[-W * 0.45, H * 0.12], [-W * 0.2, H * 0.5], [W * 0.1, H * 0.62], [W * 0.42, H * 0.95]], 12);
      for (let i = 2; i < l.length; i += 3) for (const s of [1, -1]) { const d = Math.atan2(l[Math.min(i + 1, l.length - 1)][1] - l[i - 1][1], l[Math.min(i + 1, l.length - 1)][0] - l[i - 1][0]); b.at(l[i][0], l[i][1], 0.34, d - Math.PI / 2 + s * 0.75, (q) => { q.fillStyle = p.leaf; leaf(q, 0.17); q.strokeStyle = p.ink; q.lineWidth = 0.04; q.beginPath(); q.moveTo(0, 0); q.lineTo(0, 0.85); q.stroke(); }); if (i % 6 === 2) { const ox = l[i][0] + s * 0.1, oy = l[i][1] - 0.16; c.strokeStyle = p.ink; c.lineWidth = 0.015; c.beginPath(); c.moveTo(l[i][0], l[i][1]); c.lineTo(ox, oy); c.stroke(); c.fillStyle = p.ink; c.beginPath(); c.ellipse(ox, oy - 0.06, 0.055, 0.075, 0, 0, TAU); c.fill(); c.fillStyle = rgba(p.bg, 0.7); disc(c, ox - 0.015, oy - 0.035, 0.014); } }
    });
    const a = b.y(0.84), z = b.y(0.95); b.band(b.y(0.82), V.Q, p.ink); meander(b, a, z - a, Math.round(TAU / ((z - a) * 1.05)), p.bg);
  },
  dolphins(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 16, 0.8, 0.3); const V = b.V, c = b.c, yw = b.y(0.3), y2 = b.y(0.78);
    const scroll = (y, s, n, col, up) => b.round(n, y, s, (k) => { if (!up) k.scale(1, -1); const w = TAU / n / s; k.strokeStyle = col; k.fillStyle = col; k.beginPath(); k.moveTo(-w / 2, -0.4); k.quadraticCurveTo(-w * 0.1, -0.3, 0.06, 0.55); k.arc(0.02, 0.32, 0.36, 1.4, -1.2, false); k.quadraticCurveTo(w * 0.3, -0.05, w / 2, -0.4); k.fill(); k.fillStyle = up ? p.bg : p.bg; disc(k, 0.02, 0.3, 0.2); k.fillStyle = col; disc(k, 0.04, 0.27, 0.11); });
    b.band(0, yw - 0.06, p.ink); scroll(yw, 0.22, 15, p.ink, true); b.band(b.y(0.84), V.Q, p.ink); scroll(b.y(0.84) - 0.02, 0.18, 17, p.ink, false);
    b.round(5, (yw + y2) / 2 + 0.12, 0.46, (k, i) => { k.rotate(i % 2 ? 0.3 : -0.28); k.fillStyle = p.sea; path(k, [[-1, -0.04], [-0.78, 0.12], [-0.3, 0.34], [0.25, 0.26], [0.7, -0.02], [1.02, 0.2], [0.94, -0.1], [1.0, -0.36], [0.68, -0.14], [0.2, 0.02], [-0.4, -0.04]], true); k.fill(); poly(k, [[-0.1, 0.3], [0.16, 0.56], [0.2, 0.26]]); k.fill(); poly(k, [[-0.35, 0.02], [-0.22, -0.26], [-0.12, 0.05]]); k.fill(); k.fillStyle = p.bg; path(k, [[-0.86, 0], [-0.3, 0.1], [0.3, 0.1], [0.55, 0.0], [0.2, 0.05], [-0.4, 0.0]], true); k.fill(); disc(k, -0.62, 0.12, 0.05); k.fillStyle = p.ink; disc(k, -0.62, 0.12, 0.025); });
  },
  owl(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 20, 0.7, 0.3); const V = b.V, c = b.c, ym = b.y(0.5);
    b.round(4, ym + 0.02, 0.42, (k) => {
      k.fillStyle = p.ink; path(k, [[-0.42, 0.7], [0, 0.78], [0.42, 0.7], [0.5, 0.2], [0.36, -0.5], [0.1, -0.86], [-0.1, -0.86], [-0.36, -0.5], [-0.5, 0.2]], true); k.fill(); poly(k, [[-0.42, 0.66], [-0.46, 0.92], [-0.18, 0.74]]); k.fill(); poly(k, [[0.42, 0.66], [0.46, 0.92], [0.18, 0.74]]); k.fill();
      for (const s of [1, -1]) { k.fillStyle = p.bg; disc(k, 0.2 * s, 0.46, 0.18); k.fillStyle = p.ink; disc(k, 0.2 * s, 0.46, 0.11); k.fillStyle = p.bg; disc(k, 0.22 * s, 0.49, 0.04); }
      k.fillStyle = p.bg; poly(k, [[-0.07, 0.36], [0.07, 0.36], [0, 0.18]]); k.fill(); for (let r = 0; r < 4; r++) for (let i = -2; i <= 2; i++) if (Math.abs(i) + r < 5) { k.save(); k.translate(i * 0.13 + (r % 2 ? 0.065 : 0), 0.05 - r * 0.17); k.rotate(Math.PI); k.scale(0.12, 0.12); leaf(k, 0.4); k.restore(); }
      k.strokeStyle = p.ink; k.lineWidth = 0.06; for (const s of [1, -1]) { k.beginPath(); k.moveTo(0.12 * s, -0.8); k.lineTo(0.14 * s, -1.02); k.stroke(); }
    });
    b.round(4, ym - 0.05, 0.3, (k) => { b.stroke([[0, -1.1], [0.06, 0], [0, 1.1]], 0.05, 0.05, 0.02, p.ink); for (let i = 0; i < 6; i++) for (const s of [1, -1]) b.at(0.03, -0.8 + i * 0.34, 0.5, s * -0.9, (q) => { q.fillStyle = p.leaf || p.ink; leaf(q, 0.17); }); }, 0.5);
    b.band(0, b.y(0.12), p.ink); b.ring(b.y(0.15), 0.025, p.ink); const a = b.y(0.86), z = V.Q - 0.02; b.band(b.y(0.84), V.Q, p.ink); meander(b, a + 0.01, (z - a) * 0.85, Math.round(TAU / ((z - a) * 0.9)), p.bg);
  },
  labyrinth(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 20, 0.5, 0.35); const c = b.c, R = 0.7, n = 8, d = (R - 0.12) / n;
    // the classical seven-ring labyrinth, drawn as rings with gaps and turning walls
    c.strokeStyle = p.ink; c.lineWidth = d * 0.42; c.lineCap = "butt";
    const gaps = [[4.4, 5.0], [1.2, 1.7], [4.0, 4.5], [0.2, 0.75], [2.6, 3.2], [5.2, 5.8], [1.7, 2.3], [4.42, 4.98]];
    for (let i = 0; i < n; i++) { const r = R - i * d, [g0, g1] = gaps[i], x = i < 4 ? 1 : 1.35; c.beginPath(); c.arc(0, 0, r, g1 * 1, g0 + TAU - (x - 1) * 0.3); c.stroke(); if (i < n - 1) for (const a of [g1 + 0.02]) { c.beginPath(); c.moveTo(Math.cos(a) * r, Math.sin(a) * r); c.lineTo(Math.cos(a) * (r - d), Math.sin(a) * (r - d)); c.stroke(); } }
    c.lineCap = "round"; c.fillStyle = p.red; disc(c, 0, 0, 0.1); b.at(0, 0.01, 0.07, 0, (k) => { k.fillStyle = p.bg; path(k, [[-0.5, 0.6], [0.5, 0.6], [0.3, -0.2], [0, -0.8], [-0.3, -0.2]], true); k.fill(); k.strokeStyle = p.bg; k.lineWidth = 0.22; k.beginPath(); k.moveTo(-0.4, 0.5); k.quadraticCurveTo(-1, 0.6, -0.95, 1.1); k.moveTo(0.4, 0.5); k.quadraticCurveTo(1, 0.6, 0.95, 1.1); k.stroke(); });
    b.band(0.765, 1.05, p.ink); b.round(30, 0.86, 0.06, (k, i) => { k.fillStyle = i % 2 ? p.bg : p.red; poly(k, [[0, 1], [0.8, 0], [0, -1], [-0.8, 0]]); k.fill(); }); b.ring(0.95, 0.018, p.bg);
  },
  // Jingdezhen
  lotus(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 18, 0.7, 0.3); const V = b.V, c = b.c, lo = b.y(0.2), hi = b.y(0.84), rows = Math.max(1, Math.round((hi - lo) / 1.15)), h = (hi - lo) / rows, n = 4;
    for (let r = 0; r < rows; r++) { const y = lo + (r + 0.5) * h; c.strokeStyle = p.ink; c.lineWidth = 0.035; c.beginPath(); for (let i = -4; i <= 104; i++) { const x = (i / 100) * TAU, yy = y + Math.sin((x * n) / 2 + r * 1.57) * h * 0.3; i === -4 ? c.moveTo(x, yy) : c.lineTo(x, yy); } c.stroke();
      b.round(n, y, 1, (k, i) => { const up = i % 2 ? 1 : -1; k.translate(0, up * -h * 0.02); k.scale(0.36, 0.36); k.fillStyle = p.pale; petals(k, 9, 1.0, 0.24, 0.5); k.fillStyle = p.mid; petals(k, 9, 0.8, 0.22); k.strokeStyle = p.ink; k.lineWidth = 0.035; for (let q = 0; q < 9; q++) { k.save(); k.rotate((q / 9) * TAU); k.scale(0.8, 0.8); k.beginPath(); k.moveTo(0, 0.1); k.bezierCurveTo(0.22, 0.25, 0.18, 0.75, 0, 1); k.bezierCurveTo(-0.18, 0.75, -0.22, 0.25, 0, 0.1); k.stroke(); k.restore(); } k.fillStyle = p.bg; disc(k, 0, 0, 0.26); k.strokeStyle = p.ink; hoop(k, 0, 0, 0.26, 0.05); k.fillStyle = p.ink; for (let q = 0; q < 6; q++) disc(k, Math.cos(q * 1.05) * 0.14, Math.sin(q * 1.05) * 0.14, 0.035); disc(k, 0, 0, 0.04); }, 0.25 + (r % 2 ? 0.5 : 0));
      b.round(n * 2, y, 0.24, (k, i) => { const s = i % 2 ? 1 : -1; k.scale(1, s); k.strokeStyle = p.ink; k.save(); k.translate(0.1, 0.55); spiral(k, 0.5, 1.3, 0.1); k.restore(); k.fillStyle = p.mid; for (const a of [-0.6, 0.5, 2.4]) { k.save(); k.rotate(a); k.scale(0.75, 0.75); leaf(k, 0.24); k.restore(); } }, 0.5);
    }
    b.band(0, b.y(0.03), p.ink); b.round(14, b.y(0.03), b.y(0.18) - b.y(0.03), (k) => { const w = TAU / 14 / (b.y(0.18) - b.y(0.03)) / 2; k.fillStyle = p.mid; k.strokeStyle = p.ink; k.lineWidth = 0.07; k.beginPath(); k.moveTo(-w * 0.9, 0); k.lineTo(-w * 0.9, 0.55); k.quadraticCurveTo(-w * 0.7, 0.9, 0, 1); k.quadraticCurveTo(w * 0.7, 0.9, w * 0.9, 0.55); k.lineTo(w * 0.9, 0); k.fill(); k.stroke(); k.fillStyle = p.bg; disc(k, 0, 0.45, w * 0.35); });
    b.ring(b.y(0.86), 0.04, p.ink); b.band(b.y(0.9), V.Q, p.mid); b.ring(b.y(0.9), 0.03, p.ink); b.ring(b.y(0.985), 0.05, p.ink);
  },
  koi(b, p) {
    b.shade([[0, p.deep], [0.62, p.water], [0.74, p.bg], [1, p.bg]]); const c = b.c;
    c.strokeStyle = rgba("#ffffff", 0.35); for (let i = 0; i < 26; i++) { const a = b.R.float() * TAU, r = 0.12 + b.R.float() * 0.5; c.lineWidth = 0.007; c.beginPath(); c.arc(Math.cos(a) * r, Math.sin(a) * r, 0.05 + b.R.float() * 0.06, 0.3, 2.6); c.stroke(); }
    const koi = (x, y, s, a, body, patch) => b.at(x, y, s, a, (k) => {
      k.fillStyle = rgba("#0a2030", 0.22); k.save(); k.translate(0.07, -0.09); path(k, [[0, 1], [0.24, 0.62], [0.26, 0.1], [0.12, -0.45], [0, -0.75], [-0.12, -0.45], [-0.26, 0.1], [-0.24, 0.62]], true); k.fill(); k.restore();
      k.fillStyle = rgba(body, 0.8); for (const d of [1, -1]) { k.save(); k.translate(0.18 * d, 0.42); k.rotate(-1.9 * d); k.scale(0.5, 0.5); leaf(k, 0.36); k.restore(); k.save(); k.translate(0.12 * d, -0.2); k.rotate(-2.3 * d); k.scale(0.3, 0.3); leaf(k, 0.34); k.restore(); k.save(); k.translate(0, -0.62); k.rotate(Math.PI - 0.42 * d); k.scale(0.62, 0.62); leaf(k, 0.24); k.restore(); }
      k.fillStyle = body; path(k, [[0, 0.95], [0.2, 0.66], [0.25, 0.15], [0.14, -0.4], [0.02, -0.75], [-0.02, -0.75], [-0.14, -0.4], [-0.25, 0.15], [-0.2, 0.66]], true); k.fill(); k.save(); k.clip(); k.fillStyle = patch; disc(k, 0.05, 0.62, 0.19); path(k, [[-0.3, 0.3], [0.05, 0.36], [0.22, 0.05], [0, -0.1], [-0.3, 0]], true); k.fill(); disc(k, 0.05, -0.42, 0.17); k.strokeStyle = rgba("#7a2a10", 0.18); for (let r = 0; r < 9; r++) for (let i = -2; i <= 2; i++) hoop(k, i * 0.1 + (r % 2 ? 0.05 : 0), 0.4 - r * 0.11, 0.06, 0.012); k.restore();
      k.fillStyle = "#1b1b22"; disc(k, 0.12, 0.72, 0.03); disc(k, -0.12, 0.72, 0.03); k.strokeStyle = rgba(patch, 0.8); k.lineWidth = 0.03; k.beginPath(); k.moveTo(0, 0.3); k.lineTo(0, -0.35); k.stroke();
    });
    koi(-0.3, 0.05, 0.42, 0.5, "#fdf6ea", p.a); koi(0.3, -0.04, 0.42, 0.5 + Math.PI, p.a, "#fdf0dc"); koi(0.02, 0.44, 0.24, 1.9, "#fdf6ea", "#2a2a33"); koi(0.02, -0.46, 0.22, -1.2, p.b, "#fdf6ea");
    for (const [x, y, s, a] of [[-0.5, -0.35, 0.13, 0.4], [0.5, 0.36, 0.15, 2], [-0.42, 0.5, 0.1, 4]]) b.at(x, y, s, a, (k) => { k.fillStyle = p.leaf; k.beginPath(); k.moveTo(0, 0); k.arc(0, 0, 1, 0.25, TAU - 0.25); k.fill(); k.strokeStyle = rgba("#ffffff", 0.35); k.lineWidth = 0.05; for (let i = 1; i < 8; i++) { k.beginPath(); k.moveTo(0, 0); k.lineTo(Math.cos(0.2 + i * 0.75) * 0.9, Math.sin(0.2 + i * 0.75) * 0.9); k.stroke(); } });
    b.band(0.72, 0.75, p.ink); b.round(22, 0.865, 0.1, (k) => { k.strokeStyle = p.ink; for (const [r, w] of [[1, 0.12], [0.66, 0.1], [0.33, 0.1]]) { k.lineWidth = w; k.beginPath(); k.arc(0, -0.5, r, 0.15, 2.99); k.stroke(); } }); b.band(0.965, 1.05, p.ink);
  },
  celadon(b, p) {
    b.shade([[0, p.low], [0.5, p.bg], [0.93, p.bg], [1, p.lip]]); b.cloud(p.low, 24, 0.7, 0.35); b.cloud(p.lip, 18, 0.5, 0.25);
    // petals carved under the glaze, very faint
    const n = 12, V = b.V, y0 = b.y(0.1), H = b.y(0.86) - y0;
    b.round(n, y0, 1, (k) => { const w = TAU / n / 2; k.strokeStyle = rgba(p.ink, 0.32); k.lineWidth = 0.035; k.beginPath(); k.moveTo(-w * 0.96, 0); k.lineTo(-w * 0.96, H * 0.6); k.quadraticCurveTo(-w * 0.8, H * 0.9, 0, H); k.quadraticCurveTo(w * 0.8, H * 0.9, w * 0.96, H * 0.6); k.lineTo(w * 0.96, 0); k.stroke(); k.strokeStyle = rgba("#ffffff", 0.16); k.beginPath(); k.moveTo(0.03, 0); k.lineTo(0.03, H * 0.9); k.stroke(); });
    crackle(b, 260, rgba(p.ink, 0.35), 0.006);
  },
  cranes(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 26, 0.7, 0.35); const V = b.V, lo = b.y(0.14), hi = b.y(0.84), c = b.c;
    for (let i = 0; i < 16; i++) { const x = b.R.float() * TAU, y = lo + b.R.float() * (hi - lo), s = 0.16 + b.R.float() * 0.1; b.wrap(() => b.at(x, y, s, 0, (k) => { k.strokeStyle = p.mid; k.lineWidth = 0.12; for (const [dx, d, r] of [[-0.7, 0, 0.42], [0, 0.22, 0.55], [0.75, 0, 0.4]]) { k.save(); k.translate(dx, d); spiral(k, r, 1.2, 0.12, dx > 0 ? -1 : 1); k.restore(); } k.beginPath(); k.moveTo(-1.5, -0.42); k.quadraticCurveTo(0, -0.62, 1.7, -0.36); k.stroke(); })); }
    const crane = (k) => { k.fillStyle = "#ffffff"; k.strokeStyle = p.ink; k.lineWidth = 0.025; for (const s of [1, -1]) { k.save(); k.scale(s, 1); path(k, [[0.04, 0.12], [0.35, 0.42], [0.95, 0.5], [0.8, 0.22], [0.5, -0.02], [0.08, -0.12]], true); k.fill(); k.stroke(); k.fillStyle = p.ink; for (let i = 0; i < 5; i++) { k.save(); k.translate(0.42 + i * 0.11, 0.1 + i * 0.085); k.rotate(-2.3 + i * 0.09); k.scale(0.22, 0.22); leaf(k, 0.2); k.restore(); } k.fillStyle = "#ffffff"; k.restore(); }
      path(k, [[0, 0.25], [0.1, 0.05], [0.07, -0.25], [0, -0.42], [-0.07, -0.25], [-0.1, 0.05]], true); k.fill(); k.stroke(); k.strokeStyle = p.ink; k.lineWidth = 0.06; k.beginPath(); k.moveTo(0, 0.2); k.quadraticCurveTo(0.1, 0.5, 0, 0.74); k.stroke(); k.fillStyle = p.red; disc(k, 0, 0.76, 0.06); k.fillStyle = p.ink; poly(k, [[-0.02, 0.78], [0.02, 0.78], [0.02, 1.0]]); k.fill(); k.lineWidth = 0.025; k.beginPath(); k.moveTo(-0.03, -0.4); k.lineTo(-0.05, -0.85); k.moveTo(0.03, -0.4); k.lineTo(0.05, -0.85); k.stroke(); };
    const rows = Math.max(1, Math.round((hi - lo) / 1.1)); for (let r = 0; r < rows; r++) b.round(4, lo + ((r + 0.5) * (hi - lo)) / rows, 0.46, (k, i) => { k.rotate(((i + r) % 2 ? 0.55 : -0.5)); crane(k); }, r % 2 ? 0.55 : 0.05);
    b.band(0, b.y(0.09), p.ink); b.ring(b.y(0.115), 0.025, p.ink); b.band(b.y(0.88), V.Q, p.ink); b.ring(b.y(0.86), 0.02, p.ink); b.ring(b.y(0.95), 0.03, p.bg);
  },
  oxblood(b, p) {
    b.shade([[0, p.low], [0.3, p.bg], [0.75, p.hot], [0.95, p.hot], [1, p.lip]]); b.cloud(p.low, 40, 0.5, 0.4); b.cloud(p.hot, 30, 0.4, 0.35);
    for (let i = 0; i < 150; i++) { const x = b.R.float() * TAU, y = b.V.Q * (0.35 + 0.65 * b.R.float()), l = 0.3 + b.R.float() * 1.1; b.wrap(() => b.stroke([[x, y], [x + 0.02, y - l * 0.5], [x, y - l]], 0.006, 0.02 + b.R.float() * 0.05, 0.004, rgba(b.R.pick([p.streak, p.hot, p.low]), 0.28))); }
    b.speckle(p.streak, 300, 0.012, 0.35);
  },
  peach(b, p) {
    b.fill(p.bg); b.cloud(p.pale, 20, 0.7, 0.3); const V = b.V, c = b.c, lo = b.y(0.14), H = b.y(0.95) - lo;
    b.round(3, lo, 1, () => {
      b.stroke([[-0.95, H * 0.1], [-0.4, H * 0.42], [0.15, H * 0.4], [0.7, H * 0.78], [0.98, H * 0.86]], 0.09, 0.06, 0.02, p.ink); b.stroke([[-0.3, H * 0.42], [-0.35, H * 0.7], [-0.1, H * 0.95]], 0.05, 0.035, 0.012, p.ink);
      for (const [x, f, a, s] of [[-0.62, 0.3, 0.9, 0.34], [-0.5, 0.36, -1.1, 0.3], [0.0, 0.4, 2.6, 0.3], [0.35, 0.55, -0.9, 0.32], [0.55, 0.7, 0.8, 0.3], [-0.34, 0.6, 1.2, 0.28], [0.8, 0.82, -1.7, 0.26], [-0.2, 0.86, -0.8, 0.26]]) b.at(x, f * H, s, a, (q) => { q.fillStyle = p.leaf; leaf(q, 0.2); q.strokeStyle = rgba(p.ink, 0.6); q.lineWidth = 0.035; q.beginPath(); q.moveTo(0, 0); q.lineTo(0, 0.9); q.stroke(); });
      for (const [x, f, s] of [[-0.72, 0.62, 0.2], [0.2, 0.2, 0.24], [0.62, 0.42, 0.18]]) b.at(x, f * H, s, 0, (q) => { const g = q.createRadialGradient(-0.3, 0.4, 0.1, 0, 0, 1.15); g.addColorStop(0, p.fruit2); g.addColorStop(1, p.fruit); q.fillStyle = g; path(q, [[0, 1.12], [0.75, 0.5], [0.85, -0.3], [0.3, -0.9], [-0.3, -0.9], [-0.85, -0.3], [-0.75, 0.5]], true); q.fill(); q.strokeStyle = rgba(p.ink, 0.45); q.lineWidth = 0.05; q.beginPath(); q.moveTo(0, 1.0); q.quadraticCurveTo(0.35, 0.1, 0.05, -0.8); q.stroke(); });
      for (const [x, f, s] of [[-0.12, 0.62, 0.13], [0.42, 0.92, 0.12], [-0.95, 0.36, 0.12], [0.95, 0.6, 0.11]]) b.at(x, f * H, s, x * 5, (q) => blossom(q, 1, p.petal, p.core));
    });
    b.band(b.y(0.965), V.Q, p.core); b.ring(b.y(0.1), 0.025, p.core);
  },
  // Fez
  zellige(b, p) {
    b.fill(p.grout); const dish = b.V.dish, n = p.n || 8, w = dish ? 0.4 : TAU / n, c = b.c, r = w * 0.5;
    // eight-pointed stars and the crosses between them
    const star = (k, s) => { k.beginPath(); for (let i = 0; i < 16; i++) { const a = (i / 16) * TAU, q = i % 2 ? s * 0.765 : s; i ? k.lineTo(Math.sin(a) * q, Math.cos(a) * q) : k.moveTo(0, q); } k.closePath(); k.fill(); };
    const N0 = dish ? -3 : -1, N1 = dish ? 3 : n, M0 = dish ? -3 : 0, M1 = dish ? 3 : Math.ceil(b.V.Q / w);
    for (let j = M0; j <= M1; j++) for (let i = N0; i <= N1; i++) {
      const x = i * w + (dish ? 0 : w / 2), y = j * w + (dish ? 0 : w / 2), col = [p.a, p.d, p.b, p.e][(((i + 8) % (dish ? 8 : n)) + j * 2 + 8) % 4];
      b.at(x + w / 2, y + w / 2, r, 0, (k) => { k.fillStyle = (i + j) & 1 ? p.white : p.white2; k.beginPath(); const s = 0.94, t = 0.3; for (const [dx, dy] of [[0, 1], [1, 0], [0, -1], [-1, 0]]) { const px = dy, py = -dx; k.lineTo(dx * s, dy * s); k.lineTo(dx * 0.62 + px * t * 0.95, dy * 0.62 + py * t * 0.95); k.lineTo(dx * 0.27 + px * 0.27, dy * 0.27 + py * 0.27); } k.closePath(); k.fill(); });
      b.at(x, y, r, 0, (k) => { k.fillStyle = col; star(k, 0.95); k.fillStyle = p.white; star(k, 0.56); k.fillStyle = (i + j) & 1 ? p.b : p.a; star(k, 0.46); k.fillStyle = p.gold; star(k, 0.2); k.fillStyle = rgba("#ffffff", 0.1); star(k, 0.95 * b.R.float()); });
    }
    if (dish) { b.band(0.8, 1.05, p.a); b.round(28, 0.88, 0.07, (k, i) => { k.fillStyle = i % 2 ? p.gold : p.white; poly(k, [[0, 1], [0.75, 0], [0, -1], [-0.75, 0]]); k.fill(); }); b.ring(0.8, 0.02, p.white); b.ring(0.955, 0.02, p.white); }
    else { b.band(b.y(0.87), b.V.Q, p.a); b.ring(b.y(0.87), 0.035, p.white); b.round(22, (b.y(0.87) + b.V.Q) / 2, 0.075, (k, i) => { k.fillStyle = i % 2 ? p.gold : p.white; poly(k, [[0, 1], [0.75, 0], [0, -1], [-0.75, 0]]); k.fill(); }); b.band(0, b.y(0.1), p.a); }
  },
  rosette(b, p) {
    b.fill(p.white); const c = b.c, N = 16; for (const [r0, r1, w, cols] of [[0.05, 0.3, 0.3, [p.a, p.b]], [0.22, 0.52, 0.22, [p.d, p.e]], [0.42, 0.74, 0.18, [p.a, p.gold]]]) b.round(N, r0, r1 - r0, (k, i) => { k.fillStyle = cols[i % 2]; k.beginPath(); k.moveTo(0, 0); k.lineTo(w * 0.9, 0.55); k.lineTo(0, 1); k.lineTo(-w * 0.9, 0.55); k.fill(); k.fillStyle = rgba("#ffffff", 0.35); k.beginPath(); k.moveTo(0, 0.25); k.lineTo(w * 0.35, 0.55); k.lineTo(0, 0.8); k.lineTo(-w * 0.35, 0.55); k.fill(); }, r0 > 0.2 && r0 < 0.4 ? 0.5 : 0);
    c.fillStyle = p.gold; disc(c, 0, 0, 0.07); b.band(0.76, 1.05, p.a); b.ring(0.76, 0.016, p.gold);
    b.round(24, 0.87, 0.085, (k, i) => { k.fillStyle = i % 2 ? p.b : p.white; k.beginPath(); for (let q = 0; q < 16; q++) { const a = (q / 16) * TAU, s = q % 2 ? 0.72 : 1; k.lineTo(Math.sin(a) * s, Math.cos(a) * s); } k.fill(); k.fillStyle = p.gold; disc(k, 0, 0, 0.3); }); b.ring(0.965, 0.02, p.gold);
  },
  arches(b, p) {
    b.fill(p.a); const V = b.V, n = 8, y0 = b.y(0.12), y1 = b.y(0.8), H = y1 - y0, W = TAU / n;
    b.round(n, y0, 1, (k, i) => { const arch = (s, col) => { const w = W * 0.42 * s, h = H * (0.6 + 0.02 * s), r = w * 1.12; k.fillStyle = col; k.beginPath(); k.moveTo(-w, 0); k.lineTo(-w, h); k.arc(0, h + r * 0.45, r, Math.PI + 0.42, -0.42, true); k.lineTo(w, 0); k.closePath(); k.fill(); }; arch(1, p.white); arch(0.84, i % 2 ? p.b : p.d); arch(0.62, p.white2); arch(0.5, i % 2 ? p.d : p.e);
      k.fillStyle = p.gold; b.at(0, H * 0.45, W * 0.2, 0, (q) => { q.beginPath(); for (let j = 0; j < 16; j++) { const a = (j / 16) * TAU, s = j % 2 ? 0.62 : 1; q.lineTo(Math.sin(a) * s, Math.cos(a) * s); } q.fill(); }); k.fillStyle = p.gold; b.at(0, H * 0.12, W * 0.12, 0, (q) => { petals(q, 4, 1, 0.35); }); k.fillStyle = p.white; b.at(W / 2, H * 0.9, W * 0.14, 0, (q) => petals(q, 8, 1, 0.2)); });
    b.band(b.y(0.84), V.Q, p.b); b.ring(b.y(0.84), 0.04, p.gold); b.round(24, (b.y(0.84) + V.Q) / 2, 0.09, (k, i) => { k.fillStyle = i % 2 ? p.white : p.gold; poly(k, [[0, 1], [0.8, 0], [0, -1], [-0.8, 0]]); k.fill(); }); b.band(0, b.y(0.09), p.b); b.ring(b.y(0.09), 0.035, p.gold);
  },
  weave(b, p) {
    b.fill(p.white); const n = p.n || 12, w = TAU / n, V = b.V, c = b.c, rows = Math.ceil((V.Q * 2) / w) + 1;
    for (let r = -1; r <= rows; r++) for (let i = -1; i <= n; i++) { const x = (i + (r & 1 ? 0.5 : 0)) * w, y = (r * w) / 2, k = (((r + 40) >> 1) + i + 40) % 3; c.fillStyle = r & 1 ? (k ? p.a : p.d) : (k === 1 ? p.b : k ? p.white : p.e); poly(c, [[x, y - w * 0.47], [x + w * 0.47, y], [x, y + w * 0.47], [x - w * 0.47, y]]); c.fill(); c.fillStyle = r & 1 ? p.gold : p.a; poly(c, [[x, y - w * 0.17], [x + w * 0.17, y], [x, y + w * 0.17], [x - w * 0.17, y]]); c.fill(); }
    b.band(0, b.y(0.1), p.a); b.band(b.y(0.88), V.Q, p.a); b.ring(b.y(0.88), 0.035, p.gold); b.ring(b.y(0.1), 0.035, p.gold); b.ring(b.y(0.955), 0.04, p.white);
  },
  scales(b, p) {
    b.fill(p.low); const n = p.n || 14, r = TAU / n / 2, rows = Math.ceil(b.V.Q / (r * 0.9)) + 2, c = b.c;
    for (let k = -1; k <= rows; k++) for (let i = -1; i <= n; i++) { const x = (i + (k & 1 ? 0.5 : 0)) * r * 2, y = b.V.Q + r * 0.2 - k * r * 0.9, t = Math.min(1, Math.max(0, y / b.V.Q)); c.fillStyle = mix(p.low, p.hi, t * 0.75 + b.R.float() * 0.25); c.beginPath(); c.arc(x, y, r * 0.98, Math.PI, 0); c.lineTo(x + r * 0.98, y + r); c.lineTo(x - r * 0.98, y + r); c.fill(); }
    for (let k = rows; k >= -1; k--) for (let i = -1; i <= n; i++) { const x = (i + (k & 1 ? 0.5 : 0)) * r * 2, y = k * r * 0.9, t = Math.min(1, Math.max(0, y / b.V.Q)); c.fillStyle = p.line; disc(c, x, y, r); c.fillStyle = mix(p.low, p.hi, t * 0.75 + b.R.float() * 0.25); disc(c, x, y, r * 0.93); c.fillStyle = rgba(p.line, 0.35); disc(c, x, y + r * 0.45, r * 0.16); }
    b.band(b.y(0.92), b.V.Q, p.line); b.band(0, b.y(0.06), p.line);
  },
  stars(b, p) {
    b.shade([[0, p.low], [1, p.bg]]); b.cloud(p.hi, 22, 0.8, 0.25); const V = b.V, star = (k, n, q) => { k.beginPath(); for (let i = 0; i < n * 2; i++) { const a = (i / n / 2) * TAU, s = i % 2 ? q : 1; k.lineTo(Math.sin(a) * s, Math.cos(a) * s); } k.closePath(); k.fill(); };
    const pts = []; for (let i = 0; i < 400 && pts.length < 60; i++) { const x = b.R.float() * TAU, y = b.y(0.1) + b.R.float() * (b.y(0.86) - b.y(0.1)), s = 0.05 + b.R.float() ** 2 * 0.16; if (pts.every(([a, d, q]) => { let dx = Math.abs(a - x); if (dx > Math.PI) dx = TAU - dx; return Math.hypot(dx, d - y) > (q + s) * 1.35; })) pts.push([x, y, s]); }
    for (const [x, y, s] of pts) b.wrap(() => b.at(x, y, s, b.R.float(), (k) => { k.fillStyle = p.gold; star(k, 8, 0.45); k.fillStyle = p.bg; disc(k, 0, 0, 0.2); }));
    b.speckle(p.gold, 260, 0.013, 0.8); b.band(b.y(0.9), V.Q, p.gold); b.band(b.y(0.925), b.y(0.965), p.bg); b.band(b.y(0.05), b.y(0.075), p.gold);
  },
  // Home
  child(b, p) {
    b.fill(p.bg); const c = b.c, Q = b.V.Q, H = Q - 0.1, y0 = b.y(0.16), L = (pts, w, col) => { c.strokeStyle = col; c.lineWidth = w; path(c, pts); c.stroke(); };
    const wob = (pts) => pts.map(([x, y]) => [x + (b.R.float() - 0.5) * 0.03, y + (b.R.float() - 0.5) * 0.03]);
    for (let i = 0; i < 90; i++) { const x = (i / 90) * TAU; L(wob([[x, y0 - 0.12], [x + 0.02, y0 + 0.02], [x + (i % 2 ? 0.05 : -0.04), y0 + 0.12 + b.R.float() * 0.07]]), 0.03, i % 3 ? "#4fa83d" : "#7cc04a"); }
    b.wrap(() => { // house
      c.fillStyle = "#e4574a"; poly(c, wob([[-0.42, y0], [0.42, y0], [0.44, y0 + 0.62], [-0.44, y0 + 0.6]])); c.fill(); c.fillStyle = "#7a4aa8"; poly(c, wob([[-0.58, y0 + 0.58], [0.56, y0 + 0.62], [0.02, y0 + 1.06]])); c.fill();
      c.fillStyle = "#8a5a2a"; c.fillRect(-0.1, y0, 0.22, 0.36); c.fillStyle = "#ffe26a"; disc(c, 0.07, y0 + 0.17, 0.022); c.fillStyle = "#bfe6ff"; c.fillRect(-0.36, y0 + 0.3, 0.2, 0.2); c.fillRect(0.2, y0 + 0.3, 0.19, 0.2); L([[-0.26, y0 + 0.3], [-0.26, y0 + 0.5]], 0.02, "#33333a"); L([[-0.36, y0 + 0.4], [-0.16, y0 + 0.4]], 0.02, "#33333a"); L([[0.295, y0 + 0.3], [0.295, y0 + 0.5]], 0.02, "#33333a"); L([[0.2, y0 + 0.4], [0.39, y0 + 0.4]], 0.02, "#33333a");
      c.fillStyle = "#8f8f98"; c.fillRect(0.24, y0 + 0.84, 0.11, 0.24); c.strokeStyle = "#8f8f98"; c.save(); c.translate(0.42, y0 + 1.2); spiral(c, 0.12, 2, 0.022); c.restore();
    });
    const man = (x, s, col, hair, skirt) => b.wrap(() => b.at(x, y0, s, 0, (k) => { k.strokeStyle = "#33333a"; k.lineWidth = 0.05; const l = (...q) => { k.beginPath(); k.moveTo(q[0], q[1]); k.lineTo(q[2], q[3]); k.stroke(); }; l(-0.08, 0.35, -0.13, 0.02); l(0.08, 0.35, 0.13, 0.02); l(0, 0.66, -0.3, 0.6); l(0, 0.66, 0.3, 0.6); k.fillStyle = col; if (skirt) poly(k, [[0, 0.8], [0.22, 0.32], [-0.22, 0.32]]); else poly(k, [[-0.12, 0.78], [0.12, 0.78], [0.12, 0.34], [-0.12, 0.34]]); k.fill(); k.fillStyle = "#ffd7b0"; disc(k, 0, 0.98, 0.2); k.fillStyle = "#33333a"; disc(k, -0.07, 1.02, 0.026); disc(k, 0.07, 1.02, 0.026); k.lineWidth = 0.03; k.beginPath(); k.arc(0, 0.97, 0.1, 3.5, 5.9); k.stroke(); k.strokeStyle = hair; k.lineWidth = 0.045; for (let i = 0; i < 9; i++) { const a = 0.3 + i * 0.32; k.beginPath(); k.moveTo(Math.cos(a) * 0.18, 0.98 + Math.sin(a) * 0.18); k.lineTo(Math.cos(a) * 0.28, 0.98 + Math.sin(a) * 0.28 - (skirt ? 0.06 : 0)); k.stroke(); } }));
    man(1.0, 0.62, "#3d7cf0", "#6b3f1c"); man(1.38, 0.58, "#ef6aae", "#e0a72e", true); man(1.7, 0.36, "#f59a23", "#6b3f1c"); man(5.2, 0.4, "#47b84f", "#e0a72e", true);
    b.wrap(() => { L(wob([[2.5, y0], [2.52, y0 + 0.3], [2.5, y0 + 0.5]]), 0.1, "#8a5a2a"); c.fillStyle = "#4fa83d"; for (const [x, y, r] of [[2.4, 0.62, 0.2], [2.62, 0.64, 0.19], [2.5, 0.82, 0.2]]) disc(c, x, y0 + y, r); c.fillStyle = "#e4574a"; for (const [x, y] of [[2.38, 0.6], [2.56, 0.76], [2.65, 0.6], [2.47, 0.9]]) disc(c, x, y0 + y, 0.04);
      const sy = y0 + H * 0.52; c.fillStyle = "#ffcf2e"; disc(c, 3.25, sy, 0.21); for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; L([[3.25 + Math.cos(a) * 0.27, sy + Math.sin(a) * 0.27], [3.25 + Math.cos(a) * 0.4, sy + Math.sin(a) * 0.4]], 0.035, "#ffb52e"); } c.fillStyle = "#33333a"; disc(c, 3.18, sy + 0.05, 0.022); disc(c, 3.32, sy + 0.05, 0.022); c.strokeStyle = "#33333a"; c.lineWidth = 0.022; c.beginPath(); c.arc(3.25, sy, 0.11, 3.5, 5.9); c.stroke();
      c.fillStyle = "#33333a"; b.at(3.95, y0 + 0.1, 0.45, 0, (k) => { path(k, [[-0.4, 0.4], [0.35, 0.42], [0.4, 0.05], [-0.42, 0.05]], true); k.fill(); disc(k, 0.5, 0.55, 0.22); poly(k, [[0.32, 0.66], [0.36, 0.92], [0.5, 0.74]]); k.fill(); poly(k, [[0.52, 0.74], [0.66, 0.92], [0.7, 0.64]]); k.fill(); k.strokeStyle = "#33333a"; k.lineWidth = 0.09; k.beginPath(); k.moveTo(-0.38, 0.3); k.quadraticCurveTo(-0.8, 0.5, -0.62, 0.9); k.moveTo(-0.3, 0.1); k.lineTo(-0.3, -0.18); k.moveTo(0.28, 0.1); k.lineTo(0.28, -0.18); k.stroke(); k.fillStyle = "#9dff70"; disc(k, 0.43, 0.58, 0.045); disc(k, 0.58, 0.58, 0.045); });
      for (const [x, col] of [[4.5, "#ef6aae"], [4.75, "#f59a23"], [5.6, "#7a4aa8"], [2.0, "#e4574a"]]) { L([[x, y0], [x + 0.02, y0 + 0.28]], 0.03, "#4fa83d"); c.fillStyle = col; for (let i = 0; i < 6; i++) disc(c, x + 0.02 + Math.cos(i * 1.05) * 0.075, y0 + 0.32 + Math.sin(i * 1.05) * 0.075, 0.045); c.fillStyle = "#ffe26a"; disc(c, x + 0.02, y0 + 0.32, 0.045); }
      ["#e4574a", "#f59a23", "#ffcf2e", "#4fa83d", "#3d7cf0", "#7a4aa8"].forEach((col, i) => { c.strokeStyle = col; c.lineWidth = 0.05; c.beginPath(); c.arc(5.05, y0 + 0.5, 0.72 - i * 0.048, 0.25, 2.9); c.stroke(); });
      c.strokeStyle = "#3d9ff0"; for (const x of [1.2, 1.9]) { c.lineWidth = 0.03; path(c, [[x - 0.2, y0 + 1.0], [x - 0.15, y0 + 1.13], [x, y0 + 1.16], [x + 0.14, y0 + 1.12], [x + 0.2, y0 + 1.0], [x, y0 + 0.96]], true); c.stroke(); } });
    b.band(b.y(0.965), Q, "#3d7cf0");
  },
  polka(b, p) {
    b.fill(p.bg); const n = p.n || 11, w = TAU / n, c = b.c; c.fillStyle = p.dot;
    for (let r = 0; r * w * 0.8 < b.V.Q; r++) for (let i = -1; i <= n; i++) disc(c, (i + (r & 1 ? 0.5 : 0)) * w, r * w * 0.8, w * 0.24);
    b.band(b.y(0.93), b.V.Q, p.dot); b.band(b.y(0.86), b.y(0.93), p.bg); b.band(0, b.y(0.05), p.dot); b.cloud("#ffffff", 8, 0.8, 0.08);
  },
  stripes(b, p) {
    b.fill(p.bg); const y = [0.06, 0.16, 0.26, 0.36, 0.46, 0.56, 0.66, 0.76, 0.86, 0.96]; for (let i = 0; i < y.length - 1; i += 2) b.band(b.y(y[i]), b.y(y[i + 1]), p.ink);
    const c = b.c; b.wrap(() => { const a = b.y(0.4), z = b.y(0.68); c.fillStyle = p.bg; path(c, [[-0.55, a], [0.55, a], [0.6, (a + z) / 2], [0.55, z], [-0.55, z], [-0.6, (a + z) / 2]], true); c.fill(); c.strokeStyle = p.ink; c.lineWidth = 0.03; c.stroke(); b.at(0, (a + z) / 2 - 0.02, (z - a) * 0.3, 0, (k) => { k.fillStyle = p.red; k.beginPath(); k.moveTo(0, -0.9); k.bezierCurveTo(-1.6, 0.2, -0.8, 1.3, 0, 0.45); k.bezierCurveTo(0.8, 1.3, 1.6, 0.2, 0, -0.9); k.fill(); }); }); b.cloud(p.ink, 6, 0.6, 0.05);
  },
  cherries(b, p) {
    b.fill(p.bg); const V = b.V, c = b.c, n = 8, w = TAU / n, y0 = b.y(0.14), y1 = b.y(0.84), ng = Math.round(TAU / 0.2), g = TAU / ng; c.fillStyle = rgba(p.check, 0.5);
    for (let i = 0; i < ng; i++) if (i % 2) c.fillRect(i * g, y1, g, V.Q); for (let y = y1; y < V.Q; y += g * 2) c.fillRect(-1, y, 9, g); b.ring(y1, 0.03, p.check); b.band(0, b.y(0.1), p.check);
    const rows = Math.max(2, Math.round((y1 - y0) / w)); for (let r = 0; r < rows; r++) b.round(n, y0 + ((r + 0.5) * (y1 - y0)) / rows, 0.26, (k) => { k.rotate(b.R.float() * 0.5 - 0.25); k.strokeStyle = "#5f7d2e"; k.lineWidth = 0.08; k.beginPath(); k.moveTo(0.1, 0.8); k.quadraticCurveTo(-0.4, 0.4, -0.42, -0.2); k.moveTo(0.1, 0.8); k.quadraticCurveTo(0.35, 0.3, 0.36, -0.3); k.stroke(); k.fillStyle = "#6fa03a"; k.save(); k.translate(0.1, 0.78); k.rotate(-1.4); k.scale(0.7, 0.7); leaf(k, 0.26); k.restore(); for (const [x, y] of [[-0.42, -0.42], [0.38, -0.52]]) { k.fillStyle = p.fruit; disc(k, x, y, 0.32); k.fillStyle = rgba("#ffffff", 0.75); k.beginPath(); k.ellipse(x - 0.1, y + 0.12, 0.09, 0.05, 0.7, 0, TAU); k.fill(); } }, r % 2 ? 0.5 : 0);
  },
  garden(b, p) {
    b.fill(p.bg); b.cloud(p.warm, 40, 0.5, 0.35); b.cloud("#ffffff", 22, 0.4, 0.14); b.speckle("#5a2c18", 500, 0.012, 0.35); const V = b.V, c = b.c, y1 = b.y(0.8);
    b.band(y1 - 0.03, y1, rgba("#4a2414", 0.45)); b.band(y1, V.Q, rgba(p.warm, 0.4));
    b.wrap(() => { // a snail and where it has been
      const y = b.y(0.45); c.strokeStyle = "rgba(255,255,255,.55)"; c.lineWidth = 0.05; path(c, [[-3.0, b.y(0.2)], [-2.3, b.y(0.36)], [-1.6, b.y(0.22)], [-0.9, b.y(0.3)], [-0.3, y - 0.08]]); c.stroke(); b.at(0, y, 0.42, 0.25, (k) => { k.fillStyle = "#e8c98a"; path(k, [[-0.75, -0.22], [0.5, -0.22], [0.85, 0.2], [0.72, 0.42], [0.52, 0.2], [0.3, 0.0], [-0.4, -0.05]], true); k.fill(); k.strokeStyle = "#e8c98a"; k.lineWidth = 0.05; k.beginPath(); k.moveTo(0.72, 0.36); k.lineTo(0.82, 0.68); k.moveTo(0.62, 0.36); k.lineTo(0.62, 0.68); k.stroke(); k.fillStyle = "#3a2414"; disc(k, 0.82, 0.7, 0.045); disc(k, 0.62, 0.7, 0.045); k.fillStyle = "#8a4a2a"; disc(k, -0.08, 0.3, 0.48); k.strokeStyle = "#f3dcb0"; k.save(); k.translate(-0.08, 0.3); spiral(k, 0.4, 2.4, 0.07); k.restore(); }); });
    b.round(5, b.y(0.5), 0.3, (k, i) => { if (!i) return; k.fillStyle = ["", p.a, p.b, p.a, p.b][i]; petals(k, 8, 1, 0.24); k.fillStyle = "#ffe9a8"; disc(k, 0, 0, 0.24); }); b.round(5, b.y(0.12), b.y(0.42) - b.y(0.12), (k, i) => { if (!i) return; k.strokeStyle = "#54803a"; k.lineWidth = 0.08; k.beginPath(); k.moveTo(0, 0); k.lineTo(0, 1); k.stroke(); k.fillStyle = "#6fa04a"; for (const s of [1, -1]) { k.save(); k.translate(0, 0.25); k.rotate(-0.9 * s); k.scale(0.55, 0.55); leaf(k, 0.24); k.restore(); } });
    b.round(16, (y1 + V.Q) / 2, 0.08, (k, i) => { k.fillStyle = i % 2 ? "#fff3dc" : p.b; disc(k, 0, 0, 0.8); });
  },
  cat(b, p) {
    b.fill(p.bg); b.cloud("#ffffff", 10, 0.5, 0.2); const c = b.c, paw = (k) => { k.fillStyle = p.ink; path(k, [[0, 0.15], [0.42, -0.1], [0.4, -0.5], [0, -0.4], [-0.4, -0.5], [-0.42, -0.1]], true); k.fill(); for (const [x, y] of [[-0.52, 0.28], [-0.2, 0.58], [0.2, 0.58], [0.52, 0.28]]) { k.beginPath(); k.ellipse(x, y, 0.15, 0.2, -x * 0.5, 0, TAU); k.fill(); } };
    b.round(9, 0.83, 0.1, (k, i) => { k.rotate(-1.57 + (i % 2 ? 0.2 : -0.2)); k.translate(i % 2 ? 0.35 : -0.35, 0); paw(k); });
    b.ring(0.68, 0.02, p.red); b.ring(0.965, 0.05, p.red);
    // the cat itself, looking at you
    b.at(0, -0.02, 0.44, 0, (k) => { k.fillStyle = p.ink; path(k, [[-0.9, 0.1], [-0.72, 0.62], [0, 0.72], [0.72, 0.62], [0.9, 0.1], [0.62, -0.58], [0, -0.74], [-0.62, -0.58]], true); k.fill(); poly(k, [[-0.86, 0.3], [-0.84, 1.14], [-0.2, 0.68]]); k.fill(); poly(k, [[0.86, 0.3], [0.84, 1.14], [0.2, 0.68]]); k.fill(); k.fillStyle = p.red; poly(k, [[-0.74, 0.55], [-0.73, 0.92], [-0.42, 0.7]]); k.fill(); poly(k, [[0.74, 0.55], [0.73, 0.92], [0.42, 0.7]]); k.fill();
      for (const s of [1, -1]) { k.fillStyle = p.eye; k.beginPath(); k.ellipse(0.36 * s, 0.14, 0.2, 0.17, 0, 0, TAU); k.fill(); k.fillStyle = "#15151a"; k.beginPath(); k.ellipse(0.36 * s, 0.14, 0.055, 0.16, 0, 0, TAU); k.fill(); k.fillStyle = "#fff"; disc(k, 0.36 * s + 0.05, 0.2, 0.03); k.strokeStyle = p.bg; k.lineWidth = 0.025; for (const a of [0.12, -0.04, -0.2]) { k.beginPath(); k.moveTo(0.3 * s, -0.26 + a * 0.4); k.lineTo(1.12 * s, -0.26 + a * 1.6); k.stroke(); } }
      k.fillStyle = p.red; poly(k, [[-0.09, -0.14], [0.09, -0.14], [0, -0.25]]); k.fill(); k.strokeStyle = p.bg; k.lineWidth = 0.035; k.beginPath(); k.moveTo(0, -0.25); k.quadraticCurveTo(-0.02, -0.4, -0.18, -0.38); k.moveTo(0, -0.25); k.quadraticCurveTo(0.02, -0.4, 0.18, -0.38); k.stroke(); });
  },
};
function delftRim(b, p, r0) {
  b.band(r0, 1.05, p.pale); b.ring(r0, 0.02, p.ink); b.band(0.965, 1.05, p.ink); b.ring(0.945, 0.008, p.ink);
  const y = (r0 + 0.95) / 2;
  b.round(8, y, 0.105, (k) => { blossom(k, 1, p.mid, p.bg, p.ink); });
  b.round(8, y, 0.1, (k) => { k.strokeStyle = p.ink; k.fillStyle = p.ink; for (const s of [1, -1]) { k.save(); k.scale(s, 1); k.translate(0.5, 0.1); spiral(k, 0.5, 1.3, 0.1); k.restore(); k.save(); k.rotate(-1.57 * s); k.translate(0, 0.9); k.scale(0.9, 0.9); leaf(k, 0.22); k.restore(); } k.fillStyle = p.mid; k.save(); k.translate(0, -0.7); k.scale(0.9, 1.5); leaf(k, 0.22); k.restore(); }, 0.5);
}

// Colours. The first set is the pot's own; the rest are used for later parcels.
const BLUE = { bg: "#f3f4f0", ink: "#1d3f94", mid: "#5a82cc", pale: "#c3d4ee" };
const MANGANESE = { bg: "#f5f0ec", ink: "#5a2a58", mid: "#a06a9c", pale: "#e2cfe2" };
const GREENW = { bg: "#f2f3ea", ink: "#1f5a44", mid: "#5fa384", pale: "#cbe3d2" };
const FEZ = { grout: "#d9cdb4", white: "#f6f0e0", white2: "#ece2cc", a: "#1c4a9c", b: "#1f8a6a", d: "#d99a24", e: "#1b1f30", gold: "#eab63c" };
const FEZ2 = { grout: "#d9cdb4", white: "#f6f0e0", white2: "#efe0c8", a: "#a3341f", b: "#1c6f8a", d: "#e2a93a", e: "#3a1c18", gold: "#f0c357" };
const FEZ3 = { grout: "#cfd6cd", white: "#f4f4ea", white2: "#dfe9e0", a: "#0f6a5a", b: "#3a4fae", d: "#c9d44e", e: "#12302e", gold: "#efd06a" };
const BLACKFIG = { bg: "#d2794a", warm: "#e39a5e", ink: "#1d1513", leaf: "#1d1513", red: "#8e2a1a", sea: "#1d1513" };
const REDFIG = { bg: "#e9d9b8", warm: "#f2e6cc", ink: "#5d2418", leaf: "#7a4a22", red: "#a63a22", sea: "#5d2418" };
export const PALS = {
  plum: [{ bg: "#e9e0cf", warm: "#d3b48c", ink: "#3b2a24", petal: "#d9566a", core: "#f7d98a" }, { bg: "#2f3a4a", warm: "#46566a", ink: "#11151c", petal: "#f4efe6", core: "#e0a040" }],
  seigaiha: [{ bg: "#eef0ea", ink: "#22407a" }, { bg: "#f3ead6", ink: "#a33b2a" }, { bg: "#dff0ea", ink: "#1f6a62" }],
  moon: [{ low: "#2a2348", mid: "#51487a", top: "#b98a86", moon: "#fff1c9", grass: "#171330", grass2: "#6a5a80" }, { low: "#10302e", mid: "#2c625c", top: "#a9b98a", moon: "#fdf3d2", grass: "#0a1c1b", grass2: "#4a7a6a" }],
  asanoha: [{ bg: "#a83a2e", warm: "#c65a40", ink: "#f6e6c8" }, { bg: "#2e5a4a", warm: "#4a7a62", ink: "#efe6c8" }, { bg: "#33436e", warm: "#4a5e90", ink: "#eee8da" }],
  maple: [{ bg: "#efe3c8", low: "#c9a878", warm: "#e0c090", ink: "#5a3a20", a: "#c23a22", b: "#e0802a", d: "#d9a52e" }, { bg: "#26303a", low: "#141a22", warm: "#3a4a56", ink: "#0a0d12", a: "#e2583a", b: "#f0a040", d: "#e8c860" }],
  enso: [{ bg: "#201c1c", warm: "#4a3a34", ink: "#f2eadb" }, { bg: "#5a2a22", warm: "#8a4a34", ink: "#f4ead8" }],
  tulips: [BLUE, MANGANESE], windmill: [BLUE, MANGANESE, GREENW], ship: [BLUE, GREENW], tiles: [BLUE, MANGANESE, GREENW], lace: [BLUE, MANGANESE], herring: [BLUE, GREENW],
  octopus: [{ ...REDFIG, ink: "#2e2430", bg: "#ead9b4" }, BLACKFIG], meander: [BLACKFIG, REDFIG], olive: [{ ...REDFIG, leaf: "#6a7a34", ink: "#3a2418" }, BLACKFIG], dolphins: [{ bg: "#f0e6cf", warm: "#fbf3e0", ink: "#24607c", sea: "#2f86a6" }, BLACKFIG], owl: [BLACKFIG, REDFIG], labyrinth: [REDFIG, BLACKFIG],
  lotus: [BLUE, { bg: "#f6f1ea", ink: "#8e2a2a", mid: "#d2685a", pale: "#f0cfc2" }], koi: [{ deep: "#1d5a6e", water: "#5fa8b0", bg: "#eef2ea", ink: "#1f5a78", a: "#e8552a", b: "#f0b030", leaf: "#4a8a5a" }],
  celadon: [{ low: "#6f9a84", bg: "#a4c4ac", lip: "#dfe8d6", ink: "#3f6a56" }, { low: "#8aa8b8", bg: "#bcd2da", lip: "#eaf1f2", ink: "#4a6a7c" }, { low: "#c0a878", bg: "#e4d6b4", lip: "#f4ecd8", ink: "#7a5a30" }],
  cranes: [{ bg: "#8fb0a4", pale: "#aac8ba", mid: "#dbe8dc", ink: "#26403c", red: "#c8382a" }, { bg: "#c4544a", pale: "#d8786a", mid: "#f2c8b0", ink: "#3a1618", red: "#f0b43c" }],
  oxblood: [{ low: "#3e0c12", bg: "#7a1620", hot: "#ae2a26", lip: "#e8d6b8", streak: "#d8786a" }, { low: "#10182e", bg: "#22386a", hot: "#4a6aa8", lip: "#dcd6c4", streak: "#a8c0e4" }],
  peach: [{ bg: "#fbf6ec", pale: "#fbe6dc", ink: "#6a4630", leaf: "#6f9a5a", fruit: "#e8788a", fruit2: "#fbe0a8", petal: "#f4b4c0", core: "#c8587a" }, { bg: "#f8d86a", pale: "#fbe69a", ink: "#5a3a20", leaf: "#3f7a4a", fruit: "#d9485a", fruit2: "#fbe0c0", petal: "#fff6ec", core: "#b83a5a" }],
  zellige: [FEZ, FEZ2, FEZ3], rosette: [FEZ2, FEZ, FEZ3], arches: [FEZ, FEZ2, FEZ3], weave: [FEZ3, FEZ, FEZ2],
  scales: [{ low: "#0c4a3a", hi: "#5fc08a", line: "#0a2a22" }, { low: "#16306a", hi: "#6ab0d8", line: "#0c1a3a" }, { low: "#7a2a14", hi: "#f0b04a", line: "#3a1408" }],
  stars: [{ low: "#0c1a4a", bg: "#1c3f9a", hi: "#3a68c8", gold: "#f0bf4a" }, { low: "#3a0e2a", bg: "#7a1f4a", hi: "#a83a6a", gold: "#f4cf7a" }],
  child: [{ bg: "#fbf8f0" }], polka: [{ bg: "#d8433a", dot: "#fdf6ea" }, { bg: "#3f8fa8", dot: "#fdf6ea" }, { bg: "#f0b83a", dot: "#fffaf0" }],
  stripes: [{ bg: "#f8f5ea", ink: "#2f62b0", red: "#d8433a" }, { bg: "#f8f5ea", ink: "#c8503a", red: "#2f62b0" }], cherries: [{ bg: "#fdf8ec", check: "#d8433a", fruit: "#c8202e" }, { bg: "#fdf8ec", check: "#4a88b8", fruit: "#c8202e" }],
  garden: [{ bg: "#c0643c", warm: "#a84a28", a: "#fff3dc", b: "#f2b63c" }], cat: [{ bg: "#fbf4e4", ink: "#2c2a30", red: "#e0604a", eye: "#b9dc5a" }, { bg: "#cfe4ea", ink: "#c8742e", red: "#e0604a", eye: "#8fd070" }],
};
export const PAINTERS = Object.keys(P);
/** The bare clay where it broke. */
export const CLAYS = { stone: "#b9a184", dark: "#5e4a3e", white: "#efeae0", red: "#b5613a", buff: "#d8bd92" };

/** Paint a pot's sheet: the front in the upper two thirds, the back (the inside of a bowl, the underside of a
 *  plate) in the lower third. See uvFront / uvBack in mesh.js. */
export function paintSheet(canvas, V, name, pal, seed) {
  const c = canvas.getContext("2d"), W = canvas.width, H = canvas.height, h = Math.round((H * 2) / 3);
  const p = PALS[name][pal % PALS[name].length], inside = INSIDE[name] || p.bg || p.white;
  const b = new Brush(c, 0, 0, W, h, V, hash32("goldseam.paint", seed));
  P[name](b, p);
  b.done();
  c.save();
  c.fillStyle = inside; c.fillRect(0, h, W, H - h);
  // The back: plain glaze, a little uneven, darker bands at the throwing lines, and the rim's colour coming over.
  const R = rng(hash32("goldseam.back", seed));
  for (let i = 0; i < 26; i++) { const y = h + R.float() * (H - h); c.fillStyle = `rgba(${R.chance(0.5) ? "255,255,255" : "40,25,10"},${0.02 + R.float() * 0.035})`; c.fillRect(0, y, W, 2 + R.float() * 14 * (H / 1536)); }
  c.restore();
}
const INSIDE = { octopus: "#c98a5a", meander: "#1d1513", olive: "#c98a5a", dolphins: "#f0e6cf", owl: "#1d1513", labyrinth: "#c9875a", zellige: "#f0e8d4", rosette: "#e9dcc0", arches: "#f0e8d4", weave: "#f0e8d4", scales: "#d9cfae", stars: "#efe6cc", moon: "#c9a890", asanoha: "#f1e4c6", seigaiha: "#eef0ea", enso: "#2a2423", oxblood: "#efe3cc", cranes: "#e4ece2", celadon: "#b9d2be", koi: "#e4ebe6", garden: "#a9552f", polka: "#fbf4e6", maple: "#e8d8b6" };
