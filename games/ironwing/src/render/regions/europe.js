// Europe's ground from above: a patchwork of fields (crops in several colours with furrows in their own
// direction, pastures, ploughed earth) with hedgerows along their edges, lone trees and farmsteads, plus the
// map's features: roads (with bridges over rivers), rivers across or along the map, a railway, villages with
// red roofs and a church, woods, a coast with a beach, and bases. The colours stay muted and mid-dark, so
// enemy bullets always stand out (pillar 2). See regions/index.js for the interface.
import { W } from "../../config.js";
import { hashUnit } from "../../rng.js";
import { noise1, taper, paintBase, paintArmyBase } from "./common.js";

const ROW = 104;   // the patchwork's rows of fields, in map units
const TAU = Math.PI * 2;
// Field kinds: [fill, furrow colour (null: none), furrow spacing]
const CROPS = [
  ["#b3a565", "rgba(110,92,40,.30)", 4.5],   // ripe wheat
  ["#a2a35b", "rgba(84,86,30,.26)", 4],      // barley
  ["#7e9550", "rgba(48,68,28,.26)", 5],      // young crop
  ["#6c8747", null, 0],                      // pasture
  ["#5d7a40", null, 0],                      // meadow
  ["#86694c", "rgba(56,38,24,.36)", 3.5],    // ploughed earth
  ["#978759", "rgba(76,62,34,.30)", 3],      // stubble
  ["#76904c", "rgba(46,64,26,.22)", 6],      // rows of beets
];
const ROOFS = ["#a3563f", "#8f4b37", "#9a6447", "#7f5948", "#ab6549"];
/** The order features are painted in, bottom to top. */
const ORDER = ["river", "coast", "wood", "rail", "road", "village", "base", "armybase"];

export class EuropeGround {
  constructor(seed, features) {
    this.seed = seed;
    this.features = features;
    this.byType = {};
    for (const t of ORDER) this.byType[t] = features.filter((f) => f.type === t);
    this.rows = new Map(); // row index → its columns, computed once
  }

  paint(c, m0, m1) {
    const Y = (m) => m1 - m;
    this.fields(c, m0, m1, Y);
    this.scatter(c, m0, m1, Y);
    for (const t of ORDER) for (const f of this.byType[t]) if (m1 > f.from - 60 && m0 < f.to + 60) this[t](c, f, m0, m1, Y);
  }

  // ---- The patchwork -------------------------------------------------------------------------------------
  /** Row i's lower edge at x: a straight line, tilted a little per row. */
  edgeM(i, x) { return i * ROW + (hashUnit(this.seed, 1, i) - 0.5) * 0.22 * (x - W / 2); }
  /** Row i's fields: [{ x (left edge at the row's bottom), lean (x per unit of m) }], left to right. */
  row(i) {
    let cols = this.rows.get(i);
    if (cols) return cols;
    cols = [];
    let x = -30 - hashUnit(this.seed, 2, i) * 50, j = 0;
    while (x < W + 30) {
      cols.push({ x, lean: (hashUnit(this.seed, 3, i, j) - 0.5) * 0.5 });
      x += 64 + hashUnit(this.seed, 4, i, j) * 110;
      j++;
    }
    cols.push({ x, lean: (hashUnit(this.seed, 3, i, j) - 0.5) * 0.5 });
    if (this.rows.size > 64) this.rows.clear();
    this.rows.set(i, cols);
    return cols;
  }
  /** The four corners of field j in row i: bottom left, bottom right, top right, top left (x, m). */
  corners(i, j) {
    const cols = this.row(i), L = cols[j], R = cols[j + 1];
    const lt = L.x + ROW * L.lean, rt = R.x + ROW * R.lean;
    return [L.x, this.edgeM(i, L.x), R.x, this.edgeM(i, R.x), rt, this.edgeM(i + 1, rt), lt, this.edgeM(i + 1, lt)];
  }
  fields(c, m0, m1, Y) {
    const seed = this.seed, i0 = Math.floor((m0 - 40) / ROW) - 1, i1 = Math.floor((m1 + 40) / ROW) + 1;
    c.fillStyle = "#66803f"; c.fillRect(-2, -2, W + 4, m1 - m0 + 4);
    const poly = (p, grow = 0) => {
      c.beginPath();
      c.moveTo(p[0] - grow, Y(p[1]) + grow); c.lineTo(p[2] + grow, Y(p[3]) + grow); c.lineTo(p[4] + grow, Y(p[5]) - grow); c.lineTo(p[6] - grow, Y(p[7]) - grow);
      c.closePath();
    };
    for (let i = i0; i <= i1; i++) {
      const n = this.row(i).length - 1;
      for (let j = 0; j < n; j++) {
        const p = this.corners(i, j), h = hashUnit(seed, 5, i, j);
        const [fill, furrow, gap] = CROPS[Math.floor(h * CROPS.length)];
        poly(p, 0.6); c.fillStyle = fill; c.fill();
        // A soft light/dark wash so no two fields of a kind look the same.
        const wash = hashUnit(seed, 6, i, j);
        c.fillStyle = wash < 0.5 ? `rgba(255,250,220,${(0.5 - wash) * 0.14})` : `rgba(20,30,10,${(wash - 0.5) * 0.16})`;
        c.fill();
        if (!furrow) continue;
        // Furrows: along the row, along the field's side, or slanting.
        const k = hashUnit(seed, 7, i, j);
        const ang = k < 0.4 ? Math.atan((hashUnit(seed, 1, i) - 0.5) * 0.22) : k < 0.8 ? Math.PI / 2 + Math.atan(this.row(i)[j].lean) : (k < 0.9 ? 0.6 : -0.6);
        const cx = (p[0] + p[2] + p[4] + p[6]) / 4, cy = Y((p[1] + p[3] + p[5] + p[7]) / 4), R = 130;
        const dx = Math.cos(ang), dy = -Math.sin(ang);
        c.save(); poly(p); c.clip();
        c.beginPath();
        for (let t = -R; t <= R; t += gap) { c.moveTo(cx - dy * t - dx * R, cy + dx * t - dy * R); c.lineTo(cx - dy * t + dx * R, cy + dx * t + dy * R); }
        c.strokeStyle = furrow; c.lineWidth = 0.9; c.stroke();
        c.restore();
      }
    }
    // Hedgerows along most field edges, the rest a pale track.
    for (let i = i0; i <= i1; i++) {
      const n = this.row(i).length - 1;
      for (let j = 0; j < n; j++) {
        const p = this.corners(i, j);
        if (hashUnit(seed, 8, i, j) < 0.7) this.hedge(c, p[0], p[1], p[6], p[7], Y, i * 31 + j);
        else this.track(c, p[0], p[1], p[6], p[7], Y);
        if (hashUnit(seed, 9, i, j) < 0.6) this.hedge(c, p[0], p[1], p[2], p[3], Y, i * 31 + j + 7000);
        else this.track(c, p[0], p[1], p[2], p[3], Y);
      }
    }
  }
  track(c, x0, a, x1, b, Y) {
    c.beginPath(); c.moveTo(x0, Y(a)); c.lineTo(x1, Y(b));
    c.strokeStyle = "rgba(205,195,160,.32)"; c.lineWidth = 1.2; c.stroke();
  }
  hedge(c, x0, a, x1, b, Y, salt) {
    const seed = this.seed;
    c.beginPath(); c.moveTo(x0 + 1.2, Y(a) + 1.6); c.lineTo(x1 + 1.2, Y(b) + 1.6);
    c.strokeStyle = "rgba(25,35,15,.35)"; c.lineWidth = 3.6; c.lineCap = "round"; c.stroke();
    c.beginPath(); c.moveTo(x0, Y(a)); c.lineTo(x1, Y(b));
    c.strokeStyle = "#3c532e"; c.lineWidth = 2.8; c.stroke();
    c.lineCap = "butt";
    const len = Math.hypot(x1 - x0, b - a), n = Math.floor(len / 5);
    c.fillStyle = "#4d6a3a";
    c.beginPath();
    for (let k = 0; k < n; k++) {
      const t = (k + 0.5) / n, x = x0 + (x1 - x0) * t, y = Y(a + (b - a) * t), r = 1.3 + hashUnit(seed, 10, salt, k) * 1.2;
      c.moveTo(x - 0.6 + r, y - 0.7); c.arc(x - 0.6, y - 0.7, r, 0, TAU);
    }
    c.fill();
    // Now and then a tree in the hedge.
    for (let k = 0; k < n; k += 3) {
      if (hashUnit(seed, 11, salt, k) > 0.14) continue;
      const t = (k + 0.5) / n;
      tree(c, x0 + (x1 - x0) * t, Y(a + (b - a) * t), 3.6 + hashUnit(seed, 12, salt, k) * 2.6, hashUnit(seed, 13, salt, k));
    }
  }

  // ---- Lone trees and farmsteads ---------------------------------------------------------------------------
  scatter(c, m0, m1, Y) {
    const seed = this.seed, step = 40;
    for (let m = Math.floor(m0 / step) * step - step; m < m1 + step; m += step) {
      for (let x = 0; x < W; x += step) {
        const h = hashUnit(seed, 20, x, m);
        if (h > 0.12) continue;
        const px = x + hashUnit(seed, 21, x, m) * step, pm = m + hashUnit(seed, 22, x, m) * step;
        if (this.covered(px, pm, 14)) continue;
        if (h < 0.095) tree(c, px, Y(pm), 3.5 + hashUnit(seed, 23, x, m) * 3, hashUnit(seed, 24, x, m));
        else farmstead(c, px, Y(pm), hashUnit(seed, 25, x, m));
      }
    }
  }
  /** Is (x, m) on a feature (with `pad` units around roads and the railway)? */
  covered(x, m, pad = 0) {
    for (const f of this.features) {
      if (m < f.from - 10 || m > f.to + 10) continue;
      switch (f.type) {
        case "road": if (Math.abs(x - this.roadX(f, m)) < 14 + pad) return true; break;
        case "rail": if (Math.abs(x - this.railX(f, m)) < 9 + pad) return true; break;
        case "river":
          if (f.x == null) { if (Math.abs(m - this.crossM(f, x)) < (f.to - f.from) * 0.28 + 12) return true; }
          else if (x > f.x - 30 && x < f.x + f.w + 30) return true;
          break;
        case "coast": { const s = this.shore(f, m); if (f.side === "left" ? x < s + 14 : x > s - 14) return true; break; }
        default: if (x > f.x - 6 && x < f.x + f.w + 6) return true;
      }
    }
    return false;
  }
  /** Is (x, m) near a road, the railway or a river across (woods and villages leave room for them)? */
  nearLine(x, m, gap) {
    for (const f of this.byType.road) if (m > f.from - 8 && m < f.to + 8 && Math.abs(x - this.roadX(f, m)) < gap) return true;
    for (const f of this.byType.rail) if (m > f.from - 8 && m < f.to + 8 && Math.abs(x - this.railX(f, m)) < gap - 3) return true;
    for (const f of this.byType.river) if (f.x == null && m > f.from - 20 && m < f.to + 20 && Math.abs(m - this.crossM(f, x)) < (f.to - f.from) * 0.28 + gap - 6) return true;
    return false;
  }

  // ---- Features ------------------------------------------------------------------------------------------
  roadX(f, m) { return f.x + noise1(this.seed + 7, m, 260) * 26; }
  railX(f, m) { return f.x + noise1(this.seed + 9, m, 420) * 30; }
  /** A river across the map: the middle of its band at x. */
  crossM(f, x) { return (f.from + f.to) / 2 + noise1(this.seed + 21, x, 90) * 34; }
  /** A coast: where the sea ends at m (x of the shoreline). */
  shore(f, m) {
    const t = taper(m, f.from, f.to, 260), e = t * t * (3 - 2 * t);
    const reach = e * (f.w + noise1(this.seed + 31, m, 150) * 22 + noise1(this.seed + 32, m, 40) * 5);
    return f.side === "left" ? reach - 4 : W + 4 - reach;
  }
  /** Rivers across the map that a line at x(m) over [a, b] crosses: [{ mid, half, x }]. */
  bridges(xOf, a, b, pad) {
    const out = [];
    for (const r of this.byType.river) {
      if (r.x != null) continue;
      const mid = this.crossM(r, xOf((r.from + r.to) / 2)), half = (r.to - r.from) * 0.3 + pad;
      if (mid + half < a || mid - half > b) continue;
      out.push({ mid, half, x: xOf(mid) });
    }
    return out;
  }

  road(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const edge = (w) => {
      c.beginPath();
      for (let m = a; m <= b; m += 4) c.lineTo(this.roadX(f, m) - w, Y(m));
      for (let m = b; m >= a; m -= 4) c.lineTo(this.roadX(f, m) + w, Y(m));
      c.closePath();
    };
    // Bridges first (the deck and its shadow on the water), then the road over them, then the parapets.
    const br = this.bridges((m) => this.roadX(f, m), a, b, 10);
    for (const { mid, half, x } of br) {
      c.fillStyle = "rgba(10,25,30,.4)"; c.fillRect(x - 10, Y(mid + half) + 5, 26, half * 2);
      c.fillStyle = "#8d8a82"; c.fillRect(x - 13, Y(mid + half), 26, half * 2);
    }
    edge(13); c.fillStyle = "rgba(160,150,110,.45)"; c.fill();
    edge(9.5); c.fillStyle = "#56585a"; c.fill();
    c.beginPath();
    for (let m = Math.ceil(a / 24) * 24; m < b; m += 24) { c.moveTo(this.roadX(f, m), Y(m)); c.lineTo(this.roadX(f, m + 11), Y(m + 11)); }
    c.strokeStyle = "rgba(232,232,222,.75)"; c.lineWidth = 1.1; c.stroke();
    for (const s of [-1, 1]) {
      c.beginPath();
      for (let m = a; m <= b; m += 4) c.lineTo(this.roadX(f, m) + s * 8.5, Y(m));
      c.strokeStyle = "rgba(255,255,255,.22)"; c.lineWidth = 0.7; c.stroke();
    }
    for (const { mid, half, x } of br) {
      for (const s of [-1, 1]) {
        c.fillStyle = "rgba(0,0,0,.35)"; c.fillRect(x + s * 11.5, Y(mid + half) + 1.5, 2.4, half * 2);
        c.fillStyle = "#d9d5c8"; c.fillRect(x + s * 11.5 - 1.2, Y(mid + half), 2.4, half * 2);
      }
    }
  }
  rail(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const line = (dx) => { c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(this.railX(f, m) + dx, Y(m)); };
    // Girder bridges over rivers that cross.
    for (const { mid, half, x } of this.bridges((m) => this.railX(f, m), a, b, 8)) {
      const y0 = Y(mid + half), hh = half * 2;
      c.fillStyle = "rgba(10,25,30,.4)"; c.fillRect(x - 6, y0 + 5, 18, hh);
      c.strokeStyle = "#4b4e54"; c.lineWidth = 1.6;
      c.beginPath();
      for (const s of [-1, 1]) { c.moveTo(x + s * 7, y0); c.lineTo(x + s * 7, y0 + hh); }
      for (let y = y0; y < y0 + hh - 6; y += 8) { c.moveTo(x - 7, y); c.lineTo(x + 7, y + 8); c.moveTo(x + 7, y); c.lineTo(x - 7, y + 8); }
      c.stroke();
    }
    line(0); c.strokeStyle = "rgba(40,35,25,.3)"; c.lineWidth = 12; c.stroke();
    line(0); c.strokeStyle = "#8b8475"; c.lineWidth = 9; c.stroke();
    c.beginPath();
    for (let m = Math.ceil(a / 3.5) * 3.5; m < b; m += 3.5) { const x = this.railX(f, m); c.moveTo(x - 5, Y(m)); c.lineTo(x + 5, Y(m)); }
    c.strokeStyle = "#5b4b3c"; c.lineWidth = 1.3; c.stroke();
    for (const s of [-1, 1]) {
      line(s * 2.7 + 0.4); c.strokeStyle = "rgba(30,30,30,.5)"; c.lineWidth = 1; c.stroke();
      line(s * 2.7); c.strokeStyle = "#c7ccd1"; c.lineWidth = 0.8; c.stroke();
    }
  }
  river(c, f, m0, m1, Y) {
    const seed = this.seed + 21;
    if (f.x == null) {
      // Across the map, with reedy banks.
      const mid = (f.from + f.to) / 2, half = (f.to - f.from) * 0.28;
      const band = (w) => {
        c.beginPath();
        for (let x = -8; x <= W + 8; x += 6) c.lineTo(x, Y(this.crossM(f, x) + half + w + noise1(seed + 1, x, 50) * 6));
        for (let x = W + 8; x >= -8; x -= 6) c.lineTo(x, Y(this.crossM(f, x) - half - w - noise1(seed + 2, x, 50) * 6));
        c.closePath();
      };
      band(10); c.fillStyle = "#4c6a36"; c.fill();
      band(4); c.fillStyle = "#6f7650"; c.fill();
      band(0);
      const g = c.createLinearGradient(0, Y(mid + half), 0, Y(mid - half));
      g.addColorStop(0, "#3c6f78"); g.addColorStop(0.5, "#30606c"); g.addColorStop(1, "#2a5361");
      c.fillStyle = g; c.fill();
      c.strokeStyle = "rgba(220,240,235,.22)"; c.lineWidth = 0.9;
      for (let i = 0; i < 14; i++) {
        const x = hashUnit(seed, 3, i) * W, m = this.crossM(f, x) + (hashUnit(seed, 4, i) - 0.5) * half * 1.3;
        c.beginPath(); c.moveTo(x - 8, Y(m)); c.quadraticCurveTo(x, Y(m) - 2, x + 8, Y(m)); c.stroke();
      }
      return;
    }
    // Along the map: a winding river between green banks.
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const cx = (m) => f.x + f.w / 2 + noise1(seed, m, 220) * 30;
    const hw = (m) => (f.w / 2) * (0.7 + 0.3 * noise1(seed + 5, m, 90)) * Math.min(1, taper(m, f.from, f.to, 120) * 2);
    const band = (extra) => { c.beginPath(); for (let m = a; m <= b; m += 4) c.lineTo(cx(m) - hw(m) - extra, Y(m)); for (let m = b; m >= a; m -= 4) c.lineTo(cx(m) + hw(m) + extra, Y(m)); c.closePath(); };
    band(9); c.fillStyle = "#4c6a36"; c.fill();
    band(3); c.fillStyle = "#6f7650"; c.fill();
    band(0); c.fillStyle = "#30606c"; c.fill();
    c.strokeStyle = "rgba(220,240,235,.2)"; c.lineWidth = 0.8;
    for (let m = Math.ceil(a / 30) * 30; m < b; m += 30) {
      const x = cx(m) + (hashUnit(seed, 7, m) - 0.5) * hw(m);
      c.beginPath(); c.moveTo(x, Y(m) - 5); c.quadraticCurveTo(x + 1.5, Y(m), x, Y(m) + 5); c.stroke();
    }
  }
  coast(c, f, m0, m1, Y) {
    const a = Math.max(f.from, m0 - 4), b = Math.min(f.to, m1 + 4);
    if (b <= a) return;
    const left = f.side === "left", out = left ? -12 : W + 12, dir = left ? 1 : -1; // dir: from the sea towards land
    const band = (d) => {
      c.beginPath();
      for (let m = a; m <= b; m += 4) c.lineTo(this.shore(f, m) + dir * d, Y(m));
      c.lineTo(out, Y(b)); c.lineTo(out, Y(a)); c.closePath();
    };
    band(13); c.fillStyle = "#a89f78"; c.fill();                  // dune grass edge
    band(10); c.fillStyle = "#cdbf96"; c.fill();                  // the beach
    band(3); c.fillStyle = "#b1a582"; c.fill();                   // wet sand
    band(0);
    const g = c.createLinearGradient(left ? f.w : W - f.w, 0, out, 0);
    g.addColorStop(0, "#4a8486"); g.addColorStop(0.35, "#356a74"); g.addColorStop(1, "#264f5e");
    c.fillStyle = g; c.fill();
    // Waves in broken lines along the shore.
    c.strokeStyle = "rgba(235,245,240,.38)"; c.lineWidth = 1;
    for (const d of [-3, -8, -15]) {
      c.beginPath();
      let on = false;
      for (let m = a; m <= b; m += 4) {
        const s = this.shore(f, m) + dir * d, show = hashUnit(this.seed, 33, d, Math.floor(m / 16)) < 0.6 && taper(m, f.from, f.to, 260) > 0.25;
        if (show) { if (on) c.lineTo(s, Y(m)); else c.moveTo(s, Y(m)); }
        on = show;
      }
      c.stroke();
    }
  }
  wood(c, f, m0, m1, Y) {
    const seed = this.seed + 41;
    const a = Math.max(f.from, m0 - 12), b = Math.min(f.to, m1 + 12);
    if (b <= a) return;
    const cx = (m) => f.x + f.w / 2 + noise1(seed, m, 160) * f.w * 0.12;
    const hw = (m) => (f.w / 2) * (0.72 + 0.28 * noise1(seed + 1, m, 70)) * Math.sqrt(taper(m, f.from, f.to, 90));
    // The shade under the trees, then the crowns from the back (top) to the front.
    c.beginPath();
    for (let m = a; m <= b; m += 4) c.lineTo(cx(m) - hw(m), Y(m));
    for (let m = b; m >= a; m -= 4) c.lineTo(cx(m) + hw(m), Y(m));
    c.closePath(); c.fillStyle = "#33482a"; c.fill();
    const step = 9;
    for (let m = Math.floor(b / step) * step; m >= Math.floor(a / step) * step - step; m -= step) {
      for (let x = Math.floor((f.x - 10) / step) * step; x < f.x + f.w + 10; x += step) {
        const px = x + hashUnit(seed, 2, x, m) * step, pm = m + hashUnit(seed, 3, x, m) * step;
        if (pm < f.from || pm > f.to || Math.abs(px - cx(pm)) > hw(pm) - 2) continue;
        if (this.nearLine(px, pm, 16)) continue;
        tree(c, px, Y(pm), 4.2 + hashUnit(seed, 4, x, m) * 3.4, hashUnit(seed, 5, x, m));
      }
    }
  }
  village(c, f, m0, m1, Y) {
    const seed = this.seed + 51;
    if (f.to + 30 < m0 || f.from - 30 > m1) return;
    const mid = f.x + f.w / 2, sx = (m) => mid + noise1(seed, m, 120) * 12;
    // The village green under it all.
    c.beginPath();
    for (let m = f.from; m <= f.to; m += 8) c.lineTo(mid - (f.w / 2) * Math.sqrt(taper(m, f.from, f.to, 60)), Y(m));
    for (let m = f.to; m >= f.from; m -= 8) c.lineTo(mid + (f.w / 2) * Math.sqrt(taper(m, f.from, f.to, 60)), Y(m));
    c.closePath(); c.fillStyle = "rgba(118,132,84,.55)"; c.fill();
    // Streets: one along the map, a few across.
    const cross = [];
    for (let m = f.from + 30 + hashUnit(seed, 1, f.from) * 20; m < f.to - 30; m += 45 + hashUnit(seed, 2, m) * 30) {
      cross.push({ m, l: 20 + hashUnit(seed, 3, m) * (f.w / 2 - 20), r: 20 + hashUnit(seed, 4, m) * (f.w / 2 - 20) });
    }
    c.lineCap = "round";
    const streets = (w, col) => {
      c.beginPath();
      for (let m = f.from + 10; m <= f.to - 10; m += 6) c.lineTo(sx(m), Y(m));
      for (const s of cross) { c.moveTo(sx(s.m) - s.l, Y(s.m)); c.lineTo(sx(s.m) + s.r, Y(s.m)); }
      c.strokeStyle = col; c.lineWidth = w; c.stroke();
    };
    streets(5.6, "rgba(60,55,45,.3)");
    streets(4, "#b3ad9d");
    c.lineCap = "butt";
    // Houses along the streets, gable roofs lit from the top left.
    const house = (x, m, along, k) => {
      if (this.nearLine(x, m, 18)) return;
      const w = 8 + hashUnit(seed, 5, k) * 5, d = 7 + hashUnit(seed, 6, k) * 4, roof = ROOFS[Math.floor(hashUnit(seed, 7, k) * ROOFS.length)];
      const y = Y(m), bw = along ? d : w, bh = along ? w : d;
      if (hashUnit(seed, 8, k) < 0.5) { c.fillStyle = "#6f8c4c"; c.fillRect(x - bw / 2 - 3, y - bh / 2 - 3, bw + 6, bh + 6); } // a garden
      c.fillStyle = "rgba(20,15,10,.45)"; c.fillRect(x - bw / 2 + 2, y - bh / 2 + 2.5, bw, bh);
      c.fillStyle = roof; c.fillRect(x - bw / 2, y - bh / 2, bw, bh);
      c.fillStyle = "rgba(0,0,0,.22)";
      if (along) c.fillRect(x, y - bh / 2, bw / 2, bh); else c.fillRect(x - bw / 2, y, bw, bh / 2);
      c.fillStyle = "rgba(255,230,200,.16)";
      if (along) c.fillRect(x - bw / 2, y - bh / 2, bw / 2, bh); else c.fillRect(x - bw / 2, y - bh / 2, bw, bh / 2);
    };
    let k = Math.floor(f.from);
    for (let m = f.from + 14; m < f.to - 14; m += 12 + hashUnit(seed, 9, m) * 5) {
      for (const s of [-1, 1]) if (hashUnit(seed, 10, m, s) < 0.85) house(sx(m) + s * (9 + hashUnit(seed, 11, m, s) * 3), m, true, k++);
    }
    for (const s of cross) {
      for (const side of [-1, 1]) {
        const len = side < 0 ? s.l : s.r;
        for (let d = 16; d < len; d += 11 + hashUnit(seed, 12, s.m, d) * 4) {
          for (const up of [-1, 1]) if (hashUnit(seed, 13, s.m, d, up * side) < 0.75) house(sx(s.m) + side * d, s.m + up * (8 + hashUnit(seed, 14, d) * 2), false, k++);
        }
      }
    }
    // The church: a long slate roof with a tower.
    const cm = cross.length ? cross[0].m + 22 : (f.from + f.to) / 2, cxx = sx(cm) + (hashUnit(seed, 15, f.from) < 0.5 ? -16 : 16);
    if (!this.nearLine(cxx, cm, 20)) {
      const y = Y(cm);
      c.fillStyle = "rgba(20,15,10,.45)"; c.fillRect(cxx - 5 + 2.5, y - 14 + 3, 10, 28);
      c.fillStyle = "#6a6e76"; c.fillRect(cxx - 5, y - 14, 10, 24);
      c.fillStyle = "rgba(0,0,0,.25)"; c.fillRect(cxx, y - 14, 5, 24);
      c.fillStyle = "rgba(20,15,10,.5)"; c.fillRect(cxx - 4 + 3, y + 8 + 3, 8, 8);
      c.fillStyle = "#8d877c"; c.fillRect(cxx - 4, y + 8, 8, 8);
      c.fillStyle = "#5c5750"; c.beginPath(); c.moveTo(cxx - 4, y + 8); c.lineTo(cxx, y + 12); c.lineTo(cxx - 4, y + 16); c.closePath(); c.fill();
    }
  }
  base(c, f, m0, m1, Y) { paintBase(c, f, m0, m1, Y, this.seed + 44); }
  armybase(c, f, m0, m1, Y) { paintArmyBase(c, f, m0, m1, Y); }
}
EuropeGround.FEATURES = ["road", "river", "rail", "village", "wood", "coast", "base", "armybase"];

// ---- Small things on the ground -------------------------------------------------------------------------------
/** A tree from above: its shadow to the bottom right, a crown, a lit side to the top left. v in [0, 1): its kind. */
function tree(c, x, y, r, v) {
  c.beginPath(); c.arc(x + r * 0.45, y + r * 0.55, r, 0, TAU); c.fillStyle = "rgba(15,25,10,.42)"; c.fill();
  c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = v < 0.33 ? "#3f5a31" : v < 0.66 ? "#4a6537" : "#556b39"; c.fill();
  c.beginPath(); c.arc(x - r * 0.3, y - r * 0.32, r * 0.55, 0, TAU); c.fillStyle = "rgba(170,190,120,.28)"; c.fill();
}
/** A farmhouse with a red roof and a barn with a grey one, around a yard. */
function farmstead(c, x, y, v) {
  c.fillStyle = "rgba(170,160,125,.5)"; c.fillRect(x - 12, y - 9, 24, 20);
  const roofs = [[x - 10, y - 7, 10, 7, ROOFS[Math.floor(v * ROOFS.length)]], [x + 1, y - 6, 9, 15, v < 0.5 ? "#6d6a64" : "#7a6350"]];
  for (const [rx, ry, w, h, col] of roofs) {
    c.fillStyle = "rgba(20,15,10,.45)"; c.fillRect(rx + 2, ry + 2.5, w, h);
    c.fillStyle = col; c.fillRect(rx, ry, w, h);
    c.fillStyle = "rgba(0,0,0,.2)"; c.fillRect(rx + w / 2, ry, w / 2, h);
  }
}
