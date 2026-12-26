// Where we look from: tilted 40 degrees from straight above. No three.js and no browser, so the tests can check it.
//
// The map lies flat: x to the right, y towards the viewer (as place() in map.js gives it), h up. cam is the point in the
// middle of the screen and how many pixels a unit is there; further away is smaller.
import { place } from "./map.js";

export const TILT = (40 * Math.PI) / 180, FOV = (24 * Math.PI) / 180;
const S = Math.sin(TILT), C = Math.cos(TILT);
/** How high you walk, per kind of land. */
export const TOP = { m: 0.42, h: 0.42, w: 0.42, s: 0.42, f: 0.42, a: 0.24, ice: 0.27, r: 0.54, x: 0.58 };
const EYE = 0.4; // the height that taps and screen points count with

export class Camera {
  constructor() { this.cam = { x: 0, y: 0, s: 30 }; this.goal = null; this.w = this.h = 0; }
  setMap(map) {
    this.map = map;
    this.P = map.cells.map(place);
    const xs = this.P.map((p) => p[0]), ys = this.P.map((p) => p[1]);
    this.box = [Math.min(...xs) - 1.4, Math.min(...ys) - 2.2, Math.max(...xs) + 1.4, Math.max(...ys) + 1.3];
    this.goal = null;
    if (this.w) this.measure();
  }
  size(w, h) {
    this.w = w; this.h = h;
    this.F = h / 2 / Math.tan(FOV / 2);
    this.near = Math.max(24, Math.min(40, w / 12.2));
    if (this.box && w && h) { this.measure(); this.cam = this.clamp(this.cam); }
  }
  /** How far the camera is from the middle. */
  dist(s = this.cam.s) { return this.F / s; }

  /** Map point, height h -> screen. The third number is how many pixels a unit is there. */
  project(x, y, h = EYE, cam = this.cam) {
    const D = this.F / cam.s, dy = y - cam.y, k = this.F / (D - dy * S - h * C);
    return [this.w / 2 + (x - cam.x) * k, this.h / 2 + (dy * C - h * S) * k, k];
  }
  screen(p) { return this.project(p[0], p[1]); }
  /** Screen -> map point. */
  world(sx, sy, cam = this.cam) {
    const D = this.F / cam.s, a = (sx - this.w / 2) / this.F, b = (sy - this.h / 2) / this.F, dy = (b * (D - EYE * C) + EYE * S) / (C + b * S);
    return [cam.x + a * (D - dy * S - EYE * C), cam.y + dy];
  }
  hit(x, y) { const [u, v] = this.world(x, y); let b = -1, d = 1; this.P.forEach((p, i) => { const e = Math.hypot(p[0] - u, p[1] - v); if (e < d) { d = e; b = i; } }); return b; }

  /** How far you see up and down from the middle, at a scale. */
  reach(s) { const c = { x: 0, y: 0, s }; return [-this.world(this.w / 2, 0, c)[1], this.world(this.w / 2, this.h, c)[1]]; }
  /** The scale at which the whole route fits. */
  measure() {
    const b = this.box, fits = (s) => {
      const c = this.fit(b[0], b[1], s, true);
      if (this.project(...this.P[this.map.finish[0]], 3, c)[1] < 4) return false; // the lighthouse is tall
      return this.P.every(([x, y]) => { const [u, v, k] = this.project(x, y, EYE, c); return u > k && u < this.w - k && v > k * 1.6 && v < this.h - k; });
    };
    let lo = 1, hi = this.near;
    if (fits(hi)) lo = hi; else for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; }
    this.whole = lo;
  }
  get zoomed() { return this.cam.s > this.whole * 1.05; }
  fit(x, y, s, middle) {
    const b = this.box, hw = this.w / 2 / s, [up, down] = this.reach(s);
    const f = (v, a, z, u, d) => (middle || z - a <= u + d ? (a + z + u - d) / 2 : Math.max(a + u, Math.min(z - d, v)));
    return { x: f(x, b[0], b[2], hw, hw), y: f(y, b[1], b[3], up, down), s };
  }
  clamp({ x, y, s }) { s = Math.max(this.whole, Math.min(70, s)); return this.fit(x, y, s, s <= this.whole * 1.001); }

  go(x, y, s, now) { const g = this.clamp({ x, y, s }); if (now) { this.cam = g; this.goal = null; } else this.goal = g; }
  /** Zoom to s with map point p under screen point (sx, sy): what's between the fingers stays there. */
  hold(p, sx, sy, s) {
    const c = { ...this.cam, s: this.clamp({ ...this.cam, s }).s }, q = this.world(sx, sy, c);
    this.go(c.x + p[0] - q[0], c.y + p[1] - q[1], c.s, true);
  }
  /** Glide towards the goal; true while it moves. */
  glide(dt) {
    const g = this.goal, c = this.cam;
    if (!g) return false;
    const k = 1 - Math.exp(-dt * 7);
    c.x += (g.x - c.x) * k; c.y += (g.y - c.y) * k; c.s += (g.s - c.s) * k;
    if (Math.hypot(g.x - c.x, g.y - c.y) * c.s < 0.6 && Math.abs(g.s - c.s) < 0.08) { this.cam = { ...g }; this.goal = null; }
    return true;
  }
}
