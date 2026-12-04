// Enemy bullet patterns. A "gun" is one pattern on one shooter with its own timer; a shooter can have
// several (the mini-boss, a boss phase). The numbers live in PATTERNS (config.js); difficulty scales the
// bullet count and speed and the time between volleys, never an enemy's health. A level's `fire` makes its
// enemies fire more often.
import { PATTERNS, W } from "./config.js";

/** A pattern whose bullets look like `look` (a unit's `shot`: a missile, a rocket), made once and kept. */
const WITH_LOOK = new Map();
function withLook(name, look) {
  const P = PATTERNS[name];
  if (!look) return P;
  const key = name + "/" + look;
  if (!WITH_LOOK.has(key)) WITH_LOOK.set(key, { ...P, look });
  return WITH_LOOK.get(key);
}

/** A gun firing pattern `name`. `look` is what its bullets look like (a unit's `shot`: the J-20's missiles, the
 *  helicopters' rockets); their size and damage stay the pattern's. The gun keeps the pattern it fires (`P`), so
 *  nothing new is made while playing. */
export function newGun(name, delay = 1, look = null) {
  if (!PATTERNS[name]) throw new Error("unknown pattern " + name);
  return { name, P: withLook(name, look), t: delay, left: 0, gap: 0, spin: 0, run: 0, shot: -9 };
}

/** Advance one gun by dt; fires from (x, y) when it's due. `g.shot` keeps the world time of its last shot, for the
 *  renderer's muzzle flash (it changes nothing in the fight). */
export function tickGun(w, g, x, y, dt) {
  const P = g.P;
  if (P.type === "spiral") {
    g.run = (g.run + dt) % (P.run + P.rest);
    if (g.run > P.run) return;
  }
  if (g.left > 0) {
    g.gap -= dt;
    if (g.gap <= 0) { g.left--; g.gap += P.gap; g.shot = w.t; aimed(w, P, x, y, 1, 0); }
    return;
  }
  g.t -= dt;
  if (g.t > 0) return;
  g.t += (P.every * w.diff.every) / w.fireRate;
  g.shot = w.t;
  const n = Math.max(1, Math.round(P.n * w.diff.count));
  switch (P.type) {
    case "aimed": aimed(w, P, x, y, n, P.spread || 0); break;
    case "burst": g.left = n - 1; g.gap = P.gap; aimed(w, P, x, y, 1, 0); break;
    case "fan": {
      // Centred on the ship, but never more than half a turn from straight down.
      let a = Math.atan2(w.ship.y - y, w.ship.x - x);
      a = Math.max(Math.PI / 2 - 0.6, Math.min(Math.PI / 2 + 0.6, a));
      spread(w, P, x, y, n, a, P.arc);
      break;
    }
    case "ring":
      for (let i = 0; i < n; i++) shoot(w, P, x, y, g.spin + (i / n) * Math.PI * 2);
      g.spin += Math.PI / n;
      break;
    case "spiral":
      for (let i = 0; i < n; i++) shoot(w, P, x, y, g.spin + (i / n) * Math.PI * 2);
      g.spin += P.turn;
      break;
    case "wall": {
      // A row across the field with a gap the ship can fit through, near where it is now.
      const count = P.n, step = (W - 24) / (count - 1);
      const gaps = Math.max(2, Math.round(P.gaps / w.diff.count));
      const centre = Math.max(gaps / 2, Math.min(count - 1 - gaps / 2, (w.ship.x - 12) / step + (w.rand() - 0.5) * 4));
      const sp = P.speed * w.bspeed;
      for (let i = 0; i < count; i++) {
        if (Math.abs(i - centre) < gaps / 2) continue;
        w.addBullet(12 + i * step, y, 0, sp, P.kind, P.look);
      }
      break;
    }
  }
}

function shoot(w, P, x, y, a) {
  const sp = P.speed * w.bspeed;
  w.addBullet(x, y, Math.cos(a) * sp, Math.sin(a) * sp, P.kind, P.look);
}
function spread(w, P, x, y, n, a, arc) {
  if (n === 1) { shoot(w, P, x, y, a); return; }
  for (let i = 0; i < n; i++) shoot(w, P, x, y, a - arc / 2 + (arc * i) / (n - 1));
}
function aimed(w, P, x, y, n, sp) {
  const a = Math.atan2(w.ship.y - y, w.ship.x - x);
  spread(w, P, x, y, n, a, sp * (n - 1));
}
