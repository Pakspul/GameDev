// One car: an arcade tyre model on a flat plane. Position, heading, velocity and spin; the engine pushes
// along the heading, the tyres take away sideways speed up to their grip (more than that and the car
// slides), steering sets how fast the car turns. The handbrake lowers rear grip, so the car drifts.
// Same input, same result: no randomness in here.
import { CONFIG } from "../config.js";
import { clamp } from "../rng.js";

/** What a car can do, from its class, its upgrade levels and whether it has a ram plate. */
export function specOf(cls, up = {}, ram = false) {
  const c = CONFIG.cars[cls] || CONFIG.cars.tincan, U = CONFIG.upgrades;
  const lv = (k) => clamp(up[k] | 0, 0, U.max);
  return {
    cls,
    top: c.top * (1 + U.engine.top * lv("engine")),
    accel: c.accel * (1 + U.engine.accel * lv("engine")),
    grip: c.grip * (1 + U.tyres.grip * lv("tyres")),
    turn: c.turn * (1 + U.tyres.turn * lv("tyres")),
    hp: Math.round(c.hp * (1 + U.armour.hp * lv("armour"))),
    mass: c.mass * (1 + U.armour.mass * lv("armour")),
    ram: (1 + U.armour.ram * lv("armour")) * (ram ? CONFIG.ram.plate : 1),
    ramPlate: !!ram,
    gunDamage: CONFIG.gun.damage * (1 + U.gun.damage * lv("gun")),
    gunRate: CONFIG.gun.rate * (1 + U.gun.rate * lv("gun")),
    length: c.length, width: c.width,
    cap: { ammo: c.ammo, mines: c.mines, oil: c.oil, turbo: c.turbo },
  };
}

export class Car {
  /** e: { id, name, color, cls, up, ram, hp (share 0..1), stock, player, ai } and where it starts. */
  constructor(e, at) {
    this.id = e.id; this.name = e.name; this.color = e.color; this.player = !!e.player;
    this.spec = specOf(e.cls, e.up, e.ram);
    this.hpMax = this.spec.hp;
    this.hp = Math.max(1, Math.round(this.hpMax * clamp(e.hp ?? 1, 0, 1)));
    this.stock = { ammo: 0, mines: 0, oil: 0, turbo: 0, ...(e.stock || {}) };
    this.x = at.x; this.y = at.y; this.h = at.heading;
    this.vx = 0; this.vy = 0; this.w = 0; this.steer = 0; this.speed = 0; this.slip = 0;
    this.hl = this.spec.length / 2; this.hw = this.spec.width / 2;
    this.r = this.hw * 1.02;                 // two circles along the car, for car-against-car hits
    this.off = this.hl - this.r;
    this.reach = this.hl + 0.2;
    this.inertia = this.spec.mass * (this.spec.length ** 2 + this.spec.width ** 2) / 12 * 1.6;
    this.turboT = 0; this.oilT = 0; this.spinDir = 1; this.gunCD = 0; this.dropCD = 0;
    this.hop = 0; this.hopV = 0;             // height and upward speed after a blast (drawn only)
    this.wrecked = false; this.wreckT = 0;
    this.lastHitBy = null; this.lastHitT = -99;
    this.surface = 1;
    this.skid = false; this.braking = false; this.firing = false;
    // Race bookkeeping (src/sim/race.js fills these in).
    this.seg = -1; this.s = 0; this.lat = 0; this.dist = 0; this.lap = 0;
    this.finished = false; this.finishT = 0; this.place = 0;
    this.wrecks = []; this.cashPicks = 0; this.lapStart = 0; this.bestLap = 0; this.dealt = 0;
    this.ai = e.ai ? { ...e.ai } : null;
  }

  get health() { return this.hp / this.hpMax; }

  /** One physics step. input: { steer −1..1 (right +), throttle 0..1, brake 0..1, handbrake } */
  step(dt, input) {
    const H = CONFIG.handling, sp = this.spec;
    this.hopV -= 30 * dt; this.hop = Math.max(0, this.hop + this.hopV * dt); if (this.hop === 0) this.hopV = 0;
    if (this.wrecked) {
      const k = Math.max(0, 1 - 2.5 * dt);
      this.vx *= k; this.vy *= k; this.w *= Math.max(0, 1 - 3 * dt);
      this.x += this.vx * dt; this.y += this.vy * dt; this.h += this.w * dt;
      this.speed = Math.hypot(this.vx, this.vy); this.skid = false; this.braking = false;
      return;
    }
    this.steer += clamp(clamp(input.steer, -1, 1) - this.steer, -H.steerRate * dt, H.steerRate * dt);
    const c = Math.cos(this.h), s = Math.sin(this.h);
    let vf = this.vx * c + this.vy * s, vr = -this.vx * s + this.vy * c;

    // Damage takes away top speed; the turbo adds to it.
    const hurt = 1 - this.health;
    const T = CONFIG.turbo, turbo = this.turboT > 0;
    const top = sp.top * (1 - (1 - CONFIG.damage.slowest) * hurt ** 1.5) * (turbo ? T.top : 1);
    const acc = sp.accel * (turbo ? T.accel : 1);
    const thr = clamp(input.throttle || 0, 0, 1), brk = clamp(input.brake || 0, 0, 1);
    if (thr > 0) {
      if (vf < -0.5) vf = Math.min(0, vf + H.brake * thr * dt);
      else if (vf < top) vf += acc * thr * clamp((top - vf) / (top * 0.35), 0, 1) * dt;
    }
    if (brk > 0) {
      if (vf > 0.3) vf = Math.max(0, vf - H.brake * brk * dt);
      else vf = Math.max(-H.reverse, vf - acc * 0.6 * brk * dt);
    }
    if (!thr && !brk) { const r = H.rolling * dt; vf = Math.abs(vf) <= r ? 0 : vf - Math.sign(vf) * r; }
    if (vf > top) vf -= (vf - top) * 1.5 * dt;     // after a turbo, or when damage slows the car
    vf -= vf * H.drag * dt;

    // Tyres: sideways speed is taken away up to the grip; beyond that the car slides (and loses speed).
    let grip = sp.grip * this.surface * (this.oilT > 0 ? CONFIG.oil.grip : 1);
    if (input.handbrake) grip *= H.handbrakeGrip;
    const dv = grip * dt;
    this.slip = Math.abs(vr);
    vr = Math.abs(vr) <= dv ? 0 : vr - Math.sign(vr) * dv;
    vf -= Math.sign(vf) * Math.min(Math.abs(vf), H.scrub * this.slip * dt);

    // Steering: the car has to roll to turn, and at speed it turns no faster than its tyres can hold.
    const roll = Math.min(1, Math.abs(vf) / H.turnSpeed);
    const hold = H.gripTurn * grip / Math.max(1, Math.abs(vf));
    const dir = vf >= -0.2 ? 1 : -1;
    const most = Math.min(H.turnRate * sp.turn * roll, hold * (input.handbrake ? H.handbrakeTurn / H.handbrakeGrip : 1));
    let target = this.steer * most * dir;
    if (this.oilT > 0) target += this.spinDir * CONFIG.oil.spin * roll;
    // A car spinning after a hit only slowly comes back under control.
    const follow = H.yawFollow * (this.slip > 6 ? 0.35 : 1);
    this.w += (target - this.w) * Math.min(1, follow * dt);
    this.h += this.w * dt;

    this.vx = vf * c - vr * s; this.vy = vf * s + vr * c;
    this.x += this.vx * dt; this.y += this.vy * dt;
    this.speed = vf;
    this.skid = this.slip > H.skidAt || (brk > 0.5 && vf > 8) || (!!input.handbrake && Math.abs(vf) > 6);
    this.braking = brk > 0 && vf > 0.5;
    if (this.turboT > 0) this.turboT -= dt;
    if (this.oilT > 0) this.oilT -= dt;
    if (this.gunCD > 0) this.gunCD -= dt;
    if (this.dropCD > 0) this.dropCD -= dt;
  }

  /** Damage from someone (or null: a wall). Returns true if this wrecked the car. */
  hurt(hp, by, t) {
    if (this.wrecked || hp <= 0) return false;
    this.hp -= hp;
    if (by && by !== this.id) { this.lastHitBy = by; this.lastHitT = t; }
    if (this.hp > 0) return false;
    this.hp = 0; this.wrecked = true; this.wreckT = t; this.turboT = 0;
    return true;
  }
}
