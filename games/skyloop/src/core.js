// Skyloop's rules: pure logic, no screen, no clock of its own (the caller passes the seconds), so Node runs it
// in tests and in the balance simulation exactly as the browser does.
//
// The apron has 12 stands. A stand holds nothing (0), a plane of tier t (t > 0) or a gift crate holding a
// plane of tier t (−t). The best planes on the apron fly the loop, as many as the airfield allows; each lap
// pays coins. Two planes of one tier dropped on each other become one of the next tier.
//
// Things that happen are pushed to `events` for the screen and the sounds to replay:
//   { type: "lap", pad, coins }        a plane finished a lap
//   { type: "buy", pad, tier, cost }   a plane bought onto a stand
//   { type: "merge", from, pad, tier } two planes became one
//   { type: "move", from, pad } / { type: "swap", a, b }
//   { type: "crate", pad, tier }       a gift crate landed
//   { type: "open", pad, tier }        a crate opened
//   { type: "takeoff", pad } / { type: "land", pad }
//   { type: "best", tier, coins }      a plane never made before
//   { type: "airfield", field }        moved on to the next airfield
//   { type: "sell", pad, tier, coins } a plane scrapped
//   { type: "turbo", on }              turbo started (true) or ran out (false)
import { CONFIG, fieldMult } from "./config.js";
import { rng } from "./rng.js";

const PADS = CONFIG.cols * CONFIG.rows;

export class Sky {
  constructor(s = {}) {
    this.coins = s.coins ?? 0;
    this.pads = Array.isArray(s.pads) && s.pads.length === PADS ? s.pads.slice() : [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
    this.best = s.best ?? Math.max(1, ...this.pads.map(Math.abs));
    this.bought = { ...(s.bought || {}) };
    this.field = s.field ?? 0;
    this.charge = s.charge ?? 0;
    this.turboLeft = s.turboLeft ?? 0;
    this.crateIn = s.crateIn ?? CONFIG.crate.first;
    this.earned = s.earned ?? 0;
    this.merges = s.merges ?? 0;
    this.rnd = rng(s.seed ?? 20261203);
    this.events = [];
    /** Pad → where on the loop its plane is (0..1). Not saved: planes spread out again on loading. */
    this.fly = new Map();
    this.syncFly(true);
  }
  toJSON() {
    return {
      coins: this.coins, pads: this.pads.slice(), best: this.best, bought: { ...this.bought }, field: this.field,
      charge: this.charge, turboLeft: this.turboLeft, crateIn: this.crateIn, earned: this.earned, merges: this.merges,
      seed: this.rnd.state,
    };
  }

  // ---- Numbers ----------------------------------------------------------------------------------------------
  get airfield() { return CONFIG.airfields[Math.min(this.field, CONFIG.airfields.length - 1)]; }
  get slots() { return this.airfield.slots; }
  get mult() { return fieldMult(this.field); }
  /** Coins one lap of a tier-t plane pays here. */
  lapValue(t) { return Math.round(CONFIG.value.base * Math.pow(CONFIG.value.growth, t - 1) * this.mult); }
  /** What the next plane of tier t costs. */
  price(t) {
    const p = CONFIG.price;
    return Math.ceil(p.base * Math.pow(p.growth, t - 1) * Math.pow(p.perBuy, this.bought[t] || 0));
  }
  /** The highest tier the shop sells. */
  get shopTop() { return Math.max(1, this.best - CONFIG.shopBack); }
  /** The tier the big Buy button offers: the highest the shop sells (lower ones are in the shop list). */
  buyTier() { return this.shopTop; }
  get speed() { return this.turboLeft > 0 ? CONFIG.turbo.speed : 1; }
  /** Coins per second at normal speed (what the HUD shows). */
  income() {
    let sum = 0;
    for (const p of this.fly.keys()) sum += this.lapValue(this.pads[p]);
    return sum / CONFIG.lap;
  }
  freePad() { return this.pads.indexOf(0); }
  get full() { return this.freePad() < 0; }
  get done() { return this.best >= CONFIG.tiers; }

  // ---- Flying: the best planes on the apron are in the air --------------------------------------------------
  /** Which stands should have their plane in the air: the highest tiers, those already flying first on a tie. */
  wantFly() {
    const list = [];
    this.pads.forEach((t, i) => { if (t > 0) list.push(i); });
    list.sort((a, b) => this.pads[b] - this.pads[a] || (this.fly.has(b) ? 1 : 0) - (this.fly.has(a) ? 1 : 0) || a - b);
    return new Set(list.slice(0, this.slots));
  }
  syncFly(quiet = false) {
    const want = this.wantFly();
    for (const p of [...this.fly.keys()]) if (!want.has(p)) { this.fly.delete(p); if (!quiet) this.events.push({ type: "land", pad: p }); }
    for (const p of want) if (!this.fly.has(p)) {
      this.fly.set(p, this.gap());
      if (!quiet) this.events.push({ type: "takeoff", pad: p });
    }
  }
  /** The middle of the widest gap between planes on the loop, so they spread out. */
  gap() {
    const ph = [...this.fly.values()].sort((a, b) => a - b);
    if (!ph.length) return 0.5;
    let at = 0, widest = -1;
    for (let i = 0; i < ph.length; i++) {
      const a = ph[i], b = i + 1 < ph.length ? ph[i + 1] : ph[0] + 1;
      if (b - a > widest) { widest = b - a; at = (a + (b - a) / 2) % 1; }
    }
    return at;
  }

  // ---- Moves ------------------------------------------------------------------------------------------------
  canBuy(t = this.buyTier()) { return t >= 1 && t <= this.shopTop && !this.full && this.coins >= this.price(t); }
  /** Buy a plane of tier t onto the first free stand. Returns the stand, or −1. */
  buy(t = this.buyTier()) {
    if (!this.canBuy(t)) return -1;
    const cost = this.price(t), pad = this.freePad();
    this.coins -= cost;
    this.bought[t] = (this.bought[t] || 0) + 1;
    this.pads[pad] = t;
    this.events.push({ type: "buy", pad, tier: t, cost });
    this.syncFly();
    return pad;
  }
  /** What dropping the plane on stand a onto stand b would do: "merge", "move", "swap" or null. */
  dropKind(a, b) {
    if (a === b || a < 0 || b < 0 || a >= PADS || b >= PADS) return null;
    const ta = this.pads[a], tb = this.pads[b];
    if (ta <= 0 || tb < 0) return null; // only planes are dragged; crates stay put until opened
    if (tb === 0) return "move";
    if (ta === tb && ta < CONFIG.tiers) return "merge";
    return "swap";
  }
  drop(a, b) {
    const kind = this.dropKind(a, b);
    if (!kind) return null;
    const fa = this.fly.get(a), fb = this.fly.get(b);
    this.fly.delete(a); this.fly.delete(b);
    if (kind === "move") {
      this.pads[b] = this.pads[a]; this.pads[a] = 0;
      if (fa != null) this.fly.set(b, fa);
      this.events.push({ type: "move", from: a, pad: b });
    } else if (kind === "swap") {
      [this.pads[a], this.pads[b]] = [this.pads[b], this.pads[a]];
      if (fa != null) this.fly.set(b, fa);
      if (fb != null) this.fly.set(a, fb);
      this.events.push({ type: "swap", a, b });
    } else {
      const t = this.pads[b] + 1;
      this.pads[a] = 0; this.pads[b] = t;
      // The merged plane keeps flying where one of the two was (the one it was dropped on first).
      if (fb != null) this.fly.set(b, fb); else if (fa != null) this.fly.set(b, fa);
      this.merges++;
      this.charge = Math.min(CONFIG.turbo.need, this.charge + 1);
      this.events.push({ type: "merge", from: a, pad: b, tier: t });
      this.reached(t);
    }
    this.syncFly();
    return kind;
  }
  /** What scrapping the plane on stand i pays back: a part of its tier's first price. */
  sellValue(i) {
    const t = this.pads[i];
    return t > 0 ? Math.floor(CONFIG.price.base * Math.pow(CONFIG.price.growth, t - 1) * CONFIG.sellBack) : 0;
  }
  /** Scrap the plane on stand i (the way out of a full apron with nothing to merge). */
  sell(i) {
    const t = this.pads[i];
    if (!(t > 0)) return 0;
    const coins = this.sellValue(i);
    this.fly.delete(i);
    this.pads[i] = 0;
    this.coins += coins;
    this.events.push({ type: "sell", pad: i, tier: t, coins });
    this.syncFly();
    return coins;
  }
  /** Open the gift crate on stand i. */
  open(i) {
    if (!(this.pads[i] < 0)) return false;
    const t = -this.pads[i];
    this.pads[i] = t;
    this.events.push({ type: "open", pad: i, tier: t });
    this.reached(t);
    this.syncFly();
    return true;
  }
  reached(t) {
    if (t <= this.best) return;
    for (let k = this.best + 1; k <= t; k++) {
      const coins = this.lapValue(k) * CONFIG.bestLaps;
      this.coins += coins; this.earned += coins;
      this.events.push({ type: "best", tier: k, coins });
    }
    this.best = t;
    this.charge = CONFIG.turbo.need;
    while (this.field < CONFIG.airfields.length - 1 && this.best >= this.airfield.goal) {
      this.field++;
      this.events.push({ type: "airfield", field: this.field });
    }
  }
  get turboReady() { return this.charge >= CONFIG.turbo.need && this.turboLeft <= 0; }
  turbo() {
    if (!this.turboReady) return false;
    this.charge = 0;
    this.turboLeft = CONFIG.turbo.secs;
    this.events.push({ type: "turbo", on: true });
    return true;
  }

  // ---- Time -------------------------------------------------------------------------------------------------
  /** Let `dt` seconds pass while the game is watched: planes fly and pay, crates land, turbo runs out.
   *  Long gaps are cut into small steps, so turbo ending halfway is counted right. */
  tick(dt) {
    while (dt > 1e-9) {
      const step = Math.min(dt, 0.25);
      dt -= step;
      const move = (step * this.speed) / CONFIG.lap;
      for (const [p, ph] of this.fly) {
        let at = ph + move;
        while (at >= 1) {
          at -= 1;
          const coins = this.lapValue(this.pads[p]);
          this.coins += coins; this.earned += coins;
          this.events.push({ type: "lap", pad: p, coins });
        }
        this.fly.set(p, at);
      }
      if (this.turboLeft > 0) {
        this.turboLeft = Math.max(0, this.turboLeft - step);
        if (this.turboLeft === 0) this.events.push({ type: "turbo", on: false });
      }
      this.crateIn -= step;
      if (this.crateIn <= 0) this.dropCrate();
    }
  }
  dropCrate() {
    const free = [];
    this.pads.forEach((t, i) => { if (t === 0) free.push(i); });
    const crates = this.pads.filter((t) => t < 0).length;
    if (!free.length || crates >= CONFIG.crate.max) { this.crateIn = 3; return; }
    const pad = free[this.rnd.int(free.length)], tier = Math.max(1, this.best - CONFIG.crate.back);
    this.pads[pad] = -tier;
    this.crateIn = CONFIG.crate.every;
    this.events.push({ type: "crate", pad, tier });
  }
  /** Seconds away (closed or in the background): pays the offline rate, nothing else moves. Returns the coins. */
  away(seconds) {
    const o = CONFIG.offline;
    if (!(seconds >= o.min)) return 0;
    const coins = Math.floor(this.income() * o.rate * Math.min(seconds, o.max));
    this.coins += coins; this.earned += coins;
    return coins;
  }
}

/** Big numbers in a few characters: 999, 1.2K, 45.6M, 7.89B, 1.00T, then aa, ab, … */
export function short(n) {
  n = Math.floor(n);
  if (n < 1000) return String(n);
  const units = ["K", "M", "B", "T"];
  let u = -1;
  while (n >= 999.5 && u < 60) { n /= 1000; u++; }
  const name = u < units.length ? units[u] : String.fromCharCode(97 + Math.floor((u - 4) / 26)) + String.fromCharCode(97 + ((u - 4) % 26));
  return (n >= 100 ? n.toFixed(0) : n >= 10 ? n.toFixed(1) : n.toFixed(2)) + name;
}
