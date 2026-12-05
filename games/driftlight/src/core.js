// Driftlight's rules: pure logic, no screen, no clock of its own (the caller passes the seconds), so Node runs it
// in tests and in the balance simulation exactly as the browser does.
//
// The world: stocks of resources, the systems you hold and the bodies in them, buildings on those bodies (each
// with a level), research done, the scout ship and its upgrades, and the routes you've charted.
// There is nothing to place: every body can hold one of each building that suits it (a mine on rock, a drill on
// ice), and the choice is only what to grow. There are no belts and no routes to draw either: everything every
// building makes goes into one shared stock, and every building takes from it. Power is a budget: solar arrays make it, refineries, labs and the like use it,
// and when there isn't enough every user of power runs at the same reduced speed.
//
// Things that happen are pushed to `events` for the screen and the sounds:
//   { type: "tap", ore }                      a tap on Mine
//   { type: "unfold", id }                    something new appeared (a body, a building, a tab; strings "unfold.<id>")
//   { type: "build"|"upgrade"|"toggle", site, b, lvl }
//   { type: "milestone", site, b, lvl }       a building reached a level that doubles its output
//   { type: "research", id }                  research done
//   { type: "repair" } / { type: "shipup", k, lvl }
//   { type: "launch", route } / { type: "return", route, result, cargo, chart }
//   { type: "claim", sys }                    an outpost built: the system is yours
//   { type: "finale" }                        the end of this part of the story (the archive at Gloam)
import { CONFIG, milestoneMult, priceAt } from "./config.js";
import { Expedition } from "./expedition.js";

const RES = CONFIG.resources;
const zero = () => Object.fromEntries(RES.map((r) => [r, 0]));

/** Things the story reveals, in order, and when. Each is a flag; strings.js has a log line "unfold.<id>". */
export const UNFOLD = [
  { id: "rime", when: (w) => w.total.ore >= 25 },
  { id: "b:drill", when: (w) => w.has("rime") },
  { id: "b:refinery", when: (w) => w.total.ice >= 15 && w.total.ore >= 150 },
  { id: "b:solar", when: (w) => w.has("b:refinery") },
  { id: "b:lab", when: (w) => w.count("refinery") > 0 },
  { id: "tab:research", when: (w) => w.total.data > 0 },
  { id: "tab:ship", when: (w) => w.total.alloy >= 5 },
  { id: "tab:map", when: (w) => w.ship.repaired },
];

export class World {
  constructor(s = {}) {
    this.res = { ...zero(), ...(s.res || {}) };
    this.total = { ...zero(), ...(s.total || {}) };
    this.flags = new Set(s.flags || []);
    this.done = new Set(s.research || []);
    this.claimed = new Set(s.claimed || [CONFIG.home]);
    this.charted = new Set(s.charted || []);
    this.sites = {};
    for (const k in s.sites || {}) { this.sites[k] = {}; for (const b in s.sites[k]) this.sites[k][b] = { ...s.sites[k][b] }; }
    this.ship = { repaired: !!s.ship?.repaired, up: { ...(s.ship?.up || {}) } };
    this.runs = { ...(s.runs || {}) };
    this.time = s.time ?? 0;
    this.taps = s.taps ?? 0;
    this.seed = s.seed ?? 20261205;
    this.exp = s.exp ? Expedition.fromJSON(s.exp) : null;
    this.events = [];
    /** Net change per second of each resource, smoothed (what the HUD shows). Not saved. */
    this.rate = zero();
    this.power = { supply: 0, demand: 0, f: 1 };
    this.unfold();
    this.events.length = 0;
    this.measurePower();
  }
  toJSON() {
    return {
      res: { ...this.res }, total: { ...this.total }, flags: [...this.flags], research: [...this.done],
      claimed: [...this.claimed], charted: [...this.charted],
      sites: Object.fromEntries(Object.entries(this.sites).map(([k, v]) => [k, Object.fromEntries(Object.entries(v).map(([b, x]) => [b, { ...x, spent: { ...x.spent } }]))])),
      ship: { repaired: this.ship.repaired, up: { ...this.ship.up } }, runs: { ...this.runs },
      time: this.time, taps: this.taps, seed: this.seed, exp: this.exp ? this.exp.toJSON() : null,
    };
  }

  // ---- What is known -------------------------------------------------------------------------------------------
  /** A research done or a flag set (flags: unfolded things, "repair", "charted", "claimed", "archive"). */
  has(id) { return this.done.has(id) || this.flags.has(id); }
  /** Bodies of a system you can see and build on. */
  bodies(sys) {
    const S = CONFIG.systems[sys];
    if (!S || !this.claimed.has(sys)) return [];
    return S.bodies.filter((b) => !b.needs || this.has(b.needs));
  }
  /** Bodies of a system you'll see later (drawn as a faint question mark: the horizon). */
  hiddenBodies(sys) {
    const S = CONFIG.systems[sys];
    if (!S || !this.claimed.has(sys)) return [];
    return S.bodies.filter((b) => b.needs && !this.has(b.needs));
  }
  body(site) {
    const [sys, id] = site.split("/");
    return CONFIG.systems[sys]?.bodies.find((b) => b.id === id) || null;
  }
  /** The buildings on a body: { mine: { lvl, on, spent }, … } (only those built). */
  at(site) { return this.sites[site] || (this.sites[site] = {}); }
  /** Can building `b` be built at all yet (research, or revealed by the story)? */
  known(b) {
    const d = CONFIG.buildings[b];
    if (!d.needs) return true;
    return d.needs === "reveal" ? this.flags.has("b:" + b) : this.has(d.needs);
  }
  /** Buildings that fit on this body, known or not. */
  fits(site) {
    const kind = this.body(site)?.kind;
    return Object.keys(CONFIG.buildings).filter((b) => CONFIG.buildings[b].on.includes(kind));
  }
  count(b) {
    let n = 0;
    for (const k in this.sites) if (this.sites[k][b]) n++;
    return n;
  }
  /** Every building in a system you hold: { site, sys, b, s }. */
  *each() {
    for (const site in this.sites) {
      const sys = site.split("/")[0];
      if (!this.claimed.has(sys)) continue;
      for (const b in this.sites[site]) yield { site, sys, b, s: this.sites[site][b] };
    }
  }

  // ---- Numbers ---------------------------------------------------------------------------------------------------
  /** The multiplier on building `b`'s output from research. */
  researchMult(b) {
    let m = 1;
    for (const id of this.done) { const e = CONFIG.effects[id]; if (e?.mult?.[b]) m *= e.mult[b]; }
    return m;
  }
  useMult(b) {
    let m = 1;
    for (const id of this.done) { const e = CONFIG.effects[id]; if (e?.useMult?.[b]) m *= e.useMult[b]; }
    return m;
  }
  /** What one building makes per second at full power: { ore: …, … } (or { power } for solar). */
  output(site, b, s) {
    const d = CONFIG.buildings[b], sys = site.split("/")[0], S = CONFIG.systems[sys], body = this.body(site);
    const k = s.lvl * milestoneMult(s.lvl) * this.researchMult(b);
    if (d.supply) return { power: d.supply * k * S.solar };
    const out = {};
    for (const r in d.make || {}) out[r] = d.make[r] * k * (body.mod?.[r] ?? 1) * (S.trait?.[r] ?? 1);
    return out;
  }
  /** What one converter takes per second at full power. */
  input(b, s) {
    const d = CONFIG.buildings[b], out = {};
    for (const r in d.use || {}) out[r] = d.use[r] * s.lvl * milestoneMult(s.lvl) * this.researchMult(b) * this.useMult(b);
    return out;
  }
  powerUse(b, s) { return (CONFIG.buildings[b].power || 0) * s.lvl; }
  measurePower() {
    let supply = 0, demand = 0;
    for (const { site, b, s } of this.each()) {
      if (!s.on) continue;
      if (CONFIG.buildings[b].supply) supply += this.output(site, b, s).power;
      else demand += this.powerUse(b, s);
    }
    this.power = { supply, demand, f: demand > 0 ? Math.min(1, supply / demand) : 1 };
    return this.power;
  }
  /** What the next level of building `b` on `site` costs (level 1 if it isn't built yet). */
  cost(site, b) { const d = CONFIG.buildings[b]; return priceAt(d.cost, d.growth, (this.at(site)[b]?.lvl || 0) + 1); }
  canPay(cost) { for (const r in cost) if ((this.res[r] ?? 0) < cost[r]) return false; return true; }
  pay(cost) { for (const r in cost) this.res[r] -= cost[r]; }
  gain(r, n) { this.res[r] += n; this.total[r] += n; }

  // ---- Time passing ----------------------------------------------------------------------------------------------
  /** `dt` seconds pass, at `k` of full speed (1 while the game is open, CONFIG.away.rate while away). */
  tick(dt, k = 1) {
    if (dt <= 0) return;
    if (k === 1) this.time += dt;
    const before = { ...this.res };
    const { f } = this.measurePower();
    const step = dt * k;
    // Makers first (mines, drills, labs, skimmers), then converters take from the stock they filled.
    const conv = [];
    for (const { site, b, s } of this.each()) {
      if (!s.on) continue;
      const d = CONFIG.buildings[b];
      if (d.supply) continue;
      if (d.use) { conv.push({ site, b, s }); continue; }
      const p = d.power ? f : 1, out = this.output(site, b, s);
      for (const r in out) this.gain(r, out[r] * p * step);
    }
    for (const { site, b, s } of conv) {
      const need = this.input(b, s), out = this.output(site, b, s);
      let part = f;
      for (const r in need) part = Math.min(part, need[r] * step > 0 ? this.res[r] / (need[r] * step) : 1);
      part = Math.max(0, Math.min(f, part));
      if (part <= 0) continue;
      for (const r in need) this.res[r] -= need[r] * step * part;
      for (const r in out) this.gain(r, out[r] * step * part);
    }
    // Survey drones fly every charted route.
    if (this.done.has("drones")) for (const id of this.charted) {
      const sv = CONFIG.routes[id].survey;
      for (const r in sv) this.gain(r, sv[r] * step);
    }
    if (k === 1) {
      const a = 1 - Math.exp(-dt / 1.5);
      for (const r of RES) this.rate[r] += ((this.res[r] - before[r]) / dt - this.rate[r]) * a;
    }
    this.unfold();
  }
  /** Time away: `seconds` pass at the away rate (capped at a day). Returns what came in. */
  away(seconds) {
    const sec = Math.min(Math.max(0, seconds), CONFIG.away.max);
    const before = { ...this.res };
    const n = Math.min(2880, Math.max(1, Math.ceil(sec / 30)));
    for (let i = 0; i < n; i++) this.tick(sec / n, CONFIG.away.rate);
    const got = {};
    for (const r of RES) if (this.res[r] - before[r] > 0.5) got[r] = this.res[r] - before[r];
    return { seconds: sec, got };
  }
  /** Reveal what the story has reached. */
  unfold() {
    for (const u of UNFOLD) if (!this.flags.has(u.id) && u.when(this)) {
      this.flags.add(u.id);
      this.events.push({ type: "unfold", id: u.id });
    }
  }

  // ---- Doing things ----------------------------------------------------------------------------------------------
  tapMine() {
    const n = CONFIG.tap.ore;
    this.gain("ore", n);
    this.taps++;
    this.events.push({ type: "tap", ore: n });
    this.unfold();
  }
  /** Can building `b` be built on, or grown one level at, this body now? */
  canGrow(site, b) {
    const sys = site.split("/")[0], body = this.body(site);
    return !!body && this.bodies(sys).includes(body) && this.known(b) && CONFIG.buildings[b].on.includes(body.kind) &&
      this.canPay(this.cost(site, b));
  }
  /** Build it (level 1) or grow it one level. */
  grow(site, b) {
    if (!this.canGrow(site, b)) return false;
    const cost = this.cost(site, b), here = this.at(site);
    this.pay(cost);
    if (!here[b]) here[b] = { lvl: 0, on: true, spent: {} };
    const s = here[b];
    s.lvl++;
    for (const r in cost) s.spent[r] = (s.spent[r] || 0) + cost[r];
    this.events.push({ type: s.lvl === 1 ? "build" : "upgrade", site, b, lvl: s.lvl });
    if (CONFIG.milestones.includes(s.lvl)) this.events.push({ type: "milestone", site, b, lvl: s.lvl });
    this.measurePower();
    this.unfold();
    return true;
  }
  /** Switch a building that takes something (power, ore, ice) off or on again. */
  toggle(site, b) {
    const s = this.at(site)[b];
    if (!s || CONFIG.buildings[b].supply) return false;
    s.on = !s.on;
    this.events.push({ type: "toggle", site, b, on: s.on });
    this.measurePower();
    return true;
  }

  // ---- Research --------------------------------------------------------------------------------------------------
  research(id) { return CONFIG.research.find((r) => r.id === id); }
  /** Research you can see: offered ones (buyable when you can pay), and locked ones whose way in has started. */
  researchList() {
    const out = [];
    // Locked research shows once each thing it waits for is done or on offer itself: the next step, glimpsed.
    const ready = (r) => r.after.every((a) => this.has(a));
    const near = (a) => this.has(a) || (this.research(a) && !this.research(a).teaser && ready(this.research(a)));
    for (const r of CONFIG.research) {
      if (this.done.has(r.id)) continue;
      if (ready(r)) out.push({ r, state: r.teaser ? "teaser" : "open" });
      else if (r.after.every(near)) out.push({ r, state: "locked" });
    }
    return out;
  }
  canResearch(id) {
    const r = this.research(id);
    return !!r && !r.teaser && !this.done.has(id) && r.after.every((a) => this.has(a)) && this.canPay(r.cost);
  }
  learn(id) {
    if (!this.canResearch(id)) return false;
    this.pay(this.research(id).cost);
    this.done.add(id);
    this.events.push({ type: "research", id });
    for (const sys of this.claimed) for (const b of CONFIG.systems[sys].bodies) if (b.needs === id) this.events.push({ type: "unfold", id: "body:" + b.id });
    for (const b in CONFIG.buildings) if (CONFIG.buildings[b].needs === id) this.events.push({ type: "unfold", id: "b:" + b });
    this.measurePower();
    this.unfold();
    return true;
  }

  // ---- The ship --------------------------------------------------------------------------------------------------
  repair() {
    if (this.ship.repaired || !this.canPay(CONFIG.ship.repair)) return false;
    this.pay(CONFIG.ship.repair);
    this.ship.repaired = true;
    this.flags.add("repair");
    this.events.push({ type: "repair" });
    this.unfold();
    return true;
  }
  shipLevel(k) { return this.ship.up[k] || 0; }
  shipCost(k) { const u = CONFIG.ship.upgrades[k]; return priceAt(u.cost, u.growth, this.shipLevel(k) + 1); }
  canShipUp(k) {
    const u = CONFIG.ship.upgrades[k];
    return this.ship.repaired && this.shipLevel(k) < u.max && this.canPay(this.shipCost(k));
  }
  shipUp(k) {
    if (!this.canShipUp(k)) return false;
    this.pay(this.shipCost(k));
    this.ship.up[k] = this.shipLevel(k) + 1;
    this.events.push({ type: "shipup", k, lvl: this.ship.up[k] });
    return true;
  }
  /** The ship's stats with its upgrades. */
  stats() {
    const s = { ...CONFIG.ship.base };
    for (const k in CONFIG.ship.upgrades) {
      const n = this.shipLevel(k), add = CONFIG.ship.upgrades[k].add;
      for (const a in add) s[a] += add[a] * n;
    }
    s.speed = Math.round(s.speed * 100) / 100;
    return s;
  }

  // ---- Expeditions and outposts ----------------------------------------------------------------------------------
  /** Can the scout fly this route now? (Fuel aside.) */
  routeOpen(id) {
    const r = CONFIG.routes[id];
    if (!r || !this.ship.repaired) return false;
    if (!this.claimed.has(r.from) && !(r.also && this.claimed.has(r.also))) return false;
    return !r.needs || this.has(r.needs);
  }
  /** Routes shown on the map: open ones, and ones whose start you hold but whose research is missing. */
  routeSeen(id) {
    const r = CONFIG.routes[id];
    return this.ship.repaired && (this.claimed.has(r.from) || (r.also && this.claimed.has(r.also)));
  }
  canLaunch(id) { return !this.exp && this.routeOpen(id) && this.res.fuel >= CONFIG.routes[id].fuel; }
  launch(id) {
    if (!this.canLaunch(id)) return null;
    this.res.fuel -= CONFIG.routes[id].fuel;
    const n = this.runs[id] || 0;
    this.exp = new Expedition({ route: id, stats: this.stats(), seed: (this.seed ^ (n * 7919 + id.length * 104729)) >>> 0, first: n === 0, story: !this.flags.has("log:" + id), auto: this.done.has("autoscan") });
    this.events.push({ type: "launch", route: id });
    return this.exp;
  }
  /** The scout is home: unload the cargo, chart the route on a first arrival. Returns what came in. */
  endExpedition() {
    const e = this.exp;
    if (!e || e.phase !== "done") return null;
    this.exp = null;
    const id = e.route, got = { ...e.cargo };
    for (const r in got) this.gain(r, got[r]);
    this.runs[id] = (this.runs[id] || 0) + 1;
    let chart = null;
    if (e.result === "arrived" && !this.charted.has(id)) {
      this.charted.add(id);
      this.flags.add("charted");
      chart = { ...CONFIG.routes[id].chart };
      for (const r in chart) this.gain(r, chart[r]);
    }
    for (const l of e.logs) this.flags.add("log:" + l);
    this.events.push({ type: "return", route: id, result: e.result, cargo: got, chart });
    if (e.logs.includes("gloam") && !this.flags.has("archive")) {
      this.flags.add("archive");
      this.events.push({ type: "finale" });
    }
    this.unfold();
    return { result: e.result, cargo: got, chart };
  }
  canClaim(sys) { return this.charted.has(sys) && !this.claimed.has(sys) && this.canPay(CONFIG.outpost[sys]); }
  claim(sys) {
    if (!this.canClaim(sys)) return false;
    this.pay(CONFIG.outpost[sys]);
    this.claimed.add(sys);
    this.flags.add("claimed");
    this.events.push({ type: "claim", sys });
    this.unfold();
    return true;
  }
}

/** 1234 → "1234", 12345 → "12.3K". Floors, so a stock never shows more than you have. */
export function short(n) {
  n = Math.floor(n + 1e-9);
  if (n < 10000) return String(n);
  const units = ["K", "M", "B", "T"];
  let u = -1;
  while (n >= 999.5 && u < units.length - 1) { n /= 1000; u++; }
  return (n >= 100 ? n.toFixed(0) : n >= 10 ? n.toFixed(1) : n.toFixed(2)) + units[u];
}
/** A rate per second: one decimal below 10. */
export function perSec(n) {
  const a = Math.abs(n);
  return a < 0.05 ? "0" : a < 10 ? n.toFixed(1) : short(n);
}
