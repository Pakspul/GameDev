// The North Pole's ground from above: a blue-grey ice sheet (never bright white: the ship, its shadow and the
// enemy bullets must stand out on it, pillar 2) with cracks, snowdrifts and loose blocks, plus the map's
// features: leads of dark open water along the map (an icebreaker sails them; their shape comes from
// levels/ice.js), cracks of open water across it, pressure ridges, fields of floes, icebergs frozen in, a
// research station, snowcat tracks and bases. Snow falls over it all (WEATHER, drawn by the renderer).
// See regions/index.js for the interface.
import { W } from "../../config.js";
import { hashUnit } from "../../rng.js";
import { noise1, taper, paintBase, paintArmyBase } from "./common.js";
import { leadX, leadHalf } from "../../levels/ice.js";

const TAU = Math.PI * 2;
/** The order features are painted in, bottom to top: water cuts through ridges; floes float on water. */
const ORDER = ["ridge", "crack", "lead", "floes", "bergs", "track", "station", "base", "armybase"];
const WATER = ["#1c3346", "#213c52", "#284760"];

export class NorthPoleGround {
  constructor(seed, features) {
    this.seed = seed;
    this.features = features;
    this.byType = {};
    for (const t of ORDER) this.byType[t] = features.filter((f) => f.type === t);
  }

  paint(c, m0, m1) {
    const Y = (m) => m1 - m;
    this.ice(c, m0, m1, Y);
    this.scatter(c, m0, m1, Y);
    for (const t of ORDER) for (const f of this.byType[t]) if (m1 > f.from - 90 && m0 < f.to + 90) this[t](c, f, m0, m1, Y);
  }

  // ---- The ice sheet ---------------------------------------------------------------------------------------
  ice(c, m0, m1, Y) {
    const seed = this.seed, T = 16;
    for (let m = Math.floor(m0 / T) * T; m < m1; m += T) {
      for (let x = 0; x < W; x += T) {
        const n = hashUnit(seed, x, m), d = noise1(seed + 3, m + x * 0.6, 160);
        c.fillStyle = `hsl(${206 + d * 4}, ${15 + n * 5}%, ${69 + d * 4 + n * 1.8}%)`;
        c.fillRect(x, Y(m + T), T + 0.5, T + 0.5);
      }
    }
    // Soft patches of fresh snow and of bare blue ice.
    for (let m = Math.floor(m0 / 90) * 90 - 90; m < m1 + 90; m += 90) {
      for (let x = -30; x < W + 30; x += 120) {
        const h = hashUnit(seed, 40, x, m);
        if (h > 0.6) continue;
        const cx = x + hashUnit(seed, 41, x, m) * 120, cm = m + hashUnit(seed, 42, x, m) * 90, r = 30 + h * 60;
        const g = c.createRadialGradient(cx, Y(cm), 0, cx, Y(cm), r);
        const col = h < 0.35 ? "235,242,248" : "120,150,178";
        g.addColorStop(0, `rgba(${col},${h < 0.35 ? 0.3 : 0.18})`); g.addColorStop(1, `rgba(${col},0)`);
        c.fillStyle = g; c.beginPath(); c.ellipse(cx, Y(cm), r * 1.4, r * 0.8, -0.35, 0, TAU); c.fill();
      }
    }
    // Cracks in the ice: thin dark lines with a lit lip.
    for (let m = Math.floor(m0 / 70) * 70 - 70; m < m1 + 70; m += 70) {
      for (let x = 0; x < W; x += 90) {
        if (hashUnit(seed, 50, x, m) > 0.45) continue;
        let px = x + hashUnit(seed, 51, x, m) * 90, pm = m + hashUnit(seed, 52, x, m) * 70;
        const pts = [px, pm];
        let a = hashUnit(seed, 53, x, m) * TAU;
        for (let k = 0; k < 5; k++) {
          a += (hashUnit(seed, 54, x, m, k) - 0.5) * 1.3;
          const len = 8 + hashUnit(seed, 55, x, m, k) * 14;
          px += Math.cos(a) * len; pm += Math.sin(a) * len;
          pts.push(px, pm);
        }
        const line = (dx, dy) => { c.beginPath(); c.moveTo(pts[0] + dx, Y(pts[1]) + dy); for (let k = 2; k < pts.length; k += 2) c.lineTo(pts[k] + dx, Y(pts[k + 1]) + dy); };
        line(-0.6, -0.6); c.strokeStyle = "rgba(255,255,255,.35)"; c.lineWidth = 0.8; c.stroke();
        line(0, 0); c.strokeStyle = "rgba(60,88,114,.42)"; c.lineWidth = 0.8; c.stroke();
      }
    }
  }

  // ---- Snowdrifts, sastrugi and loose blocks -----------------------------------------------------------------
  scatter(c, m0, m1, Y) {
    const seed = this.seed, step = 24;
    for (let m = Math.floor(m0 / step) * step - step; m < m1 + step; m += step) {
      for (let x = 0; x < W; x += step) {
        const h = hashUnit(seed, 20, x, m);
        if (h > 0.2) continue;
        const px = x + hashUnit(seed, 21, x, m) * step, pm = m + hashUnit(seed, 22, x, m) * step;
        if (this.covered(px, pm, 8)) continue;
        if (h < 0.08) drift(c, px, Y(pm), 7 + hashUnit(seed, 23, x, m) * 10);
        else if (h < 0.14) sastrugi(c, px, Y(pm), hashUnit(seed, 24, x, m));
        else block(c, px, Y(pm), 1.6 + hashUnit(seed, 25, x, m) * 2.6, hashUnit(seed, 26, x, m) * TAU);
      }
    }
  }
  /** Is (x, m) on water or a feature (with `pad` units around)? */
  covered(x, m, pad = 0) {
    for (const f of this.features) {
      if (m < f.from - 20 || m > f.to + 20) continue;
      switch (f.type) {
        case "lead": if (Math.abs(x - leadX(this.seed, f, m)) < leadHalf(this.seed, f, m) + 6 + pad) return true; break;
        case "crack": if (Math.abs(m - this.crackM(f, x)) < (f.to - f.from) * 0.32 + 6 + pad) return true; break;
        case "ridge": if (Math.abs(m - this.ridgeM(f, x)) < 16 + pad) return true; break;
        case "track": if (Math.abs(x - this.trackX(f, m)) < 10 + pad) return true; break;
        default: if (x > f.x - 6 - pad && x < f.x + f.w + 6 + pad) return true;
      }
    }
    return false;
  }

  // ---- Features ------------------------------------------------------------------------------------------
  crackM(f, x) { return (f.from + f.to) / 2 + noise1(this.seed + 61 + f.from, x, 80) * 28 + noise1(this.seed + 62 + f.from, x, 14) * 3; }
  ridgeM(f, x) { return (f.from + f.to) / 2 + noise1(this.seed + 71 + f.from, x, 100) * 24; }
  trackX(f, m) { return f.x + 12 + noise1(this.seed + 81 + f.from, m, 300) * 28; }

  /** Open water along the map: dark, with a snow lip and loose brash ice. */
  lead(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4), seed = this.seed;
    if (b <= a) return;
    const cx = (m) => leadX(seed, f, m), hw = (m) => leadHalf(seed, f, m);
    const band = (extra, jag) => {
      c.beginPath();
      for (let m = a; m <= b; m += 4) c.lineTo(cx(m) - hw(m) - extra - jag * hashUnit(seed, 1, f.from, Math.round(m)), Y(m));
      for (let m = b; m >= a; m -= 4) c.lineTo(cx(m) + hw(m) + extra + jag * hashUnit(seed, 2, f.from, Math.round(m)), Y(m));
      c.closePath();
    };
    band(4, 1.6); c.fillStyle = "#e2eaf1"; c.fill();                 // the snow lip
    band(1.5, 1); c.fillStyle = "#8fa6ba"; c.fill();                 // the ice edge in shadow
    band(0, 0.8);
    const g = c.createLinearGradient(f.x - 30, 0, f.x + f.w + 30, 0);
    g.addColorStop(0, WATER[2]); g.addColorStop(0.5, WATER[0]); g.addColorStop(1, WATER[1]);
    c.fillStyle = g; c.fill();
    this.brash(c, a, b, Y, (m) => cx(m), (m) => hw(m), f.from);
  }
  /** Loose ice in the water: small pale chips and a few slicks of new ice. */
  brash(c, a, b, Y, cx, hw, salt) {
    const seed = this.seed;
    c.fillStyle = "rgba(200,216,230,.55)";
    for (let m = Math.floor(a / 9) * 9; m < b; m += 9) {
      const h = hashUnit(seed, 3, salt, m);
      if (h > 0.55) continue;
      const half = hw(m);
      if (half < 6) continue;
      const x = cx(m) + (hashUnit(seed, 4, salt, m) - 0.5) * 1.6 * (half - 3), y = Y(m), r = 0.8 + h * 2.4;
      c.beginPath(); c.moveTo(x - r, y); c.lineTo(x - r * 0.2, y - r * 0.8); c.lineTo(x + r, y - r * 0.2); c.lineTo(x + r * 0.3, y + r * 0.7); c.closePath(); c.fill();
    }
    c.strokeStyle = "rgba(170,195,215,.22)"; c.lineWidth = 0.8;
    for (let m = Math.floor(a / 40) * 40; m < b; m += 40) {
      const half = hw(m);
      if (half < 10 || hashUnit(seed, 5, salt, m) > 0.5) continue;
      const x = cx(m) + (hashUnit(seed, 6, salt, m) - 0.5) * half;
      c.beginPath(); c.moveTo(x, Y(m) - 6); c.quadraticCurveTo(x + 3, Y(m), x, Y(m) + 6); c.stroke();
    }
  }
  /** Open water across the map: a jagged crack between ice edges. */
  crack(c, f, m0, m1, Y) {
    const half = (f.to - f.from) * 0.3;
    const edge = (s, extra) => (x) => this.crackM(f, x) + s * (half + extra + noise1(this.seed + 63 + (s > 0 ? 1 : 2), x, 9) * 2.5);
    const band = (extra) => {
      const up = edge(1, extra), down = edge(-1, extra);
      c.beginPath();
      for (let x = -8; x <= W + 8; x += 5) c.lineTo(x, Y(up(x)));
      for (let x = W + 8; x >= -8; x -= 5) c.lineTo(x, Y(down(x)));
      c.closePath();
    };
    band(4); c.fillStyle = "#e2eaf1"; c.fill();
    band(1.5); c.fillStyle = "#8fa6ba"; c.fill();
    band(0); c.fillStyle = WATER[0]; c.fill();
    const mid = (f.from + f.to) / 2;
    this.brashAcross(c, f, Y, mid, half);
  }
  brashAcross(c, f, Y, mid, half) {
    const seed = this.seed;
    c.fillStyle = "rgba(200,216,230,.5)";
    for (let x = 4; x < W; x += 7) {
      const h = hashUnit(seed, 7, f.from, x);
      if (h > 0.5) continue;
      const m = this.crackM(f, x) + (hashUnit(seed, 8, f.from, x) - 0.5) * half * 1.4, r = 0.8 + h * 2.2, y = Y(m);
      c.beginPath(); c.moveTo(x - r, y); c.lineTo(x, y - r * 0.8); c.lineTo(x + r, y); c.lineTo(x, y + r * 0.7); c.closePath(); c.fill();
    }
  }
  /** A pressure ridge across the map: a jumble of tilted ice blocks, lit from the top left. */
  ridge(c, f, m0, m1, Y) {
    const seed = this.seed + f.from;
    for (let x = -6; x < W + 8; x += 6) {
      const n = 2 + Math.floor(hashUnit(seed, 1, x) * 3);
      for (let k = 0; k < n; k++) {
        const m = this.ridgeM(f, x) + (hashUnit(seed, 2, x, k) - 0.5) * 22, px = x + (hashUnit(seed, 3, x, k) - 0.5) * 6;
        block(c, px, Y(m), 2.4 + hashUnit(seed, 4, x, k) * 3.6, hashUnit(seed, 5, x, k) * TAU);
      }
    }
  }
  /** A field of floes: open water with plates of ice packed in it. */
  floes(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4), seed = this.seed + f.from;
    if (b <= a) return;
    const mid = f.x + f.w / 2, hw = (m) => (f.w / 2) * (0.75 + 0.25 * noise1(seed, m, 90)) * Math.sqrt(taper(m, f.from, f.to, 120));
    const band = (extra) => { c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(mid - hw(m) - extra, Y(m)); for (let m = b; m >= a; m -= 4) c.lineTo(mid + hw(m) + extra, Y(m)); c.closePath(); };
    band(3); c.fillStyle = "#8fa6ba"; c.fill();
    band(0); c.fillStyle = WATER[1]; c.fill();
    const step = 22;
    for (let m = Math.floor(a / step) * step - step; m < b + step; m += step) {
      for (let x = f.x; x < f.x + f.w; x += step) {
        const px = x + 3 + hashUnit(seed, 1, x, m) * 6, pm = m + 3 + hashUnit(seed, 2, x, m) * 6;
        const r = 6 + hashUnit(seed, 3, x, m) * 5;
        if (Math.abs(px - mid) > hw(pm) - r * 0.7 || hashUnit(seed, 4, x, m) < 0.18) continue;
        floe(c, px, Y(pm), r, seed + x * 7 + m);
      }
    }
  }
  /** Icebergs frozen into the sheet, with long shadows and a ring of broken ice. */
  bergs(c, f, m0, m1, Y) {
    const seed = this.seed + f.from;
    const n = 1 + Math.floor((f.to - f.from) / 260);
    for (let i = 0; i < n; i++) {
      const r = 18 + hashUnit(seed, 1, i) * 20, cm = f.from + ((i + 0.5) / n) * (f.to - f.from) + (hashUnit(seed, 2, i) - 0.5) * 60;
      const cx = f.x + r + hashUnit(seed, 3, i) * Math.max(1, f.w - 2 * r);
      if (cm + r * 2 < m0 || cm - r * 2 > m1) continue;
      berg(c, cx, Y(cm), r, seed + i * 31);
    }
  }
  /** Snowcat tracks: two grooves with tread marks. */
  track(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    for (const s of [-5, 5]) {
      c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(this.trackX(f, m) + s, Y(m));
      c.strokeStyle = "rgba(108,128,150,.42)"; c.lineWidth = 3; c.stroke();
      c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(this.trackX(f, m) + s - 1.4, Y(m));
      c.strokeStyle = "rgba(255,255,255,.3)"; c.lineWidth = 0.7; c.stroke();
    }
    c.beginPath();
    for (let m = Math.ceil(a / 3) * 3; m < b; m += 3) for (const s of [-5, 5]) { const x = this.trackX(f, m) + s; c.moveTo(x - 1.3, Y(m)); c.lineTo(x + 1.3, Y(m)); }
    c.strokeStyle = "rgba(80,100,124,.28)"; c.lineWidth = 0.6; c.stroke();
  }
  /** A research station: a cleared pad, huts on stilts with orange roofs, a radome, fuel drums and masts. */
  station(c, f, m0, m1, Y) {
    const seed = this.seed + f.from;
    if (f.to + 40 < m0 || f.from - 40 > m1) return;
    const mid = f.x + f.w / 2;
    c.beginPath();
    for (let m = f.from; m <= f.to; m += 8) c.lineTo(mid - (f.w / 2) * Math.sqrt(taper(m, f.from, f.to, 40)), Y(m));
    for (let m = f.to; m >= f.from; m -= 8) c.lineTo(mid + (f.w / 2) * Math.sqrt(taper(m, f.from, f.to, 40)), Y(m));
    c.closePath(); c.fillStyle = "rgba(150,165,180,.45)"; c.fill();
    // Walkways first, then the buildings on them.
    const huts = [];
    const rows = Math.max(2, Math.floor((f.to - f.from) / 60));
    for (let i = 0; i < rows; i++) {
      const m = f.from + 30 + (i / Math.max(1, rows - 1)) * (f.to - f.from - 60);
      const n = 1 + Math.floor(hashUnit(seed, 1, i) * 2.5);
      for (let k = 0; k < n; k++) huts.push({ x: f.x + 22 + hashUnit(seed, 2, i, k) * (f.w - 44), m, k: hashUnit(seed, 3, i, k) });
    }
    c.beginPath();
    for (let i = 1; i < huts.length; i++) { c.moveTo(huts[i - 1].x, Y(huts[i - 1].m)); c.lineTo(huts[i].x, Y(huts[i].m)); }
    c.strokeStyle = "rgba(90,96,104,.55)"; c.lineWidth = 2.2; c.stroke();
    for (const h of huts) {
      const x = h.x, y = Y(h.m);
      if (h.k < 0.2) radome(c, x, y, 9);
      else if (h.k < 0.33) drums(c, x, y);
      else hut(c, x, y, 16 + h.k * 12, 10 + h.k * 5, h.k < 0.7 ? "#c8643a" : "#b8a35a");
    }
    // Two masts with guy lines and long thin shadows.
    for (let i = 0; i < 2; i++) {
      const x = f.x + 10 + hashUnit(seed, 5, i) * (f.w - 20), y = Y(f.from + 20 + hashUnit(seed, 6, i) * (f.to - f.from - 40));
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + 16, y + 20); c.strokeStyle = "rgba(40,50,62,.35)"; c.lineWidth = 1.2; c.stroke();
      c.beginPath(); c.arc(x, y, 1.8, 0, TAU); c.fillStyle = "#e03a2e"; c.fill();
      c.beginPath(); for (const [dx, dy] of [[-7, -5], [7, -5], [0, 8]]) { c.moveTo(x, y); c.lineTo(x + dx, y + dy); } c.strokeStyle = "rgba(60,64,70,.35)"; c.lineWidth = 0.5; c.stroke();
    }
  }
  base(c, f, m0, m1, Y) { paintBase(c, f, m0, m1, Y, this.seed + 44); }
  armybase(c, f, m0, m1, Y) { paintArmyBase(c, f, m0, m1, Y, "236,241,245"); }
}
NorthPoleGround.FEATURES = ["lead", "crack", "ridge", "floes", "bergs", "track", "station", "base", "armybase"];
/** Snow falls over the North Pole (render.js draws it above the ground, below the bullets). */
NorthPoleGround.WEATHER = "snow";

// ---- Small things on the ice ----------------------------------------------------------------------------------
/** A snowdrift: a soft bright tongue along the wind, its lee side in shadow. */
function drift(c, x, y, r) {
  c.save(); c.translate(x, y); c.rotate(-0.35);
  c.beginPath(); c.ellipse(1.2, 1.4, r, r * 0.32, 0, 0, TAU); c.fillStyle = "rgba(90,115,140,.18)"; c.fill();
  c.beginPath(); c.ellipse(0, 0, r, r * 0.3, 0, 0, TAU); c.fillStyle = "rgba(236,243,249,.55)"; c.fill();
  c.restore();
}
/** Sastrugi: wind-cut ridges in the snow, a few short parallel strokes. */
function sastrugi(c, x, y, v) {
  c.beginPath();
  for (let k = 0; k < 3; k++) { const dy = (k - 1) * 2.4; c.moveTo(x - 5 - v * 3, y + dy); c.quadraticCurveTo(x, y + dy - 1.4, x + 5 + v * 2, y + dy + 0.6); }
  c.strokeStyle = "rgba(80,104,128,.25)"; c.lineWidth = 0.7; c.stroke();
}
/** A block of ice: lit top, shaded sides, a short shadow to the bottom right. */
function block(c, x, y, r, a) {
  const pts = [];
  for (let k = 0; k < 5; k++) { const t = a + (k / 5) * TAU; pts.push(x + Math.cos(t) * r * (0.75 + ((k * 37) % 5) * 0.08), y + Math.sin(t) * r * (0.75 + ((k * 53) % 5) * 0.08)); }
  const shape = (dx, dy) => { c.beginPath(); for (let k = 0; k < pts.length; k += 2) c.lineTo(pts[k] + dx, pts[k + 1] + dy); c.closePath(); };
  shape(r * 0.45, r * 0.55); c.fillStyle = "rgba(60,84,110,.32)"; c.fill();
  shape(0, 0);
  const g = c.createLinearGradient(x - r, y - r, x + r, y + r);
  g.addColorStop(0, "#f1f6fa"); g.addColorStop(1, "#9fb3c6");
  c.fillStyle = g; c.fill();
}
/** A floe: a flat plate of ice with a lit edge and a thin dark waterline. */
function floe(c, x, y, r, seed) {
  const pts = [], n = 6;
  for (let k = 0; k < n; k++) { const t = (k / n) * TAU + hashUnit(seed, k) * 0.6, rr = r * (0.7 + hashUnit(seed, k + 9) * 0.4); pts.push(x + Math.cos(t) * rr, y + Math.sin(t) * rr * 0.85); }
  const shape = (dx, dy) => { c.beginPath(); for (let k = 0; k < pts.length; k += 2) c.lineTo(pts[k] + dx, pts[k + 1] + dy); c.closePath(); };
  shape(1.4, 1.8); c.fillStyle = "rgba(8,20,32,.45)"; c.fill();
  shape(0, 0); c.fillStyle = "#c9d6e2"; c.fill();
  c.strokeStyle = "rgba(255,255,255,.6)"; c.lineWidth = 0.8; c.stroke();
  shape(-1, -1.2); c.fillStyle = "rgba(240,246,250,.35)"; c.fill();
}
/** An iceberg: a long blue shadow, darker cliffs, a pale top with a few cracks, broken ice around it. */
function berg(c, x, y, r, seed) {
  const pts = [], n = 9;
  for (let k = 0; k < n; k++) { const t = (k / n) * TAU, rr = r * (0.7 + hashUnit(seed, k) * 0.38); pts.push(x + Math.cos(t) * rr, y + Math.sin(t) * rr * 0.8); }
  const shape = (dx, dy, s = 1) => { c.beginPath(); for (let k = 0; k < pts.length; k += 2) c.lineTo(x + (pts[k] - x) * s + dx, y + (pts[k + 1] - y) * s + dy); c.closePath(); };
  for (let k = 0; k < 10; k++) { const t = hashUnit(seed, 20, k) * TAU, d = r * (1.05 + hashUnit(seed, 21, k) * 0.4); block(c, x + Math.cos(t) * d, y + Math.sin(t) * d * 0.8, 1.8 + hashUnit(seed, 22, k) * 2.2, t); }
  shape(r * 0.55, r * 0.7, 1.05); c.fillStyle = "rgba(48,74,104,.38)"; c.fill();     // its shadow on the ice
  shape(r * 0.12, r * 0.16); c.fillStyle = "#7f9bb5"; c.fill();                        // the cliffs
  shape(0, 0, 0.92);
  const g = c.createLinearGradient(x - r, y - r, x + r, y + r);
  g.addColorStop(0, "#f4f8fb"); g.addColorStop(0.6, "#cbd9e6"); g.addColorStop(1, "#9db4c9");
  c.fillStyle = g; c.fill();
  c.beginPath();
  for (let k = 0; k < 3; k++) { const t = hashUnit(seed, 30, k) * TAU; c.moveTo(x, y); c.lineTo(x + Math.cos(t) * r * 0.6, y + Math.sin(t) * r * 0.5); }
  c.strokeStyle = "rgba(90,120,150,.35)"; c.lineWidth = 0.8; c.stroke();
}
function hut(c, x, y, w, h, roof) {
  c.fillStyle = "rgba(40,55,72,.4)"; c.fillRect(x - w / 2 + 3, y - h / 2 + 4, w, h);
  c.fillStyle = roof; c.fillRect(x - w / 2, y - h / 2, w, h);
  c.fillStyle = "rgba(0,0,0,.2)"; c.fillRect(x - w / 2, y, w, h / 2);
  c.fillStyle = "rgba(255,240,220,.2)"; c.fillRect(x - w / 2, y - h / 2, w, h / 3);
  c.strokeStyle = "rgba(30,20,14,.35)"; c.lineWidth = 0.5; c.strokeRect(x - w / 2, y - h / 2, w, h);
}
function radome(c, x, y, r) {
  c.beginPath(); c.arc(x + r * 0.4, y + r * 0.5, r, 0, TAU); c.fillStyle = "rgba(40,55,72,.38)"; c.fill();
  c.beginPath(); c.arc(x, y, r, 0, TAU);
  const g = c.createRadialGradient(x - r * 0.4, y - r * 0.4, 0, x, y, r);
  g.addColorStop(0, "#ffffff"); g.addColorStop(1, "#a9b6c3");
  c.fillStyle = g; c.fill();
  c.strokeStyle = "rgba(90,104,120,.35)"; c.lineWidth = 0.5;
  c.beginPath(); c.moveTo(x - r, y); c.lineTo(x + r, y); c.moveTo(x, y - r); c.lineTo(x, y + r); c.stroke();
}
function drums(c, x, y) {
  for (let k = 0; k < 6; k++) {
    const dx = (k % 3) * 4.2 - 4.2, dy = Math.floor(k / 3) * 4.2 - 2;
    c.beginPath(); c.arc(x + dx + 0.8, y + dy + 1, 1.9, 0, TAU); c.fillStyle = "rgba(40,55,72,.4)"; c.fill();
    c.beginPath(); c.arc(x + dx, y + dy, 1.9, 0, TAU); c.fillStyle = k % 2 ? "#3f6e8e" : "#a6483a"; c.fill();
  }
}
