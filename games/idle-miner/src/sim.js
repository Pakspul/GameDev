// Idle Miner: the rules, without a browser (docs/IDLE-MINER.md). The site is a set of plots; each has a pit
// that goes deeper with every load dug out of it, workers who walk, climb, dig and carry, and later a lift,
// excavators and dynamite. You walk around too, and dig and carry like a worker.
//
// Everything that moves does so in legs with a duration (walk from here to there, climb, dig a load), so the
// simulation gives the same result whatever the time step: 1/60 s on the screen, 1 s for time away.
// The renderer reads positions from the same legs, and the events the simulation leaves in `events`.
import { CONFIG } from "./config.js";

const C = CONFIG, P = C.plot;
export const SAVE_VERSION = 1;

// ---- Small helpers ------------------------------------------------------------------------------------------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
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

/** Where plot k's centre is in the world (x, z). */
export const plotOrigin = (k) => [0, -k * P.size];

/** How deep the pit looks on screen (metres): deep enough to read, never so deep that it swallows the plot. */
export const shownDepth = (depth) => clamp(1.3 + Math.sqrt(depth) * 0.42, 1.3, 4.6);

// ---- A new game ---------------------------------------------------------------------------------------------
function newPlot(k) {
  return { k, owned: k === 0, depth: 0, dug: 0, earned: 0, tools: 0, workers: [], lift: null, heap: { n: 0, value: 0 }, exc: [], excLevel: 0, dyn: null, hired: 0 };
}

export function newState() {
  const o = plotOrigin(0);
  return {
    v: SAVE_VERSION, cash: 0, earned: 0, time: 0,
    player: { x: o[0] + P.spawn[0], z: o[1] + P.spawn[1], where: "top", leg: null, bag: { n: 0, value: 0 }, dig: 0, still: 0, armed: true, tool: 0, bagLv: 0, boots: 0, face: Math.PI },
    plots: C.plots.map((_, k) => newPlot(k)),
  };
}

// ---- The simulation -----------------------------------------------------------------------------------------
export class Sim {
  constructor(state = newState()) {
    this.s = state;
    this.events = [];
  }

  static load(json) {
    const s = newState();
    if (!json || json.v !== SAVE_VERSION) return new Sim(s);
    Object.assign(s, json);
    s.player = Object.assign(newState().player, json.player || {});
    s.plots = C.plots.map((_, k) => Object.assign(newPlot(k), (json.plots || [])[k] || {}));
    return new Sim(s);
  }

  toJSON() { return this.s; }

  emit(e) { if (this.events.length < 400) this.events.push(e); }

  // ---- Numbers the screen shows -------------------------------------------------------------------------
  plot(k) { return this.s.plots[k]; }
  value(k) { return C.plots[k].value; }
  loadValue(k, depth) { return layerAt(depth).value * this.value(k); }
  playerBag() { return C.player.upgrades.bag.size[this.s.player.bagLv]; }
  playerPower() { return C.player.upgrades.tool.power[this.s.player.tool]; }
  playerSpeed() { return C.player.walk * C.player.upgrades.boots.speed[this.s.player.boots]; }
  liftSpeed(p) { return C.lift.speed[p.lift.level]; }
  liftLoad(p) { return C.lift.load[p.lift.level]; }
  hard(p) { return layerAt(p.depth).hard; }
  workerDigTime(p) { return C.worker.dig * this.hard(p) / C.tools.power[p.tools]; }
  heapCap(p) { return p.lift ? C.lift.heap * this.liftLoad(p) : 0; }
  heapFull(p) { return p.heap.n >= this.heapCap(p); }
  climbTime(depth, speed) { return Math.max(C.player.minClimb, depth / speed); }
  rideTime(p) { return Math.max(1, p.depth / this.liftSpeed(p)); }

  /** Dig n loads out of plot p: the pit goes deeper and the loads are worth what their layer is worth. */
  dig(p, n) {
    let value = 0;
    for (let i = 0; i < n; i++) {
      const before = layerAt(p.depth);
      value += before.value * this.value(p.k);
      p.dug++;
      p.depth = p.dug / P.loadsPerMeter;
      const after = layerAt(p.depth);
      if (after !== before) this.emit({ type: "layer", plot: p.k, layer: after.id });
    }
    return value;
  }

  pay(k, amount, at) {
    if (amount <= 0) return;
    this.s.cash += amount;
    this.s.earned += amount;
    this.s.plots[k].earned += amount;
    this.emit({ type: "cash", plot: k, amount, at });
  }

  /** Move the clock on by dt seconds. */
  tick(dt) {
    this.s.time += dt;
    for (const p of this.s.plots) if (p.owned) this.tickPlot(p, dt);
    this.tickPlayer(dt);
  }

  /** Time away: run the site in steps of a second (the player stands where they were). */
  advance(seconds) {
    const t = Math.min(seconds, C.away.cap), cash = this.s.cash;
    const depth = this.s.plots.map((p) => p.depth);
    for (let left = t; left > 0; left -= C.away.step) this.tick(Math.min(C.away.step, left));
    this.events.length = 0;
    return { seconds: t, cash: this.s.cash - cash, depth: this.s.plots.map((p, k) => p.depth - depth[k]) };
  }

  // ---- Workers ------------------------------------------------------------------------------------------
  // A worker's legs: hired at the office, walk to the ladder, climb down, walk to their spot, dig until the bag
  // is full, then either (no lift) walk to the ladder, climb up, walk to the bin, tip, and back again, or
  // (lift) walk to the lift's foot, tip onto the heap, and back to their spot.
  spotOf(i) {
    const cols = 4, c = i % cols, r = Math.floor(i / cols);
    const f = P.floor;
    return [f.x0 + 0.9 + c * ((f.x1 - f.x0 - 1.8) / (cols - 1)), f.z1 - 0.7 - r * 1.3];
  }

  /** Where worker i tips onto the lift's heap (or waits for room on it): side by side, not on one spot. */
  tipOf(i) { return [P.liftFoot[0] - 1.5 + (i % 4) * 0.5, P.liftFoot[1] + 0.9 + Math.floor(i / 4) * 0.5]; }

  leg(a, s, dur, to, from = [a.x, a.z]) {
    a.s = s; a.t = 0; a.dur = Math.max(1e-3, dur);
    a.fx = from[0]; a.fz = from[1]; a.tx = to[0]; a.tz = to[1];
  }

  walk(a, s, to, speed) { this.leg(a, s, dist([a.x, a.z], to) / speed, to); }

  hireWorker(p) {
    const i = p.workers.length;
    const w = { i, x: P.office[0], z: P.office[1], bag: { n: 0, value: 0 }, s: "", t: 0, dur: 0, fx: 0, fz: 0, tx: 0, tz: 0 };
    this.walk(w, "toLadder", P.ladderTop, C.worker.walk);
    p.workers.push(w);
    p.hired++;
  }

  tickPlot(p, dt) {
    for (const w of p.workers) this.tickWorker(p, w, dt);
    if (p.lift) this.tickLift(p, dt);
    for (const e of p.exc) this.tickExcavator(p, e, dt);
    if (p.dyn) this.tickDynamite(p, dt);
  }

  tickWorker(p, w, dt) {
    while (dt > 0) {
      const rest = w.dur - w.t;
      if (dt < rest) { w.t += dt; break; }
      dt -= rest; w.t = w.dur;
      w.x = w.tx; w.z = w.tz;
      this.nextLeg(p, w);
    }
  }

  nextLeg(p, w) {
    const W = C.worker;
    switch (w.s) {
      case "toLadder": this.leg(w, "down", this.climbTime(p.depth, W.climb), P.ladderFoot); break;
      case "down": this.walk(w, "toSpot", this.spotOf(w.i), W.walk); break;
      case "toSpot": this.leg(w, "dig", this.workerDigTime(p), this.spotOf(w.i)); break;
      case "dig":
        w.bag.value += this.dig(p, 1); w.bag.n++;
        if (w.bag.n % 2 === 1) this.emit({ type: "dig", plot: p.k, x: w.x, z: w.z, who: "worker" });
        if (w.bag.n < W.bag) this.leg(w, "dig", this.workerDigTime(p), [w.x, w.z]);
        else if (p.lift) this.walk(w, "toLift", this.tipOf(w.i), W.walk);
        else this.walk(w, "toFoot", P.ladderFoot, W.walk);
        break;
      case "toLift":
        if (this.heapFull(p)) { this.leg(w, "toLift", 1, this.tipOf(w.i)); break; }   // wait for the lift
        p.heap.n += w.bag.n; p.heap.value += w.bag.value; w.bag = { n: 0, value: 0 };
        this.walk(w, "toSpot", this.spotOf(w.i), W.walk);
        break;
      case "toFoot":
        if (p.lift) { this.walk(w, "toLift", this.tipOf(w.i), W.walk); break; }   // the lift was built meanwhile
        this.leg(w, "up", this.climbTime(p.depth, W.climb), P.ladderTop);
        break;
      case "up": this.walk(w, "toBin", P.binFront, W.walk); break;
      case "toBin":
        this.pay(p.k, w.bag.value, "bin"); w.bag = { n: 0, value: 0 };
        this.walk(w, "toLadder", P.ladderTop, W.walk);
        break;
      default: this.walk(w, "toLadder", P.ladderTop, W.walk);
    }
  }

  // ---- The lift -----------------------------------------------------------------------------------------
  // Waits at the bottom until there's ore on the heap, takes up to a full load, rides up, tips into the bin
  // (paid on the spot), and rides down again.
  tickLift(p, dt) {
    const L = p.lift;
    while (dt > 0) {
      if (L.s === "wait") {
        if (p.heap.n <= 0) return;
        const n = Math.min(p.heap.n, this.liftLoad(p)), v = p.heap.value * n / p.heap.n;
        p.heap.n -= n; p.heap.value -= v;
        if (p.heap.n <= 0) p.heap = { n: 0, value: 0 };
        L.load = { n, value: v };
        L.s = "load"; L.t = 0; L.dur = C.lift.stop;
      }
      const rest = L.dur - L.t;
      if (dt < rest) { L.t += dt; return; }
      dt -= rest; L.t = 0;
      if (L.s === "load") { L.s = "up"; L.dur = this.rideTime(p); }
      else if (L.s === "up") { L.s = "tip"; L.dur = C.lift.stop; this.pay(p.k, L.load.value, "lift"); L.load = { n: 0, value: 0 }; }
      else if (L.s === "tip") { L.s = "down"; L.dur = this.rideTime(p); }
      else { L.s = "wait"; L.dur = 0; }
    }
  }

  /** How high the lift's cage is: 0 at the bottom, 1 at the top. */
  liftPos(p) {
    const L = p.lift;
    if (!L) return 0;
    const f = L.dur > 0 ? L.t / L.dur : 0;
    return L.s === "up" ? f : L.s === "tip" ? 1 : L.s === "down" ? 1 - f : 0;
  }

  // ---- Machines -----------------------------------------------------------------------------------------
  excCycle(p) { return C.excavator.cycle * this.hard(p) / C.excavator.power[p.excLevel]; }

  tickExcavator(p, e, dt) {
    const c = this.excCycle(p);
    e.t = Math.min(e.t + dt, c * 2);
    while (e.t >= c) {
      if (this.heapFull(p)) { e.t = c; e.wait = true; return; }   // the heap is full: hold the bucket
      e.wait = false;
      e.t -= c;
      const n = C.excavator.loads;
      p.heap.value += this.dig(p, n); p.heap.n += n;
      this.emit({ type: "bucket", plot: p.k, i: e.i });
    }
  }

  tickDynamite(p, dt) {
    const D = p.dyn, every = C.dynamite.every[D.level];
    D.t = Math.min(D.t + dt, every * 2);
    while (D.t >= every) {
      if (this.heapFull(p)) { D.t = every; return; }   // no blasting onto a full heap
      D.t -= every;
      const n = C.dynamite.loads[D.level];
      p.heap.value += this.dig(p, n); p.heap.n += n;
      this.emit({ type: "blast", plot: p.k });
    }
  }

  // ---- You ------------------------------------------------------------------------------------------------
  /** Steer the player: (vx, vz) is the stick, -1..1 in world directions. Ignored while climbing or riding. */
  steer(vx, vz, dt) {
    const pl = this.s.player;
    const len = Math.hypot(vx, vz);
    if (pl.leg) return;
    if (len < 0.1) { pl.still += dt; return; }
    pl.still = 0;
    const k = Math.min(1, len), sp = this.playerSpeed() * k;
    pl.face = Math.atan2(vx, vz);
    let x = pl.x + vx / len * sp * dt, z = pl.z + vz / len * sp * dt;
    [x, z] = this.collide(x, z, pl.where === "pit" ? this.plotAt(pl.z) : -1);
    pl.x = x; pl.z = z;
    this.zones();
  }

  plotAt(z) { return clamp(Math.round(-z / P.size), 0, C.plots.length - 1); }

  /** Keep a position where you can stand: on owned land outside the pits, or on the floor of pit `inPit`. */
  collide(x, z, inPit) {
    if (inPit >= 0) {
      const o = plotOrigin(inPit), f = P.floor;
      return [clamp(x, o[0] + f.x0, o[0] + f.x1), clamp(z, o[1] + f.z0, o[1] + f.z1)];
    }
    let last = 0;
    while (last + 1 < C.plots.length && this.s.plots[last + 1].owned) last++;
    const h = P.size / 2 - 0.4;
    x = clamp(x, -h, h);
    z = clamp(z, -last * P.size - h, h);
    const k = this.plotAt(z), o = plotOrigin(k), op = P.opening, m = 0.35;
    const lx = x - o[0], lz = z - o[1];
    if (lx > op.x0 - m && lx < op.x1 + m && lz > op.z0 - m && lz < op.z1 + m) {
      // Push out through the nearest side of the opening.
      const d = [lx - (op.x0 - m), op.x1 + m - lx, lz - (op.z0 - m), op.z1 + m - lz];
      const i = d.indexOf(Math.min(...d));
      if (i === 0) x = o[0] + op.x0 - m; else if (i === 1) x = o[0] + op.x1 + m;
      else if (i === 2) z = o[1] + op.z0 - m; else z = o[1] + op.z1 + m;
    }
    return [x, z];
  }

  /** The spots you use by walking onto them: ladder, lift and bin. One use per visit. */
  zones() {
    const pl = this.s.player;
    if (pl.leg) return;
    const k = this.plotAt(pl.z), p = this.s.plots[k], o = plotOrigin(k);
    const at = (spot) => dist([pl.x - o[0], pl.z - o[1]], spot) < P.zone;
    const spots = pl.where === "pit" ? [P.ladderFoot, p.lift && P.liftFoot] : [P.ladderTop, p.lift && P.liftTop, P.binFront];
    const inside = spots.find((s) => s && at(s));
    if (!inside) { pl.armed = true; return; }
    if (!pl.armed || !p.owned) return;
    pl.armed = false;
    const away = (s, dz) => [o[0] + s[0], o[1] + s[1] + dz];
    if (inside === P.binFront) {
      if (pl.bag.n > 0) { this.pay(k, pl.bag.value, "player"); pl.bag = { n: 0, value: 0 }; }
    } else if (inside === P.ladderTop) {
      this.startLeg("down", this.climbTime(p.depth, C.player.climb), away(P.ladderFoot, 0.9), "pit");
    } else if (inside === P.ladderFoot) {
      this.startLeg("up", this.climbTime(p.depth, C.player.climb), away(P.ladderTop, -0.9), "top");
    } else if (inside === P.liftTop) {
      this.startLeg("ride", this.rideTime(p), away(P.liftFoot, 0.9), "pit");
    } else if (inside === P.liftFoot) {
      if (pl.bag.n > 0) { p.heap.n += pl.bag.n; p.heap.value += pl.bag.value; pl.bag = { n: 0, value: 0 }; this.emit({ type: "tip", plot: k }); }
      this.startLeg("rideUp", this.rideTime(p), away(P.liftTop, -0.9), "top");
    }
  }

  startLeg(kind, dur, to, where) {
    const pl = this.s.player;
    pl.leg = { kind, t: 0, dur, fx: pl.x, fz: pl.z, tx: to[0], tz: to[1], where, plot: this.plotAt(pl.z) };
    pl.where = kind === "down" || kind === "up" ? "ladder" : "lift";
    pl.dig = 0;
  }

  tickPlayer(dt) {
    const pl = this.s.player;
    if (pl.leg) {
      pl.leg.t += dt;
      if (pl.leg.t >= pl.leg.dur) {
        pl.x = pl.leg.tx; pl.z = pl.leg.tz; pl.where = pl.leg.where; pl.leg = null; pl.armed = true; pl.still = 0;
      }
      return;
    }
    // Standing still on the floor of a pit: dig.
    if (pl.where !== "pit" || pl.still < 0.15) return;
    const cap = this.playerBag();
    if (pl.bag.n >= cap) return;
    const p = this.s.plots[this.plotAt(pl.z)], per = C.player.dig * this.hard(p) / this.playerPower();
    pl.dig += dt;
    while (pl.dig >= per && pl.bag.n < cap) {
      pl.dig -= per;
      pl.bag.value += this.dig(p, 1); pl.bag.n++;
      this.emit({ type: "dig", plot: p.k, who: "player" });
      if (pl.bag.n >= cap) { pl.dig = 0; this.emit({ type: "full" }); }
    }
  }

  // ---- Buying ---------------------------------------------------------------------------------------------
  /** Everything for sale on plot k and for you, as cards for the shop: id, level, price (null when maxed),
   *  locked (a reason to show) and what it changes. */
  offers(k) {
    const p = this.s.plots[k], v = this.value(k), pl = this.s.player, out = [];
    const U = C.player.upgrades;
    const card = (o) => { o.can = o.price !== null && !o.locked && this.s.cash >= o.price; out.push(o); };
    if (!p.owned) {
      const prev = this.s.plots[k - 1];
      card({ id: "plot", group: "site", price: C.plots[k].price, locked: prev && !prev.owned ? "plotBefore" : null, value: v });
      return out;
    }
    // The site.
    const nW = p.workers.length;
    card({ id: "worker", group: "site", level: nW, max: C.worker.max, price: nW < C.worker.max ? nice(C.worker.price * Math.pow(C.worker.grow, nW) * v) : null });
    const t = p.tools;
    card({ id: "tools", group: "site", level: t, max: C.tools.power.length - 1, price: t + 1 < C.tools.power.length ? nice(C.tools.price[t + 1] * v) : null,
      from: C.tools.power[t], to: C.tools.power[t + 1], locked: nW === 0 ? "needWorker" : null });
    if (!p.lift) card({ id: "lift", group: "site", level: 0, price: nice(C.lift.price * v), locked: nW < 2 ? "needWorkers" : null });
    else {
      const l = p.lift.level, top = l + 1 >= C.lift.speed.length;
      card({ id: "liftLevel", group: "site", level: l, max: C.lift.speed.length - 1, price: top ? null : nice(C.lift.levelPrice[l + 1] * v),
        from: [C.lift.speed[l], C.lift.load[l]], to: top ? null : [C.lift.speed[l + 1], C.lift.load[l + 1]] });
    }
    const E = C.excavator, nE = p.exc.length;
    card({ id: "excavator", group: "site", level: nE, max: E.max, price: nE < E.max ? nice(E.price * Math.pow(E.grow, nE) * v) : null,
      locked: !p.lift ? "needLift" : p.depth < E.needsDepth ? "needDepth" : null, depth: E.needsDepth });
    if (nE > 0) {
      const l = p.excLevel, top = l + 1 >= E.power.length;
      card({ id: "excLevel", group: "site", level: l, max: E.power.length - 1, price: top ? null : nice(E.levelPrice[l + 1] * v), from: E.power[l], to: E.power[l + 1] });
    }
    const D = C.dynamite;
    if (!p.dyn) card({ id: "dynamite", group: "site", level: 0, price: nice(D.price * v), locked: !p.lift ? "needLift" : p.depth < D.needsDepth ? "needDepth" : null, depth: D.needsDepth });
    else {
      const l = p.dyn.level, top = l + 1 >= D.every.length;
      card({ id: "dynLevel", group: "site", level: l, max: D.every.length - 1, price: top ? null : nice(D.levelPrice[l + 1] * v),
        from: [D.every[l], D.loads[l]], to: top ? null : [D.every[l + 1], D.loads[l + 1]] });
    }
    // You.
    const up = (id, lv, list, prices) => card({ id, group: "you", level: lv, max: list.length - 1, price: lv + 1 < list.length ? prices[lv + 1] : null, from: list[lv], to: list[lv + 1] });
    up("pTool", pl.tool, U.tool.power, U.tool.price);
    up("pBag", pl.bagLv, U.bag.size, U.bag.price);
    up("pBoots", pl.boots, U.boots.speed, U.boots.price);
    // The next plot, from the last one you own.
    const next = this.s.plots.findIndex((q) => !q.owned);
    if (next > 0 && next - 1 === k) card({ id: "plot", group: "site", plot: next, price: C.plots[next].price, value: C.plots[next].value, locked: null });
    return out;
  }

  buy(k, id) {
    const o = this.offers(k).find((x) => x.id === id);
    if (!o || !o.can) return false;
    const p = this.s.plots[k], pl = this.s.player;
    this.s.cash -= o.price;
    switch (id) {
      case "worker": this.hireWorker(p); break;
      case "tools": p.tools++; break;
      case "lift": p.lift = { level: 0, s: "wait", t: 0, dur: 0, load: { n: 0, value: 0 } }; break;
      case "liftLevel": p.lift.level++; break;
      case "excavator": p.exc.push({ i: p.exc.length, t: 0 }); break;
      case "excLevel": p.excLevel++; break;
      case "dynamite": p.dyn = { level: 0, t: 0 }; break;
      case "dynLevel": p.dyn.level++; break;
      case "pTool": pl.tool++; break;
      case "pBag": pl.bagLv++; break;
      case "pBoots": pl.boots++; break;
      case "plot": this.s.plots[o.plot ?? k].owned = true; break;
    }
    this.emit({ type: "buy", plot: k, id });
    return true;
  }

  // ---- Rates (shown, so nothing is hidden) ----------------------------------------------------------------
  /** What plot k makes per second right now, roughly: what its workers, excavators and dynamite dig, capped by
   *  what the lift can carry up. Loads per second and dollars per second. */
  rate(k) {
    const p = this.s.plots[k];
    if (!p.owned) return { dig: 0, haul: 0, cash: 0 };
    const W = C.worker, v = this.loadValue(k, p.depth);
    let dig = 0;
    const digT = W.bag * this.workerDigTime(p);
    for (let i = 0; i < p.workers.length; i++) {
      const s = this.spotOf(i);
      const cycle = p.lift ? digT + 2 * dist(s, this.tipOf(i)) / W.walk
        : digT + 2 * this.climbTime(p.depth, W.climb) + (dist(s, P.ladderFoot) + dist(P.ladderTop, P.binFront)) * 2 / W.walk;
      dig += W.bag / cycle;
    }
    for (let i = 0; i < p.exc.length; i++) dig += C.excavator.loads / this.excCycle(p);
    if (p.dyn) dig += C.dynamite.loads[p.dyn.level] / C.dynamite.every[p.dyn.level];
    let haul = Infinity;
    if (p.lift) haul = this.liftLoad(p) / (2 * this.rideTime(p) + 2 * C.lift.stop);
    const loads = p.lift ? Math.min(dig, haul) : dig;
    return { dig, haul, cash: loads * v };
  }
}
