// The Sahara's ground: sand with dunes, rocks, scrub and small craters, plus the map's features (roads,
// rivers across or along the map, wet or dry, canyons, bases, salt flats, mesas). See regions/index.js for
// the interface every region's painter has.
import { W } from "../../config.js";
import { hashUnit } from "../../rng.js";
import { noise1, taper, paintBase, paintArmyBase } from "./common.js";

export class SaharaGround {
  constructor(seed, features) { this.seed = seed; this.features = features; }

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
  base(c, f, m0, m1, Y) { paintBase(c, f, m0, m1, Y, this.seed + 44); }
  armybase(c, f, m0, m1, Y) { paintArmyBase(c, f, m0, m1, Y, "224,198,150"); }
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
SaharaGround.FEATURES = ["road", "river", "canyon", "base", "flats", "mesa", "armybase"];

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
