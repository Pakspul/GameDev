// The army base's ground in the units' style (docs/IRONWING.md, "The ground in the units' style"): textures and
// stamps rendered in Blender (blender/ironwing/ground.py, basedecor.py) instead of flat fills. Gravel inside a
// wall of HESCO baskets with watchtowers, a concrete apron, an asphalt runway and taxiway with their markings
// and lights, sand drifting over the edges; an earth wall round the fuel tanks; and life on the apron that is
// only decoration (barracks, tents, lorries, containers, a control tower): painted into the ground's strips
// once, so it costs nothing per frame and can't be shot. The enemies standing on the base are drawn by the
// renderer as before; everything here is placed from baseLayout() and kept clear of them.
//
// Used by paintArmyBase (common.js) while the Blender switch is on and the textures have loaded; otherwise the
// base is the code drawing.
import { hashUnit } from "../../rng.js";
import { baseLayout } from "../../levels/bases.js";
import { groundArt } from "../sprites.js";

const TAU = Math.PI * 2;

/** Tile size in field units of each texture (ground.py's SIZES). */
const TEXTURES = { concrete: 128, asphalt: 64, gravel: 64 };
/** Each stamp (basedecor.py's STAMPS): its picture's width and height, the offset of the prop's middle from the
 *  picture's middle (Blender's: x right, y up), and the prop's own footprint, w × h, for keeping things apart. */
export const STAMPS = {
  hescoH: [14, 8, -1.0, 1.8, 12.8, 3.2], hescoV: [8, 16, -1.8, 1.0, 3.2, 12.8],
  tower: [22, 22, -5.0, 5.0, 8, 8], gatehouse: [16, 14, -2.0, 1.6, 9, 8], berm: [64, 64, -2.0, 2.0, 56, 56],
  truck: [12, 22, -2.0, 1.2, 6, 16], bowser: [12, 22, -2.0, 1.2, 6, 16], jeep: [8, 12, -1.2, 0.8, 4, 9],
  contR: [18, 10, -2.4, 2.0, 12, 5], contS: [18, 10, -2.4, 2.0, 12, 5], tent: [18, 20, -1.8, 1.4, 10, 16],
  barracks: [36, 16, -2.4, 2.4, 31, 12], ctower: [30, 30, -6.5, 6.5, 14, 12], windsock: [16, 14, -4.0, 3.5, 2, 2],
  crates: [12, 12, -1.4, 1.4, 7, 7], net: [26, 30, -2.5, 2.5, 19, 23],
};
/** Stamps that may stand on the concrete lanes and pads (the rest keep to the gravel and the apron). */
const onApron = { ctower: true, jeep: true, windsock: true, tower: true };
/** How far decoration keeps from each thing on the base (field units from its middle). */
export const CLEAR = { turret: 17, fueltank: 11, heli: 20, parked: 15, radar: 22, sam: 18, sam2: 19, hangar: 25, jet: 16 };

/** Is the base's art here? (The textures; a stamp that didn't load is just left out.) */
export const baseArt = () => !!(groundArt("concrete") && groundArt("asphalt") && groundArt("gravel"));

// ---- Textures and stamps -----------------------------------------------------------------------------------
const patterns = new Map();
/** A texture as a fill, lined up with the map (so it joins across strips): Y is the strip's map-to-y function. */
export function tex(c, name, Y) {
  const im = groundArt(name);
  let p = patterns.get(im);
  if (!p) { p = c.createPattern(im, "repeat"); patterns.set(im, p); }
  const T = TEXTURES[name], k = T / im.width, top = Y(0);
  p.setTransform(new DOMMatrix([k, 0, 0, k, 0, ((top % T) + T) % T]));
  return p;
}
/** Draw stamp s = { name, x, m } (the prop's middle) if it reaches into the strip [m0, m1). */
export function stamp(c, s, m0, m1, Y) {
  const S = STAMPS[s.name], im = groundArt(s.name);
  if (!im || s.m - S[1] > m1 || s.m + S[1] < m0) return;
  c.drawImage(im, s.x - S[2] - S[0] / 2, Y(s.m) + S[3] - S[1] / 2, S[0], S[1]);
}

// ---- Where everything goes, once per base ----------------------------------------------------------------
const plans = new WeakMap();
/** The base's ground and every stamp on it, worked out once per base:
 *  concrete: rects [x0, m0, x1, m1] (the apron along the runway, a lane to each hangar, the radar's pad),
 *  roads: asphalt rects (in from the gate, then across), stamps: { name, x, m }, far ones first (so nearer ones
 *  are drawn over their shadows). Everything off the concrete and the roads is gravel: the barracks, the motor
 *  pool and the stores stand there, as on a real air base. */
export const basePlan = (f) => plan(f, baseLayout(f));
function plan(f, lay) {
  let P = plans.get(f);
  if (P) return P;
  const L = f.to - f.from, x0 = f.x, x1 = f.x + f.w, left = f.side === "left", dir = left ? 1 : -1;
  const A = lay.apron, R = lay.runway, T = lay.taxi, mid = (A.x0 + A.x1) / 2, gate = lay.gate;
  const near = left ? A.x0 : A.x1, far = left ? A.x1 : A.x0, ax = (k) => near + dir * k, m = (v) => f.from + v;
  const span = (a, b) => [Math.min(a, b), Math.max(a, b)];
  const rect = (xa, xb, ma, mb) => { const [p, q] = span(xa, xb), [r, s] = span(ma, mb); return [p, r, q, s]; };
  // The apron: a band of concrete along the runway's side, as wide as what parks there needs.
  const band = Math.min(64, Math.abs(far - near) * 0.45);
  const a0 = f.from + 36, a1 = f.to - 12;
  const concrete = [rect(near, ax(band), a0, a1)];
  for (const p of lay.parts) {
    if (p.type === "hangar") concrete.push(rect(ax(band - 2), p.x + dir * 20, p.m - 24, p.m + 24));     // a lane to its doors
    if (p.type === "radar") concrete.push(rect(p.x - 19, p.x + 19, p.m - 19, p.m + 19));
  }
  // Roads: in from the gate, then across the base to the apron.
  const cross = m(Math.max(110, L * 0.3));
  const roads = [rect(gate - 7, gate + 7, f.from, cross + 6), rect(ax(band - 2), far - dir * 40, cross - 6, cross + 6)];
  const out = [], taken = [];
  const rectOf = (name, x, mm, pad = 0) => { const S = STAMPS[name]; return [x - S[4] / 2 - pad, mm - S[5] / 2 - pad, x + S[4] / 2 + pad, mm + S[5] / 2 + pad]; };
  const hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  const near2 = (r, x, mm, d) => { const dx = Math.max(r[0] - x, 0, x - r[2]), dm = Math.max(r[1] - mm, 0, mm - r[3]); return dx * dx + dm * dm < d * d; };
  const runway = [R.x0 - 3, R.m0 - 20, R.x1 + 3, R.m1 + 20], taxi = [T.x0 - 3, T.m0 - 3, T.x1 + 3, T.m1 + 3];
  const inside = [x0 + 7, f.from + 8, x1 - 7, f.to - 8];
  /** Put a stamp there if it fits: inside the wall, off the runway, taxiway and road, clear of what stands on the
   *  base and of the stamps already placed. `free` skips the checks (the wall, the berm round the tanks). */
  const put = (name, x, mm, free = false) => {
    const r = rectOf(name, x, mm);
    if (!free) {
      if (r[0] < inside[0] || r[2] > inside[2] || r[1] < inside[1] || r[3] > inside[3]) return false;
      if (hit(r, runway) || hit(r, taxi) || roads.some((q) => hit(r, [q[0] - 2, q[1] - 2, q[2] + 2, q[3] + 2]))) return false;
      if (!onApron[name] && concrete.slice(1).some((q) => hit(r, q))) return false;
      if (lay.parts.some((p) => near2(r, p.x, p.m, CLEAR[p.type] || 16))) return false;
      if (taken.some((t) => hit(r, t))) return false;
    }
    out.push({ name, x, m: mm });
    taken.push(rectOf(name, x, mm, 3));
    return true;
  };
  const first = (name, spots) => spots.some(([x, mm]) => put(name, x, mm));

  // The earth wall round the fuel tanks: around their middle.
  const tanks = lay.parts.filter((p) => p.type === "fueltank");
  if (tanks.length) put("berm", tanks.reduce((s, p) => s + p.x, 0) / tanks.length, tanks.reduce((s, p) => s + p.m, 0) / tanks.length, true);
  // The gatehouse beside the gate, the control tower on the apron by the runway, the windsock between them.
  put("gatehouse", gate + 22, m(14), true);
  const ct = [[ax(14), m(L * 0.44)], [ax(14), m(L * 0.82)], [ax(14), m(L * 0.3)], [ax(44), m(L * 0.44)]].find(([x, mm]) => put("ctower", x, mm));
  if (ct) first("jeep", [[ct[0] + dir * 14, ct[1] - 3], [ct[0], ct[1] - 14]]);
  const gap = left ? (R.x1 + A.x0) / 2 : (A.x1 + R.x0) / 2;
  first("windsock", [[gap, m(L * 0.7)], [gap, m(L * 0.3)]]);
  // Along the road in from the gate: barracks on both sides, tents behind them.
  for (const side of [-1, 1]) {
    for (let k = 0; k < 3; k++) put("barracks", gate + side * 28 + side * (k % 2) * 4, m(52 + k * 22));
    for (let k = 0; k < 3; k++) put("tent", gate + side * 18 + side * k * 14, m(124 + hashUnit(f.seed, 31, side, k) * 4));
  }
  // The motor pool by the road across: lorries in a row, one under a net, a jeep; the bowser by the fuel tanks.
  const pool = (x, i) => put(i === 2 && hashUnit(f.seed, 32) < 0.6 ? "net" : "truck", x, cross + 22 + (i === 2 ? 4 : 0));
  for (let i = 0, x = gate - dir * 4; i < 5; i++, x += dir * (i === 3 ? 16 : 10)) pool(x, i);
  first("jeep", [[gate + dir * 56, cross + 18], [gate - dir * 20, cross + 18]]);
  if (tanks.length) { const b = out[0]; first("bowser", [[b.x - dir * 38, b.m - 4], [b.x - dir * 38, b.m + 26], [b.x, b.m + 42]]); }
  // Stores between the radar and the hangars: containers in rows, crates.
  const st = m(L * 0.62);
  for (let r = 0; r < 3; r++) for (let k = 0; k < 2; k++) put(hashUnit(f.seed, 33, r, k) < 0.5 ? "contR" : "contS", mid - dir * 8 + dir * k * 15, st + r * 8);
  first("crates", [[mid + dir * 26, st + 6], [mid - dir * 26, st + 6], [mid, st + 32]]);
  // The far end: barracks and tents where there's room.
  for (let k = 0; k < 2; k++) put("barracks", mid + dir * 6, m(L - 30 - k * 20));
  for (let i = 0; i < 4; i++) put("tent", mid - dir * 30 + dir * i * 15, m(L - 82));
  put("jeep", mid + dir * 34, m(L - 60));
  // Watchtowers: the far corners and halfway along the sides, where they fit.
  for (const [x, mm] of [[x0 + 9, f.to - 9], [x1 - 9, f.to - 9], [x0 + 9, m(L / 2)], [x1 - 9, m(L / 2)]]) {
    const r = rectOf("tower", x, mm);
    if (!hit(r, runway) && !lay.parts.some((p) => near2(r, p.x, p.m, CLEAR[p.type] || 16))) put("tower", x, mm, true);
  }
  // The wall: HESCO baskets along the ends (a gap at the gate) and the sides, overlapping a little at the corners.
  const row = (a, b) => { const n = Math.max(1, Math.ceil((b - a) / 12.8)), step = n > 1 ? (b - a - 12.8) / (n - 1) : 0; return Array.from({ length: n }, (_, i) => a + 6.4 + i * step); };
  for (const x of row(x0 + 1.4, gate - 18)) put("hescoH", x, f.from + 3, true);
  for (const x of row(gate + 18, x1 - 1.4)) put("hescoH", x, f.from + 3, true);
  for (const x of row(x0 + 1.4, x1 - 1.4)) put("hescoH", x, f.to - 3, true);
  for (const mm of row(f.from + 4.6, f.to - 4.6)) { put("hescoV", x0 + 3, mm, true); put("hescoV", x1 - 3, mm, true); }

  out.sort((a, b) => b.m - a.m);
  P = { stamps: out, concrete, roads };
  plans.set(f, P);
  return P;
}

// ---- Painting -----------------------------------------------------------------------------------------------
/** The base with the Blender art. `drift`: "r,g,b" of the region's ground that drifts over its edges. */
export function paintArmyBaseArt(c, f, m0, m1, Y, drift = "200,185,150") {
  const lay = baseLayout(f), L = f.to - f.from, x0 = f.x, x1 = f.x + f.w, seed = f.seed, P = plan(f, lay);
  const R = lay.runway, T = lay.taxi, rc = (R.x0 + R.x1) / 2;
  const fill = (q) => c.fillRect(q[0], Y(q[3]), q[2] - q[0], q[3] - q[1]);
  // A soft shadow round the wall, then the gravel inside it.
  c.fillStyle = "rgba(40,34,24,.22)"; c.fillRect(x0 - 3, Y(f.to) - 3, f.w + 6, L + 6);
  c.fillStyle = tex(c, "gravel", Y); c.fillRect(x0, Y(f.to), f.w, L);
  // Concrete with a dark edge (the apron, the hangars' lanes, the radar's pad); asphalt over it (the roads, the
  // taxiway and the runway).
  c.fillStyle = "rgba(60,52,38,.3)"; for (const q of P.concrete) c.fillRect(q[0] - 1, Y(q[3]) - 1, q[2] - q[0] + 2, q[3] - q[1] + 2);
  c.fillStyle = tex(c, "concrete", Y); for (const q of P.concrete) fill(q);
  c.fillStyle = "rgba(60,52,38,.3)"; for (const q of P.roads) c.fillRect(q[0] - 1, Y(q[3]), q[2] - q[0] + 2, q[3] - q[1]);
  c.fillStyle = tex(c, "asphalt", Y);
  for (const q of P.roads) fill(q);
  c.fillRect(T.x0, Y(T.m1), T.x1 - T.x0, T.m1 - T.m0);
  c.fillRect(R.x0, Y(R.m1), R.x1 - R.x0, R.m1 - R.m0);
  c.strokeStyle = "rgba(40,38,34,.4)"; c.lineWidth = 0.8; c.strokeRect(R.x0, Y(R.m1), R.x1 - R.x0, R.m1 - R.m0);
  // The roads' white centre dashes.
  c.fillStyle = "rgba(230,226,214,.55)";
  for (const q of P.roads) {
    const along = q[3] - q[1] > q[2] - q[0];
    if (along) for (let mm = q[1] + 4; mm < q[3] - 6; mm += 10) c.fillRect((q[0] + q[2]) / 2 - 0.4, Y(mm + 5), 0.8, 5);
    else for (let x = q[0] + 4; x < q[2] - 6; x += 10) c.fillRect(x, Y((q[1] + q[3]) / 2) - 0.4, 5, 0.8);
  }
  // Markings: the taxiway's yellow centre line, the runway's edges, threshold bars and centre dashes, tyre marks.
  c.strokeStyle = "rgba(216,179,60,.85)"; c.lineWidth = 0.9; c.beginPath(); c.moveTo(T.x0, Y((T.m0 + T.m1) / 2)); c.lineTo(T.x1, Y((T.m0 + T.m1) / 2)); c.stroke();
  c.strokeStyle = "rgba(236,234,226,.7)"; c.lineWidth = 0.8;
  c.beginPath(); c.moveTo(R.x0 + 1.5, Y(R.m0)); c.lineTo(R.x0 + 1.5, Y(R.m1)); c.moveTo(R.x1 - 1.5, Y(R.m0)); c.lineTo(R.x1 - 1.5, Y(R.m1)); c.stroke();
  c.fillStyle = "rgba(236,234,226,.8)";
  for (const [end, d] of [[R.m0, 1], [R.m1, -1]]) for (let k = 0; k < 6; k++) c.fillRect(R.x0 + 4 + k * 3.9, Y(end + d * 3) - (d > 0 ? 9 : 0), 2, 9);
  for (let mm = R.m0 + 22; mm < R.m1 - 22; mm += 22) c.fillRect(rc - 0.7, Y(mm + 10), 1.4, 10);
  c.fillStyle = "rgba(20,20,18,.18)";
  for (const [dx, len] of [[-4, 60], [2, 60], [-2, 34], [4, 26]]) c.fillRect(rc + dx, Y(R.m1 - 14), 1.6, len);
  // Runway lights: along both edges, green at the near end and red at the far one, a little glow round each.
  const light = (x, mm, col) => {
    if (mm < m0 - 4 || mm > m1 + 4) return;
    c.fillStyle = `rgba(${col},.22)`; c.beginPath(); c.arc(x, Y(mm), 1.5, 0, TAU); c.fill();
    c.fillStyle = `rgb(${col})`; c.beginPath(); c.arc(x, Y(mm), 0.6, 0, TAU); c.fill();
  };
  for (let mm = R.m0 + 4; mm <= R.m1 - 4; mm += 20) { light(R.x0 - 1.2, mm, "250,236,190"); light(R.x1 + 1.2, mm, "250,236,190"); }
  for (let x = R.x0 + 2; x <= R.x1 - 2; x += 4.3) { light(x, R.m0 - 2, "120,230,120"); light(x, R.m1 + 2, "235,80,60"); }
  // Pads under what stands on the base (the tanks have their wall instead).
  paintPads(c, lay, Y, true);
  // Sand (or the region's own ground) drifting over the edges, outside the wall and a little way in.
  for (let mm = Math.max(f.from - 6, Math.floor(m0 / 7) * 7); mm < Math.min(f.to + 6, m1 + 7); mm += 7) {
    for (const [x, side] of [[x0, 0], [x1, 1]]) blob(c, x, mm, seed, side, Y, drift);
  }
  for (const [mm, side] of [[f.from, 2], [f.to, 3]]) {
    if (mm < m0 - 10 || mm > m1 + 10) continue;
    for (let x = x0 - 4; x < x1 + 4; x += 7) blob(c, x, mm, seed, side, Y, drift);
  }
  // Everything that stands on the ground, far ones first; the gate's boom over the road.
  for (const s of P.stamps) stamp(c, s, m0, m1, Y);
  const yb = Y(f.from + 3), g0 = lay.gate - 14;
  c.fillStyle = "rgba(30,24,16,.35)"; c.fillRect(g0 + 1, yb + 0.6, 28, 1.4);
  for (let x = g0; x < g0 + 28; x += 4) { c.fillStyle = Math.round((x - g0) / 4) % 2 ? "#e9e4d8" : "#c4392b"; c.fillRect(x, yb - 0.8, 4, 1.6); }
}

/** One soft drift of the region's ground at an edge of the base: side 0 left, 1 right, 2 near end, 3 far end. */
function blob(c, x, mm, seed, side, Y, drift) {
  const h = hashUnit(seed, 41, side, Math.round(x), Math.round(mm));
  if (h > 0.75) return;
  const r = 3 + hashUnit(seed, 42, side, Math.round(x), Math.round(mm)) * 6, a = 0.25 + h * 0.4;
  const inward = (hashUnit(seed, 43, side, Math.round(x), Math.round(mm)) - 0.3) * 8;
  const px = side === 0 ? x + inward : side === 1 ? x - inward : x, pm = side === 2 ? mm + inward : side === 3 ? mm - inward : mm;
  c.fillStyle = `rgba(${drift},${a.toFixed(2)})`;
  c.beginPath(); c.ellipse(px, Y(pm), side < 2 ? r * 0.7 : r * 1.4, side < 2 ? r * 1.4 : r * 0.7, 0, 0, TAU); c.fill();
}

/** A pad under everything that stands on a base: a helipad, a bund round a fuel tank, a gun pit, a radar pad, a
 *  hangar's slab, a plane's stand. `noBund`: leave the bunds out (the Blender base has its earth wall). */
export function paintPads(c, lay, Y, noBund = false) {
  for (const p of lay.parts) {
    const y = Y(p.m);
    if (p.pad === "helipad") {
      c.beginPath(); c.arc(p.x, y, 14, 0, TAU); c.fillStyle = "#6e6b63"; c.fill();
      c.strokeStyle = "rgba(235,235,230,.85)"; c.lineWidth = 1.2; c.beginPath(); c.arc(p.x, y, 11.5, 0, TAU); c.stroke();
      c.strokeStyle = "#e2b83a"; c.lineWidth = 1.6; c.beginPath();
      c.moveTo(p.x - 4.5, y - 6); c.lineTo(p.x - 4.5, y + 6); c.moveTo(p.x + 4.5, y - 6); c.lineTo(p.x + 4.5, y + 6); c.moveTo(p.x - 4.5, y); c.lineTo(p.x + 4.5, y); c.stroke();
    } else if (p.pad === "bund") {
      if (noBund) continue;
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
}
