// Draws the town at night and everything on it. The town itself (river, houses, streets) is drawn once per
// size and kept. What changes comes in as a scene, the same one for playing and for watching back:
//   { time, streets, sel, jobs, home, trail, you, officers, asks, fails, belief, alarm }
import { rng, hash32 } from "./rng.js";

const TAU = Math.PI * 2;
const INK = { ground: "#141b30", grass: "#1b2a34", tree: "#23383d", water: "#274f78", ripple: "rgba(170,210,240,.22)", pavement: "#232c49", street: "#7380a8", bridge: "#a89a7c", park: "#28473c", lit: "#ffd257", you: "#ff8a4c", red: "#ff5a45", home: "#7ee08a", blue: "#4f8cff" };
const ROOFS = ["#3b3a5c", "#443c5a", "#38426a", "#4a3f55", "#333c60"];

export class Renderer {
  constructor(cv) { this.cv = cv; this.c = cv.getContext("2d"); this.base = null; this.key = ""; }
  setMap(map) { this.map = map; this.key = ""; }
  layout() {
    const r = this.cv.parentElement.getBoundingClientRect(), dpr = Math.min(3, window.devicePixelRatio || 1);
    this.w = Math.max(1, r.width); this.h = Math.max(1, r.height); this.dpr = dpr; this.left = r.left; this.top = r.top;
    this.cv.width = Math.round(this.w * dpr); this.cv.height = Math.round(this.h * dpr);
    const m = this.map;
    this.k = Math.min(this.w / m.w, this.h / m.h);
    this.ox = (this.w - m.w * this.k) / 2; this.oy = (this.h - m.h * this.k) / 2;
    this.key = "";
  }
  P(p) { return [this.ox + p.x * this.k, this.oy + p.y * this.k]; }
  Q([x, y]) { return [this.ox + x * this.k, this.oy + y * this.k]; }
  corner(i) { return this.P(this.map.corners[i]); }
  mid(i) { return this.P(this.map.streets[i]); }

  /** The street under a finger (page point), or −1. The streets in `first` win when they're about as close. */
  hit(px, py, first = []) {
    const x = px - this.left, y = py - this.top, want = new Set(first);
    let best = -1, bd = 34;
    this.map.streets.forEach((s, i) => {
      const [ax, ay] = this.corner(s.a), [bx, by] = this.corner(s.b), l2 = (bx - ax) ** 2 + (by - ay) ** 2;
      const u = Math.max(0.12, Math.min(0.88, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l2));
      const d = Math.hypot(ax + (bx - ax) * u - x, ay + (by - ay) * u - y) - (want.has(i) ? 10 : 0);
      if (d < bd) { bd = d; best = i; }
    });
    return best;
  }

  /** The line you follow from one street to another, as points on the canvas. */
  track(kind, a, b) {
    const m = this.map, S = m.streets, shared = (p, q) => [S[p].a, S[p].b].find((c) => c === S[q].a || c === S[q].b);
    if (kind === "yard") return [this.mid(a), this.mid(b)];
    if (kind === "walk") return [this.mid(a), this.corner(shared(a, b)), this.mid(b)];
    const via = m.next[a].find((s) => m.next[b].includes(s));
    return [this.mid(a), this.corner(shared(a, via)), this.corner(shared(via, b)), this.mid(b)];
  }
  /** The point a part `f` (0..1) along a line of points. */
  along(pts, f) {
    const len = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), sum = len.reduce((a, b) => a + b, 0);
    let d = Math.max(0, Math.min(1, f)) * sum;
    for (let i = 0; i < len.length; i++) { if (d <= len[i] && len[i] > 0) { const u = d / len[i]; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u]; } d -= len[i]; }
    return pts[pts.length - 1];
  }

  // ---- The town ------------------------------------------------------------------------------------------------
  drawBase() {
    const key = [this.map.seed, this.cv.width, this.cv.height].join();
    if (key === this.key) return;
    this.key = key;
    const m = this.map, b = (this.base ??= document.createElement("canvas")), k = this.k;
    b.width = this.cv.width; b.height = this.cv.height;
    const c = b.getContext("2d"), R = rng(hash32("lie-low decor", m.seed));
    c.scale(this.dpr, this.dpr); c.lineCap = "round"; c.lineJoin = "round";
    c.fillStyle = INK.ground; c.fillRect(0, 0, this.w, this.h);
    const tree = (x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    c.fillStyle = INK.grass; for (let i = 0; i < 90; i++) tree(R.float() * this.w, R.float() * this.h, (1.5 + R.float() * 2.4) * k);

    // The river runs on past both sides of the town.
    const [north, south] = m.water.map((bank) => bank.map((p) => this.Q(p))), pad = 1.9 * k;
    const line = (pts, dy) => { const L = pts[0], Z = pts[pts.length - 1]; return [[-9, L[1] + dy], ...pts.map(([x, y]) => [x, y + dy]), [this.w + 9, Z[1] + dy]]; };
    const up = line(north, pad * 1.6), down = line(south, -pad * 1.6);
    c.fillStyle = INK.water; c.beginPath(); up.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); down.slice().reverse().forEach((p) => c.lineTo(...p)); c.closePath(); c.fill();
    c.strokeStyle = INK.ripple; c.lineWidth = 1.2;
    for (let i = 0; i < 22; i++) { const u = R.float(), a = this.along(up, u), z = this.along(down, u), v = 0.2 + R.float() * 0.6, x = a[0] + (z[0] - a[0]) * v, y = a[1] + (z[1] - a[1]) * v; c.beginPath(); c.moveTo(x - 6, y); c.quadraticCurveTo(x, y - 3, x + 6, y); c.stroke(); }

    // Houses: every block is a few rows of roofs, or once in a while a park.
    const quad = (q, u0, v0, u1, v1) => { const at = (u, v) => [0, 1].map((d) => (q[0][d] * (1 - u) + q[1][d] * u) * (1 - v) + (q[3][d] * (1 - u) + q[2][d] * u) * v); c.beginPath(); [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].forEach(([u, v], i) => (i ? c.lineTo(...at(u, v)) : c.moveTo(...at(u, v)))); c.closePath(); return at; };
    const parks = new Set([R.int(m.blocks.length), R.int(m.blocks.length)]);
    m.blocks.forEach((bl, n) => {
      const park = parks.has(n);
      for (const cell of bl.cells) {
        const q = cell.map((p) => this.Q(p)), at = quad(q, 0, 0, 1, 1);
        c.fillStyle = park ? INK.park : INK.pavement; c.fill();
        if (park) { c.fillStyle = "#33594a"; for (let i = 0; i < 9; i++) tree(...at(0.2 + R.float() * 0.6, 0.2 + R.float() * 0.6), (1 + R.float() * 1.3) * k); continue; }
        const nx = 3, ny = 3;
        for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
          if (i === 1 && j === 1) continue; // the back yards
          const e = 0.13, w = (1 - 2 * e) / nx, h = (1 - 2 * e) / ny;
          quad(q, e + i * w + 0.012, e + j * h + 0.012, e + (i + 1) * w - 0.012, e + (j + 1) * h - 0.012);
          c.fillStyle = R.pick(ROOFS); c.fill();
          if (R.float() < 0.16) { const [x, y] = at(e + (i + 0.5) * w, e + (j + 0.5) * h); c.fillStyle = "rgba(255,210,120,.75)"; c.fillRect(x - 1.2, y - 1.2, 2.4, 2.4); }
        }
      }
    });
    for (const [wide, col] of [[13, INK.pavement], [5, INK.street]]) for (const s of m.streets) { c.strokeStyle = s.bridge && wide < 10 ? INK.bridge : col; c.lineWidth = wide; c.beginPath(); c.moveTo(...this.corner(s.a)); c.lineTo(...this.corner(s.b)); c.stroke(); }
    c.fillStyle = INK.street; m.corners.forEach((_, i) => { c.beginPath(); c.arc(...this.corner(i), 4, 0, TAU); c.fill(); });
  }

  // ---- What stands on it --------------------------------------------------------------------------------------
  lane(c, i, col, width, from = 0.16) {
    const s = this.map.streets[i], [ax, ay] = this.corner(s.a), [bx, by] = this.corner(s.b), at = (u) => [ax + (bx - ax) * u, ay + (by - ay) * u];
    c.strokeStyle = col; c.lineWidth = width; c.beginPath(); c.moveTo(...at(from)); c.lineTo(...at(1 - from)); c.stroke();
  }
  house(c, x, y, r, fill, line = "#0f1628") {
    c.fillStyle = fill; c.strokeStyle = line; c.lineWidth = 2; c.beginPath();
    c.moveTo(x, y - r); c.lineTo(x + r, y - r * 0.1); c.lineTo(x + r * 0.68, y - r * 0.1); c.lineTo(x + r * 0.68, y + r * 0.8); c.lineTo(x - r * 0.68, y + r * 0.8); c.lineTo(x - r * 0.68, y - r * 0.1); c.lineTo(x - r, y - r * 0.1); c.closePath(); c.stroke(); c.fill();
  }
  bag(c, x, y, on, pulse) {
    c.save(); c.translate(x, y);
    if (on) { c.strokeStyle = INK.lit; c.globalAlpha = 0.7 * (1 - pulse); c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 13 + pulse * 12, 0, TAU); c.stroke(); }
    c.globalAlpha = on ? 1 : 0.45; c.fillStyle = INK.lit; c.strokeStyle = "#0f1628"; c.lineWidth = 2;
    c.beginPath(); c.moveTo(-4, -6); c.bezierCurveTo(-14, 1, -12, 11, 0, 11); c.bezierCurveTo(12, 11, 14, 1, 4, -6); c.lineTo(6, -11); c.lineTo(-6, -11); c.closePath(); c.stroke(); c.fill();
    c.strokeStyle = "#6b4a00"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(-5, -5.5); c.lineTo(5, -5.5); c.stroke();
    c.restore();
  }
  /** A footprint: "yes, he was here tonight". */
  print(c, x, y, s = 1) {
    c.save(); c.translate(x, y); c.scale(s, s);
    c.fillStyle = INK.red; c.strokeStyle = "#0f1628"; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, 9.5, 0, TAU); c.stroke(); c.fill();
    // Two soles, one step ahead of the other.
    c.fillStyle = "#fff"; c.rotate(0.35);
    for (const [dx, dy] of [[-3, 1.4], [3, -1.4]]) { c.beginPath(); c.ellipse(dx, dy - 1.8, 1.9, 2.9, 0, 0, TAU); c.fill(); c.beginPath(); c.ellipse(dx, dy + 3.2, 1.4, 1.3, 0, 0, TAU); c.fill(); }
    c.restore();
  }
  /** Asked, and nobody saw anything. */
  none(c, x, y, s = 1) { c.strokeStyle = "#0f1628"; for (const [w, col] of [[5, "#0f1628"], [2.4, "#c3cdea"]]) { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); for (const f of [1, -1]) { c.moveTo(x - 4 * s, y - 4 * s * f); c.lineTo(x + 4 * s, y + 4 * s * f); } c.stroke(); } }
  officer(c, x, y, busy) {
    c.save(); c.translate(x, y);
    if (busy) { c.fillStyle = "rgba(255,226,140,.22)"; c.beginPath(); c.arc(0, 0, 25, 0, TAU); c.fill(); }
    c.strokeStyle = "#fff"; c.lineWidth = 2.2; c.fillStyle = "#1f4fb8"; c.beginPath(); c.arc(0, 0, 11.5, 0, TAU); c.fill(); c.stroke();
    c.fillStyle = "#f2c9a4"; c.beginPath(); c.arc(0, 2.6, 5, 0, TAU); c.fill();
    c.fillStyle = "#0d1c42"; c.beginPath(); c.moveTo(-7, -0.2); c.quadraticCurveTo(-7, -7.6, 0, -7.6); c.quadraticCurveTo(7, -7.6, 7, -0.2); c.closePath(); c.fill();
    c.fillStyle = INK.lit; c.beginPath(); c.arc(0, -4, 1.7, 0, TAU); c.fill();
    c.restore();
  }
  you(c, x, y, pulse) {
    const col = INK.you;
    c.strokeStyle = col; c.globalAlpha = 0.6 * (1 - pulse); c.lineWidth = 3; c.beginPath(); c.arc(x, y, 9 + pulse * 15, 0, TAU); c.stroke(); c.globalAlpha = 1;
    c.fillStyle = col; c.strokeStyle = "#fff"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(x, y + 1); c.bezierCurveTo(x - 4, y - 7, x - 11, y - 11, x - 11, y - 19); c.arc(x, y - 19, 11, Math.PI, 0); c.bezierCurveTo(x + 11, y - 11, x + 4, y - 7, x, y + 1); c.stroke(); c.fill();
    // A burglar: a face with a mask.
    c.fillStyle = "#fff"; c.beginPath(); c.arc(x, y - 18.5, 6.4, 0, TAU); c.fill();
    c.fillStyle = "#141b30"; c.beginPath(); c.roundRect(x - 6.6, y - 21.8, 13.2, 5, 2); c.fill();
    c.fillStyle = "#fff"; for (const d of [-2.6, 2.6]) { c.beginPath(); c.arc(x + d, y - 19.3, 1.3, 0, TAU); c.fill(); }
  }

  draw(v) {
    this.drawBase();
    const c = this.c, t = v.time, pulse = (t * 0.7) % 1;
    c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(this.base, 0, 0); c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0); c.lineCap = "round"; c.lineJoin = "round";
    if (v.belief) {
      const top = Math.max(0.12, ...v.belief.at);
      v.belief.at.forEach((p, i) => { if (p > 0.004) this.lane(c, i, `rgba(255,70,50,${0.2 + 0.75 * Math.sqrt(p / top)})`, 11, 0.08); });
    }
    for (const s of v.streets || []) { this.lane(c, s, "rgba(255,210,87,.28)", 15); this.lane(c, s, INK.lit, 7); }
    if (v.sel >= 0) { this.lane(c, v.sel, "#ffffff", 13); this.lane(c, v.sel, INK.you, 8); }
    if (v.trail && v.trail.length > 1) for (const [w, col] of [[5.5, "rgba(15,22,40,.8)"], [3, INK.you]]) { c.strokeStyle = col; c.lineWidth = w; c.setLineDash([1, 7]); c.beginPath(); v.trail.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.stroke(); c.setLineDash([]); }
    if (v.belief) {
      const top = Math.max(...v.belief.hide);
      if (top > 0) v.belief.hide.forEach((p, i) => { if (p > top * 0.12 && p > 0.006) this.house(c, ...this.mid(i), 4 + 7 * Math.sqrt(p / top), "#d7a6ff"); });
    }
    for (const j of v.jobs || []) this.bag(c, ...this.mid(j.s), j.on, pulse);
    for (const a of v.asks || []) { const [x, y] = this.mid(a.s), s = a.pop === undefined ? 1 : 1 + 0.7 * (1 - a.pop); if (a.yes) this.print(c, x, y, s); else this.none(c, x, y, s); }
    if (v.home >= 0) { const [x, y] = this.mid(v.home); this.house(c, x, y - 2, 12, INK.home); c.fillStyle = "#1c5a2a"; c.fillRect(x - 2.2, y + 1, 4.4, 6.5); }
    if (v.alarm) { const [x, y] = this.mid(v.alarm.s); c.strokeStyle = INK.red; c.lineWidth = 4; c.beginPath(); c.arc(x, y, 12 + v.alarm.f * 12, 0, TAU); c.stroke(); }
    if (v.you) this.you(c, ...v.you, pulse);
    for (const o of v.officers || []) this.officer(c, ...o.p, o.busy);
  }
}
