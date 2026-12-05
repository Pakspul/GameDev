// One expedition: the scout flies a route from left to right and meets what's on it. Pure logic, no clock of its
// own, so the autoplayer and the tests run it in Node.
//
// Encounters, in the order the route lays them out (CONFIG.routes[id], numbers in CONFIG.encounters):
//   debris     picked up in passing: ore, sometimes alloy
//   anomaly    scannable while the ship is within `window` units of it: tap Scan for data, or it's gone
//              (with the Auto-scan research the ship scans by itself)
//   derelict   the ship stops: salvage it (alloy) or study it (data). No timer: take your time.
//   rocks      a swarm `span` units long: damage while the ship is inside. Brace takes most of it.
//   drone      the ship stops and fights: its laser against the drone's hull, the drone's fire against the
//              ship's shield, then hull. Brace helps here too. A destroyed drone leaves alloy.
//   log        a message from long ago (strings "log.<route>"): the story
// Cargo has room for `cargo` units in all; what doesn't fit is left behind. Hull at 0: the ship jumps home and
// keeps half its cargo. Retreat (any time): it turns back with all of it.
//
// Events for the screen and the sounds: { type: "loot"|"full"|"scan"|"miss"|"hit"|"brace"|"stop"|"fight"|
// "kill"|"log"|"choose"|"done", … }.
import { CONFIG } from "./config.js";
import { rng } from "./rng.js";

export class Expedition {
  constructor({ route, stats, seed = 1, first = false, auto = false, story = first }) {
    this.route = route;
    this.stats = { ...stats };
    this.seed = seed >>> 0;
    this.first = first;
    this.auto = auto;
    this.story = story;
    this.x = 0;
    this.hull = stats.hull;
    this.shield = stats.shield;
    this.cargo = {};
    this.phase = "fly";      // fly | fight | choice | done
    this.result = null;      // arrived | wrecked | retreat
    this.cur = -1;           // the encounter the ship has stopped at
    this.braceLeft = 0;
    this.braceCd = 0;
    this.sinceHit = 99;
    this.logs = [];
    this.time = 0;
    this.enc = generate(route, this.seed, first, story);
    this.events = [];
  }
  static fromJSON(o) {
    const e = new Expedition({ route: o.route, stats: o.stats, seed: o.seed, first: o.first, auto: o.auto, story: o.story ?? o.first });
    Object.assign(e, { x: o.x, hull: o.hull, shield: o.shield, cargo: { ...o.cargo }, phase: o.phase, result: o.result, cur: o.cur, logs: [...o.logs], time: o.time ?? 0 });
    if (Array.isArray(o.state)) o.state.forEach((st, i) => { if (e.enc[i]) Object.assign(e.enc[i], st); });
    return e;
  }
  toJSON() {
    return {
      route: this.route, stats: { ...this.stats }, seed: this.seed, first: this.first, auto: this.auto, story: this.story,
      x: this.x, hull: this.hull, shield: this.shield, cargo: { ...this.cargo }, phase: this.phase, result: this.result,
      cur: this.cur, logs: [...this.logs], time: this.time,
      state: this.enc.map((e) => ({ done: e.done, hp: e.hp, scanned: e.scanned, near: e.near })),
    };
  }

  get def() { return CONFIG.routes[this.route]; }
  get length() { return this.def.length; }
  get used() { let n = 0; for (const r in this.cargo) n += this.cargo[r]; return n; }
  get braceReady() { return this.braceCd <= 0 && this.phase !== "done"; }
  /** The anomaly the ship can scan right now, if any. */
  scanTarget() {
    for (const e of this.enc) if (e.type === "anomaly" && !e.done && Math.abs(this.x - e.x) <= e.window) return e;
    return null;
  }
  /** Rocks the ship is in, or will be within `ahead` units. */
  rocksNear(ahead = 0) {
    return this.enc.some((e) => e.type === "rocks" && this.x + ahead >= e.x && this.x <= e.x + e.span);
  }
  /** The next encounter ahead of the ship (for the screen's distance readout). */
  next() { return this.enc.find((e) => !e.done && e.x + (e.span || 0) >= this.x) || null; }

  // ---- Time passing ----------------------------------------------------------------------------------------------
  tick(dt) {
    if (this.phase === "done" || this.phase === "choice" || dt <= 0) return;
    this.time += dt;
    if (this.braceLeft > 0) this.braceLeft = Math.max(0, this.braceLeft - dt);
    if (this.braceCd > 0) this.braceCd = Math.max(0, this.braceCd - dt);
    this.sinceHit += dt;
    if (this.sinceHit > CONFIG.ship.regenDelay) this.shield = Math.min(this.stats.shield, this.shield + this.stats.regen * dt);

    if (this.phase === "fight") {
      const d = this.enc[this.cur];
      d.hp -= this.stats.laser * dt;
      this.damage(d.dps * dt);
      if (this.phase === "done") return;
      if (d.hp <= 0) {
        d.done = true;
        this.events.push({ type: "kill", i: this.cur });
        this.take(d.loot);
        this.phase = "fly";
        this.cur = -1;
      }
      return;
    }

    const x0 = this.x, x1 = Math.min(this.length, x0 + this.stats.speed * dt);
    for (let i = 0; i < this.enc.length; i++) {
      const e = this.enc[i];
      if (e.done) continue;
      if (e.type === "rocks") {
        const a = Math.max(x0, e.x), b = Math.min(x1, e.x + e.span);
        if (b > a) { this.damage((e.damage * (b - a)) / e.span); if (this.phase === "done") return; }
        if (x1 >= e.x + e.span) e.done = true;
        continue;
      }
      if (e.type === "anomaly") {
        if (!e.near && x1 >= e.x - e.window) {
          e.near = true;
          this.events.push({ type: "near", i });
          if (this.auto) { this.x = x1; this.scan(); this.x = x0; }
        }
        if (!e.done && x1 > e.x + e.window) { e.done = true; this.events.push({ type: "miss", i }); }
        continue;
      }
      if (x1 < e.x) continue;
      if (e.type === "debris") { e.done = true; this.take(e.loot, i); }
      else if (e.type === "log") { e.done = true; this.logs.push(this.route); this.events.push({ type: "log", i, id: this.route }); }
      else if (e.type === "derelict") {
        this.x = e.x; this.phase = "choice"; this.cur = i;
        this.events.push({ type: "stop", i });
        return;
      } else if (e.type === "drone") {
        this.x = e.x; this.phase = "fight"; this.cur = i;
        this.events.push({ type: "fight", i });
        return;
      }
    }
    this.x = x1;
    if (this.x >= this.length) this.finish("arrived");
  }

  // ---- What the player does --------------------------------------------------------------------------------------
  brace() {
    if (!this.braceReady) return false;
    const b = CONFIG.ship.brace;
    this.braceLeft = b.secs;
    this.braceCd = b.cooldown;
    this.events.push({ type: "brace" });
    return true;
  }
  scan() {
    const e = this.scanTarget();
    if (!e || this.phase === "done") return false;
    e.done = true; e.scanned = true;
    this.events.push({ type: "scan", i: this.enc.indexOf(e) });
    this.take(e.loot);
    return true;
  }
  /** At a derelict: "salvage" (alloy) or "study" (data). */
  choose(how) {
    if (this.phase !== "choice") return false;
    const e = this.enc[this.cur];
    e.done = true;
    this.events.push({ type: "choose", i: this.cur, how });
    this.take(how === "study" ? e.study : e.salvage, this.cur);
    this.phase = "fly";
    this.cur = -1;
    return true;
  }
  retreat() {
    if (this.phase === "done") return false;
    this.finish("retreat");
    return true;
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
    let free = this.stats.cargo - this.used, lost = 0;
    const got = {};
    for (const r in loot) {
      const n = Math.min(loot[r], Math.max(0, free));
      lost += loot[r] - n;
      if (n > 0) { this.cargo[r] = (this.cargo[r] || 0) + n; got[r] = n; free -= n; }
    }
    this.events.push({ type: "loot", i, got });
    if (lost > 0) this.events.push({ type: "full", lost });
  }
  finish(result) {
    this.phase = "done";
    this.result = result;
    this.events.push({ type: "done", result });
  }
}

/** The encounters of one run: the route's fixed first run, or a seeded mix. A route's story message comes
 *  back on every run until it has been found (`story`). Loot and harm are scaled here. */
export function generate(route, seed, first, story = first) {
  const R = CONFIG.routes[route], E = CONFIG.encounters, rnd = rng(seed);
  const types = first ? R.first.slice() : Array.from({ length: R.count }, () => rnd.weighted(R.mix));
  if (!first && story) types[Math.floor(types.length * R.first.indexOf("log") / R.first.length)] = "log";
  const lead = CONFIG.gap.lead, room = R.length - lead - 6, step = room / types.length;
  const vary = () => 0.8 + rnd.float() * 0.4;
  const scale = (o, k) => Object.fromEntries(Object.entries(o).map(([r, n]) => [r, Math.max(1, Math.round(n * k * vary()))]));
  return types.map((type, i) => {
    const x = Math.round((lead + i * step + rnd.float() * step * 0.4) * 10) / 10;
    const e = { type, x, done: false };
    if (type === "debris") {
      e.loot = scale(E.debris.loot, R.scale);
      if (rnd.chance(E.debris.extraChance)) Object.assign(e.loot, scale(E.debris.extra, R.scale));
    } else if (type === "anomaly") { e.window = E.anomaly.window; e.loot = scale(E.anomaly.loot, R.scale); }
    else if (type === "derelict") { e.salvage = scale(E.derelict.salvage, R.scale); e.study = scale(E.derelict.study, R.scale); }
    else if (type === "rocks") { e.span = E.rocks.span; e.damage = Math.round(E.rocks.damage * R.danger * vary()); }
    else if (type === "drone") { e.hp = Math.round(E.drone.hp * R.danger * vary()); e.maxHp = e.hp; e.dps = Math.round(E.drone.dps * R.danger * 10) / 10; e.loot = scale(E.drone.loot, R.scale); }
    return e;
  });
}
