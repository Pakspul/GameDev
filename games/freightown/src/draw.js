// Freightown: the ways and the land as geometry. Roads follow their curve at their own width, with a green strip for
// trees and parked cars between the asphalt and the pavement; junctions get rounded corners; what's high stands on
// pillars, a slope on a bank of earth, and a way down goes through an open cutting to the mouth of its tunnel. All flat
// colours in the corners of triangles.
import { THREE, lin, Sheet } from "./kit.js";
import { noise2 } from "./map.js";
import { SIZE, ST, trackAt } from "./town.js";
import { Curve, COVER, turnOf } from "./net.js";

const C = Object.fromEntries(Object.entries({ asphalt: "#666b72", dark: "#575c64", fast: "#50555d", walk: "#d3cdbf", kerb: "#bdb7a9", verge: "#7fb159", line: "#f1eee3", yellow: "#e9bb4e", bay: "#777c82", deck: "#c0bcb1", side: "#9d998f", bank: "#8aa767", ballast: "#b0a593", tie: "#84654a", rail: "#aeb7be", planks: "#77716a", concrete: "#c9c6bb", yard: "#a9a8a0", plat: "#d8d3c5", metro: "#d6d4cb", under: "#a5a39b", slab: "#8f8f8b", track: "#6f7a84", soil: "#a88653", soil2: "#97764a", wheat: "#e2bd55", wheat2: "#d2a945", green: "#8db24b", green2: "#7aa342", tilled: "#8f6c45", path: "#cdb98c", gravel: "#b3ab9b", wood: "#6f9d50", lawn: "#8fbf62", lavender: "#a58cc4", lining: "#b4b7b4", tube: "#7d8488" }).map(([k, v]) => [k, lin(v)]));
const UP = [0, 1, 0], Y = { road: 0.045, mark: 0.062, walk: 0.1 };

/** A strip along a curve, between two lines at l0 and l1 (to the right of the middle), from s0 to s1. */
function strip(s, c, hf, s0, s1, l0, l1, y, col, o = {}) {
  if (s1 - s0 < 0.02) return; const bend = c.radius < 400, n = Math.max(1, Math.ceil((s1 - s0) / (o.step || (bend ? 1.5 : 6)))), p = {}, L = [], R = [];
  for (let k = 0; k <= n; k++) { const u = s0 + (s1 - s0) * k / n; c.at(u, p); const h = hf(u); L.push([p.x - p.tz * l0, h + y, p.z + p.tx * l0]); R.push([p.x - p.tz * l1, h + (o.y1 ?? y), p.z + p.tx * l1]); }
  for (let k = 0; k < n; k++) { if (o.n) { const q = o.n; s.face(L[k], L[k + 1], R[k + 1], R[k], col, q); continue; } s.face(L[k], L[k + 1], R[k + 1], R[k], col, UP); }
}
/** A wall along a curve at l, from height y0 to y1. y0 may be a function of the road's height. */
function wall(s, c, hf, s0, s1, l, y0, y1, col, step = 2) {
  if (s1 - s0 < 0.02) return; const n = Math.max(1, Math.ceil((s1 - s0) / step)), p = {}; let a = null; for (let k = 0; k <= n; k++) { const u = s0 + (s1 - s0) * k / n, h = hf(u); c.at(u, p); const x = p.x - p.tz * l, z = p.z + p.tx * l, b = [[x, typeof y0 === "function" ? y0(h) : h + y0, z], [x, h + y1, z], [-p.tz * Math.sign(l), 0, p.tx * Math.sign(l)]]; if (a) s.face(a[0], b[0], b[1], a[1], col, b[2]); a = b; }
}
const dash = (s, c, hf, s0, s1, l, w, on, off, col) => { for (let u = s0 + off / 2; u + on <= s1 + 0.01; u += on + off) strip(s, c, hf, u, u + on, l - w / 2, l + w / 2, Y.mark, col, { step: on }); };

/** What carries a way that isn't on the ground: a bank under a low slope, a bridge with pillars when it's high or over water. */
function carry(s, town, net, e, s0, s1, half) {
  const c = e.curve, hf = (u) => net.h(e, u), p = {}, wet = (u) => { c.at(u, p); return town.wet(p.x, p.z) > -0.6; }, step = 1.5, n = Math.max(1, Math.ceil((s1 - s0) / step)); let last = -99;
  for (let k = 0; k < n; k++) {
    const a = s0 + (s1 - s0) * k / n, b = s0 + (s1 - s0) * (k + 1) / n, m = (a + b) / 2, h = hf(m); if (h < -0.3) continue; const w = wet(m); if (h < 0.06 && !w) continue; const open = w || h > 1.25;
    for (const l of [-half, half]) { wall(s, c, hf, a, b, l, open ? -0.38 : (q) => -0.05 + 0 * q, 0.02, open ? C.side : C.deck); if (open || h > 0.3) { wall(s, c, hf, a, b, l, 0, 0.3, C.deck); wall(s, c, hf, a, b, l * (1 - 0.14 / half), 0.02, 0.3, C.side); strip(s, c, hf, a, b, l * (1 - 0.14 / half), l, 0.3, C.deck); } }
    if (open) { strip(s, c, hf, a, b, -half, half, -0.38, C.side, { n: [0, -1, 0] }); if (w && h < 0.3) strip(s, c, hf, a, b, -half, half, 0.02, C.deck); if (m - last > (w ? 7 : 6)) { c.at(m, p); if (!fairway(town, p, h) && !under(town, net, e, p.x, p.z, h)) { last = m; const r = Math.min(half * 0.8, half - 0.3); for (const q of half > 1.6 ? [-r * 0.62, r * 0.62] : [0]) { const x = p.x - p.tz * q, z = p.z + p.tx * q; s.box(x - 0.24, w ? -2.4 : 0, z - 0.24, x + 0.24, h - 0.38, z + 0.24, C.deck, C.side); } } } }
  }
}
/** The middle of the river stays free where a bridge is high enough for ships to pass. */
function fairway(town, p, h) { return h > 2.5 && town.wet(p.x, p.z) > 5.2; }
/** Is there a road or track right here, below? No place for a pillar. */
function under(town, net, e, x, z, h) { for (const o of [town.roads, town.rails]) for (const f of o.edges.values()) { if (f === e || x < f.curve.x0 - 3 || x > f.curve.x1 + 3 || z < f.curve.z0 - 3 || z > f.curve.z1 + 3) continue; const q = f.curve.near(x, z); if (q.d < f.k.half + 0.35 && o.h(f, q.s) < h - 1 && o.h(f, q.s) > -COVER) return true; } return false; }

/** What lies below the ground: an open cutting down to the mouth of the tunnel, then a tunnel without a roof (only the view
 *  of a level under the ground looks into it). `out.holes` gets where the ground is open, as [x, z] × 4, and `out.dark` the
 *  black inside each mouth, as [x, y, z] × 4. `gap(s)`: no walls there. */
function dig(s, out, c, hf, s0, s1, half, gap = null) {
  if (Math.min(hf(s0), hf(s1)) > -0.05 || s1 - s0 < 0.05) return; const n = Math.max(1, Math.ceil(s1 - s0)), p = {}, T = 0.16, P = (u, l, y) => { c.at(u, p); return [p.x - p.tz * l, y, p.z + p.tx * l]; }, nor = (u, m) => { c.at(u, p); return [p.tz * m, 0, -p.tx * m]; };
  const top = (h) => (h > -COVER ? 0.14 : h > -COVER - 0.6 ? -0.28 : h + 0.5);
  for (let k = 0; k < n; k++) {
    const a = s0 + (s1 - s0) * k / n, b = s0 + (s1 - s0) * (k + 1) / n, m = (a + b) / 2, h = hf(m); if (h > -0.04) continue; strip(s, c, hf, a, b, -half, half, 0.015, C.under); const y0 = hf(a), y1 = hf(b), open = h > -COVER, ta = open ? 0.14 : Math.min(top(y0), -0.28), tb = open ? 0.14 : Math.min(top(y1), -0.28);
    if (open) out.holes.push([P(a, -half, 0), P(b, -half, 0), P(b, half, 0), P(a, half, 0)].flatMap((q) => [q[0], q[2]]));
    if (!(gap && gap(m))) for (const g of [-1, 1]) { s.face(P(a, g * half, y0), P(b, g * half, y1), P(b, g * half, tb), P(a, g * half, ta), open ? C.side : C.lining, nor(m, g)); s.face(P(a, g * half, ta), P(b, g * half, tb), P(b, g * (half + T), tb), P(a, g * (half + T), ta), C.deck, UP); if (open) s.face(P(a, g * (half + T), 0), P(b, g * (half + T), 0), P(b, g * (half + T), tb), P(a, g * (half + T), ta), C.side, nor(m, -g)); }
  }
  if ((hf(s0) + COVER) * (hf(s1) + COVER) >= 0) return; let lo = s0, hi = s1; const down = hf(s1) < hf(s0) ? 1 : -1; for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; if ((hf(m) > -COVER) === (down > 0)) lo = m; else hi = m; }
  // The mouth: a beam over the way, and black a little further in.
  const W = half + T, u = lo, v = u + down * 0.35, q = c.at(u, {}), f = [-q.tx * down, 0, -q.tz * down], back = f.map((x) => -x), box = (y0, y1, w0, w1, col) => { s.face(P(u, w0, y0), P(u, w1, y0), P(u, w1, y1), P(u, w0, y1), col, f); s.face(P(v, w0, y0), P(v, w1, y0), P(v, w1, y1), P(v, w0, y1), C.side, back); s.face(P(u, w0, y1), P(u, w1, y1), P(v, w1, y1), P(v, w0, y1), C.deck, UP); s.face(P(u, w0, y0), P(u, w1, y0), P(v, w1, y0), P(v, w0, y0), C.under, [0, -1, 0]); for (const [w, g] of [[w0, -1], [w1, 1]]) s.face(P(u, w, y0), P(v, w, y0), P(v, w, y1), P(u, w, y1), C.side, nor(u, -g)); }; box(-0.3, 0.55, -W, W, C.walk);
  const d = Math.min(s1, Math.max(s0, u + down * 2.2)); out.dark.push([P(d, -W, hf(d) - 0.1), P(d, W, hf(d) - 0.1), P(d, W, -0.06), P(d, -W, -0.06)].flat());
}

/** Geometry kept per road, junction or track, so that laying one makes only that one anew. `f(sheet, out)` draws a part. */
class Parts {
  constructor(old, out) { this.old = old; this.kept = new Map(); this.out = out; }
  add(key, x, z, f) { let q = this.old && this.old.get(key); if (!q) { const s = new Sheet(), out = Object.fromEntries(Object.keys(this.out).map((k) => [k, []])); f(s, out); q = { x, z, position: Float32Array.from(s.p), normal: Float32Array.from(s.n), color: Float32Array.from(s.c), out }; } this.kept.set(key, q); for (const k in q.out) for (const v of q.out[k]) this.out[k].push(v); }
  /** Joined into one geometry per square of land. */
  squares(size = 110) {
    const of = new Map(); for (const q of this.kept.values()) { if (!q.position.length) continue; const k = Math.floor(q.x / size) * 64 + Math.floor(q.z / size), l = of.get(k); if (l) l.push(q); else of.set(k, [q]); }
    return [...of.values()].map((l) => { const g = new THREE.BufferGeometry(), n = l.reduce((a, q) => a + q.position.length, 0); for (const k of ["position", "normal", "color"]) { const a = new Float32Array(n); let i = 0; for (const q of l) { a.set(q[k], i); i += q[k].length; } g.setAttribute(k, new THREE.BufferAttribute(a, 3)); } return g; });
  }
}
/** What a way looks like depends on this: the same text, the same geometry. */
const looks = (e, A, B) => { const c = e.curve, f = (v) => v.toFixed(2), o = [0, 0.5, 1].map((u) => { const q = c.at(c.len * u, {}); return f(q.x) + " " + f(q.z); }); return [e.id, e.kind, e.one ? 1 : 0, e.tram || 0, f(c.len), o, f(e.ta), f(e.tb), A.h, B.h, A.edges.length, B.edges.length, A.main ? 1 : 0, B.main ? 1 : 0].join(); };

/** All roads. Also gives where trees, lamps and parked cars go: { trees, lamps, cars } as [x, z, turn, height]. */
export function roadGeometry(town) {
  const net = town.roads, out = { trees: [], lamps: [], cars: [], holes: [], dark: [] }, lights = [], p = {}, parts = new Parts(town.roadParts, out); town.roadParts = parts.kept;
  for (const e of net.edges.values()) {
    const A = net.nodes.get(e.a), B = net.nodes.get(e.b), c = e.curve, L = c.len, mid = c.at(L / 2, {}), city = town.paved ? town.paved(mid.x, mid.z) > 0.5 : false, cars = !(town.noCars && town.noCars(mid.x, mid.z)), homes = []; if (e.kind === "street" && cars && !city && town.near) for (let u = e.ta + 1.4 + (A.edges.length > 2 && !A.main ? 0.75 : 0); u < L - e.tb - 1; u += 2.15) { c.at(u, p); homes.push(town.near(p.x, p.z) ? 1 : 0); }
    parts.add([looks(e, A, B), city, cars, homes, town.crossings.filter((q) => q.road === e).map((q) => q.s.toFixed(1)), e.kind === "avenue" ? town.metro.ver + "/" + [...town.stops.keys()] : "", A.h > 0 || B.h > 0 || e.kind === "highway" ? net.ver + "/" + town.rails.ver : "", stairs(town, e).map((q) => q.s.toFixed(1) + q.side), e.tram ? calls(town, e).map((u) => u.toFixed(1)) : ""].join("|"), mid.x, mid.z, (s, out) => road(s, out, town, net, e, city, cars));
  }
  for (const n of net.nodes.values()) if (n.arms && n.arms.length) parts.add(["n", n.id, n.x.toFixed(2), n.z.toFixed(2), n.h, n.smooth, !!n.main, ...n.arms.map((r) => r.e.id + r.e.kind + r.trim.toFixed(2) + r.a.toFixed(2))].join(), n.x, n.z, (s, out) => node(s, out, town, net, n));
  // Beyond the edge of the map the motorway goes on, for the eye only.
  for (const g of town.gates) { const n = g.node, r = n.arms && n.arms[0]; if (!r || !r.e.k.fast) continue; parts.add("gate" + n.id + r.e.id, n.x, n.z, (s) => { const w = r.e.k.asph, q = Curve.make([n.x, n.z], [n.x - r.d[0] * 100, n.z - r.d[1] * 100]), z = () => 0; strip(s, q, z, 0, q.len, -w, w, Y.road, C.fast); strip(s, q, z, 0, q.len, -0.16, 0.16, 0.28, C.deck); for (const m of [-1, 1]) { wall(s, q, z, 0, q.len, m * 0.16, 0, 0.28, C.side, 20); dash(s, q, z, 0, q.len, m * 0.96, 0.06, 1.4, 2, C.line); strip(s, q, z, 0, q.len, m * 1.66, m * 1.72, Y.mark, C.line); strip(s, q, z, 0, q.len, m * w, m * r.e.k.half, 0.03, C.verge); } }); }
  for (const n of net.nodes.values()) if (n.light) for (const r of n.arms) if (r.e.k.front && !(r.e.one && r.out)) { const c = r.e.curve, o = c.at(r.out ? r.trim : c.len - r.trim), t = r.out ? 1 : -1, w = r.e.k.asph + 0.22; lights.push([o.x + o.tz * t * w + o.tx * t * 0.35, o.z - o.tx * t * w + o.tz * t * 0.35, Math.atan2(o.tx * t, o.tz * t), n.h + 0.1, n, r.e.id]); }
  return { pieces: parts.squares(), ...out, lights };
}
/** The stairs down to the subway that stand in the pavement of a road. */
const stairs = (town, e) => { const out = []; for (const q of town.stops.values()) if (q.ent && q.ent.road === e.id) out.push(q.ent); return out; };
/** Where the metro calls that has its track in a road. */
const calls = (town, e) => { const out = []; for (const q of town.stops.values()) if (q.tram && q.on && q.on.e.road === e.id) out.push(q.on.e.at + q.on.s); return out; };
/** Arrows on a road that's one way, along each lane for cars. */
function arrows(s, c, hf, s0, s1, lanes, y, size = 1, col = C.line) {
  const n = Math.max(1, Math.round((s1 - s0) / 13)), p = {}; if (s1 - s0 < 2) return; for (let k = 0; k < n; k++) { const u = s0 + (s1 - s0) * (k + 0.5) / n; c.at(u, p); const h = hf(u) + y, P = (a, b) => [p.x + p.tx * a * size - p.tz * b, h, p.z + p.tz * a * size + p.tx * b]; for (const l of lanes) { s.face(P(-0.8, l - 0.055 * size), P(0.1, l - 0.055 * size), P(0.1, l + 0.055 * size), P(-0.8, l + 0.055 * size), col, UP); s.face(P(0.1, l - 0.2 * size), P(0.9, l), P(0.1, l + 0.2 * size), P(0.1, l + 0.2 * size), col, UP); } }
}
/** One road: asphalt, lines, kerbs and pavements, and what stands along it. */
function road(s, out, town, net, e, city, cars) {
  const p = {};
  {
    const c = e.curve, L = c.len, hf = (u) => net.h(e, u), a = e.ta, b = L - e.tb, A = net.nodes.get(e.a), B = net.nodes.get(e.b), K = e.kind, col = K === "street" ? C.asphalt : K === "avenue" ? C.dark : C.fast, w = e.k.asph, k = e.k.half;
    const isMain = (n) => n.main && K === "highway", s0 = isMain(A) || (A.main && K === "ramp") ? 0 : a, s1 = isMain(B) || (B.main && K === "ramp") ? L : b, y = K === "ramp" ? Y.road - 0.012 : Y.road;
    strip(s, c, hf, s0, s1, -w, w, y, col); carry(s, town, net, e, s0, s1, k); const low = Math.min(A.h, B.h) < -0.05, one = !!e.one, stops = calls(town, e), down = [...stairs(town, e), ...stops.flatMap((u) => [-1, 1].map((side) => ({ s: u, side, r: 3.4 })))], far = b - a > 9 ? 1.6 : 0.6; if (low) dig(s, out, c, hf, s0, s1, k, A.main || B.main ? (u) => (A.main && u < 16) || (B.main && u > L - 16) : null);
    const many = (n) => n.arms.length > 2 && !n.main, za = many(A) ? 0.75 : 0, zb = many(B) ? 0.75 : 0;
    if (e.k.front) {
      const v = K === "street" ? 0.42 : 0.4, V = city || low ? C.kerb : C.verge;                          // the green strip between the asphalt and the pavement
      for (const m of [-1, 1]) { strip(s, c, hf, a, b, m * w, m * (w + 0.07), Y.walk, C.kerb); strip(s, c, hf, a, b, m * (w + 0.07), m * (w + v), Y.walk - 0.01, V); strip(s, c, hf, a, b, m * (w + v), m * k, Y.walk, C.walk); }
      // Zebra crossings where three roads or more meet.
      for (const [n, u0, dir] of [[A, a, 1], [B, b, -1]]) if (many(n) && b - a > 2.4) for (let l = -w + 0.16; l < w - 0.05; l += 0.27) { const u = u0 + dir * 0.12, q = u0 + dir * 0.58; strip(s, c, hf, Math.min(u, q), Math.max(u, q), l, l + 0.14, Y.mark, C.line, { step: 9 }); }
      const from = a + za, to = b - zb;
      // Where the metro stops the pavement runs up to the lane; with its track in the middle people cross to it.
      for (const u of stops) { const u0 = Math.max(a, u - 2.5), u1 = Math.min(b, u + 2.5); for (const m of [-1, 1]) { strip(s, c, hf, u0, u1, m * w, m * k, Y.walk + 0.012, C.plat, { step: 2.5 }); strip(s, c, hf, u0, u1, m * (w + 0.05), m * (w + 0.13), Y.walk + 0.02, C.yellow, { step: 2.5 }); } if (e.tram === "mid") for (const m of [-1, 1]) for (const d of [-1.7, 1.7]) for (let l = 0.93; l < w - 0.1; l += 0.24) strip(s, c, hf, u + d - 0.26, u + d + 0.26, m * l, m * (l + 0.13), Y.mark, C.line, { step: 9 }); }
      if (one) arrows(s, c, hf, from + far, to - far, e.k.off, Y.mark + 0.004);
      if (K === "street") { if (one && e.tram) strip(s, c, hf, from, to, -0.025, 0.025, Y.mark, C.line); else dash(s, c, hf, from, to, 0, 0.05, 0.7, 0.9, C.line); }
      else if (e.tram === "mid") { strip(s, c, hf, from, to, -0.86, 0.86, Y.mark + 0.004, C.yard); for (const m of [-1, 1]) { strip(s, c, hf, from, to, m * 0.8, m * 0.87, Y.walk, C.kerb); wall(s, c, hf, from, to, m * 0.87, 0.04, Y.walk, C.side); } }
      else if (one) { for (const l of [-0.93, 0, 0.93]) if (e.tram && l < 0.5) strip(s, c, hf, from, to, l - 0.025, l + 0.025, Y.mark, C.line); else dash(s, c, hf, from, to, l, 0.05, 0.7, 1.1, C.line); }
      else { strip(s, c, hf, from, to, -0.25, 0.25, Y.walk, V); for (const m of [-1, 1]) { strip(s, c, hf, from, to, m * 0.25, m * 0.31, Y.walk + 0.004, C.kerb); dash(s, c, hf, from, to, m * 0.93, 0.05, 0.7, 1.1, C.line); } }
      // Trees, lamps and parked cars, in turn, along both sides.
      let i = 0; const flat = Math.abs(A.h) + Math.abs(B.h) < 0.1; for (let u = from + 1.4; u < to - 1; u += 2.15, i++) for (const m of [-1, 1]) {
        c.at(u, p); const wet = town.wet(p.x, p.z) > -2, at = (l) => [p.x - p.tz * l * m, p.z + p.tx * l * m], turn = Math.atan2(p.tx, p.tz), j = (i * 7 + (m > 0 ? 3 : 0) + e.id * 5) % 12; if (hf(u) < -0.1 || down.some((q) => q.side === m && Math.abs(q.s - u) < (q.r || 1.9)) || town.crossings.some((q) => q.road === e && Math.abs(q.s - u) < 2.6)) continue;
        if (i % 6 === (m > 0 ? 0 : 3)) out.lamps.push([...at(w + v - 0.05), turn + (m > 0 ? -Math.PI / 2 : Math.PI / 2), hf(u) + 0.1]);
        else if (flat && !wet) { if (K === "avenue" ? i % 2 === 0 : j < 4) out.trees.push([...at(w + 0.24), (i * 1.7) % 6, 0.1, K === "avenue" ? 0.62 : 0.5]); else if (cars && K === "street" && j > (city ? 4 : 6) && (city || (town.near && town.near(p.x, p.z)))) { out.cars.push([...at(w + 0.21), turn + (m > 0 ? 0 : Math.PI), 0.05, (i * 5 + e.id) % 8]); strip(s, c, hf, u - 0.72, u + 0.72, m * (w - 0.01), m * (w + v), Y.walk + 0.006, C.bay, { step: 3 }); } }
        if (K === "avenue" && !one && e.tram !== "mid" && flat && !wet && m > 0 && i % 2 === 1 && !(town.over && town.over(p.x, p.z))) out.trees.push([p.x, p.z, i % 6, 0.1, 0.5]);
      }
    } else {
      const n0 = A.main && K === "highway" ? 0 : a, n1 = B.main && K === "highway" ? L : b;
      if (K === "highway") {
        if (one) { dash(s, c, hf, n0, n1, 0, 0.06, 1.4, 2, C.line); arrows(s, c, hf, n0 + 2, n1 - 2, e.k.off, Y.mark + 0.004, 1.5); } else { strip(s, c, hf, n0, n1, -0.16, 0.16, 0.28, C.deck); for (const m of [-1, 1]) wall(s, c, hf, n0, n1, m * 0.16, 0, 0.28, C.side); }
        for (const m of [-1, 1]) { dash(s, c, hf, n0, n1, m * 0.96, 0.06, 1.4, 2, C.line); if (!one) strip(s, c, hf, n0, n1, m * 0.27, m * 0.32, Y.mark, C.yellow); strip(s, c, hf, n0, n1, m * 1.66, m * 1.72, Y.mark, one && m < 0 ? C.yellow : C.line); strip(s, c, hf, n0, n1, m * w, m * k, 0.03, low ? C.side : C.verge);
          // The rail along the edge stops where a ramp joins.
          const gap = (u) => [[A, 0], [B, L]].some(([n, z]) => n.main && n.arms.some((r) => r.e.kind === "ramp" && Math.abs(u - z) < r.trim + 3 && side(net, n, e, r) === m)); for (let u = n0; u + 1.5 <= n1; u += 1.5) if (!gap(u + 0.75)) { strip(s, c, hf, u, u + 1.5, m * (k - 0.1), m * k, 0.34, C.side, { step: 3 }); wall(s, c, hf, u, u + 1.5, m * k, 0.2, 0.34, C.side); wall(s, c, hf, u, u + 1.5, m * (k - 0.1), 0.2, 0.34, C.side); if (Math.round(u / 1.5) % 3) continue; c.at(u, p); const x = p.x - p.tz * m * (k - 0.05), z = p.z + p.tx * m * (k - 0.05); s.box(x - 0.03, hf(u), z - 0.03, x + 0.03, hf(u) + 0.22, z + 0.03, C.side); } }
      } else { for (const m of [-1, 1]) { strip(s, c, hf, A.main ? a - 1 : a, B.main ? b + 1 : b, m * (w - 0.1), m * (w - 0.04), Y.mark - 0.01, C.under); } }
    }
  }
}
/** On which side of edge e (seen from a to b) arm r leaves node n. */
function side(net, n, e, r) { const d = net.leave(e, n, 6), g = net.leave(r.e, n, 6), k = (-d[1] * g[0] + d[0] * g[1]) * (e.a === n.id ? 1 : -1); return k > 0 ? 1 : -1; }

/** A junction: the asphalt between its arms, with round corners and a pavement round it. */
function node(s, out, town, net, n) {
  const m = n.arms.length, h = n.h; if (!m || n.main || n.smooth || n.gate) return;
  const col = n.arms.some((r) => r.e.kind === "avenue") ? C.dark : n.arms.some((r) => r.e.k.fast) ? C.fast : C.asphalt, Yr = h + Y.road, Yw = h + Y.walk;
  // Below the ground: a wall along the outside, and open above as long as it isn't a tunnel yet.
  const cut = h < -0.04, open = cut && h > -COVER, side = (q, q2) => { const y = open ? 0.14 : h + 0.9, i = [n.x - q[0], 0, n.z - q[1]]; s.face([q[0], h, q[1]], [q2[0], h, q2[1]], [q2[0], y, q2[1]], [q[0], y, q[1]], open ? C.side : C.lining, i); s.face([q[0], y, q[1]], [q2[0], y, q2[1]], [q2[0] - i[0] * 0.07, y, q2[1] - i[2] * 0.07], [q[0] - i[0] * 0.07, y, q[1] - i[2] * 0.07], C.deck, UP); }, hole = (q, q2) => { if (open) out.holes.push([n.x, n.z, ...q, ...q2, ...q2]); };
  if (m === 1) {                                                       // a dead end: a place to turn
    const r = n.arms[0], w = r.e.k.asph; if (r.e.k.fast) return; const R = w + 0.75, a0 = r.a, g = Math.asin(Math.min(0.95, w / R)), q = Math.asin(Math.min(0.95, r.e.k.half / (R + 0.55))); s.ring(n.x, n.z, 0, R, 0, Math.PI * 2, Yr, col, 20); s.ring(n.x, n.z, R, R + 0.55, a0 + Math.max(g, q), a0 + 2 * Math.PI - Math.max(g, q), Yw, C.walk, 20); if (cut) for (let k = 0; k < 16; k++) { const g0 = Math.max(g, q), A = (j) => { const t = a0 + g0 + (2 * Math.PI - 2 * g0) * j / 16; return [n.x + Math.cos(t) * (R + 0.55), n.z + Math.sin(t) * (R + 0.55)]; }; side(A(k), A(k + 1)); hole(A(k), A(k + 1)); } const o = r.e.curve.at(r.out ? r.trim : r.e.curve.len - r.trim), t = r.out ? 1 : -1; s.face([n.x + r.d[1] * w, Yr, n.z - r.d[0] * w], [o.x + o.tz * t * w, Yr, o.z - o.tx * t * w], [o.x - o.tz * t * w, Yr, o.z + o.tx * t * w], [n.x - r.d[1] * w, Yr, n.z + r.d[0] * w], col, UP); return;
  }
  // The mouth of every arm: its left and right corner, of the asphalt and of the pavement.
  const M = n.arms.map((r) => { const c = r.e.curve, o = c.at(r.out ? r.trim : c.len - r.trim), t = r.out ? 1 : -1, d = [o.tx * t, o.tz * t], P = (l) => [o.x - d[1] * l, o.z + d[0] * l], K = r.e.k; return { d, r1: P(K.asph), l1: P(-K.asph), r2: P(K.half), l2: P(-K.half), front: K.front, K }; });
  const meet = (p, d, q, e) => { const k = d[0] * e[1] - d[1] * e[0]; if (Math.abs(k) < 0.12) return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; const t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / k; if (t > 0.3 || t < -16) return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; return [p[0] + d[0] * t, p[1] + d[1] * t]; }, bow = (a, c, b, t) => { const u = 1 - t; return [u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]]; };
  for (let i = 0; i < m; i++) {
    const a = M[i], b = M[(i + 1) % m], o = [n.x, n.z], N = 7, V = (q, y) => [q[0], y, q[1]]; hole(a.l2, a.r2); s.face(V(o, Yr), V(a.l1, Yr), V(a.r1, Yr), V(o, Yr), col, UP);
    // From the right side of this arm to the left side of the next one, round the corner.
    const c1 = meet(a.r1, a.d, b.l1, b.d), c2 = meet(a.r2, a.d, b.l2, b.d); let p = a.r1, q = a.r2; const pave = a.front || b.front;
    for (let k = 1; k <= N; k++) { const t = k / N, p2 = bow(a.r1, c1, b.l1, t), q2 = bow(a.r2, c2, b.l2, t); s.face(V(o, Yr), V(p, Yr), V(p2, Yr), V(o, Yr), col, UP); if (pave) s.face(V(p, Yw), V(p2, Yw), V(q2, Yw), V(q, Yw), C.walk, UP); if (cut) { side(q, q2); hole(q, q2); } if (h > 0.3) s.face(V(q, 0), V(q2, 0), V(q2, h + 0.3), V(q, h + 0.3), C.side, [q2[0] - o[0], 0, q2[1] - o[1]]); p = p2; q = q2; }
  }
}

/** The platforms of a passenger station, as [from, to] behind its front: before the first track, between each two pairs, and
 *  behind the last track when that one has none yet. */
export function platforms(st) { const E = 0.92, out = [[trackAt(1, 0) - E - 1.7, trackAt(1, 0) - E]]; for (let k = 1; k + 1 < st.n; k += 2) out.push([trackAt(1, k) + E, trackAt(1, k + 1) - E]); if (st.n % 2 === 0) out.push([trackAt(1, st.n - 1) + E, trackAt(1, st.n - 1) + E + 1.3]); return out; }

/** One piece of track. */
function track(s, out, town, net, e, cr) {
  const p = {}, c = e.curve, L = c.len, hf = (u) => net.h(e, u), at = (u) => cr.some((q) => Math.abs(q.t - u) < 1.8);
  strip(s, c, hf, 0, L, -0.66, 0.66, 0.035, C.ballast); carry(s, town, net, e, 0, L, 0.8); dig(s, out, c, hf, 0, L, 0.86);
  const n = Math.floor(L / 0.52); for (let k = 0; k < n; k++) { const u = (k + 0.5) * L / n; if (at(u)) continue; c.at(u, p); const h = hf(u) + 0.075, w = 0.1, l = 0.52, P = (a, b) => [p.x + p.tx * a - p.tz * b, h, p.z + p.tz * a + p.tx * b]; s.face(P(-w, -l), P(w, -l), P(w, l), P(-w, l), C.tie, UP); }
  for (const l of [-0.31, 0.31]) { strip(s, c, hf, 0, L, l - 0.045, l + 0.045, 0.14, C.rail); wall(s, c, hf, 0, L, l + 0.045 * Math.sign(l), 0.05, 0.14, C.slab); }
  if (e.one) arrows(s, c, hf, 1.5, L - 1.5, [0], 0.15, 1.35);
}

/** All rails with their ballast and sleepers, the crossings with the road, and the yards of the stations. */
export function railGeometry(town) {
  const s = new Sheet(), net = town.rails, out = { gates: [], buffers: [], holes: [], dark: [] }, parts = new Parts(town.railParts, { holes: out.holes, dark: out.dark }); town.railParts = parts.kept;
  for (const e of net.edges.values()) { const A = net.nodes.get(e.a), B = net.nodes.get(e.b), cr = town.crossings.filter((q) => q.rail === e), o = e.curve.at(e.curve.len / 2); parts.add([looks(e, A, B), ...cr.map((q) => q.t.toFixed(1)), A.h > 0 || B.h > 0 ? town.roads.ver + "/" + net.ver : ""].join("|"), o.x, o.z, (s, out) => track(s, out, town, net, e, cr)); }
  for (const q of town.crossings) { const c = q.road.curve, o = c.at(q.s), hf = () => 0; strip(s, c, hf, q.s - 0.62, q.s + 0.62, -q.road.k.asph, q.road.k.asph, 0.12, C.planks, { step: 9 }); for (const m of [-1, 1]) { strip(s, c, hf, q.s + m * 1.35 - 0.06, q.s + m * 1.35 + 0.06, m < 0 ? 0.04 : -q.road.k.asph, m < 0 ? q.road.k.asph : -0.04, Y.mark, C.line, { step: 9 }); const w = q.road.k.asph + 0.3; out.gates.push([o.x + o.tx * -m * 1.25 - o.tz * m * w, o.z + o.tz * -m * 1.25 + o.tx * m * w, Math.atan2(o.tx * m, o.tz * m), q]); } }
  for (const n of net.nodes.values()) if (n.edges.length === 1 || (n.edges.length && n.edges.every((i) => net.edges.get(i).own))) { const e = net.edges.get(n.edges[0]), d = net.leave(e, n); if (!(e.own && town.stations.get(e.own).world) && n.h > -COVER) out.buffers.push([n.x + d[0] * 0.3, n.z + d[1] * 0.3, Math.atan2(d[0], d[1]), n.h]); }
  // Stations: the road for trucks at the front, the storage, the platform.
  for (const st of town.stations.values()) if (!st.world) {
    const r = st.rect, f = r.d / 2, L = st.len / 2, P = (u, v, y) => { const q = town.world(r, u, v); return [q[0], y, q[1]]; }, slab = (u0, v0, u1, v1, y, col) => s.face(P(u0, v0, y), P(u1, v0, y), P(u1, v1, y), P(u0, v1, y), col, UP), W = r.w / 2 - ST.fan + 1.5;
    if (st.pax) { hall(s, st, P, slab, W, f, L); continue; }
    slab(-W, f, W, f - ST.yard - ST.store, 0.05, C.yard); for (let k = 0; k < town.most(st); k++) { const u = -L + ST.slot * (k + 0.5) + (st.len - town.most(st) * ST.slot) / 2, v = f - ST.yard - ST.store / 2; if (k < st.slots.length) slab(u - 1.98, v - 1.62, u + 1.98, v + 1.62, 0.075, C.concrete); else for (const [a, b, c, d] of [[-1.9, -1.55, 1.9, -1.47], [-1.9, 1.47, 1.9, 1.55], [-1.9, -1.55, -1.82, 1.55], [1.82, -1.55, 1.9, 1.55]]) slab(u + a, v + b, u + c, v + d, 0.07, C.line); }
    const v0 = f - ST.yard - ST.store, v1 = v0 - ST.plat, h = 0.32; slab(-L, v0, L, v1, h, C.plat); slab(-L, v1 + 0.1, L, v1 + 0.02, h + 0.006, C.yellow); const z = [Math.sin(r.a), Math.cos(r.a)]; s.face(P(-L, v1, 0), P(L, v1, 0), P(L, v1, h), P(-L, v1, h), C.side, [-z[0], 0, -z[1]]); s.face(P(-L, v0, 0), P(L, v0, 0), P(L, v0, h), P(-L, v0, h), C.side, [z[0], 0, z[1]]); for (const u of [-L, L]) s.face(P(u, v0, 0), P(u, v1, 0), P(u, v1, h), P(u, v0, h), C.side, [Math.cos(r.a) * Math.sign(u), 0, -Math.sin(r.a) * Math.sign(u)]);
    slab(-L - ST.fan * 0.6, f - ST.first + 0.9, L + ST.fan * 0.6, -r.d / 2, 0.02, C.gravel);
  }
  return { geometry: s.geometry(), pieces: parts.squares(), ...out };
}

/** Under a passenger station: the square at the road, the platforms, and a bridge from the hall over all the tracks. */
function hall(s, st, P, slab, W, f, L) {
  const r = st.rect, H = 0.32, z = [Math.sin(r.a), 0, Math.cos(r.a)], x = [Math.cos(r.a), 0, -Math.sin(r.a)], flip = (n, k) => n.map((q) => q * k), Q = platforms(st);
  /** A box at the angle of the station. v counts from the front to the back; y0 may slope: [at v0, at v1]. */
  const box = (u0, v0, u1, v1, y0, y1, col, dark = C.side) => { const a = f - v0, b = f - v1, [p0, q0] = Array.isArray(y0) ? y0 : [y0, y0], [p1, q1] = Array.isArray(y1) ? y1 : [y1, y1]; s.face(P(u0, a, p1), P(u1, a, p1), P(u1, b, q1), P(u0, b, q1), col, UP); s.face(P(u0, a, p0), P(u1, a, p0), P(u1, a, p1), P(u0, a, p1), dark, z); s.face(P(u0, b, q0), P(u1, b, q0), P(u1, b, q1), P(u0, b, q1), dark, flip(z, -1)); s.face(P(u1, a, p0), P(u1, b, q0), P(u1, b, q1), P(u1, a, p1), dark, x); s.face(P(u0, a, p0), P(u0, b, q0), P(u0, b, q1), P(u0, a, p1), dark, flip(x, -1)); };
  slab(-W, f, W, f - Q[0][0], 0.05, C.walk); for (let u = -W + 2; u < W - 1; u += 2.4) slab(u, f - 0.1, u + 0.05, f - Q[0][0], 0.056, C.kerb); slab(-L - ST.fan * 0.6, f - ST.first + 0.9, L + ST.fan * 0.6, -r.d / 2, 0.02, C.gravel);
  Q.forEach(([a, b], k) => { box(-L, a, L, b, 0, H, C.plat); if (k) slab(-L, f - a - 0.02, L, f - a - 0.1, H + 0.006, C.yellow); if (k < Q.length - 1 || st.n % 2) slab(-L, f - b + 0.1, L, f - b + 0.02, H + 0.006, C.yellow); });
  // The bridge: a deck with sides and a roof, a stairway down to every platform.
  const end = Q[Q.length - 1], B = 0.62, Y = 2.45, v0 = 4.4, v1 = (end[0] + end[1]) / 2 + 0.45; box(-B, v0, B, v1, Y - 0.16, Y, C.plat); for (const m of [-1, 1]) box(m * B - 0.05, v0, m * B + 0.05, v1, Y, Y + 0.5, C.deck, C.metro); box(-B - 0.1, v0, B + 0.1, v1, Y + 1.02, Y + 1.12, C.slab, C.under); for (let v = v0 + 0.1; v <= v1; v += (v1 - v0 - 0.2) / Q.length) for (const m of [-1, 1]) box(m * B - 0.04, v - 0.04, m * B + 0.04, v + 0.04, Y + 0.5, Y + 1.02, C.slab);
  for (const [a, b] of Q) { const m = (a + b) / 2, w = Math.min(0.42, (b - a) / 2 - 0.12); for (const d of [-1, 1]) { const n = 9; for (let k = 0; k < n; k++) { const u = d * (B + k * 0.3), y = Y - (k + 1) * (Y - H) / (n + 1), c = [Math.min(u, u + d * 0.3), Math.max(u, u + d * 0.3)]; box(c[0], m - w, c[1], m + w, Math.max(H, y - 0.3), y, C.plat, C.deck); } } box(-0.12, m - 0.12, 0.12, m + 0.12, H, Y - 0.16, C.deck); }
}

/** A subway tunnel, seen from above without its roof, with the platforms of its stops. */
function tube(s, town, net, e, col) {
  const c = e.curve, L = c.len, hf = (u) => net.h(e, u), o = { step: c.radius < 400 ? 1 : 6 }, p = {}; strip(s, c, hf, 0, L, -0.95, 0.95, 0, C.tube, o); for (const m of [-1, 1]) for (const l of [-0.17, 0.17]) { strip(s, c, hf, 0, L, m * 0.46 + l - 0.03, m * 0.46 + l + 0.03, 0.07, C.track, o); }
  const at = [...town.stops.values()].filter((q) => q.on && q.on.e === e).map((q) => [Math.max(0, q.on.s - 5), Math.min(L, q.on.s + 5)]), cuts = [0, L]; for (const [a, b] of at) cuts.push(a, b); cuts.sort((a, b) => a - b);
  for (let i = 1; i < cuts.length; i++) {
    const a = cuts[i - 1], b = cuts[i], m = (a + b) / 2; if (b - a < 0.05) continue; const stop = at.some(([x, y]) => m > x && m < y), w = stop ? 1.95 : 0.95, step = o.step === 1 ? 1 : 6;
    for (const g of [-1, 1]) { wall(s, c, hf, a, b, g * w, 0, 0.85, C.lining, step); strip(s, c, hf, a, b, g * w, g * (w + 0.16), 0.85, col, o); wall(s, c, hf, a, b, g * (w + 0.16), 0, 0.85, C.under, step); if (!stop) continue; strip(s, c, hf, a, b, g * 0.99, g * w, 0.3, C.plat, o); strip(s, c, hf, a, b, g * 1.03, g * 1.12, 0.306, C.yellow, o); wall(s, c, hf, a, b, g * 0.99, 0, 0.3, C.side, step); c.at(m, p); const x = p.x - p.tz * g * 1.6, z = p.z + p.tx * g * 1.6, h = hf(m); s.box(x - 0.28, h + 0.3, z - 0.28, x + 0.28, h + 1.5, z + 0.28, col); }
    if (stop) for (const u of [a, b]) { c.at(u, p); for (const g of [-1, 1]) { const P = (l, y) => [p.x - p.tz * g * l, hf(u) + y, p.z + p.tx * g * l]; s.face(P(0.95, 0), P(1.95, 0), P(1.95, 0.85), P(0.95, 0.85), C.lining, [p.tx * (u === a ? 1 : -1), 0, p.tz * (u === a ? 1 : -1)]); } }
  }
  for (const [n, u, d] of [[net.nodes.get(e.a), 0, 1], [net.nodes.get(e.b), L, -1]]) if (n.edges.length === 1) { c.at(u, p); const P = (l, y) => [p.x - p.tz * l, n.h + y, p.z + p.tx * l]; s.face(P(-0.95, 0), P(0.95, 0), P(0.95, 0.85), P(-0.95, 0.85), C.under, [p.tx * d, 0, p.tz * d]); }
}

/** Metro track in a road: two rails for each way, sunk in the asphalt. */
const RAIL = 0.074, clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
function inRoad(s, town, net, e) {
  const c = e.curve, hf = (u) => net.h(e, u), o = { step: c.radius < 400 ? 0.7 : 6 }; for (const m of [-1, 1]) for (const l of [-0.16, 0.16]) { strip(s, c, hf, 0, c.len, m * e.off + l - 0.05, m * e.off + l + 0.05, RAIL - 0.004, C.track, o); strip(s, c, hf, 0, c.len, m * e.off + l - 0.024, m * e.off + l + 0.024, RAIL, C.rail, o); }
}

/** The metro on its pillars, and the subway in its tunnels. `colors[i]` is the colour of line i. */
export function metroGeometry(town, colors) {
  const s = new Sheet(), net = town.metro, p = {}, of = new Map(); for (const l of town.lines) for (const [e] of l.legs) of.set(e, colors[l.color % colors.length]);
  for (const e of net.edges.values()) {
    if (e.k.tram === true) { inRoad(s, town, net, e); continue; }
    if (e.k.whole) { tube(s, town, net, e, of.get(e) || C.deck); continue; } const c = e.curve, L = c.len, hf = (u) => net.h(e, u), col = of.get(e) || C.side, o = { step: c.radius < 400 ? 1 : 6 }; strip(s, c, hf, 0, L, -0.93, 0.93, 0, C.metro, o); strip(s, c, hf, 0, L, -0.93, 0.93, -0.34, C.under, { n: [0, -1, 0], ...o }); for (const m of [-1, 1]) { strip(s, c, hf, 0, L, m * 0.46 - 0.3, m * 0.46 + 0.3, 0.02, C.slab, o); for (const l of [-0.17, 0.17]) strip(s, c, hf, 0, L, m * 0.46 + l - 0.03, m * 0.46 + l + 0.03, 0.07, C.track, o); }
    // The walls along the edge stop where another track joins.
    const near = [...net.edges.values()].filter((f) => f !== e && !f.k.whole && !f.k.tram && c.touches(f.curve, 1)), W = Math.max(1, Math.ceil(L)), gap = (u, l) => { c.at(u, p); const x = p.x - p.tz * l, z = p.z + p.tx * l, h = hf(u); return near.some((f) => { if (x < f.curve.x0 - 1 || x > f.curve.x1 + 1 || z < f.curve.z0 - 1 || z > f.curve.z1 + 1) return false; const q = f.curve.near(x, z); return q.d < 0.88 && q.s > 0.02 && q.s < f.curve.len - 0.02 && Math.abs(net.h(f, q.s) - h) < 1; }); };
    for (const m of [-1, 1]) for (let k = 0, from = 0; k <= W; k++) { const cutHere = k < W && near.length && gap((k + 0.5) * L / W, m * 0.95); if (k < W && !cutHere) continue; const a = from * L / W, b = k * L / W; from = k + 1; if (b - a < 0.01) continue; const t = o.step === 1 ? 1 : 6; wall(s, c, hf, a, b, m * 0.95, -0.34, 0.24, C.under, t); wall(s, c, hf, a, b, m * 0.965, -0.02, 0.12, col, t); wall(s, c, hf, a, b, m * 0.86, 0, 0.24, C.under, t); strip(s, c, hf, a, b, m * 0.86, m * 0.95, 0.24, C.metro, o); }
    const n = Math.max(1, Math.round(L / 6.5)); for (let k = 0; k <= n; k++) { const u = L * k / n; c.at(u, p); if (town.wet(p.x, p.z) > -99) { if ([...town.stops.values()].some((q) => !q.deep && !q.tram && Math.hypot(q.x - p.x, q.z - p.z) < 2.4) || fairway(town, p, hf(u))) continue; const j = town.roads.snap(p.x, p.z, 1, { lo: -COVER }), mid = j.edge && j.edge.kind === "avenue" && j.h > -0.3 && j.edge.curve.near(p.x, p.z).d < 0.35, node = j.node && j.node.arms.length > 1; if (node && !j.node.smooth) continue; if (!mid && !(j.node && j.node.smooth) && town.roads.front(p.x, p.z, 3, -COVER) && town.roads.front(p.x, p.z, 3, -COVER).d < 2) continue; const h = hf(u); s.box(p.x - 0.22, town.wet(p.x, p.z) > 0 ? -2.4 : 0, p.z - 0.22, p.x + 0.22, h - 0.5, p.z + 0.22, C.metro, C.under); s.box(p.x - 0.5, h - 0.6, p.z - 0.5, p.x + 0.5, h - 0.34, p.z + 0.5, C.metro, C.under); } }
  }
  // Where a line ends, trains change to the other track over a crossing just past the stop.
  for (const l of town.lines) if (l.tram && !l.loop) for (const [d0, d1] of [[l.first - 2.4, l.first + 2.8 + l.cross[0]], [l.last - 2.8 - l.cross[1], l.last + 2.4]]) for (const dir of [1, -1]) {
    const n = 14, A = {}, B = {}; for (let k = 0; k < n; k++) { const u = clamp(d0 + (d1 - d0) * k / n, 0, l.len), v = clamp(d0 + (d1 - d0) * (k + 1) / n, 0, l.len); if (v - u < 0.02) continue; town.along(l, u, A); town.along(l, v, B); const a = town.offset(l, u, dir), b = town.offset(l, v, dir), P = (o, q) => [o.x - o.tz * q, o.h + RAIL + 0.003, o.z + o.tx * q]; for (const m of [-0.16, 0.16]) s.face(P(A, a + m - 0.025), P(B, b + m - 0.025), P(B, b + m + 0.025), P(A, a + m + 0.025), C.rail, UP); }
  }
  for (const l of town.lines) if (!l.loop && !l.tram) for (const [dir, d0, w] of [[1, l.first + 3, l.cross[0]], [-1, l.last - 3, l.cross[1]]]) { const n = 12, A = {}, B = {}; for (let k = 0; k < n; k++) { const u = d0 + dir * w * k / n, v = d0 + dir * w * (k + 1) / n; town.along(l, u, A); town.along(l, v, B); const a = 0.46 * town.side(l, u, dir), b = 0.46 * town.side(l, v, dir), P = (o, q, y) => [o.x - o.tz * q, o.h + y, o.z + o.tx * q]; s.face(P(A, a - 0.3, 0.021), P(B, b - 0.3, 0.021), P(B, b + 0.3, 0.021), P(A, a + 0.3, 0.021), C.slab, UP); for (const m of [-0.17, 0.17]) s.face(P(A, a + m - 0.03, 0.072), P(B, b + m - 0.03, 0.072), P(B, b + m + 0.03, 0.072), P(A, a + m + 0.03, 0.072), C.track, UP); } }
  return s.geometry();
}

/** Fields in rows, clearings in the wood. */
export function areaGeometry(town) {
  const s = new Sheet();
  for (const a of town.areas.values()) {
    const P = (u, v, y) => { const q = town.world(a, u, v); return [q[0], y, q[1]]; }, W = a.w / 2, D = a.d / 2, slab = (u0, v0, u1, v1, y, col) => s.face(P(u0, v0, y), P(u1, v0, y), P(u1, v1, y), P(u0, v1, y), col, UP);
    if (a.type === "wood") { slab(-W, -D, W, D, 0.018, C.wood); continue; }
    slab(-W, -D, W, D, 0.02, C.path); slab(-W + 0.35, -D + 0.35, W - 0.35, D - 0.35, 0.03, C.soil);
    // Strips of a crop each, along the long side; one field in four has just been ploughed.
    const long = a.w >= a.d, l = (long ? W : D) - 0.6, t = (long ? D : W) - 0.55, n = Math.max(2, Math.round(t * 2 / 0.72)), kinds = [[C.wheat, C.wheat2, 0.3], [C.green, C.green2, 0.22], [C.wheat, C.wheat2, 0.34], [C.tilled, C.soil2, 0.09], [C.green2, C.green, 0.3], [C.lavender, C.green2, 0.26]], k = kinds[a.v % kinds.length], dir = long ? [Math.sin(a.a), 0, Math.cos(a.a)] : [Math.cos(a.a), 0, -Math.sin(a.a)];
    for (let i = 0; i < n; i++) { const m = -t + (i + 0.5) * 2 * t / n, w = t / n * 0.72, Q = (u, v, y) => (long ? P(u, v, y) : P(v, u, y)), y = 0.03 + k[2]; s.face(Q(-l, m - w * 0.6, y), Q(l, m - w * 0.6, y), Q(l, m + w * 0.6, y), Q(-l, m + w * 0.6, y), k[0], UP); for (const g of [-1, 1]) s.face(Q(-l, m + g * w * 0.6, y), Q(l, m + g * w * 0.6, y), Q(l, m + g * w, 0.03), Q(-l, m + g * w, 0.03), k[1], [dir[0] * g, 0.4, dir[2] * g]); }
  }
  return s.geometry();
}

/** The land: grass in two tones, the river with its banks, hills beyond the edge. */
const SOIL = Object.fromEntries(Object.entries({ forest: "#6b9450", fertile: "#a98a4c", ore: "#b5694c", oil: "#5c574f", stone: "#a5a59e", sand: "#e6d59c" }).map(([k, v]) => [k, lin(v)]));   // the ground, by what's in it
export function landGeometry(town) {
  const st = 4, OUT = 90, X = SIZE.x + OUT, Z = SIZE.z + OUT, nx = Math.round(2 * X / st), nz = Math.round(2 * Z / st), pos = new Float32Array((nx + 1) * (nz + 1) * 3), col = new Float32Array(pos.length), idx = [], n = noise2(5), n2 = noise2(9), c = new THREE.Color();
  const G = ["#93bd6b", "#83b05f", "#a5c37a", "#d8cb98", "#b9a978", "#7fa565", "#6f9760"].map(lin), cl = (v, a, b) => (v < a ? a : v > b ? b : v), H = (x, z) => { const w = cl((town.wet(x, z) + 1.5) / 3.4, 0, 1), out = Math.max(Math.abs(x) - SIZE.x, Math.abs(z) - SIZE.z, 0); let h = -1.8 * w * w * (3 - 2 * w); if (out > 4) { let free = 1; for (const g of town.gates) free = Math.min(free, cl((Math.abs(z - g.node.z) - 6) / 16, 0, 1) + (Math.sign(x) === Math.sign(g.node.x) && Math.abs(x) > SIZE.x ? 0 : 1)); free = Math.min(free, cl((Math.abs(z - (town.outRail ?? 1e4)) - 10) / 16, 0, 1) + (x < -SIZE.x ? 0 : 1)); h += cl((out - 4) / 40, 0, 1) * (5 + 9 * (n(x * 0.022, z * 0.022) + 0.5)) * Math.min(1, free) * (1 - w) * cl(-(town.wet(x, z) + 6) / 14, 0, 1); } return h; };
  for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const x = -X + i * st, z = -Z + j * st, k = (j * (nx + 1) + i) * 3, h = H(x, z), w = town.wet(x, z); pos[k] = x; pos[k + 1] = h; pos[k + 2] = z; c.copy(G[0]).lerp(G[1], cl(0.5 + n(x * 0.035, z * 0.035) * 0.9, 0, 1)).lerp(G[2], cl(n2(x * 0.11, z * 0.11) * 0.7, 0, 0.6)); if (w > -2.2) c.lerp(G[3], cl((w + 2.2) / 1.6, 0, 1)); if (w > 0.6) c.lerp(G[4], cl(w - 0.6, 0, 1)); if (town.soil && w < -2.2) { const [s, f] = town.earth(x, z); if (f > 0) c.lerp(SOIL[s], 0.78 * f); } if (h > 1) c.lerp(G[5], cl(h / 4, 0, 1)).lerp(G[6], cl(h / 12, 0, 1)); col[k] = c.r; col[k + 1] = c.g; col[k + 2] = c.b; }
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, d = a + nx + 1; idx.push(a, d, b, b, d, d + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); const nor = g.attributes.normal.array, Q = 28, out = [];
  // In squares, each with corners of its own: only those in sight are drawn.
  for (let J = 0; J < nz; J += Q) for (let I = 0; I < nx; I += Q) { const w = Math.min(Q, nx - I), h = Math.min(Q, nz - J), q = new THREE.BufferGeometry(), A = [pos, nor, col].map((a) => { const o = new Float32Array((w + 1) * (h + 1) * 3); for (let j = 0; j <= h; j++) o.set(a.subarray(((J + j) * (nx + 1) + I) * 3, ((J + j) * (nx + 1) + I + w + 1) * 3), j * (w + 1) * 3); return o; }), k = []; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = j * (w + 1) + i, d = a + w + 1; k.push(a, d, a + 1, a + 1, d, d + 1); } ["position", "normal", "color"].forEach((n, i) => q.setAttribute(n, new THREE.BufferAttribute(A[i], 3))); q.setIndex(k); out.push(q); }
  return { pieces: out, height: H };
}

/** Dashes round the squares of land that are yours. */
export function borderGeometry(town) {
  const s = new Sheet(), col = lin("#ffffff"), P = 50, W = 0.45; for (let k = 0; k < town.land.length; k++) {
    if (!town.land[k]) continue; const [x, z] = town.middle(k); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + dx * 2 * P, nz = z + dz * 2 * P; if (town.parcel(nx, nz) < 0 || town.owned(nx, nz)) continue; for (let u = -P + 1.5; u < P; u += 5) { const a = x + dx * P + dz * u, b = z + dz * P + dx * u, l = 1.5, U = dz ? l : W, V = dz ? W : l; s.face([a - U, 0.16, b - V], [a - U, 0.16, b + V], [a + U, 0.16, b + V], [a + U, 0.16, b - V], col, UP); } }
  } return s.geometry();
}
/** The plan under your finger: its width in one colour, a little above the ground. */
export function planGeometry(curve, half, h0, h1, ok, one = false) { const s = new Sheet(), L = curve.len, hf = (u) => h0 + (h1 - h0) * u / L, col = lin(ok ? h0 + h1 < -0.5 ? "#8fd0ff" : "#ffffff" : "#ff4a3d"); strip(s, curve, hf, 0, L, -half, half, 0.3, col); if (Math.abs(h0) + Math.abs(h1) > 0.5) for (const l of [-half, half]) wall(s, curve, hf, 0, L, l, (q) => (q > 0 ? 0 : q), 0.3, col); if (one) arrows(s, curve, hf, 0.5, L - 0.5, [0], 0.34, 2.6, C.bay); return s.geometry(); }
/** The stretch of road or track you're about to change, with arrows where it's one way. */
export function stretchGeometry(net, list) {
  const s = new Sheet(), col = lin("#ffd23a"), edge = lin("#fff6d8"); for (const [e] of list) { const c = e.curve, hf = (u) => net.h(e, u), k = (net.name === "metro" ? 0.95 : e.k.half) + 0.08; strip(s, c, hf, 0, c.len, -k, k, 0.24, col); for (const m of [-1, 1]) { strip(s, c, hf, 0, c.len, m * k, m * (k + 0.22), 0.26, edge); wall(s, c, hf, 0, c.len, m * (k + 0.22), 0, 0.26, edge); } if (e.one) arrows(s, c, hf, 1, c.len - 1, [0], 0.3, 2.6, C.asphalt); } return s.geometry();
}
/** Where the ground is open (quads of [x, z] × 4), as a sheet that is never seen itself. */
export function holeGeometry(list) { const g = new THREE.BufferGeometry(), a = new Float32Array(list.length * 18); list.forEach((q, i) => { [0, 1, 2, 0, 2, 3].forEach((k, j) => { a[i * 18 + j * 3] = q[k * 2]; a[i * 18 + j * 3 + 2] = q[k * 2 + 1]; }); }); g.setAttribute("position", new THREE.BufferAttribute(a, 3)); return g; }
/** The black inside the mouths of tunnels. */
export function darkGeometry(list) { const g = new THREE.BufferGeometry(), a = new Float32Array(list.length * 18); list.forEach((q, i) => [0, 1, 2, 0, 2, 3].forEach((k, j) => a.set(q.slice(k * 3, k * 3 + 3), i * 18 + j * 3))); g.setAttribute("position", new THREE.BufferAttribute(a, 3)); return g; }
/** The map on the floor of a level under the ground, to know where you are: what stands above, the river and the streets. */
export function floorGeometry(town, streets) {
  const s = new Sheet(), lot = lin("#4a5561"), big = lin("#566374"), way = lin("#3c4650"), wet = lin("#27506b"), q = town.river; if (q) strip(s, q.curve, () => 0, 0, q.curve.len, -q.half, q.half, 0, wet, { step: 4 });
  if (streets) for (const e of town.roads.edges.values()) if (Math.abs(town.roads.h(e, e.curve.len / 2)) < 1.4) strip(s, e.curve, () => 0, 0, e.curve.len, -e.k.asph, e.k.asph, 0, way);
  const put = (r, col, k = 0.92) => { const P = (u, v) => { const [x, z] = town.world(r, u * r.w * k / 2, v * r.d * k / 2); return [x, 0, z]; }; s.face(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), col, UP); }; for (const l of town.lots.values()) put(l, l.w > 6 ? big : lot); for (const st of town.stations.values()) if (!st.world) put(st.rect, lot, 1); return s.geometry();
}
export { turnOf };
