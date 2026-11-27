// Input: drag anywhere to fly (relative, so your thumb never covers the ship), keys and a gamepad.
// Lifting the finger can pause the game (a setting). A quick double tap fires the special.
// The result is one input object the engine reads each step: { tx, ty } or { dx, dy }, and `special`.
import { CONFIG, W, H } from "../config.js";

const X0 = CONFIG.ship.margin, X1 = W - CONFIG.ship.margin, Y0 = 48, Y1 = H - 22;

export class Controls {
  /** el: the element that takes touches; toField(x, y) turns page px into field units. */
  constructor(el, { toField, scale, onLift, onTouch }) {
    this.el = el; this.toField = toField; this.scale = scale;
    this.onLift = onLift; this.onTouch = onTouch;
    this.input = { tx: null, ty: null, dx: 0, dy: 0, special: false };
    this.sens = 1;                 // the ship moves by sens × the finger's distance
    this.enabled = false;
    this.pid = null; this.start = null; this.ship = null; this.lastUp = 0; this.lastDown = { t: 0, x: 0, y: 0 };
    this.keys = new Set();
    el.addEventListener("pointerdown", (e) => this.down(e));
    el.addEventListener("pointermove", (e) => this.move(e));
    el.addEventListener("pointerup", (e) => this.up(e));
    el.addEventListener("pointercancel", (e) => this.up(e));
    addEventListener("keydown", (e) => this.key(e, true));
    addEventListener("keyup", (e) => this.key(e, false));
    addEventListener("blur", () => this.keys.clear());
  }
  /** The engine's view of the ship, so a new drag starts from where it is. */
  attach(ship) { this.ship = ship; }
  reset() { this.pid = null; this.start = null; this.input.tx = null; this.input.special = false; this.keys.clear(); }

  down(e) {
    if (!this.enabled) return;
    this.onTouch && this.onTouch();
    if (this.pid !== null) return;
    this.pid = e.pointerId;
    this.el.setPointerCapture?.(e.pointerId);
    const now = performance.now();
    // Double tap: two quick taps close together.
    if (now - this.lastDown.t < 300 && Math.hypot(e.clientX - this.lastDown.x, e.clientY - this.lastDown.y) < 40 && now - this.lastUp < 220) this.input.special = true;
    this.lastDown = { t: now, x: e.clientX, y: e.clientY };
    this.start = { x: e.clientX, y: e.clientY, sx: this.ship ? this.ship.x : 0, sy: this.ship ? this.ship.y : 0 };
  }
  move(e) {
    if (e.pointerId !== this.pid || !this.start || !this.enabled) return;
    const k = this.sens / this.scale(), st = this.start;
    let tx = st.sx + (e.clientX - st.x) * k, ty = st.sy + (e.clientY - st.y) * k;
    // Past an edge: move the anchor, so dragging back moves the ship at once (no dead zone).
    if (tx < X0) { st.sx += X0 - tx; tx = X0; } else if (tx > X1) { st.sx -= tx - X1; tx = X1; }
    if (ty < Y0) { st.sy += Y0 - ty; ty = Y0; } else if (ty > Y1) { st.sy -= ty - Y1; ty = Y1; }
    this.input.tx = tx; this.input.ty = ty;
  }
  up(e) {
    if (e.pointerId !== this.pid) return;
    this.pid = null; this.start = null; this.input.tx = null;
    this.lastUp = performance.now();
    if (this.enabled && this.onLift) this.onLift();
  }
  get dragging() { return this.pid !== null; }

  key(e, on) {
    const k = e.key;
    const map = { ArrowLeft: "l", a: "l", A: "l", ArrowRight: "r", d: "r", D: "r", ArrowUp: "u", w: "u", W: "u", ArrowDown: "d", s: "d", S: "d" };
    if (map[k]) { if (on) this.keys.add(map[k]); else this.keys.delete(map[k]); if (this.enabled) e.preventDefault(); }
    if (on && (k === " " || k === "Enter") && this.enabled && !e.repeat) { this.input.special = true; e.preventDefault(); }
  }
  /** Called every frame: keys and the gamepad into dx, dy. */
  poll() {
    let dx = (this.keys.has("r") ? 1 : 0) - (this.keys.has("l") ? 1 : 0);
    let dy = (this.keys.has("d") ? 1 : 0) - (this.keys.has("u") ? 1 : 0);
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    for (const p of pads) {
      if (!p) continue;
      const ax = p.axes[0] || 0, ay = p.axes[1] || 0;
      if (Math.abs(ax) > 0.2) dx += ax;
      if (Math.abs(ay) > 0.2) dy += ay;
      if (p.buttons[14]?.pressed) dx -= 1;
      if (p.buttons[15]?.pressed) dx += 1;
      if (p.buttons[12]?.pressed) dy -= 1;
      if (p.buttons[13]?.pressed) dy += 1;
      const fire = p.buttons[0]?.pressed || p.buttons[1]?.pressed;
      if (fire && !this.padFire) this.input.special = true;
      this.padFire = fire;
      this.padPause = p.buttons[9]?.pressed;
    }
    this.input.dx = Math.max(-1, Math.min(1, dx));
    this.input.dy = Math.max(-1, Math.min(1, dy));
    return this.input;
  }
}
