// Input in landscape. Three touch schemes, to compare on a real phone (milestone M0):
//   zones  hold the left part of the screen to steer left, the right part to steer right; the car
//          accelerates by itself and holding both sides brakes
//   stick  a floating stick on the left: the car turns towards where you point (up is always up)
//   tilt   turn the phone like a wheel; the car accelerates by itself, touch the left half to brake
// The weapon buttons sit bottom right and never steer. With auto-fire on, the gun fires by itself
// when a car is in its sights. Keyboard: arrows or WASD, Space fires, Shift drops a mine, E turbo,
// Q oil, X handbrake. A gamepad: left stick, triggers, A fire, B mine, X turbo, Y oil, RB handbrake.
import { CONFIG } from "../config.js";
import { clamp, wrapAngle } from "../rng.js";

const T = CONFIG.touch;
const IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

export class Controls {
  constructor(layer, el) {
    this.layer = layer; this.el = el;
    this.scheme = "zones";
    this.enabled = false;
    this.autoFire = true;
    this.zones = new Map();           // pointerId → -1 (left) or 1 (right)
    this.stick = { id: null, x0: 0, y0: 0, x: 0, y: 0 };
    this.keys = new Set();
    this.held = { fire: false };
    this.once = { mine: false, turbo: false, oil: false };
    this.tiltRaw = 0; this.tiltZero = null; this.tiltOk = false;
    this.lastTouch = 0; this.usedKeys = false;
    this.onPause = null;

    layer.addEventListener("pointerdown", (e) => this.down(e));
    addEventListener("pointermove", (e) => this.move(e), { passive: true });
    addEventListener("pointerup", (e) => this.up(e));
    addEventListener("pointercancel", (e) => this.up(e));
    for (const [name, b] of Object.entries(el.buttons)) {
      b.addEventListener("pointerdown", (e) => {
        e.preventDefault(); e.stopPropagation();
        if (!this.enabled) return;
        this.lastTouch = performance.now();
        if (name === "fire") { this.held.fire = true; b.setPointerCapture(e.pointerId); } else this.once[name] = true;
        b.classList.add("down");
      });
      const off = () => { if (name === "fire") this.held.fire = false; b.classList.remove("down"); };
      b.addEventListener("pointerup", off); b.addEventListener("pointercancel", off); b.addEventListener("lostpointercapture", off);
    }
    addEventListener("keydown", (e) => {
      if (!this.enabled) return;
      if (e.code === "Escape" || e.code === "KeyP") { if (this.onPause) this.onPause(); return; }
      if (!this.keys.has(e.code)) {
        if (e.code === "ShiftLeft" || e.code === "ShiftRight") this.once.mine = true;
        if (e.code === "KeyE") this.once.turbo = true;
        if (e.code === "KeyQ") this.once.oil = true;
      }
      this.keys.add(e.code);
      this.usedKeys = true;
      if (e.code.startsWith("Arrow") || e.code === "Space") e.preventDefault();
    });
    addEventListener("keyup", (e) => this.keys.delete(e.code));
    addEventListener("blur", () => this.release());
    addEventListener("devicemotion", (e) => this.motion(e));
  }

  setScheme(s) {
    this.scheme = s;
    this.release();
    document.body.dataset.scheme = s;
  }

  /** iOS asks before giving tilt; this must run from a tap. */
  static async askTilt() {
    try {
      if (window.DeviceMotionEvent && typeof DeviceMotionEvent.requestPermission === "function") return (await DeviceMotionEvent.requestPermission()) === "granted";
    } catch (e) { return false; }
    return true;
  }

  motion(e) {
    const g = e.accelerationIncludingGravity;
    if (!g || g.x == null) return;
    const a = (screen.orientation && screen.orientation.angle) ?? window.orientation ?? 0;
    // The gravity reading along the screen's right-hand edge, as a share of g (iOS reports it the other way round).
    let r = a === 90 ? g.y : a === 270 || a === -90 ? -g.y : a === 180 ? g.x : -g.x;
    if (IOS) r = -r;
    this.tiltRaw = clamp(r / 9.81, -1, 1);
    this.tiltOk = true;
  }

  /** Where the phone is held now counts as straight ahead. */
  calibrate() { this.tiltZero = this.tiltRaw; }

  down(e) {
    if (!this.enabled) return;
    this.lastTouch = performance.now();
    const x = e.clientX, w = innerWidth;
    if (this.scheme === "stick") {
      if (x < w * 0.55 && this.stick.id === null) {
        Object.assign(this.stick, { id: e.pointerId, x0: x, y0: e.clientY, x: 0, y: 0 });
        this.el.stick.style.transform = `translate(${x}px, ${e.clientY}px)`;
        this.el.knob.style.transform = "";
        this.el.stick.classList.add("on");
      }
    } else {
      this.zones.set(e.pointerId, x < w * T.zoneSplit ? -1 : 1);
      this.showZones();
    }
    e.preventDefault();
  }

  move(e) {
    if (e.pointerId !== this.stick.id) {
      // A thumb sliding across the middle switches side.
      if (this.zones.has(e.pointerId)) { this.zones.set(e.pointerId, e.clientX < innerWidth * T.zoneSplit ? -1 : 1); this.showZones(); }
      return;
    }
    const R = T.stickRadius;
    let dx = e.clientX - this.stick.x0, dy = e.clientY - this.stick.y0;
    const d = Math.hypot(dx, dy);
    if (d > R * 1.5) {
      const k = (d - R * 1.5) / d;
      this.stick.x0 += dx * k; this.stick.y0 += dy * k;
      this.el.stick.style.transform = `translate(${this.stick.x0}px, ${this.stick.y0}px)`;
      dx = e.clientX - this.stick.x0; dy = e.clientY - this.stick.y0;
    }
    const len = Math.min(1, Math.hypot(dx, dy) / R), a = Math.atan2(dy, dx);
    this.stick.x = Math.cos(a) * len; this.stick.y = Math.sin(a) * len;
    this.el.knob.style.transform = `translate(${this.stick.x * R}px, ${this.stick.y * R}px)`;
  }

  up(e) {
    if (e.pointerId === this.stick.id) { Object.assign(this.stick, { id: null, x: 0, y: 0 }); this.el.stick.classList.remove("on"); }
    if (this.zones.delete(e.pointerId)) this.showZones();
  }

  showZones() {
    let l = false, r = false;
    for (const s of this.zones.values()) { if (s < 0) l = true; else r = true; }
    this.el.zoneL.classList.toggle("on", l);
    this.el.zoneR.classList.toggle("on", r);
  }

  release() {
    this.zones.clear(); this.showZones();
    Object.assign(this.stick, { id: null, x: 0, y: 0 });
    this.el.stick.classList.remove("on");
    this.keys.clear();
    this.held.fire = false;
    this.once.mine = this.once.turbo = this.once.oil = false;
    for (const b of Object.values(this.el.buttons)) b.classList.remove("down");
  }

  /** This step's controls for the car. inSights(): is a car in front of the gun? */
  read(car, inSights) {
    const out = { steer: 0, throttle: 0, brake: 0, handbrake: false, fire: false, mine: false, oil: false, turbo: false };
    const k = this.keys;
    const kx = (k.has("ArrowRight") || k.has("KeyD") ? 1 : 0) - (k.has("ArrowLeft") || k.has("KeyA") ? 1 : 0);
    const ku = k.has("ArrowUp") || k.has("KeyW"), kd = k.has("ArrowDown") || k.has("KeyS");
    let pad = null;
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    for (const p of pads) if (p && p.connected) { pad = p; break; }
    if (kx || ku || kd || k.size) {
      out.steer = kx; out.throttle = ku ? 1 : 0; out.brake = kd ? 1 : 0;
      out.handbrake = k.has("KeyX");
      out.fire = k.has("Space");
    } else if (pad && (pad.buttons.some((b) => b && b.pressed) || Math.abs(pad.axes[0] || 0) > 0.2)) {
      const dz = (v) => (Math.abs(v) < 0.12 ? 0 : v);
      const b = (i) => (pad.buttons[i] ? pad.buttons[i].value || (pad.buttons[i].pressed ? 1 : 0) : 0);
      out.steer = dz(pad.axes[0] || 0) + b(15) - b(14);
      out.throttle = Math.max(b(7), b(12)); out.brake = Math.max(b(6), b(13));
      out.fire = b(0) > 0.5; out.handbrake = b(5) > 0.5;
      this.padEdge(pad);
      if (b(9) > 0.5 && this.onPause) this.onPause();
    } else if (this.scheme === "stick") {
      const len = Math.hypot(this.stick.x, this.stick.y);
      if (len > 0.18) {
        // Screen up is north on the track: the stick's direction is where the car should head.
        const want = Math.atan2(this.stick.y, this.stick.x), diff = wrapAngle(want - car.h);
        out.steer = clamp(diff * 2.4, -1, 1);
        out.throttle = Math.abs(diff) > 2.3 && Math.hypot(car.vx, car.vy) > 8 ? 0.3 : Math.min(1, len * 1.2);
      }
    } else {
      let l = false, r = false;
      for (const s of this.zones.values()) { if (s < 0) l = true; else r = true; }
      if (this.scheme === "tilt") {
        if (this.tiltZero === null) this.calibrate();
        out.steer = clamp((this.tiltRaw - this.tiltZero) / Math.sin(T.tiltRange), -1, 1);
        if (Math.abs(out.steer) < 0.06) out.steer = 0;
        out.throttle = l ? 0 : 1; out.brake = l ? 1 : 0;
      } else if (l && r) { out.brake = 1; }
      else { out.steer = (r ? 1 : 0) - (l ? 1 : 0); out.throttle = 1; }
    }
    if (this.held.fire) out.fire = true;
    if (!out.fire && this.autoFire && !this.usedKeys && inSights()) out.fire = true;
    out.mine = this.once.mine; out.turbo = this.once.turbo; out.oil = this.once.oil;
    this.once.mine = this.once.turbo = this.once.oil = false;
    return out;
  }

  /** Gamepad buttons that act once per press. */
  padEdge(pad) {
    const prev = this.padPrev || [];
    const now = pad.buttons.map((b) => !!(b && b.pressed));
    if (now[1] && !prev[1]) this.once.mine = true;
    if (now[2] && !prev[2]) this.once.turbo = true;
    if (now[3] && !prev[3]) this.once.oil = true;
    this.padPrev = now;
  }
}
