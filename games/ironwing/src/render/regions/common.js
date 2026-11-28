// What every region's ground painter shares: smooth noise, easing, and the small buildings that stand on
// bases in every region. Everything is a function of the map position (m) and a seed, so it draws the same
// on every device and joins up across strips.
import { hashUnit } from "../../rng.js";
import { baseLayout } from "../../levels/bases.js";

const TAU = Math.PI * 2;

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

// ---- Army bases (levels/bases.js), in every region -------------------------------------------------------
// The ground of a base: packed gravel inside a fence, a concrete apron, a runway with its markings, a taxiway,
// and under everything that stands on it (baseLayout's parts) its own pad: a helipad, a bund around the fuel
// tanks, a gun pit, a radar pad, a hangar slab, a plane's stand. The things themselves are enemies, drawn by
// the renderer, so what's painted here stays when they're destroyed (and their wrecks are painted over it).
export function paintArmyBase(c, f, m0, m1, Y) {
  if (m1 < f.from - 24 || m0 > f.to + 24) return;
  const lay = baseLayout(f), L = f.to - f.from, x0 = f.x, x1 = f.x + f.w, seed = f.seed;
  // Its ground and a soft edge.
  c.fillStyle = "rgba(40,34,24,.28)"; c.fillRect(x0 - 4, Y(f.to) - 4, f.w + 8, L + 8);
  c.fillStyle = "#9e9886"; c.fillRect(x0, Y(f.to), f.w, L);
  for (let m = Math.max(f.from, Math.floor(m0 / 10) * 10); m < Math.min(f.to, m1 + 10); m += 10) {
    for (let x = x0 + 3; x < x1 - 3; x += 10) {
      const h = hashUnit(seed, 5, x, m);
      if (h > 0.3) continue;
      c.fillStyle = h < 0.15 ? "rgba(60,55,45,.18)" : "rgba(235,228,210,.2)";
      c.fillRect(x + hashUnit(seed, 6, x, m) * 8, Y(m), 1.6, 1.6);
    }
  }
  // The apron: concrete slabs, and oil stains here and there.
  const A = lay.apron, a0 = f.from + 36, a1 = f.to - 12;
  c.fillStyle = "#bab5a5"; c.fillRect(A.x0, Y(a1), A.x1 - A.x0, a1 - a0);
  c.strokeStyle = "rgba(70,64,54,.28)"; c.lineWidth = 0.6; c.beginPath();
  for (let x = A.x0 + 24; x < A.x1; x += 24) { c.moveTo(x, Y(a1)); c.lineTo(x, Y(a0)); }
  for (let m = a0 + 24; m < a1; m += 24) { c.moveTo(A.x0, Y(m)); c.lineTo(A.x1, Y(m)); }
  c.stroke();
  for (let i = 0; i < 6; i++) {
    const sx = A.x0 + hashUnit(seed, 7, i) * (A.x1 - A.x0), sm = a0 + hashUnit(seed, 8, i) * (a1 - a0);
    c.fillStyle = "rgba(40,36,30,.12)"; c.beginPath(); c.ellipse(sx, Y(sm), 4 + hashUnit(seed, 9, i) * 6, 3 + hashUnit(seed, 10, i) * 3, 0, 0, TAU); c.fill();
  }
  // The taxiway and the runway: asphalt, a yellow centre line on the taxiway, white edges, threshold bars and
  // dashes on the runway, and tyre marks at its far end where the planes stand ready.
  const T = lay.taxi, R = lay.runway, rc = (R.x0 + R.x1) / 2;
  c.fillStyle = "#4d4c48"; c.fillRect(T.x0, Y(T.m1), T.x1 - T.x0, T.m1 - T.m0);
  c.strokeStyle = "#d8b33c"; c.lineWidth = 0.9; c.beginPath(); c.moveTo(T.x0, Y((T.m0 + T.m1) / 2)); c.lineTo(T.x1, Y((T.m0 + T.m1) / 2)); c.stroke();
  c.fillStyle = "#454441"; c.fillRect(R.x0, Y(R.m1), R.x1 - R.x0, R.m1 - R.m0);
  c.strokeStyle = "rgba(240,240,235,.75)"; c.lineWidth = 0.8;
  c.beginPath(); c.moveTo(R.x0 + 1.5, Y(R.m0)); c.lineTo(R.x0 + 1.5, Y(R.m1)); c.moveTo(R.x1 - 1.5, Y(R.m0)); c.lineTo(R.x1 - 1.5, Y(R.m1)); c.stroke();
  c.fillStyle = "rgba(240,240,235,.85)";
  for (const [end, dir] of [[R.m0, 1], [R.m1, -1]]) for (let k = 0; k < 6; k++) c.fillRect(R.x0 + 4 + k * 3.9, Y(end + dir * 3) - (dir > 0 ? 9 : 0), 2, 9);
  for (let m = R.m0 + 22; m < R.m1 - 22; m += 22) c.fillRect(rc - 0.7, Y(m + 10), 1.4, 10);
  c.fillStyle = "rgba(20,20,18,.25)"; c.fillRect(rc - 4, Y(R.m1 - 14), 2, 60); c.fillRect(rc + 2, Y(R.m1 - 14), 2, 60);
  // A pad under everything that stands on the base.
  for (const p of lay.parts) {
    const y = Y(p.m);
    if (p.pad === "helipad") {
      c.beginPath(); c.arc(p.x, y, 14, 0, TAU); c.fillStyle = "#6e6b63"; c.fill();
      c.strokeStyle = "rgba(235,235,230,.85)"; c.lineWidth = 1.2; c.beginPath(); c.arc(p.x, y, 11.5, 0, TAU); c.stroke();
      c.strokeStyle = "#e2b83a"; c.lineWidth = 1.6; c.beginPath();
      c.moveTo(p.x - 4.5, y - 6); c.lineTo(p.x - 4.5, y + 6); c.moveTo(p.x + 4.5, y - 6); c.lineTo(p.x + 4.5, y + 6); c.moveTo(p.x - 4.5, y); c.lineTo(p.x + 4.5, y); c.stroke();
    } else if (p.pad === "bund") {
      c.fillStyle = "rgba(60,54,44,.3)"; c.fillRect(p.x - 13, y - 13, 26, 26);
      c.strokeStyle = "#8d877a"; c.lineWidth = 1.6; c.strokeRect(p.x - 12, y - 12, 24, 24);
    } else if (p.pad === "pit") {
      c.beginPath(); c.arc(p.x, y, 15, 0, TAU); c.fillStyle = "rgba(60,50,36,.35)"; c.fill();
    } else if (p.pad === "radarpad") {
      c.beginPath(); c.arc(p.x, y, 17, 0, TAU); c.fillStyle = "#a8a395"; c.fill();
      c.strokeStyle = "rgba(60,55,45,.5)"; c.lineWidth = 0.8; c.stroke();
    } else if (p.pad === "slab") {
      c.fillStyle = "#8f8a7b"; c.fillRect(p.x - 21, y - 22, 42, 44);
      c.fillStyle = "rgba(226,184,58,.7)"; c.fillRect(p.x - 21, y - 22, 42, 1.4); c.fillRect(p.x - 21, y + 20.6, 42, 1.4);
    } else if (p.pad === "stand") {
      c.strokeStyle = "rgba(226,184,58,.8)"; c.lineWidth = 1; c.beginPath();
      c.moveTo(p.x - 12, y); c.lineTo(p.x + 12, y); c.moveTo(p.x, y - 9); c.lineTo(p.x, y + 9); c.stroke();
    }
  }
  // The fence with its posts, and the gate at the near end: a striped boom and a guard hut.
  c.strokeStyle = "rgba(55,58,60,.85)"; c.lineWidth = 0.9;
  const g0 = lay.gate - 18, g1 = lay.gate + 18, yb = Y(f.from + 3), yt = Y(f.to - 3);
  c.beginPath();
  c.moveTo(x0 + 3, yb); c.lineTo(g0, yb); c.moveTo(g1, yb); c.lineTo(x1 - 3, yb);
  c.lineTo(x1 - 3, yt); c.lineTo(x0 + 3, yt); c.lineTo(x0 + 3, yb);
  c.stroke();
  c.fillStyle = "rgba(40,42,44,.9)";
  for (let m = f.from + 3; m <= f.to - 3; m += 14) { c.fillRect(x0 + 2, Y(m) - 1, 2, 2); c.fillRect(x1 - 4, Y(m) - 1, 2, 2); }
  for (let x = x0 + 3; x <= x1 - 3; x += 14) { if (x < g0 || x > g1) c.fillRect(x - 1, yb - 1, 2, 2); c.fillRect(x - 1, yt - 1, 2, 2); }
  for (let x = g0; x < g1; x += 4) { c.fillStyle = Math.round((x - g0) / 4) % 2 ? "#e9e4d8" : "#c4392b"; c.fillRect(x, yb - 0.8, 4, 1.6); }
  c.fillStyle = "rgba(30,26,20,.4)"; c.fillRect(g1 + 3, yb - 9, 9, 8); c.fillStyle = "#c9c2ae"; c.fillRect(g1 + 2, yb - 10, 8, 7);
}
