// Idle Miner: the rules, without a browser (docs/IDLE-MINER.md). You run a mining company: you choose where to
// dig, who digs where, how deep, and where the wash plants stand. Haulers work on their own.
//
// Three steps in a row, each with a buffer between them: the crew of each dig site fills its spoil heap, haulers
// take the heaps to the plants' stockpiles, and the plants wash their stockpiles and pay for what they recover.
// The slowest step sets the pace, and the HUD shows all three.
//
// The ground is a grid of depths (src/site.js) and every dig site is a cone in it: a floor at depth d with walls
// up to the grass, as steep as the rock allows. A site goes down in small steps; each step costs the tonnes
// between the ground and the bigger cone, so an old pit costs nothing to dig into again and two pits that meet are
// one. A site can have a target depth: there it widens instead, and when it can't widen any more its crew goes
// home and the site is mothballed. A site stops when its next step would reach a wash plant (move the plant), the
// office or the fence (buy the land next to it). Below the groundwater the pits flood unless the pumps keep up.
//
// Everything that moves does so in legs with a duration (walk to a site, drive to a heap, load, tip), and digging
// and washing are rates, so the simulation gives the same result whatever the time step: 1/60 s on screen, 1 s for
// time away. The renderer reads positions from the same legs, and the events the simulation leaves in `events`.
import { CONFIG } from "./config.js";
import {
  Ground, holeShape, coneMax, floorFor, limit, room, heapSpot, plantRect, rectDist, PLANT, local, fenceFor,
  obstacles, route, path, along, dist, OFFICE, officeRect, coneAt,
} from "./site.js";

const C = CONFIG, S = C.site, F = C.floor, W = C.water;
export const SAVE_VERSION = 4;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

/** Targets a site can be told to dig to (metres), offered one after another in the site's panel. */
export const GOALS = [5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 160, 200, 250, 300, 400, 500, 650, 800, 1000];

/** A price rounded to a "nice" number: two significant digits, the second a 0 or 5 for big numbers. */
export function nice(x) {
  if (x < 100) return Math.round(x);
  const p = Math.pow(10, Math.floor(Math.log10(x)) - 1);
  const step = x >= 1000 ? p * 5 : p;
  return Math.round(x / step) * step;
}

/** The layer at a depth (in metres). */
export function layerAt(depth) {
  let l = C.layers[0];
  for (const x of C.layers) if (depth >= x.from) l = x;
  return l;
}
export function nextLayer(depth) { return C.layers.find((x) => x.from > depth) || null; }

const empty = () => ({ t: 0, v: 0, q: 0 });
/** A site's crew, counted from here (Sim.crew). */
const nobody = () => ({ workers: 0, excavators: 0, big: 0, wheel: 0, digW: 0, digE: 0, digB: [], digWh: 0 });
const NOBODY = nobody();
/** The crew's kinds and the list each is kept in. */
const LIST = { worker: "workers", exc: "exc", big: "big", wheel: "wheels" };
const SPEED = { worker: C.worker.walk, exc: C.excavator.drive, big: C.big.drive, wheel: C.wheel.drive };
/** Where free crew number i waits (the office at `o`): workers in the yard, excavators in rows beside it, the
 *  big machines in a line east of the compound. */
function yardSpot(i, o = S.office, kind = "worker") {
  const y = [o[0] + OFFICE.yard[0], o[1] + OFFICE.yard[1]];
  if (kind === "worker") return [y[0] + (i % 8) * 0.95 - 3.3, y[1] + Math.floor(i / 8) * 1.1];
  if (kind === "exc") return [y[0] + (i % 5) * 2.7 - 5.4, y[1] - 3.6 - Math.floor(i / 5) * 3];
  const k = kind === "big" ? i : i + 0.5;
  return [o[0] + OFFICE.box.x1 + 5 + (kind === "wheel" ? 9 : 0), o[1] + OFFICE.box.z0 + 4 + k * 7];
}
/** A price that grows by `grow` for each one owned from `n0` up to `soft`, and by `grow2` after that. */
const ramp = (n, n0, grow, soft, grow2) => Math.pow(grow, Math.max(0, Math.min(n, soft) - n0)) * Math.pow(grow2, Math.max(0, n - soft));
const overlap = (a, b) => a.x0 <= b.x1 && b.x0 <= a.x1 && a.z0 <= b.z1 && b.z0 <= a.z1;
/** Do two footprints come within a metre of each other? */
const near = (a, b) => a.x0 < b.x1 + 1 && a.x1 > b.x0 - 1 && a.z0 < b.z1 + 1 && a.z1 > b.z0 - 1;
const boxOf = (sh) => ({ x0: sh.x - sh.reach - 1, x1: sh.x + sh.reach + 1, z0: sh.z - sh.reach - 1, z1: sh.z + sh.reach + 1 });

// ---- A new game ---------------------------------------------------------------------------------------------
export function newState() {
  const s = {
    v: SAVE_VERSION, cash: 0, earned: 0, time: 0, dug: 0,
    sites: [], siteN: 0, touched: [],
    pits: [],                     // the cones of removed sites ({ x, z, d, rf, seed }): the ground keeps them
    workers: [], tools: 0,
    exc: [], excTier: 0, blast: 0, blastT: 0, pumps: 0,
    big: [], wheels: [],          // mining shovels (each with its model m) and bucket-wheel excavators
    haulers: [], fleet: 0, road: 0,
    washers: [{ x: S.washer[0], z: S.washer[1], feed: empty(), move: 0 }],
    plant: { rate: 0, rec: 0, acc: 0, accT: 0 },
    land: { e: 0, w: 0, n: 0, s: 0 },
    office: [S.office[0], S.office[1]],
    order: null, orderT: 20, orders: 0, rng: 12345,
  };
  for (let i = 0; i < C.worker.start; i++) s.workers.push(unit(i, yardSpot(i)));
  for (let i = 0; i < C.hauler.start; i++) s.haulers.push(hauler(i, local(s.washers[0], PLANT.byHand0)));
  return s;
}
function unit(i, at, m) { const u = { i, site: -1, s: "idle", t: 0, dur: 1, pts: [at], len: 0 }; if (m != null) u.m = m; return u; }
function hauler(i, at) { return { i, s: "", t: 0, dur: 0.5 + i * 0.7, pts: [at], len: 0, load: empty(), site: -1, w: 0, waited: 0 }; }

// ---- A site's next step ---------------------------------------------------------------------------------------
/** The next step of a site: its shape `sh`, its mode ("deep" or "widen") and its cost in tonnes. Adding up the cost
 *  goes over the whole pit, which is slow for a deep one, so it's done only when the answer matters: when another
 *  site digs in the same ground the cost can only drop, by at most what that site took out near here, and until
 *  the site has dug enough for that lowest price there's no need to know the real one. */
class Step {
  constructor(ground, sh, mode) {
    this.ground = ground; this.sh = sh; this.mode = mode; this.box = boxOf(sh);
    this.known = -1;       // the cost when it was last added up (-1: never)
    this.cut = 0;          // it may have dropped by this much since
  }
  priced(cost) { this.known = cost; this.cut = 0; }
  dug() { if (this.known >= 0) this.cut += this.ground.dugNear(this.sh); }
  get cost() {
    if (this.known < 0 || this.cut > 0) this.priced(this.ground.cost(this.sh));
    return this.known;
  }
  /** Is `t` tonnes enough for it? */
  paid(t) {
    if (this.known >= 0 && t < this.known - this.cut - 1e-6) return false;
    return t >= this.cost;
  }
}

// ---- The simulation -----------------------------------------------------------------------------------------
export class Sim {
  constructor(state = newState()) {
    this.s = state;
    this.events = [];
    this.focus = -1;          // the site the player is looking at: new hires go there first
    this.cache = [];          // per site: its next step (a Step), or null
    this.crews = null;        // per site: its crew, or null when it has to be counted again
    this.claims = null;       // per site: the haulers coming, or null when they have to be counted again
    this.cacheW = [];         // per site: its next step outward, for a bucket wheel
    this.onRemove = [];       // called with a site's index when it's removed (the screen and the autoplayer renumber)
    this.sweepAll = true;     // look for sites (and pits) swallowed by others at the next sweep: all of them
    this.sweepBoxes = [];     // … or only those in these boxes, where something was dug
    this.misses = new WeakMap();   // per site or pit: a point where it stuck out of the others when last looked at
    this.inside = new WeakSet();   // sites and pits found swallowed (holes only grow, so they stay swallowed)
    this.ground = new Ground();
    this.refresh();
    for (const sh of [...this.shapes, ...this.pitShapes]) this.ground.stamp(sh);
    // An old save may hold sites that bigger pits swallowed long ago: tidy them up now (no toasts for these).
    this.swept = this.sweep();
    this.events.length = 0;
  }

  static load(json) {
    if (!json || json.v !== SAVE_VERSION) return new Sim(newState());
    const fresh = newState(), s = Object.assign(fresh, json);
    s.plant = Object.assign(newState().plant, json.plant || {});
    s.land = Object.assign(newState().land, json.land || {});
    for (const site of s.sites) { site.heap = Object.assign(empty(), site.heap); site.acc = site.acc || 0; site.accW = site.accW || 0; }
    for (const w of s.washers) w.feed = Object.assign(empty(), w.feed);
    for (const h of s.haulers) h.load = Object.assign(empty(), h.load);
    s.pits = Array.isArray(json.pits) ? json.pits : [];
    return new Sim(s);
  }

  toJSON() { return this.s; }
  emit(e) { if (this.events.length < 400) this.events.push(e); }

  /** The sites' shapes, after anything was dug. */
  refresh() {
    this.circles = null;
    this.shapes = this.s.sites.map((site) => holeShape(site));
    this.pitShapes = this.s.pits.map((p) => holeShape({ ...p, off: true }));
  }
  /** Every hole in the ground: the sites' and the removed sites' pits (haulers drive round them all). */
  holes() { return this.pitShapes.length ? [...this.shapes, ...this.pitShapes] : this.shapes; }
  /** The circles haulers drive round (kept until a shape changes: `circles` is null then). */
  round() { return this.circles || (this.circles = obstacles(this.holes())); }

  // ---- Numbers the screen shows -------------------------------------------------------------------------
  /** The fence, with the land bought. */
  get fence() { return fenceFor(this.s.land); }
  plots() { const l = this.s.land; return l.e + l.w + l.n + l.s; }
  maxSites() { return S.maxSites + this.plots() * C.land.sites; }
  active() { return this.s.sites.filter((x) => !x.off).length; }
  /** The deepest site's depth (the HUD shows it). */
  get depth() { return this.shapes.reduce((m, h) => Math.max(m, h.d), 0); }
  deepest() { let k = -1; this.shapes.forEach((h, i) => { if (k < 0 || h.d > this.shapes[k].d) k = i; }); return k; }
  layer(i = this.deepest()) { return layerAt(i >= 0 ? this.shapes[i].d : 0); }
  /** How hard the rock is at a site, after blasting. */
  hard(i) { const h = this.layer(i).hard; return 1 + (h - 1) * (1 - C.blasting.cut[this.s.blast]); }
  workerRate(i) { return C.worker.rate * C.tools.power[this.s.tools] / this.hard(i); }
  excTier() { return C.excavator.tiers[this.s.excTier]; }
  excRate(i) { return this.excTier().bucket / (C.excavator.cycle * this.hard(i)); }
  /** A mining shovel of model m at site i, and a bucket wheel: tonnes a second. */
  bigRate(i, m) { const B = C.big.models[m]; return B.bucket / (B.cycle * this.hard(i)); }
  wheelRate(i) { return C.wheel.rate / this.hard(i); }
  tier() { return C.hauler.tiers[this.s.fleet]; }
  payload() { return this.tier().t; }
  byHand() { return this.s.fleet === 0; }
  haulSpeed() { return this.tier().speed * C.road.speed[this.s.road]; }
  plantRate() { return C.plant.rate[this.s.plant.rate] / 3600; }
  recovery() { return C.plant.recovery[this.s.plant.rec]; }
  /** How much site i's heap holds: `loads` truckloads, or (a big crew on big land, where a round trip takes a while)
   *  `secs` seconds of its crew's digging, up to `most` loads. Without i, `loads` alone. */
  heapCap(i) {
    const base = Math.max(C.heap.min, C.heap.loads * this.payload());
    if (i == null) return base;
    // The whole crew sent there (not only who's digging now: the heap mustn't shrink when they stop for a full heap).
    const c = this.crew(i), s = this.s;
    let r = c.workers * this.workerRate(i) + c.excavators * this.excRate(i) + c.wheel * this.wheelRate(i);
    for (const u of s.big) if (u.site === i) r += this.bigRate(i, u.m);
    return Math.max(base, Math.min(r * C.heap.secs, C.heap.most * this.payload()));
  }
  feedCap() { return Math.max(C.plant.feed * this.plantRate(), 4 * this.payload()); }
  rect(wi, level = this.s.plant.rate, at) { return plantRect(this.s.washers[wi], level, this.s.plant.rec, at); }

  /** Who works at a site, and who has arrived (digB: the mining shovels that have, by model). Counted for all the
   *  sites at once, and again only after someone was sent somewhere or arrived (`crews` is null then). */
  crew(i) { return (this.crews || (this.crews = this.countCrews()))[i] || NOBODY; }
  countCrews() {
    const out = this.s.sites.map(nobody), s = this.s;
    for (const u of s.workers) { const c = out[u.site]; if (c) { c.workers++; if (u.s === "dig") c.digW++; } }
    for (const u of s.exc) { const c = out[u.site]; if (c) { c.excavators++; if (u.s === "dig") c.digE++; } }
    for (const u of s.big) { const c = out[u.site]; if (c) { c.big++; if (u.s === "dig") c.digB.push(u.m); } }
    for (const u of s.wheels) { const c = out[u.site]; if (c) { c.wheel++; if (u.s === "dig") c.digWh++; } }
    return out;
  }
  manned(i) { const c = this.crew(i); return c.workers + c.excavators + c.big + c.wheel > 0; }
  free(kind) { return this.s[LIST[kind]].filter((u) => u.site < 0).length; }

  // ---- The next step of a site ----------------------------------------------------------------------------
  /** Site i's next step: down (mode "deep") or, at its target depth, out ("widen"); its shape and its cost in
   *  tonnes (see Step). Kept until the site takes it, or its target changes. */
  next(i) { return this.cache[i] || (this.cache[i] = this.planNext(i)); }
  /** Site i's next step outward (for a bucket wheel): the same depth, a wider floor. */
  wide(i) { return this.cacheW[i] || (this.cacheW[i] = this.planWide(i)); }
  planNext(i) {
    const site = this.s.sites[i], d = site.d, goal = site.goal;
    let sh, mode;
    if (goal != null && d >= goal - 1e-6) { mode = "widen"; sh = holeShape(site, d, site.rf + F.widen); }
    else {
      const step = F.step + F.stepK * d, d2 = goal != null ? Math.min(goal, d + step) : d + step;
      mode = "deep"; sh = holeShape(site, d2, Math.max(site.rf, floorFor(d2)));
    }
    return new Step(this.ground, sh, mode);
  }
  planWide(i) {
    const site = this.s.sites[i];
    return new Step(this.ground, holeShape(site, site.d, site.rf + F.widen), "widen");
  }
  /** The ground was just dug within `box`: the steps planned there may cost less now. */
  dirty(box) {
    for (const list of [this.cache, this.cacheW]) for (const c of list) if (c && overlap(c.box, box)) c.dug();
  }

  /** What stops site i's next step: null, or { by: "washer" | "office" | "fence", i }. A plant on the grass stops
   *  a hole whose rim would come near it; a plant on a pit's floor only one that would dig under it. */
  blocker(i) { return this.blockedBy(this.next(i).sh); }
  /** What stops site i's bucket wheel from widening it: null, or as blocker. */
  wideBlocker(i) { return this.blockedBy(this.wide(i).sh); }
  blockedBy(sh) {
    const floors = this.s.washers.map((_, k) => this.floor(k)), o = this.s.office, of = this.officeFloor();
    const L = limit(sh.x, sh.z, this.s.washers, this.s.plant.rate, this.s.plant.rec, this.fence, floors, o, of);
    if (sh.reach >= L.r) return { by: L.by, i: L.i };
    for (let k = 0; k < floors.length; k++) if (floors[k] > 0 && this.digsUnder(sh, this.rect(k), floors[k])) return { by: "washer", i: k };
    if (of > 0 && coneMax(sh, Math.max(0, Math.hypot(sh.x - o[0], sh.z - o[1]) - S.officeR)) > of + 0.02) return { by: "office", i: -1 };
    return null;
  }

  /** The depth of the floor plant wi stands on: 0 on the grass. */
  floor(wi) { const w = this.s.washers[wi], d = w ? this.ground.depth(w.x, w.z) : 0; return d > 0.05 ? d : 0; }
  /** The depth of the floor the office stands on: 0 on the grass. */
  officeFloor() { const o = this.s.office, d = this.ground.depth(o[0], o[1]); return d > 0.05 ? d : 0; }
  /** The office compound's footprint (at `o`, or where it is). */
  officeRect(o = this.s.office) { return officeRect(o); }
  /** Would the cone `sh` dig below `floor` under a plant's footprint `r` (or within the gap round it)? */
  digsUnder(sh, r, floor) { return coneMax(sh, Math.max(0, rectDist(r, sh.x, sh.z) - S.gap)) > floor + 0.02; }

  /** A site's state: "off" (mothballed), "new" (no crew), "dig", "widen" (at its target depth), "blocked" (see
   *  blocker), or "full" (its heap waits for haulers). */
  status(i) {
    const site = this.s.sites[i];
    if (site.off) return "off";
    if (!this.manned(i)) return "new";
    const wide = this.next(i).mode === "widen";
    if (this.blocker(i)) return wide ? "widen" : "blocked";
    if (site.heap.t >= this.heapCap(i) - 1e-9) return "full";
    return wide ? "widen" : "dig";
  }

  // ---- Groundwater ----------------------------------------------------------------------------------------
  /** Water coming in (m³ an hour, from the sites being worked below the table), what the pumps take out, and the
   *  share they keep dry (1 when they keep up). */
  water() {
    let inflow = 0;
    this.s.sites.forEach((site, i) => { if (!site.off && site.d > W.table && this.manned(i)) inflow += (site.d - W.table) * W.inflow; });
    const pumps = W.pumps[this.s.pumps];
    return { inflow, pumps, dry: inflow <= pumps ? 1 : pumps / inflow };
  }
  /** How much of its pace a site keeps for the water (1 above the table or when the pumps keep up). */
  wet(i, dry = this.water().dry) { return this.s.sites[i].d > W.table ? W.min + (1 - W.min) * dry : 1; }
  /** How flooded a site looks: 0 dry, 1 deep in water. */
  flood(i, dry = this.water().dry) { const site = this.s.sites[i]; return !site.off && site.d > W.table && this.manned(i) ? 1 - dry : 0; }

  /** Tonnes a second a site digs with the crew that has arrived (the bucket wheel apart: see wheelDig). */
  digRate(i, dry, c = this.crew(i)) {
    let r = c.digW * this.workerRate(i) + c.digE * this.excRate(i);
    for (const m of c.digB) r += this.bigRate(i, m);
    return r * this.wet(i, dry);
  }
  /** Tonnes a second site i's bucket wheel digs, if it has arrived. */
  wheelDig(i, dry, c = this.crew(i)) { return c.digWh * this.wheelRate(i) * this.wet(i, dry); }

  /** What a tonne dug at a site is worth once washed. */
  tonneValue(i = this.deepest()) { return this.layer(i).value * this.recovery(); }

  pay(amount) {
    if (amount <= 0) return;
    this.s.cash += amount;
    this.s.earned += amount;
  }

  // ---- The clock ----------------------------------------------------------------------------------------
  tick(dt) {
    const s = this.s;
    s.time += dt;
    for (const u of s.workers) this.run(u, dt, (a) => this.nextUnit(a, "worker"));
    for (const u of s.exc) this.run(u, dt, (a) => this.nextUnit(a, "exc"));
    for (const u of s.big) this.run(u, dt, (a) => this.nextUnit(a, "big"));
    for (const u of s.wheels) this.run(u, dt, (a) => this.nextUnit(a, "wheel"));
    this.tickDig(dt);
    for (const h of s.haulers) this.run(h, dt, (a) => this.nextHauler(a));
    this.tickPlants(dt);
    this.tickOrders(dt);
    // Once a second, tidy up the sites other pits swallowed.
    if (Math.floor(s.time) !== Math.floor(s.time - dt)) this.sweep();
    if (s.blast && (s.exc.some((u) => u.s === "dig") || s.big.some((u) => u.s === "dig"))) {
      s.blastT += dt;
      if (s.blastT >= C.blasting.every) { s.blastT -= C.blasting.every; this.emit({ type: "blast", site: this.deepest() }); }
    }
  }

  /** Time away: run the site in steps of a second, all at once. */
  advance(seconds) {
    const job = this.away(seconds);
    job.run();
    return job.result();
  }
  /** Time away in pieces, so the screen can show how far it is (a big mine takes a while): run(ms) works for about
   *  that long and says whether it's done; `left` is the seconds still to go, more() adds some. Nothing may read
   *  the ground until it's done (Ground.coarse). */
  away(seconds) {
    const sim = this, cap = C.away.cap, cash = this.s.cash, depth = this.depth;
    return {
      total: Math.min(seconds, cap), left: Math.min(seconds, cap),
      more(s) { s = Math.min(s, cap - this.total); if (s > 0) { this.total += s; this.left += s; } },
      run(ms = Infinity) {
        const end = ms === Infinity ? Infinity : performance.now() + ms;
        sim.ground.coarse = true;
        while (this.left > 0) {
          sim.tick(Math.min(C.away.step, this.left));
          sim.events.length = 0;
          this.left -= C.away.step;
          if (performance.now() >= end) break;
        }
        if (this.left > 0) return false;
        this.left = 0;
        sim.ground.finish();
        return true;
      },
      result() { return { seconds: this.total, cash: sim.s.cash - cash, depth: sim.depth - depth }; },
    };
  }

  // ---- Legs -----------------------------------------------------------------------------------------------
  leg(a, s, dur, pts) {
    // Someone of a crew left or arrived, or a hauler (they have a load) set off or got loaded.
    if (a.s !== s) { if (a.load) this.claims = null; else this.crews = null; }
    a.s = s; a.t = 0; a.dur = Math.max(1e-3, dur); a.pts = pts; a.len = pts.length > 1 ? path(pts).len : 0;
  }
  wait(a, s, dur) { this.leg(a, s, dur, a.pts && a.pts.length === 1 ? a.pts : [this.at(a)]); }
  at(a) {
    if (!a.pts || a.pts.length === 1) return a.pts ? a.pts[0] : [0, 0];
    const p = along(path(a.pts), a.len * clamp(a.t / a.dur, 0, 1));
    return [p.x, p.z];
  }
  end(a) { return a.pts[a.pts.length - 1]; }
  run(a, dt, next) {
    while (dt > 0) {
      const rest = a.dur - a.t;
      if (dt < rest) { a.t += dt; break; }
      dt -= rest; a.t = a.dur;
      next(a);
    }
  }

  // ---- The crew: workers and excavators ----------------------------------------------------------------
  // A unit sent to a site walks (or drives) there and digs until it is sent away; then it goes back to the yard.
  nextUnit(u, kind) {
    switch (u.s) {
      case "go": case "dig": this.wait(u, "dig", 2); break;
      case "home": case "idle": this.wait(u, "idle", 2); break;
      default: this.wait(u, u.site >= 0 ? "dig" : "idle", 1);
    }
  }

  sendTo(u, kind, site) {
    const here = this.at(u), speed = SPEED[kind], from = u.site;
    u.site = site;
    this.crews = null;
    if (site >= 0) {
      const sh = this.shapes[site], a = Math.atan2(here[1] - sh.z, here[0] - sh.x), r = Math.max(0.3, sh.rf - 0.8);
      const to = [sh.x + Math.cos(a) * r, sh.z + Math.sin(a) * r];
      this.leg(u, "go", dist(here, to) / speed, [here, to]);
    } else if ((kind === "big" || kind === "wheel") && from >= 0 && this.shapes[from]) {
      // A machine this big doesn't drive home: it climbs out and parks on the rim, toward the office.
      const sh = this.shapes[from], o = this.s.office, a = Math.atan2(o[1] - sh.z, o[0] - sh.x) + (u.i % 5 - 2) * 0.35;
      const to = [sh.x + Math.cos(a) * (sh.reach + 4), sh.z + Math.sin(a) * (sh.reach + 4)];
      this.leg(u, "home", dist(here, to) / speed, [here, to]);
    } else {
      const to = yardSpot(u.i, this.s.office, kind);
      this.leg(u, "home", dist(here, to) / speed, [here, to]);
    }
  }

  /** Is there room on site i for one more of `kind` (a mining shovel of model m, or any that may go this deep)? */
  fits(kind, i, m) {
    const sh = this.shapes[i], r = room(sh), c = this.crew(i);
    if (kind === "worker") return r.workers - c.workers;
    if (kind === "exc") return r.excavators - c.excavators;
    if (kind === "wheel") return r.wheel - c.wheel;
    if (m != null && sh.d < C.big.models[m].needsDepth) return 0;
    return r.big - c.big;
  }

  /** Send a free worker ("worker"), excavator ("exc"), mining shovel ("big") or bucket wheel ("wheel") to a site
   *  (a mothballed one opens again). A mining shovel: the biggest free one that may go this deep (or model m).
   *  False if there's none free, or no room. */
  assign(kind, site, m) {
    const list = this.s[LIST[kind]], sh = this.shapes[site], rec = this.s.sites[site];
    if (!sh || rec.drop) return false;
    if (rec.off && this.active() >= this.maxSites()) return false;
    if (this.fits(kind, site) <= 0) return false;
    const can = (u) => kind !== "big" || (m != null ? u.m === m : sh.d >= C.big.models[u.m].needsDepth);
    // The nearest free one (of the biggest model that fits, for the mining shovels).
    let best = null;
    const better = (u) => !best || (kind === "big" && u.m !== best.m ? u.m > best.m : dist(this.at(u), [sh.x, sh.z]) < dist(this.at(best), [sh.x, sh.z]));
    for (const u of list) if (u.site < 0 && can(u) && better(u)) best = u;
    if (!best) return false;
    if (rec.off) { rec.off = false; this.inside.delete(rec); this.refresh(); this.emit({ type: "reopen", site }); }
    this.sendTo(best, kind, site);
    this.emit({ type: "assign", kind, site });
    return true;
  }

  /** Send one of a site's crew of `kind` back to the yard (a mining shovel: the smallest). */
  unassign(kind, site) {
    const list = this.s[LIST[kind]];
    if (kind === "big") {
      let pick = null;
      for (const u of list) if (u.site === site && (!pick || u.m <= pick.m)) pick = u;
      if (pick) { this.sendTo(pick, kind, -1); return true; }
      return false;
    }
    for (let k = list.length - 1; k >= 0; k--) if (list[k].site === site) { this.sendTo(list[k], kind, -1); return true; }
    return false;
  }

  /** Mothball site i: its crew goes back to the yard and its label goes. Putting a crew on it opens it again. */
  mothball(i) {
    const site = this.s.sites[i];
    if (!site || site.off) return false;
    for (const k of Object.keys(LIST)) while (this.unassign(k, i));
    site.off = true;
    this.refresh();
    this.sweepAt(this.shapes[i]);
    return true;
  }

  // ---- Removing sites -----------------------------------------------------------------------------------
  /** Is shape `sh` swallowed by the other holes: is the ground they dig at least as deep everywhere it digs? Then
   *  it adds nothing to the ground, and the site (or pit) can go. `rec` is its site or pit (where it stuck out
   *  last time is kept for it: holes only grow, so that's where to look first). */
  covered(sh, rec) {
    if (this.inside.has(rec)) return true;
    if (sh.d < 0.05) return false;
    // The others: not those already found swallowed (they're going), so that two pits that hold each other don't
    // both go.
    const box = boxOf(sh), others = [];
    const add = (o, r) => { if (r !== rec && !this.inside.has(r) && o.d >= 0.05 && overlap(boxOf(o), box)) others.push(o); };
    this.shapes.forEach((o, i) => add(o, this.s.sites[i]));
    this.pitShapes.forEach((o, k) => add(o, this.s.pits[k]));
    if (!others.length) return false;
    const miss = (x, z) => { this.misses.set(rec, [x, z]); return false; };
    const last = this.misses.get(rec);
    if (last && !this.coveredAt(sh, others, last[0], last[1])) return false;
    const G = this.ground, [i0, i1, j0, j1] = G.range(box.x0, box.x1, box.z0, box.z1), c = G.cell;
    // A few points first (the middle of its floor, round the edge of the floor, halfway up the walls): a site that
    // isn't swallowed usually shows it there, before the whole grid is looked at.
    for (const [r, n] of [[0, 1], [sh.rf * 0.9, 8], [(sh.rf + sh.R) / 2 / 1.1, 8]]) for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2, x = sh.x + Math.cos(a) * r, z = sh.z + Math.sin(a) * r;
      if (!this.coveredAt(sh, others, x, z)) return miss(x, z);
    }
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const x = G.x0 + i * c, z = G.z0 + j * c;
      if (!this.coveredAt(sh, others, x, z)) return miss(x, z);
    }
    this.inside.add(rec);
    return true;
  }
  coveredAt(sh, others, x, z) {
    const want = coneAt(sh, x, z);
    if (want < 0.02) return true;
    for (const o of others) if (coneAt(o, x, z) >= want - 0.01) return true;
    return false;
  }

  /** Remove site i: its crew goes back to the yard and the site goes, but its pit stays in the ground (a new site
   *  can start in it, and dig deeper from its floor). With dirt still on its heap it waits, mothballed, until the
   *  haulers have taken it. True if it's gone or going. */
  remove(i) {
    const site = this.s.sites[i];
    if (!site) return false;
    if (!site.off) this.mothball(i);
    site.drop = true;
    this.sweepAt(this.shapes[i]);
    this.sweep();
    return true;
  }

  /** Remove every site at once (`onlyOff`: only the mothballed ones), to plan the next dig on the old floors. Each
   *  goes as remove() says (its pit stays; with dirt on its heap it waits for the haulers). Returns the sites
   *  removed or going (their numbers, `n`). */
  removeAll(onlyOff = false) {
    const list = this.s.sites.filter((site) => !site.drop && (!onlyOff || site.off));
    // Nothing leaves the lists until the sweep, so the indices hold while each is mothballed and marked.
    for (const site of list) {
      const i = this.s.sites.indexOf(site);
      if (!site.off) this.mothball(i);
      site.drop = true;
      this.sweepAt(this.shapes[i]);
    }
    this.sweep();
    return list.map((site) => site.n);
  }

  /** Look for swallowed sites near the shape `sh` (where something was dug, or a site was mothballed) at the
   *  next sweep. */
  sweepAt(sh) {
    const b = boxOf(sh), list = this.sweepBoxes;
    // The same site digging again and again: its box grows, it isn't added again.
    for (const a of list) if (overlap(a, b)) { a.x0 = Math.min(a.x0, b.x0); a.x1 = Math.max(a.x1, b.x1); a.z0 = Math.min(a.z0, b.z0); a.z1 = Math.max(a.z1, b.z1); return; }
    if (list.length < 64) list.push(b); else this.sweepAll = true;
  }

  /** Remove what's done with: mothballed sites swallowed by other pits, sites the player removed (their pits stay),
   *  and removed pits that other pits swallowed. A site goes once the haulers have emptied its heap. Returns how
   *  many sites went. */
  sweep() {
    const all = this.sweepAll, boxes = this.sweepBoxes;
    this.sweepAll = false; this.sweepBoxes = [];
    if (!all && !boxes.length) return 0;
    const near = (sh) => { if (all) return true; const b = boxOf(sh); return boxes.some((a) => overlap(a, b)); };
    let gone = 0;
    for (let i = this.s.sites.length - 1; i >= 0; i--) {
      const site = this.s.sites[i], sh = this.shapes[i];
      if (!site.off || !(site.drop || near(sh))) continue;
      const swallowed = this.covered(sh, site);
      if (!site.drop && !swallowed) continue;
      // Dirt still on the heap: the haulers take it first.
      if (site.heap.t > 1e-6) { this.sweepAt(sh); continue; }
      this.drop(i, !swallowed);
      gone++;
    }
    for (let k = this.s.pits.length - 1; k >= 0; k--) {
      const sh = this.pitShapes[k];
      if (near(sh) && this.covered(sh, this.s.pits[k])) { this.s.pits.splice(k, 1); this.pitShapes.splice(k, 1); this.circles = null; }
    }
    return gone;
  }

  /** Take site i out of the lists (keeping its pit in the ground, `pit`), and renumber the rest. */
  drop(i, pit) {
    const s = this.s, site = s.sites[i];
    if (pit) { s.pits.push({ x: site.x, z: site.z, d: site.d, rf: site.rf, seed: site.seed }); }
    for (const k of Object.keys(LIST)) for (const u of s[LIST[k]]) if (u.site === i) this.sendTo(u, k, -1);
    s.sites.splice(i, 1);
    this.crews = null; this.claims = null;
    this.cache.splice(i, 1); this.cacheW.splice(i, 1);
    const fix = (j) => (j === i ? -1 : j > i ? j - 1 : j);
    for (const k of Object.keys(LIST)) for (const u of s[LIST[k]]) u.site = fix(u.site);
    this.crews = null;
    for (const h of s.haulers) {
      const was = h.site;
      h.site = fix(h.site);
      this.claims = null;
      if (was === i && (h.s === "go" || h.s === "loadWait")) this.chooseHeap(h);
    }
    s.touched = s.touched.map((key) => key.split("-").map(Number)).filter(([a, b]) => a !== i && b !== i)
      .map(([a, b]) => fix(a) + "-" + fix(b));
    this.focus = fix(this.focus);
    // Events not yet shown name sites by their index: renumber them, and forget those about this site.
    this.events = this.events.filter((e) => {
      for (const f of ["site", "a", "b"]) if (typeof e[f] === "number") { if (e[f] === i) return false; e[f] = fix(e[f]); }
      if (e.type === "site") { if (e.i === i) return false; e.i = fix(e.i); }
      return true;
    });
    this.refresh();
    this.emit({ type: "removed", n: site.n, pit: !!pit });
    for (const f of this.onRemove) f(i);
  }

  /** Tell site i how deep to dig (metres), or null for no limit. */
  setGoal(i, goal) {
    const site = this.s.sites[i];
    if (!site) return;
    site.goal = goal == null ? null : goal;
    this.cache[i] = null;
  }

  /** Where there's room for one more (the focused site first, then the open site with the most room). A bucket
   *  wheel goes where the site can widen; a mining shovel (model m) where it may go that deep. */
  bestSite(kind, m) {
    const fits = (i) => this.fits(kind, i, m);
    const stuck = (i) => (kind === "wheel" ? !!this.wideBlocker(i) : !!this.blocker(i));
    const ok = (i) => !stuck(i);
    if (this.focus >= 0 && this.focus < this.s.sites.length && fits(this.focus) > 0 && ok(this.focus)) return this.focus;
    let best = -1, most = 0;
    this.s.sites.forEach((site, i) => {
      if (site.off) return;
      const f = fits(i) - (stuck(i) ? 100 : 0) + (kind === "wheel" ? this.shapes[i].d / 1000 : 0);
      if (f > most) { most = f; best = i; }
    });
    return best;
  }

  // ---- Dig sites ----------------------------------------------------------------------------------------
  /** Can a new dig site start at (x, z)? null if so, else why not. On the slope of an old pit is fine. */
  siteProblem(x, z) {
    const b = this.fence, m = S.fenceGap + 1.2;
    if (this.active() >= this.maxSites() || this.s.sites.length >= S.maxRecords) return "max";
    if (x < b.x0 + m || x > b.x1 - m || z < b.z0 + m || z > b.z1 - m) return "fence";
    if (Math.hypot(x - this.s.office[0], z - this.s.office[1]) < S.officeR + S.clear) return "office";
    if (this.s.washers.some((w, i) => rectDist(this.rect(i), x, z) < S.clear + 1)) return "washer";
    if (this.shapes.some((h, i) => !this.s.sites[i].drop && Math.hypot(x - h.x, z - h.z) < Math.max(4, h.rf + S.apart))) return "hole";
    return null;
  }

  /** The site newSite(x, z) would start, not added: stakes in the ground, or in an old pit the deepest floor that
   *  fits in the ground as it is. */
  startAt(x, z) {
    const s = this.s, i = s.sites.length;
    const site = { n: s.siteN + 1, x, z, d: 0, rf: F.rf[0], t: 0, acc: 0, accW: 0, heap: empty(), goal: null, off: false,
      seed: ((i * 2.399 + x * 0.37 + z * 0.73) % 6.283 + 6.283) % 6.283 };
    let lo = 0, hi = this.ground.lowest(x, z, F.rf[0]);
    const fits = (d) => this.ground.cost(holeShape(site, d, floorFor(d))) < 1e-3;
    if (hi > 0.05) {
      if (fits(hi)) lo = hi;
      else for (let k = 0; k < 24; k++) { const mid = (lo + hi) / 2; if (fits(mid)) lo = mid; else hi = mid; }
      site.d = lo; site.rf = floorFor(lo);
    }
    return site;
  }

  /** What would stop a site started at (x, z) at its first step (null if nothing): deep in an old pit its cone is
   *  wide from the start, and can reach a plant, the office or the fence at once. */
  startBlocker(x, z) {
    const site = this.startAt(x, z), d2 = site.d + F.step + F.stepK * site.d;
    return this.blockedBy(holeShape(site, d2, Math.max(site.rf, floorFor(d2))));
  }

  /** Start a dig site at (x, z): stakes in the ground, or a floor in an old pit (as deep as the ground lets it
   *  start without digging anything). Returns its index, or -1. */
  newSite(x, z) {
    if (this.siteProblem(x, z)) return -1;
    const s = this.s, i = s.sites.length, site = this.startAt(x, z);
    s.siteN++;
    s.sites.push(site);
    this.crews = null;
    this.cache[i] = null; this.cacheW[i] = null;
    this.refresh();
    this.emit({ type: "site", i });
    return i;
  }

  /** The heap of site i: on the rim toward the nearest plant (null if there's no site i: all removed). */
  heap(i) {
    const sh = this.shapes[i];
    if (!sh) return null;
    const w = this.nearestWasher([sh.x, sh.z]);
    return heapSpot(sh, local(w, PLANT.byHand), this.holes().filter((o) => o !== sh));
  }
  nearestWasher(p) {
    let best = this.s.washers[0];
    for (const w of this.s.washers) if (dist([w.x, w.z], p) < dist([best.x, best.z], p)) best = w;
    return best;
  }

  /** Take site i's next step (or, `out`, its bucket wheel's step outward): the ground is dug to its new cone. */
  step(i, out = false) {
    const site = this.s.sites[i], n = out ? this.wide(i) : this.next(i), before = layerAt(site.d);
    site.d = n.sh.d; site.rf = n.sh.rf;
    // The steps after this one are priced while the ground is dug (the wheel's only if there's a wheel here).
    const next = this.planNext(i), wide = this.cacheW[i] ? this.planWide(i) : null, costs = [0, 0];
    this.cache[i] = null; this.cacheW[i] = null;
    if (this.ground.stamp(n.sh, next.sh, wide && wide.sh, costs, site)) { this.dirty(n.box); this.sweepAt(n.sh); }
    next.priced(costs[0]); this.cache[i] = next;
    if (wide) { wide.priced(costs[1]); this.cacheW[i] = wide; }
    this.shapes[i] = holeShape(site);
    this.circles = null;
    const after = layerAt(site.d);
    if (after !== before) this.emit({ type: "layer", layer: after.id, site: i });
    // Two pits that meet are one now.
    const sh = this.shapes[i];
    this.shapes.forEach((o, j) => {
      if (j === i || o.D < 0.05 || Math.hypot(o.x - sh.x, o.z - sh.z) > o.R + sh.R - 0.5) return;
      const key = Math.min(i, j) + "-" + Math.max(i, j);
      if (this.s.touched.includes(key)) return;
      this.s.touched.push(key);
      this.emit({ type: "merge", a: Math.min(i, j), b: Math.max(i, j) });
    });
    return n.mode;
  }

  tickDig(dt) {
    const s = this.s, n = s.sites.length;
    if (!n) return;
    const dry = this.water().dry;
    for (let i = 0; i < n; i++) {
      const site = s.sites[i];
      if (site.off) continue;
      const c = this.crew(i);
      let rate = this.digRate(i, dry, c), out = this.wheelDig(i, dry, c);
      // At its target the whole crew widens, the bucket wheel with them.
      if (out > 0 && this.next(i).mode === "widen") { rate += out; out = 0; }
      if (rate > 0) {
        if (this.blocker(i)) {
          // At its target and as wide as it can get: done.
          if (this.next(i).mode === "widen") { this.mothball(i); this.emit({ type: "done", site: i }); continue; }
        } else {
          const t = this.toHeap(i, rate * dt);
          site.acc += t;
          for (let k = 0; k < 60; k++) {
            const nx = this.next(i);
            if (!nx.paid(site.acc) || this.blocker(i)) break;
            site.acc -= nx.cost;
            this.step(i);
          }
        }
      }
      // The bucket wheel widens the site while the rest dig down.
      if (out > 0 && !this.wideBlocker(i)) {
        const t = this.toHeap(i, out * dt);
        site.accW += t;
        for (let k = 0; k < 60; k++) {
          const nx = this.wide(i);
          if (!nx.paid(site.accW) || this.wideBlocker(i)) break;
          site.accW -= nx.cost;
          this.step(i, true);
        }
      }
    }
  }

  /** Put up to t tonnes dug at site i on its heap (as much as fits); returns what went. */
  toHeap(i, t) {
    const s = this.s, site = s.sites[i], o = s.order;
    t = Math.min(t, this.heapCap(i) - site.heap.t);
    if (t <= 1e-12) return 0;
    const L = layerAt(site.d);
    site.heap.t += t; site.heap.v += t * L.value;
    // An order for this layer pays more, up to what it asks for.
    if (o && o.layer === L.id && o.dug < o.need) {
      const q = Math.min(t, o.need - o.dug);
      o.dug += q; site.heap.q += q; site.heap.v += q * L.value * (o.mult - 1);
    }
    s.dug += t; site.t += t;
    return t;
  }

  // ---- Haulers ------------------------------------------------------------------------------------------
  // To the fullest heap → (wait for a load) → load → to the plant with the most room → (a truck backs up to the
  // tip) → (wait for room) → tip → on to the next heap.
  /** Whether hauler h is on its way to a heap (or waits there for a load). */
  coming(h) { return h.site >= 0 && (h.s === "go" || h.s === "loadWait"); }
  /** Per site: how many haulers are coming. Kept until one of them does something else (`claims` is null then). */
  countClaims() {
    const n = new Array(this.s.sites.length).fill(0);
    for (const h of this.s.haulers) if (this.coming(h)) n[h.site]++;
    return n;
  }

  pickHeap(h) {
    let best = -1, most = 0.01;
    const n = this.claims || (this.claims = this.countClaims()), own = this.coming(h) ? h.site : -1, p = this.payload(), sites = this.s.sites;
    for (let i = 0; i < sites.length; i++) {
      const site = sites[i], others = (n[i] || 0) - (i === own ? 1 : 0);
      const left = site.heap.t - others * p + (!site.off && this.manned(i) ? p * 0.5 : 0);
      if (left > most) { most = left; best = i; }
    }
    return best;
  }

  pickWasher(from) {
    let best = 0, score = Infinity;
    this.s.washers.forEach((w, i) => {
      const room = w.feed.t / this.feedCap() + (w.move > 0 ? 0.5 : 0), d = dist(from, [w.x, w.z]);
      const sc = room * 60 + d;
      if (sc < score) { score = sc; best = i; }
    });
    return best;
  }

  drive(h, s, to, loaded) {
    const here = this.at(h), pts = route(here, to, this.round(), this.fence);
    const p = path(pts), v = this.haulSpeed() * (loaded ? C.hauler.loaded : 1);
    this.leg(h, s, p.len / v, p.pts);
  }

  /** Where a hauler stops at plant w: a truck at the turn (then backs up to the tip), a wheelbarrow at the tip. */
  stopAt(w) { return local(w, this.byHand() ? (this.s.plant.rate ? PLANT.byHand : PLANT.byHand0) : PLANT.turn); }

  nextHauler(h) {
    const s = this.s, T = C.hauler, hand = this.byHand() ? 0 : 1;
    switch (h.s) {
      case "go": case "loadWait": {
        const site = s.sites[h.site];
        if (!site) { this.chooseHeap(h); break; }
        if (h.s === "go") h.waited = 0; else h.waited += h.dur;
        const pay = this.payload();
        const ready = site.heap.t >= pay - 1e-9 || (h.waited >= T.wait && site.heap.t > 0.01) || (site.off && site.heap.t > 0.01);
        if (!ready) {
          if (h.waited >= T.wait * 2) { this.chooseHeap(h); break; }
          this.wait(h, "loadWait", 0.5); break;
        }
        const t = Math.min(pay, site.heap.t), f = t / site.heap.t, v = site.heap.v * f, q = site.heap.q * f;
        site.heap.t -= t; site.heap.v -= v; site.heap.q -= q;
        if (site.heap.t < 1e-9) site.heap = empty();
        h.load = { t, v, q };
        this.wait(h, "load", T.load[hand]);
        break;
      }
      case "load": {
        h.w = this.pickWasher(this.at(h));
        this.drive(h, "haul", this.stopAt(s.washers[h.w]), true);
        break;
      }
      case "haul": case "back": case "dumpWait": {
        const w = s.washers[h.w] || s.washers[0], here = this.at(h);
        // The plant moved while we were on the way: drive to where it is now.
        if (h.s === "haul" && dist(here, this.stopAt(w)) > 0.6) { this.drive(h, "haul", this.stopAt(w), true); break; }
        if (h.s !== "haul" && dist(here, hand ? local(w, PLANT.tip) : this.stopAt(w)) > 0.6) { this.drive(h, "haul", this.stopAt(w), true); break; }
        if (h.s === "haul" && hand) { const tip = local(w, PLANT.tip); this.leg(h, "back", dist(here, tip) / 1.6, [here, tip]); break; }
        if (w.move > 0 || (w.feed.t + h.load.t > this.feedCap() + 1e-9 && w.feed.t > 0)) { this.wait(h, "dumpWait", 0.5); break; }
        this.wait(h, "dump", T.dump[hand]);
        this.emit({ type: "dump", i: h.i, w: h.w, hand: !hand });
        break;
      }
      case "dump": {
        const w = s.washers[h.w] || s.washers[0];
        w.feed.t += h.load.t; w.feed.v += h.load.v; w.feed.q += h.load.q; h.load = empty();
        this.chooseHeap(h);
        break;
      }
      default: this.chooseHeap(h);
    }
  }

  chooseHeap(h) {
    const i = this.pickHeap(h);
    if (h.site !== i) { h.site = i; this.claims = null; }
    if (i < 0) { this.wait(h, "idle", 1); return; }
    this.drive(h, "go", this.heap(i), false);
  }

  // ---- The wash plants ----------------------------------------------------------------------------------
  tickPlants(dt) {
    const s = this.s, P = s.plant, rate = this.plantRate();
    for (const w of s.washers) {
      if (w.move > 0) { w.move = Math.max(0, w.move - dt); if (!w.move) this.emit({ type: "moved" }); continue; }
      const f = w.feed;
      if (f.t <= 1e-9) continue;
      const x = Math.min(f.t, rate * dt), k = x / f.t, v = f.v * k, q = f.q * k;
      f.t -= x; f.v -= v; f.q -= q;
      if (f.t < 1e-9) { f.t = 0; f.v = 0; f.q = 0; }
      const cash = v * this.recovery();
      this.pay(cash);
      P.acc += cash;
      if (q > 0 && s.order) {
        s.order.done = Math.min(s.order.need, s.order.done + q);
        if (s.order.done >= s.order.need - 1e-6) {
          this.emit({ type: "orderDone", layer: s.order.layer, need: s.order.need });
          s.order = null; s.orderT = C.orders.pause; s.orders++;
        }
      }
    }
    P.accT += dt;
    if (P.accT >= 1.5) {
      if (P.acc > 0) this.emit({ type: "cash", amount: P.acc });
      P.acc = 0; P.accT = 0;
    }
  }

  /** Can plant wi stand at (x, z)? null if so, else why not: "fence", "office", "washer", "pit" (the ground
   *  under it isn't level), "rim" (too close to an old pit) or "dig" (in the way of a site that's digging). It
   *  stands on level ground: the grass, or the flat floor of an old pit. (level: check a bigger plant.) */
  washerProblem(wi, x, z, level = this.s.plant.rate) {
    const r = plantRect({ x, z }, level, this.s.plant.rec), b = this.fence;
    if (r.x0 < b.x0 + 1 || r.x1 > b.x1 - 1 || r.z0 < b.z0 + 1 || r.z1 > b.z1 - 1) return "fence";
    if (near(r, this.officeRect())) return "office";
    for (let k = 0; k < this.s.washers.length; k++) if (k !== wi && near(r, this.rect(k))) return "washer";
    return this.groundProblem(r);
  }

  /** Can something with footprint r stand on the ground here? null if so, else "pit" (not level), "rim" (too
   *  close to an old pit) or "dig" (in the way of a site that's digging). Level ground is the grass, or the flat
   *  floor of an old pit. */
  groundProblem(r) {
    const pad = S.gap + 0.4, floor = this.ground.levelIn(r, pad);
    if (floor < 0) return "pit";
    for (let i = 0; i < this.shapes.length; i++) {
      const h = this.shapes[i], off = this.s.sites[i].off, d = rectDist(r, h.x, h.z);
      // On the grass: clear of every hole's rim (and of a new site's stakes).
      if (floor <= 0.05) { if (d < (h.D > 0.05 ? h.reach : h.R) + pad) return off ? "rim" : "dig"; continue; }
      // On a pit's floor: an old site's floor is fine; a working site's floor isn't, nor where its next step digs.
      if (!off && (d < h.rf + pad || this.digsUnder(this.next(i).sh, r, floor))) return "dig";
    }
    // The pits of removed sites: on the grass, clear of their rims (their floors are like an old site's).
    if (floor <= 0.05) for (const h of this.pitShapes) if (rectDist(r, h.x, h.z) < h.reach + pad) return "rim";
    return null;
  }

  /** Can the office (and its yard, workshop and fuel tank) stand with the office at (x, z)? null if so, else why
   *  not: "fence", "washer", or what groundProblem says. */
  officeProblem(x, z) {
    const r = officeRect([x, z]), b = this.fence;
    if (r.x0 < b.x0 + 1 || r.x1 > b.x1 - 1 || r.z0 < b.z0 + 1 || r.z1 > b.z1 - 1) return "fence";
    for (let k = 0; k < this.s.washers.length; k++) if (near(r, this.rect(k))) return "washer";
    return this.groundProblem(r);
  }

  /** Move the office to (x, z): the whole compound goes, and free crews walk to the new yard. */
  moveOffice(x, z) {
    if (this.officeProblem(x, z)) return false;
    const from = [...this.s.office];
    this.s.office = [x, z];
    for (const k of Object.keys(LIST)) this.s[LIST[k]].forEach((u) => { if (u.site < 0 && (k === "worker" || k === "exc" || dist(this.at(u), [from[0], from[1]]) < 30)) this.sendTo(u, k, -1); });
    this.emit({ type: "office", from });
    return true;
  }

  /** Move plant wi to (x, z): it stops washing for a few seconds. */
  moveWasher(wi, x, z) {
    const w = this.s.washers[wi];
    if (!w || this.washerProblem(wi, x, z)) return false;
    const from = [w.x, w.z];
    w.x = x; w.z = z; w.move = C.plant.move;
    this.emit({ type: "move", w: wi, from });
    return true;
  }

  /** A good free spot for plant wi: close to the working sites, with room around it. (Cached for a second: the
   *  shop asks every frame.) */
  washerSpot(wi, level = this.s.plant.rate) {
    // Again every second, or every 10 seconds while there's none (the search is the slow part then).
    const base = [wi, level, this.s.sites.length, this.plots(), ...this.s.washers.map((w) => w.x + "," + w.z)].join(), t = this.s.time, c = this._spot;
    if (c && c.base === base && t >= c.t && t - c.t < (c.at ? 1 : 10)) return c.at;
    const at = this.findWasherSpot(wi, level);
    this._spot = { base, t, at };
    return at;
  }
  findWasherSpot(wi, level) {
    const work = this.shapes.filter((h, i) => !h.off && this.manned(i)), list = work.length ? work : this.shapes;
    const cx = list.length ? list.reduce((a, h) => a + h.x, 0) / list.length : S.washer[0];
    const cz = list.length ? list.reduce((a, h) => a + h.z, 0) / list.length : S.washer[1];
    let best = null, score = Infinity;
    const b = this.fence, x0 = b.x0 + 2, x1 = b.x1 - 2, z0 = b.z0 + 2, z1 = b.z1 - 2;
    // Square rings round the middle of the work, every 1.5 m close by and every 3 m from 40 m out, up to 260 m:
    // the nearest spot is found first, and the search stops once a ring can't beat it.
    const spots = [];
    for (let r = 0; r <= 260 && r < score;) {
      const step = r < 40 ? 1.5 : 3;
      spots.length = 0;
      if (r === 0) spots.push([cx, cz]);
      else for (let t = -r; t < r; t += step) spots.push([cx + t, cz - r], [cx + r, cz + t], [cx - t, cz + r], [cx - r, cz - t]);
      for (const [x, z] of spots) {
        if (x < x0 || x > x1 || z < z0 || z > z1) continue;
        const near = Math.hypot(x - cx, z - cz);
        if (near >= score || this.washerProblem(wi, x, z, level)) continue;
        // Leave the working holes room to grow: the closer the rim, the worse.
        const rect = plantRect({ x, z }, level, this.s.plant.rec);
        let room = Infinity;
        for (const h of work) room = Math.min(room, rectDist(rect, h.x, h.z) - h.reach);
        const sc = near + (room < 6 ? (6 - room) * 8 : 0);
        if (sc < score) { score = sc; best = [x, z]; }
      }
      r += step;
    }
    return best;
  }

  /** What's at a point on the ground: a plant, a site (its floor), or open ground (maybe in an old pit). */
  pick(x, z) {
    for (let i = 0; i < this.s.washers.length; i++) if (rectDist(this.rect(i), x, z) < 0.4) return { kind: "washer", i };
    const o = this.s.office;
    if (Math.hypot(x - o[0], z - o[1]) < S.officeR) return { kind: "office" };
    let best = -1, bd = Infinity;
    this.shapes.forEach((h, i) => {
      if (this.s.sites[i].drop) return;
      const d = Math.hypot(x - h.x, z - h.z) - (h.off ? 0.5 : 0);
      if (d < Math.max(h.rf + 1.5, 2) && d < bd) { bd = d; best = i; }
    });
    if (best >= 0) return { kind: "site", i: best };
    return { kind: "ground", x, z, why: this.siteProblem(x, z), depth: this.ground.depth(x, z) };
  }

  // ---- Orders -------------------------------------------------------------------------------------------
  rand() { this.s.rng = (this.s.rng * 16807) % 2147483647; return this.s.rng / 2147483647; }

  tickOrders(dt) {
    const s = this.s;
    if (s.order || s.plant.rate < 1 || this.depth < C.layers[1].from) return;
    s.orderT -= dt;
    if (s.orderT > 0) return;
    this.makeOrder();
  }

  /** A buyer wants one of the layers you've reached (not the deepest, if there's a choice), and pays enough more
   *  that keeping a site at that depth is worth it. */
  makeOrder() {
    const s = this.s, O = C.orders, reached = C.layers.filter((l) => l.from <= this.depth);
    const top = reached[reached.length - 1], choice = reached.length > 1 ? reached.slice(0, -1) : reached;
    const L = choice[Math.floor(this.rand() * choice.length) % choice.length];
    const mult = clamp(Math.round(2 * O.beat * (top.value / top.hard) / (L.value / L.hard)) / 2, O.min, O.max);
    const need = nice(Math.max(10, this.rates().dig * O.need * (0.7 + this.rand() * 0.6)));
    s.order = { layer: L.id, need, done: 0, dug: 0, mult };
    this.emit({ type: "order", layer: L.id });
  }

  /** Turn the order down: another comes after a pause. */
  skipOrder() { if (!this.s.order) return; this.s.order = null; this.s.orderT = C.orders.pause; }

  // ---- Buying ---------------------------------------------------------------------------------------------
  /** Everything for sale, as cards for the shop: id, group, level, price (null when maxed), locked (a reason to
   *  show) and what it changes. */
  offers() {
    const s = this.s, out = [], depth = this.depth;
    const card = (o) => { o.can = o.price !== null && !o.locked && s.cash >= o.price; out.push(o); };
    const ladder = (id, group, lv, list, prices, extra = {}) =>
      card({ id, group, level: lv, max: list.length - 1, price: lv + 1 < list.length ? nice(prices[lv + 1]) : null, from: list[lv], to: list[lv + 1], ...extra });
    // Digging.
    const nW = s.workers.length, Wk = C.worker;
    card({ id: "worker", group: "dig", level: nW, max: Wk.max, price: nW < Wk.max ? nice(Wk.price * ramp(nW, Wk.start, Wk.grow, Wk.soft, Wk.grow2)) : null });
    ladder("tools", "dig", s.tools, C.tools.power, C.tools.price);
    const E = C.excavator, nE = s.exc.length;
    card({ id: "excavator", group: "dig", level: nE, max: E.max, price: nE < E.max ? nice(E.price * ramp(nE, 0, E.grow, E.soft, E.grow2)) : null,
      locked: s.fleet < 1 ? "needTrucks" : depth < E.needsDepth[0] ? "needDepth" : null, depth: E.needsDepth[0], bucket: this.excTier().bucket });
    if (nE > 0) ladder("excTier", "dig", s.excTier, E.tiers.map((x) => x.bucket), E.tiers.map((x) => x.price));
    // The mining shovels and the bucket wheel, once the excavators are big.
    const B = C.big, Wh = C.wheel;
    B.models.forEach((M, m) => {
      const n = s.big.filter((u) => u.m === m).length;
      card({ id: M.id, group: "dig", level: n, max: M.max, price: n < M.max ? nice(M.price * Math.pow(M.grow, n)) : null, mi: m, bucket: M.bucket,
        locked: s.excTier < B.needsTier ? "needExcTier" : depth < M.needsDepth ? "needDepth" : null, depth: M.needsDepth, tier: E.tiers[B.needsTier].bucket });
    });
    const nWh = s.wheels.length;
    card({ id: "wheel", group: "dig", level: nWh, max: Wh.max, price: nWh < Wh.max ? nice(Wh.price * Math.pow(Wh.grow, nWh)) : null, rate: Wh.rate,
      locked: s.excTier < Wh.needsTier ? "needExcTier" : depth < Wh.needsDepth ? "needDepth" : null, depth: Wh.needsDepth, tier: E.tiers[Wh.needsTier].bucket });
    const Bl = C.blasting;
    ladder("blasting", "dig", s.blast, Bl.cut, Bl.price, { locked: !nE ? "needExcavator" : depth < Bl.needsDepth ? "needDepth" : null, depth: Bl.needsDepth });
    const wa = this.water();
    ladder("pumps", "dig", s.pumps, W.pumps, W.price, { locked: depth < W.table - 5 ? "needDepth" : null, depth: W.table, inflow: wa.inflow });
    // Hauling.
    const T = C.hauler, nH = s.haulers.length;
    card({ id: "hauler", group: "haul", level: nH, max: T.max, price: nH < T.max ? nice(T.price * ramp(nH, T.start, T.grow, T.soft, T.grow2) * (s.fleet ? 4 : 1)) : null, t: this.payload(), model: this.tier().id });
    ladder("fleet", "haul", s.fleet, T.tiers.map((x) => x.t), T.tiers.map((x) => x.price), { model: s.fleet + 1 < T.tiers.length ? T.tiers[s.fleet + 1].id : null });
    if (s.fleet > 0) ladder("road", "haul", s.road, C.road.speed, C.road.price);
    // Washing.
    const P = C.plant, next = s.plant.rate + 1;
    const cramped = next < P.rate.length && s.washers.some((w, i) => this.washerProblem(i, w.x, w.z, next));
    ladder("plantRate", "wash", s.plant.rate, P.rate, P.ratePrice, { locked: cramped ? "noRoom" : null });
    ladder("recovery", "wash", s.plant.rec, P.recovery, P.recoveryPrice);
    const nP = s.washers.length;
    card({ id: "washer", group: "wash", level: nP, max: P.extra.length, price: nP < P.extra.length ? nice(P.extra[nP]) : null,
      locked: s.plant.rate < 3 ? "needPlant" : nP < P.extra.length && !this.washerSpot(-1) ? "noSpot" : null });
    // Land: a strip along each side of the fence, priced by its area.
    const La = C.land, f = this.fence, perM2 = La.price * Math.pow(La.grow, this.plots());
    for (const side of ["n", "e", "w", "s"]) {
      const area = La.plot[side] * (side === "e" || side === "w" ? f.z1 - f.z0 : f.x1 - f.x0);
      card({ id: "land_" + side, group: "land", level: s.land[side], max: La.max[side], price: s.land[side] < La.max[side] ? nice(perM2 * area) : null, m: La.plot[side], side, sites: La.sites, area });
    }
    return out;
  }

  buy(id) {
    const o = this.offers().find((x) => x.id === id);
    if (!o || !o.can) return false;
    const s = this.s;
    if (id === "washer" && !this.washerSpot(-1)) return false;
    s.cash -= o.price;
    switch (id) {
      case "worker": {
        s.workers.push(unit(s.workers.length, yardSpot(s.workers.length, s.office)));
        const i = this.bestSite("worker");
        if (i >= 0) this.assign("worker", i);
        break;
      }
      case "tools": s.tools++; break;
      case "excavator": {
        s.exc.push(unit(s.exc.length, yardSpot(s.exc.length, s.office, "exc")));
        const i = this.bestSite("exc");
        if (i >= 0) this.assign("exc", i);
        break;
      }
      case "backhoe": case "shovel": case "eshovel": {
        s.big.push(unit(s.big.length, yardSpot(s.big.length, s.office, "big"), o.mi));
        const i = this.bestSite("big", o.mi);
        if (i >= 0) this.assign("big", i, o.mi);
        break;
      }
      case "wheel": {
        s.wheels.push(unit(s.wheels.length, yardSpot(s.wheels.length, s.office, "wheel")));
        const i = this.bestSite("wheel");
        if (i >= 0) this.assign("wheel", i);
        break;
      }
      case "excTier": s.excTier++; break;
      case "blasting": s.blast++; break;
      case "pumps": s.pumps++; break;
      case "hauler": s.haulers.push(hauler(s.haulers.length, local(s.washers[0], PLANT.byHand))); break;
      case "fleet": s.fleet++; break;
      case "road": s.road++; break;
      case "plantRate": s.plant.rate++; break;
      case "recovery": s.plant.rec++; break;
      case "washer": {
        const at = this.washerSpot(-1);
        s.washers.push({ x: at[0], z: at[1], feed: empty(), move: C.plant.move });
        this.emit({ type: "move", w: s.washers.length - 1, from: null });
        break;
      }
      default:
        if (id.startsWith("land_")) { s.land[o.side]++; this.emit({ type: "land", side: o.side }); }
    }
    this.emit({ type: "buy", id });
    return true;
  }

  // ---- For testing (and dev mode) -------------------------------------------------------------------------
  /** Dig site i to m metres at once (as if its crew had), without the tonnes. */
  digTo(i, m) {
    const site = this.s.sites[i];
    if (!site || m <= site.d) return;
    site.d = m; site.rf = Math.max(site.rf, floorFor(m));
    this.refresh();
    const sh = this.shapes[i];
    if (this.ground.stamp(sh)) { this.dirty(boxOf(sh)); this.sweepAt(sh); }
    this.cache[i] = null; this.cacheW[i] = null;
  }

  // ---- Rates (shown, so nothing is hidden) ----------------------------------------------------------------
  /** Tonnes an hour each step can do right now (dig, haul, wash), which one holds the others up, and $/s. */
  rates() {
    const s = this.s, dry = this.water().dry, circles = this.round();
    let dig = 0, value = 0, far = 0, n = 0;
    s.sites.forEach((site, i) => {
      const c = this.crew(i);
      if (site.off || !this.manned(i)) return;
      // Everyone on the site, arrived or not.
      const blocked = !!this.blocker(i);
      let r = blocked ? 0 : c.workers * this.workerRate(i) + c.excavators * this.excRate(i);
      if (!blocked) for (const u of s.big) if (u.site === i) r += this.bigRate(i, u.m);
      if (c.wheel && (this.next(i).mode === "widen" ? !blocked : !this.wideBlocker(i))) r += c.wheel * this.wheelRate(i);
      r *= this.wet(i, dry);
      dig += r; value += r * this.tonneValue(i);
      const heap = this.heap(i), w = this.nearestWasher(heap);
      far += path(route(heap, this.stopAt(w), circles, this.fence)).len; n++;
    });
    const d = n ? far / n : 12, hand = this.byHand() ? 0 : 1, v = this.haulSpeed();
    const trip = d / v + d / (v * C.hauler.loaded) + C.hauler.load[hand] + C.hauler.dump[hand] + (hand ? 3 : 0);
    const haul = s.haulers.length * this.payload() / trip;
    const wash = s.washers.filter((w) => !w.move).length * this.plantRate();
    const flow = Math.min(dig, haul, wash);
    const slow = dig <= 0 ? "dig" : flow === dig ? "dig" : flow === haul ? "haul" : "wash";
    return { dig: dig * 3600, haul: haul * 3600, wash: wash * 3600, slow, cash: dig > 0 ? flow * value / dig : 0 };
  }
}
