// The camera: high above, tilted a little (north stays up on the screen), following a car and looking
// ahead in the direction it moves, so you see the next bend coming. It rises a little at speed and
// shakes when something big happens nearby.
import { THREE } from "./geo.js";
import { CONFIG } from "../config.js";

const K = CONFIG.camera;

export class FollowCamera {
  constructor(aspect) {
    this.cam = new THREE.PerspectiveCamera(K.fov, aspect, 2, 900);
    this.x = 0; this.y = 0; this.ax = 0; this.ay = 0; this.lift = 0;
    this.shakeT = 0; this.shakeK = 0;
  }

  /** Jump straight to a car (a new race). */
  snap(car) {
    this.x = car.x; this.y = car.y; this.ax = Math.cos(car.h) * 6; this.ay = Math.sin(car.h) * 6; this.lift = 0;
    this.place(0);
  }

  shake(power) { this.shakeK = Math.max(this.shakeK, power); this.shakeT = 0.35; }

  update(dt, car) {
    if (!car) return this.place(dt);
    // Look ahead along the velocity; more sideways than up and down, as the screen is wide.
    const ax = Math.max(-K.aheadMax, Math.min(K.aheadMax, car.vx * K.ahead));
    const ay = Math.max(-K.aheadMaxY, Math.min(K.aheadMaxY, car.vy * K.ahead));
    const k = 1 - Math.exp(-K.follow * 0.45 * dt);
    this.ax += (ax - this.ax) * k; this.ay += (ay - this.ay) * k;
    const f = 1 - Math.exp(-K.follow * 2.2 * dt);
    this.x += (car.x - this.x) * f; this.y += (car.y - this.y) * f;
    const sp = Math.hypot(car.vx, car.vy);
    this.lift += (sp * K.speedLift - this.lift) * (1 - Math.exp(-1.5 * dt));
    this.place(dt);
  }

  place(dt) {
    const h = K.height + this.lift, tx = this.x + this.ax, tz = this.y + this.ay;
    let sx = 0, sz = 0;
    if (this.shakeT > 0) {
      this.shakeT -= dt;
      const a = this.shakeK * Math.max(0, this.shakeT / 0.35);
      sx = (Math.random() - 0.5) * a; sz = (Math.random() - 0.5) * a;
    } else this.shakeK = 0;
    this.cam.position.set(tx + sx, h, tz + Math.tan(K.tilt) * h + sz);
    this.cam.lookAt(tx + sx, 0, tz + sz);
  }
}
