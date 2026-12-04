// The Mountains from above: a height field (ridges, valleys, summits) shaded with light from the top left, so
// slopes facing it are lit and the others fall into shade; green valleys, grey rock, snow on the heights. The
// field is worked out at one point every RES units into a small image and drawn scaled up, which keeps it soft
// and cheap. On top, the map's features: roads with hairpins (hidden where they run through a tunnel, with a
// mouth at each end), cableways, frozen lakes, a dam with its reservoir, bases, and pines in the valleys. The
// colours stay muted except the snow, and enemy bullets (pink, violet, dark rims) stand out on all of it.
// See regions/index.js for the interface; the features are described in levels/ground.js.
import { W } from "../../config.js";
import { hashUnit } from "../../rng.js";
import { noise1, paintBase, paintArmyBase } from "./common.js";
import { roadXAt, cableM } from "../../levels/ground.js";

const RES = 2;            // field units per point of the height field
const TAU = Math.PI * 2;
// Octaves of the height field: lattice step (units), weight, ridged (sharp crests)?, the angle its lattice is
// turned by (so no octave lines up with the screen or with another).
const OCT = [[170, 0.52, false, 0.45], [80, 0.26, true, 1.2], [34, 0.1, true, 2.1], [14, 0.045, false, 0.8]];
// Light from the top left and a little above: x left, m up (towards the top of the screen).
const L = (() => { const v = [-0.6, 0.55, 0.58], n = Math.hypot(...v); return v.map((a) => a / n); })();
const RELIEF = 150;       // how steep a height difference looks
const ORDER = ["lake", "dam", "road", "tunnel", "base", "armybase", "cable"];

const smooth = (t) => t * t * (3 - 2 * t);
const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
const mix = (a, b, t) => a + (b - a) * t;

export class MountainsGround {
  constructor(seed, features) {
    this.seed = seed;
    this.features = features;
    this.byType = {};
    for (const t of [...ORDER, "peak"]) this.byType[t] = features.filter((f) => f.type === t);
    this.cv = null;
  }

  paint(c, m0, m1) {
    const Y = (m) => m1 - m;
    this.relief(c, m0, m1);
    this.pines(c, m0, m1, Y);
    for (const t of ORDER) for (const f of this.byType[t]) if (m1 > f.from - 80 && m0 < f.to + 80) this[t](c, f, m0, m1, Y);
  }

  // ---- The height field --------------------------------------------------------------------------------------
  /** One octave's lattice of gradients (gradient noise: no lines along the lattice) over the turned rectangle
   *  x in [x0, x1], m in [ma, mb]: { gx, gm: Float32Array, nx, i0, j0, step, cos, sin }. */
  lattice(o, step, ang, x0, x1, ma, mb) {
    const cos = Math.cos(ang), sin = Math.sin(ang);
    let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
    for (const [x, m] of [[x0, ma], [x1, ma], [x0, mb], [x1, mb]]) {
      const u = x * cos - m * sin, v = x * sin + m * cos;
      u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v);
    }
    const i0 = Math.floor(u0 / step), i1 = Math.floor(u1 / step) + 1, j0 = Math.floor(v0 / step), j1 = Math.floor(v1 / step) + 1;
    const nx = i1 - i0 + 1, n = nx * (j1 - j0 + 1), gx = new Float32Array(n), gm = new Float32Array(n);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const a = hashUnit(this.seed, 60 + o, i, j) * TAU, k = (j - j0) * nx + (i - i0);
      gx[k] = Math.cos(a); gm[k] = Math.sin(a);
    }
    return { gx, gm, nx, i0, j0, step, cos, sin };
  }
  /** What a row of the height field shares, worked out once per row: the valley's middle, where the roads run
   *  (and how deep their notch is there), how much each tunnel's ridge rises. */
  row(m) {
    const R = this._row || (this._row = { xc: 0, roads: [], tunnels: [] });
    R.xc = W / 2 + noise1(this.seed + 5, m, 300) * 90;
    R.roads.length = 0;
    for (const r of this.near.road) {
      const xr = roadXAt(r.pts, m);
      if (xr != null) R.roads.push(xr, 0.2 * smooth(Math.min(1, (m - r.from) / 50, (r.to - m) / 50)));
    }
    R.tunnels.length = 0;
    for (const t of this.near.tunnel) {
      const k = Math.max(0, Math.min(1, (m - t.from + 40) / 40, (t.to + 40 - m) / 40));
      if (k > 0) R.tunnels.push((t.x0 + t.x1) / 2, 0.42 * smooth(k));
    }
    return R;
  }
  /** The height at (x, m), 0 (valley floor) to about 1 (snowy summit). Needs this.lat for the area and the row's
   *  shared values (row(m)). */
  height(x, m, R) {
    let h = 0;
    for (let o = 0; o < OCT.length; o++) {
      const [, w, ridged] = OCT[o], Q = this.lat[o];
      const fx = (x * Q.cos - m * Q.sin) / Q.step, fm = (x * Q.sin + m * Q.cos) / Q.step;
      const i = Math.floor(fx), j = Math.floor(fm), dx = fx - i, dm = fm - j, k = (j - Q.j0) * Q.nx + (i - Q.i0);
      const GX = Q.gx, GM = Q.gm, k2 = k + Q.nx;
      const n00 = GX[k] * dx + GM[k] * dm, n10 = GX[k + 1] * (dx - 1) + GM[k + 1] * dm;
      const n01 = GX[k2] * dx + GM[k2] * (dm - 1), n11 = GX[k2 + 1] * (dx - 1) + GM[k2 + 1] * (dm - 1);
      const u = fade(dx), n = mix(mix(n00, n10, u), mix(n01, n11, u), fade(dm)) * 1.35; // about −1 … 1
      h += (ridged ? 1 - Math.abs(n) : 0.5 + n * 0.5) * w;
    }
    // Lower in a winding valley down the middle, higher towards the sides.
    const side = Math.min(1, Math.abs(x - R.xc) / 200);
    h = h * 0.8 + 0.42 * Math.pow(side, 1.4) - 0.22;
    // Summits.
    for (const p of this.near.peak) { const d2 = ((x - p.cx) ** 2 + (m - p.cm) ** 2) / (p.r * p.r); if (d2 < 4) h += 0.62 * Math.exp(-d2 * 1.5); }
    // A ridge over each tunnel, so the road goes into the mountain.
    const T = R.tunnels;
    for (let i = 0; i < T.length; i += 2) { const d = (x - T[i]) / 90; if (d * d < 9) h += T[i + 1] * Math.exp(-d * d); }
    // Roads sit in a notch; water lies flat.
    const Rd = R.roads;
    for (let i = 0; i < Rd.length; i += 2) { const d = (x - Rd[i]) / 26; if (d * d < 9) h -= Rd[i + 1] * Math.exp(-d * d); }
    for (const f of this.near.flat) {
      const cx = f.x + f.w / 2, cm = (f.from + f.to) / 2, rx = f.w / 2 + 18, rm = (f.to - f.from) / 2 + 18;
      const d2 = ((x - cx) / rx) ** 2 + ((m - cm) / rm) ** 2;
      if (d2 < 1) h = mix(h, Math.min(h, 0.12), smooth(Math.min(1, (1 - d2) * 3)));
    }
    return h;
  }
  relief(c, m0, m1) {
    const nx = Math.ceil(W / RES) + 2, nm = Math.ceil((m1 - m0) / RES) + 4;
    const xa = -RES * 2, xb = W + RES * 2, ma = m0 - RES * 4, mb = m1 + RES * 4;
    this.lat = OCT.map(([step, , , ang], o) => this.lattice(o, step, ang, xa, xb, ma, mb));
    const near = (t, pad) => this.byType[t].filter((f) => f.to + pad > ma && f.from - pad < mb);
    this.near = { peak: near("peak", 220), tunnel: near("tunnel", 60), road: near("road", 0), flat: [...near("lake", 30), ...near("dam", 30)] };
    // Heights one point beyond the image on every side, for the slopes.
    const hx = nx + 2, hm = nm + 2;
    if (!this.H2 || this.H2.length !== hx * hm) this.H2 = new Float32Array(hx * hm);
    const H2 = this.H2;
    for (let j = 0; j < hm; j++) {
      const m = m1 + RES * 2.5 - (j - 1) * RES, R = this.row(m);
      for (let i = 0; i < hx; i++) H2[j * hx + i] = this.height((i - 2 + 0.5) * RES, m, R);
    }
    if (!this.cv) this.cv = document.createElement("canvas");
    const cv = this.cv;
    if (cv.width !== nx || cv.height !== nm) { cv.width = nx; cv.height = nm; this.img = null; }
    const g = cv.getContext("2d");
    if (!this.img) this.img = g.createImageData(nx, nm);
    const img = this.img, px = img.data;
    for (let j = 0; j < nm; j++) {
      for (let i = 0; i < nx; i++) {
        const k = (j + 1) * hx + (i + 1), h = H2[k];
        const gx = (H2[k + 1] - H2[k - 1]) / (2 * RES), gm = (H2[k - hx] - H2[k + hx]) / (2 * RES);
        let nX = -gx * RELIEF, nM = -gm * RELIEF, nZ = 1;
        const n = Math.hypot(nX, nM, nZ); nX /= n; nM /= n; nZ /= n;
        const lit = Math.max(0, nX * L[0] + nM * L[1] + nZ * L[2]);
        // The ground's colour by height: valley green, scree, rock, snow.
        let r, gg, b;
        if (h < 0.3) { const t = Math.max(0, h / 0.3); r = mix(86, 104, t); gg = mix(104, 110, t); b = mix(64, 78, t); }
        else if (h < 0.46) { const t = (h - 0.3) / 0.16; r = mix(104, 124, t); gg = mix(110, 117, t); b = mix(78, 104, t); }
        else if (h < 0.66) { const t = (h - 0.46) / 0.2; r = mix(124, 138, t); gg = mix(117, 132, t); b = mix(104, 122, t); }
        else { const t = smooth(Math.min(1, (h - 0.66) / 0.14)); r = mix(138, 222, t); gg = mix(132, 228, t); b = mix(122, 236, t); }
        const snow = h > 0.66 ? smooth(Math.min(1, (h - 0.66) / 0.14)) : 0;
        const shade = 0.42 + 0.78 * lit;
        // In the shade snow turns blue-grey, rock and grass just darker.
        let R = r * shade, G = gg * shade, B = b * shade;
        if (snow > 0 && lit < 0.75) { const t = (0.75 - lit) * 0.9 * snow; R = mix(R, 118, t); G = mix(G, 132, t); B = mix(B, 160, t); }
        const o = (j * nx + i) * 4;
        px[o] = R; px[o + 1] = G; px[o + 2] = B; px[o + 3] = 255;
      }
    }
    g.putImageData(img, 0, 0);
    this.hf = { H2, hx, hm, m1 }; // for the pines
    // Image pixel (i, j) is centred on x = (i − 0.5)·RES, m = m1 + 2.5·RES − j·RES, so the strip starts at (1, 3).
    c.imageSmoothingEnabled = true;
    c.drawImage(cv, 1, 3, W / RES, (m1 - m0) / RES, 0, 0, W, m1 - m0);
  }
  /** The height already worked out for this strip, near (x, m). */
  heightAt(x, m) {
    const { H2, hx, hm, m1 } = this.hf;
    const i = Math.round(x / RES - 0.5 + 2), j = Math.round((m1 + RES * 2.5 - m) / RES + 1);
    return i < 0 || j < 0 || i >= hx || j >= hm ? 0.5 : H2[j * hx + i];
  }

  // ---- Pines on the lower slopes ---------------------------------------------------------------------------
  pines(c, m0, m1, Y) {
    const seed = this.seed, step = 14;
    const near = (t) => this.byType[t].filter((f) => f.to > m0 - 30 && f.from < m1 + 30);
    this.nearOn = { road: near("road"), lake: near("lake"), dam: near("dam"), base: near("base") };
    for (let m = Math.floor(m0 / step) * step; m < m1; m += step) {
      for (let x = 0; x < W; x += step) {
        const v = hashUnit(seed, 70, x, m);
        if (v > 0.5) continue;
        const px = x + hashUnit(seed, 71, x, m) * step, pm = m + hashUnit(seed, 72, x, m) * step;
        if (pm < m0 - 6 || pm > m1 + 6) continue;
        const h = this.heightAt(px, pm);
        // Woods between the valley floor and the rock, thinning out at both ends.
        const band = h < 0.2 ? 0 : h < 0.3 ? (h - 0.2) / 0.1 : h < 0.44 ? 1 : h < 0.52 ? (0.52 - h) / 0.08 : 0;
        if (v > band * 0.5 || this.onFeature(px, pm)) continue;
        pine(c, px, Y(pm), 2.2 + hashUnit(seed, 73, x, m) * 1.8);
      }
    }
  }
  /** Is (x, m) on a road, a lake, the dam's water or a base (no trees there)? */
  onFeature(x, m) {
    const N = this.nearOn;
    for (const r of N.road) { if (m < r.from || m > r.to) continue; const xr = roadXAt(r.pts, m); if (xr != null && Math.abs(x - xr) < 12) return true; }
    for (const t of ["lake", "dam", "base"]) for (const f of N[t]) if (m > f.from - 16 && m < f.to + 16 && x > f.x - 16 && x < f.x + f.w + 16) return true;
    return false;
  }

  // ---- Features ------------------------------------------------------------------------------------------
  /** A frozen lake: grey-blue ice with a snowy rim and a few cracks. */
  lake(c, f, m0, m1, Y) {
    const seed = this.seed + 81, cx = f.x + f.w / 2, cm = (f.from + f.to) / 2, rx = f.w / 2, rm = (f.to - f.from) / 2;
    const p1 = hashUnit(seed, 5) * TAU, p2 = hashUnit(seed, 6) * TAU, p3 = hashUnit(seed, 7) * TAU;
    const shape = (grow) => {
      c.beginPath();
      for (let k = 0; k <= 40; k++) {
        const a = (k / 40) * TAU, w = 0.86 + 0.12 * Math.sin(2 * a + p1) + 0.08 * Math.sin(3 * a + p2) + 0.04 * Math.sin(5 * a + p3);
        c.lineTo(cx + Math.cos(a) * (rx * w + grow), Y(cm + Math.sin(a) * (rm * w + grow)));
      }
      c.closePath();
    };
    shape(7); c.fillStyle = "rgba(220,226,232,.5)"; c.fill();
    shape(0);
    const g = c.createLinearGradient(cx - rx, Y(cm + rm), cx + rx, Y(cm - rm));
    g.addColorStop(0, "#a9bac4"); g.addColorStop(1, "#7f95a4");
    c.fillStyle = g; c.fill();
    c.save(); shape(0); c.clip();
    // Snow blown across the ice.
    for (let i = 0; i < 6; i++) {
      const x = cx + (hashUnit(seed, 8, i) - 0.5) * rx * 1.5, m = cm + (hashUnit(seed, 9, i) - 0.5) * rm * 1.5;
      c.beginPath(); c.ellipse(x, Y(m), 10 + hashUnit(seed, 10, i) * 22, 4 + hashUnit(seed, 11, i) * 6, -0.4, 0, TAU);
      c.fillStyle = "rgba(235,240,245,.28)"; c.fill();
    }
    c.strokeStyle = "rgba(245,250,255,.55)"; c.lineWidth = 0.8;
    for (let i = 0; i < 7; i++) {
      let x = cx + (hashUnit(seed, 1, i) - 0.5) * rx * 1.6, m = cm + (hashUnit(seed, 2, i) - 0.5) * rm * 1.6;
      c.beginPath(); c.moveTo(x, Y(m));
      for (let s = 0; s < 4; s++) { x += (hashUnit(seed, 3, i, s) - 0.5) * 40; m += (hashUnit(seed, 4, i, s) - 0.5) * 30; c.lineTo(x, Y(m)); }
      c.stroke();
    }
    c.restore();
  }
  /** A dam: a curved concrete wall across the valley at `from`, its reservoir filling the valley above it, and
   *  a spillway below. */
  dam(c, f, m0, m1, Y) {
    const cx = f.x + f.w / 2, wall = f.from + 18;
    // The reservoir: dark water, narrowing upwards like a flooded valley.
    c.beginPath();
    for (let m = wall; m <= f.to; m += 6) c.lineTo(cx - (f.w / 2) * this.resW(f, m, 0), Y(m));
    for (let m = f.to; m >= wall; m -= 6) c.lineTo(cx + (f.w / 2) * this.resW(f, m, 1), Y(m));
    c.closePath();
    c.fillStyle = "#3d5c6a"; c.fill();
    c.strokeStyle = "rgba(210,225,230,.35)"; c.lineWidth = 1.2; c.stroke();
    c.strokeStyle = "rgba(200,225,235,.18)"; c.lineWidth = 0.8;
    for (let m = wall + 20; m < f.to - 20; m += 26) {
      const w = (f.w / 2) * Math.min(this.resW(f, m, 0), this.resW(f, m, 1)) * 0.6;
      c.beginPath(); c.moveTo(cx - w, Y(m)); c.quadraticCurveTo(cx, Y(m) - 3, cx + w, Y(m)); c.stroke();
    }
    // The spillway below the wall: a pale channel with foam.
    c.fillStyle = "rgba(60,80,90,.5)"; c.fillRect(cx - 9, Y(wall), 18, Math.min(120, wall - f.from + 100));
    c.fillStyle = "rgba(230,240,245,.45)"; c.fillRect(cx - 6, Y(wall), 12, 40);
    // The wall: an arch bowed towards the water, lit on its upper edge.
    const arch = (dm, grow) => {
      c.beginPath();
      for (let k = 0; k <= 20; k++) { const t = k / 20, x = f.x - 8 - grow + (f.w + 16 + 2 * grow) * t; c.lineTo(x, Y(wall + dm + Math.sin(t * Math.PI) * 14)); }
    };
    arch(-6, 0); c.strokeStyle = "rgba(20,20,20,.4)"; c.lineWidth = 12; c.stroke();
    arch(0, 0); c.strokeStyle = "#aaa69c"; c.lineWidth = 10; c.stroke();
    arch(3, 0); c.strokeStyle = "#d8d4c8"; c.lineWidth = 3; c.stroke();
    arch(-3, 0); c.strokeStyle = "#7b776e"; c.lineWidth = 2; c.stroke();
  }
  /** The reservoir's half width at m on one side (0 left, 1 right), as a share of the dam's: wide at the wall,
   *  narrowing up the valley, with bays and points like a flooded valley. */
  resW(f, m, side) {
    const t = (m - f.from) / (f.to - f.from), s = this.seed + 83 + side * 7;
    return Math.max(0.12, 1.08 - t * 0.85 + noise1(s, m, 55) * 0.2 + noise1(s + 3, m, 18) * 0.08) * Math.min(1, (f.to - m) / 30 + 0.2);
  }

  road(c, f, m0, m1, Y) {
    const p = f.pts, tunnels = this.byType.tunnel.filter((t) => t.from >= f.from - 1 && t.to <= f.to + 1);
    c.save();
    // Hide the road where it runs inside a tunnel.
    if (tunnels.length) {
      c.beginPath();
      let lo = m0 - 20;
      for (const t of tunnels.slice().sort((a, b) => a.from - b.from)) { if (t.from > lo) c.rect(-20, Y(t.from), W + 40, t.from - lo); lo = Math.max(lo, t.to); }
      c.rect(-20, Y(m1 + 20), W + 40, m1 + 20 - lo);
      c.clip();
    }
    const line = () => { c.beginPath(); for (const [m, x] of p) c.lineTo(x, Y(m)); };
    c.lineJoin = "round"; c.lineCap = "round";
    line(); c.strokeStyle = "rgba(30,28,24,.35)"; c.lineWidth = 13; c.stroke();
    line(); c.strokeStyle = "#8c867a"; c.lineWidth = 11; c.stroke();     // the verge, a stone wall
    line(); c.strokeStyle = "#55565a"; c.lineWidth = 8; c.stroke();
    c.setLineDash([5, 7]);
    line(); c.strokeStyle = "rgba(235,235,225,.6)"; c.lineWidth = 0.9; c.stroke();
    c.setLineDash([]);
    c.restore();
    c.lineJoin = "miter"; c.lineCap = "butt";
  }
  /** A tunnel's two mouths: a dark arch in a concrete portal, the lower one opening down, the upper one up. */
  tunnel(c, f, m0, m1, Y) {
    for (const [m, x, up] of [[f.from, f.x0, false], [f.to, f.x1, true]]) {
      if (m < m0 - 30 || m > m1 + 30) continue;
      const y = Y(m), s = up ? -1 : 1;
      c.fillStyle = "rgba(20,18,16,.45)"; c.fillRect(x - 13, y - (up ? 10 : 0) + 2, 28, 10);
      c.beginPath(); c.roundRect(x - 13, y - (up ? 9 : 1), 26, 10, 2); c.fillStyle = "#bdb8ac"; c.fill();
      c.beginPath(); c.ellipse(x, y + s * 1, 8, 6.5, 0, up ? Math.PI : 0, up ? TAU : Math.PI); c.fillStyle = "#0e0d0c"; c.fill();
      c.strokeStyle = "rgba(255,255,255,.35)"; c.lineWidth = 0.8;
      c.beginPath(); c.moveTo(x - 12, y - (up ? 9 : 1)); c.lineTo(x + 12, y - (up ? 9 : 1)); c.stroke();
    }
  }
  /** A cableway: two cables with their shadow on the slope below, and a pylon now and then. */
  cable(c, f, m0, m1, Y) {
    const at = (x) => Y(cableM(f, x));
    for (const [dx, dy, col, lw] of [[10, 14, "rgba(15,15,20,.28)", 1.6], [0, 0, "#2a2c30", 1.1]]) {
      for (const off of [-2, 2]) {
        c.beginPath(); c.moveTo(-20 + dx, at(-20) + off + dy); c.lineTo(W + 20 + dx, at(W + 20) + off + dy);
        c.strokeStyle = col; c.lineWidth = lw; c.stroke();
      }
    }
    for (const x of [26, W - 26]) {
      const y = at(x);
      c.fillStyle = "rgba(15,15,20,.35)"; c.fillRect(x + 2, y + 2, 14, 6);
      c.fillStyle = "#6d6f74"; c.fillRect(x - 7, y - 3, 14, 6);
      c.fillStyle = "#a9abb0"; c.fillRect(x - 7, y - 3, 14, 2);
    }
  }
  base(c, f, m0, m1, Y) { paintBase(c, f, m0, m1, Y, this.seed + 44); }
  armybase(c, f, m0, m1, Y) { paintArmyBase(c, f, m0, m1, Y, "150,146,132"); }
}
MountainsGround.FEATURES = ["road", "tunnel", "cable", "peak", "lake", "dam", "base", "armybase"];

/** A pine from above: a dark star of branches, its shadow to the bottom right. */
function pine(c, x, y, r) {
  c.beginPath(); c.arc(x + r * 0.6, y + r * 0.7, r, 0, TAU); c.fillStyle = "rgba(15,20,12,.35)"; c.fill();
  c.beginPath();
  for (let k = 0; k < 10; k++) { const a = (k / 10) * TAU, rr = k % 2 ? r * 0.55 : r; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  c.closePath(); c.fillStyle = "#2f4630"; c.fill();
  c.beginPath(); c.arc(x - r * 0.25, y - r * 0.25, r * 0.35, 0, TAU); c.fillStyle = "rgba(150,175,130,.35)"; c.fill();
}
