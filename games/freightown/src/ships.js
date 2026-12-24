// Freightown: the river as a road. Where a container terminal can stand, which way ships can reach it, and the ships
// themselves: one for every terminal. It sails up the river, comes alongside, unloads, loads what waits in the yard, and
// sails off. When it can't go on because a bridge is too low, it backs away from the quay, turns round and goes back.
//
// A ship's place on the river is s (along the river's curve) and a distance beside its middle; near its terminal that
// goes over smoothly into its place at the quay. Every load in its hold is one container you can see. No browser here.
import { COVER } from "./net.js";

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), soft = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
/** A terminal: w along the road, and from `min` to `max` deep, whatever it takes to reach the water. */
export const PORT = { w: 30, min: 22, max: 33 };
/** len, wide: its size. bays × rows × tiers containers fit in it. least: with fewer than this it waits at the quay.
 *  rate: loads a second over the quay. air: how high it stands above the ground beside it: lower bridges stop it. */
export const SHIP = { len: 18.6, wide: 4.1, bays: 6, rows: 4, tiers: 3, hold: 72, least: 12, stay: 100, rate: 0.9, fast: 6, air: 2.3, brings: 22 };
const BEND = 30, LANE = 2.3, GAP = 1.6, OFF = 0.3;        // from how far it steers for the quay; how far it keeps right; from where it's pulled to the quay; its place off the wall

/** Where the container with number j stands in the hold: [bay, row, tier, which crane]. Each crane fills its own half. */
export function stowage(j) { const crane = j % 2, m = j >> 1, q = m % 12; return [crane * 3 + Math.floor(q / 4), q % 4, Math.floor(m / 12), crane]; }

export class Ships {
  constructor(town) { this.town = town; this.list = []; }

  // ---- Terminals and bridges ---------------------------------------------------------------------------------------------
  /** All terminals. Known until something is built or cleared. */
  get ports() { const t = this.town; if (this.ver !== t.ver || this.n !== t.lots.size) { this.ver = t.ver; this.n = t.lots.size; this.all = [...t.lots.values()].filter((l) => l.kind === "port"); for (const l of this.all) l.berth = this.berthOf(l); } return this.all; }
  /** The water in front of the quay that a ship needs. */
  berthOf(r) { const d = SHIP.wide + 0.6, [x, z] = this.town.world(r, 0, -r.d / 2 - OFF / 2 - d / 2); return { x, z, a: r.a, w: SHIP.len + 2.4, d }; }
  /** Where along the river a bridge lies too low for a ship. */
  get low() {
    const t = this.town, k = [t.roads, t.rails, t.metro].map((n) => n.ver).join(); if (this.lowKey === k && this.lowOf === t.river) return this.lows; this.lowKey = k; this.lowOf = t.river; this.lows = [];
    if (t.river) for (const net of [t.roads, t.rails, t.metro]) for (const e of net.edges.values()) if (e.k.tram !== true) for (const [s, u] of e.curve.crossings(t.river.curve)) { const h = net.h(e, s); if (h > -COVER && h < SHIP.air + 0.3) this.lows.push(u); } return this.lows;
  }
  /** Can a ship get from place s on the river to its beginning, and to its end? */
  open(s) { return [!this.low.some((q) => q < s), !this.low.some((q) => q > s)]; }
  /** Can ships reach this terminal? */
  reached(l) { const q = this.quay(l); return !!q && this.open(q.s).some((o) => o); }
  /** A terminal's place on the river: s, how far beside the middle a ship lies there, and how much the quay turns from it. */
  quay(l) {
    const t = this.town; if (!t.river) return null; if (l.quayAt && l.quayAt.x === l.x && l.quayAt.z === l.z) return l.quayAt; const [x, z] = t.world(l, 0, -l.d / 2 - OFF - SHIP.wide / 2), q = t.river.curve.near(x, z), o = t.river.curve.at(q.s);
    let da = l.a + Math.PI / 2 - Math.atan2(o.tx, o.tz); da = Math.atan(Math.tan(da)); return (l.quayAt = { x: l.x, z: l.z, s: q.s, lat: q.side * q.d, da });
  }

  /** Where a terminal would come, for a tap at (x, z): between a road and the river that runs along it. */
  spot(x, z) {
    const t = this.town, E = []; if (!t.river) return null;
    for (const e of t.roads.edges.values()) { const c = e.curve, R = PORT.max + 8; if (!e.k.front || x < c.x0 - R || x > c.x1 + R || z < c.z0 - R || z > c.z1 + R) continue; const q = c.near(x, z); if (q.d < R && Math.abs(t.roads.h(e, q.s)) < 0.3) E.push({ e, ...q }); } if (!E.length) return null; E.sort((a, b) => a.d - b.d); let best = null;
    for (const f of E.slice(0, 5)) for (const side of [f.side, -f.side]) for (const by of [0, 2, -2, 4, -4, 7, -7, 11, -11]) { const r = this.beside(f.e, f.s + by, side); if (!r) continue; if (r.ok) return r; if (!best || (best.why === "shore" && r.why !== "shore")) best = r; } return best;
  }
  beside(e, s, side) {
    const t = this.town, c = e.curve; if (s < e.ta * 0.5 || s > c.len - e.tb * 0.5) return null; const o = c.at(s), nx = -o.tz * side, nz = o.tx * side, k = e.k.half + 0.06; let lo = 99, hi = 0;
    for (let u = -PORT.w / 2; u <= PORT.w / 2; u += 2.5) { let q = 4; while (q < PORT.max + 3 && t.wet(o.x + o.tx * u + nx * (k + q), o.z + o.tz * u + nz * (k + q)) < -0.1) q += 0.5; lo = Math.min(lo, q); hi = Math.max(hi, q); }
    const d = clamp(hi + 0.3, 14, PORT.max), r = { x: o.x + nx * (k + d / 2), z: o.z + nz * (k + d / 2), a: Math.atan2(-nx, -nz), w: PORT.w, d, e, s, s0: s, side, gap: 0, quay: true }, no = (why) => ({ ...r, ok: false, why }); r.berth = this.berthOf(r);
    if (hi - lo > 7.5 || hi + 0.3 < PORT.min || hi + 0.3 > PORT.max) return no("shore"); for (const u of [-1, -0.5, 0, 0.5, 1]) for (const v of [-0.5, 1.1]) if (t.wet(...t.world(r.berth, u * SHIP.len / 2, -v * r.berth.d)) < 0.5) return no("shore");
    if (!t.fits(r)) return no(t.corners(r).some(([x, z]) => !t.inside(x, z, 2)) ? "edge" : "taken"); for (const q of t.near2(r.berth.x, r.berth.z, 12)) if (t.overlap(r.berth, q)) return no("taken");
    for (const net of [t.roads, t.rails, t.metro]) for (const f of net.edges.values()) { const g = f.curve; if (f.k.tram === true || r.berth.x < g.x0 - 14 || r.berth.x > g.x1 + 14 || r.berth.z < g.z0 - 14 || r.berth.z > g.z1 + 14) continue; for (let i = 0; i <= g.n; i++) if (net.h(f, i * g.ds) > -COVER && t.away(r.berth, g.x[i], g.z[i]) < f.k.half + 0.5) return no("taken"); }
    return this.reached(r) ? { ...r, ok: true } : no("bridge");
  }

  // ---- Sailing ---------------------------------------------------------------------------------------------------------------
  at(l) { return this.list.find((q) => q.port === l.id); }
  /** A new ship for a terminal. With a hold it lies at the quay already (from a save, or in the finished city). */
  add(l, cargo = null) { const [a, b] = this.open(this.quay(l).s), q = { port: l.id, phase: cargo ? "load" : "away", t: cargo ? 10 : 5, s: this.quay(l).s, dir: a ? 1 : b ? -1 : 1, v: 0, moor: cargo ? 1 : 0, turn: 0, cargo: cargo || [], keep: 0, n: 0, work: 0, go: 0, tint: Math.floor(this.town.rand() * 5) }; this.list.push(q); this.pose(q, l); return q; }
  step(dt) {
    const t = this.town, P = this.ports; if (!P.length) { if (this.list.length) this.list = []; return; } this.list = this.list.filter((q) => P.some((l) => l.id === q.port));
    for (const l of P) { if (l.built < 1 || !this.quay(l)) continue; const q = this.at(l) || this.add(l); this.sail(q, l, dt); q.x0 = q.x; q.z0 = q.z; q.a0 = q.a; this.pose(q, l); }
  }
  sail(q, l, dt) {
    const t = this.town, b = this.quay(l), len = t.river.curve.len, left = (b.s - q.s) * q.dir; q.t += dt; q.go = 0;
    if (q.phase === "away") { if ((q.wait = (q.wait ?? 6) - dt) > 0) return; const [a, z] = this.open(b.s); if (!a && !z) return; q.dir = a && z ? (t.rand() < 0.5 ? 1 : -1) : a ? 1 : -1; q.s = q.dir > 0 ? 0 : len; q.v = SHIP.fast; q.tint = Math.floor(t.rand() * 5); q.cargo = []; q.keep = 0; for (let k = 0; t.brings.length && k < SHIP.brings; k++) q.cargo.push(t.brings[(k >> 2) % t.brings.length]); q.phase = "in"; }
    else if (q.phase === "in") { q.v = Math.min(q.v + 0.5 * dt, SHIP.fast, 0.3 + Math.sqrt(0.56 * Math.max(0, left))); const by = Math.min(Math.max(0, left), q.v * dt); q.s += by * q.dir; if (left - by < 0.02) { q.s = b.s; q.v = 0; q.phase = "moor"; } }
    else if (q.phase === "moor") { q.moor = Math.min(1, q.moor + dt / 5); if (q.moor === 1) { q.phase = q.cargo.length ? "unload" : "load"; q.t = 0; } }
    else if (q.phase === "unload" || q.phase === "load") this.work(q, l, dt);
    else if (q.phase === "cast") { q.moor = Math.max(0, q.moor - dt / 5); if (!q.moor) { const [a, z] = this.open(b.s); if (!a && !z) { q.moor = 0.01; return; } q.phase = (q.dir > 0 ? z : a) ? "out" : "back"; q.v = 0; } }
    else if (q.phase === "back") { const rest = BEND + 1 - left; q.v = Math.min(q.v + 0.4 * dt, 2.4, 0.2 + Math.sqrt(0.5 * Math.max(0, rest))); q.s -= Math.min(rest, q.v * dt) * q.dir; if (rest < 0.05) { q.phase = "turn"; q.turn = 0; } }
    else if (q.phase === "turn") { q.turn += dt / 12; if (q.turn >= 1) { q.turn = 0; q.dir = -q.dir; q.v = 0; q.phase = "out"; } }
    else if (q.phase === "out") { q.v = Math.min(q.v + 0.5 * dt, SHIP.fast); q.s += q.v * dt * q.dir; if (q.s <= 0 || q.s >= len) { q.phase = "away"; q.wait = 8 + t.rand() * 14; q.cargo = []; } }
  }
  /** Over the quay, one load at a time: first out, then in, what there's most of first. */
  work(q, l, dt) {
    const t = this.town; let put = q.phase === "unload" ? 0 : null; q.work += dt * SHIP.rate;
    if (put === 0) { const g = q.cargo[q.cargo.length - 1]; if (!g || (t.space(l, g) < 1 && q.t > 30)) { q.keep = q.cargo.length; q.phase = "load"; q.t = 0; return; } if (t.space(l, g) < 1) { q.work = Math.min(q.work, 0.99); return; } q.go = -1; if (q.work >= 1) { q.work--; q.n++; q.cargo.pop(); t.stow(l, g, 1); l.moved = (l.moved || 0) + 1; } return; }
    const loads = q.cargo.length - q.keep, most = {}; let g = null; if (q.cargo.length < SHIP.hold) for (const s of l.slots) if (s.g && s.n >= 1 && t.bySeaToo(s.g)) { most[s.g] = (most[s.g] || 0) + s.n; if (!g || most[s.g] > most[g]) g = s.g; }
    if (g) { q.go = 1; if (q.work >= 1) { q.work--; q.n++; t.take(l, g, 1); q.cargo.push(g); l.moved = (l.moved || 0) + 1; } } else q.work = Math.min(q.work, 0.99);
    if (q.cargo.length >= SHIP.hold || (q.t > SHIP.stay && loads >= SHIP.least)) this.leave(q, l);
  }
  /** Off it goes, and what's in its hold is sold. */
  leave(q, l) { const sum = {}; for (const g of q.cargo.slice(q.keep)) sum[g] = (sum[g] || 0) + 1; for (const g in sum) this.town.used(g, sum[g], q, "sea"); this.town.sailed(l, q); l.ships = (l.ships || 0) + 1; q.phase = "cast"; }
  /** Where it is and which way it points. */
  pose(q, l) {
    const b = this.quay(l), o = this.town.river.curve.at(q.s), d = (q.s - b.s) * q.dir, u = 1 - Math.abs(d) / BEND, k = soft(u), slope = u > 0 && u < 1 ? -Math.sign(d) * 6 * u * (1 - u) / BEND : 0, sw = soft(q.turn), lane = LANE * q.dir * (1 - 2 * sw), there = b.lat - Math.sign(b.lat) * GAP * (1 - soft(q.moor)), lat = lane + (there - lane) * k, dl = (there - lane) * slope;
    q.x = o.x - o.tz * lat; q.z = o.z + o.tx * lat; q.a = Math.atan2(o.tx * q.dir - o.tz * dl, o.tz * q.dir + o.tx * dl) + b.da * k + Math.PI * sw;
  }
}
