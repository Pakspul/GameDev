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
//   { type: "chain", pad, n, coins }   the n-th merge of a quick chain paid a bonus
//   { type: "balloon", kind } / { type: "balloonGone" }   a balloon showed up / drifted off untapped
//   { type: "pop", kind, coins, tier, pad, at }           a balloon was tapped (at: where it was)
//   { type: "order", order, coins, tier, pad }            a flight order was done and paid
//   { type: "school" }                 the Flight School opened (first plane of CONFIG.season.unlock)
//   { type: "perk", id, level }        a perk bought
//   { type: "season", season, stars, weather }            a new season started
import { CONFIG, fieldMult } from "./config.js";
import { rng } from "./rng.js";

const PADS = CONFIG.cols * CONFIG.rows;
/** What flight orders can ask for. */
export const ORDER_KINDS = ["merge", "make", "laps", "crates", "turbo", "balloon", "buy"];
const PERKS = Object.fromEntries(CONFIG.perks.map((p) => [p.id, p]));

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
    // Kept from season to season.
    this.seen = Math.max(s.seen ?? 0, this.best);      // the best tier ever made, in any season
    this.season = s.season ?? 1;
    this.stars = s.stars ?? 0;                         // stars to spend
    this.starsEver = s.starsEver ?? 0;
    this.perks = { ...(s.perks || {}) };
    this.weather = s.weather ?? null;
    this.fastest = s.fastest ?? null;                  // fewest seconds from a season's start to the last plane
    this.ordersDone = s.ordersDone ?? 0;
    // This season.
    this.clock = s.clock ?? 0;                         // seconds since the season started (watched and away)
    this.orders = Array.isArray(s.orders) ? s.orders.map((o) => ({ ...o })) : [];
    this.balloonIn = s.balloonIn ?? CONFIG.balloon.first;
    this.balloon = null;                               // { kind, t, y, dir }: not saved
    this.crewIn = s.crewIn ?? this.crewEvery;
    this.chain = 0; this.chainT = 0;                   // the merge chain: not saved
    this.events = [];
    /** Pad → where on the loop its plane is (0..1). Not saved: planes spread out again on loading. */
    this.fly = new Map();
    this.syncFly(true);
    this.fillOrders();
  }
  toJSON() {
    return {
      coins: this.coins, pads: this.pads.slice(), best: this.best, bought: { ...this.bought }, field: this.field,
      charge: this.charge, turboLeft: this.turboLeft, crateIn: this.crateIn, earned: this.earned, merges: this.merges,
      seed: this.rnd.state,
      seen: this.seen, season: this.season, stars: this.stars, starsEver: this.starsEver, perks: { ...this.perks },
      weather: this.weather, fastest: this.fastest, ordersDone: this.ordersDone,
      clock: this.clock, orders: this.orders.map((o) => ({ ...o })), balloonIn: this.balloonIn, crewIn: this.crewIn,
    };
  }

  // ---- Numbers ----------------------------------------------------------------------------------------------
  /** A perk's level. */
  lv(id) { return this.perks[id] || 0; }
  /** A number from this season's weather, or `def` without one. */
  wx(key, def) { const w = this.weather && CONFIG.weather[this.weather]; return w && w[key] != null ? w[key] : def; }
  get airfield() { return CONFIG.airfields[Math.min(this.field, CONFIG.airfields.length - 1)]; }
  get slots() { return Math.min(PADS, this.airfield.slots + CONFIG.perk.wingman * this.lv("wingman")); }
  /** What every lap is multiplied by: the airfields, the Tailwind perk and the weather. */
  get mult() { return fieldMult(this.field) * (1 + CONFIG.perk.tailwind * this.lv("tailwind")) * this.wx("pay", 1); }
  /** Coins one lap of a tier-t plane pays here. */
  lapValue(t) { return Math.round(CONFIG.value.base * Math.pow(CONFIG.value.growth, t - 1) * this.mult); }
  /** What the next plane of tier t costs. */
  price(t) {
    const p = CONFIG.price;
    return Math.ceil(p.base * Math.pow(p.growth, t - 1) * Math.pow(p.perBuy, this.bought[t] || 0) *
      Math.pow(CONFIG.perk.haggle, this.lv("haggle")) * this.wx("price", 1));
  }
  /** The highest tier the shop sells. */
  get shopTop() { return Math.max(1, this.best - CONFIG.shopBack); }
  /** The tier the big Buy button offers: the highest the shop sells (lower ones are in the shop list). */
  buyTier() { return this.shopTop; }
  get speed() { return this.turboLeft > 0 ? CONFIG.turbo.speed : 1; }
  get turboSecs() { return (CONFIG.turbo.secs + CONFIG.perk.turboSecs * this.lv("turbo")) * this.wx("turboSecs", 1); }
  get crateEvery() { return Math.max(10, (CONFIG.crate.every - CONFIG.perk.crateSecs * this.lv("crates")) * this.wx("crateEvery", 1)); }
  get crateTier() { return Math.max(1, this.best - CONFIG.crate.back); }
  get luck() { return CONFIG.perk.lucky * this.lv("lucky") + this.wx("lucky", 0); }
  get offlineRate() { return CONFIG.offline.rate + CONFIG.perk.night * this.lv("night"); }
  /** Seconds between the ground crew's jobs (0: no crew yet). */
  get crewEvery() { return CONFIG.perk.crew[Math.min(this.lv("crew"), CONFIG.perk.crew.length - 1)] || 0; }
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
    this.progress("buy");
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
  /** Drop the plane on stand a onto stand b. `crew`: the ground crew did it (no chain). */
  drop(a, b, crew = false) {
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
      let t = this.pads[b] + 1;
      // A lucky merge skips a tier.
      const lucky = t < CONFIG.tiers && this.luck > 0 && this.rnd.chance(this.luck);
      if (lucky) t++;
      this.pads[a] = 0; this.pads[b] = t;
      // The merged plane keeps flying where one of the two was (the one it was dropped on first).
      if (fb != null) this.fly.set(b, fb); else if (fa != null) this.fly.set(b, fa);
      this.merges++;
      this.charge = Math.min(CONFIG.turbo.need, this.charge + 1);
      this.events.push({ type: "merge", from: a, pad: b, tier: t, lucky, crew });
      if (!crew) this.chained(b, t);
      this.reached(t);
      this.progress("merge");
      this.progress("make", 1, t);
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
    this.progress("crates");
    return true;
  }
  /** Merge chains: quick merges in a row pay a bonus from the `from`-th on. */
  chained(pad, t) {
    const c = CONFIG.chain;
    this.chain = this.chainT > 0 ? this.chain + 1 : 1;
    this.chainT = c.gap;
    if (this.chain < c.from) return;
    const coins = Math.round(this.lapValue(t) * c.laps * Math.min(c.cap, this.chain - c.from + 1));
    this.coins += coins; this.earned += coins;
    this.events.push({ type: "chain", pad, n: this.chain, coins });
  }
  reached(t) {
    if (t <= this.best) return;
    const wasOpen = this.seasonOpen;
    for (let k = this.best + 1; k <= t; k++) {
      const coins = this.lapValue(k) * CONFIG.bestLaps;
      this.coins += coins; this.earned += coins;
      const first = k > this.seen;
      this.seen = Math.max(this.seen, k);
      const e = { type: "best", tier: k, coins, first };
      if (k === CONFIG.tiers) { e.time = this.clock; if (this.fastest == null || this.clock < this.fastest) { this.fastest = this.clock; e.record = true; } }
      this.events.push(e);
    }
    this.best = t;
    this.charge = CONFIG.turbo.need;
    while (this.field < CONFIG.airfields.length - 1 && this.best >= this.airfield.goal) {
      this.field++;
      this.events.push({ type: "airfield", field: this.field });
    }
    if (!wasOpen && this.seasonOpen) this.events.push({ type: "school" });
    this.fillOrders();
  }
  get turboReady() { return this.charge >= CONFIG.turbo.need && this.turboLeft <= 0; }
  turbo() {
    if (!this.turboReady) return false;
    this.charge = 0;
    this.turboLeft = this.turboSecs;
    this.events.push({ type: "turbo", on: true });
    this.progress("turbo");
    return true;
  }

  // ---- Flight orders: three small goals at a time -----------------------------------------------------------
  fillOrders() {
    const o = CONFIG.orders;
    if (this.best < o.unlock) return;
    while (this.orders.length < o.count) this.orders.push(this.newOrder());
  }
  /** A new order, of a kind not already on the board (nor `not`). */
  newOrder(not) {
    const R = this.rnd, have = new Set(this.orders.map((o) => o.k));
    if (not) have.add(not);
    const kinds = ORDER_KINDS.filter((k) => !have.has(k) && !(k === "balloon" && this.best < CONFIG.balloon.unlock));
    const k = R.pick(kinds.length ? kinds : ORDER_KINDS);
    const o = { k, n: 0, need: 1, crate: R.chance(CONFIG.orders.crateChance) };
    if (k === "merge") o.need = 15 + 5 * R.int(4);
    else if (k === "make") { o.tier = Math.max(2, Math.min(CONFIG.tiers, this.best - 1)); o.need = 2; }
    else if (k === "laps") o.need = 10 * Math.round((this.slots * (20 + R.int(20))) / 10);
    else if (k === "crates") o.need = 3;
    else if (k === "turbo") o.need = 2;
    else if (k === "balloon") o.need = 2 + R.int(2);
    else if (k === "buy") o.need = 10 + 2 * R.int(5);
    return o;
  }
  /** Something an order might count happened. */
  progress(kind, n = 1, tier = 0) {
    for (let i = 0; i < this.orders.length; i++) {
      const o = this.orders[i];
      if (o.k !== kind || (kind === "make" && tier < o.tier)) continue;
      o.n = Math.min(o.need, o.n + n);
      if (o.n >= o.need) this.completeOrder(i);
    }
  }
  completeOrder(i) {
    const o = this.orders[i], c = CONFIG.orders;
    const e = { type: "order", order: { ...o }, coins: 0, tier: 0, pad: -1 };
    const pad = o.crate ? this.freePad() : -1;
    if (pad >= 0) {
      e.tier = Math.max(1, this.best - c.crateBack);
      e.pad = pad;
      this.pads[pad] = -e.tier;
    } else {
      e.coins = Math.round(Math.max(this.income() * c.coinSecs, c.floor));
      this.coins += e.coins; this.earned += e.coins;
    }
    this.ordersDone++;
    this.orders[i] = this.newOrder(o.k);
    this.events.push(e);
  }

  // ---- Balloons ---------------------------------------------------------------------------------------------
  spawnBalloon() {
    const R = this.rnd, b = CONFIG.balloon;
    let kind = R.weighted(b.kinds);
    if (kind === "crate" && this.full) kind = "coins";
    if (kind === "turbo" && (this.turboReady || this.turboLeft > 0)) kind = "coins";
    this.balloon = { kind, t: 0, y: 0.18 + R.float() * 0.6, dir: R.chance(0.5) ? 1 : -1 };
    this.balloonIn = (b.every[0] + R.float() * (b.every[1] - b.every[0])) * this.wx("balloonEvery", 1);
    this.events.push({ type: "balloon", kind });
  }
  /** Tap the balloon: what's in it is yours. */
  pop() {
    const bl = this.balloon, b = CONFIG.balloon;
    if (!bl) return null;
    this.balloon = null;
    const e = { type: "pop", kind: bl.kind, coins: 0, tier: 0, pad: -1, at: { ...bl } };
    if (bl.kind === "turbo") this.charge = CONFIG.turbo.need;
    else if (bl.kind === "crate" && !this.full) {
      e.tier = Math.max(1, this.best - b.crateBack);
      e.pad = this.freePad();
      this.pads[e.pad] = -e.tier;
    } else {
      e.kind = "coins";
      e.coins = Math.round(Math.max(this.income() * b.coinSecs, b.floor) * this.wx("balloonPay", 1));
      this.coins += e.coins; this.earned += e.coins;
    }
    this.events.push(e);
    this.progress("balloon");
    return e;
  }

  // ---- The ground crew (a perk): opens crates and merges pairs by itself -----------------------------------
  crewJob() {
    const c = this.pads.findIndex((t) => t < 0);
    if (c >= 0) { this.open(c); return true; }
    const order = this.pads.map((t, i) => i).filter((i) => this.pads[i] > 0).sort((a, b) => this.pads[b] - this.pads[a] || a - b);
    for (let x = 0; x < order.length; x++)
      for (let y = x + 1; y < order.length; y++)
        if (this.dropKind(order[y], order[x]) === "merge") { this.drop(order[y], order[x], true); return true; }
    return false;
  }

  // ---- Seasons and the Flight School ------------------------------------------------------------------------
  get seasonOpen() { return this.seen >= CONFIG.season.unlock || this.season > 1; }
  /** Stars a plane of tier t is worth when a season ends. */
  starsFor(t) { return t >= CONFIG.season.from ? t - CONFIG.season.from + 1 : 0; }
  /** Stars the apron is worth now. */
  get starsPending() { let n = 0; for (const t of this.pads) if (t > 0) n += this.starsFor(t); return n; }
  perkCost(id) {
    const p = PERKS[id];
    const L = this.lv(id);
    return !p || L >= p.max ? Infinity : Math.round(p.cost * Math.pow(p.grow, L));
  }
  canPerk(id) { return this.seasonOpen && this.stars >= this.perkCost(id); }
  buyPerk(id) {
    if (!this.canPerk(id)) return false;
    this.stars -= this.perkCost(id);
    this.perks[id] = this.lv(id) + 1;
    if (id === "crew") this.crewIn = Math.min(this.crewIn, this.crewEvery) || this.crewEvery;
    // Head start bought before the season really began (no merge, nothing bought): it counts for this one.
    if (id === "headstart" && this.merges === 0 && !Object.keys(this.bought).length && this.pads.every((t) => t >= 0 && t <= this.best)) this.startSeason();
    this.events.push({ type: "perk", id, level: this.perks[id] });
    this.syncFly();
    return true;
  }
  /** Bank the apron's stars and start the next season: apron, coins and airfields reset, perks stay. */
  newSeason() {
    if (!this.seasonOpen) return 0;
    const got = this.starsPending;
    this.stars += got; this.starsEver += got;
    this.season++;
    this.weather = this.rnd.pick(Object.keys(CONFIG.weather).filter((w) => w !== this.weather));
    this.startSeason();
    this.events.push({ type: "season", season: this.season, stars: got, weather: this.weather });
    return got;
  }
  /** The start of a season: two planes (better ones with Head start), enough coins to buy one more. */
  startSeason() {
    const h = Math.min(CONFIG.tiers - 1, 1 + CONFIG.perk.headstart * this.lv("headstart"));
    this.pads = Array(PADS).fill(0);
    this.pads[0] = this.pads[1] = h;
    this.best = h; this.seen = Math.max(this.seen, h);
    this.bought = {};
    this.field = 0;
    while (this.field < CONFIG.airfields.length - 1 && h >= this.airfield.goal) this.field++;
    this.charge = 0; this.turboLeft = 0;
    this.crateIn = CONFIG.crate.first; this.balloonIn = CONFIG.balloon.first; this.balloon = null;
    this.crewIn = this.crewEvery;
    this.chain = 0; this.chainT = 0;
    this.earned = 0; this.merges = 0; this.clock = 0;
    this.orders = [];
    this.fly.clear();
    this.syncFly(true);
    this.coins = h === 1 ? 50 : 2 * this.price(this.buyTier());
    this.fillOrders();
  }

  // ---- Time -------------------------------------------------------------------------------------------------
  /** Let `dt` seconds pass while the game is watched: planes fly and pay, crates land, turbo runs out.
   *  Long gaps are cut into small steps, so turbo ending halfway is counted right. */
  tick(dt) {
    while (dt > 1e-9) {
      const step = Math.min(dt, 0.25);
      dt -= step;
      this.clock += step;
      const move = (step * this.speed) / CONFIG.lap;
      let laps = 0;
      for (const [p, ph] of this.fly) {
        let at = ph + move;
        while (at >= 1) {
          at -= 1;
          const coins = this.lapValue(this.pads[p]);
          this.coins += coins; this.earned += coins;
          this.events.push({ type: "lap", pad: p, coins });
          laps++;
        }
        this.fly.set(p, at);
      }
      if (laps) this.progress("laps", laps);
      if (this.turboLeft > 0) {
        this.turboLeft = Math.max(0, this.turboLeft - step);
        if (this.turboLeft === 0) this.events.push({ type: "turbo", on: false });
      }
      if (this.chainT > 0) this.chainT = Math.max(0, this.chainT - step);
      this.crateIn -= step;
      if (this.crateIn <= 0) this.dropCrate();
      if (this.balloon) {
        this.balloon.t += step;
        if (this.balloon.t >= CONFIG.balloon.life) { this.balloon = null; this.events.push({ type: "balloonGone" }); }
      } else if (this.best >= CONFIG.balloon.unlock) {
        this.balloonIn -= step;
        if (this.balloonIn <= 0) this.spawnBalloon();
      }
      if (this.crewEvery > 0) {
        this.crewIn -= step;
        if (this.crewIn <= 0) { this.crewIn = this.crewEvery; this.crewJob(); }
      }
    }
  }
  dropCrate() {
    const free = [];
    this.pads.forEach((t, i) => { if (t === 0) free.push(i); });
    const crates = this.pads.filter((t) => t < 0).length;
    if (!free.length || crates >= CONFIG.crate.max) { this.crateIn = 3; return; }
    const pad = free[this.rnd.int(free.length)], tier = this.crateTier;
    this.pads[pad] = -tier;
    this.crateIn = this.crateEvery;
    this.events.push({ type: "crate", pad, tier });
  }
  /** Seconds away (closed or in the background): pays the offline rate, nothing else moves. Returns the coins. */
  away(seconds) {
    const o = CONFIG.offline;
    if (!(seconds >= o.min)) return 0;
    this.clock += seconds;
    const coins = Math.floor(this.income() * this.offlineRate * Math.min(seconds, o.max));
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
