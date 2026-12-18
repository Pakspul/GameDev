// Idle Miner: the rules, without a browser (docs/IDLE-MINER.md). One site: a pit that deepens and widens as it is
// dug, miners, excavators, trucks on the haul road, and a wash plant that turns dirt into money. You walk around
// too, and dig and carry like a miner.
//
// Three steps in a row, each with a buffer between them: diggers fill the muck pile on the pit floor (or carry
// their bags to the plant themselves, before there's a truck), trucks carry the muck pile to the plant's
// stockpile, and the plant washes the stockpile at its rate and pays for what it recovers. The slowest step sets
// the pace, and the HUD shows all three.
//
// Everything that moves does so in legs with a duration (walk a path, dig a load, tip), so the simulation gives
// the same result whatever the time step: 1/60 s on screen, 1 s for time away. The renderer reads positions from
// the same legs, and the events the simulation leaves in `events`.
import { CONFIG } from "./config.js";
import {
  pitShape, height, onFloor, minerSpot, excavatorSpot, muckAt, tipSpot, walkPath, truckPaths, along, path, dist,
} from "./site.js";

const C = CONFIG, S = C.site;
export const SAVE_VERSION = 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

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

/** Real depth (m) after so many tonnes dug, and back. */
export const depthOf = (t) => Math.pow(Math.max(0, t) / C.depth.per, C.depth.pow);
export const tonnesAt = (m) => C.depth.per * Math.pow(m, 1 / C.depth.pow);

const empty = () => ({ t: 0, v: 0 });

// ---- A new game ---------------------------------------------------------------------------------------------
export function newState() {
  return {
    v: SAVE_VERSION, cash: 0, earned: 0, time: 0, dug: 0,
    player: { x: S.spawn[0], z: S.spawn[1], bag: { n: 0, v: 0 }, dig: 0, still: 0, tool: 0, bagLv: 0, boots: 0, face: Math.PI },
    workers: [], tools: 0,
    trucks: [], fleet: 0, road: 0, loadBusy: -1, tipBusy: -1,
    exc: [], excTier: 0, blast: 0, blastT: 0,
    plant: { rate: 0, rec: 0, acc: 0, accT: 0 },
    muck: empty(), feed: empty(),
  };
}

// ---- The simulation -----------------------------------------------------------------------------------------
export class Sim {
  constructor(state = newState()) {
    this.s = state;
    this.events = [];
    this.shape = pitShape(depthOf(state.dug));
  }

  static load(json) {
    const s = newState();
    if (!json || json.v !== SAVE_VERSION) return new Sim(s);
    Object.assign(s, json);
    s.player = Object.assign(newState().player, json.player || {});
    s.plant = Object.assign(newState().plant, json.plant || {});
    return new Sim(s);
  }

  toJSON() { return this.s; }
  emit(e) { if (this.events.length < 400) this.events.push(e); }

  // ---- Numbers the screen shows -------------------------------------------------------------------------
  get depth() { return depthOf(this.s.dug); }
  layer() { return layerAt(this.depth); }
  /** How hard the rock is where they dig now, after blasting. */
  hard() { const h = this.layer().hard; return 1 + (h - 1) * (1 - C.blasting.cut[this.s.blast]); }
  playerBag() { return C.player.upgrades.bag.size[this.s.player.bagLv]; }
  playerPower() { return C.player.upgrades.tool.power[this.s.player.tool]; }
  playerSpeed() { return C.player.walk * C.player.upgrades.boots.speed[this.s.player.boots]; }
  workerDigTime() { return C.worker.dig * this.hard() / C.tools.power[this.s.tools]; }
  tier() { return C.truck.tiers[this.s.fleet]; }
  payload() { return this.tier().t; }
  truckSpeed() { return this.tier().speed * C.road.speed[this.s.road]; }
  excTier() { return C.excavator.tiers[this.s.excTier]; }
  excCycle() { return C.excavator.cycle * this.hard(); }
  plantRate() { return C.plant.rate[this.s.plant.rate] / 3600; }
  recovery() { return C.plant.recovery[this.s.plant.rec]; }
  muckCap() { return this.s.trucks.length ? Math.max(1, C.muck * this.payload()) : 0; }
  feedCap() { return Math.max(C.plant.feed * this.plantRate(), this.s.trucks.length ? 4 * this.payload() : 0); }
  /** What a tonne dug now is worth once washed. */
  tonneValue() { return this.layer().value * this.recovery(); }

  /** Dig t tonnes out of the pit: it goes deeper, and the dirt is worth what its layer is worth. */
  dig(t) {
    const before = this.layer();
    const v = t * before.value;
    this.s.dug += t;
    this.shape = pitShape(depthOf(this.s.dug));
    const after = this.layer();
    if (after !== before) this.emit({ type: "layer", layer: after.id });
    return v;
  }

  pay(amount) {
    if (amount <= 0) return;
    this.s.cash += amount;
    this.s.earned += amount;
  }

  /** Move the clock on by dt seconds. */
  tick(dt) {
    const s = this.s;
    s.time += dt;
    for (const w of s.workers) this.run(w, dt, (a) => this.nextWorker(a));
    for (const e of s.exc) this.tickExcavator(e, dt);
    for (const t of s.trucks) this.run(t, dt, (a) => this.nextTruck(a));
    this.tickPlant(dt);
    if (s.blast) {
      s.blastT += dt;
      if (s.blastT >= C.blasting.every) { s.blastT -= C.blasting.every; this.emit({ type: "blast" }); }
    }
    this.tickPlayer(dt);
  }

  /** Time away: run the site in steps of a second (the player stands where they were). */
  advance(seconds) {
    const t = Math.min(seconds, C.away.cap), cash = this.s.cash, depth = this.depth;
    for (let left = t; left > 0; left -= C.away.step) this.tick(Math.min(C.away.step, left));
    this.events.length = 0;
    return { seconds: t, cash: this.s.cash - cash, depth: this.depth - depth };
  }

  // ---- Legs -----------------------------------------------------------------------------------------------
  /** Start a leg: state s, lasting dur, along a path (a list of points) or standing at one point. */
  leg(a, s, dur, pts) {
    a.s = s; a.t = 0; a.dur = Math.max(1e-3, dur);
    a.pts = pts; a.len = path(pts).len;
  }
  wait(a, s, dur) { this.leg(a, s, dur, [this.at(a)]); }
  /** Where an agent is now. */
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

  // ---- Miners ---------------------------------------------------------------------------------------------
  // Hired at the office, they walk down the ramp to their spot, dig until the bag is full, then carry it up to the
  // plant and come back; once there's a truck, they only carry it to the muck pile in the middle of the floor.
  hireWorker() {
    const s = this.s, i = s.workers.length;
    const w = { i, s: "", t: 0, dur: 0, pts: [S.office], len: 0, bag: empty() };
    s.workers.push(w);
    this.toSpot(w, S.office, false);
  }

  toSpot(w, from, inPit) {
    const sp = minerSpot(this.shape, w.i);
    const p = walkPath(this.shape, from, [sp[0], sp[1]], inPit, true);
    this.leg(w, "toSpot", p.len / C.worker.walk, p.pts);
  }

  nextWorker(w) {
    const s = this.s, W = C.worker, here = this.end(w);
    switch (w.s) {
      case "toSpot": this.leg(w, "dig", this.workerDigTime(), [here]); break;
      case "dig": {
        w.bag.v += this.dig(C.load); w.bag.t += C.load;
        if (Math.round(w.bag.t / C.load) % 2 === 1) this.emit({ type: "dig", x: here[0], z: here[1], who: "worker", i: w.i });
        if (w.bag.t < W.bag * C.load - 1e-9) { this.leg(w, "dig", this.workerDigTime(), [here]); break; }
        if (s.trucks.length) {
          const p = path([here, tipSpot(this.shape, here)]);
          this.leg(w, "toMuck", p.len / W.walk, p.pts);
        } else {
          const p = walkPath(this.shape, here, S.tipByHand, true, false);
          this.leg(w, "toPlant", p.len / W.walk, p.pts);
        }
        break;
      }
      case "toMuck": case "waitMuck":
        if (s.muck.t + w.bag.t > this.muckCap() + 1e-9) { this.wait(w, "waitMuck", 1); break; }
        s.muck.t += w.bag.t; s.muck.v += w.bag.v; w.bag = empty();
        this.emit({ type: "tip", where: "muck" });
        this.toSpot(w, here, true);
        break;
      case "toPlant": case "waitPlant":
        if (s.feed.t + w.bag.t > this.feedCap() + 1e-9) { this.wait(w, "waitPlant", 1); break; }
        s.feed.t += w.bag.t; s.feed.v += w.bag.v; w.bag = empty();
        this.emit({ type: "tip", where: "plant" });
        this.toSpot(w, here, false);
        break;
      default: this.toSpot(w, here, false);
    }
  }

  // ---- Excavators -----------------------------------------------------------------------------------------
  tickExcavator(e, dt) {
    const c = this.excCycle();
    e.t = Math.min(e.t + dt, c * 2);
    while (e.t >= c) {
      const b = this.excTier().bucket;
      if (this.s.muck.t + b > this.muckCap() + 1e-9) { e.t = c; e.wait = true; return; }   // nowhere to put it
      e.wait = false;
      e.t -= c;
      this.s.muck.v += this.dig(b); this.s.muck.t += b;
      this.emit({ type: "bucket", i: e.i });
    }
  }

  // ---- Trucks ---------------------------------------------------------------------------------------------
  // down the ramp to the loading spot → (wait for the spot, and for a load) → load → up and along the haul road to
  // the turn at the pad → (wait for the tip) → back up to the tip → (wait for room) → dump → out to the road → …
  truckDur(p, rampLen, loaded) {
    const v = this.truckSpeed() * (loaded ? C.truck.loaded : 1), ramp = Math.min(rampLen, p.len);
    return (p.len - ramp) / v + ramp / (v * C.truck.ramp);
  }

  buyTruck() {
    const s = this.s, i = s.trucks.length;
    const tr = { i, s: "", t: 0, dur: 0, pts: [S.roadJoin], len: 0, load: empty(), waited: 0 };
    s.trucks.push(tr);
    const P = truckPaths(this.shape);
    // New trucks come in from the pad, a few seconds apart.
    this.leg(tr, "down", this.truckDur(P.down, P.rampLen, false) + i * 1.5, P.down.pts);
  }

  nextTruck(tr) {
    const s = this.s, T = C.truck;
    switch (tr.s) {
      case "down": case "queueLoad":
        if (s.loadBusy >= 0 && s.loadBusy !== tr.i) { this.wait(tr, "queueLoad", 0.5); break; }
        s.loadBusy = tr.i; tr.waited = 0;
        // fall through
      case "loadWait": {
        const pay = this.payload();
        if (tr.s === "loadWait") tr.waited += tr.dur;
        const ready = s.muck.t >= pay - 1e-9 || (tr.waited >= T.wait && s.muck.t > 0.01);
        if (!ready) { this.wait(tr, "loadWait", 0.5); break; }
        const t = Math.min(pay, s.muck.t), v = s.muck.v * t / s.muck.t;
        s.muck.t -= t; s.muck.v -= v;
        if (s.muck.t < 1e-9) s.muck = empty();
        tr.load = { t, v };
        this.wait(tr, "load", T.load);
        break;
      }
      case "load": {
        s.loadBusy = -1;
        const P = truckPaths(this.shape);
        this.leg(tr, "up", this.truckDur(P.up, P.rampLen, true), P.up.pts);
        break;
      }
      case "up": case "queueTip":
        if (s.tipBusy >= 0 && s.tipBusy !== tr.i) { this.wait(tr, "queueTip", 0.5); break; }
        s.tipBusy = tr.i;
        { const P = truckPaths(this.shape); this.leg(tr, "back", P.back.len / (T.tiers[0].speed * 0.5) , P.back.pts); }
        break;
      case "back": case "waitRoom":
        if (s.feed.t + tr.load.t > this.feedCap() + 1e-9 && s.feed.t > 0) { this.wait(tr, "waitRoom", 0.5); break; }
        this.wait(tr, "dump", T.dump);
        this.emit({ type: "dump", i: tr.i });
        break;
      case "dump": {
        s.feed.t += tr.load.t; s.feed.v += tr.load.v; tr.load = empty();
        s.tipBusy = -1;
        const P = truckPaths(this.shape);
        this.leg(tr, "out", this.truckDur(P.out, 0, false), P.out.pts);
        break;
      }
      default: {   // "out", or anything unknown
        const P = truckPaths(this.shape);
        this.leg(tr, "down", this.truckDur(P.down, P.rampLen, false), P.down.pts);
      }
    }
  }

  // ---- The plant ------------------------------------------------------------------------------------------
  tickPlant(dt) {
    const s = this.s, f = s.feed, P = s.plant;
    if (f.t > 1e-9) {
      const x = Math.min(f.t, this.plantRate() * dt), v = f.v * x / f.t;
      f.t -= x; f.v -= v;
      if (f.t < 1e-9) { f.t = 0; f.v = 0; }
      const cash = v * this.recovery();
      this.pay(cash);
      P.acc += cash;
    }
    P.accT += dt;
    if (P.accT >= 1.5) {
      if (P.acc > 0) this.emit({ type: "cash", amount: P.acc });
      P.acc = 0; P.accT = 0;
    }
  }

  // ---- You ------------------------------------------------------------------------------------------------
  ground(x, z) { return height(this.shape, x, z); }
  inPit(x = this.s.player.x, z = this.s.player.z) { return this.ground(x, z) < -0.3 || (this.shape.D < 0.3 && onFloor(this.shape, x, z)); }

  /** Steer the player: (vx, vz) is the stick, -1..1 in world directions. You can step down anywhere, but only
   *  walk up gentle slopes (the ramp), and not off the site. */
  steer(vx, vz, dt) {
    const pl = this.s.player, len = Math.hypot(vx, vz);
    if (len < 0.1) { pl.still += dt; return; }
    pl.still = 0;
    const sp = this.playerSpeed() * Math.min(1, len);
    pl.face = Math.atan2(vx, vz);
    const dx = vx / len * sp * dt, dz = vz / len * sp * dt;
    const tryMove = (x, z) => {
      const b = S.bounds;
      if (x < b.x0 + 0.5 || x > b.x1 - 0.5 || z < b.z0 + 0.5 || z > b.z1 - 0.5) return false;
      const d = Math.hypot(x - pl.x, z - pl.z);
      const up = this.ground(x, z) - this.ground(pl.x, pl.z);
      if (d > 0 && up / d > C.player.maxSlope) return false;
      pl.x = x; pl.z = z;
      return true;
    };
    if (!tryMove(pl.x + dx, pl.z + dz)) { if (!tryMove(pl.x + dx, pl.z)) tryMove(pl.x, pl.z + dz); }
    this.zones();
  }

  /** The spots you use by walking onto them: the plant's hopper and (with trucks) the muck pile. */
  zones() {
    const s = this.s, pl = s.player;
    if (pl.bag.n <= 0) return;
    const t = pl.bag.n * C.load;
    if (dist([pl.x, pl.z], S.tipByHand) < S.zone) {
      if (s.feed.t + t > this.feedCap() + 1e-9 && s.feed.t > 0) return;
      s.feed.t += t; s.feed.v += pl.bag.v; pl.bag = { n: 0, v: 0 };
      this.emit({ type: "tip", where: "plant", who: "player" });
    } else if (s.trucks.length && dist([pl.x, pl.z], muckAt()) < 1.6 && this.inPit()) {
      if (s.muck.t + t > this.muckCap() + 1e-9) return;
      s.muck.t += t; s.muck.v += pl.bag.v; pl.bag = { n: 0, v: 0 };
      this.emit({ type: "tip", where: "muck", who: "player" });
    }
  }

  /** Can you dig where you stand? On the pit's floor (or the staked-out patch, before there's a pit). */
  canDig() {
    const pl = this.s.player, sh = this.shape;
    return onFloor(sh, pl.x, pl.z) && this.ground(pl.x, pl.z) < -sh.D + 0.3;
  }

  tickPlayer(dt) {
    const pl = this.s.player;
    if (pl.still < 0.15 || !this.canDig()) { pl.dig = 0; return; }
    const cap = this.playerBag();
    if (pl.bag.n >= cap) return;
    const per = C.player.dig * this.hard() / this.playerPower();
    pl.dig += dt;
    while (pl.dig >= per && pl.bag.n < cap) {
      pl.dig -= per;
      pl.bag.v += this.dig(C.load); pl.bag.n++;
      this.emit({ type: "dig", who: "player" });
      if (pl.bag.n >= cap) { pl.dig = 0; this.emit({ type: "full" }); }
    }
  }

  // ---- Buying ---------------------------------------------------------------------------------------------
  /** Everything for sale, as cards for the shop: id, group, level, price (null when maxed), locked (a reason to
   *  show) and what it changes. */
  offers() {
    const s = this.s, pl = s.player, out = [], depth = this.depth;
    const U = C.player.upgrades;
    const card = (o) => { o.can = o.price !== null && !o.locked && s.cash >= o.price; out.push(o); };
    const ladder = (id, group, lv, list, prices, extra = {}) =>
      card({ id, group, level: lv, max: list.length - 1, price: lv + 1 < list.length ? nice(prices[lv + 1]) : null, from: list[lv], to: list[lv + 1], ...extra });
    // Digging.
    const nW = s.workers.length, W = C.worker;
    card({ id: "worker", group: "dig", level: nW, max: W.max, price: nW < W.max ? nice(W.price * Math.pow(W.grow, nW)) : null });
    ladder("tools", "dig", s.tools, C.tools.power, C.tools.price, { locked: nW === 0 ? "needWorker" : null });
    const E = C.excavator, nE = s.exc.length;
    const need = E.needsDepth[Math.min(nE, E.max - 1)];
    card({ id: "excavator", group: "dig", level: nE, max: E.max, price: nE < E.max ? nice(E.price * Math.pow(E.grow, nE)) : null,
      locked: !s.trucks.length ? "needTruck" : depth < need ? "needDepth" : null, depth: need, bucket: this.excTier().bucket });
    if (nE > 0) ladder("excTier", "dig", s.excTier, E.tiers.map((x) => x.bucket), E.tiers.map((x) => x.price));
    const Bl = C.blasting;
    ladder("blasting", "dig", s.blast, Bl.cut, Bl.price, { locked: !nE ? "needExcavator" : depth < Bl.needsDepth ? "needDepth" : null, depth: Bl.needsDepth });
    // Hauling.
    const T = C.truck, nT = s.trucks.length;
    card({ id: "truck", group: "haul", level: nT, max: T.max, price: nT < T.max ? nice(T.price * Math.pow(T.grow, nT)) : null,
      locked: nW < 2 && nT === 0 ? "needWorkers" : depth < T.needsDepth ? "needDepth" : null, depth: T.needsDepth, t: this.payload() });
    if (nT > 0) ladder("fleet", "haul", s.fleet, T.tiers.map((x) => x.t), T.tiers.map((x) => x.price), { model: s.fleet + 1 < T.tiers.length ? T.tiers[s.fleet + 1].id : null });
    if (nT > 0) ladder("road", "haul", s.road, C.road.speed, C.road.price);
    // Washing.
    ladder("plantRate", "wash", s.plant.rate, C.plant.rate, C.plant.ratePrice);
    ladder("recovery", "wash", s.plant.rec, C.plant.recovery, C.plant.recoveryPrice);
    // You.
    ladder("pTool", "you", pl.tool, U.tool.power, U.tool.price);
    ladder("pBag", "you", pl.bagLv, U.bag.size, U.bag.price);
    ladder("pBoots", "you", pl.boots, U.boots.speed, U.boots.price);
    return out;
  }

  buy(id) {
    const o = this.offers().find((x) => x.id === id);
    if (!o || !o.can) return false;
    const s = this.s, pl = s.player;
    s.cash -= o.price;
    switch (id) {
      case "worker": this.hireWorker(); break;
      case "tools": s.tools++; break;
      case "excavator": s.exc.push({ i: s.exc.length, t: 0, wait: false }); break;
      case "excTier": s.excTier++; break;
      case "blasting": s.blast++; break;
      case "truck": this.buyTruck(); break;
      case "fleet": s.fleet++; break;
      case "road": s.road++; break;
      case "plantRate": s.plant.rate++; break;
      case "recovery": s.plant.rec++; break;
      case "pTool": pl.tool++; break;
      case "pBag": pl.bagLv++; break;
      case "pBoots": pl.boots++; break;
    }
    this.emit({ type: "buy", id });
    return true;
  }

  // ---- Rates (shown, so nothing is hidden) ----------------------------------------------------------------
  /** Tonnes an hour each step can do right now (dig, haul, wash), which one holds the others up, and $/s. */
  rates() {
    const s = this.s, W = C.worker, sh = this.shape, trucks = s.trucks.length > 0;
    let dig = 0, byHand = 0;
    const bagT = W.bag * C.load;
    for (let i = 0; i < s.workers.length; i++) {
      const sp = minerSpot(sh, i), here = [sp[0], sp[1]];
      const walk = trucks ? 2 * dist(here, tipSpot(sh, here)) : 2 * walkPath(sh, here, S.tipByHand, true, false).len;
      const r = bagT / (W.bag * this.workerDigTime() + walk / W.walk);
      dig += r; if (!trucks) byHand += r;
    }
    dig += s.exc.length * this.excTier().bucket / this.excCycle();
    let haul = byHand;
    if (trucks) {
      const P = truckPaths(sh);
      const trip = this.truckDur(P.down, P.rampLen, false) + this.truckDur(P.up, P.rampLen, true) + P.back.len / (C.truck.tiers[0].speed * 0.5)
        + this.truckDur(P.out, 0, false) + C.truck.load + C.truck.dump;
      haul = Math.min(s.trucks.length * this.payload() / trip, this.payload() / (C.truck.load + 0.5));
    }
    const wash = this.plantRate();
    const flow = Math.min(dig, haul, wash);
    const slow = flow <= 0 ? "dig" : flow === dig ? "dig" : flow === haul ? "haul" : "wash";
    return { dig: dig * 3600, haul: haul * 3600, wash: wash * 3600, slow, cash: flow * this.tonneValue() };
  }
}
