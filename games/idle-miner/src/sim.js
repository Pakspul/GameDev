// Idle Miner: the rules, without a browser (docs/IDLE-MINER.md). You run a mining company: you choose where to
// dig, who digs where and where the wash plants stand. Haulers work on their own.
//
// Three steps in a row, each with a buffer between them: the crew of each dig site fills its spoil heap, haulers
// take the heaps to the plants' stockpiles, and the plants wash their stockpiles and pay for what they recover.
// The slowest step sets the pace, and the HUD shows all three.
//
// Every dig site is a hole that gets deeper and wider (src/site.js). It stops growing when its rim reaches a wash
// plant (move the plant), the office or the fence. Holes that touch merge: part of what each digs goes into the
// ridge between them until they are one pit.
//
// Everything that moves does so in legs with a duration (walk to a site, drive to a heap, load, tip), and digging
// and washing are rates, so the simulation gives the same result whatever the time step: 1/60 s on screen, 1 s for
// time away. The renderer reads positions from the same legs, and the events the simulation leaves in `events`.
import { CONFIG } from "./config.js";
import {
  depthOf, tonnesAt, world, limit, linkHits, room, heapSpot, plantRect, rectDist, PLANT, local,
  obstacles, route, path, along, dist, rimDist,
} from "./site.js";

const C = CONFIG, S = C.site;
export const SAVE_VERSION = 3;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export { depthOf, tonnesAt };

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

const empty = () => ({ t: 0, v: 0 });
const yardSpot = (i) => [S.yard[0] + (i % 6) * 1.1 - 2.8, S.yard[1] + Math.floor(i / 6) * 1.2];

// ---- A new game ---------------------------------------------------------------------------------------------
export function newState() {
  const s = {
    v: SAVE_VERSION, cash: 0, earned: 0, time: 0, dug: 0,
    sites: [], links: [],
    workers: [], tools: 0,
    exc: [], excTier: 0, blast: 0, blastT: 0,
    haulers: [], fleet: 0, road: 0,
    washers: [{ x: S.washer[0], z: S.washer[1], feed: empty(), move: 0 }],
    plant: { rate: 0, rec: 0, acc: 0, accT: 0 },
  };
  for (let i = 0; i < C.worker.start; i++) s.workers.push(unit(i, yardSpot(i)));
  for (let i = 0; i < C.hauler.start; i++) s.haulers.push(hauler(i, local(s.washers[0], PLANT.byHand0)));
  return s;
}
function unit(i, at) { return { i, site: -1, s: "idle", t: 0, dur: 1, pts: [at], len: 0 }; }
function hauler(i, at) { return { i, s: "", t: 0, dur: 0.5 + i * 0.7, pts: [at], len: 0, load: empty(), site: -1, w: 0, waited: 0 }; }

// ---- The simulation -----------------------------------------------------------------------------------------
export class Sim {
  constructor(state = newState()) {
    this.s = state;
    this.events = [];
    this.focus = -1;          // the site the player is looking at: new hires go there first
    this.refresh();
  }

  static load(json) {
    if (!json || json.v !== SAVE_VERSION) return new Sim(newState());
    const s = Object.assign(newState(), json);
    s.plant = Object.assign(newState().plant, json.plant || {});
    return new Sim(s);
  }

  toJSON() { return this.s; }
  emit(e) { if (this.events.length < 400) this.events.push(e); }

  /** The holes' shapes, after anything was dug. */
  refresh() {
    this.w = world(this.s.sites, this.s.links.map((l) => ({ a: l.a, b: l.b, m: this.linkM(l) })));
    this.shapes = this.w.holes;
  }

  // ---- Numbers the screen shows -------------------------------------------------------------------------
  /** The deepest site's depth (the HUD shows it). */
  get depth() { return this.shapes.reduce((m, h) => Math.max(m, h.d), 0); }
  deepest() { let k = -1; this.shapes.forEach((h, i) => { if (k < 0 || h.d > this.shapes[k].d) k = i; }); return k; }
  layer(i = this.deepest()) { return layerAt(i >= 0 ? this.shapes[i].d : 0); }
  /** How hard the rock is at a site, after blasting. */
  hard(i) { const h = this.layer(i).hard; return 1 + (h - 1) * (1 - C.blasting.cut[this.s.blast]); }
  workerRate(i) { return C.worker.rate * C.tools.power[this.s.tools] / this.hard(i); }
  excTier() { return C.excavator.tiers[this.s.excTier]; }
  excRate(i) { return this.excTier().bucket / (C.excavator.cycle * this.hard(i)); }
  tier() { return C.hauler.tiers[this.s.fleet]; }
  payload() { return this.tier().t; }
  byHand() { return this.s.fleet === 0; }
  haulSpeed() { return this.tier().speed * C.road.speed[this.s.road]; }
  plantRate() { return C.plant.rate[this.s.plant.rate] / 3600; }
  recovery() { return C.plant.recovery[this.s.plant.rec]; }
  heapCap() { return Math.max(C.heap.min, C.heap.loads * this.payload()); }
  feedCap() { return Math.max(C.plant.feed * this.plantRate(), 4 * this.payload()); }
  rect(wi, level = this.s.plant.rate, at) { return plantRect(this.s.washers[wi], level, this.s.plant.rec, at); }

  /** Who works at a site, and who has arrived. */
  crew(i) {
    const w = this.s.workers.filter((u) => u.site === i), e = this.s.exc.filter((u) => u.site === i);
    return { workers: w.length, excavators: e.length, digW: w.filter((u) => u.s === "dig").length, digE: e.filter((u) => u.s === "dig").length };
  }
  free(kind) { return this.s[kind === "worker" ? "workers" : "exc"].filter((u) => u.site < 0).length; }

  /** What stops site i from growing now: null, or { by: "washer" | "office" | "fence", i }. */
  blocker(i) {
    const sh = this.shapes[i], L = limit(sh.x, sh.z, this.s.washers, this.s.plant.rate, this.s.plant.rec);
    return sh.reach >= L.r ? { by: L.by, i: L.i } : null;
  }

  /** A site's state: "new" (no crew), "dig", "blocked" (see blocker), or "full" (its heap waits for haulers). */
  status(i) {
    const c = this.crew(i);
    if (!c.workers && !c.excavators) return "new";
    if (this.blocker(i)) return "blocked";
    if (this.s.sites[i].heap.t >= this.heapCap() - 1e-9) return "full";
    return "dig";
  }

  /** Tonnes a second a site digs with the crew that has arrived. */
  digRate(i) {
    const c = this.crew(i);
    return c.digW * this.workerRate(i) + c.digE * this.excRate(i);
  }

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
    this.tickDig(dt);
    for (const h of s.haulers) this.run(h, dt, (a) => this.nextHauler(a));
    this.tickPlants(dt);
    if (s.blast && s.exc.some((u) => u.s === "dig")) {
      s.blastT += dt;
      if (s.blastT >= C.blasting.every) { s.blastT -= C.blasting.every; this.emit({ type: "blast", site: this.deepest() }); }
    }
  }

  /** Time away: run the site in steps of a second. */
  advance(seconds) {
    const t = Math.min(seconds, C.away.cap), cash = this.s.cash, depth = this.depth;
    for (let left = t; left > 0; left -= C.away.step) this.tick(Math.min(C.away.step, left));
    this.events.length = 0;
    return { seconds: t, cash: this.s.cash - cash, depth: this.depth - depth };
  }

  // ---- Legs -----------------------------------------------------------------------------------------------
  leg(a, s, dur, pts) { a.s = s; a.t = 0; a.dur = Math.max(1e-3, dur); a.pts = pts; a.len = path(pts).len; }
  wait(a, s, dur) { this.leg(a, s, dur, [this.at(a)]); }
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
    const here = this.at(u), speed = kind === "worker" ? C.worker.walk : C.excavator.drive;
    u.site = site;
    if (site >= 0) {
      const sh = this.shapes[site], a = Math.atan2(here[1] - sh.z, here[0] - sh.x), r = Math.max(0.3, sh.rf - 0.8);
      const to = [sh.x + Math.cos(a) * r, sh.z + Math.sin(a) * r];
      this.leg(u, "go", dist(here, to) / speed, [here, to]);
    } else {
      const to = yardSpot(u.i + (kind === "worker" ? 0 : 12));
      this.leg(u, "home", dist(here, to) / speed, [here, to]);
    }
  }

  /** Send a free worker ("worker") or excavator ("exc") to a site. False if there's none free, or no room. */
  assign(kind, site) {
    const list = kind === "worker" ? this.s.workers : this.s.exc, sh = this.shapes[site];
    if (!sh) return false;
    const r = room(sh), c = this.crew(site);
    if (kind === "worker" ? c.workers >= r.workers : c.excavators >= r.excavators) return false;
    // The nearest free one.
    let best = null;
    for (const u of list) if (u.site < 0 && (!best || dist(this.at(u), [sh.x, sh.z]) < dist(this.at(best), [sh.x, sh.z]))) best = u;
    if (!best) return false;
    this.sendTo(best, kind, site);
    this.emit({ type: "assign", kind, site });
    return true;
  }

  /** Send one of a site's workers or excavators back to the yard. */
  unassign(kind, site) {
    const list = kind === "worker" ? this.s.workers : this.s.exc;
    for (let k = list.length - 1; k >= 0; k--) if (list[k].site === site) { this.sendTo(list[k], kind, -1); return true; }
    return false;
  }

  /** Where there's room for one more (the focused site first, then the one with the most room). */
  bestSite(kind) {
    const fits = (i) => { const r = room(this.shapes[i]), c = this.crew(i); return kind === "worker" ? r.workers - c.workers : r.excavators - c.excavators; };
    if (this.focus >= 0 && this.focus < this.s.sites.length && fits(this.focus) > 0 && this.status(this.focus) !== "blocked") return this.focus;
    let best = -1, most = 0;
    this.s.sites.forEach((_, i) => { const f = fits(i) - (this.status(i) === "blocked" ? 100 : 0); if (f > most) { most = f; best = i; } });
    return best;
  }

  // ---- Dig sites ----------------------------------------------------------------------------------------
  /** Can a new dig site start at (x, z)? null if so, else why not. */
  siteProblem(x, z) {
    const b = S.bounds, m = S.fenceGap + 1.2;
    if (this.s.sites.length >= S.maxSites) return "max";
    if (x < b.x0 + m || x > b.x1 - m || z < b.z0 + m || z > b.z1 - m) return "fence";
    if (Math.hypot(x - S.office[0], z - S.office[1]) < S.officeR + S.clear) return "office";
    if (this.s.washers.some((w, i) => rectDist(this.rect(i), x, z) < S.clear + 1)) return "washer";
    if (this.shapes.some((h) => rimDist(h, x, z) > -0.8)) return "hole";
    return null;
  }

  /** Start a dig site at (x, z): stakes in the ground. Free workers go there. Returns its index, or -1. */
  newSite(x, z) {
    if (this.siteProblem(x, z)) return -1;
    const s = this.s, i = s.sites.length;
    s.sites.push({ x, z, t: 0, heap: empty(), seed: ((i * 2.399 + x * 0.37 + z * 0.73) % 6.283 + 6.283) % 6.283 });
    this.refresh();
    this.emit({ type: "site", i });
    return i;
  }

  /** The heap of site i: on the rim toward the nearest plant. */
  heap(i) {
    const sh = this.shapes[i], w = this.nearestWasher([sh.x, sh.z]);
    return heapSpot(sh, local(w, PLANT.byHand), this.shapes.filter((_, k) => k !== i));
  }
  nearestWasher(p) {
    let best = this.s.washers[0];
    for (const w of this.s.washers) if (dist([w.x, w.z], p) < dist([best.x, best.z], p)) best = w;
    return best;
  }

  /** How far a link between two sites has merged: 0 (just touching) to 1 (one pit). */
  linkM(l) { return clamp(l.t / l.need, 0, 1); }

  tickDig(dt) {
    const s = this.s, n = s.sites.length;
    if (!n) return;
    // Holes that have come to touch start merging.
    for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) {
      const A = this.shapes[a], B = this.shapes[b];
      if (A.D < 0.3 || B.D < 0.3 || dist([A.x, A.z], [B.x, B.z]) > A.R + B.R - 0.4) continue;
      if (s.links.some((l) => l.a === a && l.b === b)) continue;
      s.links.push({ a, b, t: 0, need: Math.max(C.merge.min, C.merge.need * Math.min(s.sites[a].t, s.sites[b].t)) });
      this.emit({ type: "merge", a, b });
    }
    let changed = false;
    for (let i = 0; i < n; i++) {
      const site = s.sites[i], rate = this.digRate(i);
      if (rate <= 0) continue;
      if (this.blocker(i)) continue;
      let t = Math.min(rate * dt, this.heapCap() - site.heap.t);
      if (t <= 1e-12) continue;
      const before = layerAt(this.shapes[i].d);
      site.heap.t += t; site.heap.v += t * before.value;
      s.dug += t;
      // A share goes into the ridges toward the holes it is merging with (unless a ridge's channel would run into
      // a plant or the office).
      const merging = s.links.filter((l) => (l.a === i || l.b === i) && l.t < l.need && !this.linkStuck(l));
      if (merging.length) {
        const share = t * C.merge.share;
        for (const l of merging) {
          l.t = Math.min(l.need, l.t + share / merging.length);
          if (l.t >= l.need) this.emit({ type: "merged", a: l.a, b: l.b });
        }
        t -= share;
      }
      site.t += t;
      changed = true;
      const after = layerAt(depthOf(site.t));
      if (after !== before) this.emit({ type: "layer", layer: after.id, site: i });
    }
    if (changed) this.refresh();
  }

  /** A merge stops while its channel would grow into a plant or the office. */
  linkStuck(l) {
    const a = this.shapes[l.a], b = this.shapes[l.b], m = Math.min(1, this.linkM(l) + 0.02);
    if (linkHits(a, b, m, S.office[0], S.office[1], S.officeR)) return true;
    return this.s.washers.some((w, i) => {
      const r = this.rect(i), cx = (r.x0 + r.x1) / 2, cz = (r.z0 + r.z1) / 2;
      return linkHits(a, b, m, cx, cz, Math.hypot(r.x1 - r.x0, r.z1 - r.z0) / 2 + S.gap);
    });
  }

  // ---- Haulers ------------------------------------------------------------------------------------------
  // To the fullest heap → (wait for a load) → load → to the plant with the most room → (a truck backs up to the
  // tip) → (wait for room) → tip → on to the next heap.
  claimed(site, except) {
    let t = 0;
    for (const h of this.s.haulers) if (h !== except && h.site === site && (h.s === "go" || h.s === "loadWait")) t += this.payload();
    return t;
  }

  pickHeap(h) {
    let best = -1, most = 0.01;
    this.s.sites.forEach((site, i) => {
      const left = site.heap.t - this.claimed(i, h) + (this.digRate(i) > 0 ? this.payload() * 0.5 : 0);
      if (left > most) { most = left; best = i; }
    });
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
    const here = this.at(h), pts = route(here, to, obstacles(this.w));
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
        const ready = site.heap.t >= pay - 1e-9 || (h.waited >= T.wait && site.heap.t > 0.01);
        if (!ready) {
          if (h.waited >= T.wait * 2) { this.chooseHeap(h); break; }
          this.wait(h, "loadWait", 0.5); break;
        }
        const t = Math.min(pay, site.heap.t), v = site.heap.v * t / site.heap.t;
        site.heap.t -= t; site.heap.v -= v;
        if (site.heap.t < 1e-9) site.heap = empty();
        h.load = { t, v };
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
        w.feed.t += h.load.t; w.feed.v += h.load.v; h.load = empty();
        this.chooseHeap(h);
        break;
      }
      default: this.chooseHeap(h);
    }
  }

  chooseHeap(h) {
    const i = this.pickHeap(h);
    h.site = i;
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
      const x = Math.min(f.t, rate * dt), v = f.v * x / f.t;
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

  /** Can plant wi stand at (x, z)? null if so, else why not. (level: check a bigger plant, at its own spot.) */
  washerProblem(wi, x, z, level = this.s.plant.rate) {
    const r = plantRect({ x, z }, level, this.s.plant.rec), b = S.bounds;
    if (r.x0 < b.x0 + 1 || r.x1 > b.x1 - 1 || r.z0 < b.z0 + 1 || r.z1 > b.z1 - 1) return "fence";
    if (rectDist(r, S.office[0], S.office[1]) < S.officeR + 1) return "office";
    for (let k = 0; k < this.s.washers.length; k++) {
      if (k === wi) continue;
      const o = this.rect(k);
      if (r.x0 < o.x1 + 1 && r.x1 > o.x0 - 1 && r.z0 < o.z1 + 1 && r.z1 > o.z0 - 1) return "washer";
    }
    for (const h of this.shapes) if (rectDist(r, h.x, h.z) < (h.D > 0.05 ? h.reach : h.R) + S.gap + 0.4) return "hole";
    for (const l of this.w.links) {
      const cx = (r.x0 + r.x1) / 2, cz = (r.z0 + r.z1) / 2;
      if (linkHits(this.shapes[l.a], this.shapes[l.b], l.m, cx, cz, Math.hypot(r.x1 - r.x0, r.z1 - r.z0) / 2)) return "hole";
    }
    return null;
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

  /** A good free spot for plant wi: close to the sites, with room around it. (Cached for a second: the shop asks
   *  every frame.) */
  washerSpot(wi, level = this.s.plant.rate) {
    const key = [wi, level, Math.floor(this.s.time), this.s.sites.length, ...this.s.washers.map((w) => w.x + "," + w.z)].join();
    if (this._spot && this._spot.key === key) return this._spot.at;
    const at = this.findWasherSpot(wi, level);
    this._spot = { key, at };
    return at;
  }
  findWasherSpot(wi, level) {
    const cx = this.shapes.length ? this.shapes.reduce((a, h) => a + h.x, 0) / this.shapes.length : S.washer[0];
    const cz = this.shapes.length ? this.shapes.reduce((a, h) => a + h.z, 0) / this.shapes.length : S.washer[1];
    let best = null, score = Infinity;
    const b = S.bounds;
    for (let x = b.x0 + 2; x <= b.x1 - 2; x += 1.5) for (let z = b.z0 + 2; z <= b.z1 - 2; z += 1.5) {
      if (this.washerProblem(wi, x, z, level)) continue;
      // Leave the holes room to grow: the closer the rim, the worse.
      const r = plantRect({ x, z }, level, this.s.plant.rec);
      let room = Infinity;
      for (const h of this.shapes) room = Math.min(room, rectDist(r, h.x, h.z) - h.reach);
      const sc = Math.hypot(x - cx, z - cz) + (room < 6 ? (6 - room) * 8 : 0);
      if (sc < score) { score = sc; best = [x, z]; }
    }
    return best;
  }

  /** What's at a point on the ground: a plant, a site, or open ground. */
  pick(x, z) {
    for (let i = 0; i < this.s.washers.length; i++) if (rectDist(this.rect(i), x, z) < 0.4) return { kind: "washer", i };
    let best = -1, bd = Infinity;
    this.shapes.forEach((h, i) => { const d = Math.hypot(x - h.x, z - h.z); if (d < Math.max(h.reach, 1.6) + 0.4 && d < bd) { bd = d; best = i; } });
    if (best >= 0) return { kind: "site", i: best };
    return { kind: "ground", x, z, why: this.siteProblem(x, z) };
  }

  // ---- Buying ---------------------------------------------------------------------------------------------
  /** Everything for sale, as cards for the shop: id, group, level, price (null when maxed), locked (a reason to
   *  show) and what it changes. */
  offers() {
    const s = this.s, out = [], depth = this.depth;
    const card = (o) => { o.can = o.price !== null && !o.locked && s.cash >= o.price; out.push(o); };
    const ladder = (id, group, lv, list, prices, extra = {}) =>
      card({ id, group, level: lv, max: list.length - 1, price: lv + 1 < list.length ? nice(prices[lv + 1]) : null, from: list[lv], to: list[lv + 1], ...extra });
    // Digging.
    const nW = s.workers.length, W = C.worker;
    card({ id: "worker", group: "dig", level: nW, max: W.max, price: nW < W.max ? nice(W.price * Math.pow(W.grow, nW - W.start)) : null });
    ladder("tools", "dig", s.tools, C.tools.power, C.tools.price);
    const E = C.excavator, nE = s.exc.length;
    card({ id: "excavator", group: "dig", level: nE, max: E.max, price: nE < E.max ? nice(E.price * Math.pow(E.grow, nE)) : null,
      locked: s.fleet < 1 ? "needTrucks" : depth < E.needsDepth[0] ? "needDepth" : null, depth: E.needsDepth[0], bucket: this.excTier().bucket });
    if (nE > 0) ladder("excTier", "dig", s.excTier, E.tiers.map((x) => x.bucket), E.tiers.map((x) => x.price));
    const Bl = C.blasting;
    ladder("blasting", "dig", s.blast, Bl.cut, Bl.price, { locked: !nE ? "needExcavator" : depth < Bl.needsDepth ? "needDepth" : null, depth: Bl.needsDepth });
    // Hauling.
    const T = C.hauler, nH = s.haulers.length;
    card({ id: "hauler", group: "haul", level: nH, max: T.max, price: nH < T.max ? nice(T.price * Math.pow(T.grow, nH - T.start) * (s.fleet ? 4 : 1)) : null, t: this.payload(), model: this.tier().id });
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
        s.workers.push(unit(s.workers.length, yardSpot(s.workers.length)));
        const i = this.bestSite("worker");
        if (i >= 0) this.assign("worker", i);
        break;
      }
      case "tools": s.tools++; break;
      case "excavator": {
        s.exc.push(unit(s.exc.length, yardSpot(s.exc.length + 12)));
        const i = this.bestSite("exc");
        if (i >= 0) this.assign("exc", i);
        break;
      }
      case "excTier": s.excTier++; break;
      case "blasting": s.blast++; break;
      case "hauler": s.haulers.push(hauler(s.haulers.length, local(s.washers[0], PLANT.byHand))); break;
      case "fleet": s.fleet++; break;
      case "road": s.road++; break;
      case "plantRate": s.plant.rate++; this.refresh(); break;
      case "recovery": s.plant.rec++; break;
      case "washer": {
        const at = this.washerSpot(-1);
        s.washers.push({ x: at[0], z: at[1], feed: empty(), move: C.plant.move });
        this.emit({ type: "move", w: s.washers.length - 1, from: null });
        break;
      }
    }
    this.emit({ type: "buy", id });
    return true;
  }

  // ---- Rates (shown, so nothing is hidden) ----------------------------------------------------------------
  /** Tonnes an hour each step can do right now (dig, haul, wash), which one holds the others up, and $/s. */
  rates() {
    const s = this.s;
    let dig = 0, value = 0, far = 0, n = 0;
    s.sites.forEach((site, i) => {
      const c = this.crew(i);
      if (!c.workers && !c.excavators) return;
      const blocked = !!this.blocker(i);
      const r = blocked ? 0 : c.workers * this.workerRate(i) + c.excavators * this.excRate(i);
      dig += r; value += r * this.tonneValue(i);
      const heap = this.heap(i), w = this.nearestWasher(heap);
      far += path(route(heap, this.stopAt(w), obstacles(this.w))).len; n++;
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
