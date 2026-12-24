// Freightown: the town on its free roads. Lots along a road at any angle, fields and woods you paint, stations made of
// pieces (tracks, storage), the metro, and cargo that is really made, driven, stored and used up. What things cost, who
// buys what and how a city grows is not here but in city.js, on top of this. No browser: view.js draws it, game.js lets you build.
import { Net, Curve, KINDS, TRAMS, HIGH, COVER, levelOf, turnOf, kindOf, extras } from "./net.js";
import { Traffic } from "./traffic.js";
import { Trains, TRAIN, WAGONS, LOAD } from "./trains.js";
import { Ships, PORT } from "./ships.js";
import { CONFIG as C } from "./config.js";
import { rng } from "./map.js";

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const SIZE = { x: C.map.x, z: C.map.z };              // the land goes from -x to x and from -z to z
export const HEAP = 24;                               // loads in one piece of storage

// What can stand along a road. w: along it, d: deep. models: one of these. stock: what it takes in, and how much a minute.
const homes = ["house_a", "house_b", "house_c", "house_d", "house_e", "house_f"], blocks = ["town_a", "town_b", "town_c", "town_d"];
export const LOTS = {
  home: { w: 4.3, d: 5.7, models: homes, people: 6 },
  flats: { w: 4.3, d: 5.7, models: blocks, people: 15 },
  tower: { w: 8.6, d: 8.6, models: ["tower_a", "tower_b", "tower_c", "tower_d"], people: 96 },
  sky: { w: 8.6, d: 8.6, models: ["sky_a", "sky_b", "sky_c"], people: 340 },
  shop: { w: 4.3, d: 4.8, models: ["shop_a", "shop_b", "shop_c", "shop_d"], uses: { food: 2.4 }, jobs: 3 },
  shop2: { w: 4.3, d: 4.8, models: ["shop2_a", "shop2_b", "shop2_c"], uses: { food: 2.4, furniture: 0.8 }, jobs: 7 },
  mall: { w: 8.6, d: 8.6, models: ["shop3_a", "shop3_b"], uses: { food: 7, furniture: 2, electronics: 1.6, cars: 1 }, jobs: 40, cap: 14 },
  office: { w: 4.3, d: 4.8, models: ["office_a", "office_b"], jobs: 10, uses: { furniture: 0.3 } },
  office2: { w: 4.3, d: 4.8, models: ["office2_a", "office2_b"], jobs: 28, uses: { furniture: 0.3 } },
  office3: { w: 8.6, d: 8.6, models: ["office3_a", "office3_b"], jobs: 150, uses: { furniture: 0.8, electronics: 0.8 }, cap: 8 },
  office4: { w: 8.6, d: 8.6, models: ["office4_a", "office4_b", "office4_c"], jobs: 500, uses: { furniture: 1.4, electronics: 1.4 }, cap: 16 },
  factory: { w: 8.6, d: 8.6, jobs: 12, trucks: 3 },
  // Storage: a buffer. slots: pieces of storage of HEAP loads, most: how many of them one good can take.
  depot: { w: 8.6, d: 8.6, models: ["store_a", "store_b", "store_c"], jobs: 8, slots: 2, most: 1, trucks: 2 },
  port: { w: PORT.w, d: PORT.min, models: ["port_gate"], jobs: 40, slots: 10, most: 4, trucks: 6 },   // as deep as it takes to reach the river (ships.js)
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
export const ST = { yard: 2.6, store: 3.4, plat: 1.3, first: 8.3, gap: 1.75, fan: 11, slot: 4.2, isle: 1.5 };
/** How far behind the front track k lies. In a passenger station every track has a platform: one between each two pairs. */
export const trackAt = (pax, k) => ST.first + k * ST.gap + (pax ? Math.floor(k / 2) * ST.isle : 0);
const deep = (pax, n) => trackAt(pax, n - 1) + 1.1 + (pax && n % 2 === 0 ? 1.3 : 0);
export const SEATS = 180;                             // people in a passenger train
const DEEP = 5;                                       // half a platform in a tunnel: a whole train stands along it
const SHIFT = 420, WALK = 1.7, LAZY = 0.25;           // seconds people work before they go home; how fast they walk; what a works does without them
const NEAR = 32;                                      // seconds of driving: storage works for what's around it
const CARS = 420;                                     // private cars on the road, at most
const IMPORTS = ["electronics", "cars", "furniture", "plastic", "glass"];

export class Town {
  constructor(seed = 7) {
    this.rand = rng(seed); this.roads = new Net("road"); this.rails = new Net("rail"); this.metro = new Net("metro"); this.nets = { road: this.roads, rail: this.rails, metro: this.metro }; this.metro.base = this.roads;
    this.traffic = new Traffic(this.roads, this.rand); this.trains = new Trains(this.rails);
    this.lots = new Map(); this.areas = new Map(); this.stations = new Map(); this.stops = new Map(); this.lines = []; this.next = 1; this.ver = 1; this.time = 0; this.tick = 0; this.river = null;
    this.stats = { made: 0, used: 0, rail: 0, out: 0, rides: 0, trips: 0 }; this.moves = []; this.recent = []; this.events = []; this.gates = []; this.crossings = []; this.walkers = []; this.later = []; this.quiet = false;
    this.imports = IMPORTS;                             // what trains bring from the world, for nothing
    this.ships = new Ships(this); this.brings = ["cars", "electronics"];   // what ships bring from the world, for nothing
    this.bySea = 34;                                    // how much a ship is worth, against a drive to the edge of the map
    this.byRail = 22;                                   // how much a train to the world is worth, against a drive to the edge of the map
    this.rush = 1.6;                                    // how much faster than its recipe a factory works
  }

  // ---- What City (city.js) does differently: here everything is free, allowed and yours ----------------------------------------------
  get free() { return true; }
  unlocked() { return true; }
  owned() { return true; }
  /** Does something that changes the town, and pays for it. `cost`: what it will cost, when that's known beforehand. */
  buy(fn) { return fn(); }
  /** What a new way costs, or a building, or a piece of land with something growing on it. */
  priceOf() { return 0; }

  // ---- The land ---------------------------------------------------------------------------------------------------------
  /** How far into the water a place is: above 0 is water. */
  wet(x, z) { const w = this.river; if (!w || x < w.curve.x0 - 40 || x > w.curve.x1 + 40) return -99; const q = w.curve.near(x, z); return this.river.half + Math.sin(q.s * 0.09) * 1.1 - q.d; }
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
  /** Lots by where they are, in cells of 16 units: a big town has thousands. */
  cell(l) { const k = Math.floor(l.x / 16) * 4096 + Math.floor(l.z / 16); let c = this.cells.get(k); if (!c) this.cells.set(k, (c = [])); c.push(l); }
  /** The lots whose middle is within r of a place (or a bit further). */
  *around(x, z, r) { if (!this.cells) { this.cells = new Map(); for (const l of this.lots.values()) this.cell(l); } for (let i = Math.floor((x - r) / 16); i <= Math.floor((x + r) / 16); i++) for (let j = Math.floor((z - r) / 16); j <= Math.floor((z + r) / 16); j++) { const c = this.cells.get(i * 4096 + j); if (c) yield* c; } }
  *others() { yield* this.areas.values(); for (const l of this.ships.ports) { yield l; yield l.berth; } for (const s of this.stations.values()) yield s.rect; for (const s of this.stops.values()) if ((s.ent ? s.ent.plaza : s.plaza) && !(this.moving && this.moving.has(s))) yield s.ent || s; }
  /** What takes up ground near a place. */
  *near2(x, z, r) { yield* this.around(x, z, r + 12); for (const o of this.others()) if (Math.hypot(o.x - x, o.z - z) < r + Math.hypot(o.w, o.d) / 2) yield o; }
  /** What needs a good, and what makes one. Known until something is built or cleared. */
  users(g) { this.trade(); return this.use[g] || []; }
  /** The goods a place buys. */
  takes(l) { return l.built < 1 ? [] : Object.keys((l.kind === "factory" ? RECIPES[l.make].in : LOTS[l.kind].uses) || {}); }
  trade() { if (this.useVer === this.ver) return; this.useVer = this.ver; this.use = {}; this.makers = []; this.folk = 0; for (const l of this.lots.values()) { const K = LOTS[l.kind]; if (l.built >= 1) this.folk += this.folks(l); for (const g of this.takes(l)) (this.use[g] ||= []).push(l); if (K.trucks) this.makers.push(l); } }
  /** Everything that takes up ground, as rectangles. */
  *solids() { yield* this.lots.values(); yield* this.others(); }
  /** How far a point is from a rectangle; 0 inside. */
  away(r, x, z) { const [u, v] = this.local(r, x, z); return Math.hypot(Math.max(0, Math.abs(u) - r.w / 2), Math.max(0, Math.abs(v) - r.d / 2)); }
  /** Is a rectangle free of water (but for a quay), ways and other things? What lies in a tunnel below it doesn't count. `not` is left out, and so is what's in the set `skip`. */
  fits(r, not = null, skip = null) {
    for (const [x, z] of [...this.corners(r), [r.x, r.z]]) if (!this.inside(x, z, 2) || (!r.quay && this.wet(x, z) > -1.2)) return false;
    const R = Math.hypot(r.w, r.d) / 2; for (const o of this.near2(r.x, r.z, R)) if (o !== not && !(not && not.rect === o) && !(skip && skip.has(o)) && this.overlap(r, o)) return false;
    for (const net of [this.roads, this.rails, this.metro]) for (const e of net.edges.values()) {
      if ((e.own && not && e.own === not.id) || e.k.tram === true) continue; const c = e.curve, h = e.k.half - 0.08; if (r.x < c.x0 - R - h || r.x > c.x1 + R + h || r.z < c.z0 - R - h || r.z > c.z1 + R + h) continue;
      const l = c.len, m = not && not.in ? [e.a === not.in || e.a === not.out, e.b === not.in || e.b === not.out] : [false, false];
      for (let i = 0; i <= c.n; i++) if (this.away(r, c.x[i], c.z[i]) < h && net.h(e, i * c.ds) > -COVER && !(m[0] && i * c.ds < 2.6) && !(m[1] && l - i * c.ds < 2.6)) return false;
    }
    return true;
  }
  /** Is this the bit of new track that runs up to the end of a station's own? */
  mouth(r, plan, s, l) { for (const st of this.stations.values()) if (st.rect === r) { const own = (q) => q.node && (q.node.id === st.in || q.node.id === st.out); return (own(plan.a) && s < 2.6) || (own(plan.b) && l - s < 2.6); } return false; }
  /** Why a new way can't lie where a plan wants it, and where along it: [why, s] (Net.plan asks this). */
  blocks(plan, K, hs) {
    const c = plan.curve, metro = K.net === "metro", h = metro ? 0.8 : K.half - 0.1;
    for (let i = 0; i <= c.n; i++) { const x = c.x[i], z = c.z[i], y = hs(i * c.ds); if (!this.quiet && !this.inside(x, z, -0.5) && ![plan.a, plan.b].some((q) => q.node && (q.node.gate || [...this.stations.values()].some((s) => s.world && (s.in === q.node.id || s.out === q.node.id))))) return ["edge", i * c.ds]; if (y < -0.1 && y > -COVER - 0.35 && this.wet(x, z) > -1) return ["wet", i * c.ds]; if (y < -COVER - 0.35) continue; for (const r of this.near2(x, z, h)) if (this.away(r, x, z) < h && !this.mouth(r, plan, i * c.ds, c.len)) return ["taken", i * c.ds]; }
    for (const net of [this.roads, this.rails, this.metro]) {
      if (net.name === K.net) continue;
      for (const e of net.edges.values()) if (e.k.tram !== true) for (const [s, t] of c.crossings(e.curve)) {
        const dh = Math.abs(hs(s) - net.h(e, t)); if (dh > 1.9) continue; if (metro || net === this.metro) return ["low", s]; if (dh > 0.3 || Math.abs(hs(s)) > 0.3) return ["low", s]; if (K.fast || e.k.fast) return ["fastrail", s]; if (e.own) return ["taken", s];
        const o = c.at(s), v = e.curve.at(t); if (Math.abs(o.tx * v.tz - o.tz * v.tx) < 0.6) return ["square", s]; const road = net === this.roads ? [e, t] : null; if (road && (t < e.ta + 1 || t > e.curve.len - e.tb - 1)) return ["square", s]; plan.passes.push(s);
      }
      // Alongside: a track and a street keep apart.
      if (!metro && net !== this.metro) for (const e of net.edges.values()) { if (!c.touches(e.curve, 3)) continue; const cr = c.crossings(e.curve).map((q) => q[0]); for (let i = 0; i <= c.n; i += 2) { const s = i * c.ds; if (cr.some((q) => Math.abs(q - s) < 5)) continue; const f = e.curve.near(c.x[i], c.z[i]); if (f.d < (K.half + e.k.half) * 0.92 && Math.abs(hs(s) - net.h(e, f.s)) < 1.9) return ["taken", s]; } }
    }
    return null;
  }

  // ---- Roads, rails, metro track --------------------------------------------------------------------------------------------------
  plan(kind, path, o = {}) { const net = this.nets[KINDS[kind].net]; if (kind === "metro") o = { ...o, high: HIGH, ...(o.via || o.straight ? {} : this.follow(path)) }; return net.plan(kind, path, { ...o, world: this }); }
  /** Metro track drawn from one place on an avenue to another keeps to the middle of it. */
  follow(path) { const a = this.metro.snap(...path[0], 2.2, { lo: 0 }), b = this.metro.snap(...path[path.length - 1], 2.2, { lo: 0 }), p = this.roads.snap(a.x, a.z, 1.6, { lo: -0.3 }), q = this.roads.snap(b.x, b.z, 1.6, { lo: -0.3 }); for (const e of this.roads.edges.values()) { const s = p.edge === e ? p.s : p.node && (p.node.id === e.a ? 0 : p.node.id === e.b ? e.curve.len : null), t = q.edge === e ? q.s : q.node && (q.node.id === e.a ? 0 : q.node.id === e.b ? e.curve.len : null); if (typeof s !== "number" || typeof t !== "number" || Math.abs(s - t) < 3) continue; const c = e.curve.sub(Math.min(s, t), Math.max(s, t)); return { curve: s < t ? c : new Curve([...c.p].reverse()) }; } return {}; }
  /** `more`: { one: true } for one way, as it's drawn; { tram: "lane" | "mid" } for metro track in it. */
  lay(plan, more = {}) { const net = this.nets[KINDS[plan.kind].net], made = net.build(plan, more); if (net === this.metro) this.bend(); this.changed(); return made; }
  /** Corners in metro track become bends, as wide as the houses and the stops leave room for. */
  bend() { this.metro.bend((c) => { for (let i = 0; i <= c.n; i++) for (const r of this.near2(c.x[i], c.z[i], 1)) if (this.away(r, c.x[i], c.z[i]) < 0.95) return false; return true; }, (e) => { const out = []; for (const s of this.stops.values()) { const q = e.curve.near(s.x, s.z); if (q.d < 1 && !s.deep) out.push(q.s); } return out; }); }
  /** Makes a street an avenue, or the other way round. Lots along it move over. */
  convert(e, kind) { return e.k.front && !!KINDS[kind].front && e.kind !== kind && this.rebuild(this.roads, [[e, 1]], { kind }).ok; }
  /** The lots that face an edge, also those it gives no way in: they stood along a street before it became a motorway. */
  *facing(e) { for (const l of this.lots.values()) { if (l.e === e) { yield l; continue; } if (l.e) continue; const [x, z] = this.world(l, 0, l.d / 2), c = e.curve; if (x < c.x0 - 5 || x > c.x1 + 5 || z < c.z0 - 5 || z > c.z1 + 5) continue; const q = c.near(x, z); if (Math.abs(q.d - e.k.half) < 0.5 && Math.abs(this.roads.h(e, q.s)) < 0.4) yield l; } }
  /** How many lots have no road in front of them. */
  get cutOff() { let n = 0; for (const l of this.lots.values()) if (!l.e) n++; return n; }
  /** What you'd change on the map: a stretch of road, rail or metro, [[edge, dir], …] as Net.run() gives it.
   *  want.kind: another kind of road. want.one: 1 is one way along the stretch, -1 the other way, 0 both ways. want.tram: "lane",
   *  "mid" or null. What isn't given stays. All of it, or nothing: { ok, list, left (lots that lost their road) } or { ok: false, why, x, z, h }. */
  rebuild(net, list, want) {
    const L = net.line(list), H = Array.from({ length: Math.ceil(L.len) + 1 }, (_, i) => { const s = Math.min(i, L.len - 0.01), q = L.seg(s), u = s - q.at; return net.h(q.e, q.dir > 0 ? u : q.e.curve.len - u); }), hs = (s) => H[Math.min(H.length - 1, Math.round(s))], back = net.mark(), was = new Map(), made = new Map(), before = this.cutOff;
    const no = (why, e, s = e.curve.len / 2) => { const o = e.curve.at(s), h = net.h(e, s); back(); for (const [l, [x, z]] of was) { l.x = x; l.z = z; } this.cells = null; return { ok: false, why, x: o.x, z: o.z, h }; };
    if (want.kind === "highway") { const L = new Set(list.map(([e]) => e)); for (const e of L) for (const i of [e.a, e.b]) { const arms = net.nodes.get(i).edges.map((j) => net.edges.get(j)); if (arms.filter((f) => L.has(f) || f.kind === "highway").length > 1 && arms.some((f) => !L.has(f) && !f.k.fast)) return no("fast", e, i === e.a ? 0 : e.curve.len); } }
    for (const [e, dir] of list) {
      const kind = want.kind || e.kind, tram0 = want.tram !== undefined ? want.tram : e.tram, can = TRAMS[kind] || [], tram = !tram0 ? null : can.includes(tram0) ? tram0 : can[0] || null, one = want.one === undefined ? !!e.one : want.one !== 0, flip = !!want.one && dir * want.one < 0, more = extras(e); delete more.one; delete more.tram; if (one) more.one = true; if (tram) more.tram = tram; if (flip && more.pref) more.pref = -more.pref;
      if (kind === e.kind && !!e.one === one && (e.tram || null) === tram && !(flip && one)) { made.set(e, e); continue; }
      const K = kindOf(kind, more), dw = K.half - e.k.half, mine = dw ? [...this.facing(e)] : [], moved = mine.map((l) => ({ ...l, x: l.x - Math.sin(l.a) * dw, z: l.z - Math.cos(l.a) * dw })), deep = (net, q, i) => net.h(q, i * q.curve.ds) < -COVER, c = e.curve;
      if (K.fast && !e.k.fast) for (const q of this.crossings) if (q.road === e) return no("fastrail", e, q.s);
      if (dw > 0) {
        for (const r of this.solids()) if (!mine.includes(r)) { for (let i = 0; i <= c.n; i++) if (!deep(this.roads, e, i) && this.away(r, c.x[i], c.z[i]) < K.half - 0.15) return no("room", e, i * c.ds); if (moved.some((m) => this.overlap(m, r))) return no("room", e, c.near(r.x, r.z).s); }
        for (const s of this.rails.edges.values()) for (let i = 0; i <= s.curve.n; i++) if (!deep(this.rails, s, i) && moved.some((m) => this.away(m, s.curve.x[i], s.curve.z[i]) < 0.7)) return no("room", e);
        for (const o of this.roads.edges.values()) if (o !== e) for (let i = 0; i <= o.curve.n; i++) if (!deep(this.roads, o, i) && moved.some((m) => this.away(m, o.curve.x[i], o.curve.z[i]) < o.k.half - 0.2)) return no("room", e, c.near(o.curve.x[i], o.curve.z[i]).s);
      }
      mine.forEach((l, i) => { was.set(l, [l.x, l.z]); l.x = moved[i].x; l.z = moved[i].z; }); if (mine.length) this.cells = null; made.set(e, net.swap(e, kind, more, flip));
    }
    // A motorway is joined by ramps only, and goes straight on.
    if (want.kind) for (const e of made.values()) for (const i of [e.a, e.b]) { const n = net.nodes.get(i), arms = n.edges.map((j) => net.edges.get(j)), fast = arms.filter((f) => f.kind === "highway"), s = i === e.a ? 0 : e.curve.len; if (fast.length > 1 && arms.some((f) => !f.k.fast)) return no("fast", e, s); if (!e.k.fast && arms.some((f) => f.kind === "ramp") && arms.length > 2 && !list.every(([q]) => q.kind !== "highway")) return no("ramps", e, s); if (fast.length === 2) { const p = net.leave(fast[0], n), q = net.leave(fast[1], n); if (p[0] * q[0] + p[1] * q[1] > -0.8) return no("sharp", e, s); } }
    net.refresh(); this.changed(); return { ok: true, list: net.trace(L, hs), left: Math.max(0, this.cutOff - before) };
  }
  /** Sends a stretch to another level: slopes at the ends that others join, and level in between. Stops of the metro go along. */
  relevel(net, list, level) {
    const before = this.cutOff, L = net.line(list), stops = []; for (const s of this.stops.values()) { const q = s.on && L.segs.find((g) => g.e === s.on.e); if (q) stops.push([s, q.at + (q.dir > 0 ? s.on.s : q.e.curve.len - s.on.s)]); }
    this.moving = new Set(stops.map((q) => q[0])); const r = net.relevel(list, level * HIGH, this); this.moving = null; if (!r.ok) return r; for (const [s, u] of stops) { if (Math.abs(r.hs(u) - level * HIGH) < 0.02) s.h = level * HIGH; else this.stops.delete(s.id); } if (net === this.metro) this.bend(); this.changed(); return { ok: true, list: net.trace(r.line, r.hs), left: Math.max(0, this.cutOff - before) };
  }
  /** Takes a whole stretch away. */
  remove(net, list) { const N = new Set(); for (const [e] of list) { for (const i of [e.a, e.b]) N.add(net.nodes.get(i)); net.drop(e); } for (const n of N) net.mend(n); net.refresh(); if (net === this.metro) this.bend(); this.changed(); }

  /** Metro track in the roads: made anew from the roads that have it, whenever one of those changed. */
  trams() {
    const R = this.roads, M = this.metro, E = [...R.edges.values()].filter((e) => e.tram), sig = E.map((e) => [e.id, e.kind, e.tram, e.one ? 1 : 0, R.nodes.get(e.a).h, R.nodes.get(e.b).h, e.ta.toFixed(1), e.tb.toFixed(1)].join()).join("|"); if (sig === this.tramSig) return; this.tramSig = sig;
    for (const e of [...M.edges.values()]) if (e.k.tram === true) M.drop(e); const at = new Map(), node = (i) => { let n = at.get(i); if (!n) { const o = R.nodes.get(i); at.set(i, (n = M.node(o.x, o.z, o.h, { tram: true, over: i }))); } return n; };
    for (const e of E) M.edge("tramway", node(e.a), node(e.b), e.curve, { road: e.id, at: 0, off: e.k.toff, sp: e.tram === "mid" ? 7.6 : e.k.speed * 0.95 }); if (E.length) this.bend(); M.refresh();
  }
  /** After ways or lots changed: who stands along what, crossings, lines, and everything on the road goes on. */
  changed() {
    this.ver++; if (this.quiet) return; for (const l of this.lots.values()) this.settle(l); for (const s of this.stations.values()) this.settle(s);
    this.crossings = []; for (const r of this.roads.edges.values()) for (const t of this.rails.edges.values()) for (const [s, u] of r.curve.crossings(t.curve)) if (Math.abs(this.roads.h(r, s) - this.rails.h(t, u)) < 1) this.crossings.push({ road: r, s, rail: t, t: u, shut: false });
    const T = this.traffic; T.crossings = this.crossings; T.reset(); this.lost(T.rehome((d) => { const o = d.gate ? this.gates.find((g) => g.gate === d.gate) : this.lots.get(d.id) || this.stations.get(d.id); return o && o.e && this.roads.edges.has(o.e.id) ? this.door(o) : null; })); this.trains.reset(); this.paths = this.hops = null; this.reachVer = -1; this.fixTrains(); this.trams(); this.fixMetro();
  }
  /** Finds the road in front of a lot. */
  settle(l) { const [x, z] = l.rect ? this.world(l.rect, 0, l.rect.d / 2) : this.world(l, 0, l.d / 2); l.e = null; for (const e of this.roads.edges.values()) { if (!e.k.front) continue; const c = e.curve, r = 5; if (x < c.x0 - r || x > c.x1 + r || z < c.z0 - r || z > c.z1 + r) continue; const q = c.near(x, z); if (q.d < e.k.half + 0.9 && Math.abs(this.roads.h(e, q.s)) < 0.4 && (!l.e || q.d - e.k.half < l.gap)) { l.e = e; l.s = clamp(q.s, e.ta + 0.6, Math.max(e.ta + 0.6, e.curve.len - e.tb - 0.6)); l.gap = q.d - e.k.half; l.side = q.side; } } }
  /** Where vehicles go in: at the front, nose to the building. */
  door(l) { if (l.gate) return l; const r = l.rect || l, k = l.rect ? (this.rand() - 0.5) * (r.w - 2 * ST.fan - 3) : r.w > 6 ? r.w * 0.28 : r.w * 0.3, [x, z] = this.world(r, k, r.d / 2 - (l.rect ? 1.4 : r.w > 6 ? 1.3 : 0.75)), q = l.e.curve.near(...this.world(r, k, r.d / 2)); return { id: l.id, e: l.e, s: clamp(q.s, l.e.ta + 0.3, Math.max(l.e.ta + 0.3, l.e.curve.len - l.e.tb - 0.3)), x, z, a: r.a + Math.PI }; }
  gate(net, x, z, dx, dz, kind) { const n = net.node(x, z, 0, { gate: true }); if (net === this.roads) this.gates.push({ gate: n.id, node: n, kind }); return n; }

  // ---- Lots -------------------------------------------------------------------------------------------------------------------------
  /** Where a lot of a kind would come, near a point. */
  spot(kind, x, z, w = LOTS[kind].w, d = LOTS[kind].d, on = null) {
    if (kind === "port") return this.ships.spot(x, z);
    const f = on || this.roads.front(x, z, d + 6); if (!f || Math.abs(this.roads.h(f.e, f.s)) > 0.3) return null; const e = f.e, side = f.side, c = e.curve, tries = [], a = e.ta + 0.2, n = Math.max(1, Math.floor((c.len - e.ta - e.tb - 0.4) / 4.3)), pad = Math.max(0, (c.len - e.ta - e.tb - 0.4 - n * 4.3) / 2), g = (f.s - a - pad - w / 2) / 4.3;
    const put = (s) => { const o = c.at(clamp(s, w * 0.3, c.len - w * 0.3)), nx = -o.tz * side, nz = o.tx * side, k = e.k.half + d / 2 + 0.06; return { x: o.x + nx * k, z: o.z + nz * k, a: Math.atan2(-nx, -nz), w, d, e, s, gap: 0 }; };
    const at = c.at(f.s); for (const l of this.around(at.x, at.z, w + 12)) if (l.e === e && l.side === side) for (const m of [-1, 1]) { const s = l.s0 + m * (l.w + w) / 2 * 1.002; if (Math.abs(s - f.s) < w * 0.75) tries.push(s); }
    tries.push(a + pad + w / 2 + Math.round(g) * 4.3, f.s); tries.sort((p, q) => Math.abs(p - f.s) - Math.abs(q - f.s)); let best = null;
    for (const s of tries) { const r = put(s); r.s0 = s; if (s > e.ta * 0.5 && s < c.len - e.tb * 0.5 && this.fits(r)) return { ...r, ok: true }; best = best || r; } return { ...best, ok: false };
  }
  put(kind, spot, more = {}) {
    const K = LOTS[kind], l = { ...spot, id: this.next++, kind, built: 0, age: 0, v: Math.floor(this.rand() * 1000), stock: {}, coming: {}, out: 0, busy: 0, prog: 0, made: 0, seen: 0, ...more }; delete l.ok;
    delete l.berth; if (K.slots) { l.slots = Array.from({ length: K.slots }, () => ({ g: null, n: 0 })); l.only = l.only || null; }
    if (kind === "factory") { l.make = l.make || this.wanted(); l.model = RECIPES[l.make].kind; } else l.model = l.model || K.models[l.v % K.models.length]; this.lots.set(l.id, l); if (this.cells) this.cell(l); this.settle(l); if (K.area) this.works(); this.ver++; return l;
  }
  /** What a new factory makes, when nobody says: what there's most of nearby without a use. */
  wanted() { const made = {}; for (const l of this.lots.values()) { const g = this.makes(l); if (g) made[g] = (made[g] || 0) + 1; if (l.kind === "factory") for (const i in RECIPES[l.make].in) made[i] = (made[i] || 0) - 1; } let best = "planks", top = -9; for (const g in RECIPES) { const v = Math.min(...Object.keys(RECIPES[g].in).map((i) => made[i] || 0)) - 0.5 * [...this.lots.values()].filter((l) => l.make === g).length; if (v > top) { top = v; best = g; } } return best; }
  makes(l) { return l.make || LOTS[l.kind].makes; }
  setMake(l, g) { l.make = g; l.model = RECIPES[g].kind; l.stock = {}; l.out = 0; l.prog = 0; this.ver++; }

  // ---- Fields and woods -------------------------------------------------------------------------------------------------------------------
  /** A piece of land between two corners, squared up with the farm or the road next to it. */
  areaSpot(type, a, b) {
    const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2; let turn = 0, top = 34; for (const l of this.lots.values()) if (LOTS[l.kind].area === type) { const d = Math.hypot(l.x - mx, l.z - mz); if (d < top) { top = d; turn = l.a; } } if (top === 34) { const f = this.roads.front(mx, mz, 30); if (f) { const o = f.e.curve.at(f.s); turn = Math.atan2(o.tz, -o.tx); } }
    const c = Math.cos(turn), s = Math.sin(turn), dx = b[0] - a[0], dz = b[1] - a[1], r = { x: mx, z: mz, a: turn, w: Math.abs(dx * c - dz * s), d: Math.abs(dx * s + dz * c), type }; r.ok = r.w >= 4 && r.d >= 4 && r.w <= 60 && r.d <= 60 && this.fits(r); r.small = r.w < 4 || r.d < 4; return r;
  }
  putArea(r) { const a = { x: r.x, z: r.z, a: r.a, w: r.w, d: r.d, type: r.type, id: this.next++, v: Math.floor(this.rand() * 1000), grow: this.rand() }; this.areas.set(a.id, a); if (this.quiet) return a; this.works(); this.ver++; return a; }
  /** Shares the land out again among the farms and lumber camps. */
  works() { for (const a of this.areas.values()) a.of = this.owner(a); for (const l of this.lots.values()) if (LOTS[l.kind].area) this.workLand(l); }
  /** The farm (or lumber camp) that works a piece of land: the nearest, within reach. */
  owner(a) { let best = 0, d = 46; for (const l of this.lots.values()) if (LOTS[l.kind].area === a.type) { const q = this.away(a, l.x, l.z); if (q < d) { d = q; best = l.id; } } return best; }
  workLand(l) { let m = 0; for (const a of this.areas.values()) if (a.of === l.id) m += a.w * a.d; l.land = m; }

  // ---- Stations -----------------------------------------------------------------------------------------------------------------------------
  /** Where a station would come: along the road, tracks at the back. `n` tracks. */
  stationSpot(x, z, n = 2, len = TRAIN + 4.6, pax = false) { const d = deep(pax, n), w = len + 2 * ST.fan, s = this.spot("factory", x, z, w, d); if (!s) return null; return { ...s, n, len, pax }; }
  putStation(s, more = {}) {
    const st = { id: this.next++, rect: { x: s.x, z: s.z, a: s.a, w: s.w, d: s.d }, n: s.n, len: s.len, slots: [], coming: {}, busy: 0, moved: 0, name: more.name || null, world: false, pax: !!s.pax, mode: "both", q: [], ...more }; this.stations.set(st.id, st); this.tracksOf(st); for (let k = 0; k < (st.pax ? 0 : more.yards ?? 2); k++) this.addYard(st, true); this.changed(); return st;
  }
  most(st) { return Math.floor(st.len / ST.slot); }
  /** The tracks: a fan from one switch at each end. The ends stay where they are when tracks are added at the back. */
  tracksOf(st) {
    const r = st.rect, f = r.d / 2, y = (k) => f - trackAt(st.pax, k), L = st.len / 2, P = (u, v) => this.world(r, u, v), R = this.rails; if (!st.tracks) { const [ax, az] = P(-L - ST.fan, y(0)), [bx, bz] = P(L + ST.fan, y(0)); st.in = R.node(ax, az, 0).id; st.out = R.node(bx, bz, 0).id; st.tracks = []; }
    const a = R.nodes.get(st.in), b = R.nodes.get(st.out); for (let k = st.tracks.length; k < st.n; k++) st.tracks.push(R.edge("rail", a, b, fan([a.x, a.z], P(-L, y(k)), P(L, y(k)), [b.x, b.z]), { own: st.id })); R.refresh();
  }
  /** What a station would take up with one more track. */
  grown(st) { const r = st.rect, more = deep(st.pax, st.n + 1) - deep(st.pax, st.n), d = r.d + more, [x, z] = this.world(r, 0, -more / 2); return { x, z, a: r.a, w: r.w, d }; }
  addTrack(st) { if (st.n >= 8) return false; const g = this.grown(st); if (!st.world && !this.fits(g, st)) return false; st.rect = g; st.n++; this.tracksOf(st); this.changed(); return true; }
  addYard(st, quiet = false) { if (st.pax || st.slots.length >= this.most(st)) return false; st.slots.push({ g: null, n: 0 }); if (!quiet) this.ver++; return true; }
  room(st, g) { if (st.world) return 60; let r = 0; const most = this.wants(st, g) > 0 ? Math.max(1, st.slots.length >> 1) : 1; let own = 0, free = 0; for (const s of st.slots) if (s.g === g) { own++; r += HEAP - s.n; } else if (!s.g) free++; r += HEAP * Math.min(free, Math.max(0, most - own)); return r - Object.entries(st.coming).reduce((a, [k, n]) => a + (k === g ? n : 0), 0); }
  /** The same for storage and a terminal: `only` is the one good it's for, if you chose one. Goods on their way that have no
   *  place yet will need one of the empty pieces. */
  space(l, g) {
    if (l.built < 1 || (l.only && l.only !== g)) return 0; let r = 0, own = 0, free = 0; for (const s of l.slots) if (s.g === g) { own++; r += HEAP - s.n; } else if (!s.g) free++; for (const k in l.coming) if (k !== g && l.coming[k] > 0.5 && !l.slots.some((s) => s.g === k)) free--;
    if (l.kind === "port") for (const k of this.brings) if (k !== g && !l.slots.some((s) => s.g === k) && !(l.coming[k] > 0.5)) free--;        // a place for each thing a ship brings
    return r + HEAP * Math.max(0, Math.min(free, (l.only ? l.slots.length : LOTS[l.kind].most) - own)) - (l.coming[g] || 0);
  }
  /** Does this good leave by ship? What ships bring doesn't. */
  bySeaToo(g) { return this.exports(g) && !this.brings.includes(g); }
  has(st, g) { let n = 0; for (const s of st.slots) if (s.g === g) n += s.n; return n; }
  stow(st, g, n) { for (const s of [...st.slots].sort((a, b) => (b.g === g) - (a.g === g) || b.n - a.n)) { if (n <= 0) break; if (s.g !== g && s.g) continue; const k = Math.min(n, HEAP - s.n); if (k > 0) { s.g = g; s.n += k; n -= k; } } return n; }
  take(st, g, n) { let got = 0; for (const s of [...st.slots].sort((a, b) => a.n - b.n)) { if (s.g !== g || got >= n) continue; const k = Math.min(n - got, s.n); s.n -= k; got += k; if (!s.n) s.g = null; } return got; }
  /** Can a train go from a to b, and get back again some way? With track that's one way it may have to go round. */
  joined(a, b) { return a !== b && !a.pax === !b.pax && this.trains.dist(a, b) < Infinity && this.returns(b, a); }
  returns(b, a) { const m = this.trains.memo, k = b.id + "~" + a.id; let r = m.get(k); if (r !== undefined) return r; r = this.trains.dist(b, a) < Infinity; if (!r) { const open = [b], got = new Set(open); while (!r && open.length) { const c = open.pop(); for (const o of this.stations.values()) if (!got.has(o) && !o.pax === !b.pax && this.trains.dist(c, o) < Infinity) { if (o === a) { r = true; break; } got.add(o); open.push(o); } } } m.set(k, r); return r; }

  /** Trains come by themselves: as many as the tracks can handle, always with some track left to pass on. */
  fixTrains() {
    const T = this.trains, sts = [...this.stations.values()], seen = new Set(); for (const t of [...T.list]) { const ok = this.stations.has(t.at) && t.trail.every(([e]) => this.rails.edges.get(e.id) === e) && (!t.to || this.stations.has(t.to)); if (!ok) T.remove(t); }
    for (const s of sts) {
      if (seen.has(s)) continue; const net = [s]; seen.add(s); for (const a of net) for (const o of sts) if (!seen.has(o) && this.joined(a, o)) { seen.add(o); net.push(o); } const have = T.list.filter((t) => net.some((o) => o.id === t.at)), tracks = net.reduce((a, o) => a + o.n, 0), want = net.length < 2 ? 0 : clamp(Math.floor(tracks * 0.7), 1, 16);
      for (let k = have.length; k < want; k++) { const o = [...net].sort((a, b) => T.spots(b).length - T.spots(a).length)[0]; if (T.spots(o).length < 1) break; T.add(o); } for (let k = have.length; k > want; k--) { const t = have.find((o) => o.state === "stop" && T.list.includes(o)); if (t) T.remove(t); }
    }
  }
  loadOf(t) { return t.cargo.reduce((a, c) => a + (c ? c.n : 0), 0); }
  /** What waits at `st` that another station wants, or the world does: [good, how much] in order of how much there is. */
  bound(st, to) { const out = []; if (st.mode === "in" || to.mode === "out") return out; if (st.world) { for (const g of this.imports) { const n = Math.min(10, this.wants(to, g)); if (n > 1) out.push([g, n]); } return out; } const all = {}; for (const s of st.slots) if (s.g) all[s.g] = (all[s.g] || 0) + s.n; for (const g in all) { const here = this.wants(st, g), n = Math.floor(all[g]); if (n < 1) continue; if (to.world) { if (!this.exports(g) || here > 4 || this.elsewhere(st, g)) continue; out.push([g, n]); } else if (this.wants(to, g) > here && this.room(to, g) > 3) out.push([g, Math.min(n, this.room(to, g))]); } return out.sort((a, b) => b[1] - a[1]); }
  elsewhere(st, g) { for (const o of this.stations.values()) if (o !== st && !o.world && o.mode !== "out" && this.joined(st, o) && this.wants(o, g) > 6 && this.room(o, g) > 6) return true; return false; }
  /** Loads of a good that places near a station still want. */
  wants(st, g) { if (st.world) return 0; const k = st.id + g, m = this.wantMemo ||= new Map(), o = m.get(k); if (o && this.time - o[0] < 4) return o[1]; let n = 0; if (st.e) for (const l of this.users(g)) { const c = this.needs(l, g); if (c > 0 && l.e && Math.hypot(l.x - st.rect.x, l.z - st.rect.z) < 200 && this.traffic.time2(st.e, st.s, l.e, l.s) < 58) n += c; } if (st.e && this.bySeaToo(g)) for (const l of this.ships.ports) if (l.e && Math.hypot(l.x - st.rect.x, l.z - st.rect.z) < 200 && this.traffic.time2(st.e, st.s, l.e, l.s) < 58) n += clamp(this.space(l, g), 0, 20); m.set(k, [this.time, n]); return n; }
  runTrains(dt) {
    const T = this.trains;
    for (const t of T.step(dt)) this.events.push({ type: "train", t });
    for (const t of T.list) {
      if (t.state !== "stop") continue; const st = this.stations.get(t.at); if (!st) continue; t.work = (t.work || 0) - dt; if (t.work > 0) continue; t.work = 0.32; if (st.pax) { this.board(t, st); continue; }
      // One load at a time: first out, then in.
      const w = t.cargo.findIndex((c) => c && c.at !== st.id); if (w >= 0) { const c = t.cargo[w]; if (st.world || !this.stow(st, c.g, 1)) { c.n--; st.moved++; this.stats.rail++; this.moves.push([this.time, 1]); this.railed(1); if (st.world) this.used(c.g, 1, st, "rail"); if (c.n <= 0) t.cargo[w] = null; } else if (t.time > 40) t.cargo[w] = null; continue; }
      if (t.time < 2.5) continue; if (!t.aim) {
        // Where to: what can go along counts most, then what waits there. Not worth a trip yet? Then wait a while.
        let best = null, top = 0, load = 0; for (const o of this.stations.values()) { if (!this.joined(st, o) || !T.spots(o).length) continue; const n = Math.min(WAGONS * LOAD, this.bound(st, o).reduce((a, q) => a + q[1], 0)), p = this.pull(o), v = n + Math.min(24, p) * 0.45; if (v > top) { top = v; best = o; load = n; } } if (best && top < 10 && load < 9 && t.time < 24) continue; if (!best && t.time > 24) { const go = [...this.stations.values()].filter((o) => this.joined(st, o) && T.spots(o).length); best = go[Math.floor(this.rand() * go.length)] || null; } if (!best) continue; t.aim = best.id; t.since = t.time; }
      const to = this.stations.get(t.aim); if (!to || !this.joined(st, to)) { t.aim = null; continue; }
      const full = t.cargo.every((c) => c && c.n >= LOAD); if (!full && t.time - t.since < 22) { const b = this.bound(st, to).filter(([g]) => t.cargo.some((c) => !c || (c.g === g && c.n < LOAD))); if (b.length) { const [g] = b[0], got = st.world ? 1 : this.take(st, g, 1); if (got) { let k = t.cargo.findIndex((c) => c && c.g === g && c.n < LOAD); if (k < 0) { k = t.cargo.findIndex((c) => !c); t.cargo[k] = { g, n: 0, at: st.id }; } t.cargo[k].n += got; } continue; } if (t.time - t.since < 5 && this.loadOf(t)) continue; }
      if (T.go(t, st, to)) { t.aim = null; t.time = 0; this.events.push({ type: "depart", t }); }
      // No way there for a long time: what was loaded goes back into the yard, and the train looks for another trip.
      else if (t.time - t.since > 45) { t.cargo.forEach((c, k) => { if (c && c.at === st.id && !st.world) c.n = this.stow(st, c.g, c.n); if (c && (st.world || c.n <= 0)) t.cargo[k] = null; }); if (!t.cargo.some((c) => c && c.at === st.id)) t.aim = null; else t.since = t.time; }
    }
    for (const c of this.crossings) { c.shut = false; for (const t of T.list) for (const [e, dir, at] of t.trail) if (e === c.rail) { const p = at + (dir > 0 ? c.t : e.curve.len - c.t); if (t.head > p - (t.v > 0.2 ? 13 : 1) && t.head - TRAIN < p + 1) c.shut = true; } }
  }
  /** What waits at a station for a train, less what the trains on their way there can take. */
  pull(st) { if (st.world) return 0; let n = 0; for (const o of this.stations.values()) if (o !== st && !o.world && this.joined(st, o)) for (const q of this.bound(st, o)) n += q[1]; for (const t of this.trains.list) if (t.to === st.id || t.at === st.id) n -= 20; return Math.max(0, n); }

  // ---- People by train ------------------------------------------------------------------------------------------------------------------------
  // Where no road leads to where people live, a works has only the people a passenger train brings. They walk from their
  // home to the station, wait on the platform, ride, walk to the works, do a shift, and go back. Nobody is only a number.
  /** Who can get where: which roads hang together, and who lives or works near a passenger station. */
  reach() {
    if (this.reachVer === this.ver) return; this.reachVer = this.ver; const R = this.roads; if (this.compVer !== R.ver) { this.compVer = R.ver; this.comp = new Map(); let c = 0; for (const n of R.nodes.values()) { if (this.comp.has(n.id)) continue; const open = [n]; this.comp.set(n.id, ++c); while (open.length) for (const i of open.pop().edges) { const e = R.edges.get(i); for (const m of [e.a, e.b]) if (!this.comp.has(m)) { this.comp.set(m, c); open.push(R.nodes.get(m)); } } } }
    const of = (l) => (l.e ? this.comp.get(l.e.a) : -1), live = new Set(); let any = false; for (const g of this.gates) if (g.node.edges.length) live.add(this.comp.get(g.node.id)); for (const l of this.lots.values()) if (LOTS[l.kind].people && l.e) { live.add(of(l)); any = true; } this.live = any ? live : null;
    for (const l of this.lots.values()) { l.comp = of(l); l.far = any && !!LOTS[l.kind].jobs && !!l.e && !live.has(l.comp); l.crew ||= 0; l.due ||= 0; l.px = null; }
    for (const s of this.stations.values()) if (s.pax) { s.homes = []; s.works = []; } for (const s of this.stations.values()) if (s.pax && s.e) { const c = of(s); for (const l of this.around(s.rect.x, s.rect.z, 100)) { const K = LOTS[l.kind], d = Math.hypot(l.x - s.rect.x, l.z - s.rect.z); if (l.comp !== c || l.built < 1) continue; if (K.people && d < 62) s.homes.push(l); if (K.jobs && d < (l.far ? 100 : 40) && (!l.px || d < l.pd)) { if (l.px) l.px.works = l.px.works.filter((o) => o !== l); l.px = s; l.pd = d; s.works.push(l); } } }
  }
  /** Pieces of road no car can get to: nobody lives there and nothing leads there. */
  carless() { this.reach(); return this.live ? [...this.roads.edges.values()].filter((e) => !this.live.has(this.comp.get(e.a))) : []; }
  /** How many come by train at most: everybody where there's no other way, a few where people can drive. */
  seats(l) { const j = LOTS[l.kind].jobs; return l.far ? j : Math.min(18, Math.floor(j * 0.3)); }
  /** How fast a place works: at full speed with everybody there. */
  pace(l) { return l.far ? LAZY + (1 - LAZY) * Math.min(1, (l.crew || 0) / (LOTS[l.kind].jobs * 0.85)) : 1; }
  /** The next station on the way from a to b, over any number of others. */
  hop(a, b) {
    const m = this.hops ||= new Map(), k = a.id + ">" + b.id; if (m.has(k)) return m.get(k); const all = [...this.stations.values()].filter((s) => s.pax), d = new Map([[b, 0]]), open = [b];
    while (open.length) { open.sort((p, q) => d.get(p) - d.get(q)); const c = open.shift(); for (const o of all) if (this.joined(o, c)) { const v = d.get(c) + this.trains.dist(o, c) + 30; if (!(d.get(o) <= v)) { d.set(o, v); if (!open.includes(o)) open.push(o); } } }
    for (const o of all) { let best = null, top = Infinity; for (const n of all) if (d.has(n) && this.joined(o, n)) { const v = this.trains.dist(o, n) + 30 + d.get(n); if (v < top) { top = v; best = n; } } m.set(o.id + ">" + b.id, o === b ? null : best); } return m.get(k) ?? null;
  }
  waiting(st, to = null) { let n = 0; for (const g of st.q) if (!to || this.hop(st, this.stations.get(g.to) || st) === to) n += g.n; return n; }
  /** Along the pavement from one place to another, as points with how far along each is. Known until the roads change. */
  footpath(a, b) {
    const m = this.paths ||= new Map(), k = a.id + ">" + b.id; if (m.has(k)) return m.get(k); let out = null; const r = a.e && b.e ? this.traffic.route(a.e, a.s, b.e, b.s, true) : null;
    if (r) {
      const door = (l) => { const q = l.rect || l; return this.world(q, 0, q.d / 2 - (l.rect ? 2 : 0.4)); }, P = [[...door(a), 0]], o = {}, end = door(b), [le, ld] = r[r.length - 1], side = le.curve.near(...end).side * ld;
      r.forEach(([e, dir], i) => { const c = e.curve, s0 = i ? (dir > 0 ? e.ta : c.len - e.tb) : a.s, s1 = i === r.length - 1 ? b.s : dir > 0 ? c.len - e.tb : e.ta, n = Math.max(1, Math.ceil(Math.abs(s1 - s0) / 3)), l = side * dir * (e.k.half - 0.3); for (let j = 0; j <= n; j++) { const s = s0 + (s1 - s0) * j / n; c.at(s, o); P.push([o.x - o.tz * l, o.z + o.tx * l, this.roads.h(e, s)]); } });
      P.push([...end, 0]); let len = 0; const L = P.map((p, i) => (len += i ? Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) : 0)); out = { P, L, len };
    } m.set(k, out); return out;
  }
  walk(a, b, n, g, then) { const path = this.footpath(a, b); if (!path || this.walkers.length > 420) this.later.push([this.time + (path ? path.len / WALK : 6), then, g]); else this.walkers.push({ path, s: 0, i: 0, n, g, v: WALK * (0.85 + this.rand() * 0.3), c: Math.floor(this.rand() * 8), then }); }
  /** Now and then somebody sets off to work, or home. */
  people(dt) {
    this.reach(); const P = [...this.stations.values()].filter((s) => s.pax && s.e); if (P.length < 2) return; const some = (a) => a[Math.floor(this.rand() * a.length)];
    // Who is on the way is counted anew, so that nobody goes missing when a station or a works is cleared.
    if ((this.tallyT = (this.tallyT || 0) - dt) < 0) { this.tallyT = 6; const due = new Map(), add = (g) => { if (g && g.work) due.set(g.lot, (due.get(g.lot) || 0) + g.n); }; for (const s of P) { s.q = s.q.filter((g) => this.stations.get(g.to) && this.hop(s, this.stations.get(g.to))); s.q.forEach(add); } for (const t of this.trains.list) (t.riders || []).forEach(add); for (const w of this.walkers) add(w.g); for (const q of this.later) add(q[2]); for (const l of this.lots.values()) if (l.px || l.due) l.due = due.get(l.id) || 0; }
    for (const st of P) {
      const from = P.filter((o) => o !== st && o.homes.length && this.hop(o, st)); if (!from.length) continue; const home = () => { const w = from.map((o) => o.homes.length), all = w.reduce((a, b) => a + b, 0); let r = this.rand() * all; for (let k = 0; k < w.length; k++) if ((r -= w[k]) < 0) return from[k]; return from[0]; };
      for (const l of st.works) {
        if (!l.e) continue; if (l.crew >= 1 && this.rand() < dt * l.crew / SHIFT / 2) { const n = Math.min(Math.floor(l.crew), 1 + Math.floor(this.rand() * 3)), o = home(), h = some(o.homes); l.crew -= n; const g = { n, to: o.id, home: h.id, work: false }; this.walk(l, st, n, g, () => st.q.push(g)); }
        const gap = this.seats(l) - l.crew - l.due; if (gap >= 1 && this.rand() < dt * Math.min(0.4, gap * 0.04)) { const n = Math.min(gap, 1 + Math.floor(this.rand() * 3)), o = home(), h = some(o.homes); if (o.q.length > 160) continue; const g = { n, to: st.id, lot: l.id, home: h.id, work: true }; l.due += n; this.walk(h, o, n, g, () => o.q.push(g)); }
      }
    }
  }
  /** A passenger train at a platform: everybody out, then in, and off to where most people want to go. */
  board(t, st) {
    t.riders ||= []; let n = 9; while (n > 0 && t.riders.length && t.riders[t.riders.length - 1].at !== st.id) { const g = t.riders.pop(); n -= g.n; if (g.to !== st.id) { st.q.push(g); continue; } st.moved += g.n; this.stats.trips += g.n; this.fare(g.n, "train"); const l = this.lots.get(g.work ? g.lot : g.home); if (l && l.e) this.walk(st, l, g.n, g, () => { if (g.work) { l.crew += g.n; l.due = Math.max(0, l.due - g.n); } }); }
    if (n < 9 || t.time < 3) return; const T = this.trains;
    if (!t.aim) { let best = null, top = -99; for (const o of this.stations.values()) { if (!this.joined(st, o) || !T.spots(o).length) continue; let k = 0; for (const q of T.list) if (q !== t && (q.to === o.id || q.at === o.id && !q.to || q.aim === o.id)) k++; const v = Math.min(80, this.waiting(st, o)) + 0.6 * Math.min(80, this.waiting(o)) + (o.id !== t.last ? 14 : 0) - 30 * k; if (v > top) { top = v; best = o; } } if (!best) return; t.aim = best.id; t.since = t.time; }
    const to = this.stations.get(t.aim); if (!to || !this.joined(st, to)) { t.aim = null; return; }
    let on = t.riders.reduce((a, g) => a + g.n, 0), got = 0; for (let k = 0; k < st.q.length && got < 14 && on < SEATS - 3; k++) { const g = st.q[k]; if (this.hop(st, this.stations.get(g.to) || st) !== to) continue; st.q.splice(k--, 1); g.at = st.id; t.riders.unshift(g); on += g.n; got += g.n; }
    // It leaves when nobody comes any more, or when it's full: not with everybody still on the stairs.
    if (t.time < 7 || (got && on < SEATS - 3 && t.time - t.since < 15)) return; if (T.go(t, st, to)) { t.last = st.id; t.aim = null; t.time = 0; this.events.push({ type: "depart", t }); } else if (t.time - t.since > 20) t.aim = null;
  }
  stroll(dt) { const W = this.walkers; let gone = false; for (const w of W) { w.s0 = w.s; w.s += w.v * dt; if (w.s >= w.path.len) { w.then(); gone = w.over = true; } } if (gone) this.walkers = W.filter((w) => !w.over); }

  // ---- The metro ---------------------------------------------------------------------------------------------------------------------------------
  /** Where a stop would come: on level, straight track near a place. `level`: only track on that level. Without it, what
   *  lies highest comes first. A stop in a tunnel gets its stairs in the pavement of a street nearby. */
  stopSpot(x, z, level = null) {
    let best = null; for (const e of this.metro.edges.values()) { const q = e.curve.near(x, z), h = this.metro.h(e, q.s); if (q.d < 5 && (level === null || levelOf(h) === level) && (!best || (!!best.e.k.whole !== !!e.k.whole ? !e.k.whole : q.d < best.d - 0.05))) best = { e, ...q }; } if (!best) return null; const { e } = best, c = e.curve, L = c.len, p = {}, q = {}, T = e.k.tram === true ? this.roads.edges.get(e.road) : null, W = e.k.whole ? DEEP : T ? 2.7 : 2.4; if (e.k.tram === true && !T) return null;
    const straight = (s) => { c.at(s - W, p); c.at(s + W, q); const h0 = this.metro.h(e, s - W), h1 = this.metro.h(e, s + W); return p.tx * q.tx + p.tz * q.tz > (e.k.whole ? 0.9 : 0.985) && Math.abs(h0 - h1) < 0.02 && Math.abs(h0 - levelOf(h0) * HIGH) < 0.02; }, lo = T ? T.ta - e.at + W : W, hi = T ? T.curve.len - T.tb - e.at - W : L - W, mid = clamp(best.s, Math.min(lo, L / 2), Math.max(L / 2, hi)); let s = mid; for (let k = 0; k < 24 && !straight(s); k++) s = clamp(mid + (k % 2 ? -1 : 1) * Math.ceil(k / 2) * 0.8, 0, L);
    const o = c.at(s), a = Math.atan2(o.tx, o.tz), h = this.metro.h(e, s); if (e.k.whole) { const r = { x: o.x, z: o.z, a, w: 3.8, d: 2 * DEEP, h, deep: true, plaza: false }; r.ent = this.entrance(r); r.why = !straight(s) || L < 2 * W ? "straight" : [...this.stops.values()].some((t) => t.deep && Math.abs(t.h - h) < 1 && Math.hypot(t.x - r.x, t.z - r.z) < 2 * DEEP + 5) ? "near" : !r.ent ? "stairs" : null; r.ok = !r.why; return r; }
    if (T) { const r = { x: o.x, z: o.z, a, w: 2 * T.k.half, d: 2 * W, h, tram: true, plaza: false }; r.why = Math.abs(h) > 0.05 ? "ground" : !straight(s) || s < lo - 0.01 || s > hi + 0.01 ? "straight" : [...this.stops.values()].some((t) => !t.deep && Math.abs(t.h - h) < 1 && Math.hypot(t.x - r.x, t.z - r.z) < 9) ? "near" : null; r.ok = !r.why; return r; }
    const road = this.roads.snap(o.x, o.z, 1.2, { lo: -COVER }), r = { x: o.x, z: o.z, a, w: 4, d: 4, h, plaza: !(road.edge || road.node) }; r.ok = straight(s) && ![...this.stops.values()].some((t) => !t.deep && Math.abs(t.h - h) < 1 && Math.hypot(t.x - r.x, t.z - r.z) < 9) && this.wet(r.x, r.z) < -1; if (r.ok && r.plaza) for (const l of this.near2(r.x, r.z, 3)) if (this.overlap(r, l)) r.ok = false; return r;
  }
  /** Where the stairs to a stop in a tunnel come up: in the pavement of the nearest street, or on open ground above it. */
  entrance(r) {
    let best = null; const o = {}, mine = [...this.stops.values()].filter((s) => s.ent && !(s.x === r.x && s.z === r.z)).map((s) => s.ent);
    for (const e of this.roads.edges.values()) {
      const c = e.curve, R = 16; if (!e.k.front || r.x < c.x0 - R || r.x > c.x1 + R || r.z < c.z0 - R || r.z > c.z1 + R) continue;
      for (let s = e.ta + 2; s <= c.len - e.tb - 2; s += 1.1) { c.at(s, o); const d = Math.hypot(o.x - r.x, o.z - r.z); if (d > R || (best && d >= best.far) || Math.abs(this.roads.h(e, s)) > 0.05 || this.wet(o.x, o.z) > -2 || this.crossings.some((q) => q.road === e && Math.abs(q.s - s) < 3)) continue; const side = -o.tz * (r.x - o.x) + o.tx * (r.z - o.z) >= 0 ? 1 : -1, l = side * (e.k.asph + e.k.half) / 2, x = o.x - o.tz * l, z = o.z + o.tx * l; if (mine.some((q) => Math.hypot(q.x - x, q.z - z) < 3)) continue; best = { x, z, a: Math.atan2(o.tx, o.tz), w: 0.8, d: 1.9, far: d, road: e.id, s, side, plaza: false }; }
    }
    if (best) return best; const p = { x: r.x, z: r.z, a: r.a, w: 2.4, d: 2.6, plaza: true }; return this.fits(p) ? p : null;
  }
  putStop(r) { const s = { x: r.x, z: r.z, a: r.a, w: r.w, d: r.d, h: r.h, deep: !!r.deep, tram: !!r.tram, ent: r.ent || null, plaza: r.plaza, id: this.next++, wait: 0 }; this.stops.set(s.id, s); this.changed(); return s; }
  /** The way of a line over a piece of track: right round when it's a ring, else the longest way a train can go. [[edge, dir, from], …] */
  course(part) {
    const N = this.metro, legs = [], ends = new Set(), S = new Set(part.map((e) => e.id)), ours = (n) => n.edges.filter((i) => S.has(i)); let ring = true; for (const e of part) for (const i of [e.a, e.b]) { const m = ours(N.nodes.get(i)).length; if (m !== 2) ring = false; if (m === 1) ends.add(i); }
    if (ring) { let e = part[0], dir = 1, at = 0; do { legs.push([e, dir, at]); at += e.curve.len; const n = N.nodes.get(dir > 0 ? e.b : e.a), f = N.edges.get(ours(n).find((i) => i !== e.id)); if (!f) return { legs, len: at, loop: false }; e = f; dir = f.a === n.id ? 1 : -1; } while (e !== part[0] && legs.length <= part.length); return { legs, len: at, loop: true }; }
    let best = null; for (const i of ends) {
      const n0 = N.nodes.get(i), e0 = N.edges.get(ours(n0)[0]), open = [{ c: 0, e: e0, dir: e0.a === i ? 1 : -1, prev: null }], got = new Set();
      while (open.length) { let k = 0; for (let j = 1; j < open.length; j++) if (open[j].c < open[k].c) k = j; const q = open.splice(k, 1)[0], id = q.e.id * q.dir; if (got.has(id)) continue; got.add(id); const c = q.c + q.e.curve.len, n = N.nodes.get(q.dir > 0 ? q.e.b : q.e.a); if (!best || c > best.c) best = { c, q }; for (const j of ours(n)) { const f = N.edges.get(j); if (N.runs(n, q.e, f, 0.4)) open.push({ c, e: f, dir: f.a === n.id ? 1 : -1, prev: q }); } }
    }
    if (!best) return null; const way = []; for (let q = best.q; q; q = q.prev) way.push(q); let at = 0; for (const q of way.reverse()) { legs.push([q.e, q.dir, at]); at += q.e.curve.len; } return { legs, len: at, loop: false };
  }
  /** Lines: every piece of track with two stops or more on it. Trains go to and fro over its longest way, or round a ring. */
  fixMetro() {
    const N = this.metro, old = this.lines, parts = []; this.lines = []; for (const s of this.stops.values()) { let best = null; for (const e of N.edges.values()) { const q = e.curve.near(s.x, s.z); if (q.d < 1 && (!best || q.d < best.d) && Math.abs(N.h(e, q.s) - s.h) < (s.tram ? 0.05 : 1) && (e.k.tram === true) === !!s.tram) best = { e, ...q }; } s.on = best; if (!best) this.stops.delete(s.id); else if (s.deep && !(s.ent.plaza || this.roads.edges.has(s.ent.road))) s.ent = this.entrance(s) || { ...s.ent, plaza: true }; }
    const split = (E) => { const S = new Set(E.map((e) => e.id)); for (const e0 of E) { if (!S.has(e0.id)) continue; const part = [], open = [e0]; S.delete(e0.id); while (open.length) { const e = open.pop(); part.push(e); for (const n of [e.a, e.b]) for (const i of N.nodes.get(n).edges) if (S.has(i)) { S.delete(i); open.push(N.edges.get(i)); } } parts.push(part); } }; split([...N.edges.values()]);
    for (const part of parts) {
      const way = this.course(part); if (!way) continue; const tram = part[0].k.tram === true;
      // In a road lines may cross: what the longest one leaves over is a line of its own.
      if (tram) { const used = new Set(way.legs.map((q) => q[0])), rest = part.filter((e) => !used.has(e)); if (rest.length && used.size) split(rest); }
      const { legs, len, loop } = way, stops = []; for (const s of this.stops.values()) { const l = legs.find((q) => q[0] === s.on.e); if (l) stops.push({ s, d: l[2] + (l[1] > 0 ? s.on.s : l[0].curve.len - s.on.s) }); } stops.sort((p, q) => p.d - q.d);
      if (stops.length < 2) continue; const key = legs.map((l) => l[0].id).join() + "|" + stops.map((q) => q.s.id).join(), was = old.find((o) => o.key === key), first = stops[0].d, last = stops[stops.length - 1].d, run = loop ? len : last - first, n = clamp(Math.round(run / 60), 1, 8) + (loop && run < 90 ? 1 : 0);
      const gap = (a, b) => clamp(Math.abs(stops[b].d - stops[a].d) - 11, 3, 8), l = { key, legs, len, loop, stops, first, last, cross: [gap(0, 1), gap(stops.length - 1, stops.length - 2)], color: this.lines.length, tram }; if (tram) this.rails2(l); l.lim = this.limits(l);
      l.trains = was ? was.trains : Array.from({ length: n }, (_, k) => { const d = loop ? len * k / n : first + run * (k + 0.5) / n; return { d, d0: d, dir: k % 2 ? -1 : 1, v: 0, wait: 0, on: 0, held: 0 }; }); this.lines.push(l);
    }
  }
  /** How fast a train may go at every unit of a line, both ways: slower in a bend, and braking in time for it. In a subway
   *  tunnel the bends are wide and nothing crosses: full speed everywhere. */
  limits(l) {
    const n = Math.ceil(l.len), top = new Float32Array(n + 1), o = {}, p = {}, K = l.legs[0][0].k; if (K.whole) { top.fill(K.speed); return [top, top]; } for (let i = 0; i <= n; i++) { this.along(l, i - 1, o); this.along(l, i + 1, p); const t = Math.acos(clamp(o.tx * p.tx + o.tz * p.tz, -1, 1)); top[i] = clamp(Math.sqrt(4.2 * 2 / Math.max(0.01, t)), l.tram ? 2.6 : 3.6, o.e.sp || 9); }
    return [1, -1].map((dir) => { const v = top.slice(); for (let k = 0; k < (l.loop ? 2 : 1); k++) for (let j = 0; j <= n; j++) { const i = dir > 0 ? n - j : j; let q = i + dir; if (q < 0 || q > n) { if (!l.loop) continue; q = q < 0 ? n : 0; } v[i] = Math.min(v[i], Math.sqrt(v[q] * v[q] + 5)); } return v; });
  }
  /** The middle of the track, d units along a line. */
  along(l, d, o) { const u = l.loop ? ((d % l.len) + l.len) % l.len : clamp(d, 0, l.len); let a = 0, b = l.legs.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (l.legs[m][2] <= u) a = m; else b = m - 1; } const [e, dir, at] = l.legs[a], s = dir > 0 ? u - at : e.curve.len - (u - at); e.curve.at(s, o); o.e = e; o.h = this.metro.h(e, s); if (dir < 0) { o.tx = -o.tx; o.tz = -o.tz; } return o; }
  /** On which side a train keeps: 1 is right, seen along the line. A train that turned round at an end changes track over the
   *  crossing just past the stop, not in the station. */
  side(l, d, dir) { if (l.loop) return dir; const a = dir > 0 ? d - l.first : l.last - d, t = clamp((a - 3) / l.cross[dir > 0 ? 0 : 1], 0, 1); return dir * (2 * t * t * (3 - 2 * t) - 1); }
  /** How far beside the middle of the track a train is, seen along the line. In a road there's no room for a crossing at the
   *  ends: both tracks come together at the last stop there. */
  offset(l, d, dir) {
    if (!l.tram) return 0.46 * this.side(l, d, dir); const u = l.loop ? ((d % l.len) + l.len) % l.len : clamp(d, 0, l.len), i = Math.min(l.off.length - 2, Math.floor(u)), q = l.off[i] + (l.off[i + 1] - l.off[i]) * (u - i); return dir * q * this.apart(l, d);
  }
  apart(l, d) { if (l.loop) return 1; const f = (a, x) => { const t = clamp((a - 2.8) / x, 0, 1); return t * t * (3 - 2 * t); }; return Math.min(f(d - l.first, l.cross[0]), f(l.last - d, l.cross[1])); }

  // ---- Metro in the road ---------------------------------------------------------------------------------------------------------------------
  // The track lies in the lanes of a road ("lane": trains and cars queue behind one another) or on a strip in the middle ("mid":
  // nothing in the way but junctions). At a junction the train goes first: it shuts it, waits until it's empty, and passes.
  /** What a line in a road needs to know: the road under each leg, the junctions as [from, to] along it, and how far apart the tracks lie. */
  rails2(l) {
    const R = this.roads, N = this.metro, n = l.legs.length; l.cross = l.cross.map((x) => Math.min(5, x)); l.zones = []; const road = (k) => { const q = l.legs[k]; return q && q[0].road ? R.edges.get(q[0].road) : null; };
    /** How far leg k's track still lies inside the junction at its end (1) or its start (-1). */
    const into = (k, end) => { const q = l.legs[k], r = road(k); if (!r) return 0; const [e, dir] = q, hi = dir * end > 0, w = hi ? r.curve.len - e.at - e.curve.len : e.at, t = hi ? r.tb : r.ta; return Math.max(0, t - w); };
    for (let k = 0; k < n; k++) {
      const [e, dir, at] = l.legs[k], end = at + e.curve.len, next = k + 1 < n ? k + 1 : l.loop ? 0 : -1, prev = k ? k - 1 : l.loop ? n - 1 : -1; if (e.over) { l.zones.push({ id: e.over, from: at - (prev < 0 ? 0 : into(prev, 1)), to: end + (next < 0 ? 0 : into(next, -1)) }); continue; }
      const m = N.nodes.get(dir > 0 ? e.b : e.a), o = m.over && R.nodes.get(m.over); if (o && next >= 0 && o.edges.length > 2) l.zones.push({ id: o.id, from: end - into(k, 1), to: end + into(next, -1) });
    }
    const raw = Array.from({ length: Math.ceil(l.len) + 2 }, (_, i) => this.along(l, Math.min(i, l.len), {}).e.off); l.off = Float32Array.from(raw, (_, i) => { let s = 0, c = 0; for (let j = -3; j <= 3; j++) { const q = raw[l.loop ? (i + j + raw.length) % raw.length : clamp(i + j, 0, raw.length - 1)]; s += q; c++; } return s / c; }); l.track = (d, o) => { this.along(l, d, o); o.off = l.off[clamp(Math.round(d), 0, l.off.length - 1)]; };
  }
  /** The road under a stretch [lo, hi] of a line, seen by a train that goes in direction dir: { r, rd: its direction on that road,
   *  u(d): how far along the lanes of that direction }. */
  *below(l, lo, hi, dir) {
    for (const m of l.loop ? [-l.len, 0, l.len] : [0]) for (const [e, way, at0] of l.legs) { const at = at0 + m, len = e.curve.len; if (at > hi || at + len < lo || !e.road) continue; const r = this.roads.edges.get(e.road); if (!r) continue; const rd = way * dir, s = (d) => e.at + (way > 0 ? d - at : len - (d - at)); yield { r, rd, at, len, s, u: (d) => (rd > 0 ? s(d) - r.ta : r.curve.len - r.tb - s(d)) }; }
  }
  /** How far a train in the road can go: to the car in front, to a junction it can't have yet, to a closed level crossing. */
  clearWay(l, t, free, was, now) {
    const T = this.traffic, dir = t.dir, head = t.d + dir * 2.3, look = t.v * t.v / 5 + 4, far = head + dir * (look + 14), lo = Math.min(head, far), hi = Math.max(head, far); let car = 1e9, slow = 1e9;
    for (const q of this.below(l, lo, hi, dir)) {
      const k = q.r.k, uh = q.u(head); if (k.tlane >= 0 && (q.rd > 0 || !k.oneway)) for (const o of T.lane(q.r, q.rd, k.tlane).list) { if (o.tram || o.s < uh) continue; const g = o.s - o.len - uh - 0.45; if (g < car) car = g; if (o.v < 1 && g < slow) slow = g; }
      if (k.tlane === 0 && T.outs.length && (q.rd > 0 || !k.oneway)) { const t = T.lane(q.r, q.rd, 0); for (const o of T.outs) if (o[0] === t && o[1] > uh) car = Math.min(car, Math.max(0, o[1] - o[2] - uh - 0.45)); }       // backing out of a yard
      for (const c of this.crossings) if (c.road === q.r && c.shut) { const g = (c.s - q.s(head)) * q.rd - 1.6; if (g > -1 && g < free) free = Math.max(0, g); }
    }
    // At an end both tracks come together: not while somebody stands on the other lane there.
    if (!l.loop) { const c = 2.8 + l.cross[dir > 0 ? 1 : 0], stop = dir > 0 ? l.last : l.first, g = (stop - head) * dir - c + 3; if (g > -0.3 && g < look) { const a = stop - dir * c, b = stop + dir * 2.6; let busy = false; for (const q of this.below(l, Math.min(a, b), Math.max(a, b), -dir)) { const k = q.r.k; if (!(k.tlane >= 0) || (q.rd < 0 && k.oneway)) continue; const L = T.lane(q.r, q.rd, k.tlane), u = [q.u(a), q.u(b)], u0 = Math.min(...u) - 0.5, u1 = Math.max(...u) + 0.5; if (L.list.some((o) => !o.tram && o.s > u0 && o.s - o.len < u1) || T.outs.some((o) => o[0] === L && o[1] > u0 && o[1] - o[2] < u1)) busy = true; } if (busy && (t.patient = (t.patient || 0) + this.dt) < 10) free = Math.min(free, Math.max(0, g)); else if (!busy) t.patient = 0; } }
    let next = null, D = 1e9; for (const z of l.zones) { let g = dir > 0 ? z.from - head : head - z.to; if (l.loop) g = ((g + 1) % l.len + l.len) % l.len - 1; if (g > -0.15 && g < D) { D = g; next = z; } }
    if (next && D < look) {
      const n = this.roads.nodes.get(next.id), size = next.to - next.from, mine = (now.get(next.id) || was.get(next.id) || l) === l; let go = mine && car > D - 0.3;       // not first in the lane? Then let who's in front go
      if (go && slow < D + size + 5) go = false; if (go) { now.set(next.id, l); if (n && n.linkVer === T.era && t.held < 12 && n.links.some((q) => (q.held || q.list.length) && T.meets(q, l))) go = false; }
      if (!go) { free = Math.min(free, Math.max(0, D - 0.1)); } t.held = go || t.v > 0.3 ? 0 : t.held + this.dt;
    }
    return Math.min(free, Math.max(0, car));
  }
  /** Which junctions a train stands on, and which lanes it takes up. */
  shutWays(now) {
    const keep = this.traffic.keep; keep.clear(); for (const l of this.lines) if (l.tram) for (const z of l.zones) keep.set(z.id, l);
    const G = [], T = this.traffic; for (const l of this.lines) if (l.tram) for (const t of l.trains) {
      const lo = t.d - 2.3, hi = t.d + 2.3; for (const z of l.zones) for (const m of l.loop ? [-l.len, 0, l.len] : [0]) if (z.from + m < hi - 0.1 && z.to + m > lo + 0.1) now.set(z.id, l);
      // Where both tracks come together it takes up both lanes, and keeps who follows it at a distance: it has to come back.
      const both = this.apart(l, t.d) < 0.97, to = l.loop ? 0 : t.d - l.first < l.last - t.d ? -1 : 1;
      for (const dir of both ? [t.dir, -t.dir] : [t.dir]) for (const q of this.below(l, lo, hi, dir)) { const k = q.r.k; if (!(k.tlane >= 0) || (q.rd < 0 && k.oneway)) continue; const a = Math.max(lo, q.at), b = Math.min(hi, q.at + q.len), u = [q.u(a), q.u(b)], lane = T.lane(q.r, q.rd, k.tlane), s = Math.min(lane.len, Math.max(...u)); let len = s - Math.min(...u); if (both && dir === to) len += l.cross[to > 0 ? 1 : 0] + 1; if (s <= 0 || s - len >= lane.len) continue; G.push({ lane, s, len, v: dir === t.dir ? t.v : 0 }); }
    }
    T.setTrams(G);
  }
  runMetro(dt) {
    const T = this.traffic, was = T.shut, now = new Map(), any = this.lines.some((l) => l.tram); this.dt = dt; if (any) this.shutWays(now); for (const l of this.lines) for (const t of l.trains) {
      t.d0 = t.d; if (t.wait > 0) { t.wait -= dt; if (t.wait <= 0 && !l.loop) { if (Math.abs(t.d - l.first) < 0.3) t.dir = 1; else if (Math.abs(t.d - l.last) < 0.3) t.dir = -1; } continue; }
      const ahead = (d) => { const k = (d - t.d) * t.dir; return l.loop ? ((k % l.len) + l.len) % l.len : k; }; let g = 1e9, s = null; for (const q of l.stops) { const k = ahead(q.d); if (k > 0.05 && k < g) { g = k; s = q; } } if (!s) { t.dir = -t.dir; continue; }
      let free = g; for (const o of l.trains) if (o !== t && o.dir === t.dir) { const k = ahead(o.d) - 7; if (k > -6 && k < free) free = Math.max(0, k); }
      // An end has one platform in use: wait before the crossing until it's free and the train there has changed track.
      const end = l.loop ? 0 : t.dir > 0 ? l.last : l.first; if (!l.loop && s.d === end) { const x = l.cross[t.dir > 0 ? 1 : 0], hold = Math.min(x + 8, Math.abs((t.dir > 0 ? l.stops[l.stops.length - 2] : l.stops[1]).d - end)); if (g > hold - 0.5 && l.trains.some((o) => o !== t && Math.abs(o.d - end) < x + 6)) free = Math.min(free, Math.max(0, g - hold)); }
      if (l.tram) free = this.clearWay(l, t, free, was, now);
      const fast = l.legs[0][0].k.whole, lim = l.lim[t.dir > 0 ? 0 : 1], go = Math.min(lim[clamp(Math.round(t.d), 0, lim.length - 1)], Math.sqrt(2 * (fast ? 4 : 2.5) * Math.max(0, free)) + 0.05); t.v = t.v < go ? Math.min(go, t.v + (fast ? 4 : 2.4) * dt) : Math.max(go, t.v - 6 * dt); const step = Math.min(t.v * dt, Math.max(0, free)); t.d += step * t.dir;
      if (g - step < 0.06) { t.d = s.d; t.v = 0; t.wait = 2.2; const off = Math.round(t.on * (0.3 + this.rand() * 0.4)); t.on -= off; const on = Math.min(Math.floor(s.s.wait), 90 - t.on); t.on += on; s.s.wait -= on; this.stats.rides += on; if (on) this.fare(on, "metro"); }
      if (l.loop) { const w = t.d >= l.len ? -l.len : t.d < 0 ? l.len : 0; t.d += w; t.d0 += w; if (t.wait > 0) t.d0 = t.d - clamp(t.d - t.d0, -1, 1); }
    }
    if (any) this.shutWays(now); else if (T.trams.length) { T.setTrams([]); T.keep.clear(); } T.shut = now;
    if (this.lines.length) for (const s of this.stops.values()) { if (!s.near || s.nearVer !== this.ver || this.time > s.nearT) { s.nearVer = this.ver; s.nearT = this.time + 12; s.near = 1; for (const l of this.around(s.x, s.z, 30)) if (Math.hypot(l.x - s.x, l.z - s.z) < 30) s.near += (this.folks(l) || LOTS[l.kind].jobs || 0) * 0.5; } s.wait = Math.min(120, s.wait + s.near * dt * 0.006); }
  }

  // ---- Cargo -------------------------------------------------------------------------------------------------------------------------------------
  /** How many loads of g a place still wants. */
  needs(l, g) { if (l.built < 1) return 0; const on = (l.stock[g] || 0) + (l.coming[g] || 0); if (l.kind === "factory") return RECIPES[l.make].in[g] ? 8 - on : 0; const u = LOTS[l.kind].uses; return u && u[g] ? (LOTS[l.kind].cap || 4) - on : 0; }
  /** Loads are gone for good: at a place (a lot), or out into the world. by: "work", "eat", "road", "rail", "sea" or "air". */
  used(g, n, at, by) { if (by === "work") return; this.stats[by === "road" || by === "rail" || by === "sea" ? "out" : "used"] += n; this.recent.push([this.time, g, n]); }
  /** Something was made. */
  makesOne(l, g) { l.made++; if (l.kind === "factory") this.stats.made++; }
  /** A train brought loads where they had to be. */
  railed() {}
  /** A ship left a terminal. */
  sailed() {}
  /** People paid for a ride. */
  fare() {}
  /** May this good leave for the world? */
  exports() { return true; }
  /** How many people live in a place now. */
  folks(l) { return LOTS[l.kind].people || 0; }
  /** Is there enough in the yard for a truck to leave? */
  ready(l) { return l.out >= 3; }
  /** How much storage wants a load of g. Up to half full it comes before the world outside, so that there's always something
   *  for factories, shops and builders; the other half takes what trains and ships can't. */
  buffer(l, g) { const full = this.has(l, g) / HEAP / (l.only ? l.slots.length : LOTS[l.kind].most); return full < 0.5 ? 50 : 80 - 60 * full; }
  /** Sends what's ready to the best place for it: a customer by road, or a station when the train is the better way, a
   *  terminal for a ship, or storage. `own`: who sends it, when that's no maker: "station", "depot" or "port". */
  dispatch() {
    const ports = this.ships.ports.filter((l) => l.e && l.built >= 1 && this.ships.reached(l)), stores = [...this.lots.values()].filter((l) => l.kind === "depot" && l.e && l.built >= 1), sts = [...this.stations.values()].filter((s) => !s.world && !s.pax && s.e && s.slots.length), T = this.traffic, V = (g) => (C.goods[g].tier ? 1 : 0);
    const best = (from, e, s, g, n, own = null) => {
      let top = -999, pick = null; const offer = (v, o) => { if (v > top) { top = v; pick = o; } };
      for (const l of this.users(g)) { const w = this.needs(l, g); if (w < (own === "depot" && !l.want ? 2 : 1) || !l.e || l === from) continue; const t = T.time2(e, s, l.e, l.s); if (t < (own === "depot" ? NEAR : 999)) offer(70 - t * 1.1 + Math.min(6, w), { to: l, n: Math.min(3, w, n) }); }
      if (own !== "port" && this.bySeaToo(g)) { const k = own === "depot" ? Math.floor(this.has(from, g) - HEAP * (from.only ? from.slots.length : 1) / 2) : n; if (k >= 1) for (const l of ports) if (this.space(l, g) >= 2) { const t = T.time2(e, s, l.e, l.s); if (t < 110) offer(this.bySea + V(g) * 6 - t * (own ? 0.4 : 0.9), { to: l, n: Math.min(3, k) }); } }
      if (!own || own === "port") for (const l of stores) if (this.space(l, g) >= 2) { const t = T.time2(e, s, l.e, l.s); if (t < NEAR) offer(this.buffer(l, g) - t * 1.1, { to: l, n: Math.min(3, n) }); }
      if (!own) {
        for (const a of sts) { if (a.mode === "in" || this.room(a, g) < 2) continue; const t = T.time2(e, s, a.e, a.s); if (t > 90) continue; let v = -99; for (const b of this.stations.values()) { if (b.mode === "out" || !this.joined(a, b)) continue; const w = b.world ? (this.wants(a, g) > 4 || !this.exports(g) ? 0 : 1) : this.wants(b, g); if (b.world && w) v = Math.max(v, this.byRail + V(g) * 6); else if (!b.world && w > 2) v = Math.max(v, 52); } if (v > -99) offer(v - t * 1.1, { to: a, n: Math.min(3, n) }); }
        if (this.exports(g)) for (const q of this.gates) { if (!q.e) continue; const t = T.time2(e, s, q.e, q.s); if (t < 999) offer((V(g) ? 16 : 6) - t * 0.5, { to: q, n: Math.min(3, n) }); }
      } if (pick) pick.v = top; return pick;
    };
    this.trade(); for (const l of this.makers) { const K = LOTS[l.kind], g = this.makes(l); if (!K.trucks || !g || l.built < 1 || !l.e || l.busy >= K.trucks || !this.ready(l)) continue; const p = best(l, l.e, l.s, g, Math.floor(l.out)); if (p && this.send(l, p.to, g, p.n)) { l.out -= p.n; l.sent = this.time; } }
    for (const st of sts) { if (st.busy >= 5 + st.slots.length * 2) continue; const goods = new Set(st.slots.filter((s) => s.g && s.n >= 1).map((s) => s.g)); let top = null; for (const g of goods) { const p = best(st, st.e, st.s, g, this.has(st, g), "station"); if (p && (!top || p.v > top.v)) { top = p; top.g = g; } } if (top && this.send(st, top.to, top.g, top.n)) this.take(st, top.g, top.n); }
    for (const l of [...stores, ...this.ships.ports]) {
      if (!l.e || l.built < 1 || l.busy >= LOTS[l.kind].trucks) continue; let top = null; for (const g of new Set(l.slots.filter((s) => s.g && s.n >= 1).map((s) => s.g))) { if (l.kind === "port" && this.bySeaToo(g)) continue; const p = best(l, l.e, l.s, g, Math.floor(this.has(l, g)), l.kind); if (p && (!top || p.v > top.v)) { top = p; top.g = g; } }
      if (top && this.send(l, top.to, top.g, top.n)) this.take(l, top.g, top.n);
    }
  }
  send(from, to, g, n) { const v = this.traffic.start("truck", this.door(from), this.door(to), { g, n, home: from.id, target: to.id || 0, gate: !!to.gate, pace: 0.92 + this.rand() * 0.14 }); if (!v) return false; from.busy++; if (to.coming) to.coming[g] = (to.coming[g] || 0) + n; return true; }
  lost(list) { for (const v of list) { if (v.kind !== "truck") continue; if (v.n) { const t = this.lots.get(v.target) || this.stations.get(v.target); if (t && t.coming) t.coming[v.g] = Math.max(0, (t.coming[v.g] || 0) - v.n); } const h = this.lots.get(v.home) || this.stations.get(v.home); if (h) h.busy = Math.max(0, h.busy - 1); } }
  /** Loads arrive at a lot. */
  deliver(t, g, n) { t.stock[g] = (t.stock[g] || 0) + n; }
  arrive(v) {
    if (v.kind === "car") { if (v.back || v.to.gate) return; if (this.rand() < 0.8) { const from = this.lots.get(v.target), to = this.lots.get(v.home); if (from && to && from.e && to.e) this.later.push([this.time + 4 + this.rand() * 16, () => { const a = this.lots.get(v.target), b = this.lots.get(v.home); if (a && b && a.e && b.e) this.traffic.start("car", this.door(a), this.door(b), { tint: v.tint, back: true, home: v.home, target: v.home }); }]); } return; }
    const t = this.lots.get(v.target) || this.stations.get(v.target); if (v.n) { this.moves.push([this.time, v.n]); if (t) { t.coming[v.g] = Math.max(0, (t.coming[v.g] || 0) - v.n); if (t.slots) this.stow(t, v.g, v.n); else this.deliver(t, v.g, v.n); } else if (v.gate) this.used(v.g, v.n, v.to, "road"); }
    const h = this.lots.get(v.home) || this.stations.get(v.home); if (!h) return; if (v.n && h.e) { const from = v.gate ? { ...this.gates.find((q) => q.gate === v.to.gate) } : t && t.e ? this.door(t) : null; if (from) { const go = () => { const b = this.lots.get(v.home) || this.stations.get(v.home); if (!b || !b.e || !this.traffic.start("truck", v.gate ? from : this.door(this.lots.get(v.target) || this.stations.get(v.target) || b), this.door(b), { g: v.g, n: 0, home: v.home, target: v.home, pace: v.pace })) { if (b) b.busy = Math.max(0, b.busy - 1); } }; this.later.push([this.time + (v.gate ? 6 : 1.3), go]); return; } } h.busy = Math.max(0, h.busy - 1);
  }

  // ---- Time passes -----------------------------------------------------------------------------------------------------------------------------------
  step(dt) {
    this.time += dt; for (const g of this.gates) { const n = g.node; if (!n.edges.length) { g.e = null; continue; } g.e = this.roads.edges.get(n.edges[0]); g.s = g.e.a === n.id ? 0.1 : g.e.curve.len - 0.1; g.x = n.x; g.z = n.z; const d = this.roads.leave(g.e, n); g.a = Math.atan2(d[0], d[1]); }
    // Buildings: a few times a second is enough, and those where nothing happens do nothing.
    this.econ = (this.econ || 0) + dt; if (this.econ > 0.19) { const dt = this.econ; this.econ = 0; if (this.busyVer !== this.ver) { this.busyVer = this.ver; this.active = [...this.lots.values()].filter((l) => this.acts(l)); } for (const l of this.active) this.work(l, dt); }
    if (this.later.length) { const now = this.later.filter((q) => q[0] <= this.time); if (now.length) { this.later = this.later.filter((q) => q[0] > this.time); for (const q of now) q[1](); } }
    for (const v of this.traffic.step(dt)) if (v.there) this.arrive(v); else this.lost([v]);
    this.runTrains(dt); this.ships.step(dt); this.runMetro(dt); this.stroll(dt); this.tick += dt; if (this.tick > 0.4) { this.people(this.tick); this.tick = 0; this.dispatch(); this.drivers(); this.recent = this.recent.filter((q) => this.time - q[0] < 60); this.moves = this.moves.filter((q) => this.time - q[0] < 60); }
  }
  /** Does anything happen in this lot by itself? */
  acts(l) { const K = LOTS[l.kind]; return l.built < 1 || l.kind === "factory" || !!K.makes || !!K.uses; }
  /** Loads a minute that the land (or what's under it) gives. */
  rate(l) { const K = LOTS[l.kind]; return K.area ? Math.min(12, l.land / 34) : K.rate; }
  /** A building goes up, a factory makes things, a mine digs, a shop uses up what it has. */
  work(l, dt) {
    if (l.built < 1) { l.built = Math.min(1, l.built + dt / (LOTS[l.kind].w > 6 ? 9 : 5)); if (l.built >= 1) { l.up = false; this.ver++; this.events.push({ type: "built", l }); } return; }
    const K = LOTS[l.kind]; l.age += dt;
    if (l.kind === "factory") { const R = RECIPES[l.make]; l.full = l.out >= 8; l.short = Object.keys(R.in).find((g) => (l.stock[g] || 0) < R.in[g]) || null; l.run = !!l.e && !l.full && !l.short; if (l.run) { l.prog += dt / R.time * this.rush * this.pace(l); if (l.prog >= 1) { l.prog = 0; for (const g in R.in) { l.stock[g] -= R.in[g]; this.used(g, R.in[g], l, "work"); } l.out++; this.makesOne(l, l.make); } } }
    else if (K.makes) { const r = this.rate(l) * this.pace(l); l.full = l.out >= 10; l.run = !l.full && r > 0 && !!l.e; if (l.run) { l.out += r * dt / 60; l.prog += r * dt / 60; if (l.prog >= 1) { l.prog--; this.makesOne(l, K.makes); } } }
    this.eat(l, dt); if (l.kind === "airport") l.fly = ((l.fly || 0) + dt / 34) % 1;
  }
  eat(l, dt) { const K = LOTS[l.kind]; if (K.uses) for (const g in K.uses) if (l.stock[g] > 0) { const n = Math.min(l.stock[g], K.uses[g] * dt / 60 * 1.6); l.stock[g] -= n; l.ate = (l.ate || 0) + n; if (l.ate >= 1) { l.ate--; this.used(g, 1, l, "eat"); } } }
  /** Loads delivered in the last minute, by truck and by train. */
  get flow() { let n = 0; for (const q of this.moves) n += q[1]; return n * 60 / Math.max(20, Math.min(60, this.time)); }
  get pop() { this.trade(); return this.folk; }
  /** People who drive: from home to work or a shop and back, and traffic that only passes by. */
  drivers() {
    const L = this.traffic.list; let cars = 0; for (const v of L) if (v.kind === "car") cars++; const pop = this.pop, most = Math.min(CARS, 14 + pop / 26); this.reach(); for (let k = 0; k < 1 + most / 90 && cars < most; k++, cars++) this.trip(); }
  /** Does somebody from a take the car to b? */
  drives() { return true; }
  trip() {
    if (this.rand() < 0.5 && this.gates.length > 1) { const g = this.gates.filter((q) => q.e), a = g[Math.floor(this.rand() * g.length)], b = g[Math.floor(this.rand() * g.length)]; if (a && b && a !== b) this.traffic.start("car", a, b, { shy: true, tint: Math.floor(this.rand() * 8), pace: 0.88 + this.rand() * 0.24 }); }
    if (this.dVer !== this.ver) { this.dVer = this.ver; const all = [...this.lots.values()].filter((l) => l.e); this.from = all.filter((l) => LOTS[l.kind].people); this.to = all.filter((l) => LOTS[l.kind].jobs); }
    if (this.from.length && this.to.length) { const a = this.from[Math.floor(this.rand() * this.from.length)]; let b = null, top = 1e9; for (let k = 0; k < 3; k++) { const c = this.to[Math.floor(this.rand() * this.to.length)], d = Math.hypot(c.x - a.x, c.z - a.z); if (c.comp === a.comp && d < top) { top = d; b = c; } } if (b && this.lots.has(a.id) && this.lots.has(b.id) && a.e && b.e && this.drives(a, b)) this.traffic.start("car", this.door(a), this.door(b), { shy: true, tint: Math.floor(this.rand() * 8), home: a.id, target: b.id, pace: 0.9 + this.rand() * 0.2 }); }
  }

  // ---- Clearing, and undo -----------------------------------------------------------------------------------------------------------------------------------
  /** What's at a place: { lot }, { station }, { stop }, { area } or { edge, net }. On another level than 0 only what lies on
   *  that level; without one, everything but what's hidden in a tunnel. `pad`: this much beside a way still counts, `top`: nothing higher than this. */
  at(x, z, level = 0, pad = 0, top = 99) {
    for (const s of this.stops.values()) { const e = s.ent; if (level ? levelOf(s.h) === level && (s.deep ? this.away(s, x, z) === 0 : Math.hypot(s.x - x, s.z - z) < 2) : e ? Math.hypot(e.x - x, e.z - z) < 1.3 : Math.hypot(s.x - x, s.z - z) < (s.tram ? 1.3 : 2)) return { stop: s }; }
    if (!level) { for (const l of this.lots.values()) if (this.away(l, x, z) === 0) return { lot: l }; for (const l of this.ships.ports) if (this.away(l.berth, x, z) === 0) return { lot: l }; for (const s of this.stations.values()) if (!s.world && this.away(s.rect, x, z) === 0) return { station: s }; }
    let best = null; for (const net of [this.metro, this.roads, this.rails]) for (const e of net.edges.values()) { if (e.own || e.k.tram === true) continue; const c = e.curve, r = (net === this.metro ? 0.9 : e.k.half) + pad; if (x < c.x0 - r || x > c.x1 + r || z < c.z0 - r || z > c.z1 + r) continue; const q = c.near(x, z); if (q.d >= r) continue; const h = net.h(e, q.s); if (level ? levelOf(h) !== level : h < -COVER || h > top) continue; if (!best || (net !== best.net ? false : h > best.h + 1 || (Math.abs(h - best.h) <= 1 && q.d < best.d))) best = { edge: e, net, h, d: q.d, s: q.s }; } if (best) return best;
    if (!level) for (const a of this.areas.values()) if (this.away(a, x, z) === 0) return { area: a }; return null;
  }
  clear(x, z, level = 0) {
    const o = this.at(x, z, level); if (!o) return false; if (o.lot) { this.lots.delete(o.lot.id); this.cells = null; if (LOTS[o.lot.kind].area) this.works(); } else if (o.area) { this.areas.delete(o.area.id); this.works(); } else if (o.stop) this.stops.delete(o.stop.id);
    else if (o.station) { const s = o.station; this.stations.delete(s.id); for (const e of s.tracks) this.rails.drop(e); this.rails.refresh(); }
    else { const { edge: e, net } = o, a = net.nodes.get(e.a), b = net.nodes.get(e.b); if (e.own || e.fixed) return false; net.drop(e); net.mend(a); net.mend(b); net.refresh(); if (net === this.metro) this.bend(); }
    this.changed(); return true;
  }
  snapshot() { return { roads: this.roads.keepAll(), rails: this.rails.keepAll(), metro: this.metro.keepAll(), lots: new Map([...this.lots].map(([k, l]) => [k, { l, x: l.x, z: l.z, w: l.w, make: l.make }])), areas: new Map(this.areas), stops: new Map(this.stops), heights: [...this.stops.values()].map((s) => [s, s.h]), stations: [...this.stations.values()].map((s) => ({ s, rect: s.rect, n: s.n, slots: s.slots.length, tracks: s.tracks.map((e) => e.id), len: s.len })) }; }
  undo(o) {
    this.cells = null; this.roads.restore(o.roads); this.rails.restore(o.rails); this.metro.restore(o.metro); this.lots = new Map([...o.lots].filter(([, q]) => !q.l.eaten).map(([k, q]) => { const { l } = q; if (l.w === q.w) { l.x = q.x; l.z = q.z; } if (q.make && l.make !== q.make) this.setMake(l, q.make); return [k, l]; }));   // what grew since then stays as it is
    this.areas = new Map(o.areas); this.stops = new Map(o.stops); for (const [s, h] of o.heights) s.h = h; this.tramSig = null; for (const g of this.gates) g.node = this.roads.nodes.get(g.gate) || g.node;
    this.stations = new Map(o.stations.map((q) => { const s = q.s; s.rect = q.rect; s.n = q.n; s.len = q.len; s.slots.length = Math.min(s.slots.length, q.slots); s.tracks = q.tracks.map((i) => this.rails.edges.get(i)); return [s.id, s]; })); for (const t of [...this.trains.list]) this.trains.remove(t); this.works(); this.changed();
  }
}
/** A station's track: from its first switch over a gentle S to its own line, along the platform, and back. One curve would
 *  not do, so this one is made of three and only looks like one. */
export function fan(a, p, q, b) {
  const l = Math.hypot(q[0] - p[0], q[1] - p[1]), d = [(q[0] - p[0]) / l, (q[1] - p[1]) / l], parts = [Curve.join(a, d, p, d, 0.5), Curve.make(p, q), Curve.join(q, d, b, d, 0.5)], c = Object.create(Curve.prototype); c.p = [a, p, q, b]; c.len = parts.reduce((s, k) => s + k.len, 0); c.n = Math.ceil(c.len); c.ds = c.len / c.n;
  for (const k of ["x", "z", "t", "tx", "tz"]) c[k] = new Float64Array(c.n + 1); const o = {}; for (let i = 0; i <= c.n; i++) { let s = i * c.ds, k = 0; while (k < 2 && s > parts[k].len) s -= parts[k++].len; parts[k].at(s, o); c.x[i] = o.x; c.z[i] = o.z; c.tx[i] = o.tx; c.tz[i] = o.tz; c.t[i] = i / c.n; }
  c.x0 = Math.min(...c.x); c.x1 = Math.max(...c.x); c.z0 = Math.min(...c.z); c.z1 = Math.max(...c.z); return c;
}
export { turnOf, HIGH, COVER, levelOf, RECIPE_OF };
