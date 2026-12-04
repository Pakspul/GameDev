// The ship's guns and specials: what one volley of each part looks like at each level, what it costs in
// energy, and the sums the shop and the balance test use (damage per second, energy per second).
// All numbers come from PARTS (config.js); this file only shapes them.
import { PARTS } from "./config.js";

const UP = -Math.PI / 2;

/** Energy one volley costs. */
export function volleyEnergy(id, lv) {
  const P = PARTS[id], i = lv - 1;
  if (!P.eff) return 0;
  return P.eff * P.dmg[i] * (P.hits || P.n[i]);
}
/** Damage per second with every shot hitting, and with all the energy it wants. */
export function dps(id, lv) {
  const P = PARTS[id], i = lv - 1;
  if (!P.rate) return 0;
  if (P.hits) { // the arc gun: the first hit, then each jump `falloff` × the one before
    let sum = 0, f = 1;
    for (let k = 0; k < P.n[i]; k++) { sum += f; f *= P.falloff; }
    return P.rate[i] * P.dmg[i] * sum;
  }
  return P.rate[i] * P.n[i] * P.dmg[i];
}
/** Damage per second against one large target (the fan's outer streams miss it, the arc gun can't jump). */
export function focusDps(id, lv) {
  const P = PARTS[id], i = lv - 1;
  if (P.hits) return P.rate[i] * P.dmg[i];
  return dps(id, lv) * (P.focus || 1);
}
export function energyPerSecond(id, lv) {
  const P = PARTS[id];
  return P.rate ? P.rate[lv - 1] * volleyEnergy(id, lv) : 0;
}

/** One volley of a gun from (x, y). Returns false if it found nothing to fire at (no energy is spent). */
export function fireGun(w, id, lv, x, y, side = 0) {
  const P = PARTS[id], i = lv - 1, n = P.n[i], d = P.dmg[i];
  switch (id) {
    case "needle": {
      for (let k = 0; k < n; k++) {
        const off = (k - (n - 1) / 2) * 7.5;
        const a = UP + (n >= 3 ? off * 0.004 : 0);
        w.addShot("needle", x + off, y - 10, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 3);
      }
      return true;
    }
    case "fan": {
      const arc = P.arc[i];
      for (let k = 0; k < n; k++) {
        const a = UP - arc / 2 + (arc * k) / (n - 1);
        w.addShot("fan", x, y - 8, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 3.5);
      }
      return true;
    }
    case "lance": {
      for (let k = 0; k < n; k++) {
        const s = w.addShot("lance", x + (k - (n - 1) / 2) * 12, y - 14, 0, -P.speed, d, 6);
        if (s) s.pierce = true;
      }
      return true;
    }
    case "seekers": {
      for (let k = 0; k < n; k++) {
        const dir = (k % 2 ? 1 : -1) * (w.seekFlip ? -1 : 1);
        const a = UP + dir * (0.5 + 0.25 * Math.floor(k / 2));
        const s = w.addShot("missile", x + dir * 8, y, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 4);
        if (s) { s.home = P.turn; s.accel = P.accel; s.vmax = 760; }
      }
      w.seekFlip = !w.seekFlip;
      return true;
    }
    case "twin": { // barrels in pairs, aimed to meet 240 units ahead: everything lands on one big target
      for (let k = 0; k < n; k++) {
        const off = (k % 2 ? 1 : -1) * (6 + Math.floor(k / 2) * 7);
        const a = Math.atan2(-240, -off);
        w.addShot("twin", x + off, y - 8, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 3.5);
      }
      return true;
    }
    case "arc": return w.arc(x, y - 10, n, d, P.range, P.jump, P.falloff);
    case "wings": { // pairs from the wing tips, each pair further out and turned out a little more
      for (let k = 0; k < n; k++) {
        const s = k % 2 ? 1 : -1, row = Math.floor(k / 2);
        const a = UP + s * row * 0.035;
        w.addShot("wing", x + s * (P.gap + row * 6), y - 2, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 3);
      }
      return true;
    }
    case "rockets": { // from under the wings in turn, slow off the rail, then fast
      for (let k = 0; k < n; k++) {
        const s = (k + (w.rocketFlip ? 1 : 0)) % 2 ? 1 : -1, row = Math.floor(k / 2);
        const r = w.addShot("rocket", x + s * (9 + row * 6), y + 2, 0, -P.speed, d, 4);
        if (r) { r.accel = P.accel; r.vmax = P.vmax; }
      }
      w.rocketFlip = !w.rocketFlip;
      return true;
    }
    case "flak": { // shells ahead that burst on a timer or on a hit
      for (let k = 0; k < n; k++) {
        const a = UP + (n === 1 ? 0 : (k - (n - 1) / 2) * 0.32) + (w.rand() - 0.5) * 0.12;
        const s = w.addShot("flak", x, y - 10, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 4);
        if (s) { s.fuse = P.fuse; s.blast = P.blast[i]; }
      }
      return true;
    }
    case "podgun": {
      for (let k = 0; k < n; k++) w.addShot("pod", x + (k - (n - 1) / 2) * 5, y - 6, 0, -P.speed, d, 2.5);
      return true;
    }
    case "hunter": {
      const e = w.nearest(x, y, 420, true);
      if (!e) return false;
      for (let k = 0; k < n; k++) {
        const a = Math.atan2(e.y - y, e.x - x) + (k - (n - 1) / 2) * 0.08;
        w.addShot("hunter", x, y, Math.cos(a) * P.speed, Math.sin(a) * P.speed, d, 3);
      }
      return true;
    }
  }
  return false;
}

/** The special weapon goes off. */
export function fireSpecial(w, id, lv) {
  const P = PARTS[id], i = lv - 1, s = w.ship;
  switch (id) {
    case "pulse": w.pulse(P.dmg[i]); break;
    case "beam": w.beam = { t: P.dur, dur: P.dur, dps: P.dps[i], width: P.width }; break;
    case "swarm":
      for (let k = 0; k < P.n[i]; k++) {
        const a = UP + ((k / (P.n[i] - 1)) - 0.5) * 2.6;
        const m = w.addShot("swarm", s.x, s.y, Math.cos(a) * P.speed, Math.sin(a) * P.speed, P.dmg[i], 4.5);
        if (m) { m.home = P.turn; m.accel = P.accel; m.vmax = 820; }
      }
      break;
  }
}
