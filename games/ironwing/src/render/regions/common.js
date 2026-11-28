// What every region's ground painter shares: smooth noise, easing, and the small buildings that stand on
// bases in every region. Everything is a function of the map position (m) and a seed, so it draws the same
// on every device and joins up across strips.
import { hashUnit } from "../../rng.js";

/** Smooth 1D noise in [-1, 1]: knots every `step` units, eased between them. */
export function noise1(seed, m, step) {
  const f = m / step, i = Math.floor(f), k = f - i, e = k * k * (3 - 2 * k);
  const a = hashUnit(seed, i) * 2 - 1, b = hashUnit(seed, i + 1) * 2 - 1;
  return a + (b - a) * e;
}
export const clamp01 = (v) => Math.max(0, Math.min(1, v));
/** 0 → 1 → 0 over [from, to], with `ramp` units of easing at each end. */
export const taper = (m, from, to, ramp) => clamp01(Math.min(m - from, to - m) / ramp);


// ---- Bases, in every region ----------------------------------------------------------------------------
export function building(c, x, y, w, h) {
  c.fillStyle = "rgba(40,35,25,.45)"; c.fillRect(x + 4, y + 5, w, h);           // shadow
  c.fillStyle = "#6f6a60"; c.fillRect(x, y + 2, w, h);                           // the lit wall
  const g = c.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, "#d9d3c4"); g.addColorStop(1, "#a29b8a");
  c.fillStyle = g; c.fillRect(x, y, w, h - 1);
  c.strokeStyle = "rgba(0,0,0,.25)"; c.lineWidth = 0.6; c.strokeRect(x + 0.3, y + 0.3, w - 0.6, h - 1.6);
  c.fillStyle = "rgba(60,60,60,.55)";
  for (let i = 0; i < Math.floor(w / 10); i++) c.fillRect(x + 4 + i * 10, y + 4, 4, 3);
}
export function tankFarm(c, x, y, r) {
  for (const [dx, dy] of [[-r * 0.9, 0], [r * 0.9, 0]]) {
    c.beginPath(); c.arc(x + dx + 2.5, y + dy + 3, r * 0.8, 0, Math.PI * 2); c.fillStyle = "rgba(40,35,25,.4)"; c.fill();
    c.beginPath(); c.arc(x + dx, y + dy, r * 0.8, 0, Math.PI * 2);
    const g = c.createRadialGradient(x + dx - r * 0.3, y + dy - r * 0.3, 0, x + dx, y + dy, r);
    g.addColorStop(0, "#f2efe6"); g.addColorStop(1, "#8f8a7e");
    c.fillStyle = g; c.fill();
  }
}
export function pad(c, x, y) {
  c.beginPath(); c.arc(x, y, 12, 0, Math.PI * 2); c.fillStyle = "#8d877a"; c.fill();
  c.strokeStyle = "#e2b83a"; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, 9, 0, Math.PI * 2); c.stroke();
  c.beginPath(); c.moveTo(x - 4, y - 5); c.lineTo(x - 4, y + 5); c.moveTo(x + 4, y - 5); c.lineTo(x + 4, y + 5); c.moveTo(x - 4, y); c.lineTo(x + 4, y); c.stroke();
}
/** A base: a concrete apron with hazard stripes at its ends and buildings, tank farms and pads on it. */
export function paintBase(c, f, m0, m1, Y, seed) {
  const a = Math.max(f.from, m0 - 2), b = Math.min(f.to, m1 + 2);
  if (b <= a) return;
  c.fillStyle = "rgba(90,70,40,.3)"; c.fillRect(f.x - 4, Y(b) - (b === f.to ? 4 : 0), f.w + 8, b - a + (b === f.to ? 4 : 0) + (a === f.from ? 4 : 0));
  c.fillStyle = "#a9a294"; c.fillRect(f.x, Y(b), f.w, b - a);
  c.strokeStyle = "rgba(60,55,45,.35)"; c.lineWidth = 0.6;
  c.beginPath();
  for (let x = f.x + 32; x < f.x + f.w; x += 32) { c.moveTo(x, Y(b)); c.lineTo(x, Y(a)); }
  for (let m = Math.ceil(f.from / 32) * 32; m < b; m += 32) if (m > a) { c.moveTo(f.x, Y(m)); c.lineTo(f.x + f.w, Y(m)); }
  c.stroke();
  // Hazard stripes along the ends.
  for (const end of [f.from, f.to]) {
    if (end < m0 - 6 || end > m1 + 6) continue;
    for (let x = f.x; x < f.x + f.w; x += 8) {
      c.fillStyle = ((x - f.x) / 8) % 2 ? "#2a2620" : "#e2b83a";
      c.fillRect(x, Y(end) - 2, 8, 4);
    }
  }
  // Buildings, tanks and pads on a 48-unit grid.
  for (let m = Math.floor(f.from / 48) * 48; m < f.to - 24; m += 48) {
    if (m + 48 < m0 - 30 || m > m1 + 30) continue;
    for (let x = f.x + 6; x < f.x + f.w - 30; x += 48) {
      const h = hashUnit(seed, x, m);
      const px = x + 4 + hashUnit(seed, 1, x, m) * 8, pm = m + 10 + hashUnit(seed, 2, x, m) * 8;
      if (pm < f.from + 14 || pm + 32 > f.to - 6) continue;
      if (h < 0.42) building(c, px, Y(pm + 26), 22 + h * 30, 18 + hashUnit(seed, 3, x, m) * 12);
      else if (h < 0.6) { tankFarm(c, px + 14, Y(pm + 14), 9); }
      else if (h < 0.72) pad(c, px + 14, Y(pm + 14));
    }
  }
}
