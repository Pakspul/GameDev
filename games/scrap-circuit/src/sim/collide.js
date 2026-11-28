// Hits. Walls: the road is a corridor around the centre line, so a car's distance from it (and how wide the
// car is across the road at its angle) says whether it touches a wall; it is pushed back and bounces.
// Cars: two circles along each car; the deepest overlap gives the push, an impulse that also spins both
// cars, and damage from the closing speed, shared by mass. A nose hit with a ram plate hurts more.
import { CONFIG } from "../config.js";

const loc = {};

/** Keep a car on the road. Returns the impact speed (0 if it didn't touch a wall). */
export function wall(car, track, events, t) {
  track.locate(car.x, car.y, car.seg, loc);
  car.seg = loc.i; car.s = loc.s; car.lat = loc.lat;
  // Far off the road (it can't happen, but if it does): put the car back in the middle.
  if (Math.abs(loc.lat) > loc.half + 8) {
    const p = track.at(loc.s, 0);
    car.x = p.x; car.y = p.y; car.h = p.heading; car.vx = car.vy = car.w = 0;
    return 0;
  }
  const rel = car.h - Math.atan2(loc.ty, loc.tx);
  const ext = car.hw * Math.abs(Math.cos(rel)) + car.hl * Math.abs(Math.sin(rel));
  const limit = loc.half - ext;
  const over = Math.abs(loc.lat) - limit;
  if (over <= 0) return 0;
  const side = Math.sign(loc.lat), nx = loc.nx * side, ny = loc.ny * side;
  car.x -= nx * over; car.y -= ny * over;
  const vn = car.vx * nx + car.vy * ny;
  if (vn <= 0) return 0;
  const W = CONFIG.wall;
  car.vx -= (1 + W.bounce) * vn * nx; car.vy -= (1 + W.bounce) * vn * ny;
  // Scraping along the wall slows the car a little.
  const tx = -ny, ty = nx, vt = car.vx * tx + car.vy * ty, cut = Math.min(Math.abs(vt), W.friction * vn);
  car.vx -= Math.sign(vt) * cut * tx; car.vy -= Math.sign(vt) * cut * ty;
  // Hitting the wall at an angle turns the car along it.
  car.w += -Math.sign(Math.sin(rel)) * side * Math.min(2, vn * 0.08);
  if (vn > W.from) {
    car.hurt((vn - W.from) * W.damage, null, t);
    events.push({ type: "wall", x: car.x + nx * ext, y: car.y + ny * ext, power: vn, car: car.id });
  }
  return vn;
}

const _ = { pen: 0 };
/** Two cars against each other. Returns true if they touched. */
export function pair(a, b, events, t) {
  const dx = b.x - a.x, dy = b.y - a.y, reach = a.reach + b.reach;
  if (dx * dx + dy * dy > reach * reach) return false;
  const ca = Math.cos(a.h), sa = Math.sin(a.h), cb = Math.cos(b.h), sb = Math.sin(b.h);
  let pen = 0, nx = 0, ny = 0, cax = 0, cay = 0, noseA = false, noseB = false;
  for (const ka of [-1, 1]) for (const kb of [-1, 1]) {
    const ax = a.x + ca * a.off * ka, ay = a.y + sa * a.off * ka, bx = b.x + cb * b.off * kb, by = b.y + sb * b.off * kb;
    const ddx = bx - ax, ddy = by - ay, d = Math.hypot(ddx, ddy) || 1e-6, p = a.r + b.r - d;
    if (p > pen) { pen = p; nx = ddx / d; ny = ddy / d; cax = ax; cay = ay; noseA = ka === 1; noseB = kb === 1; }
  }
  if (pen <= 0) return false;
  const ma = a.spec.mass * (a.wrecked ? 2 : 1), mb = b.spec.mass * (b.wrecked ? 2 : 1), tot = ma + mb;
  a.x -= nx * pen * mb / tot; a.y -= ny * pen * mb / tot;
  b.x += nx * pen * ma / tot; b.y += ny * pen * ma / tot;
  // Impulse at the contact point, with spin.
  const px = cax + nx * a.r, py = cay + ny * a.r;
  const rax = px - a.x, ray = py - a.y, rbx = px - b.x, rby = py - b.y;
  const vax = a.vx - a.w * ray, vay = a.vy + a.w * rax, vbx = b.vx - b.w * rby, vby = b.vy + b.w * rbx;
  const vn = (vbx - vax) * nx + (vby - vay) * ny;
  if (vn >= 0) return true;
  const rna = rax * ny - ray * nx, rnb = rbx * ny - rby * nx;
  const j = -(1 + CONFIG.ram.bounce) * vn / (1 / ma + 1 / mb + rna * rna / a.inertia + rnb * rnb / b.inertia);
  a.vx -= j * nx / ma; a.vy -= j * ny / ma; a.w -= rna * j / a.inertia;
  b.vx += j * nx / mb; b.vy += j * ny / mb; b.w += rnb * j / b.inertia;
  // Damage from the closing speed, the lighter car taking more.
  const R = CONFIG.ram, closing = -vn;
  if (closing > R.from) {
    const base = (closing - R.from) * R.damage;
    let toA = base * (mb / tot) * 2, toB = base * (ma / tot) * 2;
    // A nose into the other car: the rammer's armour and ram plate count.
    if (noseA && ca * nx + sa * ny > 0.5) { toB *= a.spec.ram; if (a.spec.ramPlate) toA *= 0.5; }
    if (noseB && -(cb * nx + sb * ny) > 0.5) { toA *= b.spec.ram; if (b.spec.ramPlate) toB *= 0.5; }
    // (Wrecks are noticed and credited by the race, whatever caused them.)
    a.hurt(toA, b.id, t); b.hurt(toB, a.id, t);
    a.dealt += toB; b.dealt += toA;
    events.push({ type: "ram", x: px, y: py, power: closing, a: a.id, b: b.id });
  }
  return true;
}
