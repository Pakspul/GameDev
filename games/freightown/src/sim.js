// Freightown: the rules. The land, roads, rails, zones and what grows on them, cargo from where it's made to where
// it's used up, the vehicles that carry it, money and people. No browser: tests and the autoplayer (bot.js) run it
// in Node; render.js draws it, game.js lets you build. Every number is in config.js.
//
// How cargo moves (the heart of the game): nobody draws a route. Every 0.4 s each building with something to ship
// and a truck at home looks for the best place that wants it (dispatch). The truck really drives there over the
// roads, queues behind others, waits at busy crossroads and closed level crossings, and drives back empty. If a
// railway makes the trip quicker, it goes to a station instead, a train takes it, and the other station's trucks
// do the last part.
//
// People travel too. A trip from a home to work or a shop goes by car, or by metro when that's quicker: a walk to a
// station, a wait, a ride, a walk. So every metro line you build takes cars off the roads your trucks need.
import { CONFIG as C, GOODS, DIRS, TERRAIN as T, TERRAIN_NAME, GOALS_V1 } from "./config.js";
import { makeMap, rng, CORE_Y } from "./map.js";

const N = C.size, NN = N * N;
const inside = (x, y) => x >= 0 && y >= 0 && x < N && y < N;
const idx = (x, y) => y * N + x;
const STEP = [-N, 1, N, -1];
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const opp = (d) => (d + 2) & 3;
const bits = (m) => (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1) + ((m >> 3) & 1);
const TAU = 45;                                      // seconds the "per minute" numbers look back
export const GATE = -1;                              // the railway's way out of the map, as a stop
// Metro track has two levels: place i is over the ground, i + NN in a tunnel. 16 | its links (one bit a side)
export const TUBE = 16, LEVEL = NN;
const P = C.parcel, Q = N / P;                       // the land for sale: Q × Q parcels of P × P tiles
const TRAIN_LEN = 0.85 * (1 + C.rail.wagons);        // tiles

/** A small binary heap of [key, value]. */
class Heap {
  constructor() { this.k = []; this.v = []; }
  push(k, v) {
    const K = this.k, V = this.v; let i = K.length;
    K.push(k); V.push(v);
    while (i > 0) { const p = (i - 1) >> 1; if (K[p] <= k) break; K[i] = K[p]; V[i] = V[p]; i = p; }
    K[i] = k; V[i] = v;
  }
  pop() {
    const K = this.k, V = this.v, v0 = V[0], k = K.pop(), v = V.pop(), n = K.length;
    if (n) {
      let i = 0;
      for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && K[c + 1] < K[c]) c++; if (K[c] >= k) break; K[i] = K[c]; V[i] = V[c]; i = c; }
      K[i] = k; V[i] = v;
    }
    return v0;
  }
  get size() { return this.k.length; }
}

export class City {
  constructor(seed = 1) {
    this.seed = seed;
    const m = makeMap(seed);
    this.terrain = m.terrain; this.depotAt = m.depot; this.gate = m.gate; this.railGate = m.railGate; this.railEnd = m.railEnd;
    this.road = new Uint8Array(NN); this.rail = new Uint8Array(NN);   // rail: 16 | its links (one bit a side)
    this.tube = new Uint8Array(NN * 2); this.land = new Uint8Array(Q * Q); this.main = new Set(); this.lines = [];
    this.cross = new Uint8Array(NN);                                  // level crossing: 1 the road runs north-south, 2 east-west
    this.mask = new Uint8Array(NN); this.reach = new Uint8Array(NN); this.net = new Int16Array(NN);
    this.lotAt = new Int32Array(NN); this.jam = new Float32Array(NN); this.pollution = new Float32Array(NN); this.green = new Float32Array(NN);
    this.school = new Uint8Array(NN); this.clinic = new Uint8Array(NN);
    this.lots = new Map(); this.nextId = 1; this.rand = rng(seed * 7 + 1);
    this.veh = []; this.queues = new Map(); this.junction = new Map(); this.trains = []; this.closed = new Set(); this.planes = [];
    this.stamp = 0; this.ver = 0; this.netVer = 0; this.fields = new Map(); this.events = [];
    this.s = { cash: C.start, time: 0, peak: 0, goal: 0, counts: {}, noExport: {}, market: {}, title: 0, all: false, bought: 0 };
    this.stat = {}; for (const g of GOODS) this.stat[g] = { made: 0, used: 0, shop: 0, build: 0, out: 0 };
    this.money = { tax: 0, shop: 0, build: 0, export: 0, office: 0, metro: 0, upkeep: 0 };
    this.pop = 0; this.jobs = 0; this.staff = 1; this.demand = { home: 1, shop: 0, work: 0 };
    this.want = {}; this.supply = {}; for (const g in C.wants) { this.want[g] = 0; this.supply[g] = 0; }
    this.tGrow = 0; this.tShip = 0; this.tUp = 0; this.carT = 0; this.rush = 0;
    this.depot = this.addLot("depot", m.depot[0], m.depot[1], 2); this.depot.built = 1;
    for (let x = this.gate[0]; x < this.gate[0] + 4; x++) this.road[idx(x, this.gate[1])] = 1;
    for (let y = 0; y < N; y += P) for (let x = 0; x < C.core; x += P) if (y >= CORE_Y && y < CORE_Y + C.core) this.land[(y / P) * Q + x / P] = 1;
    // The main line, from the north edge to your land. It's not yours: it can't be cleared.
    for (let y = 0; y <= m.railEnd[1]; y++) { const i = idx(m.railEnd[0], y); this.rail[i] = 16 | (y ? 1 : 0) | (y < m.railEnd[1] ? 4 : 0); this.main.add(i); }
    this.rebuild();
  }

  // ---- The network ------------------------------------------------------------------------------------------
  /** After anything on the map changed: how roads join, what the depot can reach, the rail networks, dirt and parks. */
  rebuild() {
    this.ver++; this.netVer++; this.fields.clear();
    const { road, cross, mask, reach, net, rail } = this;
    for (let i = 0; i < NN; i++) {
      let m = 0;
      if (road[i]) {
        const x = i % N, y = (i / N) | 0;
        for (let d = 0; d < 4; d++) {
          const X = x + DIRS[d][0], Y = y + DIRS[d][1];
          if (!inside(X, Y) || !road[idx(X, Y)]) continue;
          const axis = d & 1 ? 2 : 1;                // the way this link runs
          if ((cross[i] && cross[i] !== axis) || (cross[idx(X, Y)] && cross[idx(X, Y)] !== axis)) continue;
          m |= 1 << d;
        }
      }
      mask[i] = m;
    }
    reach.fill(0);
    const q = [idx(...this.gate)]; reach[q[0]] = 1;
    while (q.length) { const i = q.pop(); for (let d = 0; d < 4; d++) if (mask[i] & (1 << d) && !reach[i + STEP[d]]) { reach[i + STEP[d]] = 1; q.push(i + STEP[d]); } }
    net.fill(0);
    let k = 0;
    for (let i = 0; i < NN; i++) if (rail[i] && !net[i]) {
      net[i] = ++k; const r = [i];
      while (r.length) { const j = r.pop(); for (let d = 0; d < 4; d++) if (rail[j] & (1 << d) && inside(j % N + DIRS[d][0], ((j / N) | 0) + DIRS[d][1]) && !net[j + STEP[d]]) { net[j + STEP[d]] = k; r.push(j + STEP[d]); } }
    }
    this.gateNet = rail[idx(...this.railGate)] ? net[idx(...this.railGate)] : 0;
    for (const l of this.lots.values()) this.link(l);
    this.spread(); this.fixTraffic(); this.fixTrains(); this.fixMetro();
  }
  /** After a building grew: the network is the same, so only the buildings are looked at again. */
  relink() { this.ver++; for (const l of this.lots.values()) this.link(l); this.spread(); this.fixTraffic(); this.walks(); }
  /** The road tiles at a building's edge, and the rail tiles at a station's. */
  link(l) {
    l.doors = []; l.tracks = []; l.front = 2;
    const s = l.s, seen = [];
    for (let k = 0; k < s; k++) seen.push([l.x + k, l.y + s, 2], [l.x + s, l.y + k, 1], [l.x + k, l.y - 1, 0], [l.x - 1, l.y + k, 3]);
    let front = -1;
    for (const [x, y, d] of seen) if (inside(x, y)) {
      const i = idx(x, y);
      if (this.road[i] && !this.cross[i]) { l.doors.push(i); if (front < 0) front = d; }
      if (this.rail[i]) l.tracks.push(i);
    }
    if (front >= 0) l.front = front;
    if (l.zone === "depot") { l.doors = [idx(...this.gate)]; l.front = 1; }
    if (l.zone === "mstop" && this.road[idx(l.x, l.y)]) l.doors = [idx(l.x, l.y)];      // over (or under) a street
    l.on = l.doors.some((i) => this.reach[i]);
    l.net = l.zone === "station" && l.tracks.length ? this.net[l.tracks[0]] : 0;
  }
  /** Dirt from industry, and what parks give back. */
  spread() {
    this.pollution.fill(0); this.green.fill(0); this.school.fill(0); this.clinic.fill(0);
    const drop = (map, l, power, reach) => {
      const cx = l.x + l.s / 2 - 0.5, cy = l.y + l.s / 2 - 0.5, R = reach + l.s / 2;
      for (let y = Math.max(0, Math.ceil(cy - R)); y <= Math.min(N - 1, cy + R); y++) for (let x = Math.max(0, Math.ceil(cx - R)); x <= Math.min(N - 1, cx + R); x++) {
        const d = Math.hypot(x - cx, y - cy); if (d < R) map[idx(x, y)] += power === 1 ? 1 : power * (1 - d / R);
      }
    };
    for (const l of this.lots.values()) {
      if (l.zone === "park") drop(this.green, l, C.park.power, C.park.reach);
      else if (l.zone === "school" || l.zone === "clinic") { if (l.built >= 1 && l.on) drop(this[l.zone], l, 1, C[l.zone].reach); }
      else if (l.k && C.pollution[l.k]) drop(this.pollution, l, C.pollution[l.k], C.pollution.reach);
    }
  }
  weight(i) { return (1 / C.roads[this.road[i]].speed) * (1 + this.jam[i] * 1.6) + (bits(this.mask[i]) > 2 ? 0.12 : 0); }
  /** Seconds by road from a building to every tile, and the way there. Kept until the network changes, or 25 s. */
  field(l) {
    let f = this.fields.get(l.id);
    if (f && this.s.time - f.at < 25) return f;
    f = { at: this.s.time, dist: new Float32Array(NN).fill(Infinity), prev: new Int32Array(NN).fill(-1) };
    const h = new Heap();
    for (const i of l.doors) if (this.reach[i]) { f.dist[i] = 0; h.push(0, i); }
    const done = new Uint8Array(NN);
    while (h.size) {
      const i = h.pop(); if (done[i]) continue; done[i] = 1;
      const m = this.mask[i], d0 = f.dist[i];
      for (let d = 0; d < 4; d++) if (m & (1 << d)) { const j = i + STEP[d], nd = d0 + this.weight(j); if (nd < f.dist[j]) { f.dist[j] = nd; f.prev[j] = i; h.push(nd, j); } }
    }
    this.fields.set(l.id, f);
    return f;
  }
  driveTime(a, b) { const f = this.field(a); let t = Infinity; for (const i of b.doors) if (f.dist[i] < t) t = f.dist[i]; return t; }
  drivePath(a, b) {
    const f = this.field(a); let t = Infinity, e = -1;
    for (const i of b.doors) if (f.dist[i] < t) { t = f.dist[i]; e = i; }
    if (e < 0) return null;
    const p = []; for (let i = e; i >= 0; i = f.prev[i]) p.push(i);
    return p.reverse();
  }

  // ---- Building ----------------------------------------------------------------------------------------------
  addLot(zone, x, y, s) {
    const l = { id: this.nextId++, zone, x, y, s, k: null, lv: 0, v: Math.floor(this.rand() * 1000), built: 0, out: {}, inp: {}, coming: {}, prog: 0, busy: 0, idle: 0, people: 0, happy: C.happy.base, want: null, wait: [], recipe: null, auto: true, made: 0 };
    this.lots.set(l.id, l);
    for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) this.lotAt[idx(x + i, y + j)] = l.id;
    if (zone === "station" || zone === "airport" || zone === "park" || zone === "school" || zone === "clinic" || zone === "mstop") l.k = zone;
    if (zone === "mstop") { l.want = { ...C.metro.needs }; l.q = []; }
    return l;
  }
  lot(x, y) { return inside(x, y) ? this.lots.get(this.lotAt[idx(x, y)]) || null : null; }
  unlocked(id) { return this.s.all || this.s.peak >= (C.unlock[id] || 0); }
  /** What a raw zone here would dig up: { type, tiles } of the ground with the most tiles under it. */
  groundUnder(x, y) {
    const n = {}; let best = null;
    for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) if (inside(x + i, y + j)) { const t = TERRAIN_NAME[this.terrain[idx(x + i, y + j)]]; if (C.ground[t]) { n[t] = (n[t] || 0) + 1; if (!best || n[t] > n[best]) best = t; } }
    return best && { type: best, tiles: n[best] };
  }
  owned(x, y) { return inside(x, y) && this.land[((y / P) | 0) * Q + ((x / P) | 0)] === 1; }
  /** The parcel a tile is in: { k, x, y (its corner), owned, open (next to yours), price, ground: { forest: tiles, … } } */
  parcel(x, y) {
    const px = (x / P) | 0, py = (y / P) | 0, k = py * Q + px, next = DIRS.some(([a, b]) => px + a >= 0 && px + a < Q && py + b >= 0 && py + b < Q && this.land[k + a + b * Q]), ground = {};
    for (let j = 0; j < P; j++) for (let i = 0; i < P; i++) { const t = TERRAIN_NAME[this.terrain[idx(px * P + i, py * P + j)]]; ground[t] = (ground[t] || 0) + 1; }
    return { k, x: px * P, y: py * P, owned: !!this.land[k], open: next, price: this.landPrice(), ground };
  }
  landPrice() { return Math.round(C.land.price * C.land.step ** this.s.bought / 500) * 500; }
  buyLand(k) {
    const p = this.parcel((k % Q) * P, ((k / Q) | 0) * P);
    if (p.owned || !p.open || !(this.s.all || this.s.peak >= C.land.from) || p.price > this.s.cash) return false;
    this.s.cash -= p.price; this.s.bought++; this.land[k] = 1; this.count("land"); this.netVer++; this.ver++;
    return true;
  }
  /** The metro track you get to from a piece of it over side d (another level where it slopes down), or -1. */
  beyond(t, d) {
    if (!(this.tube[t] & (1 << d))) return -1;
    const j = t + STEP[d], o = j >= NN ? j - NN : j + NN; if ((this.tube[j] & (1 << opp(d))) && (j < NN) === (t < NN)) return j;
    return this.tube[o] & (1 << opp(d)) ? o : -1;
  }
  /** Where a bit of elevated metro slopes down into a tunnel: which side it goes down, or -1. */
  ramp(i) { if (this.tube[i]) for (let d = 0; d < 4; d++) if (this.beyond(i, d) >= NN) return d; return -1; }
  free(x, y) { return this.owned(x, y) && !this.tube[idx(x, y)] && this.terrain[idx(x, y)] !== T.water && !this.road[idx(x, y)] && !this.rail[idx(x, y)] && !this.lotAt[idx(x, y)]; }

  /** What building would do, before you do it. Roads and rail follow an L from a to b (`first`: 0 along x first);
   *  zones fill the box between a and b. { tool, cost, count, items: [{ x, y, s, ok, why, ... }], why } */
  plan(tool, a, b = a, first = 0) {
    const p = { tool, cost: 0, count: 0, items: [], why: null };
    const add = (it) => { p.items.push(it); if (it.ok) { p.cost += it.cost; p.count++; } else p.why = p.why || it.why; };
    if (tool === "metro" || tool === "subway") return this.planTube(p, add, tool, a, b, first);
    if (tool === "street" || tool === "avenue" || tool === "rail") {
      const line = this.line(a, b, first), lv = tool === "street" ? 1 : 2;
      line.forEach(([x, y], k) => {
        const i = idx(x, y), from = line[k - 1], to = line[k + 1];
        const axis = (from && from[0] !== x) || (to && to[0] !== x) ? 2 : 1;      // the way the line runs here (1 north-south)
        const turns = from && to && from[0] !== to[0] && from[1] !== to[1];
        const it = { x, y, s: 1, ok: true, cost: 0, i };
        const no = (why) => { it.ok = false; it.why = why; };
        const water = this.terrain[i] === T.water ? C.bridge : 1;
        const l = this.lotAt[i] && this.lots.get(this.lotAt[i]);
        if (!this.owned(x, y)) no("land");
        else if (l && !(l.zone === "mstop" && this.road[i] && tool === "avenue")) no("taken");
        else if (this.ramp(i) >= 0) no("taken");
        else if (tool === "rail") {
          if (!this.rail[i]) {
            it.cost = C.rail.cost * water;
            if (this.road[i]) { const straight = this.mask[i] === (axis === 2 ? 5 : 10); if (!straight || turns || !from || !to) no("crossing"); else it.cross = axis === 2 ? 1 : 2; }
          } else if (this.cross[i] && (turns || this.cross[i] === axis)) no("crossing");
        } else if (this.road[i]) {
          it.cost = lv > this.road[i] ? (C.roads[2].cost - C.roads[1].cost) * water : 0;
          if (this.cross[i] && (turns || this.cross[i] !== axis)) no("crossing");
        } else {
          it.cost = C.roads[lv].cost * water;
          if (this.rail[i]) { const straight = (this.rail[i] & 15) === (axis === 2 ? 5 : 10); if (!straight || turns || !from || !to) no("crossing"); else it.cross = axis; }
        }
        add(it);
      });
      if (p.items.some((i) => !i.ok)) p.count = 0;    // a line is all or nothing
      p.axis = first; p.line = line;
      return p;
    }
    const t = C.tools[tool], s = t.size, single = tool === "station" || tool === "airport" || tool === "school" || tool === "clinic" || tool === "mstop";
    const x0 = Math.min(a[0], b[0]), x1 = Math.max(a[0], b[0]), y0 = Math.min(a[1], b[1]), y1 = Math.max(a[1], b[1]);
    const xs = [], ys = [];
    // Bigger lots step away from where you started, so the first one never moves under your finger.
    if (single) { xs.push(b[0] - (s >> 1)); ys.push(b[1] - (s >> 1)); }
    else {
      for (let x = b[0] >= a[0] ? a[0] : a[0] - s + 1; x + (b[0] >= a[0] ? 0 : s - 1) >= x0 && x <= x1; x += b[0] >= a[0] ? s : -s) xs.push(x);
      for (let y = b[1] >= a[1] ? a[1] : a[1] - s + 1; y + (b[1] >= a[1] ? 0 : s - 1) >= y0 && y <= y1; y += b[1] >= a[1] ? s : -s) ys.push(y);
    }
    // A tap with something of two by two: of the four ways it can lie under your finger, the one that fits, at a road.
    if (s === 2 && (single || (a[0] === b[0] && a[1] === b[1]))) {
      let top = -1;
      for (const [i, j] of single ? [[1, 1], [0, 1], [1, 0], [0, 0]] : [[0, 0], [1, 0], [0, 1], [1, 1]]) {
        const x = b[0] - i, y = b[1] - j, g = tool === "raw" && this.groundUnder(x, y), by = (map) => [0, 1].some((k) => [[x + k, y - 1], [x + k, y + 2], [x - 1, y + k], [x + 2, y + k]].some(([X, Y]) => inside(X, Y) && map[idx(X, Y)]));
        const fits = this.free(x, y) && this.free(x + 1, y) && this.free(x, y + 1) && this.free(x + 1, y + 1);
        const v = (fits ? 100 : 0) + (by(this.road) ? 10 : 0) + (single && by(this.rail) ? 5 : 0) + (g ? g.tiles * 4 : 0); if (v > top) { top = v; xs[0] = x; ys[0] = y; }
      }
    }
    for (const y of ys) for (const x of xs) {
      const it = { x, y, s, ok: true, cost: t.cost };
      for (let j = 0; j < s && it.ok; j++) for (let i = 0; i < s && it.ok; i++) if (!(tool === "mstop" ? this.stopFits(x, y) : this.free(x + i, y + j))) { it.ok = false; it.why = !this.owned(x + i, y + j) ? "land" : this.terrain[idx(x + i, y + j)] === T.water ? "water" : "taken"; }
      if (it.ok && tool === "raw") {
        const g = this.groundUnder(x, y);
        if (!g || g.tiles < 2) { it.ok = false; it.why = "ground"; }
        else if (!this.unlocked(g.type)) { it.ok = false; it.why = "locked." + g.type; }
        else it.ground = g;
      }
      add(it);
    }
    return p;
  }
  /** A metro station fits on free land, on a straight bit of street, and on metro track that goes straight on. */
  stopFits(x, y) {
    if (!this.owned(x, y)) return false; const i = idx(x, y), fine = (t) => bits(t & 15) < 2 || (t & 15) === 5 || (t & 15) === 10;
    if (this.terrain[i] === T.water || this.rail[i] || this.lotAt[i] || this.ramp(i) >= 0) return false;
    return (!this.road[i] || bits(this.mask[i]) < 2 || this.mask[i] === 5 || this.mask[i] === 10) && fine(this.tube[i]) && fine(this.tube[i + NN]);
  }
  /** Metro track, over (`metro`) or under (`subway`) the ground. It joins track of its own level where they meet. Start or
   *  end it on track of the other level and it slopes there; on a station it stops above or below the other: people change. */
  planTube(p, add, tool, a, b, first) {
    const down = tool === "subway", up = down ? NN : 0, other = NN - up, M = C.metro, line = this.line(a, b, first), n = line.length;
    // An end on the other level (and not at a station) isn't laid: the track slopes to it.
    const slope = (k) => { const i = idx(...line[k]); return n > 1 && !this.tube[i + up] && !!this.tube[i + other] && !this.lotAt[i]; };
    const from = slope(0) ? 1 : 0, to = n > 1 && slope(n - 1) ? n - 2 : n - 1;
    p.slopes = []; if (from) p.slopes.push(down ? [0, 1] : [1, 0]); if (to < n - 1) p.slopes.push(down ? [n - 1, n - 2] : [n - 2, n - 1]);   // [its place in the line over the ground, under it]
    line.forEach(([x, y], k) => {
      const i = idx(x, y), l = this.lotAt[i] ? this.lots.get(this.lotAt[i]) : null, had = this.tube[i + up], lay = k >= from && k <= to, it = { x, y, s: 1, ok: true, cost: had || !lay ? 0 : down ? M.down.cost : M.up.cost, i, lay };
      const no = (why) => { it.ok = false; it.why = why; }, all = (had & 15) | this.lineBits(line, k), straight = bits(all) < 2 || all === 5 || all === 10;
      if (!this.owned(x, y)) no("land");
      else if (lay && !down && !had && l && l.zone !== "mstop") no("taken");
      else if (lay && l && l.zone === "mstop" && !straight) no("bend");
      else if (lay && !down && this.ramp(i) >= 0 && !straight) no("ramp");
      const s = p.slopes.find((s) => s[0] === k);
      if (s) { const o = this.tube[i] & 15 | this.lineBits(line, k); if (this.road[i] || this.rail[i] || l || this.terrain[i] === T.water || (bits(o) > 1 && o !== 5 && o !== 10)) no("ramp"); }
      add(it);
    });
    if (p.items.some((i) => !i.ok) || from > to || (n < 2 && this.tube[idx(...a) + up])) p.count = 0;
    p.axis = first; p.line = line;
    return p;
  }
  lineBits(line, k) { let m = 0; for (const o of [line[k - 1], line[k + 1]]) if (o) m |= 1 << DIRS.findIndex(([x, y]) => line[k][0] + x === o[0] && line[k][1] + y === o[1]); return m; }
  /** The tiles of an L from a to b. */
  line(a, b, first = 0) {
    const out = [[a[0], a[1]]]; let [x, y] = a;
    const goX = () => { while (x !== b[0]) { x += Math.sign(b[0] - x); out.push([x, y]); } }, goY = () => { while (y !== b[1]) { y += Math.sign(b[1] - y); out.push([x, y]); } };
    if (first === 0) { goX(); goY(); } else { goY(); goX(); }
    return out;
  }
  /** Do it. Returns what was done (for undo), or null with nothing changed. */
  build(p) {
    if (!p.count || p.cost > this.s.cash) return null;
    const op = { cost: p.cost, lots: [], tiles: [] };
    const keep = (i) => op.tiles.push([i, this.road[i], this.rail[i], this.cross[i], this.tube[i], this.tube[i + NN]]);
    if (p.line) {
      if (p.tool === "metro" || p.tool === "subway") {
        const up = p.tool === "subway" ? NN : 0, at = (k) => idx(...p.line[k]) + (p.items[k].lay ? up : NN - up);
        for (const it of p.items) { keep(it.i); if (it.lay) this.tube[it.i + up] |= TUBE; }
        for (let k = 1; k < p.line.length; k++) { const a = p.line[k - 1], b = p.line[k], d = DIRS.findIndex(([x, y]) => a[0] + x === b[0] && a[1] + y === b[1]); this.tube[at(k - 1)] |= 1 << d; this.tube[at(k)] |= 1 << opp(d); }
      } else if (p.tool === "rail") {
        for (const it of p.items) { keep(it.i); this.rail[it.i] |= 16; if (it.cross) this.cross[it.i] = it.cross; }
        for (let k = 1; k < p.line.length; k++) this.joinRail(p.line[k - 1], p.line[k]);
        // A line that ends right next to an open end of rail joins it.
        for (const end of [p.line[0], p.line[p.line.length - 1]]) {
          const i = idx(...end); if (bits(this.rail[i] & 15) > 1 || this.cross[i]) continue;
          for (let d = 0; d < 4; d++) { const x = end[0] + DIRS[d][0], y = end[1] + DIRS[d][1]; if (!inside(x, y)) continue; const j = idx(x, y);
            if (this.rail[j] && !this.cross[j] && !(this.rail[i] & (1 << d)) && bits(this.rail[j] & 15) < 2 && !p.line.some((q) => q[0] === x && q[1] === y)) { keep(j); this.joinRail(end, [x, y]); break; } }
        }
      } else for (const it of p.items) { keep(it.i); this.road[it.i] = Math.max(this.road[it.i], p.tool === "street" ? 1 : 2); if (it.cross) this.cross[it.i] = it.cross; }
    } else for (const it of p.items) if (it.ok) {
      const l = this.addLot(p.tool, it.x, it.y, it.s); op.lots.push(l.id);
      if (it.ground) { l.ground = it.ground.type; l.tiles = it.ground.tiles; }
      if (p.tool === "park") l.built = 1;
    }
    this.s.cash -= p.cost;
    this.rebuild();
    return op;
  }
  joinRail(a, b) {
    const d = DIRS.findIndex(([x, y]) => a[0] + x === b[0] && a[1] + y === b[1]);
    this.rail[idx(...a)] |= 1 << d; this.rail[idx(...b)] |= 1 << opp(d);
  }
  undo(op) {
    for (const id of op.lots) { const l = this.lots.get(id); if (l) this.removeLot(l); }
    for (const [i, a, b, c, d, e] of op.tiles.reverse()) { this.road[i] = a; this.rail[i] = b; this.cross[i] = c; this.tube[i] = d; this.tube[i + NN] = e; }
    this.s.cash += op.cost;
    this.rebuild();
  }
  value(l) { const t = C.tools[l.zone]; return t ? t.cost * (l.s / t.size) ** 2 : 0; }
  /** Clear a tile: the building on it, else metro track over it, else the rail, else the road; with `under` the tunnel
   *  below it, and nothing else. All the money comes back. Returns what came back, or -1. */
  clear(x, y, under = false) {
    if (!inside(x, y)) return -1;
    const i = idx(x, y), l = this.lot(x, y); let back = 0;
    const water = this.terrain[i] === T.water ? C.bridge : 1;
    if (under) { if (!this.tube[i + NN]) return -1; back = this.cutTube(i + NN); }
    else if (l) { if (l.zone === "depot") return -1; back = this.value(l); this.removeLot(l); }
    else if (this.tube[i]) back = this.cutTube(i);
    else if (this.main.has(i)) return -1;
    else if (this.rail[i]) {
      back = C.rail.cost * water;
      for (let d = 0; d < 4; d++) if (this.rail[i] & (1 << d) && inside(x + DIRS[d][0], y + DIRS[d][1])) this.rail[i + STEP[d]] &= ~(1 << opp(d));
      this.rail[i] = 0; this.cross[i] = 0;
    } else if (this.road[i] && i !== idx(...this.gate)) { back = C.roads[this.road[i]].cost * water; this.road[i] = 0; this.cross[i] = 0; }
    else return -1;
    this.s.cash += back;
    this.rebuild();
    return back;
  }
  cutTube(t) {
    for (let d = 0; d < 4; d++) { const o = this.beyond(t, d); if (o >= 0) this.tube[o] &= ~(1 << opp(d)); }
    this.tube[t] = 0; return t >= NN ? C.metro.down.cost : C.metro.up.cost;
  }
  removeLot(l) {
    for (let j = 0; j < l.s; j++) for (let i = 0; i < l.s; i++) this.lotAt[idx(l.x + i, l.y + j)] = 0;
    this.lots.delete(l.id);
    // Cargo on its way there looks for another place.
    for (const v of this.veh) if (v.kind === "truck" && v.phase === "go" && v.to === l.id) v.lost = true;
    for (const s of this.lots.values()) if (s.wait.length) s.wait = s.wait.filter((w) => { if (w.to !== l.id && w.via !== l.id) return true; s.out[w.g] = (s.out[w.g] || 0) + w.n; const c = this.lots.get(w.to); if (c) c.coming[w.g] -= w.n; return false; });
  }
  setRecipe(l, r) {
    if (l.recipe === r) return;
    l.recipe = r; l.k = C.recipes[r].kind; l.prog = 0; l.inp = {}; l.built = Math.min(l.built, 0.3); this.spread();
  }

  // ---- Time ---------------------------------------------------------------------------------------------------
  step(dt) {
    const s = this.s; s.time += dt; this.stamp++;
    const k = Math.exp(-dt / TAU);
    for (const g of GOODS) { const a = this.stat[g]; a.made *= k; a.used *= k; a.shop *= k; a.build *= k; a.out *= k; if (s.market[g]) s.market[g] = Math.max(0, s.market[g] - C.goods[g].depth * dt / 60); }
    for (const m in this.money) this.money[m] *= k;
    this.work(dt); this.sell(dt); this.moveTrains(dt); this.moveVehicles(dt); this.fly(dt); this.commute(dt); this.moveMetro(dt); this.useUp(dt);
    if ((this.tShip -= dt) <= 0) { this.tShip = 0.4; this.ship(0.4); }
    if ((this.tGrow -= dt) <= 0) { this.tGrow = 1; this.grow(1); }
    if (this.redo) { this.redo = false; this.relink(); }
  }
  perMin(v) { return v * 60 / TAU; }
  earn(n, kind) { this.s.cash += n; this.money[kind] += n; }
  say(e) { if (this.events.length < 200) this.events.push(e); }
  count(k, n = 1) { this.s.counts[k] = (this.s.counts[k] || 0) + n; }

  /** Raw land and factories make things; building sites go up. */
  work(dt) {
    for (const l of this.lots.values()) {
      if (l.k && l.built < 1 && l.zone !== "depot" && !(l.zone === "mstop" && l.want)) {
        const slow = l.up ? (l.lv > 2 ? C.build.high : C.build.grow) : C.build[l.zone];
        l.built = Math.min(1, l.built + dt / (slow || 1));
        if (l.built >= 1) { l.up = false; this.say({ type: "built", lot: l.id }); if (l.zone === "mstop") this.fixMetro(); else if (l.zone === "school" || l.zone === "clinic") this.dirty = true; }
      }
      if (l.built < 1 || !l.on) continue;
      if (l.zone === "raw") {
        const g = C.ground[l.ground].good, have = l.out[g] || 0;
        l.full = have >= C.raw.cap;
        if (!l.full) { l.prog += dt * C.raw.rate * this.staff * l.tiles / 4; if (l.prog >= 1) { l.prog -= 1; l.out[g] = have + 1; l.made++; this.stat[g].made++; this.count("made." + g); } }
      } else if (l.zone === "ind" && l.recipe) {
        const r = C.recipes[l.recipe], have = l.out[r.out] || 0;
        l.full = have >= C.factory.cap; l.short = null;
        for (const g in r.in) if ((l.inp[g] || 0) < r.in[g]) l.short = l.short || g;
        l.run = !l.full && !l.short;
        if (l.run) {
          l.prog += dt / r.time * this.staff;
          if (l.prog >= 1) {
            l.prog = 0; l.made++;
            for (const g in r.in) { l.inp[g] -= r.in[g]; this.stat[g].used += r.in[g]; }
            l.out[r.out] = have + 1; this.stat[r.out].made++; this.count("made." + r.out);
          }
        }
      }
    }
  }

  /** Residents buy from the shops: the goods are gone, the money is yours. */
  sell(dt) {
    let shops = null;
    for (const g in C.wants) {
      this.want[g] = Math.min(4 + this.pop / 60, this.want[g] + this.wantOf(g) / 60 * dt);
      while (this.want[g] >= 1) {
        shops = shops || [...this.lots.values()].filter((l) => l.zone === "shop" && l.built >= 1 && l.k);
        let best = null;
        for (const l of shops) if ((l.inp[g] || 0) >= 1 && (l.till || 0) <= this.s.time && (!best || l.inp[g] / C.shop.cap[l.lv] > best.inp[g] / C.shop.cap[best.lv])) best = l;
        if (!best) break;
        this.want[g] -= 1; best.inp[g] -= 1; best.till = Math.max(this.s.time, best.till || 0) + 60 / C.shop.rate[best.lv];
        const pay = C.goods[g].price * C.shop.pay;
        this.earn(pay, "shop"); this.stat[g].used++; this.stat[g].shop++; best.made++; this.count("shop." + g); this.count("sold." + g);
        this.say({ type: "sale", lot: best.id, amount: pay, g });
      }
      const need = this.wantOf(g);
      this.supply[g] += ((need > 0.1 ? clamp(this.perMin(this.stat[g].shop) / need, 0, 1) : 0) - this.supply[g]) * Math.min(1, dt / 8);
    }
  }
  /** Offices wear out desks and computers: they buy new ones, and earn less without. */
  useUp(dt) {
    const O = C.office;
    for (const l of this.lots.values()) if (l.zone === "office" && l.k && l.built >= 1) {
      let have = 0; const uses = O.uses[l.lv]; l.sup = l.sup ?? 0; l.worn = l.worn || {};
      for (const g of uses) {
        const n = l.inp[g] || 0; if (n > 0) have++; if (n < 1) continue;
        l.worn[g] = (l.worn[g] || 0) + dt * O.rate[l.lv] / 60;
        if (l.worn[g] >= 1) { l.worn[g] -= 1; l.inp[g] -= 1; const pay = C.goods[g].price * O.pay; this.earn(pay, "shop"); this.stat[g].used++; this.stat[g].shop++; l.made++; this.count("sold." + g); this.say({ type: "sale", lot: l.id, amount: pay, g }); }
      }
      l.sup += (have / uses.length - l.sup) * Math.min(1, dt / 6);
    }
  }
  /** Loads a minute the town would buy of this. */
  wantOf(g) { const p = this.pop, b = C.buyers; return (p < b.all ? p : b.all + (p - b.all) * b.then) * C.wants[g] / 100 * this.tourism(); }
  tourism() { return this.hasAirport ? C.airport.tourists : 1; }

  exportPrice(g, by) {
    const m = this.s.market[g] || 0;
    return C.goods[g].price * Math.max(C.exportFloor, 1 - 0.6 * m / C.goods[g].depth) * (by === "rail" ? C.railPay : 1);
  }
  sellOut(g, n, by, at) {
    let sum = 0;
    for (let k = 0; k < n; k++) { sum += this.exportPrice(g, by); this.s.market[g] = Math.min(C.goods[g].depth * 1.6, (this.s.market[g] || 0) + 1); }
    this.stat[g].used += n; this.stat[g].out += n; this.count("export", n); this.count("sold." + g, n);
    this.earn(sum, "export"); this.say({ type: "sale", lot: at, amount: sum, g, by });
  }

  // ---- Cargo --------------------------------------------------------------------------------------------------
  room(l, g) {
    const have = (l.inp[g] || 0) + (l.coming[g] || 0);
    if (l.want && l.want[g]) return l.want[g] - (l.coming[g] || 0);
    if (l.built < 1 && !l.up) return 0;
    if (l.zone === "ind") return l.recipe && C.recipes[l.recipe].in[g] ? C.factory.cap - have : 0;
    if (l.zone === "shop") return C.shop.sells[l.lv].includes(g) ? C.shop.cap[l.lv] - have : 0;
    if (l.zone === "office") return l.k && C.office.uses[l.lv].includes(g) ? C.office.cap[l.lv] - have : 0;
    if (l.zone === "airport") return C.airport.takes[g] ? Math.min(C.airport.cap - this.sum(l.inp) - this.sum(l.coming), C.airport.cap / 2 - have) : 0;
    return 0;
  }
  sum(o) { let n = 0; for (const k in o) n += o[k]; return n; }
  trucksOf(l) { return l.zone === "raw" ? C.raw.trucks : l.zone === "ind" ? C.factory.trucks : l.zone === "station" ? C.station.trucks : 0; }
  stops() { return this.stopList; }

  /** Seconds by rail between two stops (station lots or GATE), and the way there. */
  railWay(a, b, blocked = null) {
    const from = a === GATE ? [idx(...this.railGate)] : a.tracks, goal = new Set(b === GATE ? [idx(...this.railGate)] : b.tracks);
    const prev = new Map(); let q = [];
    for (const i of from) if (!prev.has(i)) { prev.set(i, -1); q.push(i); }
    while (q.length) {
      const nx = [];
      for (const i of q) {
        if (goal.has(i)) { const p = []; for (let j = i; j >= 0; j = prev.get(j)) p.push(j); return p.reverse(); }
        for (let d = 0; d < 4; d++) if (this.rail[i] & (1 << d)) {
          const x = i % N + DIRS[d][0], y = ((i / N) | 0) + DIRS[d][1]; if (!inside(x, y)) continue;
          const j = i + STEP[d]; if (prev.has(j) || (blocked && blocked.has(j) && !goal.has(j))) continue;
          prev.set(j, i); nx.push(j);
        }
      }
      q = nx;
    }
    return null;
  }
  railTime(a, b) {
    const key = (a === GATE ? 0 : a.id) * 65536 + (b === GATE ? 0 : b.id);
    let t = this.railT.get(key);
    if (t === undefined) { const p = this.railWay(a, b); t = p ? C.rail.handling + p.length / C.rail.speed + C.rail.wait * 0.7 : Infinity; this.railT.set(key, t); }
    return t;
  }

  /** Every building with cargo and a truck at home sends it to the best place that wants it. */
  ship(dt) {
    const users = {}, far = [];
    for (const l of this.lots.values()) {
      if (!l.on) continue;
      if (l.want) for (const g in l.want) if (this.room(l, g) >= 1) (users[g] = users[g] || []).push(l);
      if (l.built >= 1 || l.up) {
        const gs = l.zone === "ind" && l.recipe ? Object.keys(C.recipes[l.recipe].in) : l.zone === "shop" && l.k ? C.shop.sells[l.lv] : l.zone === "office" && l.k ? C.office.uses[l.lv] : l.zone === "airport" ? Object.keys(C.airport.takes) : null;
        if (gs) for (const g of gs) if (!(l.want && l.want[g])) (users[g] = users[g] || []).push(l);
      }
      if (l.zone === "station" && l.built >= 1 && l.net) far.push(l);
    }
    for (const l of this.lots.values()) {
      const nT = this.trucksOf(l); if (!nT || l.built < 1 || !l.on) continue;
      if (l.zone === "station") this.lastMile(l);
      for (const g in l.out) {
        if (l.busy >= nT) break;
        const have = l.out[g]; if (have < 1) continue;
        if (have < C.traffic.truck && (l.idle += dt) < C.traffic.patience) continue;
        const pick = this.bestPlace(l, g, have, users[g] || [], far);
        if (!pick) continue;
        const n = Math.min(C.traffic.truck, have, pick.room);
        l.out[g] -= n; l.idle = 0;
        if (pick.to > 0) { const c = this.lots.get(pick.to); c.coming[g] = (c.coming[g] || 0) + n; }
        this.send(l, pick.first, { g, n, to: pick.to, via: pick.via, by: pick.by });
      }
    }
  }
  bestPlace(l, g, have, users, stations) {
    const f = this.field(l), drive = (c) => { let t = Infinity; for (const i of c.doors) if (f.dist[i] < t) t = f.dist[i]; return t; };
    // When a load could be at each station by train.
    const arr = [];
    if (stations.length > 1 || (stations.length && this.gateNet)) {
      const own = l.zone === "station";                         // it's already at a station: no train back and forth
      if (!own) for (const s2 of [...stations, GATE]) {
        const net = s2 === GATE ? this.gateNet : s2.net; if (!net) continue;
        let best = Infinity, via = null;
        for (const s1 of stations) if (s1 !== s2 && s1.net === net && this.waiting(s1) < C.station.cap) { const t = drive(s1) + this.railTime(s1, s2); if (t < best) { best = t; via = s1; } }
        if (via) arr.push({ s2, via, t: best });
      }
    }
    let top = null;
    const offer = (o) => { if (!top || o.score > top.score) top = o; };
    let wanted = false;
    for (const c of users) {
      if (c === l) continue;
      const money = c.zone === "airport", builder = c.want && c.want[g]; if (!money) wanted = true;
      const room = this.room(c, g); if (room < 1) continue;
      const cap = c.zone === "ind" ? C.factory.cap : c.zone === "shop" ? C.shop.cap[c.lv] : c.zone === "office" ? C.office.cap[c.lv] : C.airport.cap;
      const base = builder ? (c.zone === "mstop" ? 1400 : 1090) :   // a metro station you paid for goes before everything
         money ? 985 : 1000 + 70 * (room / cap);
      const t = drive(c); if (t < Infinity) offer({ score: base - t, to: c.id, first: c, room });
      for (const a of arr) if (a.s2 !== GATE) { const t2 = a.t + this.driveTime(a.s2, c); if (t2 < t) offer({ score: base - t2 + 1, to: c.id, first: a.via, via: a.s2.id, room }); }
    }
    if (top) return top;
    if (this.s.noExport[g] || (wanted && have < C.raw.cap / 2 && l.zone !== "station")) return null;
    const t = drive(this.depot); if (t < Infinity) offer({ score: 100 * this.exportPrice(g) / C.goods[g].price - t, to: 0, first: this.depot, room: 99, by: "road" });
    for (const a of arr) if (a.s2 === GATE) offer({ score: 100 * C.railPay * this.exportPrice(g) / C.goods[g].price - a.t, to: 0, first: a.via, via: GATE, room: 99, by: "rail" });
    return top;
  }
  waiting(s) { let n = 0; for (const w of s.wait) if (!w.here) n += w.n; return n; }
  /** Cargo that came by train to this station: its trucks bring it to the door. */
  lastMile(l) {
    for (const w of l.wait) {
      if (l.busy >= C.station.trucks) break;
      if (!w.here || w.n < 1) continue;
      const c = this.lots.get(w.to); if (!c || !c.on) { l.out[w.g] = (l.out[w.g] || 0) + w.n; if (c) c.coming[w.g] -= w.n; w.n = 0; continue; }
      const n = Math.min(C.traffic.truck, w.n); w.n -= n;
      this.send(l, c, { g: w.g, n, to: c.id });
    }
    if (l.wait.some((w) => w.n < 1)) l.wait = l.wait.filter((w) => w.n >= 1);
  }
  /** A truck sets off from a building with a load for `first` (where it's going, or the station on the way). */
  send(l, first, load) {
    const path = this.drivePath(l, first);
    if (!path) { l.out[load.g] = (l.out[load.g] || 0) + load.n; const c = this.lots.get(load.to); if (c) c.coming[load.g] -= load.n; return; }
    l.busy++;
    this.veh.push({ id: this.stamp * 4 + this.veh.length, kind: "truck", home: l.id, stop: first.id, phase: "go", path, i: 0, t: 0.5, state: "wait", hold: 0, lane: 0, dir: 0, ...load });
  }

  // ---- Vehicles -------------------------------------------------------------------------------------------------
  key(i, dir, lane) { return i * 8 + dir * 2 + lane; }
  dirAt(p, i) { const a = i < p.length - 1 ? p[i] : p[i - 1], b = i < p.length - 1 ? p[i + 1] : p[i]; return b === undefined || a === undefined ? 1 : STEP.indexOf(b - a); }
  isJunction(i) { return bits(this.mask[i]) > 2; }
  leaveQueue(v) { const q = this.queues.get(v.q); if (q) { const k = q.indexOf(v); if (k >= 0) q.splice(k, 1); if (!q.length) this.queues.delete(v.q); } v.q = -1; }
  enter(v, i, dir, t) {
    const lanes = C.roads[this.road[i]].lanes; let lane = 0;
    if (lanes > 1) { const a = this.queues.get(this.key(i, dir, 0)), b = this.queues.get(this.key(i, dir, 1)); lane = (a ? a[a.length - 1].t : 9) >= (b ? b[b.length - 1].t : 9) ? 0 : 1; }
    v.lane = lane; v.dir = dir; v.t = t; v.q = this.key(i, dir, lane);
    let q = this.queues.get(v.q); if (!q) this.queues.set(v.q, (q = []));
    let k = q.length; while (k > 0 && q[k - 1].t < t) k--;
    q.splice(k, 0, v);
  }
  moveVehicles(dt) {
    const tr = C.traffic, st = this.stamp;
    for (let i = 0; i < NN; i++) if (this.jam[i] > 0) this.jam[i] = Math.max(0, this.jam[i] - dt * (0.02 + this.jam[i] * 0.06));
    // On the road: queue by queue, front to back.
    for (const q of [...this.queues.values()]) for (let k = 0; k < q.length; k++) {
      const v = q[k]; if (v.stamp === st) continue; v.stamp = st;
      const i = v.path[v.i], last = v.i === v.path.length - 1, front = k > 0 ? q[k - 1] : null, sp = C.roads[this.road[i]].speed * (this.isJunction(i) ? 0.72 : 1);
      const push = v.hold > tr.squeeze;
      let t = v.t + sp * dt;
      if (front && !push && t > front.t - tr.gap) t = Math.max(v.t, front.t - tr.gap);
      if (last) { v.v = (t - v.t) / dt; v.t = t; if (t >= 0.5) { this.leaveQueue(v); k--; this.arrive(v); } else if (v.v < sp * 0.3) v.hold += dt; else v.hold = 0; continue; }
      if (t >= 1) {
        const n = v.path[v.i + 1], dir = STEP.indexOf(n - i), nd = v.i + 2 < v.path.length ? dir : dir;
        let free = !this.closed.has(n);
        if (free && !push) {
          const lanes = C.roads[this.road[n]].lanes; let room = false;
          for (let a = 0; a < lanes; a++) { const nq = this.queues.get(this.key(n, nd, a)); if (!nq || nq[nq.length - 1].t >= tr.gap) room = true; }
          free = room;
          if (free && this.isJunction(n)) { const j = this.junction.get(n); if (j && j.dir !== dir && this.s.time - j.at < C.roads[this.road[n]].headway) free = false; else this.junction.set(n, { dir, at: this.s.time }); }
        }
        if (free) { this.leaveQueue(v); k--; v.i++; this.enter(v, n, nd, t - 1); v.hold = 0; v.v = sp; continue; }
        t = Math.max(v.t, 0.999);
      }
      v.v = (t - v.t) / dt; v.t = t;
      if (v.v < sp * 0.3) { v.hold += dt; this.jam[i] = Math.min(1.5, this.jam[i] + dt * 0.3); } else v.hold = 0;
    }
    // At a door: waiting for a gap to drive off, or unloading.
    let gone = false;
    for (const v of this.veh) {
      if (v.state === "wait") {
        const i = v.path[v.i], dir = this.dirAt(v.path, v.i), q = this.queues.get(this.key(i, dir, 0));
        v.hold += dt;
        if (!q || v.hold > tr.squeeze || !q.some((o) => Math.abs(o.t - 0.5) < tr.gap)) { this.enter(v, i, dir, 0.5); v.state = "drive"; v.hold = 0; }
      } else if (v.state === "unload" && (v.hold -= dt) <= 0) this.turnBack(v);
      if (v.state === "gone") gone = true;
    }
    if (gone) this.veh = this.veh.filter((v) => v.state !== "gone");
  }
  arrive(v) {
    if (v.kind === "car") { v.state = "gone"; return; }
    if (v.phase === "back") { v.state = "gone"; const h = this.lots.get(v.home); if (h) h.busy--; return; }
    v.state = "unload"; v.hold = C.traffic.unload;
    const at = this.lots.get(v.stop), { g, n } = v;
    if (v.via) at.wait.push({ g, n, to: v.to, via: v.via });
    else if (v.stop === this.depot.id) this.sellOut(g, n, "road", this.depot.id);
    else this.deliver(at, g, n);
    v.n = 0;
  }
  deliver(c, g, n) {
    c.coming[g] = Math.max(0, (c.coming[g] || 0) - n);
    if (c.want && c.want[g]) {
      c.want[g] -= n; const pay = C.goods[g].price * C.home.pay * n;
      this.earn(pay, "build"); this.stat[g].used += n; this.stat[g].build += n; this.count("sold." + g, n);
      this.say({ type: "sale", lot: c.id, amount: pay, g });
      if (Object.values(c.want).every((k) => k < 1)) { if (c.zone === "mstop") c.want = null; else this.levelUp(c); }
    } else c.inp[g] = (c.inp[g] || 0) + n;
  }
  turnBack(v) {
    const h = this.lots.get(v.home), at = this.lots.get(v.stop);
    if (!h) { v.state = "gone"; return; }
    const p = at && at.doors.length ? this.drivePath(h, at) : null;
    if (!p) { h.busy--; v.state = "gone"; return; }
    v.path = p.reverse(); v.i = 0; v.t = 0.5; v.phase = "back"; v.state = "wait"; v.hold = 0;
  }
  /** Is the way ahead of this vehicle gone, or the place it's going to? */
  stranded(v) {
    if (v.lost || !this.lots.has(v.stop)) return true;
    if (v.state === "unload") return false;
    for (let k = v.i; k < v.path.length; k++) {
      const i = v.path[k]; if (!this.road[i]) return true;
      if (k > v.i && !(this.mask[v.path[k - 1]] & (1 << STEP.indexOf(i - v.path[k - 1])))) return true;
    }
    return false;
  }
  /** After the roads changed: whoever drives over a road that's gone finds another way, or gives the cargo back. */
  fixTraffic() {
    for (const v of this.veh) {
      if (!this.stranded(v)) continue;
      if (v.q >= 0) this.leaveQueue(v);
      v.state = "gone";
      const h = this.lots.get(v.home);
      if (v.kind === "truck") {
        if (h) h.busy--;
        if (v.phase === "go" && v.n) { if (h) h.out[v.g] = (h.out[v.g] || 0) + v.n; const c = this.lots.get(v.to); if (c) c.coming[v.g] = Math.max(0, (c.coming[v.g] || 0) - v.n); }
      }
    }
    this.veh = this.veh.filter((v) => v.state !== "gone");
  }
  /** Residents on their way, from home to work or a shop and back: by metro if that's quicker, else in cars, which fill
   *  the roads too. One trip stands for more people the bigger the town is. */
  commute(dt) {
    const tr = C.traffic, rate = Math.min(tr.maxTrips, this.pop * tr.trips);
    this.carT += dt * rate; if (this.carT < 1) return;
    this.carT = Math.min(3, this.carT - 1);
    const homes = this.homesL, to = this.worksL; if (!homes || !homes.length || !to.length) return;
    const pick = (list) => { const l = list[Math.floor(this.rand() * list.length)], o = list[Math.floor(this.rand() * list.length)]; return (o.lv || 0) > (l.lv || 0) ? o : l; };     // big buildings make more trips
    const h = pick(homes), w = pick(to); if (!this.lots.has(h.id) || !this.lots.has(w.id)) return;
    const back = this.rand() < 0.5, people = Math.max(1, Math.round(this.pop / 120 / Math.max(1, rate)));
    this.trips = (this.trips || 0) * 0.995 + 0.005;
    if (h.near && h.near.length && w.near && w.near.length) {
      const m = back ? this.metroWay(w, h) : this.metroWay(h, w);
      if (m && m.t < (this.driveTime(h, w) + C.metro.park) * C.metro.like) { m.a.q.push({ line: m.line, to: m.b.id, n: people, t: 0, then: m.then }); this.share = (this.share || 0) * 0.995 + 0.005; return; }
    }
    this.share = (this.share || 0) * 0.995;
    if (this.cars >= Math.min(tr.carsTop, tr.maxCars + this.pop / tr.carsPer)) return;
    const path = this.drivePath(h, w); if (!path || path.length < 3) return;
    if (back) path.reverse();
    this.cars++;
    this.veh.push({ id: this.stamp * 4 + this.veh.length, kind: "car", home: h.id, stop: w.id, phase: "go", path, i: 0, t: 0.5, state: "wait", hold: 0, lane: 0, dir: 0, v: 0, tint: Math.floor(this.rand() * 8), q: -1 });
  }

  // ---- The metro ---------------------------------------------------------------------------------------------------
  /** Every piece of track with two or more stations on it is a line. A line's trains drive one closed round (`tour`) that
   *  passes every station, there and back. At a station with a line above and one below, people change. */
  fixMetro() {
    const { tube } = this, seen = new Uint8Array(NN * 2), old = this.lines, stopAt = new Map(), M = C.metro;
    for (const l of this.lots.values()) if (l.zone === "mstop") { l.lines = []; if (l.built >= 1) for (const t of [idx(l.x, l.y), idx(l.x, l.y) + NN]) if (tube[t]) stopAt.set(t, l); }
    this.lines = [];
    for (const t0 of [...stopAt.keys()].sort((a, b) => stopAt.get(a).id * 2 + (a >= NN) - stopAt.get(b).id * 2 - (b >= NN))) if (!seen[t0]) {
      const tiles = [t0], stops = []; seen[t0] = 1;
      for (let q = 0; q < tiles.length; q++) { const t = tiles[q]; if (stopAt.has(t)) stops.push(t); for (let d = 0; d < 4; d++) { const o = this.beyond(t, d); if (o >= 0 && !seen[o]) { seen[o] = 1; tiles.push(o); } } }
      if (stops.length < 2) continue;
      const tour = this.tour(stops, stopAt), id = stopAt.get(t0).id * 2 + (t0 >= NN ? 1 : 0), key = id + ":" + tour.join(), was = old.find((o) => o.key === key), n = clamp(Math.round(tour.length / M.every), 1, M.trains);
      const line = { id, key, tour, tiles, stops: [...new Set(stops.map((t) => stopAt.get(t)))], at: [], down: tiles.filter((t) => t >= NN).length };
      tour.forEach((t, k) => { if (stopAt.has(t)) line.at.push({ k, id: stopAt.get(t).id }); });
      line.trains = was ? was.trains : Array.from({ length: n }, (_, k) => ({ id: this.nextId++, d: line.at[Math.floor(k * line.at.length / n)].k, v: 0, state: "stop", t: k * 0.3, on: [] }));
      const c = old.find((o) => o.id === id); line.color = c ? c.color : [0, 1, 2, 3, 4, 5, 6, 7].find((k) => ![...old, ...this.lines].some((o) => o.color === k)) ?? this.lines.length % 8;
      for (const l of line.stops) l.lines.push(id);
      this.lines.push(line);
    }
    this.lineOf = new Map(this.lines.map((n) => [n.id, n]));
    for (const l of this.lots.values()) if (l.q) l.q = l.q.filter((r) => l.lines.includes(r.line) && this.lots.has(r.to));
    this.walks();
  }
  /** Which stations are within walking distance of every home, office, shop and factory. */
  walks() {
    const stops = new Set(); for (const n of this.lines) for (const s of n.stops) stops.add(s);
    for (const l of this.lots.values()) { l.near = []; if (l.zone === "mstop" || l.zone === "park") continue; for (const s of stops) if (this.foot(l, s) <= C.metro.reach + l.s / 2) l.near.push(s); }
  }
  foot(l, s) { return Math.hypot(s.x - l.x - l.s / 2 + 0.5, s.y - l.y - l.s / 2 + 0.5); }
  /** The shortest way over metro track, piece by piece; null when there's none. */
  tubeWay(a, b) {
    const prev = new Map([[a, -1]]), q = [a];
    for (let k = 0; k < q.length; k++) { const t = q[k]; if (t === b) { const p = []; for (let j = b; j >= 0; j = prev.get(j)) p.push(j); return p.reverse(); } for (let d = 0; d < 4; d++) { const o = this.beyond(t, d); if (o >= 0 && !prev.has(o)) { prev.set(o, t); q.push(o); } } }
    return null;
  }
  /** One closed round past every station of a line: from end to end, with a detour to whatever that misses. */
  tour(stops, stopAt) {
    const len = (a, b) => this.tubeWay(a, b).length;
    const ends = stops.filter((i) => { const seen = new Set([i]), q = [i]; let n = 0; for (let k = 0; k < q.length; k++) for (let d = 0; d < 4; d++) { const j = this.beyond(q[k], d); if (j >= 0 && !seen.has(j)) { seen.add(j); if (stopAt.has(j)) n++; else q.push(j); } } return n < 2; });
    const turn = ends.length ? ends : [stops[0]]; if (turn.length < 2) turn.push(stops.reduce((b, j) => (j !== turn[0] && (b < 0 || len(turn[0], j) > len(turn[0], b)) ? j : b), -1));
    for (;;) {
      const path = []; turn.forEach((i, k) => { path.push(...this.tubeWay(i, turn[(k + 1) % turn.length]).slice(0, -1)); });
      const on = new Set(path), miss = stops.find((i) => !on.has(i)); if (miss === undefined) return path;
      let best = 0, top = Infinity; turn.forEach((i, k) => { const j = turn[(k + 1) % turn.length], c = len(i, miss) + len(miss, j) - len(i, j); if (c < top) { top = c; best = k; } }); turn.splice(best + 1, 0, miss);
    }
  }
  /** How far a train at place k of a line's round still has to go to a station. */
  ahead(line, k, id) { let top = Infinity; const L = line.tour.length; for (const s of line.at) if (s.id === id) top = Math.min(top, (s.k - k + L) % L || L); return top; }
  /** Seconds on a line from one station to another, the wait included. */
  ride(line, a, b) { let top = Infinity; for (const s of line.at) if (s.id === a) top = Math.min(top, this.ahead(line, s.k, b)); return C.metro.wait + top / C.metro.speed * 1.5; }
  /** The best trip by metro between two buildings, with one change at most: { t (seconds), a, line, b, then }, or null. */
  metroWay(from, to) {
    const M = C.metro; let best = null; const offer = (t, a, line, b, then) => { if (!best || t < best.t) best = { t, a, line, b, then }; };
    for (const a of from.near) if (a.q && a.q.length < M.room) for (const b of to.near) if (b !== a) {
      const walk = (this.foot(from, a) + this.foot(to, b)) / M.walk;
      for (const n1 of a.lines) for (const n2 of b.lines) {
        const A = this.lineOf.get(n1), B = this.lineOf.get(n2); if (!A || !B) continue;
        if (A === B) { offer(walk + this.ride(A, a.id, b.id), a, n1, b); continue; }
        for (const c of A.stops) if (c !== a && c !== b && c.lines.includes(n2)) offer(walk + 2 + this.ride(A, a.id, c.id) + this.ride(B, c.id, b.id), a, n1, c, { line: n2, to: b.id });
      }
    }
    return best;
  }
  moveMetro(dt) {
    const M = C.metro;
    for (const n of this.lines) {
      const L = n.tour.length;
      for (const t of n.trains) {
        if (t.state === "stop") {
          t.v = 0; if ((t.t += dt) < M.dwell) continue; if (!t.boarded) this.board(n, t); if (this.gapAhead(n, t) < 2) continue;
          t.state = "run"; t.boarded = false; t.next = n.at.find((s) => s.k > t.d + 0.01) || { ...n.at[0], k: n.at[0].k + L }; continue;
        }
        const left = t.next.k - t.d, vmax = this.gapAhead(n, t) < 1.6 ? 0 : Math.min(M.speed, Math.sqrt(2 * M.accel * Math.max(0.01, left)) + 0.05);
        t.v = Math.min(vmax, t.v + M.accel * dt); t.d = Math.min(t.next.k, t.d + t.v * dt);
        if (t.d >= t.next.k - 0.01) {
          t.d = t.next.k % L; t.state = "stop"; t.t = 0; const s = this.lots.get(t.next.id); let k = 0; if (!s) continue;
          t.on = t.on.filter((r) => { if (r.to !== s.id) return true; if (r.then && this.lots.has(r.then.to) && s.lines.includes(r.then.line)) { s.q.push({ ...r.then, n: r.n, t: 0 }); return false; } k += r.n; return false; });
          if (k) { this.earn(k * M.fare, "metro"); this.count("riders", k); s.made += k; if (n.down) this.count("subway", k); }
        }
      }
    }
    for (const l of this.metroStops()) { for (const r of l.q) r.t += dt; if (l.q.length && l.q[0].t > M.patience) l.q.shift(); }
  }
  metroStops() { const o = new Set(); for (const n of this.lines) for (const s of n.stops) o.add(s); return o; }
  gapAhead(n, t) { const L = n.tour.length; let g = L; for (const o of n.trains) if (o !== t) { const d = (o.d - t.d + L) % L; if (d < g) g = d; } return g || L; }
  /** People on the platform get in when this is the quickest way round to where they're going. */
  board(n, t) {
    t.boarded = true; const k = Math.round(t.d) % n.tour.length, here = n.at.find((a) => a.k === k), s = here && this.lots.get(here.id); if (!s || !s.q) return;
    let room = C.metro.load; for (const r of t.on) room -= r.n;
    const others = n.at.filter((a) => a.id === s.id && a.k !== k);
    s.q = s.q.filter((r) => { if (r.line !== n.id || r.n > room) return true; const d = this.ahead(n, k, r.to); if (others.some((o) => this.ahead(n, o.k, r.to) < d - 1)) return true; room -= r.n; t.on.push(r); return false; });
  }

  // ---- Trains ----------------------------------------------------------------------------------------------------
  /** One train fewer than there are stops on a network (at least one), each with a stop to start from. */
  fixTrains() {
    this.railT = new Map();
    const nets = new Map();
    for (const l of this.lots.values()) if (l.zone === "station" && l.net) { if (!nets.has(l.net)) nets.set(l.net, []); nets.get(l.net).push(l); }
    if (this.gateNet && nets.has(this.gateNet)) nets.get(this.gateNet).push(GATE);
    const keep = [];
    for (const t of this.trains) {
      const fine = t.path.every((p) => p.out || this.rail[idx(p[0], p[1])]) && (t.at === GATE ? this.gateNet : this.lots.has(t.at)) && (t.to === undefined || t.to === GATE || this.lots.has(t.to));
      if (fine) keep.push(t);
      else for (const c of t.cargo) this.giveBack(c, t);
    }
    this.trains = keep;
    for (const [net, stops] of nets) {
      if (stops.length < 2) continue;
      const have = this.trains.filter((t) => this.stopNet(t.to ?? t.at) === net), want = Math.max(1, stops.length - 1);
      const st = stops.filter((s) => s !== GATE);
      for (let k = have.length; k < want; k++) { const s = st[k % st.length]; this.trains.push({ id: this.nextId++, at: s.id, state: "stop", t: 0, path: [[s.tracks[0] % N, (s.tracks[0] / N) | 0]], d: 0, v: 0, cargo: [] }); }
      for (let k = have.length; k > want; k--) { const t = have[k - 1]; if (t.state === "stop" && !t.cargo.length) this.trains.splice(this.trains.indexOf(t), 1); }
    }
    this.trains = this.trains.filter((t) => { const n = nets.get(this.stopNet(t.to ?? t.at)); if (n && n.length > 1) return true; for (const c of t.cargo) this.giveBack(c, t); return false; });
  }
  stopNet(s) { if (s === GATE) return this.gateNet; const l = this.lots.get(s); return l ? l.net : 0; }
  stopLot(s) { return s === GATE ? GATE : this.lots.get(s); }
  giveBack(c, t) {
    const s = this.lots.get(t.from ?? t.at) || [...this.lots.values()].find((l) => l.zone === "station"); if (s) s.out[c.g] = (s.out[c.g] || 0) + c.n;
    const l = this.lots.get(c.to); if (l) l.coming[c.g] = Math.max(0, (l.coming[c.g] || 0) - c.n);
  }
  moveTrains(dt) {
    this.closed.clear();
    const R = C.rail, cap = R.wagons * R.load;
    for (const t of this.trains) {
      if (t.state === "run") {
        const end = t.path.length - 1, left = end - t.d, vmax = Math.min(R.speed, Math.sqrt(2 * R.accel * Math.max(0.02, left)) + 0.05);
        t.v = Math.min(vmax, t.v + R.accel * dt); t.d = Math.min(end, t.d + t.v * dt);
        for (let k = Math.max(0, Math.floor(t.d - TRAIN_LEN - 0.4)); k <= Math.min(end, t.d + 2.6); k++) { const p = t.path[k]; if (!p.out && this.cross[idx(p[0], p[1])]) this.closed.add(idx(p[0], p[1])); }
        if (t.d >= end - 0.01) this.trainIn(t);
        continue;
      }
      t.t += dt; t.v = 0;
      if (t.t < 2.5) continue;
      // At a stop: take what's waiting for the busiest direction, leave when it's worth it or time's up.
      const here = this.stopLot(t.at); if (!here) continue;
      let to = null;
      if (here !== GATE && here.built >= 1) {
        const n = new Map(); for (const w of here.wait) if (!w.here) n.set(w.via, (n.get(w.via) || 0) + w.n);
        for (const [v, k] of n) if (!to || k > n.get(to)) to = v;
        if (to !== null && n.get(to) < cap * 0.6 && t.t < R.wait) continue;
      }
      if (to === null) {
        // Nothing here: go where cargo waits and no train is or is heading.
        let most = 0;
        for (const l of this.lots.values()) if (l.zone === "station" && l.id !== t.at && l.net === this.stopNet(t.at) && !this.trains.some((o) => o !== t && (o.to ?? o.at) === l.id)) { const w = this.waiting(l); if (w > most) { most = w; to = l.id; } }
        if (to === null) { if (t.at !== GATE || t.t < 4) continue; const l = [...this.lots.values()].find((s) => s.zone === "station" && s.net === this.gateNet); if (!l) continue; to = l.id; }
      }
      const way = this.railWay(here, this.stopLot(to), this.reserved(t)); if (!way) continue;    // the track is busy: wait
      const pts = way.map((i) => [i % N, (i / N) | 0]);
      if (to === GATE) for (let k = 1; k < 10; k++) pts.push(Object.assign([this.railGate[0], this.railGate[1] - k], { out: true }));
      if (here === GATE) { const o = []; for (let k = 9; k >= 1; k--) o.push(Object.assign([this.railGate[0], this.railGate[1] - k], { out: true })); pts.unshift(...o); }
      // The wagons stand on the track behind the engine: turn round if we go back the way we came.
      const L = Math.ceil(TRAIN_LEN), old = t.path, tail = old.slice(Math.max(0, old.length - 1 - L), old.length - 1).reverse(), same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1];
      if (tail.length && pts.length > 1 && same(tail[0], pts[1])) { t.path = pts; t.d = Math.min(TRAIN_LEN - 0.85, pts.length - 1); }
      else if (tail.length && same(old[old.length - 1], pts[0])) { t.path = [...tail.reverse(), ...pts]; t.d = t.path.length - pts.length; }
      else { t.path = pts; t.d = 0; }
      if (here !== GATE) {
        let room = cap - this.sum(Object.fromEntries(t.cargo.map((c, k) => [k, c.n])));
        for (const w of here.wait) if (!w.here && w.via === to && room > 0) { const n = Math.min(room, w.n); t.cargo.push({ g: w.g, n, to: w.to }); w.n -= n; room -= n; }
        here.wait = here.wait.filter((w) => w.n > 0);
      }
      t.from = t.at; t.to = to; t.state = "run"; t.v = 0; this.say({ type: "train", at: t.at });
    }
  }
  reserved(t) {
    const r = new Set();
    for (const o of this.trains) if (o !== t && o.state === "run") for (let k = Math.max(0, Math.floor(o.d - TRAIN_LEN)); k < o.path.length; k++) if (!o.path[k].out) r.add(idx(o.path[k][0], o.path[k][1]));
    return r;
  }
  trainIn(t) {
    t.state = "stop"; t.t = 0; t.at = t.to; t.to = undefined;
    const l = this.stopLot(t.at); let n = 0;
    const per = {};
    for (const c of t.cargo) { n += c.n; if (l === GATE) per[c.g] = (per[c.g] || 0) + c.n; else l.wait.push({ g: c.g, n: c.n, to: c.to, here: true }); }
    for (const g in per) this.sellOut(g, per[g], "rail", GATE);
    if (n) this.count("rail", n);
    t.cargo = [];
  }

  // ---- Planes -----------------------------------------------------------------------------------------------------
  fly(dt) {
    const A = C.airport;
    for (const l of this.lots.values()) if (l.zone === "airport" && l.built >= 1) {
      l.fly = (l.fly || 0) + dt;
      const n = Math.floor(this.sum(l.inp));
      if (!l.plane) { if (l.fly > 3 && (n >= A.plane || (n >= 1 && l.fly > A.every))) { l.plane = true; l.fly = 0; } continue; }
      if (l.fly < A.every) continue;
      let room = A.plane, sum = 0, k = 0, top = null;
      for (const g of Object.keys(A.takes)) { const m = Math.min(room, Math.floor(l.inp[g] || 0)); if (!m) continue; l.inp[g] -= m; room -= m; k += m; top = top || g; sum += m * C.goods[g].price * A.takes[g]; this.stat[g].used += m; this.stat[g].out += m; this.count("sold." + g, m); this.count("export", m); }
      this.earn(sum, "export"); this.count("flights"); this.say({ type: "sale", lot: l.id, amount: sum, g: top, by: "air" });
      l.plane = false; l.fly = 0; l.made += k;
    }
  }

  // ---- People -----------------------------------------------------------------------------------------------------
  grow(dt) {
    const s = this.s, empty = { home: [], shop: [], office: [], ind: [], raw: [], station: [], airport: [] };
    let pop = 0, jobs = 0, homeCap = 0, shopRate = 0, upkeep = 0, air = false, cars = 0, desks = 0; this.sky = 0;
    this.homesL = []; this.worksL = [];
    for (const l of this.lots.values()) {
      if (l.zone === "depot") continue;
      if (l.zone === "home" && l.k) { pop += l.people; homeCap += C.home.cap[l.lv]; if (l.on) this.homesL.push(l); }
      if (l.k && l.lv === 3 && l.built >= 1) this.sky++;
      if (l.k && l.on && l.built >= 1 && l.zone !== "home" && l.zone !== "park" && l.zone !== "mstop") this.worksL.push(l);
      if (l.zone === "office" && l.k && l.on && l.built >= 1) desks += C.office.jobs[l.lv] * (0.5 + 0.5 * (l.sup || 0));
      if (l.k && l.on) jobs += l.zone === "raw" ? C.raw.jobs : l.zone === "ind" ? C.factory.jobs : l.zone === "shop" ? C.shop.jobs[l.lv] : l.zone === "station" ? C.station.jobs : l.zone === "airport" ? C.airport.jobs : l.zone === "office" ? C.office.jobs[l.lv] : l.zone === "mstop" ? C.metro.jobs : C[l.zone] && C[l.zone].jobs > 0 ? C[l.zone].jobs : 0;
      if (l.zone === "shop" && l.k) shopRate += C.shop.rate[l.lv];
      if (l.zone === "raw" && l.k) upkeep += C.raw.upkeep; else if (l.zone === "ind" && l.k) upkeep += C.factory.upkeep;
      if (l.zone === "station") upkeep += C.station.upkeep; else if (l.zone === "airport") { upkeep += C.airport.upkeep; air = air || l.built >= 1; } else if (l.zone === "park") upkeep += C.tools.park.upkeep; else if (l.zone === "mstop") upkeep += l.built >= 1 ? C.metro.upkeep : 0; else if (l.zone === "school" || l.zone === "clinic") upkeep += C[l.zone].upkeep;
      if (l.on && (!l.k || (l.zone === "ind" && !l.recipe)) && empty[l.zone]) empty[l.zone].push(l);
    }
    for (const v of this.veh) if (v.kind === "car") cars++;
    this.cars = cars; this.hasAirport = air;
    let roads = 0; for (let i = 0; i < NN; i++) { if (this.road[i]) roads += C.roads[this.road[i]].upkeep; if (this.rail[i] && !this.main.has(i)) roads += C.rail.upkeep; if (this.tube[i]) roads += C.metro.up.upkeep; if (this.tube[i + NN]) roads += C.metro.down.upkeep; }
    for (const n of this.lines) roads += n.trains.length * C.metro.trainUpkeep;
    upkeep += roads + this.trains.length * C.rail.trainUpkeep;
    const tax = pop * C.tax * dt / 60, cost = upkeep * dt / 60;
    this.pop = Math.round(pop); this.jobs = jobs; this.upkeep = upkeep;
    this.earn(tax, "tax"); s.cash -= cost; this.money.upkeep -= cost;
    const workers = pop * C.home.work;
    this.workers = Math.round(workers);
    this.staff = jobs ? clamp(workers / jobs, 0.3, 1) : 1;
    this.earn(desks * C.office.rent * this.staff * dt / 60, "office");
    const target = 26 + jobs / C.home.work * 1.12;
    this.target = target; this.homeCap = homeCap;
    this.unmet = target - homeCap;
    this.demand.home = clamp((target - homeCap) / 40 + (target > homeCap ? 0.12 : 0), 0, 1);
    this.demand.shop = clamp((Object.keys(C.wants).reduce((a, g) => a + this.wantOf(g), 0) * 1.15 - shopRate + 0.6) / 6, 0, 1);
    this.demand.work = clamp((workers - jobs) / Math.max(20, workers) * 1.6, 0, 1);

    // Empty lots with a road to them: something goes up, the longer you wait the more.
    const start = (l, k) => { l.k = k; l.built = 0.001; l.lv = 0; this.dirty = true; };
    for (const l of empty.raw) start(l, C.ground[l.ground].kind);
    for (const l of empty.ind) { l.recipe = l.recipe || this.guessRecipe(l); start(l, C.recipes[l.recipe].kind); }
    const some = (list, n) => { while (n-- > 0 && list.length) yieldOne(list.splice(Math.floor(this.rand() * list.length), 1)[0]); };
    const yieldOne = (l) => start(l, l.zone);
    if (this.demand.home > 0 && this.rand() < 0.22 + pop / 1200) some(empty.home, 1 + Math.floor(this.demand.home * pop / 400));
    if (this.demand.shop > 0 && this.rand() < 0.3) some(empty.shop, 1);
    if (this.demand.work > 0 && this.rand() < 0.3) some(empty.office, 1 + Math.floor(this.demand.work * pop / 900));

    // How people like it at home, and whether they move in.
    const jobless = clamp((workers - jobs) / Math.max(10, workers), 0, 1), H = C.happy; let sum = 0, nH = 0;
    this.why = { parks: 0, food: H.food * this.supply.food, furniture: H.furniture * this.supply.furniture, electronics: H.electronics * this.supply.electronics, cars: H.cars * (this.supply.cars || 0), noWork: H.noWork * jobless, big: H.big * clamp((pop - H.bigFrom) / (H.bigTo - H.bigFrom), 0, 1) };
    for (const l of this.homesL) {
      const i = idx(l.x, l.y), jam = l.doors.reduce((a, d) => Math.max(a, this.jam[d]), 0);
      l.why = { parks: Math.min(H.parks, this.green[i]), pollution: H.pollution * clamp(this.pollution[i] / 30, 0, 1), jam: H.jam * clamp(jam - 0.2, 0, 1), metro: l.near && l.near.length ? H.metro : 0, school: this.school[i] ? H.school : 0, clinic: this.clinic[i] ? H.clinic : 0 };
      const h = H.base + l.why.parks + l.why.pollution + l.why.jam + l.why.metro + l.why.school + l.why.clinic + this.why.big + this.why.cars + this.why.food + this.why.furniture + this.why.electronics + this.why.noWork + (shopRate ? 0 : pop > 30 ? H.noShops : 0);
      l.happy += (clamp(h, 0, 100) - l.happy) * 0.12;
      sum += l.happy * l.people; nH += l.people;
      if (l.built < 1 && !l.up) continue;
      const cap = C.home.cap[l.lv] * (l.happy < 25 ? 0.4 : l.happy < 38 ? 0.75 : 1);
      l.people += clamp(cap - l.people, -0.3 * dt, C.home.grow * dt * (1 + l.lv * 2));
    }
    this.happy = nH ? sum / nH : H.base;
    if (this.dirty) { this.dirty = false; this.spread(); }
    if ((this.tUp -= dt) <= 0) { this.tUp = 2; this.ripen(); }

    // Bigger town, new things.
    const before = s.peak; s.peak = Math.max(s.peak, this.pop);
    if (before < C.land.from && s.peak >= C.land.from) this.say({ type: "unlock", id: "land" });
    for (const u in C.unlock) if (before < C.unlock[u] && s.peak >= C.unlock[u]) this.say({ type: "unlock", id: u });
    while (s.title < C.titles.length - 1 && s.peak >= C.titles[s.title + 1]) { s.title++; this.say({ type: "title", n: s.title }); }
    this.checkGoal();
  }
  /** What a new factory makes: whatever material the town has the most of without a use, else the first it can. */
  guessRecipe() {
    let best = "planks", top = -Infinity;
    const load = {};
    for (const l of this.lots.values()) {
      if (l.zone === "raw") { const g = C.ground[l.ground].good; load[g] = (load[g] || 0) + C.raw.rate * 60 * l.tiles / 4; }
      if (l.recipe) { const r = C.recipes[l.recipe], n = 60 / r.time; load[r.out] = (load[r.out] || 0) + n; for (const g in r.in) load[g] = (load[g] || 0) - r.in[g] * n; }
    }
    for (const id in C.recipes) {
      if (!this.unlocked(id)) continue;
      const r = C.recipes[id]; let spare = Infinity;
      for (const g in r.in) spare = Math.min(spare, (load[g] || 0) / r.in[g]);
      const score = spare + (C.goods[r.out].tier > 1 ? 0.4 : 0) - Math.max(0, load[r.out] || 0) * 0.05;
      if (score > top) { top = score; best = id; }
    }
    return best;
  }
  /** Happy homes and busy shops want to grow: builders order planks and steel. */
  ripen() {
    let open = 0; const ready = [[], []], skies = [];
    for (const l of this.lots.values()) {
      if (l.want) { open++; continue; }
      if (l.zone !== "home" && l.zone !== "shop" && l.zone !== "office") continue;
      const c = C[l.zone], lv = l.lv + 1;
      if (!l.k || l.built < 1 || !l.on || !c.needs[lv]) continue;
      if (this.s.peak < c.pop[lv] || !this.unlockedNeeds(c.needs[lv])) continue;
      if (l.zone === "home" ? l.happy < c.happy[lv] || l.people < c.cap[l.lv] - 0.5 || this.homeCap > this.target * (lv > 1 ? 1.25 : 1) : l.zone === "shop" ? this.demand.shop <= 0 || l.made < 6 : this.demand.work <= 0.05 || this.staff < 1 || l.sup < 0.4) continue;
      if (lv === 2 && !this.block(l)) continue;
      if (lv === 3 && !(l.near && l.near.length)) continue;       // nobody builds a skyscraper without a metro station
      if (lv === 3) skies.push(l); else ready[lv - 1].push(l);
    }
    // Skyscrapers one or two at a time: they eat a truck convoy each.
    if (skies.length && [...this.lots.values()].filter((l) => l.lv === 2 && l.want).length < 1 + Math.floor(this.pop / 2500)) { const l = skies[Math.floor(this.rand() * skies.length)]; l.want = { ...C[l.zone].needs[3] }; }
    let slots = 2 + Math.floor(this.pop / 90) - open;
    while (slots-- > 0) {
      const list = ready[1].length && (this.rand() < 0.6 || !ready[0].length) ? ready[1] : ready[0]; if (!list.length) break;
      const l = list.splice(Math.floor(this.rand() * list.length), 1)[0]; if (l.lv === 1 && (!this.block(l) || this.block(l).some((b) => b.want))) continue;
      l.want = { ...C[l.zone].needs[l.lv + 1] };
    }
  }
  unlockedNeeds(n) { for (const g in n) if (!this.unlocked(g)) return false; return true; }
  /** The four neighbours a level 3 building would take, with l at the top left; null if they aren't all ready. */
  block(l) {
    if (l.s !== 1) return null;
    const out = [];
    for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const o = this.lot(l.x + i, l.y + j); if (!o || o.zone !== l.zone || o.lv !== 1 || o.s !== 1 || o.built < 1 || (o !== l && o.want)) return null; out.push(o); }
    return out;
  }
  levelUp(l) {
    l.want = null;
    if (l.lv === 1) {
      const b = this.block(l); if (!b) return;                   // a neighbour is gone: the builders come back later
      for (const o of b) if (o !== l) { l.people += o.people; for (const g in o.inp) l.inp[g] = (l.inp[g] || 0) + o.inp[g]; this.removeLot(o); }
      l.s = 2; for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) this.lotAt[idx(l.x + i, l.y + j)] = l.id;
    }
    l.lv++; l.up = true; l.built = 0.001; l.v = Math.floor(this.rand() * 1000); this.count("level" + (l.lv + 1));
    this.redo = true;                                            // roads and doors are worked out again after this step
    this.say({ type: "level", lot: l.id, lv: l.lv });
  }

  // ---- Goals ------------------------------------------------------------------------------------------------------
  goalAt(k = this.s.goal) {
    const g = C.goals[k]; if (!g) return null;
    const c = this.s.counts, n = (z, f = () => true) => { let k = 0; for (const l of this.lots.values()) if (l.zone === z && f(l)) k++; return k; };
    const now = {
      road: () => { let k = -4; for (let i = 0; i < NN; i++) if (this.road[i] && this.reach[i]) k++; return k; },
      raw: () => n("raw", (l) => l.on && l.built >= 1), homes: () => this.pop, export: () => c.export || 0, factory: () => c["made.planks"] || 0,
      land: () => c.land || 0, concrete: () => c["made.concrete"] || 0, glass: () => c["made.glass"] || 0, cars: () => c["sold.cars"] || 0, office: () => n("office", (l) => l.k && l.built >= 1), metro: () => c.riders || 0, sky: () => c.level4 || 0, skyline: () => this.sky || 0, metropolis: () => this.pop,
      subway: () => { let k = 0; for (const n of this.lines) k += n.down; return k; },
      food: () => c["made.food"] || 0, shops: () => c["shop.food"] || 0, level2: () => c.level2 || 0, steel: () => c["made.steel"] || 0, furniture: () => c["sold.furniture"] || 0,
      rail: () => c.rail || 0, electronics: () => c["sold.electronics"] || 0, tower: () => c.level3 || 0, flights: () => c.flights || 0, city: () => this.pop,
    }[g.id]();
    return { ...g, now: clamp(Math.floor(now), 0, g.need), done: now >= g.need };
  }
  checkGoal() { const g = this.goalAt(); if (g && g.done) { this.s.cash += g.pay; this.s.goal++; this.say({ type: "goal", id: g.id, pay: g.pay }); } }

  // ---- Saving -------------------------------------------------------------------------------------------------------
  toJSON() {
    const rle = (a) => { let o = ""; const L = a.length; for (let i = 0; i < L;) { let k = 1; while (i + k < L && a[i + k] === a[i]) k++; o += (o ? "," : "") + a[i] + (k > 1 ? "x" + k : ""); i += k; } return o; };
    const out = new Map(); const give = (id, g, n) => { if (!out.has(id)) out.set(id, {}); const o = out.get(id); o[g] = (o[g] || 0) + n; };
    for (const v of this.veh) if (v.kind === "truck" && v.phase === "go" && v.n) give(v.home, v.g, v.n);
    for (const l of this.lots.values()) for (const w of l.wait) give(l.id, w.g, w.n);
    for (const t of this.trains) for (const c of t.cargo) give(this.lots.has(t.from) ? t.from : t.at, c.g, c.n);
    const lots = [];
    for (const l of this.lots.values()) if (l.zone !== "depot") {
      const o = { ...l.out }, x = out.get(l.id); if (x) for (const g in x) o[g] = (o[g] || 0) + x[g];
      lots.push({ z: l.zone, x: l.x, y: l.y, s: l.s, k: l.k, lv: l.lv, v: l.v, b: +l.built.toFixed(2), o, i: l.inp, p: +l.people.toFixed(1), h: Math.round(l.happy), w: l.want || undefined, r: l.recipe || undefined, g: l.ground, t: l.tiles, m: l.made, a: l.auto ? undefined : 0 });
    }
    return { v: 2, seed: this.seed, land: [...this.land].join(""), tube: rle(this.tube), s: { ...this.s, cash: Math.round(this.s.cash * 100) / 100 }, road: rle(this.road), rail: rle(this.rail), cross: rle(this.cross), lots, supply: this.supply };
  }
  static load(j) {
    if (!j || (j.v !== 1 && j.v !== 2)) return null;
    const c = new City(j.seed), one = j.v === 1, S = one ? C.core : N, dy = one ? CORE_Y : 0;
    // A save of the first version is a map of 48 × 48: the same land, now in the middle of the west edge.
    const un = (t, a) => { let i = 0; for (const p of t.split(",")) { const [v, k = 1] = p.split("x").map(Number); for (let e = i + k; i < e; i++) a[((i / S) | 0) * N + (i % S) + dy * N] = v; } if (i !== S * S) throw new Error("a broken save"); };
    const main = [...c.main].map((i) => [i, c.rail[i]]);
    un(j.road, c.road); un(j.rail, c.rail); un(j.cross, c.cross); if (j.tube) { const p = []; for (const q of j.tube.split(",")) { const [v, k = 1] = q.split("x").map(Number); for (let e = 0; e < k; e++) p.push(v); } if (p.length !== NN * 2) throw new Error("a broken save"); c.tube.set(p); } if (j.land) c.land.set([...j.land].map(Number));
    if (one) { for (const [i, m] of main) if (i < dy * N) c.rail[i] = m; const e = idx(...makeMap(j.seed).railEnd); if (c.rail[e]) c.rail[e] |= 1; else c.rail[e] = 17; j = { ...j, lots: j.lots.map((o) => ({ ...o, y: o.y + dy })), s: { ...j.s, goal: j.s.goal < GOALS_V1.length ? C.goals.findIndex((g) => g.id === GOALS_V1[j.s.goal]) : C.goals.findIndex((g) => g.id === "metro") } }; }
    Object.assign(c.s, j.s); Object.assign(c.supply, j.supply);
    for (const o of j.lots) {
      const l = c.addLot(o.z, o.x, o.y, o.s);
      Object.assign(l, { k: o.k, lv: o.lv, v: o.v, built: o.b, out: o.o, inp: o.i, people: o.p, happy: o.h, want: o.w || null, recipe: o.r || null, ground: o.g, tiles: o.t, made: o.m || 0, auto: o.a !== 0 });
      if (l.built < 1 && l.lv > 0) l.up = true;
      if (l.q && l.built > 0) l.want = null;
    }
    c.rebuild(); c.grow(0);
    return c;
  }
}
