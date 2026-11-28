// Weapons. The front gun fires fast rounds that are tested as short rays each step (they can't skip
// through a car); mines are circles that arm after a moment and blow up under the first car to touch
// them; oil is a slick that takes the grip away and spins a car; the turbo is a burst of speed.
import { CONFIG } from "../config.js";

export class Arms {
  constructor(track, rand) {
    this.track = track; this.rand = rand;
    this.bullets = []; this.mines = []; this.oils = [];
    this.loc = {};
  }

  fire(car, events) {
    if (car.gunCD > 0 || car.stock.ammo <= 0 || car.wrecked) return false;
    const G = CONFIG.gun, a = car.h + (this.rand() - 0.5) * 2 * G.spread;
    const c = Math.cos(car.h), s = Math.sin(car.h);
    const x = car.x + c * (car.hl + 0.4), y = car.y + s * (car.hl + 0.4);
    this.bullets.push({ x, y, vx: Math.cos(a) * G.speed + car.vx, vy: Math.sin(a) * G.speed + car.vy, t: 0, owner: car.id, dmg: car.spec.gunDamage, seg: car.seg });
    car.gunCD += 1 / car.spec.gunRate;
    if (car.gunCD < 0) car.gunCD = 0;
    car.stock.ammo--;
    car.firing = true;
    events.push({ type: "gun", car: car.id, x, y });
    return true;
  }

  drop(car, kind, events) {
    if (car.dropCD > 0 || car.wrecked || !(car.stock[kind] > 0)) return false;
    const c = Math.cos(car.h), s = Math.sin(car.h), back = car.hl + (kind === "oil" ? 2.4 : 1.2);
    const x = car.x - c * back, y = car.y - s * back;
    if (kind === "mines") this.mines.push({ x, y, t: 0, owner: car.id });
    else this.oils.push({ x, y, t: 0, owner: car.id, r: CONFIG.oil.radius });
    car.stock[kind]--;
    car.dropCD = 0.45;
    events.push({ type: "drop", kind, car: car.id, x, y });
    return true;
  }

  turbo(car, events) {
    if (car.turboT > 0 || car.wrecked || !(car.stock.turbo > 0)) return false;
    car.stock.turbo--;
    car.turboT = CONFIG.turbo.time;
    events.push({ type: "turbo", car: car.id });
    return true;
  }

  step(dt, cars, events, t) {
    const G = CONFIG.gun, tr = this.track;
    // Rounds: a ray from where they were to where they are now.
    for (let k = this.bullets.length - 1; k >= 0; k--) {
      const b = this.bullets[k];
      const x0 = b.x, y0 = b.y;
      b.x += b.vx * dt; b.y += b.vy * dt; b.t += dt;
      let hit = null, best = 2;
      for (const c of cars) {
        if (c.id === b.owner) continue;
        const f = rayCar(x0, y0, b.x, b.y, c);
        if (f < best) { best = f; hit = c; }
      }
      if (hit) {
        const x = x0 + (b.x - x0) * best, y = y0 + (b.y - y0) * best;
        if (!hit.wrecked) {
          hit.hurt(b.dmg, b.owner, t);
          const owner = cars.find((c) => c.id === b.owner);
          if (owner) owner.dealt += b.dmg;
        }
        events.push({ type: "hit", x, y, car: hit.id, by: b.owner });
        this.bullets.splice(k, 1);
        continue;
      }
      tr.locate(b.x, b.y, b.seg, this.loc);
      b.seg = this.loc.i;
      if (Math.abs(this.loc.lat) > this.loc.half + 0.3) {
        events.push({ type: "spark", x: b.x, y: b.y });
        this.bullets.splice(k, 1);
      } else if (b.t > G.life) this.bullets.splice(k, 1);
    }
    // Mines: arm, then blow up under the first car (the one that dropped it too, once it's well armed).
    const M = CONFIG.mine;
    for (let k = this.mines.length - 1; k >= 0; k--) {
      const m = this.mines[k];
      m.t += dt;
      if (m.t > M.life) { this.mines.splice(k, 1); continue; }
      if (m.t < M.arm) continue;
      let boom = false;
      for (const c of cars) {
        if (c.id === m.owner && m.t < M.arm * 4) continue;
        if (Math.hypot(c.x - m.x, c.y - m.y) < M.radius + c.r) { boom = true; break; }
      }
      if (!boom) continue;
      this.mines.splice(k, 1);
      this.blast(m.x, m.y, M.blast, M.damage, M.push, m.owner, cars, t);
      events.push({ type: "boom", x: m.x, y: m.y, size: 1, by: m.owner });
    }
    // Oil: any car on it loses its grip for a moment and starts to spin.
    for (let k = this.oils.length - 1; k >= 0; k--) {
      const o = this.oils[k];
      o.t += dt;
      if (o.t > CONFIG.oil.life) { this.oils.splice(k, 1); continue; }
      if (o.t < 0.3) continue;
      for (const c of cars) {
        if (c.wrecked || Math.hypot(c.x - o.x, c.y - o.y) > o.r) continue;
        if (c.oilT <= 0) {
          c.spinDir = c.w >= 0 ? 1 : -1;
          events.push({ type: "oil", car: c.id, x: c.x, y: c.y });
          if (c.id !== o.owner) { c.lastHitBy = o.owner; c.lastHitT = t; }
        }
        c.oilT = CONFIG.oil.time;
      }
    }
  }

  /** A blast: damage and a push for every car within r, less further out. */
  blast(x, y, r, dmg, push, by, cars, t) {
    for (const c of cars) {
      const dx = c.x - x, dy = c.y - y, d = Math.hypot(dx, dy);
      if (d > r) continue;
      const f = 1 - d / r * 0.6, n = d || 1;
      c.hurt(dmg * f, by, t);
      const owner = cars.find((o) => o.id === by);
      if (owner && owner !== c) owner.dealt += dmg * f;
      c.vx += dx / n * push * f; c.vy += dy / n * push * f;
      c.w += (this.rand() - 0.5) * 6 * f;
      c.hopV = 7 * f;
    }
  }
}

/** Where along the ray (0..1) it first hits the car's two circles, or 2 for a miss. */
function rayCar(x0, y0, x1, y1, c) {
  const ca = Math.cos(c.h), sa = Math.sin(c.h);
  let best = 2;
  for (const k of [-1, 1]) {
    const cx = c.x + ca * c.off * k, cy = c.y + sa * c.off * k;
    const dx = x1 - x0, dy = y1 - y0, fx = x0 - cx, fy = y0 - cy;
    const a = dx * dx + dy * dy, b = 2 * (fx * dx + fy * dy), cc = fx * fx + fy * fy - c.r * c.r;
    const disc = b * b - 4 * a * cc;
    if (disc < 0) continue;
    const sq = Math.sqrt(disc), t1 = (-b - sq) / (2 * a);
    if (t1 >= 0 && t1 <= 1 && t1 < best) best = t1;
    else if (cc < 0) best = Math.min(best, 0);
  }
  return best;
}
