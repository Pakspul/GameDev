// One expedition: the scout flies a route from left to right, and you steer it up and down. Pure logic, no clock
// of its own, so the autoplayer and the tests run it in Node.
//
// Space is `length` units long and 2 × CONFIG.exp.half units high; the ship flies right by itself at its speed
// and climbs or dives towards where you point (`steer`). Encounters, laid out from a seed (numbers in
// CONFIG.encounters):
//   debris     fly through it to pick it up (ore, sometimes alloy); pass too far away and it's gone
//   anomaly    a drifting signal: keep the ship in its beam while it's close and the scan fills up (data)
//   rocks      a field of rocks: each one you touch does damage. Brace takes most of it
//   drone      it holds ahead of you and fires bolts along its height: dodge them, and line up with it so your
//              laser hits. A destroyed drone leaves alloy
//   derelict   the ship stops: salvage it (alloy), study it (data) or explore it (something rare: exotic matter,
//              a blueprint, a sleeper, a relic), but a drone may wake. No timer: take your time
//   cache      exotic matter, glinting: fly through it
//   log        a message from long ago (strings "log.<id>"): the story
// A route is one leg. At the end of a charted route the scout can push deeper (another leg, harder and richer)
// or go home. A run across the Rift is a map of legs: after each one you choose the next place.
// Cargo has room for `cargo` units; what doesn't fit is left behind. Hull at 0: the ship jumps home and keeps half
// its cargo (finds are kept). Turn back any time and keep it all.
//
// Events for the screen and the sounds: { type: "loot"|"full"|"pass"|"near"|"scan"|"miss"|"hit"|"brace"|"stop"|
// "fight"|"fire"|"kill"|"log"|"find"|"choose"|"fork"|"leg"|"route"|"mend"|"done", … }.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

const X = () => CONFIG.exp;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** A ship's modules, all at 1 (no module). */
export const NO_MODS = { reach: 1, rocks: 1, band: 1, time: 1, debris: 1, align: 1, turret: 0, cargo: 1 };

export class Expedition {
  /** `def`: the route (CONFIG.routes[id] or a generated one). `rift`: a Rift crossing ({ sector }). */
  constructor({ route, def, stats, seed = 1, first = false, story = first, rumor = false, rift = null }) {
    this.v = 2;
    this.route = route;
    this.def = def;
    this.stats = { ...stats, mods: { ...NO_MODS, ...(stats.mods || {}) } };
    this.seed = seed >>> 0;
    this.first = first;
    this.story = story;
    this.rumor = rumor;
    this.x = 0;
    this.y = 0; this.ty = 0; this.vy = 0;
    this.hull = this.stats.hull;
    this.shield = this.stats.shield;
    this.cargo = {};
    this.finds = [];
    this.phase = "fly";      // fly | fight | choice | fork | route | done
    this.result = null;      // arrived | wrecked | retreat
    this.cur = -1;           // the encounter the ship has stopped at
    this.braceLeft = 0;
    this.braceCd = 0;
    this.sinceHit = 99;
    this.logs = [];
    this.time = 0;
    this.dist = 0;           // units flown in earlier legs
    this.depth = 0;          // legs pushed beyond the route's end
    this.bolts = [];
    this.events = [];
    this.rift = null;
    if (rift) {
      this.rift = { sector: rift.sector, cols: riftMap(this.seed, rift.sector), c: -1, i: -1, path: [] };
      this.leg = { length: 10, danger: 1, scale: 1, exotic: 1 };
      this.enc = [];
      this.phase = "route";
    } else {
      this.leg = { length: def.length, danger: def.danger, scale: def.scale, exotic: def.exotic ?? 1 };
      this.enc = generate(def, this.seed, { first, story, rumor });
    }
  }
  static fromJSON(o, resolve) {
    const e = Object.create(Expedition.prototype);
    Object.assign(e, o, { def: o.def || resolve?.(o.route), cargo: { ...o.cargo }, finds: [...(o.finds || [])], logs: [...o.logs], bolts: (o.bolts || []).map((b) => ({ ...b })), events: [] });
    e.stats = { ...o.stats, mods: { ...NO_MODS, ...(o.stats.mods || {}) } };
    e.enc = o.enc.map((n) => ({ ...n, rocks: n.rocks?.map((r) => ({ ...r })) }));
    return e;
  }
  toJSON() {
    const o = {};
    for (const k of ["v", "route", "def", "seed", "first", "story", "rumor", "x", "y", "ty", "hull", "shield", "phase", "result", "cur",
      "braceLeft", "braceCd", "sinceHit", "time", "dist", "depth", "leg", "rift"]) o[k] = this[k];
    o.stats = { ...this.stats, mods: { ...this.stats.mods } };
    o.cargo = { ...this.cargo }; o.finds = [...this.finds]; o.logs = [...this.logs];
    o.bolts = this.bolts.map((b) => ({ ...b }));
    o.enc = this.enc.map((n) => ({ ...n, rocks: n.rocks?.map((r) => ({ ...r })) }));
    o.rift = this.rift ? JSON.parse(JSON.stringify(this.rift)) : null;
    o.leg = { ...this.leg };
    return o;
  }

  get length() { return this.leg.length; }
  get used() { let n = 0; for (const r in this.cargo) n += this.cargo[r]; return n; }
  get cargoMax() { return Math.round(this.stats.cargo * this.stats.mods.cargo); }
  get braceReady() { return this.braceCd <= 0 && this.phase !== "done"; }
  get half() { return X().half; }
  /** Where an anomaly's beam or a drone is now (they drift up and down). */
  yOf(n) { return clamp(n.y + n.amp * Math.sin(n.freq * this.time + n.ph), -this.half + 0.4, this.half - 0.4); }
  /** The anomaly the ship is near (within its window), if any. */
  scanTarget() {
    for (const e of this.enc) if (e.type === "anomaly" && !e.done && Math.abs(this.x - e.x) <= e.window) return e;
    return null;
  }
  inBeam(e) { return Math.abs(this.y - this.yOf(e)) <= e.band * this.stats.mods.band; }
  /** Rocks the ship is among, or will be within `ahead` units. */
  rocksNear(ahead = 0) {
    return this.enc.some((e) => e.type === "rocks" && !e.done && this.x + ahead >= e.x - 1 && this.x <= e.x + e.span + 1);
  }
  /** The next encounter ahead of the ship (for the screen's distance readout). */
  next() { return this.enc.find((e) => !e.done && e.x + (e.span || 0) >= this.x) || null; }
  /** Danger of the next leg, if the ship pushes deeper. */
  deeper() {
    const D = CONFIG.deep, d = this.depth + 1;
    return { danger: this.def.danger * (1 + D.danger * d), scale: this.def.scale * (1 + D.scale * d), depth: d };
  }
  canDeeper() { return this.phase === "fork" && this.depth < CONFIG.deep.max; }

  // ---- What the player does --------------------------------------------------------------------------------------
  /** Point the ship at height `y` (−half … half). */
  steer(y) { this.ty = clamp(y, -this.half + 0.3, this.half - 0.3); }
  brace() {
    if (!this.braceReady || this.phase === "choice" || this.phase === "fork" || this.phase === "route") return false;
    const b = CONFIG.ship.brace;
    this.braceLeft = b.secs;
    this.braceCd = b.cooldown;
    this.events.push({ type: "brace" });
    return true;
  }
  /** At a derelict: "salvage" (alloy), "study" (data) or "explore" (a find, perhaps guarded). */
  choose(how) {
    if (this.phase !== "choice") return false;
    const e = this.enc[this.cur];
    e.done = true;
    this.events.push({ type: "choose", i: this.cur, how });
    this.phase = "fly";
    const at = this.cur;
    this.cur = -1;
    if (how === "explore") {
      if (e.guard) {
        // A drone wakes and guards the find: beat it to claim it.
        const r = rng(hash32(this.seed, at, 77)), E = CONFIG.encounters.drone;
        this.enc.splice(at + 1, 0, {
          type: "drone", x: this.x + X().standoff + 0.01, y: 0, amp: 1.4 + r.float(), freq: 0.8 + r.float() * 0.4, ph: r.float() * 6,
          hp: Math.round(E.hp * this.leg.danger * 1.2), maxHp: Math.round(E.hp * this.leg.danger * 1.2), bolt: Math.round(E.bolt * this.leg.danger * 10) / 10,
          every: E.every / (1 + 0.08 * this.leg.danger), spread: this.leg.danger >= E.spread, fire: 1, loot: {}, find: e.find, exotic: e.exotic, done: false, guard: true,
        });
      } else this.found(e.find, e.exotic);
    } else this.take(how === "study" ? e.study : e.salvage, at);
    return true;
  }
  /** At the end of a charted route: "home", or "deeper" for another leg. */
  fork(how) {
    if (this.phase !== "fork") return false;
    if (how === "deeper" && this.canDeeper()) {
      const d = this.deeper(), D = CONFIG.deep;
      this.dist += this.leg.length;
      this.depth = d.depth;
      const len = Math.round(this.def.length * D.length), count = Math.max(3, Math.round(this.def.count * D.count));
      this.leg = { length: len, danger: d.danger, scale: d.scale, exotic: (this.def.exotic ?? 1) * (1 + d.depth * 0.5) };
      const mix = { ...this.def.mix, cache: (this.def.mix.cache || 0) + D.cache * d.depth };
      this.enc = generateLeg({ length: len, count, mix, danger: d.danger, scale: d.scale, exotic: this.leg.exotic }, hash32(this.seed, d.depth));
      this.x = 0; this.bolts = [];
      this.phase = "fly";
      this.events.push({ type: "leg", depth: d.depth });
      return true;
    }
    this.finish("arrived");
    return true;
  }
  /** Rift: the places you can fly to next (indices in the next column). */
  options() {
    const R = this.rift;
    if (!R || this.phase !== "route") return [];
    if (R.c < 0) return R.cols[0].map((_, i) => i);
    return R.cols[R.c][R.i].links.slice();
  }
  /** Rift: fly to place `i` in the next column. */
  pick(i) {
    const R = this.rift;
    if (!this.options().includes(i)) return false;
    if (R.c >= 0) this.dist += this.leg.length;
    R.c++; R.i = i; R.path.push(i);
    const node = R.cols[R.c][i], N = CONFIG.rift.nodes[node.type], L = CONFIG.rift.leg(R.sector);
    const danger = L.danger * (1 + 0.08 * R.c), length = node.type === "haven" ? 14 : L.length;
    const count = node.type === "haven" ? 2 : L.count;
    this.leg = { length, danger, scale: L.scale, exotic: L.exotic, node: node.type };
    const types = this.story && node.type === "shore" ? "log" : null;
    this.enc = generateLeg({ length, count, mix: N.mix, danger, scale: L.scale, exotic: L.exotic, log: types }, hash32(this.seed, R.c, i));
    this.x = 0; this.bolts = [];
    this.phase = "fly";
    this.events.push({ type: "route", c: R.c, i, node: node.type });
    return true;
  }
  retreat() {
    if (this.phase === "done") return false;
    this.finish("retreat");
    return true;
  }

  // ---- Time passing ----------------------------------------------------------------------------------------------
  tick(dt) {
    while (dt > 1e-9 && this.phase !== "done" && this.phase !== "choice" && this.phase !== "fork" && this.phase !== "route") {
      const h = Math.min(dt, 0.05);
      this.step(h);
      dt -= h;
    }
  }
  step(dt) {
    this.time += dt;
    if (this.braceLeft > 0) this.braceLeft = Math.max(0, this.braceLeft - dt);
    if (this.braceCd > 0) this.braceCd = Math.max(0, this.braceCd - dt);
    this.sinceHit += dt;
    if (this.sinceHit > CONFIG.ship.regenDelay) this.shield = Math.min(this.stats.shield, this.shield + this.stats.regen * dt);
    // Steering: climb or dive towards where you point.
    const s = X().steer * dt, y0 = this.y;
    this.y += clamp(this.ty - this.y, -s, s);
    this.vy = (this.y - y0) / dt;

    if (this.phase === "fight") return this.fight(dt);

    const x0 = this.x, x1 = Math.min(this.length, x0 + this.stats.speed * dt), m = this.stats.mods, ship = X().ship;
    this.x = x1;
    for (let i = 0; i < this.enc.length; i++) {
      const e = this.enc[i];
      if (e.done) continue;
      if (e.type === "rocks") {
        for (const r of e.rocks) {
          if (r.hit) continue;
          const rx = e.x + r.dx;
          if (Math.abs(x1 - rx) <= r.r + ship && Math.abs(this.y - r.y) <= r.r + ship * 0.8) {
            r.hit = true;
            this.events.push({ type: "crash", i });
            this.damage(e.damage * m.rocks);
            if (this.phase === "done") return;
          }
        }
        if (x1 > e.x + e.span + 1) e.done = true;
        continue;
      }
      if (e.type === "anomaly") {
        const d = x1 - e.x;
        if (!e.near && d >= -e.window) { e.near = true; this.events.push({ type: "near", i }); }
        if (Math.abs(d) <= e.window && this.inBeam(e)) {
          e.prog = Math.min(1, (e.prog || 0) + dt / (e.time * m.time));
          if (e.prog >= 1) { e.done = true; e.scanned = true; this.events.push({ type: "scan", i }); this.take(e.loot, i); }
        }
        if (!e.done && d > e.window) { e.done = true; this.events.push({ type: "miss", i }); }
        continue;
      }
      if (x1 < e.x - (e.type === "drone" ? X().standoff : 0)) continue;
      if (e.type === "debris" || e.type === "cache") {
        e.done = true;
        const reach = (e.type === "cache" ? 0.8 : X().reach) * m.reach;
        if (Math.abs(this.y - e.y) <= reach) {
          if (e.type === "cache") { this.take({ exotic: e.exotic }, i); if (e.find) this.found(e.find, 0); }
          else this.take(scaleLoot(e.loot, m.debris), i);
        } else this.events.push({ type: "pass", i });
      } else if (e.type === "log") { e.done = true; this.logs.push(this.logId()); this.events.push({ type: "log", i, id: this.logId() }); }
      else if (e.type === "derelict") {
        this.x = e.x; this.phase = "choice"; this.cur = i;
        this.events.push({ type: "stop", i });
        return;
      } else if (e.type === "drone") {
        this.x = e.x - X().standoff; this.phase = "fight"; this.cur = i;
        e.fire = e.every * 0.7;
        this.events.push({ type: "fight", i });
        return;
      }
    }
    if (this.x >= this.length) this.endLeg();
  }
  fight(dt) {
    const d = this.enc[this.cur], m = this.stats.mods, B = X().bolt;
    const dy = this.yOf(d);
    const lined = Math.abs(this.y - dy) <= X().align * m.align;
    d.hp -= this.stats.laser * (lined ? 1 : m.turret) * dt;
    d.lined = lined;
    d.fire -= dt;
    if (d.fire <= 0) {
      d.fire += d.every;
      const ys = d.spread ? [dy - 1.3, dy, dy + 1.3] : [dy];
      for (const y of ys) this.bolts.push({ y: clamp(y, -this.half + 0.2, this.half - 0.2), d: X().standoff - 0.6 });
      this.events.push({ type: "fire", i: this.cur });
    }
    for (const b of this.bolts) {
      b.d -= B.speed * dt;
      if (b.d <= 0 && !b.gone) {
        b.gone = true;
        if (Math.abs(this.y - b.y) <= B.r + X().ship * 0.8) this.damage(d.bolt);
        if (this.phase === "done") return;
      }
    }
    this.bolts = this.bolts.filter((b) => !b.gone);
    if (d.hp <= 0) {
      d.done = true;
      this.events.push({ type: "kill", i: this.cur });
      this.take(d.loot, this.cur);
      if (d.find) this.found(d.find, d.exotic);
      this.bolts = [];
      this.phase = "fly";
      this.cur = -1;
    }
  }
  logId() { return this.rift ? "rift" : this.route; }
  endLeg() {
    this.x = this.length;
    if (this.rift) {
      const R = this.rift, node = R.cols[R.c][R.i];
      if (node.type === "haven") {
        const n = Math.round(this.stats.hull * CONFIG.rift.nodes.haven.mend);
        this.hull = Math.min(this.stats.hull, this.hull + n);
        this.events.push({ type: "mend", n });
      }
      if (R.c >= R.cols.length - 1) return this.finish("arrived");
      this.phase = "route";
      this.events.push({ type: "route" });
      return;
    }
    if (this.first || this.depth >= CONFIG.deep.max) return this.finish("arrived");
    this.phase = "fork";
    this.events.push({ type: "fork" });
  }

  // ---- Inside ----------------------------------------------------------------------------------------------------
  damage(n) {
    if (n <= 0) return;
    if (this.braceLeft > 0) n *= CONFIG.ship.brace.factor;
    this.sinceHit = 0;
    const s = Math.min(this.shield, n);
    this.shield -= s;
    this.hull -= n - s;
    this.events.push({ type: "hit", n, hull: n - s > 0 });
    if (this.hull <= 0) {
      this.hull = 0;
      const keep = CONFIG.ship.wreckKeep;
      for (const r in this.cargo) this.cargo[r] = Math.floor(this.cargo[r] * keep);
      this.finish("wrecked");
    }
  }
  take(loot, i = -1) {
    let free = this.cargoMax - this.used, lost = 0;
    const got = {};
    for (const r in loot) {
      const n = Math.min(loot[r], Math.max(0, free));
      lost += loot[r] - n;
      if (n > 0) { this.cargo[r] = (this.cargo[r] || 0) + n; got[r] = n; free -= n; }
    }
    this.events.push({ type: "loot", i, got });
    if (lost > 0) this.events.push({ type: "full", lost });
  }
  /** Something rare: logged, and kept even if the ship is wrecked. */
  found(kind, exotic = 0) {
    if (kind === "exotic") { this.take({ exotic: Math.max(1, exotic || 0) }); this.events.push({ type: "find", kind }); return; }
    this.finds.push(kind);
    this.events.push({ type: "find", kind });
  }
  finish(result) {
    this.phase = "done";
    this.result = result;
    this.bolts = [];
    this.events.push({ type: "done", result });
  }
}

function scaleLoot(o, k) {
  if (k === 1) return o;
  return Object.fromEntries(Object.entries(o).map(([r, n]) => [r, Math.round(n * k)]));
}

/** The encounters of one run of a route: its fixed first run, or a seeded mix. A route's story message comes
 *  back on every run until it has been found (`story`); a rumour adds a cache. Loot and harm are scaled here. */
export function generate(def, seed, { first = false, story = first, rumor = false } = {}) {
  const rnd = rng(seed);
  let types = first ? def.first.slice() : Array.from({ length: def.count }, () => rnd.weighted(def.mix));
  if (!first && story && def.first) types[Math.floor(types.length * def.first.indexOf("log") / def.first.length)] = "log";
  if (rumor) types.splice(Math.floor(types.length / 2), 0, "cache");
  return layout(types, def, rnd);
}
/** One leg from a mix (pushing deeper, a place across the Rift). `log`: put a story message near the end. */
export function generateLeg(def, seed) {
  const rnd = rng(seed);
  const types = Array.from({ length: def.count }, () => rnd.weighted(def.mix));
  if (def.log) types.splice(types.length - 1, 0, "log");
  return layout(types, def, rnd);
}
function layout(types, def, rnd) {
  const E = CONFIG.encounters, H = CONFIG.exp.half, lead = CONFIG.gap.lead, room = def.length - lead - 6, step = room / types.length;
  const vary = () => 0.8 + rnd.float() * 0.4;
  const scale = (o, k) => Object.fromEntries(Object.entries(o).map(([r, n]) => [r, Math.max(1, Math.round(n * k * vary()))]));
  const yy = (m = 0.5) => Math.round((rnd.float() * 2 - 1) * (H - m) * 100) / 100;
  const ex = def.exotic ?? 1;
  return types.map((type, i) => {
    const x = Math.round((lead + i * step + rnd.float() * step * 0.4) * 10) / 10;
    const e = { type, x, done: false };
    if (type === "debris") {
      e.y = yy(0.6);
      e.loot = scale(E.debris.loot, def.scale);
      if (rnd.chance(E.debris.extraChance)) Object.assign(e.loot, scale(E.debris.extra, def.scale));
    } else if (type === "anomaly") {
      Object.assign(e, { y: yy(1.2), amp: 0.5 + rnd.float() * 1.1, freq: 0.5 + rnd.float() * 0.8, ph: rnd.float() * 6.28,
        window: E.anomaly.window, band: E.anomaly.band, time: E.anomaly.time, prog: 0, loot: scale(E.anomaly.loot, def.scale) });
    } else if (type === "derelict") {
      e.salvage = scale(E.derelict.salvage, def.scale); e.study = scale(E.derelict.study, def.scale);
      e.find = rnd.weighted(CONFIG.finds); e.exotic = Math.max(1, Math.round(CONFIG.findExotic * ex));
      e.guard = rnd.chance(E.derelict.guard);
    } else if (type === "rocks") {
      const R = E.rocks, n = Math.round(R.count + def.danger);
      e.span = R.span;
      e.damage = Math.round(R.damage * def.danger * vary() * 10) / 10;
      // Rocks spread over the field, with a way through that wanders: never a wall.
      const gap = yy(1);
      e.rocks = [];
      for (let k = 0; k < n; k++) {
        const dx = Math.round(((k + rnd.float()) / n) * R.span * 100) / 100;
        let y = yy(0.3);
        if (Math.abs(y - (gap + Math.sin(dx) * 0.8)) < 1) y += y > gap ? 1 : -1;
        e.rocks.push({ dx, y: clamp(y, -H + 0.3, H - 0.3), r: Math.round((R.r[0] + rnd.float() * (R.r[1] - R.r[0])) * 100) / 100, hit: false });
      }
    } else if (type === "drone") {
      const D = E.drone;
      Object.assign(e, { y: yy(1.2), amp: 0.9 + rnd.float() * 1.2, freq: 0.6 + rnd.float() * 0.6, ph: rnd.float() * 6.28,
        hp: Math.round(D.hp * def.danger * vary()), bolt: Math.round(D.bolt * def.danger * 10) / 10,
        every: Math.round(D.every / (1 + 0.08 * def.danger) * 100) / 100, spread: def.danger >= D.spread, loot: scale(D.loot, def.scale), fire: 1 });
      e.maxHp = e.hp;
    } else if (type === "cache") {
      e.y = yy(0.6);
      e.exotic = Math.max(1, Math.round(E.cache.exotic * ex * vary()));
      if (rnd.chance(0.15)) e.find = rnd.weighted({ blueprint: 1, relic: 1, crew: 1 });
    }
    return e;
  });
}

/** A sector of the Rift: columns of places, each linked to one or two in the next column. The last column is
 *  the far shore. Every place in a column can be reached from the one before. */
export function riftMap(seed, sector) {
  const rnd = rng(hash32(seed, sector, 5)), N = CONFIG.rift.nodes, n = CONFIG.rift.cols(sector);
  const w = {};
  for (const k in N) if (N[k].w) w[k] = N[k].w;
  const cols = [];
  for (let c = 0; c < n; c++) {
    const size = c === n - 1 ? 1 : 2 + rnd.int(2);
    cols.push(Array.from({ length: size }, () => ({ type: c === n - 1 ? "shore" : rnd.weighted(w), links: [] })));
  }
  for (let c = 0; c < n - 1; c++) {
    const a = cols[c], b = cols[c + 1];
    a.forEach((node, i) => {
      const j = Math.min(b.length - 1, Math.round((i / Math.max(1, a.length - 1)) * (b.length - 1)));
      node.links.push(j);
      if (rnd.chance(0.55)) { const k = clamp(j + (rnd.chance(0.5) ? 1 : -1), 0, b.length - 1); if (!node.links.includes(k)) node.links.push(k); }
      node.links.sort((p, q) => p - q);
    });
    b.forEach((_, j) => { if (!a.some((node) => node.links.includes(j))) { const i = Math.min(a.length - 1, Math.round((j / Math.max(1, b.length - 1)) * (a.length - 1))); a[i].links.push(j); a[i].links.sort((p, q) => p - q); } });
  }
  return cols;
}
