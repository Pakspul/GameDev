// Freightown: the game. A City is a Town (town.js: roads at any angle, tracks, stations, the metro, cargo that is really driven)
// where things cost money and a city grows: people move in where it's good to live, they buy what the shops have, builders
// order planks and steel to build higher, the world outside buys the rest. Every number is in config.js.
//
// What you pay follows from what stands there: worth() adds up everything on the map, and whatever you do costs the difference.
// So clearing something gives back exactly what it cost, and undo can never make or lose a dollar.
//
// Pure rules, no browser. `events` are what happened, for game.js to show.
import { CONFIG as C, GOODS, LEVELS } from "./config.js";
import { Town, LOTS, RECIPES, SIZE, HEAP } from "./town.js";
import { Curve, KINDS, HIGH, extras } from "./net.js";
import { makeLand, noise2 } from "./map.js";

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), TAU = 45, P = C.map.parcel;
const NX = 2 * SIZE.x / P, NZ = 2 * SIZE.z / P;                 // the squares the land is sold in
const CELL = 8, GX = 2 * SIZE.x / CELL, GZ = 2 * SIZE.z / CELL;  // the grid that smoke and greenery are kept in
/** Kinds that stand on what they dig up: { mine: "ore", … }, and what grows best where: { field: "fertile", wood: "forest" } */
export const DIGS = Object.fromEntries(Object.entries(C.ground).filter(([, g]) => !LOTS[g.kind].area).map(([k, g]) => [g.kind, k]));
export const GROWS = Object.fromEntries(Object.entries(C.ground).filter(([, g]) => LOTS[g.kind].area).map(([k, g]) => [LOTS[g.kind].area, k]));
/** Money by where it came from (and went to), as in the cargo sheet. */
export const MONEY = ["shop", "build", "export", "tax", "office", "metro", "upkeep"];

export class City extends Town {
  constructor(seed) {
    super(seed); this.seed = seed;
    this.s = { cash: C.start, time: 0, peak: 0, goal: 0, goals: C.goals.length, title: 0, all: false, counts: {}, market: {}, noExport: {} };
    this.imports = []; this.brings = []; this.rush = 1; this.byRail = 44; this.bySea = 50;                                         // nothing comes for nothing here, a recipe takes as long as it says, and trains and ships pay best
    this.money = Object.fromEntries(MONEY.map((k) => [k, 0]));
    this.stat = Object.fromEntries(GOODS.map((g) => [g, { made: 0, used: 0, shop: 0, build: 0, out: 0 }]));   // loads lately; perMin() makes a rate of it
    this.want = {}; this.supply = {}; for (const g in C.wants) { this.want[g] = 0; this.supply[g] = 0; }
    this.demand = { home: 1, shop: 0, work: 0 }; this.happy = C.happy.base; this.why = {}; this.popN = this.jobs = this.workers = this.upkeep = this.homeCap = this.sky = 0; this.target = 26; this.staff = 1; this.tEcon = this.tGrow = this.tUp = 0;
    this.smoke = new Float32Array(GX * GZ); this.green = new Float32Array(GX * GZ); this.price = new WeakMap(); this.land = new Uint8Array(NX * NZ);
    const [x0, z0, x1, z1] = C.map.core; for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const x = (i + 0.5) * P - SIZE.x, z = (j + 0.5) * P - SIZE.z; if (x > x0 && x < x1 && z > z0 && z < z1) this.land[j * NX + i] = 1; }
    this.ground = makeLand(seed); this.river = { curve: new Curve(this.ground.river.p), half: this.ground.river.half }; this.fray = noise2(seed + 11); this.outRail = this.ground.rail;
  }
  /** A new city: a road and a railway that come in from the west, and a road out on the far side. */
  static start(seed) {
    const c = new City(seed), { road, rail, out } = c.ground, R = c.roads, X = SIZE.x; c.quiet = true;
    const stub = (net, kind, a, x, z) => { const b = net.node(x, z); net.edge(kind, a, b, Curve.make([a.x, a.z], [b.x, b.z]), { fixed: true }); };
    stub(R, "street", c.gate(R, -X - 6, road, 0, 0, "west"), -X + 46, road); stub(R, "street", c.gate(R, X + 6, out, 0, 0, "east"), X - 14, out); R.refresh();
    const w = c.putStation({ x: -X - 42, z: rail - 1.3, a: Math.PI, w: 42.9, d: 14, n: 3, len: 20.9 }, { world: true, yards: 0, name: "world" }), ends = [w.in, w.out].map((i) => c.rails.nodes.get(i)).sort((a, b) => b.x - a.x);
    stub(c.rails, "rail", ends[0], -X + 18, ends[0].z); c.rails.refresh(); c.quiet = false; c.changed(); c.econ1(0); return c;
  }
  get free() { return false; }
  get pop() { return this.popN; }
  folks(l) { return l.people || 0; }

  // ---- The land ---------------------------------------------------------------------------------------------------------------
  /** Which square a place is in, or -1. */
  parcel(x, z) { const i = Math.floor((x + SIZE.x) / P), j = Math.floor((z + SIZE.z) / P); return i < 0 || j < 0 || i >= NX || j >= NZ ? -1 : j * NX + i; }
  /** The middle of a square. */
  middle(k) { return [(k % NX + 0.5) * P - SIZE.x, (Math.floor(k / NX) + 0.5) * P - SIZE.z]; }
  owned(x, z) { const k = this.parcel(x, z); return k >= 0 && !!this.land[k]; }
  inside(x, z, pad = 0) { return super.inside(x, z, pad) && (pad <= 0 ? this.owned(clamp(x, -SIZE.x, SIZE.x - 0.01), clamp(z, -SIZE.z, SIZE.z - 0.01)) : this.owned(x - pad, z - pad) && this.owned(x + pad, z - pad) && this.owned(x - pad, z + pad) && this.owned(x + pad, z + pad)); }
  blocks(plan, K, hs) { const r = super.blocks(plan, K, hs); if (r && r[0] === "edge") { const o = plan.curve.at(r[1]); if (super.inside(o.x, o.z, -0.5)) r[0] = "land"; } return r; }
  get bought() { let n = 0; for (const v of this.land) n += v; const [x0, z0, x1, z1] = C.map.core; return n - (x1 - x0) * (z1 - z0) / P / P; }
  landPrice() { return Math.round(C.land.price * C.land.step ** this.bought / 100) * 100; }
  /** Can you buy this square now? It has to lie next to yours. */
  forSale(k) { if (k < 0 || this.land[k] || (this.s.peak < C.land.from && !this.s.all)) return false; const i = k % NX, j = Math.floor(k / NX); return (i > 0 && !!this.land[k - 1]) || (i < NX - 1 && !!this.land[k + 1]) || (j > 0 && !!this.land[k - NX]) || (j < NZ - 1 && !!this.land[k + NX]); }
  buyLand(k) { const p = this.landPrice(); if (!this.forSale(k) || this.s.cash < p) return false; this.s.cash -= p; this.land[k] = 1; this.count("land"); this.ver++; return true; }
  /** What's in the ground here: "forest", "fertile", "ore", … or null. */
  /** The colour of the ground: [type, how much of it], a soft edge round every patch. */
  earth(x, z) { let t = null, m = 0; for (const s of this.ground.spots) { const d = Math.hypot(s.x - x, s.z - z); if (d > s.r * 1.25 + 5) continue; const f = clamp(0.5 + (s.r * (1 + 0.24 * this.fray(x * 0.09, z * 0.09)) - d) / 9, 0, 1); if (f > m) { t = s.type; m = f; } } return [t, m]; }
  soil(x, z) { for (const s of this.ground.spots) { const d = Math.hypot(s.x - x, s.z - z); if (d < s.r * 1.25 && d < s.r * (1 + 0.24 * this.fray(x * 0.09, z * 0.09))) return s.type; } return null; }
  /** Which part of a rectangle lies on this kind of ground, 0 to 1. */
  share(r, type) { let n = 0; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { const [x, z] = this.world(r, i * r.w / 5, j * r.d / 5); if (this.soil(x, z) === type) n++; } return n / 25; }
  spot(kind, ...a) { const r = super.spot(kind, ...a); if (r && r.ok && DIGS[kind] && this.share(r, DIGS[kind]) < 0.4) { r.ok = false; r.why = "ground_" + DIGS[kind]; } else if (r && !r.ok && !r.why && this.corners(r).some(([x, z]) => !this.owned(x, z))) r.why = "land"; return r; }
  areaSpot(type, a, b) { const r = super.areaSpot(type, a, b); r.good = this.share(r, GROWS[type]); if (!r.ok && !r.small && this.corners(r).some(([x, z]) => !this.owned(x, z))) r.why = "land"; return r; }
  /** Loads a minute a piece of land is good for. */
  yields(r) { const g = r.good ??= this.share(r, GROWS[r.type]); return r.w * r.d * (g + (1 - g) * C.raw.poor) / C.raw.area; }
  workLand(l) { l.land = 0; for (const a of this.areas.values()) if (a.of === l.id) l.land += this.yields(a); }
  rate(l) { return LOTS[l.kind].area ? Math.min(C.raw.rate, l.land || 0) : LOTS[l.kind].rate; }

  // ---- Money ------------------------------------------------------------------------------------------------------------------------
  perMin(v) { return v * 60 / TAU; }
  earn(n, kind) { this.s.cash += n; this.money[kind] += n; }
  say(e) { if (this.events.length < 300) this.events.push(e); }
  count(k, n = 1) { this.s.counts[k] = (this.s.counts[k] || 0) + n; }
  unlocked(id) { return this.s.all || !C.unlock[id] || this.s.peak >= C.unlock[id]; }

  /** What a way costs: by its length, dearer over water and above the ground, dearest below it. h(s) is its height along it. */
  priceOf(kind, curve, h = () => 0, tram = null) {
    if (C.build[kind]) return C.build[kind].cost; const K = C.ways[kind], n = Math.max(1, Math.ceil(curve.len / 4)); let f = n;
    if (!K.flat) { f = 0; for (let i = 0; i < n; i++) { const s = (i + 0.5) / n * curve.len, y = h(s) / HIGH; let k = y > 0.02 ? C.ways.up * y : y < -0.02 ? -C.ways.down * y : 0; if (y > -0.02) { const o = curve.at(s); if (this.wet(o.x, o.z) > -0.5) k = Math.max(k, C.ways.up); } f += 1 + k; } }
    return K.cost * curve.len * f / n + (tram ? C.ways[tram].cost * curve.len : 0);
  }
  planPrice(p, more = {}) { return Math.round(this.priceOf(p.kind, p.curve, (s) => p.a.h + (p.b.h - p.a.h) * s / p.curve.len, more.tram)); }
  /** What a stretch costs more (or less) as another kind of road, or with metro track in it. */
  changePrice(net, list, want) { let n = 0; for (const [e] of list) { const kind = want.kind || e.kind, tram = want.tram !== undefined ? want.tram : e.tram; n += this.priceOf(kind, e.curve, (s) => net.h(e, s), tram) - this.edgePrice(net, e); } return Math.round(n); }
  edgePrice(net, e) {
    if (e.fixed || e.own || e.k.tram === true) return 0; const a = net.nodes.get(e.a).h, b = net.nodes.get(e.b).h, key = `${e.kind}|${e.tram || ""}|${a.toFixed(2)}|${b.toFixed(2)}`, was = this.price.get(e.curve); if (was && was[0] === key) return was[1];
    const p = this.priceOf(e.kind, e.curve, (s) => net.h(e, s), e.tram); this.price.set(e.curve, [key, p]); return p;
  }
  areaPrice(r) { return r.w * r.d / 100 * C.build[r.type].cost; }
  stationPrice(st) { if (st.world) return 0; const B = C.build; return B[st.pax ? "halt" : "station"].cost + B.track.cost * (st.n - 2) + (st.pax ? 0 : B.yard.cost * (st.slots.length - 2)); }
  stopPrice(s) { return C.build[s.deep ? "substop" : s.tram ? "tramstop" : "stop"].cost; }
  /** What everything on the map cost. */
  worth() {
    let n = 0; for (const net of [this.roads, this.rails, this.metro]) for (const e of net.edges.values()) n += this.edgePrice(net, e);
    for (const l of this.lots.values()) n += l.paid || 0; for (const a of this.areas.values()) n += this.areaPrice(a); for (const s of this.stations.values()) n += this.stationPrice(s); for (const s of this.stops.values()) n += this.stopPrice(s); return n;
  }
  buy(fn, cost = null) {
    if (cost > 0 && cost > this.s.cash) return { ok: false, why: "money", cost: Math.round(cost) };
    const before = this.worth(), back = cost === null ? this.snapshot() : null, r = fn(); if (r === false || (r && r.ok === false)) return r; const paid = this.worth() - before;
    if (back && paid > 0 && paid > this.s.cash) { super.undo(back); return { ok: false, why: "money", cost: Math.round(paid) }; }
    this.s.cash -= paid; return r;
  }
  put(kind, spot, more = {}) { const l = super.put(kind, spot, { paid: C.build[kind].cost, ...more }); if (LEVELS[kind]) Object.assign(l, { people: 0, happy: C.happy.base, sup: 0, ...more }); return l; }

  // ---- Who buys what ---------------------------------------------------------------------------------------------------------------------
  takes(l) { const g = super.takes(l); if (l.want) for (const k in l.want) if (!g.includes(k)) g.push(k); return g; }
  needs(l, g) { if (l.want && l.want[g] > 0) return l.want[g] - (l.coming[g] || 0); return this.unlocked(g) ? super.needs(l, g) : 0; }
  /** A small yard needn't wait for a full truck. */
  ready(l) { return l.out >= 3 || (l.out >= 1 && this.time - (l.sent || 0) > 14); }
  exports(g) { return !this.s.noExport[g]; }
  exportPrice(g, by) { const m = this.s.market[g] || 0; return C.goods[g].price * Math.max(C.exportFloor, 1 - 0.6 * m / C.goods[g].depth) * (by === "rail" ? C.railPay : by === "sea" ? C.sea.pay : 1); }
  used(g, n, at, by) {
    super.used(g, n, at, by); const S = this.stat[g]; S.used += n; if (by !== "road" && by !== "rail" && by !== "sea") return;
    let sum = 0; for (let k = 0; k < n; k++) { sum += this.exportPrice(g, by); this.s.market[g] = Math.min(C.goods[g].depth * 1.6, (this.s.market[g] || 0) + (by === "sea" ? C.sea.press : 1)); }
    S.out += n; this.count("export", n); this.count("sold." + g, n); this.earn(sum, "export"); const o = by === "rail" ? { x: -SIZE.x + 18, z: this.ground.rail } : { x: clamp(at.x, -SIZE.x + 6, SIZE.x - 6), z: at.z }; this.say({ type: "sale", ...o, amount: sum, g });
  }
  makesOne(l, g) { super.makesOne(l, g); this.stat[g].made++; this.count("made." + g); }
  railed(n) { this.count("rail", n); }
  sailed() { this.count("ships"); }
  fare(n, by) { if (by === "metro") { this.count("riders", n); this.earn(n * C.metro.fare, "metro"); } else this.earn(n * C.train.fare, "metro"); }
  /** Loads somebody pays for: shops, offices, builders. */
  sold(l, g, n, pay, kind) { const sum = C.goods[g].price * pay * n; this.earn(sum, kind); this.stat[g].used += n; this.stat[g][kind] += n; this.count("sold." + g, n); this.say({ type: "sale", x: l.x, z: l.z, amount: sum, g }); }
  deliver(l, g, n) {
    if (l.want && l.want[g] > 0) { const k = Math.min(n, l.want[g]); l.want[g] -= k; n -= k; this.sold(l, g, k, C.home.pay, "build"); if (Object.values(l.want).every((v) => v < 1)) this.levelUp(l); }
    if (n > 0) super.deliver(l, g, n);
  }
  eat() {}                                                                       // shops, offices and planes: below, for money
  acts(l) { return l.built < 1 || l.kind === "factory" || l.kind === "airport" || !!LOTS[l.kind].makes; }
  pace(l) { return super.pace(l) * this.staff; }
  work(l, dt) { if (l.built < 1 && LEVELS[l.kind] && !l.go) return; const was = l.fly || 0; super.work(l, dt); if (l.kind === "airport" && (l.fly || 0) < was) this.takeOff(l); }
  /** A plane leaves with the best of what's there. */
  takeOff(l) {
    const A = C.airport; let room = A.plane, sum = 0, top = null; for (const g in A.takes) { const m = Math.min(room, Math.floor(l.stock[g] || 0)); if (!m) continue; l.stock[g] -= m; room -= m; top ||= g; sum += m * C.goods[g].price * A.takes[g]; this.stat[g].used += m; this.stat[g].out += m; this.count("sold." + g, m); this.count("export", m); }
    if (top) { l.made += A.plane - room; this.earn(sum, "export"); this.count("flights"); this.say({ type: "sale", x: l.x, z: l.z, amount: sum, g: top, by: "air" }); }
  }
  /** Loads a minute the town would buy of this. */
  wantOf(g) { const p = this.popN, b = C.buyers; return (p < b.all ? p : b.all + (p - b.all) * b.then) * C.wants[g] / 100 * (this.hasAirport ? C.airport.tourists : 1); }
  /** Residents buy from the shops: the goods are gone, the money is yours. */
  sell(dt) {
    let shops = null; const cap = (l) => LOTS[l.kind].cap || 4;
    for (const g in C.wants) {
      const need = this.wantOf(g); this.want[g] = Math.min(4 + this.popN / 60, this.want[g] + need / 60 * dt);
      while (this.want[g] >= 1) {
        shops ||= [...this.lots.values()].filter((l) => LEVELS[l.kind]?.[0] === "shop" && l.built >= 1); let best = null; for (const l of shops) if (LOTS[l.kind].uses[g] && (l.stock[g] || 0) >= 1 && (l.till || 0) <= this.s.time && (!best || l.stock[g] / cap(l) > best.stock[g] / cap(best))) best = l; if (!best) break;
        this.want[g] -= 1; best.stock[g] -= 1; best.till = Math.max(this.s.time, best.till || 0) + 60 / C.shop.rate[LEVELS[best.kind][1]]; best.made++; this.count("shop." + g); this.sold(best, g, 1, C.shop.pay, "shop");
      }
      this.supply[g] += ((need > 0.1 ? clamp(this.perMin(this.stat[g].shop) / need, 0, 1) : 0) - this.supply[g]) * Math.min(1, dt / 8);
    }
  }
  /** Offices wear out desks and computers: they buy new ones, and earn less without. */
  useUp(dt) {
    for (const l of this.lots.values()) if (LEVELS[l.kind]?.[0] === "office" && l.built >= 1) {
      let have = 0; const uses = Object.keys(LOTS[l.kind].uses); l.worn ||= {}; for (const g of uses) { const n = l.stock[g] || 0; if (n < 1) continue; have++; l.worn[g] = (l.worn[g] || 0) + dt * C.office.rate[LEVELS[l.kind][1]] / 60; if (l.worn[g] >= 1) { l.worn[g] -= 1; l.stock[g] -= 1; l.made++; this.sold(l, g, 1, C.office.pay, "shop"); } }
      l.sup = (l.sup || 0) + (have / uses.length - (l.sup || 0)) * Math.min(1, dt / 6);
    }
  }

  // ---- Time passes ----------------------------------------------------------------------------------------------------------------------------
  step(dt) { super.step(dt); this.s.time += dt; this.tEcon += dt; if (this.tEcon >= 0.5) { this.econ1(this.tEcon); this.tEcon = 0; } }
  econ1(dt) {
    const k = Math.exp(-dt / TAU), s = this.s; for (const g of GOODS) { const a = this.stat[g]; for (const i in a) a[i] *= k; if (s.market[g]) s.market[g] = Math.max(0, s.market[g] - C.goods[g].depth * dt / 60); } for (const m in this.money) this.money[m] *= k;
    this.sell(dt); this.useUp(dt); this.tGrow += dt; if (this.tGrow >= 1 || !dt) { this.grow(this.tGrow); this.tGrow = 0; }
  }
  /** Smoke, greenery, schools and the metro: what a place has nearby. */
  spread() {
    this.smoke.fill(0); this.green.fill(0); const all = [...this.lots.values()], big = []; const drop = (map, l, power, reach) => { const R = reach + l.w / 2; for (let j = Math.max(0, Math.floor((l.z - R + SIZE.z) / CELL)); j < Math.min(GZ, (l.z + R + SIZE.z) / CELL); j++) for (let i = Math.max(0, Math.floor((l.x - R + SIZE.x) / CELL)); i < Math.min(GX, (l.x + R + SIZE.x) / CELL); i++) { const d = Math.hypot((i + 0.5) * CELL - SIZE.x - l.x, (j + 0.5) * CELL - SIZE.z - l.z); if (d < R) map[j * GX + i] += power * (1 - d / R); } };
    for (const l of all) { l.near = null; l.school = l.clinic = false; if (l.kind === "park") drop(this.green, l, C.park.power, C.park.reach); else if ((l.kind === "school" || l.kind === "clinic") && l.built >= 1 && l.e) big.push(l); else if (l.built > 0) { const p = C.pollution[l.model] || C.pollution[l.kind]; if (p) drop(this.smoke, l, p, C.pollution.reach); } }
    for (const b of big) for (const l of this.around(b.x, b.z, C[b.kind].reach)) if (Math.hypot(l.x - b.x, l.z - b.z) < C[b.kind].reach) l[b.kind] = true;
    this.lines.forEach((m, i) => { for (const { s } of m.stops) { const o = s.ent || s; for (const l of this.around(o.x, o.z, C.metro.reach)) if (Math.hypot(l.x - o.x, l.z - o.z) < C.metro.reach) (l.near ||= new Set()).add(i); } });
  }
  look(map, x, z) { return map[clamp(Math.floor((z + SIZE.z) / CELL), 0, GZ - 1) * GX + clamp(Math.floor((x + SIZE.x) / CELL), 0, GX - 1)]; }
  /** Who lives and works near the same line often leaves the car at home. */
  drives(a, b) { if (a.near && b.near) for (const i of a.near) if (b.near.has(i)) return this.rand() > C.metro.park; return true; }
  /** What the city costs a minute: every way by its length, and what stands on it. */
  keep() {
    let n = 0; const W = C.ways, B = C.build; for (const net of [this.roads, this.rails, this.metro]) for (const e of net.edges.values()) if (!e.own && !e.fixed && e.k.tram !== true) n += e.curve.len * (W[e.kind].keep + (e.tram ? W[e.tram].keep : 0));
    for (const l of this.lots.values()) n += B[l.kind]?.keep || 0; for (const s of this.stations.values()) if (!s.world) n += B[s.pax ? "halt" : "station"].keep; for (const m of this.lines) n += m.trains.length * C.metro.train; return n + this.stops.size * C.metro.stop + this.trains.list.length * C.train.keep;
  }
  /** Once a second: money, people, and what wants to be built. */
  grow(dt) {
    const s = this.s, wait = { home: [], shop: [], office: [] }, homes = []; let pop = 0, jobs = 0, cap = 0, shops = 0, desks = 0, air = false; this.sky = 0; if (this.spreadVer !== this.ver) { this.spreadVer = this.ver; this.spread(); }
    for (const l of this.lots.values()) {
      const K = LOTS[l.kind], [fam, lv] = LEVELS[l.kind] || []; if (fam && !l.go) { if (l.e) wait[fam].push(l); continue; }
      if (fam === "home") { pop += l.people; cap += K.people; if (l.e) homes.push(l); } else if (fam === "shop") shops += C.shop.rate[lv]; else if (fam === "office" && l.e && l.built >= 1) desks += K.jobs * (0.5 + 0.5 * (l.sup || 0));
      if (lv === 3 && l.built >= 1) this.sky++; if (l.kind === "airport" && l.built >= 1) air = true; if (K.jobs && l.e) jobs += K.jobs;
    }
    for (const t of this.stations.values()) if (!t.world && t.e) jobs += 10;
    this.hasAirport = air; this.upkeep = this.keep(); this.popN = Math.round(pop); this.jobs = jobs; const workers = pop * C.home.work; this.workers = Math.round(workers); this.staff = jobs ? clamp(workers / jobs, 0.5, 1) : 1;
    const cost = this.upkeep * dt / 60; this.earn(pop * C.tax * dt / 60, "tax"); this.earn(-cost, "upkeep"); this.earn(desks * C.office.rent * this.staff * dt / 60, "office");
    const target = this.target = 26 + jobs / C.home.work * 1.12; this.homeCap = cap; this.demand.home = clamp((target - cap) / 40 + (target > cap ? 0.12 : 0), 0, 1); this.demand.shop = clamp((Object.keys(C.wants).reduce((a, g) => a + this.wantOf(g), 0) * 1.15 - shops + 0.6) / 6, 0, 1); this.demand.work = clamp((workers - jobs) / Math.max(20, workers) * 1.6, 0, 1);
    // Lots with a road to them: something goes up when the town asks for it.
    const some = (list, n) => { while (n-- > 0 && list.length) { const l = list.splice(Math.floor(this.rand() * list.length), 1)[0]; l.go = true; l.built = 0.001; } };
    if (dt) { if (this.demand.home > 0 && this.rand() < 0.22 + pop / 1200) some(wait.home, 1 + Math.floor(this.demand.home * pop / 400)); if (this.demand.shop > 0 && this.rand() < 0.3) some(wait.shop, 1); if (this.demand.work > 0 && this.rand() < 0.3) some(wait.office, 1 + Math.floor(this.demand.work * pop / 900)); }
    // How people like it at home, and whether they move in.
    const jobless = clamp((workers - jobs) / Math.max(10, workers), 0, 1), H = C.happy; let sum = 0, all = 0; const W = this.why = { food: H.food * this.supply.food, furniture: H.furniture * this.supply.furniture, electronics: H.electronics * this.supply.electronics, cars: H.cars * this.supply.cars, noWork: H.noWork * jobless, big: H.big * clamp((pop - H.bigFrom) / (H.bigTo - H.bigFrom), 0, 1), noShops: shops || pop <= 30 ? 0 : H.noShops }; let town = H.base; for (const k in W) town += W[k];
    for (const l of homes) {
      const jam = Math.max(this.traffic.jam(l.e, 1), this.traffic.jam(l.e, -1)), w = l.why = { parks: Math.min(H.parks, this.look(this.green, l.x, l.z)), pollution: H.pollution * clamp(this.look(this.smoke, l.x, l.z) / 30, 0, 1), jam: H.jam * clamp((jam - 0.6) / 2, 0, 1), metro: l.near ? H.metro : 0, school: l.school ? H.school : 0, clinic: l.clinic ? H.clinic : 0 };
      l.happy += (clamp(town + w.parks + w.pollution + w.jam + w.metro + w.school + w.clinic, 0, 100) - l.happy) * 0.12; sum += l.happy * l.people; all += l.people; if (l.built < 1 && !l.up) continue;
      const most = LOTS[l.kind].people * (l.happy < 25 ? 0.4 : l.happy < 38 ? 0.75 : 1); l.people += clamp(most - l.people, -0.3 * dt, C.home.grow * dt * (1 + LEVELS[l.kind][1] * 2));
    }
    this.happy = all ? sum / all : H.base; if ((this.tUp -= dt) <= 0) { this.tUp = 2; this.ripen(); }
    // Bigger town, new things.
    const before = s.peak; s.peak = Math.max(s.peak, this.popN); if (before < C.land.from && s.peak >= C.land.from) this.say({ type: "unlock", id: "land" });
    for (const u in C.unlock) if (before < C.unlock[u] && s.peak >= C.unlock[u]) this.say({ type: "unlock", id: u }); while (s.title < C.titles.length - 1 && s.peak >= C.titles[s.title + 1]) this.say({ type: "title", n: ++s.title });
    const g = this.goalAt(); if (g && g.done) { s.cash += g.pay; s.goal++; this.say({ type: "goal", id: g.id, pay: g.pay }); }
  }
  /** Happy homes and busy shops want to grow: builders order planks and steel. */
  ripen() {
    let open = 0, tall = 0; const small = [], big = [], skies = []; for (const l of this.lots.values()) {
      if (l.want) { open++; if (LEVELS[l.kind][1] === 2) tall++; continue; } const [fam, at] = LEVELS[l.kind] || []; if (!fam || l.built < 1 || !l.e) continue; const F = C[fam], lv = at + 1, need = F.needs[lv];
      if (!need || this.s.peak < F.pop[lv] || Object.keys(need).some((g) => !this.unlocked(g))) continue;
      if (fam === "home" ? l.happy < F.happy[lv] || l.people < LOTS[l.kind].people - 0.5 || this.homeCap > this.target * (lv > 1 ? 1.25 : 1) : fam === "shop" ? this.demand.shop <= 0 || l.made < 6 : this.demand.work <= 0.05 || this.staff < 1 || l.sup < 0.4) continue;
      if (lv === 3) { if (l.near) skies.push(l); } else (lv === 2 ? big : small).push(l);                 // nobody builds a skyscraper without a metro stop
    }
    const pick = (list) => list.splice(Math.floor(this.rand() * list.length), 1)[0], ask = (l) => { const [fam, lv] = LEVELS[l.kind]; l.want = { ...C[fam].needs[lv + 1] }; this.useVer = -1; };
    if (skies.length && tall < 1 + Math.floor(this.popN / 2500)) ask(pick(skies)); let slots = 2 + Math.floor(this.popN / 90) - open;
    for (let k = 0; slots > 0 && k < 24 && (big.length || small.length); k++) { const list = big.length && (this.rand() < 0.6 || !small.length) ? big : small, l = pick(list); if (list === big && !this.room4(l)) continue; ask(l); slots--; }
  }
  /** Where the big building would stand that l and its neighbours could become: { x, z, …, eat: the lots it takes }, or null. A
   *  neighbour of the same family goes, next door or behind, when it isn't bigger and nobody is building there. */
  room4(l) {
    const e = l.e; if (!e) return null; const [fam, lv] = LEVELS[l.kind], K = LOTS[C.family[fam][lv + 1]], c = e.curve, q = c.near(...this.world(l, 0, l.d / 2)); let best = null;
    for (const m of [0.5, -0.5, 0]) {
      const s = clamp(q.s + m * (K.w - l.w), 0, c.len), o = c.at(s), nx = -o.tz * l.side, nz = o.tx * l.side, k = e.k.half + K.d / 2 + 0.06, r = { x: o.x + nx * k, z: o.z + nz * k, a: Math.atan2(-nx, -nz), w: K.w, d: K.d }; if (s < e.ta * 0.5 || s > c.len - e.tb * 0.5) continue; const eat = new Set([l]); let ok = true;
      for (const n of this.around(r.x, r.z, 14)) if (n !== l && this.overlap(r, n)) { const f = LEVELS[n.kind]; if (f && f[0] === fam && f[1] <= lv && !n.want) eat.add(n); else { ok = false; break; } } if (ok && this.fits(r, null, eat) && (!best || eat.size < best.eat.size) && (eat.size > 1 || m === 0)) best = { ...r, eat };
    } return best;
  }
  levelUp(l) {
    l.want = null; this.useVer = -1; const [fam, lv] = LEVELS[l.kind], kind = C.family[fam][lv + 1], K = LOTS[kind]; if (K.w > l.w) {
      const r = this.room4(l); if (!r) return; for (const o of r.eat) if (o !== l) { l.people += o.people; l.paid += o.paid; for (const g in o.stock) l.stock[g] = (l.stock[g] || 0) + o.stock[g]; o.eaten = true; this.lots.delete(o.id); } delete r.eat; Object.assign(l, r); this.cells = null; this.settle(l);
    }
    l.kind = kind; l.up = true; l.built = 0.001; l.model = K.models[l.v % K.models.length]; this.ver++; this.count("level" + (lv + 2)); this.say({ type: "level", l, lv: lv + 1 });
  }
  /** What a new factory makes: whatever material the town has the most of without a use, else the first it can. */
  wanted() {
    let best = "planks", top = -Infinity; const load = {}, add = (g, n) => (load[g] = (load[g] || 0) + n); for (const l of this.lots.values()) { if (LOTS[l.kind].makes) add(LOTS[l.kind].makes, this.rate(l) || 2); if (l.make) { const r = C.recipes[l.make], n = 60 / r.time; add(l.make, n); for (const g in r.in) add(g, -r.in[g] * n); } }
    for (const id in C.recipes) { if (!this.unlocked(id)) continue; const r = C.recipes[id]; let spare = Infinity; for (const g in r.in) spare = Math.min(spare, (load[g] || 0) / r.in[g]); const score = spare + (C.goods[r.out].tier > 1 ? 0.4 : 0) - Math.max(0, load[r.out] || 0) * 0.05; if (score > top) { top = score; best = id; } } return best;
  }

  // ---- Goals ------------------------------------------------------------------------------------------------------------------------------------
  goalAt(k = this.s.goal) {
    const g = C.goals[k]; if (!g) return null; const c = this.s.counts, n = (f) => { let k = 0; for (const l of this.lots.values()) if (l.built >= 1 && f(l)) k++; return k; }, long = (net, f) => { let k = 0; for (const e of net.edges.values()) if (!e.fixed && f(e)) k += e.curve.len; return k; };
    const now = {
      road: () => this.reach(), raw: () => n((l) => !!LOTS[l.kind].makes && this.rate(l) > 0 && l.e), homes: () => this.popN, export: () => c.export, factory: () => c["made.planks"], food: () => c["made.food"], shops: () => c["shop.food"], level2: () => c.level2, steel: () => c["made.steel"], furniture: () => c["sold.furniture"],
      rail: () => c.rail, electronics: () => c["sold.electronics"], tower: () => c.level3, land: () => c.land, concrete: () => c["made.concrete"], ships: () => c.ships, flights: () => c.flights, office: () => n((l) => LEVELS[l.kind]?.[0] === "office"), city: () => this.popN, metro: () => c.riders, glass: () => c["made.glass"], sky: () => c.level4,
      subway: () => this.lines.reduce((a, l) => a + (l.legs[0][0].k.whole ? l.len : 0), 0), cars: () => c["sold.cars"], skyline: () => this.sky, metropolis: () => this.popN,
    }[g.id]() || 0; return { ...g, now: clamp(Math.floor(now), 0, g.need), done: now >= g.need };
  }

  /** How much road of your own hangs on the road out. */
  reach() { const N = this.roads, seen = new Set(), todo = this.gates.map((g) => g.node); let k = 0; while (todo.length) { const n = todo.pop(); for (const e of N.edges.values()) if (!seen.has(e) && (e.a === n.id || e.b === n.id)) { seen.add(e); if (!e.fixed) k += e.curve.len; todo.push(N.nodes.get(e.a === n.id ? e.b : e.a)); } } return k; }

  // ---- Undo, and saving --------------------------------------------------------------------------------------------------------------------------------
  /** Puts back what was there, and the money with it. false when that would cost more than you have. */
  undo(o) { const w = this.worth(), now = this.snapshot(); super.undo(o); const cost = this.worth() - w; if (cost > 0 && cost > this.s.cash) { super.undo(now); return false; } this.s.cash -= cost; return true; }
  toJSON() {
    const n2 = (v) => Math.round(v * 1000) / 1000, map = (o) => { const q = {}; for (const k in o) if (o[k] > 0.001) q[k] = Math.round(o[k] * 100) / 100; return q; };
    const net = (N) => ({ next: N.next, nodes: [...N.nodes.values()].filter((n) => !n.tram).map((n) => [n.id, n2(n.x), n2(n.z), n2(n.h), ...(n.gate ? [1] : [])]), edges: [...N.edges.values()].filter((e) => !e.own && e.k.tram !== true).map((e) => [e.id, e.kind, e.a, e.b, e.curve.p.flat().map(n2), extras(e)]) });
    // What's on the road or on a train goes back to where it came from.
    const back = new Map(), give = (id, g, n) => { if (!n) return; if (!back.has(id)) back.set(id, {}); const o = back.get(id); o[g] = (o[g] || 0) + n; }; for (const v of this.traffic.list) if (v.kind === "truck" && v.n) give(v.home, v.g, v.n); for (const t of this.trains.list) for (const c of t.cargo) if (c) give(t.at, c.g, c.n);
    const lots = [...this.lots.values()].map((l) => { const o = { id: l.id, k: l.kind, x: n2(l.x), z: n2(l.z), a: Math.round(l.a * 1e5) / 1e5, v: l.v, b: Math.round(l.built * 100) / 100, p: l.paid }; const add = (k, v) => { if (v) o[k] = v; }, out = back.get(l.id); add("o", Math.round((l.out + (out ? Object.values(out).reduce((a, b) => a + b, 0) : 0)) * 100) / 100); add("m", l.made); add("mk", l.make); add("go", l.go && 1); add("up", l.up && 1); if (l.people !== undefined) { o.n = Math.round(l.people * 10) / 10; o.h = Math.round(l.happy); } const st = map(l.stock); if (Object.keys(st).length) o.s = st; if (l.want) o.w = l.want; add("c", Math.floor(l.crew || 0)); add("sp", l.sup && Math.round(l.sup * 100) / 100); if (l.slots) this.packed(l, o, out); return o; });
    const stations = [...this.stations.values()].map((s) => { const slots = s.slots.map((q) => [q.g, Math.round(q.n * 100) / 100]), q = back.get(s.id); if (q) for (const g in q) { let n = q[g]; for (const own of [true, false]) for (const t of slots) if (n > 0 && (own ? t[0] === g : !t[0])) { const k = Math.min(n, 24 - t[1]); if (k > 0) { t[0] = g; t[1] += k; n -= k; } } } return { id: s.id, r: [s.rect.x, s.rect.z, s.rect.a, s.rect.w, s.rect.d], n: s.n, len: s.len, name: s.name, world: s.world || undefined, pax: s.pax || undefined, mode: s.mode, in: s.in, out: s.out, slots, moved: s.moved }; });
    return { v: 3, seed: this.seed, land: this.land.join(""), next: this.next, s: { ...this.s, cash: Math.round(this.s.cash * 100) / 100 }, supply: map(this.supply), road: net(this.roads), rail: net(this.rails), metro: net(this.metro), gates: this.gates.map((g) => [g.gate, g.kind]), lots, areas: [...this.areas.values()].map((a) => [a.id, a.type, n2(a.x), n2(a.z), a.a, n2(a.w), n2(a.d), a.v]), stations, stops: [...this.stops.values()].map(({ on, near, nearVer, nearT, wait, ...s }) => s) };
  }
  /** What lies in storage or a terminal, with what its trucks had on them, and in the hold of the ship at its quay. */
  packed(l, o, out) {
    const S = l.slots.map((q) => [q.g, Math.round(q.n * 100) / 100]); delete o.o; for (const g in out || {}) { let n = out[g]; for (const own of [true, false]) for (const q of S) if (n > 0 && (own ? q[0] === g : !q[0])) { const k = Math.min(n, HEAP - q[1]); if (k > 0) { q[0] = g; q[1] += k; n -= k; } } }
    o.q = S; if (l.only) o.f = l.only; if (l.kind !== "port") return; o.d = l.d; o.sn = l.ships; o.mv = l.moved; const s = this.ships.at(l); if (s && s.phase === "load" && s.cargo.length) o.sh = s.cargo;
  }
  /** A saved city, or null when it's none (a city from before the free roads, version 1 and 2, can't come along). */
  static load(j) {
    if (!j || j.v !== 3) return null; const c = new City(j.seed); c.quiet = true; c.land.set([...j.land].map(Number)); Object.assign(c.s, j.s); Object.assign(c.supply, j.supply);
    for (const [N, o] of [[c.roads, j.road], [c.rails, j.rail], [c.metro, j.metro]]) { for (const [id, x, z, h, gate] of o.nodes) N.nodes.set(id, { id, x, z, h, edges: [], ...(gate ? { gate: true } : {}) }); for (const [id, kind, a, b, p, more] of o.edges) { if (!KINDS[kind]) return null; N.next = id; N.edge(kind, N.nodes.get(a), N.nodes.get(b), new Curve([0, 2, 4, 6].map((i) => [p[i], p[i + 1]])), more); } N.next = o.next; }
    for (const [id, kind] of j.gates) c.gates.push({ gate: id, node: c.roads.nodes.get(id), kind });
    if ((j.s.goals || 25) < C.goals.length) { c.s.goals = C.goals.length; if (c.s.goal > C.goals.findIndex((g) => g.id === "ships")) c.s.goal++; }                       // a goal came in between
    for (const o of j.lots) { const K = LOTS[o.k], l = { id: o.id, kind: o.k, x: o.x, z: o.z, a: o.a, w: K.w, d: K.d, e: null, s: 0, gap: 0, built: o.b, age: 99, v: o.v, stock: o.s || {}, coming: {}, out: o.o || 0, busy: 0, prog: 0, made: o.m || 0, seen: 0, paid: o.p || 0, crew: o.c || 0 }; if (o.mk) l.make = o.mk; l.model = l.make ? RECIPES[l.make].kind : K.models[l.v % K.models.length]; if (K.slots) Object.assign(l, { slots: (o.q || []).map(([g, n]) => ({ g, n })), only: o.f || null, d: o.d || K.d, ships: o.sn || 0, moved: o.mv || 0, hold: o.sh || null }); if (LEVELS[o.k]) Object.assign(l, { go: !!o.go, up: !!o.up, people: o.n || 0, happy: o.h ?? 50, want: o.w || null, sup: o.sp || 0 }); c.lots.set(l.id, l); }
    for (const [id, type, x, z, a, w, d, v] of j.areas) c.areas.set(id, { id, type, x, z, a, w, d, v, grow: 0.5 });
    for (const o of j.stations) { const [x, z, a, w, d] = o.r, st = { id: o.id, rect: { x, z, a, w, d }, n: o.n, len: o.len, name: o.name, world: !!o.world, pax: !!o.pax, mode: o.mode, in: o.in, out: o.out, slots: o.slots.map(([g, n]) => ({ g, n })), coming: {}, busy: 0, moved: o.moved || 0, q: [], tracks: [] }; c.stations.set(st.id, st); c.tracksOf(st); }
    for (const s of j.stops) c.stops.set(s.id, { ...s, wait: 0 }); c.next = j.next; for (const N of [c.roads, c.rails, c.metro]) N.refresh(); c.quiet = false; c.works(); for (const l of c.lots.values()) c.settle(l); c.changed(); for (const l of c.ships.ports) { if (l.hold && c.ships.quay(l)) c.ships.add(l, l.hold); delete l.hold; } c.reach(); c.grow(0); return c;
  }
}
