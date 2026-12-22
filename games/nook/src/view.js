// The window on the scene: where it looks and how close. Pure maths, no DOM (tests/nook/rules.test.mjs).
// Scene units: x to the right, y down. `s` is CSS pixels per unit; (cx, cy) the scene point in the middle.
import { CONFIG } from "./config.js";

export class View {
  constructor(sceneW, sceneH) {
    this.W = sceneW; this.H = sceneH;
    this.w = this.h = 1; this.left = this.top = 0;
    this.s = 0; this.cx = sceneW / 2; this.cy = sceneH / 2;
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
  clamp() {
    this.s = Math.min(this.max, Math.max(this.min, this.s));
    const hw = this.w / this.s / 2, hh = this.h / this.s / 2;
    this.cx = Math.min(this.W - hw, Math.max(hw, this.cx));
    this.cy = Math.min(this.H - hh, Math.max(hh, this.cy));
    return this;
  }
  toScene(px, py) { return [this.cx + (px - this.left - this.w / 2) / this.s, this.cy + (py - this.top - this.h / 2) / this.s]; }
  toPage(x, y) { return [this.left + this.w / 2 + (x - this.cx) * this.s, this.top + this.h / 2 + (y - this.cy) * this.s]; }
  pan(dx, dy) { this.cx -= dx / this.s; this.cy -= dy / this.s; return this.clamp(); }
  /** Zoom by k, keeping the scene point under (px, py) where it is. */
  zoomAt(px, py, k) {
    const [x, y] = this.toScene(px, py);
    this.s = Math.min(this.max, Math.max(this.min, this.s * k));
    const [x2, y2] = this.toScene(px, py);
    this.cx += x - x2; this.cy += y - y2;
    return this.clamp();
  }
  get zoomed() { return this.s > this.min * 1.25; }
}
