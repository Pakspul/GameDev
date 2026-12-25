// Draws the town at night and everything on it. What changes comes in as a scene, the same one for playing and for
// watching back:
//   { time, spots, ways, sel, jobs, home, trail, you, officers, asks, fails, fakes, belief, alarm }
//
// The view (`cam`) is the point of the map in the middle of the screen and a zoom: 1 shows the whole town. Fingers
// and the game move it; `go` glides there. The town itself (river, houses, streets) is drawn once for the whole view
// and once for where you're looking; while the view moves, those two pictures are moved instead of drawn again.
import { rng, hash32 } from "./rng.js";

const TAU = Math.PI * 2;
const INK = { ground: "#141b30", grass: "#1b2a34", tree: "#23383d", water: "#274f78", ripple: "rgba(170,210,240,.22)", pavement: "#232c49", street: "#5d6a94", bridge: "#a89a7c", park: "#28473c", spot: "#dfe6f7", lit: "#ffd257", you: "#ff8a4c", red: "#ff5a45", home: "#7ee08a", blue: "#4f8cff" };
const ROOFS = ["#3b3a5c", "#443c5a", "#38426a", "#4a3f55", "#333c60"];
const NEAR = 78, CLOSE = 13;   // how much of the map "near you" shows across; the most pixels per map unit
const mid = (a, b, u) => a + (b - a) * u;

export class Renderer {
  constructor(cv) { this.cv = cv; this.c = cv.getContext("2d"); this.whole = null; this.sharp = null; this.cam = { x: 0, y: 0, z: 1 }; this.goal = null; this.held = false; this.last = 0; }
  setMap(map) { this.map = map; this.whole = this.sharp = null; this.cam = { x: map.w / 2, y: map.h / 2, z: 1 }; this.goal = null; }
  layout() {
    const r = this.cv.parentElement.getBoundingClientRect(), dpr = Math.min(3, window.devicePixelRatio || 1), m = this.map;
    this.w = Math.max(1, r.width); this.h = Math.max(1, r.height); this.dpr = dpr; this.left = r.left; this.top = r.top;
    this.cv.width = Math.round(this.w * dpr); this.cv.height = Math.round(this.h * dpr);
    this.fit = Math.min(this.w / m.w, this.h / m.h);
    this.whole = this.sharp = null;
    this.cam = this.clamp(this.cam);
    if (this.goal) this.goal = this.clamp(this.goal);
  }

  // ---- The view ------------------------------------------------------------------------------------------------
  get k() { return this.fit * this.cam.z; }
  get far() { return Math.max(1.5, CLOSE / this.fit); }
  /** The zoom of "near you". */
  get near() { return Math.max(1.35, Math.min(this.far, Math.min(this.w, this.h * 1.1) / (NEAR * this.fit))); }
  /** Are you looking at a part of the town (or on the way there)? */
  get zoomed() { return (this.goal || this.cam).z > 1.02; }
  /** Never look past the edges of the whole view. */
  clamp({ x, y, z }) {
    z = Math.max(1, Math.min(this.far, z));
    const m = this.map, a = (this.w / 2 / this.fit) * (1 - 1 / z), b = (this.h / 2 / this.fit) * (1 - 1 / z), c = (v, o, d) => Math.max(o - d, Math.min(o + d, v));
    return { x: c(x, m.w / 2, a), y: c(y, m.h / 2, b), z };
  }
  /** Glide to a point of the map at a zoom, or be there at once. */
  go(x, y, z, now = false) { this.goal = this.clamp({ x, y, z }); if (now) { this.cam = this.goal; this.goal = null; } }
  /** Move the view with the fingers: the point at (x, y) goes to (x + dx, y + dy), and everything grows by `f` around it. */
  drag(x, y, dx, dy, f = 1) {
    this.goal = null;
    const [mx, my] = this.back(x, y), z = Math.max(1, Math.min(this.far, this.cam.z * f)), k = this.fit * z;
    this.cam = this.clamp({ x: mx - (x + dx - this.left - this.w / 2) / k, y: my - (y + dy - this.top - this.h / 2) / k, z });
  }
  /** The point of the map under a page point. */
  back(px, py) { return [this.cam.x + (px - this.left - this.w / 2) / this.k, this.cam.y + (py - this.top - this.h / 2) / this.k]; }
  /** One frame of gliding. True while the view is on its way. */
  glide(now) {
    const dt = Math.min(0.05, Math.max(0, now - this.last)), g = this.goal, c = this.cam;
    this.last = now;
    if (!g) return false;
    const u = 1 - Math.exp(-dt * 9);
    this.cam = { x: mid(c.x, g.x, u), y: mid(c.y, g.y, u), z: mid(c.z, g.z, u) };
    if (Math.abs(g.z - this.cam.z) < 0.004 && Math.hypot(g.x - this.cam.x, g.y - this.cam.y) * this.k < 0.5) { this.cam = g; this.goal = null; }
    return true;
  }

  P(p) { return this.Q([p.x, p.y]); }
  Q([x, y]) { return [this.w / 2 + (x - this.cam.x) * this.k, this.h / 2 + (y - this.cam.y) * this.k]; }
  corner(i) { return this.P(this.map.corners[i]); }
  mid(i) { return this.P(this.map.spots[i]); }
  /** How big things on the map are drawn: a little smaller when you see the whole town. */
  get size() { return Math.max(0.72, Math.min(1.15, this.k / 4.6)); }
  get dot() { return Math.max(2.4, Math.min(8, this.k * 1.05)); }

  /** The spot under a finger (page point), or −1. The spots in `first` win when they're about as close. */
  hit(px, py, first = []) {
    const x = px - this.left, y = py - this.top, want = new Set(first);
    let best = -1, bd = 34;
    this.map.spots.forEach((s, i) => {
      const [ax, ay] = this.P(s), d = Math.hypot(ax - x, ay - y) - (want.has(i) ? 10 : 0);
      if (d < bd) { bd = d; best = i; }
    });
    return best;
  }

  /** The line you follow from one spot to another, as points on the canvas. */
  track(kind, a, b) {
    const m = this.map, S = m.spots;
    const step = (p, q) => (S[p].mate === q ? [] : [this.corner(S[p].ends.find((c) => S[q].ends.includes(c)))]);
    if (kind === "yard") return [this.mid(a), this.mid(b)];
    if (kind === "walk") return [this.mid(a), ...step(a, b), this.mid(b)];
    const via = m.next[a].find((s) => m.next[b].includes(s));
    return [this.mid(a), ...step(a, via), this.mid(via), ...step(via, b), this.mid(b)];
  }
  /** The point a part `f` (0..1) along a line of points. */
  along(pts, f) {
    const len = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), sum = len.reduce((a, b) => a + b, 0);
    let d = Math.max(0, Math.min(1, f)) * sum;
    for (let i = 0; i < len.length; i++) { if (d <= len[i] && len[i] > 0) { const u = d / len[i]; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u]; } d -= len[i]; }
    return pts[pts.length - 1];
  }

  // ---- The town ------------------------------------------------------------------------------------------------
  /** The town as it looks from `cam`, on its own canvas. Everything in map units, the same from every view. */
  town(cam) {
    const m = this.map, b = document.createElement("canvas"), k = this.fit * cam.z, W = this.w / 2 / this.fit, H = this.h / 2 / this.fit;
    b.width = this.cv.width; b.height = this.cv.height;
    const c = b.getContext("2d"), R = rng(hash32("lie-low decor", m.seed)), x0 = m.w / 2 - W, y0 = m.h / 2 - H, p = (o) => [o.x, o.y];
    c.fillStyle = INK.ground; c.fillRect(0, 0, b.width, b.height);
    c.setTransform(k * this.dpr, 0, 0, k * this.dpr, (this.w / 2 - cam.x * k) * this.dpr, (this.h / 2 - cam.y * k) * this.dpr);
    c.lineCap = "round"; c.lineJoin = "round";
    const tree = (x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    c.fillStyle = INK.grass; for (let i = 0; i < 150; i++) tree(x0 + R.float() * W * 2, y0 + R.float() * H * 2, 1.5 + R.float() * 2.4);

    // The river runs on past both sides of the town.
    const [north, south] = m.water, pad = 1.9;
    const line = (pts, dy) => { const L = pts[0], Z = pts[pts.length - 1]; return [[x0 - 9, L[1] + dy], ...pts.map(([x, y]) => [x, y + dy]), [x0 + W * 2 + 9, Z[1] + dy]]; };
    const up = line(north, pad * 1.6), down = line(south, -pad * 1.6);
    c.fillStyle = INK.water; c.beginPath(); up.forEach((q, i) => (i ? c.lineTo(...q) : c.moveTo(...q))); down.slice().reverse().forEach((q) => c.lineTo(...q)); c.closePath(); c.fill();
    c.strokeStyle = INK.ripple; c.lineWidth = 0.35;
    for (let i = 0; i < 30; i++) { const u = R.float(), a = this.along(up, u), z = this.along(down, u), v = 0.2 + R.float() * 0.6, x = mid(a[0], z[0], v), y = mid(a[1], z[1], v); c.beginPath(); c.moveTo(x - 1.6, y); c.quadraticCurveTo(x, y - 0.8, x + 1.6, y); c.stroke(); }

    // Houses: every block is a few rows of roofs, or once in a while a park.
    const quad = (q, u0, v0, u1, v1) => { const at = (u, v) => [0, 1].map((d) => (q[0][d] * (1 - u) + q[1][d] * u) * (1 - v) + (q[3][d] * (1 - u) + q[2][d] * u) * v); c.beginPath(); [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].forEach(([u, v], i) => (i ? c.lineTo(...at(u, v)) : c.moveTo(...at(u, v)))); c.closePath(); return at; };
    const parks = new Set(Array.from({ length: 4 }, () => R.int(m.blocks.length)));
    m.blocks.forEach((bl, n) => {
      const park = parks.has(n);
      for (const q of bl.cells) {
        const at = quad(q, 0, 0, 1, 1);
        c.fillStyle = park ? INK.park : INK.pavement; c.fill();
        if (park) { c.fillStyle = "#33594a"; for (let i = 0; i < 9; i++) tree(...at(0.2 + R.float() * 0.6, 0.2 + R.float() * 0.6), 1 + R.float() * 1.3); continue; }
        const nx = 3, ny = 3;
        for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
          if (i === 1 && j === 1) continue; // the back yards
          const e = 0.13, w = (1 - 2 * e) / nx, h = (1 - 2 * e) / ny;
          quad(q, e + i * w + 0.012, e + j * h + 0.012, e + (i + 1) * w - 0.012, e + (j + 1) * h - 0.012);
          c.fillStyle = R.pick(ROOFS); c.fill();
          if (R.float() < 0.16) { const [x, y] = at(e + (i + 0.5) * w, e + (j + 0.5) * h); c.fillStyle = "rgba(255,210,120,.75)"; c.fillRect(x - 0.35, y - 0.35, 0.7, 0.7); }
        }
      }
    });
    for (const [wide, col] of [[4, INK.pavement], [1.5, INK.street]]) for (const s of m.streets) { c.strokeStyle = s.bridge && wide < 3 ? INK.bridge : col; c.lineWidth = wide; c.beginPath(); c.moveTo(...p(m.corners[s.a])); c.lineTo(...p(m.corners[s.b])); c.stroke(); }
    // The spots you can stand on.
    const r = Math.max(2.4, Math.min(8, k * 1.05)) / k;
    for (const s of m.spots) { c.beginPath(); c.arc(s.x, s.y, r, 0, TAU); c.fillStyle = INK.spot; c.strokeStyle = "#1a2240"; c.lineWidth = r * 0.6; c.stroke(); c.fill(); }
    // Street names, once you're close enough to read them.
    if (k > 4.2) {
      const px = Math.max(2.1, 11 / k);
      c.font = `600 ${px}px "Barlow Semi Condensed", sans-serif`; c.textAlign = "center"; c.textBaseline = "middle";
      for (const { name, street } of m.names) {
        const { a, b: e } = m.streets[street], A = m.corners[a], B = m.corners[e];
        let turn = Math.atan2(B.y - A.y, B.x - A.x);
        if (turn > Math.PI / 2 - 0.2) turn -= Math.PI;
        c.save(); c.translate((A.x + B.x) / 2, (A.y + B.y) / 2); c.rotate(turn);
        c.strokeStyle = "rgba(20,27,48,.85)"; c.lineWidth = px * 0.3; c.fillStyle = "#c3cdea";
        c.strokeText(name, 0, -r - px * 0.72); c.fillText(name, 0, -r - px * 0.72);
        c.restore();
      }
    }
    return { b, cam };
  }
  drawBase() {
    const c = this.c, still = !this.goal && !this.held, same = (o) => o && o.cam.x === this.cam.x && o.cam.y === this.cam.y && o.cam.z === this.cam.z;
    this.whole ??= this.town({ x: this.map.w / 2, y: this.map.h / 2, z: 1 });
    if (still && this.cam.z > 1 && !same(this.sharp)) this.sharp = this.town({ ...this.cam });
    c.setTransform(1, 0, 0, 1, 0, 0);
    const paint = (o) => {
      const f = this.cam.z / o.cam.z, x = (this.w / 2 - (this.cam.x - o.cam.x) * this.k) * this.dpr, y = (this.h / 2 - (this.cam.y - o.cam.y) * this.k) * this.dpr;
      c.drawImage(o.b, x - (this.w / 2) * this.dpr * f, y - (this.h / 2) * this.dpr * f, o.b.width * f, o.b.height * f);
    };
    if (!same(this.sharp)) paint(this.whole);
    if (this.sharp && this.cam.z > 1) paint(this.sharp);
    c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
  }

  // ---- What stands on it --------------------------------------------------------------------------------------
  disc(c, i, r, fill, line = null, width = 2) { c.beginPath(); c.arc(...this.mid(i), r, 0, TAU); c.fillStyle = fill; c.fill(); if (line) { c.strokeStyle = line; c.lineWidth = width; c.stroke(); } }
  /** Something at its own size: icons are drawn around (0, 0) in pixels. */
  put(c, [x, y], s, fn) { c.save(); c.translate(x, y); c.scale(s, s); fn(); c.restore(); }
  house(c, x, y, r, fill, line = "#0f1628") {
    c.fillStyle = fill; c.strokeStyle = line; c.lineWidth = 2; c.beginPath();
    c.moveTo(x, y - r); c.lineTo(x + r, y - r * 0.1); c.lineTo(x + r * 0.68, y - r * 0.1); c.lineTo(x + r * 0.68, y + r * 0.8); c.lineTo(x - r * 0.68, y + r * 0.8); c.lineTo(x - r * 0.68, y - r * 0.1); c.lineTo(x - r, y - r * 0.1); c.closePath(); c.stroke(); c.fill();
  }
  /** A false clue: a glove they can stare at all night. */
  glove(c, x, y) {
    c.save(); c.translate(x, y);
    c.fillStyle = "#33b5a6"; c.strokeStyle = "#0f1628"; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, 10.5, 0, TAU); c.stroke(); c.fill();
    c.strokeStyle = "#fff"; c.lineCap = "round"; c.lineWidth = 2.5; c.beginPath();
    for (const [dx, top] of [[-2.9, -4.6], [0, -6], [2.9, -4.8]]) { c.moveTo(dx, 0); c.lineTo(dx, top); }
    c.moveTo(-3.4, 2.6); c.lineTo(-6, -0.8); c.stroke();
    c.fillStyle = "#fff"; c.beginPath(); c.roundRect(-4.2, -1, 8.4, 7, 2); c.fill();
    c.restore();
  }
  bag(c, x, y, on, pulse, nr = 0) {
    c.save(); c.translate(x, y);
    if (on) { c.strokeStyle = INK.lit; c.globalAlpha = 0.7 * (1 - pulse); c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 13 + pulse * 12, 0, TAU); c.stroke(); }
    c.globalAlpha = on ? 1 : 0.45; c.fillStyle = INK.lit; c.strokeStyle = "#0f1628"; c.lineWidth = 2;
    c.beginPath(); c.moveTo(-4, -6); c.bezierCurveTo(-14, 1, -12, 11, 0, 11); c.bezierCurveTo(12, 11, 14, 1, 4, -6); c.lineTo(6, -11); c.lineTo(-6, -11); c.closePath(); c.stroke(); c.fill();
    c.strokeStyle = "#6b4a00"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(-5, -5.5); c.lineTo(5, -5.5); c.stroke();
    if (nr) { c.fillStyle = "#1b2030"; c.font = '800 13px "Barlow Semi Condensed", sans-serif'; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(nr, 0, 3.6); }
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

  /** What you can't see from here: a small sign at the edge, pointing that way. */
  signpost(c, [x, y], col, fn) {
    const e = 19, X = Math.max(e, Math.min(this.w - e, x)), Y = Math.max(e, Math.min(this.h - e - (X > this.w - 72 ? 54 : 0), y)); // not under the zoom button
    if (Math.hypot(X - x, Y - y) < e + 6) return false;
    this.put(c, [X, Y], 0.8, () => { c.rotate(Math.atan2(y - Y, x - X)); c.fillStyle = col; c.strokeStyle = "#0f1628"; c.lineWidth = 2; c.beginPath(); c.moveTo(22, 0); c.lineTo(12, -8); c.lineTo(12, 8); c.closePath(); c.stroke(); c.fill(); c.beginPath(); c.arc(0, 0, 15, 0, TAU); c.fillStyle = "rgba(16,24,48,.85)"; c.fill(); });
    this.put(c, [X, Y], 0.8, fn);
    return true;
  }

  draw(v) {
    this.drawBase();
    const c = this.c, t = v.time, pulse = (t * 0.7) % 1, z = this.size, r = this.dot;
    c.lineCap = "round"; c.lineJoin = "round";
    if (v.belief) {
      const top = Math.max(0.12, ...v.belief.at);
      v.belief.at.forEach((p, i) => { if (p > 0.004) { const q = Math.sqrt(p / top); this.disc(c, i, r + 3 + 7 * z * q, `rgba(255,70,50,${0.25 + 0.65 * q})`); } });
    }
    for (const [w, col] of [[7 * z, "rgba(255,210,87,.25)"], [2.6 * z, "rgba(255,210,87,.9)"]]) for (const way of v.ways || []) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); way.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.stroke(); }
    if (v.trail && v.trail.length > 1) for (const [w, col] of [[5.5 * z, "rgba(15,22,40,.8)"], [3 * z, INK.you]]) { c.strokeStyle = col; c.lineWidth = w; c.setLineDash([1, 7 * z]); c.beginPath(); v.trail.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.stroke(); c.setLineDash([]); }
    for (const s of v.spots || []) { this.disc(c, s, r + 5.5 * z, "rgba(255,210,87,.35)"); this.disc(c, s, r + 2 * z, INK.lit, "#1b2030", 1.6); }
    if (v.belief) {
      const top = Math.max(...v.belief.hide);
      if (top > 0) v.belief.hide.forEach((p, i) => { if (p > top * 0.12 && p > 0.003) this.put(c, this.mid(i), z, () => this.house(c, 0, 0, 4 + 7 * Math.sqrt(p / top), "#d7a6ff")); });
    }
    for (const j of v.jobs || []) this.put(c, this.mid(j.s), Math.max(0.9, z), () => this.bag(c, 0, 0, j.on, pulse, j.nr));
    for (const f of v.fakes || []) this.put(c, this.mid(f.s), z, () => this.glove(c, 0, 0));
    for (const a of v.asks || []) this.put(c, this.mid(a.s), z * (a.pop === undefined ? 1 : 1 + 0.7 * (1 - a.pop)), () => (a.yes ? this.print(c, 0, 0) : this.none(c, 0, 0)));
    const home = () => { this.house(c, 0, -2, 12, INK.home); c.fillStyle = "#1c5a2a"; c.fillRect(-2.2, 1, 4.4, 6.5); };
    if (v.home >= 0) this.put(c, this.mid(v.home), z, home);
    if (v.sel >= 0) { this.disc(c, v.sel, r + 7 * z, "rgba(255,138,76,.55)", "#fff", 2.6); this.disc(c, v.sel, r, "#fff"); }
    if (v.alarm) { c.strokeStyle = INK.red; c.lineWidth = 4; c.beginPath(); c.arc(...this.mid(v.alarm.s), (12 + v.alarm.f * 12) * z, 0, TAU); c.stroke(); }
    if (v.you) this.put(c, v.you, z, () => this.you(c, 0, 0, pulse));
    for (const o of v.officers || []) this.put(c, o.p, z, () => this.officer(c, 0, 0, o.busy));
    // Zoomed in: which way home is, and the officers you don't see.
    if (this.cam.z > 1.02) {
      for (const o of v.officers || []) this.signpost(c, o.p, INK.blue, () => this.officer(c, 0, 0, false));
      if (v.home >= 0) this.signpost(c, this.mid(v.home), INK.home, home);
      if (v.you) this.signpost(c, v.you, INK.you, () => { c.translate(0, 9); c.scale(0.62, 0.62); this.you(c, 0, 0, 1); });
    }
  }
}
