// The ground under the level: desert sand with dunes, rocks and scrub, plus the map's features (roads,
// rivers, canyons, bases, salt flats, mesas) from the level file. Everything is a function of the map
// position (m: distance flown from the start, growing upwards) and the level's seed, so it is drawn the
// same on every device and joins up across strips. Strips of STRIP units are drawn once into their own
// canvas as they come into view and reused while they're on the screen.
import { W, H } from "../config.js";
import { hashUnit } from "../rng.js";
import { paintDecals, decalReach } from "./decals.js";

export const STRIP = 256;
const KEEP = 5;

/** Smooth 1D noise in [-1, 1]: knots every `step` units, eased between them. */
function noise1(seed, m, step) {
  const f = m / step, i = Math.floor(f), k = f - i, e = k * k * (3 - 2 * k);
  const a = hashUnit(seed, i) * 2 - 1, b = hashUnit(seed, i + 1) * 2 - 1;
  return a + (b - a) * e;
}
const clamp01 = (v) => Math.max(0, Math.min(1, v));
/** 0 → 1 → 0 over [from, to], with `ramp` units of easing at each end. */
const taper = (m, from, to, ramp) => clamp01(Math.min(m - from, to - m) / ramp);

export class Terrain {
  constructor(level) {
    this.level = level;
    this.seed = level.seed || 1;
    this.features = (level.map && level.map.features) || [];
    this.decals = []; // wrecks and craters (render/decals.js), painted over the ground
    this.strips = new Map();
    this.pool = [];
    this.scale = 0;
  }
  setScale(s) {
    if (s === this.scale) return;
    this.scale = s;
    for (const cv of this.strips.values()) this.pool.push(cv);
    this.strips.clear();
  }
  /** Draw the ground for scroll position `scroll`. ctx is already in field units. */
  draw(ctx, scroll) {
    const k0 = Math.floor(scroll / STRIP), k1 = Math.floor((scroll + H) / STRIP);
    for (let k = k0; k <= k1; k++) {
      const cv = this.strip(k);
      // Strip k covers m in [k·STRIP, (k+1)·STRIP); m is at screen y = H − (m − scroll).
      ctx.drawImage(cv, 0, H - ((k + 1) * STRIP - scroll), W, STRIP);
    }
    // Forget strips that went by.
    for (const k of this.strips.keys()) if (k < k0 - 1 || k > k1 + 2) { this.pool.push(this.strips.get(k)); this.strips.delete(k); }
    if (this.strips.size < KEEP && !this.strips.has(k1 + 1)) this.strip(k1 + 1); // the next one, ahead of time
  }
  strip(k) {
    let cv = this.strips.get(k);
    if (cv) return cv;
    cv = this.pool.pop() || document.createElement("canvas");
    const s = this.scale;
    cv.width = Math.ceil(W * s); cv.height = Math.ceil(STRIP * s);
    const c = cv.getContext("2d");
    // In the strip: x in field units, y = (k+1)·STRIP − m.
    c.setTransform(s, 0, 0, s, 0, 0);
    this.paint(c, k * STRIP, (k + 1) * STRIP);
    paintDecals(c, this.decals, k * STRIP, (k + 1) * STRIP);
    this.strips.set(k, cv);
    return cv;
  }

  /** A wreck or crater: painted into the strips already drawn, and remembered for strips drawn later. */
  addDecal(d) {
    this.decals.push(d);
    const R = decalReach(d);
    for (const [k, cv] of this.strips) {
      if (d.m + R < k * STRIP || d.m - R > (k + 1) * STRIP) continue;
      const c = cv.getContext("2d");
      c.setTransform(this.scale, 0, 0, this.scale, 0, 0);
      paintDecals(c, [d], k * STRIP, (k + 1) * STRIP);
    }
  }
  /** A new world on the same level: forget the decals (and the strips they were painted into). */
  clearDecals() {
    if (!this.decals.length) return;
    this.decals = [];
    for (const cv of this.strips.values()) this.pool.push(cv);
    this.strips.clear();
  }
  /** Is (x, m) inside a feature that hides the sand's scatter? */
  covered(x, m) {
    for (const f of this.features) {
      if (m < f.from - 10 || m > f.to + 10) continue;
      if (f.type === "flats" || f.type === "mesa") return true;
      if (f.type === "river" && f.x == null) return true;
      const half = f.type === "road" ? 18 : 0;
      const x0 = f.type === "road" ? this.roadX(f, m) - half : f.x - 6, x1 = f.type === "road" ? x0 + 2 * half : f.x + f.w + 6;
      if (x >= x0 && x <= x1) return true;
    }
    return false;
  }
  roadX(f, m) { return f.x + noise1(this.seed + 7, m, 260) * 26; }

  paint(c, m0, m1) {
    const seed = this.seed, top = m1;
    const Y = (m) => top - m;
    // Sand: blocks of slightly different tone.
    const T = 16;
    for (let m = Math.floor(m0 / T) * T; m < m1; m += T) {
      for (let x = 0; x < W; x += T) {
        const n = hashUnit(seed, x, m), d = noise1(seed + 3, m + x * 0.7, 140);
        const l = 70 + d * 4 + n * 2.5;
        c.fillStyle = `hsl(${36 + d * 3}, ${48 + n * 6}%, ${l}%)`;
        c.fillRect(x, Y(m + T), T + 0.5, T + 0.5);
      }
    }
    // Dunes: soft ridges, light on the upper side, shadow on the lower.
    for (let m = Math.floor(m0 / 48) * 48 - 48; m < m1 + 48; m += 48) {
      for (let x = -40; x < W + 40; x += 90) {
        const h = hashUnit(seed, 91, x, m);
        if (h > 0.55) continue;
        const cx = x + hashUnit(seed, 92, x, m) * 80, cm = m + hashUnit(seed, 93, x, m) * 40, r = 26 + h * 50;
        c.beginPath(); c.ellipse(cx, Y(cm), r, r * 0.22, -0.15, Math.PI * 1.05, Math.PI * 1.95);
        c.strokeStyle = "rgba(255,246,220,.32)"; c.lineWidth = 2.2; c.stroke();
        c.beginPath(); c.ellipse(cx + 1, Y(cm) + 2.2, r, r * 0.22, -0.15, Math.PI * 0.05, Math.PI * 0.95);
        c.strokeStyle = "rgba(120,80,30,.16)"; c.lineWidth = 3; c.stroke();
      }
    }
    for (const f of this.features) if (m1 > f.from - 40 && m0 < f.to + 40) this[f.type] && this[f.type](c, f, m0, m1, Y);
    this.scatter(c, m0, m1, Y);
  }

  scatter(c, m0, m1, Y) {
    const seed = this.seed, step = 20;
    for (let m = Math.floor(m0 / step) * step - step; m < m1 + step; m += step) {
      for (let x = 0; x < W; x += step) {
        const h = hashUnit(seed, 11, x, m);
        if (h > 0.16) continue;
        const px = x + hashUnit(seed, 12, x, m) * step, pm = m + hashUnit(seed, 13, x, m) * step;
        if (this.covered(px, pm)) continue;
        if (h < 0.05) rock(c, px, Y(pm), 2 + hashUnit(seed, 14, x, m) * 4.5);
        else if (h < 0.12) scrub(c, px, Y(pm), 2 + hashUnit(seed, 15, x, m) * 3);
        else crater(c, px, Y(pm), 3 + hashUnit(seed, 16, x, m) * 5);
      }
    }
  }

  // ---- Features ------------------------------------------------------------------------------------------
  road(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const edge = (sideW) => {
      c.beginPath();
      for (let m = a; m <= b; m += 4) c.lineTo(this.roadX(f, m) - sideW, Y(m));
      for (let m = b; m >= a; m -= 4) c.lineTo(this.roadX(f, m) + sideW, Y(m));
      c.closePath();
    };
    edge(15); c.fillStyle = "rgba(150,120,80,.35)"; c.fill();
    edge(11); c.fillStyle = "#5d5850"; c.fill();
    c.beginPath();
    for (let m = Math.ceil(a / 28) * 28; m < b; m += 28) { c.moveTo(this.roadX(f, m), Y(m)); c.lineTo(this.roadX(f, m + 12), Y(m + 12)); }
    c.strokeStyle = "#e2c45a"; c.lineWidth = 1.4; c.stroke();
    for (const s of [-1, 1]) {
      c.beginPath();
      for (let m = a; m <= b; m += 4) c.lineTo(this.roadX(f, m) + s * 10, Y(m));
      c.strokeStyle = "rgba(255,255,255,.18)"; c.lineWidth = 0.8; c.stroke();
    }
  }
  river(c, f, m0, m1, Y) {
    const seed = this.seed + 21;
    if (f.x == null) {
      // Across the map: a band between from and to that wanders a little.
      const mid = (f.from + f.to) / 2, half = (f.to - f.from) * 0.28;
      const edge = (s, w) => { for (let x = -8; x <= W + 8; x += 6) c.lineTo(x, Y(mid + noise1(seed, x, 90) * 34 + s * (half + w + noise1(seed + 1, x, 50) * 6))); };
      c.beginPath(); edge(1, 9); for (let x = W + 8; x >= -8; x -= 6) c.lineTo(x, Y(mid + noise1(seed, x, 90) * 34 - (half + 9 + noise1(seed + 2, x, 50) * 6))); c.closePath();
      c.fillStyle = "rgba(110,80,40,.35)"; c.fill();
      c.beginPath(); edge(1, 0); for (let x = W + 8; x >= -8; x -= 6) c.lineTo(x, Y(mid + noise1(seed, x, 90) * 34 - (half + noise1(seed + 2, x, 50) * 6))); c.closePath();
      const g = c.createLinearGradient(0, Y(mid + half), 0, Y(mid - half));
      g.addColorStop(0, "#2f7f9a"); g.addColorStop(0.5, "#235f7e"); g.addColorStop(1, "#1b4a66");
      c.fillStyle = g; c.fill();
      c.strokeStyle = "rgba(220,245,255,.28)"; c.lineWidth = 0.9;
      for (let i = 0; i < 14; i++) {
        const x = hashUnit(seed, 3, i) * W, m = mid + (hashUnit(seed, 4, i) - 0.5) * half * 1.3 + noise1(seed, x, 90) * 34;
        c.beginPath(); c.moveTo(x - 8, Y(m)); c.quadraticCurveTo(x, Y(m) - 2, x + 8, Y(m)); c.stroke();
      }
      return;
    }
    // Along the map: a winding bed from x to x + w, wet or dry.
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const cx = (m) => f.x + f.w / 2 + noise1(seed, m, 220) * 40;
    const hw = (m) => (f.w / 2) * (0.7 + 0.3 * noise1(seed + 5, m, 90)) * Math.min(1, taper(m, f.from, f.to, 120) * 2);
    const band = (extra) => { c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(cx(m) - hw(m) - extra, Y(m)); for (let m = b; m >= a; m -= 4) c.lineTo(cx(m) + hw(m) + extra, Y(m)); c.closePath(); };
    band(8); c.fillStyle = "rgba(120,90,50,.3)"; c.fill();
    band(0);
    if (f.dry) {
      c.fillStyle = "#c9b48c"; c.fill();
      for (let m = Math.floor(a / 12) * 12; m < b; m += 12) {
        const h = hashUnit(seed, 6, m);
        rock(c, cx(m) + (h - 0.5) * hw(m) * 1.4, Y(m), 1.2 + h * 2);
      }
    } else { c.fillStyle = "#245f7e"; c.fill(); }
  }
  canyon(c, f, m0, m1, Y) {
    const seed = this.seed + 33;
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const t = (m) => taper(m, f.from, f.to, 160);
    const L = (m) => f.x + f.w / 2 - (f.w / 2) * t(m) * (0.8 + 0.2 * noise1(seed, m, 70)) + noise1(seed + 1, m, 30) * 4;
    const R = (m) => f.x + f.w / 2 + (f.w / 2) * t(m) * (0.8 + 0.2 * noise1(seed + 2, m, 70)) + noise1(seed + 3, m, 30) * 4;
    const shape = (dl, dr) => { c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(L(m) - dl, Y(m)); for (let m = b; m >= a; m -= 4) c.lineTo(R(m) + dr, Y(m)); c.closePath(); };
    shape(5, 5); c.fillStyle = "#9a6a3c"; c.fill();                 // the rim
    shape(0, 0); c.fillStyle = "#3a2416"; c.fill();                 // the deep floor
    shape(-8, -8); c.fillStyle = "#4e321e"; c.fill();
    // Light from the top left: the right wall catches it, the left wall is in shadow.
    c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(R(m), Y(m)); for (let m = b; m >= a; m -= 4) c.lineTo(R(m) - 7 * t(m), Y(m)); c.closePath();
    c.fillStyle = "#b07a44"; c.fill();
    c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(L(m), Y(m)); for (let m = b; m >= a; m -= 4) c.lineTo(L(m) + 10 * t(m), Y(m)); c.closePath();
    c.fillStyle = "#1e120a"; c.fill();
  }
  base(c, f, m0, m1, Y) {
    const seed = this.seed + 44;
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
  flats(c, f, m0, m1, Y) {
    const seed = this.seed + 55;
    const a = Math.max(f.from, m0 - 2), b = Math.min(f.to, m1 + 2);
    if (b <= a) return;
    const edge = (m) => taper(m, f.from, f.to, 140);
    for (let m = Math.floor(a / 8) * 8; m < b; m += 8) {
      const e = edge(m), inset = (1 - e) * W * 0.5;
      c.fillStyle = `rgba(240,234,220,${0.55 + 0.35 * e})`;
      c.fillRect(inset + noise1(seed, m, 60) * 10, Y(m + 8), W - inset * 2, 8.6);
    }
    c.strokeStyle = "rgba(150,140,120,.4)"; c.lineWidth = 0.6;
    for (let m = Math.floor(a / 40) * 40; m < b; m += 40) for (let x = 0; x < W; x += 40) {
      if (edge(m) < 0.6) continue;
      const px = x + hashUnit(seed, x, m) * 40, pm = m + hashUnit(seed, 1, x, m) * 40;
      c.beginPath(); c.moveTo(px, Y(pm));
      for (let i = 0; i < 4; i++) c.lineTo(px + (hashUnit(seed, 2, x, m, i) - 0.5) * 50, Y(pm + (hashUnit(seed, 3, x, m, i) - 0.5) * 50));
      c.stroke();
    }
  }
  mesa(c, f, m0, m1, Y) {
    const seed = this.seed + 66;
    for (let m = Math.floor(f.from / 120) * 120; m < f.to; m += 120) {
      if (m + 160 < m0 || m - 160 > m1) continue;
      for (let i = 0; i < 2; i++) {
        const h = hashUnit(seed, m, i);
        if (h > 0.8) continue;
        const cx = (i ? W * 0.62 : W * 0.06) + hashUnit(seed, 1, m, i) * W * 0.32, cm = m + hashUnit(seed, 2, m, i) * 100, r = 30 + h * 44;
        if (cm < f.from + r * 0.5 || cm > f.to - r * 0.5) continue;
        const pts = [];
        for (let k = 0; k < 14; k++) { const a = (k / 14) * Math.PI * 2, rr = r * (0.75 + hashUnit(seed, 3, m, i, k) * 0.35); pts.push(cx + Math.cos(a) * rr, Y(cm) + Math.sin(a) * rr * 0.85); }
        const shape = (dx, dy) => { c.beginPath(); for (let k = 0; k < pts.length; k += 2) c.lineTo(pts[k] + dx, pts[k + 1] + dy); c.closePath(); };
        shape(7, 9); c.fillStyle = "rgba(70,30,10,.45)"; c.fill();     // its shadow
        shape(2, 3); c.fillStyle = "#7a3420"; c.fill();                // the cliff
        shape(0, 0);
        const g = c.createLinearGradient(cx - r, Y(cm) - r, cx + r, Y(cm) + r);
        g.addColorStop(0, "#e4935e"); g.addColorStop(1, "#b0532e");
        c.fillStyle = g; c.fill();
        c.strokeStyle = "rgba(255,220,180,.35)"; c.lineWidth = 1; c.stroke();
      }
    }
  }
}

// ---- Small things on the ground -------------------------------------------------------------------------------
function rock(c, x, y, r) {
  c.beginPath(); c.ellipse(x + r * 0.35, y + r * 0.4, r, r * 0.7, 0.3, 0, Math.PI * 2); c.fillStyle = "rgba(80,55,25,.35)"; c.fill();
  c.beginPath(); c.ellipse(x, y, r, r * 0.72, 0.3, 0, Math.PI * 2);
  const g = c.createLinearGradient(x - r, y - r, x + r, y + r);
  g.addColorStop(0, "#d8c4a0"); g.addColorStop(1, "#7a6548");
  c.fillStyle = g; c.fill();
}
function scrub(c, x, y, r) {
  c.fillStyle = "rgba(70,50,20,.25)";
  c.beginPath(); c.arc(x + 1, y + 1.2, r, 0, Math.PI * 2); c.fill();
  for (let i = 0; i < 3; i++) {
    c.beginPath(); c.arc(x + (i - 1) * r * 0.6, y + (i % 2) * r * 0.4 - r * 0.2, r * 0.7, 0, Math.PI * 2);
    c.fillStyle = i === 1 ? "#8a8a44" : "#6e7034"; c.fill();
  }
}
function crater(c, x, y, r) {
  c.beginPath(); c.ellipse(x, y, r, r * 0.8, 0, 0, Math.PI * 2); c.fillStyle = "rgba(110,80,45,.28)"; c.fill();
  c.beginPath(); c.ellipse(x - r * 0.15, y - r * 0.15, r * 0.7, r * 0.55, 0, 0, Math.PI * 2); c.fillStyle = "rgba(90,60,30,.25)"; c.fill();
  c.beginPath(); c.arc(x, y, r, Math.PI * 0.1, Math.PI * 0.9); c.strokeStyle = "rgba(255,240,210,.35)"; c.lineWidth = 0.8; c.stroke();
}
function building(c, x, y, w, h) {
  c.fillStyle = "rgba(40,35,25,.45)"; c.fillRect(x + 4, y + 5, w, h);           // shadow
  c.fillStyle = "#6f6a60"; c.fillRect(x, y + 2, w, h);                           // the lit wall
  const g = c.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, "#d9d3c4"); g.addColorStop(1, "#a29b8a");
  c.fillStyle = g; c.fillRect(x, y, w, h - 1);
  c.strokeStyle = "rgba(0,0,0,.25)"; c.lineWidth = 0.6; c.strokeRect(x + 0.3, y + 0.3, w - 0.6, h - 1.6);
  c.fillStyle = "rgba(60,60,60,.55)";
  for (let i = 0; i < Math.floor(w / 10); i++) c.fillRect(x + 4 + i * 10, y + 4, 4, 3);
}
function tankFarm(c, x, y, r) {
  for (const [dx, dy] of [[-r * 0.9, 0], [r * 0.9, 0]]) {
    c.beginPath(); c.arc(x + dx + 2.5, y + dy + 3, r * 0.8, 0, Math.PI * 2); c.fillStyle = "rgba(40,35,25,.4)"; c.fill();
    c.beginPath(); c.arc(x + dx, y + dy, r * 0.8, 0, Math.PI * 2);
    const g = c.createRadialGradient(x + dx - r * 0.3, y + dy - r * 0.3, 0, x + dx, y + dy, r);
    g.addColorStop(0, "#f2efe6"); g.addColorStop(1, "#8f8a7e");
    c.fillStyle = g; c.fill();
  }
}
function pad(c, x, y) {
  c.beginPath(); c.arc(x, y, 12, 0, Math.PI * 2); c.fillStyle = "#8d877a"; c.fill();
  c.strokeStyle = "#e2b83a"; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, 9, 0, Math.PI * 2); c.stroke();
  c.beginPath(); c.moveTo(x - 4, y - 5); c.lineTo(x - 4, y + 5); c.moveTo(x + 4, y - 5); c.lineTo(x + 4, y + 5); c.moveTo(x - 4, y); c.lineTo(x + 4, y); c.stroke();
}
