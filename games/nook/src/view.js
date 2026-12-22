// The window on the scene: where it looks and how close. Pure maths, no DOM (tests/nook/rules.test.mjs).
// Scene units: x to the right, y down. `s` is CSS pixels per unit; (cx, cy) the scene point in the middle.
import { CONFIG } from "./config.js";

export class View {
  constructor(sceneW, sceneH) {
    this.W = sceneW; this.H = sceneH;
    this.w = this.h = 1; this.left = this.top = 0;
    this.s = 0; this.cx = sceneW / 2; this.cy = sceneH / 2;
    this.held = null;
  }
  /** The part of the page the scene is seen through (between the bar and the tray), and the limits that follow. */
  resize(left, top, w, h, dpr = 1, px = 160) {
    const first = !this.s, k = this.s / (this.min || 1);
    Object.assign(this, { left, top, w, h });
    this.min = Math.max(w / this.W, h / this.H);     // the scene always fills the window
    const [lo, hi] = CONFIG.zoom.max;
    this.max = Math.max(this.min * 1.5, Math.min(hi, Math.max(lo, (px * CONFIG.zoom.sharp) / dpr)));
    this.s = first ? this.min : this.min * k;
    this.clamp();
  }
  fit(s) { return Math.min(this.max, Math.max(this.min, s)); }
  /** Keep the window on the picture (when it's zoomed out past the edge, in the middle of it). */
  edge() {
    const hw = Math.min(this.W / 2, this.w / this.s / 2), hh = Math.min(this.H / 2, this.h / this.s / 2);
    this.cx = Math.min(this.W - hw, Math.max(hw, this.cx));
    this.cy = Math.min(this.H - hh, Math.max(hh, this.cy));
    return this;
  }
  clamp() { this.s = this.fit(this.s); return this.edge(); }
  toScene(px, py) { return [this.cx + (px - this.left - this.w / 2) / this.s, this.cy + (py - this.top - this.h / 2) / this.s]; }
  toPage(x, y) { return [this.left + this.w / 2 + (x - this.cx) * this.s, this.top + this.h / 2 + (y - this.cy) * this.s]; }
  pan(dx, dy) { this.cx -= dx / this.s; this.cy -= dy / this.s; return this.clamp(); }
  /** Move so that scene point (x, y) lies under (px, py). */
  put(x, y, px, py) { const [x2, y2] = this.toScene(px, py); this.cx += x - x2; this.cy += y - y2; return this.edge(); }
  /** Zoom by k, keeping the scene point under (px, py) where it is. */
  zoomAt(px, py, k) {
    const [x, y] = this.toScene(px, py);
    this.s = this.fit(this.s * k);
    return this.put(x, y, px, py);
  }
  /** Fingers take hold of the picture: one or two page points [x, y]. Call it whenever their number changes. */
  grab(pts) { const m = middle(pts); this.held = { p: this.toScene(m.x, m.y), d: m.d, s: this.s }; }
  /**
   * The fingers moved: what they hold stays under them. Everything is worked out from where they took hold, so
   * nothing adds up to a drift. Past the closest or the widest zoom it gives way like a rubber band; rest() is
   * where it goes back to.
   */
  follow(pts) {
    const m = middle(pts), h = this.held;
    if (h.d > 8 && m.d > 8) {
      const s = h.s * (m.d / h.d), to = this.fit(s);
      this.s = to * (s / to) ** CONFIG.zoom.give;
    }
    this.put(...h.p, m.x, m.y);
    const [x, y] = this.toScene(m.x, m.y);
    if (Math.hypot(x - h.p[0], y - h.p[1]) > 1e-6) h.p = [x, y];        // it ran into the edge: hold on where we are
    return this;
  }
  /** Where to settle when the fingers let go beyond a limit: { cx, cy, s }, or null when all is fine. */
  rest(px, py) {
    const s = this.fit(this.s);
    if (Math.abs(s - this.s) < 1e-6) return null;
    const p = this.toScene(px, py), v = Object.assign(new View(this.W, this.H), this, { s }).put(...p, px, py);
    return { cx: v.cx, cy: v.cy, s };
  }
  /** Part e (0..1) of the way from one window to another, in a straight line on the screen: no swerving. */
  between(a, b, e) {
    this.s = a.s * (b.s / a.s) ** e;
    const u = Math.abs(b.s / a.s - 1) < 1e-4 ? e : (1 / this.s - 1 / a.s) / (1 / b.s - 1 / a.s);
    this.cx = a.cx + (b.cx - a.cx) * u; this.cy = a.cy + (b.cy - a.cy) * u;
    return this;
  }
  get zoomed() { return this.s > this.min * 1.25; }
}
const middle = (pts) => pts.length < 2 ? { x: pts[0][0], y: pts[0][1], d: 0 }
  : { x: (pts[0][0] + pts[1][0]) / 2, y: (pts[0][1] + pts[1][1]) / 2, d: Math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]) };
