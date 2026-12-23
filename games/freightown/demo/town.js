// Freightown demo: the town on the free roads. Lots along a road at any angle, fields and woods you paint, stations made
// of pieces (tracks, storage), the metro, and cargo that is really made, driven, stored and used up. A sandbox: nothing
// costs money and nothing is saved. No browser here; view.js draws it, app.js lets you build.
import { Net, Curve, KINDS, HIGH, turnOf } from "./net.js";
import { Traffic } from "./traffic.js";
import { Trains, TRAIN, WAGONS, LOAD } from "./trains.js";
import { CONFIG as C } from "../src/config.js";
import { rng } from "../src/map.js";

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const SIZE = { x: 230, z: 170 };              // the land goes from -x to x and from -z to z
export const HEAP = 24;                               // loads in one piece of storage

// What can stand along a road. w: along it, d: deep. models: one of these. stock: what it takes in, and how much a minute.
const homes = ["house_a", "house_b", "house_c", "house_d", "house_e", "house_f"], blocks = ["town_a", "town_b", "town_c", "town_d"];
export const LOTS = {
  home: { w: 4.3, d: 5.7, models: homes, people: 6, grow: "flats" },
  flats: { w: 4.3, d: 5.7, models: blocks, people: 18 },
  tower: { w: 8.6, d: 8.6, models: ["tower_a", "tower_b", "tower_c", "tower_d"], people: 96 },
  sky: { w: 8.6, d: 8.6, models: ["sky_a", "sky_b", "sky_c"], people: 340 },
  shop: { w: 4.3, d: 4.8, models: ["shop_a", "shop_b", "shop_c", "shop_d", "shop2_a", "shop2_b", "shop2_c"], uses: { food: 2.4, furniture: 0.8 }, jobs: 5 },
  mall: { w: 8.6, d: 8.6, models: ["shop3_a", "shop3_b"], uses: { food: 7, furniture: 2, electronics: 1.6, cars: 1 }, jobs: 40, cap: 10 },
  office: { w: 4.3, d: 4.8, models: ["office2_a", "office2_b", "office_a", "office_b"], jobs: 28, uses: { furniture: 0.3 } },
  office3: { w: 8.6, d: 8.6, models: ["office3_a", "office3_b"], jobs: 150, uses: { furniture: 0.8, electronics: 0.8 } },
  office4: { w: 8.6, d: 8.6, models: ["office4_a", "office4_b", "office4_c"], jobs: 500, uses: { furniture: 1.4, electronics: 1.4 } },
  factory: { w: 8.6, d: 8.6, jobs: 12, trucks: 3 },
  farm: { w: 9, d: 8, models: ["farmyard"], makes: "grain", area: "field", trucks: 3, jobs: 4 },
  lumber: { w: 8.6, d: 8.6, models: ["lumber"], makes: "wood", area: "wood", trucks: 3, jobs: 5 },
  mine: { w: 8.6, d: 8.6, models: ["mine"], makes: "ore", rate: 6, trucks: 3, jobs: 8 },
  well: { w: 8.6, d: 8.6, models: ["well"], makes: "oil", rate: 5, trucks: 3, jobs: 4 },
  quarry: { w: 8.6, d: 8.6, models: ["quarry"], makes: "stone", rate: 6, trucks: 3, jobs: 6 },
  sandpit: { w: 8.6, d: 8.6, models: ["sandpit"], makes: "sand", rate: 6, trucks: 3, jobs: 6 },
  park: { w: 4.3, d: 4.3, models: ["park"] },
  school: { w: 8.6, d: 8.6, models: ["school"], jobs: 14 },
  clinic: { w: 8.6, d: 8.6, models: ["clinic"], jobs: 26 },
  airport: { w: 16.4, d: 16.4, models: ["airport"], jobs: 40, uses: { electronics: 5, furniture: 4, food: 5 }, cap: 16 },
};
export const RECIPES = C.recipes;                     // what a factory can make
const RECIPE_OF = Object.fromEntries(Object.entries(RECIPES).map(([g, r]) => [r.kind, g]));
export const STORE = { grain: "silo", oil: "tank", wood: "logs", planks: "logs", ore: "heap", stone: "heap", sand: "heap" };   // the rest comes in containers
// A station, seen from the road: the yard for trucks, the storage, the platform, then the tracks. In units from its front.
export const ST = { yard: 2.6, store: 3.4, plat: 1.3, first: 8.3, gap: 1.75, fan: 11, slot: 4.2 };
const IMPORTS = ["electronics", "cars", "furniture", "plastic", "glass"];

export class Town {
  constructor(seed = 7) {
    this.rand = rng(seed); this.roads = new Net("road"); this.rails = new Net("rail"); this.metro = new Net("metro"); this.nets = { road: this.roads, rail: this.rails, metro: this.metro };
    this.traffic = new Traffic(this.roads, this.rand); this.trains = new Trains(this.rails);
    this.lots = new Map(); this.areas = new Map(); this.stations = new Map(); this.stops = new Map(); this.lines = []; this.next = 1; this.ver = 1; this.time = 0; this.tick = 0; this.river = null;
    this.stats = { made: 0, used: 0, rail: 0, out: 0, rides: 0 }; this.moves = []; this.recent = []; this.events = []; this.gates = []; this.crossings = [];
  }

  // ---- The land ---------------------------------------------------------------------------------------------------------
  /** How far into the water a place is: above 0 is water. */
  wet(x, z) { if (!this.river) return -99; const q = this.river.curve.near(x, z); return this.river.half + Math.sin(q.s * 0.09) * 1.1 - q.d; }
  inside(x, z, pad = 0) { return Math.abs(x) < SIZE.x - pad && Math.abs(z) < SIZE.z - pad; }

  // ---- Rectangles at any angle: { x, z, a, w, d }. a turns the front (local +z) to the road ------------------------------------
  corners(r, pad = 0) { const c = Math.cos(r.a), s = Math.sin(r.a), w = r.w / 2 + pad, d = r.d / 2 + pad; return [[-w, -d], [w, -d], [w, d], [-w, d]].map(([u, v]) => [r.x + u * c + v * s, r.z - u * s + v * c]); }
  local(r, x, z) { const c = Math.cos(r.a), s = Math.sin(r.a), dx = x - r.x, dz = z - r.z; return [dx * c - dz * s, dx * s + dz * c]; }
  world(r, u, v) { const c = Math.cos(r.a), s = Math.sin(r.a); return [r.x + u * c + v * s, r.z - u * s + v * c]; }
  overlap(p, q, pad = -0.12) {
    if (Math.hypot(p.x - q.x, p.z - q.z) > (Math.hypot(p.w, p.d) + Math.hypot(q.w, q.d)) / 2) return false; const A = this.corners(p, pad), B = this.corners(q, pad);
    for (const a of [p.a, p.a + Math.PI / 2, q.a, q.a + Math.PI / 2]) { const x = Math.cos(a), z = -Math.sin(a), f = (P) => { let lo = 1e9, hi = -1e9; for (const [u, v] of P) { const k = u * x + v * z; if (k < lo) lo = k; if (k > hi) hi = k; } return [lo, hi]; }, [a0, a1] = f(A), [b0, b1] = f(B); if (a1 < b0 || b1 < a0) return false; }
    return true;
  }
  /** Everything that takes up ground, as rectangles. */
  *solids() { yield* this.lots.values(); yield* this.areas.values(); for (const s of this.stations.values()) yield s.rect; for (const s of this.stops.values()) if (s.plaza) yield s; }
  /** How far a point is from a rectangle; 0 inside. */
  away(r, x, z) { const [u, v] = this.local(r, x, z); return Math.hypot(Math.max(0, Math.abs(u) - r.w / 2), Math.max(0, Math.abs(v) - r.d / 2)); }
  /** Is a rectangle free of water, ways and other things? `not` is left out. */
  free(r, not = null) {
    for (const [x, z] of [...this.corners(r), [r.x, r.z]]) if (!this.inside(x, z, 2) || this.wet(x, z) > -1.2) return false;
    for (const o of this.solids()) if (o !== not && !(not && not.rect === o) && this.overlap(r, o)) return false;
    const R = Math.hypot(r.w, r.d) / 2;
    for (const net of [this.roads, this.rails, this.metro]) for (const e of net.edges.values()) {
      if (e.own && not && e.own === not.id) continue; const c = e.curve, h = net === this.metro ? 0.5 : e.k.half - 0.08; if (r.x < c.x0 - R - h || r.x > c.x1 + R + h || r.z < c.z0 - R - h || r.z > c.z1 + R + h) continue;
      const l = c.len, m = not && not.in ? [e.a === not.in || e.a === not.out, e.b === not.in || e.b === not.out] : [false, false];
      for (let i = 0; i <= c.n; i++) if (this.away(r, c.x[i], c.z[i]) < h && !(m[0] && i * c.ds < 2.6) && !(m[1] && l - i * c.ds < 2.6)) return false;
    }
    return true;
  }
  /** Is this the bit of new track that runs up to the end of a station's own? */
  mouth(r, plan, s, l) { for (const st of this.stations.values()) if (st.rect === r) { const own = (q) => q.node && (q.node.id === st.in || q.node.id === st.out); return (own(plan.a) && s < 2.6) || (own(plan.b) && l - s < 2.6); } return false; }
  /** Why a new way can't lie where a plan wants it (Net.plan asks this). */
  blocks(plan, K, hs) {
    const c = plan.curve, metro = K.net === "metro", h = metro ? 0.5 : K.half - 0.1; let shallow = null;
    for (let i = 0; i <= c.n; i++) { const x = c.x[i], z = c.z[i]; if (!this.inside(x, z, -0.5) && ![plan.a, plan.b].some((q) => q.node && (q.node.gate || [...this.stations.values()].some((s) => s.world && (s.in === q.node.id || s.out === q.node.id))))) return "edge"; for (const r of this.solids()) if (this.away(r, x, z) < h && !this.mouth(r, plan, i * c.ds, c.len)) return "taken"; }
    for (const net of [this.roads, this.rails, this.metro]) {
      if (net.name === K.net) continue;
      for (const e of net.edges.values()) for (const [s, t] of c.crossings(e.curve)) {
        const dh = Math.abs(hs(s) - net.h(e, t)); if (dh > 1.9) continue; if (metro || net === this.metro) return "low"; if (dh > 0.3 || hs(s) > 0.3) return "low"; if (K.fast || e.k.fast) return "fastrail"; if (e.own) return "taken";
        const o = c.at(s), v = e.curve.at(t); if (Math.abs(o.tx * v.tz - o.tz * v.tx) < 0.6) return "square"; const road = net === this.roads ? [e, t] : null; if (road && (t < e.ta + 1 || t > e.curve.len - e.tb - 1)) return "square"; plan.passes.push(s);
      }
      // Alongside: a track and a street keep apart.
      if (!metro && net !== this.metro) for (const e of net.edges.values()) { if (!c.touches(e.curve, 3)) continue; const cr = c.crossings(e.curve).map((q) => q[0]); for (let i = 0; i <= c.n; i += 2) { const s = i * c.ds; if (cr.some((q) => Math.abs(q - s) < 5)) continue; const f = e.curve.near(c.x[i], c.z[i]); if (f.d < (K.half + e.k.half) * 0.92 && Math.abs(hs(s) - net.h(e, f.s)) < 1.9) return "taken"; } }
    }
    for (const s of this.stops.values()) if (!metro && s.plaza) { shallow = shallow || null; }
    return shallow;
  }

  // ---- Roads, rails, metro track --------------------------------------------------------------------------------------------------
  plan(kind, path, o = {}) { const net = this.nets[KINDS[kind].net]; if (kind === "metro") o = { ...o, high: HIGH, ...this.follow(path) }; return net.plan(kind, path, { ...o, world: this }); }
  /** Metro track drawn from one place on an avenue to another keeps to the middle of it. */
  follow(path) { const a = this.metro.snap(...path[0], 2.2), b = this.metro.snap(...path[path.length - 1], 2.2), p = this.roads.snap(a.x, a.z, 1.6), q = this.roads.snap(b.x, b.z, 1.6); for (const e of this.roads.edges.values()) { const s = p.edge === e ? p.s : p.node && (p.node.id === e.a ? 0 : p.node.id === e.b ? e.curve.len : null), t = q.edge === e ? q.s : q.node && (q.node.id === e.a ? 0 : q.node.id === e.b ? e.curve.len : null); if (typeof s !== "number" || typeof t !== "number" || Math.abs(s - t) < 3) continue; const c = e.curve.sub(Math.min(s, t), Math.max(s, t)); return { curve: s < t ? c : new Curve([...c.p].reverse()) }; } return {}; }
  lay(plan) { const made = this.nets[KINDS[plan.kind].net].build(plan); this.changed(); return made; }
  /** Makes a street an avenue, or the other way round. Lots along it move over. */
  convert(e, kind) {
    if (!e.k.front || !KINDS[kind].front || e.kind === kind) return false; const K = KINDS[kind], dw = K.half - e.k.half, mine = [...this.lots.values()].filter((l) => l.e === e), moved = mine.map((l) => ({ ...l, x: l.x - Math.sin(l.a) * dw, z: l.z - Math.cos(l.a) * dw })), old = [e.kind, e.k];
    if (dw > 0) { for (const r of this.solids()) if (!mine.includes(r)) { for (let i = 0; i <= e.curve.n; i++) if (this.away(r, e.curve.x[i], e.curve.z[i]) < K.half - 0.15) return false; if (moved.some((m) => this.overlap(m, r))) return false; } for (const s of this.rails.edges.values()) for (let i = 0; i <= s.curve.n; i++) if (moved.some((m) => this.away(m, s.curve.x[i], s.curve.z[i]) < 0.7)) return false; for (const o of this.roads.edges.values()) if (o !== e) for (let i = 0; i <= o.curve.n; i += 1) if (moved.some((m) => this.away(m, o.curve.x[i], o.curve.z[i]) < o.k.half - 0.2)) return false; }
    e.kind = kind; e.k = K; mine.forEach((l, i) => { l.x = moved[i].x; l.z = moved[i].z; }); this.roads.ver++; this.roads.refresh(); void old; this.changed(); return true;
  }
  /** After ways or lots changed: who stands along what, crossings, lines, and everything on the road goes on. */
  changed() {
    this.ver++; for (const l of this.lots.values()) this.settle(l); for (const s of this.stations.values()) this.settle(s);
    this.crossings = []; for (const r of this.roads.edges.values()) for (const t of this.rails.edges.values()) for (const [s, u] of r.curve.crossings(t.curve)) if (Math.abs(this.roads.h(r, s) - this.rails.h(t, u)) < 1) this.crossings.push({ road: r, s, rail: t, t: u, shut: false });
    const T = this.traffic; T.crossings = this.crossings; T.reset(); this.lost(T.rehome((d) => { const o = d.gate ? this.gates.find((g) => g.gate === d.gate) : this.lots.get(d.id) || this.stations.get(d.id); return o && o.e && this.roads.edges.has(o.e.id) ? this.door(o) : null; })); this.trains.reset(); this.fixTrains(); this.fixMetro();
  }
  /** Finds the road in front of a lot. */
  settle(l) { const [x, z] = l.rect ? this.world(l.rect, 0, l.rect.d / 2) : this.world(l, 0, l.d / 2); l.e = null; for (const e of this.roads.edges.values()) { if (!e.k.front) continue; const c = e.curve, r = 5; if (x < c.x0 - r || x > c.x1 + r || z < c.z0 - r || z > c.z1 + r) continue; const q = c.near(x, z); if (q.d < e.k.half + 0.9 && Math.abs(this.roads.h(e, q.s)) < 0.4 && (!l.e || q.d - e.k.half < l.gap)) { l.e = e; l.s = clamp(q.s, e.ta + 0.6, Math.max(e.ta + 0.6, e.curve.len - e.tb - 0.6)); l.gap = q.d - e.k.half; } } }
  /** Where vehicles go in: at the front, nose to the building. */
  door(l) { if (l.gate) return l; const r = l.rect || l, k = l.rect ? (this.rand() - 0.5) * (r.w - 2 * ST.fan - 3) : r.w > 6 ? r.w * 0.28 : r.w * 0.3, [x, z] = this.world(r, k, r.d / 2 - (l.rect ? 1.4 : r.w > 6 ? 1.3 : 0.75)), q = l.e.curve.near(...this.world(r, k, r.d / 2)); return { id: l.id, e: l.e, s: clamp(q.s, l.e.ta + 0.3, Math.max(l.e.ta + 0.3, l.e.curve.len - l.e.tb - 0.3)), x, z, a: r.a + Math.PI }; }
  gate(net, x, z, dx, dz, kind) { const n = net.node(x, z, 0, { gate: true }); if (net === this.roads) this.gates.push({ gate: n.id, node: n, kind }); return n; }

  // ---- Lots -------------------------------------------------------------------------------------------------------------------------
  /** Where a lot of a kind would come, near a point. */
  spot(kind, x, z, w = LOTS[kind].w, d = LOTS[kind].d) {
    const f = this.roads.front(x, z, d + 6); if (!f || Math.abs(this.roads.h(f.e, f.s)) > 0.3) return null; const e = f.e, side = f.side, c = e.curve, tries = [], a = e.ta + 0.2, n = Math.max(1, Math.floor((c.len - e.ta - e.tb - 0.4) / 4.3)), pad = Math.max(0, (c.len - e.ta - e.tb - 0.4 - n * 4.3) / 2), g = (f.s - a - pad - w / 2) / 4.3;
    const put = (s) => { const o = c.at(clamp(s, w * 0.3, c.len - w * 0.3)), nx = -o.tz * side, nz = o.tx * side, k = e.k.half + d / 2 + 0.06; return { x: o.x + nx * k, z: o.z + nz * k, a: Math.atan2(-nx, -nz), w, d, e, s, gap: 0 }; };
    for (const l of this.lots.values()) if (l.e === e && Math.sign(c.near(l.x, l.z).side) === side) for (const m of [-1, 1]) { const s = l.s0 + m * (l.w + w) / 2 * 1.002; if (Math.abs(s - f.s) < w * 0.75) tries.push(s); }
    tries.push(a + pad + w / 2 + Math.round(g) * 4.3, f.s); tries.sort((p, q) => Math.abs(p - f.s) - Math.abs(q - f.s)); let best = null;
    for (const s of tries) { const r = put(s); r.s0 = s; if (s > e.ta * 0.5 && s < c.len - e.tb * 0.5 && this.free(r)) return { ...r, ok: true }; best = best || r; } return { ...best, ok: false };
  }
  put(kind, spot, more = {}) {
    const K = LOTS[kind], l = { ...spot, id: this.next++, kind, built: 0, age: 0, v: Math.floor(this.rand() * 1000), stock: {}, coming: {}, out: 0, busy: 0, prog: 0, made: 0, seen: 0, ...more }; delete l.ok;
    if (kind === "factory") { l.make = l.make || this.wanted(); l.model = RECIPES[l.make].kind; } else l.model = l.model || K.models[l.v % K.models.length]; this.lots.set(l.id, l); this.settle(l); if (K.area) this.workLand(l); for (const a of this.areas.values()) a.of = this.owner(a); for (const f of this.lots.values()) if (LOTS[f.kind].area) this.workLand(f); this.ver++; return l;
  }
  /** What a new factory makes, when nobody says: what there's most of nearby without a use. */
  wanted() { const made = {}; for (const l of this.lots.values()) { const g = this.makes(l); if (g) made[g] = (made[g] || 0) + 1; if (l.kind === "factory") for (const i in RECIPES[l.make].in) made[i] = (made[i] || 0) - 1; } let best = "planks", top = -9; for (const g in RECIPES) { const v = Math.min(...Object.keys(RECIPES[g].in).map((i) => made[i] || 0)) - 0.5 * [...this.lots.values()].filter((l) => l.make === g).length; if (v > top) { top = v; best = g; } } return best; }
  makes(l) { return l.make || LOTS[l.kind].makes; }
  setMake(l, g) { l.make = g; l.model = RECIPES[g].kind; l.stock = {}; l.out = 0; l.prog = 0; this.ver++; }

  // ---- Fields and woods -------------------------------------------------------------------------------------------------------------------
  /** A piece of land between two corners, squared up with the farm or the road next to it. */
  areaSpot(type, a, b) {
    const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2; let turn = 0, top = 34; for (const l of this.lots.values()) if (LOTS[l.kind].area === type) { const d = Math.hypot(l.x - mx, l.z - mz); if (d < top) { top = d; turn = l.a; } } if (top === 34) { const f = this.roads.front(mx, mz, 30); if (f) { const o = f.e.curve.at(f.s); turn = Math.atan2(o.tz, -o.tx); } }
    const c = Math.cos(turn), s = Math.sin(turn), dx = b[0] - a[0], dz = b[1] - a[1], r = { x: mx, z: mz, a: turn, w: Math.abs(dx * c - dz * s), d: Math.abs(dx * s + dz * c), type }; r.ok = r.w >= 4 && r.d >= 4 && r.w <= 60 && r.d <= 60 && this.free(r); r.small = r.w < 4 || r.d < 4; return r;
  }
  putArea(r) { const a = { x: r.x, z: r.z, a: r.a, w: r.w, d: r.d, type: r.type, id: this.next++, v: Math.floor(this.rand() * 1000), grow: this.rand() }; this.areas.set(a.id, a); a.of = this.owner(a); for (const l of this.lots.values()) if (LOTS[l.kind].area) this.workLand(l); this.ver++; return a; }
  /** The farm (or lumber camp) that works a piece of land: the nearest, within reach. */
  owner(a) { let best = 0, d = 46; for (const l of this.lots.values()) if (LOTS[l.kind].area === a.type) { const q = this.away(a, l.x, l.z); if (q < d) { d = q; best = l.id; } } return best; }
  workLand(l) { let m = 0; for (const a of this.areas.values()) if (a.of === l.id) m += a.w * a.d; l.land = m; }

  // ---- Stations -----------------------------------------------------------------------------------------------------------------------------
  /** Where a station would come: along the road, tracks at the back. `n` tracks. */
  stationSpot(x, z, n = 2, len = TRAIN + 4.6) { const d = ST.first + (n - 1) * ST.gap + 1.1, w = len + 2 * ST.fan, s = this.spot("factory", x, z, w, d); if (!s) return null; return { ...s, n, len }; }
  putStation(s, more = {}) {
    const st = { id: this.next++, rect: { x: s.x, z: s.z, a: s.a, w: s.w, d: s.d }, n: s.n, len: s.len, slots: [], coming: {}, busy: 0, moved: 0, name: more.name || null, world: false, ...more }; this.stations.set(st.id, st); this.tracksOf(st); for (let k = 0; k < (more.yards ?? 2); k++) this.addYard(st, true); this.changed(); return st;
  }
  most(st) { return Math.floor(st.len / ST.slot); }
  /** The tracks: a fan from one switch at each end. The ends stay where they are when tracks are added at the back. */
  tracksOf(st) {
    const r = st.rect, f = r.d / 2, y = (k) => f - ST.first - k * ST.gap, L = st.len / 2, P = (u, v) => this.world(r, u, v), R = this.rails; if (!st.tracks) { const [ax, az] = P(-L - ST.fan, y(0)), [bx, bz] = P(L + ST.fan, y(0)); st.in = R.node(ax, az, 0).id; st.out = R.node(bx, bz, 0).id; st.tracks = []; }
    const a = R.nodes.get(st.in), b = R.nodes.get(st.out); for (let k = st.tracks.length; k < st.n; k++) st.tracks.push(R.edge("rail", a, b, fan([a.x, a.z], P(-L, y(k)), P(L, y(k)), [b.x, b.z]), { own: st.id })); R.refresh();
  }
  /** What a station would take up with one more track. */
  grown(st) { const r = st.rect, d = r.d + ST.gap, [x, z] = this.world(r, 0, -ST.gap / 2); return { x, z, a: r.a, w: r.w, d }; }
  addTrack(st) { if (st.n >= 8) return false; const g = this.grown(st); if (!st.world && !this.free(g, st)) return false; st.rect = g; st.n++; this.tracksOf(st); this.changed(); return true; }
  addYard(st, quiet = false) { if (st.slots.length >= this.most(st)) return false; st.slots.push({ g: null, n: 0 }); if (!quiet) this.ver++; return true; }
  room(st, g) { if (st.world) return 60; let r = 0; const most = this.wants(st, g) > 0 ? Math.max(1, st.slots.length >> 1) : 1; let own = 0, free = 0; for (const s of st.slots) if (s.g === g) { own++; r += HEAP - s.n; } else if (!s.g) free++; r += HEAP * Math.min(free, Math.max(0, most - own)); return r - Object.entries(st.coming).reduce((a, [k, n]) => a + (k === g ? n : 0), 0); }
  has(st, g) { let n = 0; for (const s of st.slots) if (s.g === g) n += s.n; return n; }
  stow(st, g, n) { for (const s of [...st.slots].sort((a, b) => (b.g === g) - (a.g === g) || b.n - a.n)) { if (n <= 0) break; if (s.g !== g && s.g) continue; const k = Math.min(n, HEAP - s.n); if (k > 0) { s.g = g; s.n += k; n -= k; } } return n; }
  take(st, g, n) { let got = 0; for (const s of [...st.slots].sort((a, b) => a.n - b.n)) { if (s.g !== g || got >= n) continue; const k = Math.min(n - got, s.n); s.n -= k; got += k; if (!s.n) s.g = null; } return got; }
  joined(a, b) { return a !== b && this.trains.dist(a, b) < Infinity; }

  /** Trains come by themselves: as many as the tracks can handle, always with some track left to pass on. */
  fixTrains() {
    const T = this.trains, sts = [...this.stations.values()], seen = new Set(); for (const t of [...T.list]) { const ok = this.stations.has(t.at) && t.trail.every(([e]) => this.rails.edges.get(e.id) === e) && (!t.to || this.stations.has(t.to)); if (!ok) T.remove(t); }
    for (const s of sts) {
      if (seen.has(s)) continue; const net = sts.filter((o) => o === s || this.joined(s, o)); for (const o of net) seen.add(o); const have = T.list.filter((t) => net.some((o) => o.id === t.at)), tracks = net.reduce((a, o) => a + o.n, 0), want = net.length < 2 ? 0 : clamp(Math.floor(tracks * 0.55), 1, 9);
      for (let k = have.length; k < want; k++) { const o = [...net].sort((a, b) => T.spots(b).length - T.spots(a).length)[0]; if (T.spots(o).length < 1) break; T.add(o); } for (let k = have.length; k > want; k--) { const t = have.find((o) => o.state === "stop" && T.list.includes(o)); if (t) T.remove(t); }
    }
  }
  loadOf(t) { return t.cargo.reduce((a, c) => a + (c ? c.n : 0), 0); }
  /** What waits at `st` that another station wants, or the world does: [good, how much] in order of how much there is. */
  bound(st, to) { const out = []; if (st.world) { for (const g of IMPORTS) { const n = Math.min(10, this.wants(to, g)); if (n > 1) out.push([g, n]); } return out; } const all = {}; for (const s of st.slots) if (s.g) all[s.g] = (all[s.g] || 0) + s.n; for (const g in all) { const here = this.wants(st, g), n = Math.floor(all[g]) - (to.world ? 0 : 0); if (n < 1) continue; if (to.world) { if (here > 4 || this.elsewhere(st, g)) continue; out.push([g, n]); } else if (this.wants(to, g) > here && this.room(to, g) > 3) out.push([g, Math.min(n, this.room(to, g))]); } return out.sort((a, b) => b[1] - a[1]); }
  elsewhere(st, g) { for (const o of this.stations.values()) if (o !== st && !o.world && this.joined(st, o) && this.wants(o, g) > 6 && this.room(o, g) > 6) return true; return false; }
  /** Loads of a good that places near a station still want. */
  wants(st, g) { if (st.world) return 0; const k = st.id + g, m = this.wantMemo ||= new Map(), o = m.get(k); if (o && this.time - o[0] < 4) return o[1]; let n = 0; if (st.e) for (const l of this.lots.values()) { const c = this.needs(l, g); if (c > 0 && l.e && Math.hypot(l.x - st.rect.x, l.z - st.rect.z) < 200 && this.traffic.time2(st.e, st.s, l.e, l.s) < 58) n += c; } m.set(k, [this.time, n]); return n; }
  runTrains(dt) {
    const T = this.trains;
    for (const t of T.step(dt)) this.events.push({ type: "train", t });
    for (const t of T.list) {
      if (t.state !== "stop") continue; const st = this.stations.get(t.at); if (!st) continue; t.work = (t.work || 0) - dt; if (t.work > 0) continue; t.work = 0.32;
      // One load at a time: first out, then in.
      const w = t.cargo.findIndex((c) => c && c.at !== st.id); if (w >= 0) { const c = t.cargo[w]; if (st.world || !this.stow(st, c.g, 1)) { c.n--; st.moved++; this.stats.rail++; this.moves.push([this.time, 1]); if (st.world) this.used(c.g, 1, true); if (c.n <= 0) t.cargo[w] = null; } else if (t.time > 40) t.cargo[w] = null; continue; }
      if (t.time < 2.5) continue; if (!t.aim) { let best = null, top = 0.5; for (const o of this.stations.values()) { if (!this.joined(st, o) || !T.spots(o).length) continue; const b = this.bound(st, o), n = b.reduce((a, q) => a + q[1], 0) + (o.world ? 0 : 0.6 + this.pull(o) * 0.8) + (st.world ? 6 : 0); if (n > top) { top = n; best = o; } } if (!best && t.time > 14) { const go = [...this.stations.values()].filter((o) => this.joined(st, o) && T.spots(o).length); best = go[Math.floor(this.rand() * go.length)] || null; } if (!best) continue; t.aim = best.id; t.since = t.time; }
      const to = this.stations.get(t.aim); if (!to || !this.joined(st, to)) { t.aim = null; continue; }
      const full = t.cargo.every((c) => c && c.n >= LOAD); if (!full && t.time - t.since < 22) { const b = this.bound(st, to).filter(([g]) => t.cargo.some((c) => !c || (c.g === g && c.n < LOAD))); if (b.length) { const [g] = b[0], got = st.world ? 1 : this.take(st, g, 1); if (got) { let k = t.cargo.findIndex((c) => c && c.g === g && c.n < LOAD); if (k < 0) { k = t.cargo.findIndex((c) => !c); t.cargo[k] = { g, n: 0, at: st.id }; } t.cargo[k].n += got; } continue; } if (t.time - t.since < 5 && this.loadOf(t)) continue; }
      if (T.go(t, st, to)) { t.aim = null; t.time = 0; this.events.push({ type: "depart", t }); } else if (t.time - t.since > 30) t.aim = null;
    }
    for (const c of this.crossings) { c.shut = false; for (const t of T.list) for (const [e, dir, at] of t.trail) if (e === c.rail) { const p = at + (dir > 0 ? c.t : e.curve.len - c.t); if (t.head > p - (t.v > 0.2 ? 13 : 1) && t.head - TRAIN < p + 1) c.shut = true; } }
  }
  pull(st) { if (st.world) return 0; let n = 0; for (const s of st.slots) if (s.g) n += s.n; for (const t of this.trains.list) if (t.to === st.id || t.at === st.id) n -= 14; return Math.max(0, n); }

  // ---- The metro ---------------------------------------------------------------------------------------------------------------------------------
  stopSpot(x, z) { let best = null; for (const e of this.metro.edges.values()) { const q = e.curve.near(x, z); if (q.d < 5 && (!best || q.d < best.d)) best = { e, ...q }; } if (!best) return null; const s = clamp(best.s, 2.2, Math.max(2.2, best.e.curve.len - 2.2)), o = best.e.curve.at(s), a = Math.atan2(o.tx, o.tz), road = this.roads.snap(o.x, o.z, 1.2), r = { x: o.x, z: o.z, a, w: 4, d: 4, plaza: !(road.edge || road.node) }; r.ok = ![...this.stops.values()].some((t) => Math.hypot(t.x - r.x, t.z - r.z) < 9) && this.wet(r.x, r.z) < -1; if (r.ok && r.plaza) for (const l of this.solids()) if (this.overlap(r, l)) r.ok = false; return r; }
  putStop(r) { const s = { x: r.x, z: r.z, a: r.a, w: 4, d: 4, plaza: r.plaza, id: this.next++, wait: 0 }; this.stops.set(s.id, s); this.changed(); return s; }
  /** Lines: every piece of track with two stops or more on it. Trains go to and fro over its longest way. */
  fixMetro() {
    const N = this.metro, old = this.lines, done = new Set(); this.lines = []; for (const s of this.stops.values()) { let best = null; for (const e of N.edges.values()) { const q = e.curve.near(s.x, s.z); if (q.d < 1 && (!best || q.d < best.d)) best = { e, ...q }; } s.on = best; if (!best) this.stops.delete(s.id); }
    for (const e0 of N.edges.values()) {
      if (done.has(e0.id)) continue; const part = [], open = [e0]; done.add(e0.id); while (open.length) { const e = open.pop(); part.push(e); for (const n of [e.a, e.b]) for (const i of N.nodes.get(n).edges) if (!done.has(i)) { done.add(i); open.push(N.edges.get(i)); } }
      const far = (n0) => { const q = [[n0, 0, []]], seen = new Set([n0]); let top = q[0]; while (q.length) { const c = q.shift(); if (c[1] > top[1]) top = c; for (const i of N.nodes.get(c[0]).edges) { const e = N.edges.get(i), o = e.a === c[0] ? e.b : e.a; if (!seen.has(o)) { seen.add(o); q.push([o, c[1] + e.curve.len, [...c[2], [e, e.a === c[0] ? 1 : -1]]]); } } } return top; };
      const a = far(part[0].a), b = far(a[0]), legs = []; let at = 0; for (const [e, dir] of b[2]) { legs.push([e, dir, at]); at += e.curve.len; } const stops = []; for (const s of this.stops.values()) { const l = legs.find((q) => q[0] === s.on.e); if (l) stops.push({ s, d: l[2] + (l[1] > 0 ? s.on.s : l[0].curve.len - s.on.s) }); } stops.sort((p, q) => p.d - q.d);
      if (stops.length < 2) continue; const key = legs.map((l) => l[0].id).join() + "|" + stops.map((q) => q.s.id).join(), was = old.find((o) => o.key === key), n = clamp(Math.round(at / 60), 1, 4), run = stops[stops.length - 1].d - stops[0].d;
      this.lines.push({ key, legs, len: at, stops, color: this.lines.length, trains: was ? was.trains : Array.from({ length: n }, (_, k) => ({ d: stops[0].d + run * (k + 0.5) / n, dir: k % 2 ? -1 : 1, v: 0, wait: 0, on: 0 })) });
    }
  }
  runMetro(dt) {
    for (const l of this.lines) for (const t of l.trains) {
      if (t.wait > 0) { t.wait -= dt; if (t.wait <= 0) { const at = l.stops.findIndex((q) => Math.abs(q.d - t.d) < 0.3); if (at === 0) t.dir = 1; else if (at === l.stops.length - 1) t.dir = -1; } continue; }
      let g = 99, s = null; for (const q of l.stops) { const k = (q.d - t.d) * t.dir; if (k > 0.05 && k < g) { g = k; s = q; } } if (!s) { t.dir = -t.dir; continue; }
      let free = g; for (const o of l.trains) if (o !== t && o.dir === t.dir) { const k = (o.d - t.d) * t.dir - 7; if (k > -6 && k < free) free = Math.max(0, k); } const go = Math.min(9, Math.sqrt(2 * 3.2 * Math.max(0, free)) + 0.05); t.v = t.v < go ? Math.min(go, t.v + 3.2 * dt) : go; t.d += Math.min(t.v * dt, g) * t.dir;
      if (g - t.v * dt < 0.06) { t.d = s.d; t.v = 0; t.wait = 1.8; const off = Math.round(t.on * (0.3 + this.rand() * 0.4)); t.on -= off; const on = Math.min(Math.floor(s.s.wait), 90 - t.on); t.on += on; s.s.wait -= on; this.stats.rides += on; }
    }
    if (this.lines.length) for (const s of this.stops.values()) { if (!s.near || s.nearVer !== this.ver) { s.nearVer = this.ver; s.near = 1; for (const l of this.lots.values()) if (Math.hypot(l.x - s.x, l.z - s.z) < 30) s.near += (LOTS[l.kind].people || LOTS[l.kind].jobs || 0) * 0.5; } s.wait = Math.min(120, s.wait + s.near * dt * 0.006); }
  }

  // ---- Cargo -------------------------------------------------------------------------------------------------------------------------------------
  /** How many loads of g a place still wants. */
  needs(l, g) { if (l.built < 1) return 0; const on = (l.stock[g] || 0) + (l.coming[g] || 0); if (l.kind === "factory") return RECIPES[l.make].in[g] ? 8 - on : 0; const u = LOTS[l.kind].uses; return u && u[g] ? (LOTS[l.kind].cap || 4) - on : 0; }
  used(g, n, out = false) { this.stats[out ? "out" : "used"] += n; this.recent.push([this.time, g, n]); }
  /** Sends what's ready to the best place for it: a customer by road, or a station when the train is the better way. */
  dispatch() {
    const sts = [...this.stations.values()].filter((s) => !s.world && s.e && s.slots.length), T = this.traffic, V = (g) => (C.goods[g].tier ? 1 : 0);
    const best = (from, e, s, g, n, own = null) => {
      let top = -999, pick = null; const offer = (v, o) => { if (v > top) { top = v; pick = o; } };
      for (const l of this.lots.values()) { const w = this.needs(l, g); if (w < 1 || !l.e || l === from) continue; const t = T.time2(e, s, l.e, l.s); if (t < 999) offer(70 - t * 1.1 + Math.min(6, w), { to: l, n: Math.min(3, w, n) }); }
      if (!own) {
        for (const a of sts) { if (this.room(a, g) < 2) continue; const t = T.time2(e, s, a.e, a.s); if (t > 90) continue; let v = -99; for (const b of this.stations.values()) { if (!this.joined(a, b)) continue; const w = b.world ? (this.wants(a, g) > 4 ? 0 : 1) : this.wants(b, g); if (b.world && w) v = Math.max(v, 22 + V(g) * 6); else if (!b.world && w > 2) v = Math.max(v, 52); } if (v > -99) offer(v - t * 1.1, { to: a, n: Math.min(3, n) }); }
        for (const q of this.gates) { if (!q.e) continue; const t = T.time2(e, s, q.e, q.s); if (t < 999) offer((V(g) ? 16 : 6) - t * 0.5, { to: q, n: Math.min(3, n) }); }
      } if (pick) pick.v = top; return pick;
    };
    for (const l of this.lots.values()) { const K = LOTS[l.kind], g = this.makes(l); if (!K.trucks || !g || l.built < 1 || !l.e || l.busy >= K.trucks || l.out < 3) continue; const p = best(l, l.e, l.s, g, Math.floor(l.out)); if (p && this.send(l, p.to, g, p.n)) l.out -= p.n; }
    for (const st of sts) { if (st.busy >= 5 + st.slots.length * 2) continue; const goods = new Set(st.slots.filter((s) => s.g && s.n >= 1).map((s) => s.g)); let top = null; for (const g of goods) { const p = best(st, st.e, st.s, g, this.has(st, g), true); if (p && (!top || p.v > top.v)) { top = p; top.g = g; } } if (top && this.send(st, top.to, top.g, top.n)) this.take(st, top.g, top.n); }
  }
  send(from, to, g, n) { const v = this.traffic.start("truck", this.door(from), this.door(to), { g, n, home: from.id, target: to.id || 0, gate: !!to.gate, pace: 0.92 + this.rand() * 0.14 }); if (!v) return false; from.busy++; if (to.coming) to.coming[g] = (to.coming[g] || 0) + n; return true; }
  lost(list) { for (const v of list) { if (v.kind !== "truck") continue; if (v.n) { const t = this.lots.get(v.target) || this.stations.get(v.target); if (t && t.coming) t.coming[v.g] = Math.max(0, (t.coming[v.g] || 0) - v.n); } const h = this.lots.get(v.home) || this.stations.get(v.home); if (h) h.busy = Math.max(0, h.busy - 1); } }
  arrive(v) {
    if (v.kind === "car") { if (v.back || v.to.gate) return; if (this.rand() < 0.8) { const from = this.lots.get(v.target), to = this.lots.get(v.home); if (from && to && from.e && to.e) this.later.push([this.time + 4 + this.rand() * 16, () => { const a = this.lots.get(v.target), b = this.lots.get(v.home); if (a && b && a.e && b.e) this.traffic.start("car", this.door(a), this.door(b), { tint: v.tint, back: true, home: v.home, target: v.home }); }]); } return; }
    const t = this.lots.get(v.target) || this.stations.get(v.target); if (v.n) { this.moves.push([this.time, v.n]); if (t) { t.coming[v.g] = Math.max(0, (t.coming[v.g] || 0) - v.n); if (t.slots) this.stow(t, v.g, v.n); else t.stock[v.g] = (t.stock[v.g] || 0) + v.n; } else if (v.gate) this.used(v.g, v.n, true); }
    const h = this.lots.get(v.home) || this.stations.get(v.home); if (!h) return; if (v.n && h.e) { const from = v.gate ? { ...this.gates.find((q) => q.gate === v.to.gate) } : t && t.e ? this.door(t) : null; if (from) { const go = () => { const b = this.lots.get(v.home) || this.stations.get(v.home); if (!b || !b.e || !this.traffic.start("truck", v.gate ? from : this.door(this.lots.get(v.target) || this.stations.get(v.target) || b), this.door(b), { g: v.g, n: 0, home: v.home, target: v.home, pace: v.pace })) { if (b) b.busy = Math.max(0, b.busy - 1); } }; this.later.push([this.time + (v.gate ? 6 : 1.3), go]); return; } } h.busy = Math.max(0, h.busy - 1);
  }

  // ---- Time passes -----------------------------------------------------------------------------------------------------------------------------------
  step(dt) {
    this.time += dt; this.later ||= []; for (const g of this.gates) { const n = g.node; if (!n.edges.length) { g.e = null; continue; } g.e = this.roads.edges.get(n.edges[0]); g.s = g.e.a === n.id ? 0.1 : g.e.curve.len - 0.1; g.x = n.x; g.z = n.z; const d = this.roads.leave(g.e, n); g.a = Math.atan2(d[0], d[1]); }
    for (const l of this.lots.values()) {
      if (l.built < 1) { l.built = Math.min(1, l.built + dt / (LOTS[l.kind].w > 6 ? 9 : 5)); if (l.built >= 1) { this.ver++; this.events.push({ type: "built", l }); } continue; }
      const K = LOTS[l.kind]; l.age += dt;
      if (l.kind === "factory") { const R = RECIPES[l.make]; l.run = l.out < 8 && Object.keys(R.in).every((g) => (l.stock[g] || 0) >= R.in[g]); if (l.run) { l.prog += dt / R.time * 1.6; if (l.prog >= 1) { l.prog = 0; for (const g in R.in) l.stock[g] -= R.in[g]; l.out++; l.made++; this.stats.made++; } } }
      else if (K.makes) { const r = K.area ? Math.min(12, l.land / 34) : K.rate; l.run = l.out < 10 && r > 0 && !!l.e; if (l.run) { l.out += r * dt / 60; l.made += r * dt / 60; } }
      if (K.uses) for (const g in K.uses) if (l.stock[g] > 0) { const n = Math.min(l.stock[g], K.uses[g] * dt / 60 * 1.6); l.stock[g] -= n; l.eat = (l.eat || 0) + n; if (l.eat >= 1) { l.eat--; this.used(g, 1); } }
      if (K.grow && l.age > 45 + (l.v % 60) && l.e && this.time - (this.lastGrow || 0) > 6 && this.pop > 200 && this.rand() < dt * 0.03) { this.lastGrow = this.time; l.kind = K.grow; l.model = LOTS[l.kind].models[l.v % 4]; l.built = 0.3; this.ver++; }
      if (l.kind === "airport") l.fly = ((l.fly || 0) + dt / 34) % 1;
    }
    if (this.later.length) { const now = this.later.filter((q) => q[0] <= this.time); if (now.length) { this.later = this.later.filter((q) => q[0] > this.time); for (const q of now) q[1](); } }
    for (const v of this.traffic.step(dt)) if (v.there) this.arrive(v); else this.lost([v]);
    this.runTrains(dt); this.runMetro(dt); this.tick += dt; if (this.tick > 0.4) { this.tick = 0; this.dispatch(); this.drivers(); this.recent = this.recent.filter((q) => this.time - q[0] < 60); this.moves = this.moves.filter((q) => this.time - q[0] < 60); }
  }
  /** Loads delivered in the last minute, by truck and by train. */
  get flow() { let n = 0; for (const q of this.moves) n += q[1]; return n * 60 / Math.max(20, Math.min(60, this.time)); }
  get pop() { let n = 0; for (const l of this.lots.values()) if (l.built >= 1) n += LOTS[l.kind].people || 0; return n; }
  /** People who drive: from home to work or a shop and back, and traffic that only passes by. */
  drivers() {
    const L = this.traffic.list; let cars = 0; for (const v of L) if (v.kind === "car") cars++; const pop = this.pop, most = Math.min(150, 14 + pop / 26); if (cars >= most) return;
    if (this.rand() < 0.5 && this.gates.length > 1) { const g = this.gates.filter((q) => q.e), a = g[Math.floor(this.rand() * g.length)], b = g[Math.floor(this.rand() * g.length)]; if (a && b && a !== b) this.traffic.start("car", a, b, { tint: Math.floor(this.rand() * 8), pace: 0.88 + this.rand() * 0.24 }); }
    if (this.dVer !== this.ver) { this.dVer = this.ver; const all = [...this.lots.values()].filter((l) => l.e); this.from = all.filter((l) => LOTS[l.kind].people); this.to = all.filter((l) => LOTS[l.kind].jobs); }
    if (this.from.length && this.to.length) { const a = this.from[Math.floor(this.rand() * this.from.length)]; let b = this.to[Math.floor(this.rand() * this.to.length)]; const c = this.to[Math.floor(this.rand() * this.to.length)]; if (Math.hypot(c.x - a.x, c.z - a.z) < Math.hypot(b.x - a.x, b.z - a.z)) b = c; if (this.lots.has(a.id) && this.lots.has(b.id) && a.e && b.e) this.traffic.start("car", this.door(a), this.door(b), { tint: Math.floor(this.rand() * 8), home: a.id, target: b.id, pace: 0.9 + this.rand() * 0.2 }); }
  }

  // ---- Clearing, and undo -----------------------------------------------------------------------------------------------------------------------------------
  /** What's at a place: { lot }, { station }, { stop }, { area } or { edge, net }. */
  at(x, z) {
    for (const s of this.stops.values()) if (Math.hypot(s.x - x, s.z - z) < 2) return { stop: s }; for (const l of this.lots.values()) if (this.away(l, x, z) === 0) return { lot: l }; for (const s of this.stations.values()) if (!s.world && this.away(s.rect, x, z) === 0) return { station: s };
    for (const net of [this.metro, this.roads, this.rails]) for (const e of net.edges.values()) { if (e.own) continue; const c = e.curve; if (x < c.x0 - 3 || x > c.x1 + 3 || z < c.z0 - 3 || z > c.z1 + 3) continue; if (c.near(x, z).d < (net === this.metro ? 0.9 : e.k.half)) return { edge: e, net }; }
    for (const a of this.areas.values()) if (this.away(a, x, z) === 0) return { area: a }; return null;
  }
  clear(x, z) {
    const o = this.at(x, z); if (!o) return false; if (o.lot) { this.lots.delete(o.lot.id); for (const a of this.areas.values()) a.of = this.owner(a); for (const l of this.lots.values()) if (LOTS[l.kind].area) this.workLand(l); } else if (o.area) { this.areas.delete(o.area.id); for (const l of this.lots.values()) if (LOTS[l.kind].area) this.workLand(l); } else if (o.stop) this.stops.delete(o.stop.id);
    else if (o.station) { const s = o.station; this.stations.delete(s.id); for (const e of s.tracks) this.rails.drop(e); this.rails.refresh(); }
    else { const { edge: e, net } = o, a = net.nodes.get(e.a), b = net.nodes.get(e.b); if (e.own) return false; net.drop(e); net.mend(a); net.mend(b); net.refresh(); }
    this.changed(); return true;
  }
  snapshot() { return { roads: this.roads.keepAll(), rails: this.rails.keepAll(), metro: this.metro.keepAll(), lots: new Map([...this.lots].map(([k, l]) => [k, { l, x: l.x, z: l.z, kind: l.kind, model: l.model, make: l.make }])), areas: new Map(this.areas), stops: new Map(this.stops), stations: [...this.stations.values()].map((s) => ({ s, rect: s.rect, n: s.n, slots: s.slots.length, tracks: s.tracks.map((e) => e.id), len: s.len })) }; }
  undo(o) {
    this.roads.restore(o.roads); this.rails.restore(o.rails); this.metro.restore(o.metro); this.lots = new Map([...o.lots].map(([k, q]) => { const { l, x, z } = q; Object.assign(l, { x, z, kind: q.kind, model: q.model }); if (q.make) l.make = q.make; return [k, l]; })); this.areas = new Map(o.areas); this.stops = new Map(o.stops); for (const g of this.gates) g.node = this.roads.nodes.get(g.gate) || g.node;
    this.stations = new Map(o.stations.map((q) => { const s = q.s; s.rect = q.rect; s.n = q.n; s.len = q.len; s.slots.length = Math.min(s.slots.length, q.slots); s.tracks = q.tracks.map((i) => this.rails.edges.get(i)); return [s.id, s]; })); for (const t of [...this.trains.list]) this.trains.remove(t); for (const a of this.areas.values()) a.of = this.owner(a); for (const l of this.lots.values()) if (LOTS[l.kind].area) this.workLand(l); this.changed();
  }
}
/** A station's track: from its first switch over a gentle S to its own line, along the platform, and back. One curve would
 *  not do, so this one is made of three and only looks like one. */
export function fan(a, p, q, b) {
  const l = Math.hypot(q[0] - p[0], q[1] - p[1]), d = [(q[0] - p[0]) / l, (q[1] - p[1]) / l], parts = [Curve.join(a, d, p, d, 0.5), Curve.make(p, q), Curve.join(q, d, b, d, 0.5)], c = Object.create(Curve.prototype); c.p = [a, p, q, b]; c.len = parts.reduce((s, k) => s + k.len, 0); c.n = Math.ceil(c.len); c.ds = c.len / c.n;
  for (const k of ["x", "z", "t", "tx", "tz"]) c[k] = new Float64Array(c.n + 1); const o = {}; for (let i = 0; i <= c.n; i++) { let s = i * c.ds, k = 0; while (k < 2 && s > parts[k].len) s -= parts[k++].len; parts[k].at(s, o); c.x[i] = o.x; c.z[i] = o.z; c.tx[i] = o.tx; c.tz[i] = o.tz; c.t[i] = i / c.n; }
  c.x0 = Math.min(...c.x); c.x1 = Math.max(...c.x); c.z0 = Math.min(...c.z); c.z1 = Math.max(...c.z); return c;
}
export { turnOf, HIGH, RECIPE_OF };
