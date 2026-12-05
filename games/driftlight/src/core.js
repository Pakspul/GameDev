// Driftlight's rules: pure logic, no screen, no clock of its own (the caller passes the seconds), so Node runs it
// in tests and in the balance simulation exactly as the browser does.
//
// The world: stocks of resources, the systems you hold and the bodies in them, buildings on those bodies (each
// with a level and, from level 10, a specialisation), research done, the scout ship (upgrades and modules), the
// routes you've charted, what you've found out there (relics and crew, placed on worlds; blueprints for modules),
// projects, the event waiting for you, and the systems beyond the Rift (made from a seed as you reach them).
// There is nothing to place: every body can hold one of each building that suits it (a mine on rock, a drill on
// ice), and the choice is only what to grow. There are no belts and no routes to draw either: everything every
// building makes goes into one shared stock, and every building takes from it. Power is a budget: solar arrays
// make it, refineries, labs and the like use it, and when there isn't enough every user of power runs at the same
// reduced speed.
//
// Things that happen are pushed to `events` for the screen and the sounds:
//   { type: "tap", ore }                      a tap on Mine
//   { type: "unfold", id }                    something new appeared (a body, a building, a tab; strings "unfold.<id>")
//   { type: "build"|"upgrade"|"toggle", site, b, lvl }
//   { type: "milestone", site, b, lvl }       a building reached a level that doubles its output
//   { type: "spec", site, b, lvl, id }        a specialisation chosen
//   { type: "research", id }                  research done
//   { type: "repair" } / { type: "shipup", k, lvl } / { type: "fit", id, on }
//   { type: "launch", route } / { type: "return", route, result, cargo, chart, finds, shore }
//   { type: "claim", sys }                    an outpost built: the system is yours
//   { type: "place", what, id, site }         a relic or crew member placed on a world (site "" : taken off)
//   { type: "project", id, stage }            a stage of a project built
//   { type: "event", ev } / { type: "answer", ev, i }   something turned up / what you did about it
//   { type: "auto", site, b }                 a foreman grew a building
//   { type: "finale" }                        the end of part one (the archive at Gloam)
import { CONFIG, milestoneMult, priceAt } from "./config.js";
import { Expedition } from "./expedition.js";
import { rng, hash32 } from "./rng.js";

const RES = CONFIG.resources;
const zero = () => Object.fromEntries(RES.map((r) => [r, 0]));
const MODULES = Object.keys(CONFIG.modules);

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
  { id: "exotic", when: (w) => w.total.exotic > 0 },
  { id: "finds", when: (w) => Object.keys(w.relics).length > 0 || w.crew.length > 0 },
  { id: "tab:projects", when: (w) => w.has("claimed") },
  { id: "riftopen", when: (w) => w.done.has("riftdrive") },
  { id: "b:tap", when: (w) => [...w.claimed].some((s) => w.sysDef(s)?.star.kind === "blackhole") },
  { id: "b:siphon", when: (w) => w.has("b:tap") },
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
    for (const k in s.sites || {}) { this.sites[k] = {}; for (const b in s.sites[k]) this.sites[k][b] = { spec: {}, ...s.sites[k][b], spent: { ...(s.sites[k][b].spent || {}) } }; }
    this.ship = { repaired: !!s.ship?.repaired, up: { ...(s.ship?.up || {}) } };
    this.runs = { ...(s.runs || {}) };
    this.time = s.time ?? 0;
    this.taps = s.taps ?? 0;
    this.seed = s.seed ?? 20261205;
    /** Systems and routes beyond the Rift, made from the seed as you reach them. */
    this.gen = { systems: { ...(s.gen?.systems || {}) }, routes: { ...(s.gen?.routes || {}) }, order: [...(s.gen?.order || [])] };
    /** Relics found: { id: site where it sits, or "" }. Crew: [{ id, kind, name, at }]. */
    this.relics = { ...(s.relics || {}) };
    this.crew = (s.crew || []).map((c) => ({ ...c }));
    this.blueprints = new Set(s.blueprints || []);
    this.fit = [...(s.fit || [])];
    this.proj = { ...(s.proj || {}) };
    this.auto = new Set(s.auto || []);
    this.event = s.event ? JSON.parse(JSON.stringify(s.event)) : null;
    this.evT = s.evT ?? CONFIG.events.first;
    this.evN = s.evN ?? 0;
    this.rumor = s.rumor ?? null;
    this.foremanT = 0;
    this.exp = null;
    if (s.exp) {
      if (s.exp.v === 2) this.exp = Expedition.fromJSON(s.exp, (id) => this.routeDef(id));
      else for (const r in s.exp.cargo || {}) this.gain(r, s.exp.cargo[r]); // an older save's flight: home with its cargo
    }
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
      sites: Object.fromEntries(Object.entries(this.sites).map(([k, v]) => [k, Object.fromEntries(Object.entries(v).map(([b, x]) => [b, { ...x, spent: { ...x.spent }, spec: { ...x.spec } }]))])),
      ship: { repaired: this.ship.repaired, up: { ...this.ship.up } }, runs: { ...this.runs },
      time: this.time, taps: this.taps, seed: this.seed, exp: this.exp ? this.exp.toJSON() : null,
      gen: JSON.parse(JSON.stringify(this.gen)), relics: { ...this.relics }, crew: this.crew.map((c) => ({ ...c })),
      blueprints: [...this.blueprints], fit: [...this.fit], proj: { ...this.proj }, auto: [...this.auto],
      event: this.event ? JSON.parse(JSON.stringify(this.event)) : null, evT: this.evT, evN: this.evN, rumor: this.rumor,
    };
  }

  // ---- What is known -------------------------------------------------------------------------------------------
  /** A research done or a flag set (flags: unfolded things, "repair", "charted", "claimed", "archive", "crossed"). */
  has(id) { return this.done.has(id) || this.flags.has(id); }
  /** A system: one of the hand-made ones, or one beyond the Rift. */
  sysDef(id) { return CONFIG.systems[id] || this.gen.systems[id] || null; }
  /** Every system there is so far. */
  allSystems() { return [...Object.keys(CONFIG.systems), ...this.gen.order]; }
  routeDef(id) { return CONFIG.routes[id] || this.gen.routes[id] || null; }
  allRoutes() { return [...Object.keys(CONFIG.routes), ...this.gen.order]; }
  outpostCost(sys) { return CONFIG.outpost[sys] || (this.gen.systems[sys] ? CONFIG.rift.outpost(this.gen.systems[sys].sector) : null); }
  /** Bodies of a system you can see and build on. */
  bodies(sys) {
    const S = this.sysDef(sys);
    if (!S || !this.claimed.has(sys)) return [];
    return S.bodies.filter((b) => !b.needs || this.has(b.needs));
  }
  /** Bodies of a system you'll see later (drawn as a faint question mark: the horizon). */
  hiddenBodies(sys) {
    const S = this.sysDef(sys);
    if (!S || !this.claimed.has(sys)) return [];
    return S.bodies.filter((b) => b.needs && !this.has(b.needs));
  }
  body(site) {
    const [sys, id] = site.split("/");
    return this.sysDef(sys)?.bodies.find((b) => b.id === id) || null;
  }
  /** The buildings on a body: { mine: { lvl, on, spent, spec }, … } (only those built). */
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

  // ---- What changes a building's numbers --------------------------------------------------------------------------
  /** The multiplier on building `b`'s output from research and projects. */
  researchMult(b) {
    let m = 1;
    for (const id of this.done) { const e = CONFIG.effects[id]; if (e?.mult?.[b]) m *= e.mult[b]; }
    return m * (this.projFx().mult[b] || 1);
  }
  useMult(b) {
    let m = 1;
    for (const id of this.done) { const e = CONFIG.effects[id]; if (e?.useMult?.[b]) m *= e.useMult[b]; }
    return m;
  }
  /** A building's specialisations combined: { out, use, power, add }. */
  specFx(b, s) {
    const fx = { out: 1, use: 1, power: 1, add: {} };
    for (const lvl in s.spec || {}) {
      const o = CONFIG.specs[b]?.[lvl]?.[s.spec[lvl]];
      if (!o || s.lvl < Number(lvl)) continue;
      fx.out *= o.out ?? 1; fx.use *= o.use ?? 1; fx.power *= o.power ?? 1;
      for (const r in o.add || {}) fx.add[r] = (fx.add[r] || 0) + o.add[r];
    }
    return fx;
  }
  /** The relic on a world, if any (its effect, from CONFIG.relics). */
  relicAt(site) { for (const id in this.relics) if (this.relics[id] === site) return { id, ...CONFIG.relics[id] }; return null; }
  crewAt(site) { return this.crew.find((c) => c.at === site) || null; }
  /** What all projects add up to: { slots, shipMax, survey, grow: {sys}, solar: {sys}, sysAll: {sys}, mult: {b} }. */
  projFx() {
    const fx = { slots: 0, shipMax: 0, survey: 1, grow: {}, solar: {}, sysAll: {}, mult: {} };
    for (const id in this.proj) {
      const P = CONFIG.projects[id];
      for (let i = 0; i < this.proj[id]; i++) {
        const f = P.stages[i].fx;
        fx.slots += f.slots || 0; fx.shipMax += f.shipMax || 0; fx.survey *= f.survey || 1;
        if (f.grow) fx.grow[P.sys] = (fx.grow[P.sys] || 1) * f.grow;
        if (f.solar) fx.solar[P.sys] = (fx.solar[P.sys] || 1) * f.solar;
        if (f.sysAll) fx.sysAll[P.sys] = (fx.sysAll[P.sys] || 1) * f.sysAll;
        for (const b in f.mult || {}) fx.mult[b] = (fx.mult[b] || 1) * f.mult[b];
      }
    }
    return fx;
  }

  // ---- Numbers ---------------------------------------------------------------------------------------------------
  /** What one building makes per second at full power: { ore: …, … } (or { power } for solar and taps). */
  output(site, b, s) {
    const d = CONFIG.buildings[b], sys = site.split("/")[0], S = this.sysDef(sys), body = this.body(site), P = this.projFx();
    const ms = s.lvl * milestoneMult(s.lvl), k = ms * this.researchMult(b), sp = this.specFx(b, s);
    const relic = this.relicAt(site), crew = this.crewAt(site);
    const rk = (relic?.mult?.[b] ?? 1) * (relic?.all ?? 1) * (P.sysAll[sys] ?? 1);
    if (d.supply) {
      const out = { power: d.supply * k * sp.out * rk * (d.fixed ? 1 : S.solar * (P.solar[sys] ?? 1)) };
      for (const r in sp.add) out[r] = sp.add[r] * ms * (S.trait?.[r] ?? 1);
      return out;
    }
    const out = {};
    const cm = (r) => (crew && CONFIG.crew.res[crew.kind] === r ? CONFIG.crew.k : 1);
    for (const r in d.make || {}) out[r] = d.make[r] * k * sp.out * rk * (body.mod?.[r] ?? 1) * (S.trait?.[r] ?? 1) * cm(r);
    const add = { ...sp.add };
    for (const r in relic?.add || {}) add[r] = (add[r] || 0) + relic.add[r];
    for (const r in add) out[r] = (out[r] || 0) + add[r] * ms * (S.trait?.[r] ?? 1) * cm(r);
    return out;
  }
  /** What one converter takes per second at full power. */
  input(site, b, s) {
    const d = CONFIG.buildings[b], out = {}, sp = this.specFx(b, s), relic = this.relicAt(site);
    for (const r in d.use || {}) out[r] = d.use[r] * s.lvl * milestoneMult(s.lvl) * this.researchMult(b) * this.useMult(b) * sp.use * (relic?.use ?? 1);
    return out;
  }
  powerUse(site, b, s) {
    const relic = this.relicAt(site), crew = this.crewAt(site);
    if (relic?.nopower) return 0;
    return (CONFIG.buildings[b].power || 0) * s.lvl * this.specFx(b, s).power * (crew?.kind === "engineer" ? CONFIG.crew.engineer : 1);
  }
  measurePower() {
    let supply = 0, demand = 0;
    for (const { site, b, s } of this.each()) {
      if (!s.on) continue;
      if (CONFIG.buildings[b].supply) supply += this.output(site, b, s).power;
      else demand += this.powerUse(site, b, s);
    }
    this.power = { supply, demand, f: demand > 0 ? Math.min(1, supply / demand) : 1 };
    return this.power;
  }
  /** What every building makes per second right now (at this power, inputs aside): for events. */
  income() {
    const out = zero(), f = this.power.f;
    for (const { site, b, s } of this.each()) {
      if (!s.on) continue;
      const d = CONFIG.buildings[b], o = this.output(site, b, s), k = d.power ? f : 1;
      for (const r in o) if (r !== "power") out[r] += o[r] * k;
    }
    return out;
  }
  /** What the next level of building `b` on `site` costs (level 1 if it isn't built yet). */
  cost(site, b) {
    const d = CONFIG.buildings[b], sys = site.split("/")[0];
    const k = (this.relicAt(site)?.cost ?? 1) * (this.projFx().grow[sys] ?? 1);
    const c = priceAt(d.cost, d.growth, (this.at(site)[b]?.lvl || 0) + 1);
    if (k !== 1) for (const r in c) c[r] = Math.ceil(c[r] * k);
    return c;
  }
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
      if (d.use) { conv.push({ site, b, s }); continue; }
      const p = d.power ? f : 1, out = this.output(site, b, s);
      for (const r in out) if (r !== "power") this.gain(r, out[r] * p * step);
    }
    for (const { site, b, s } of conv) {
      const need = this.input(site, b, s), out = this.output(site, b, s);
      let part = this.powerUse(site, b, s) > 0 ? f : 1;
      const top = part;
      for (const r in need) part = Math.min(part, need[r] * step > 0 ? this.res[r] / (need[r] * step) : 1);
      part = Math.max(0, Math.min(top, part));
      if (part <= 0) continue;
      for (const r in need) this.res[r] -= need[r] * step * part;
      for (const r in out) this.gain(r, out[r] * step * part);
    }
    // Survey drones fly every charted route.
    if (this.done.has("drones")) {
      const m = this.projFx().survey;
      for (const id of this.charted) {
        const sv = this.routeDef(id)?.survey || {};
        for (const r in sv) this.gain(r, sv[r] * step * m);
      }
    }
    if (k === 1) {
      const a = 1 - Math.exp(-dt / 1.5);
      for (const r of RES) this.rate[r] += ((this.res[r] - before[r]) / dt - this.rate[r]) * a;
    }
    this.foremen(dt);
    this.eventClock(dt);
    this.unfold();
  }
  /** Time away: `seconds` pass at the away rate (capped at a day). Returns what came in. */
  away(seconds) {
    const sec = Math.min(Math.max(0, seconds), CONFIG.away.max);
    const before = { ...this.res };
    const n = Math.min(2880, Math.max(1, Math.ceil(sec / 30)));
    for (let i = 0; i < n; i++) this.tick(sec / n, CONFIG.away.rate);
    const got = {};
    for (const r of RES) if (this.res[r] - before[r] > (r === "exotic" ? 0.05 : 0.5)) got[r] = this.res[r] - before[r];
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
    if (!here[b]) here[b] = { lvl: 0, on: true, spent: {}, spec: {} };
    const s = here[b];
    s.lvl++;
    for (const r in cost) s.spent[r] = (s.spent[r] || 0) + cost[r];
    this.events.push({ type: s.lvl === 1 ? "build" : "upgrade", site, b, lvl: s.lvl });
    if (CONFIG.milestones.includes(s.lvl)) this.events.push({ type: "milestone", site, b, lvl: s.lvl });
    if (CONFIG.specLevels.includes(s.lvl) && CONFIG.specs[b]?.[s.lvl]) this.events.push({ type: "specOpen", site, b, lvl: s.lvl });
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
  /** Specialisations a building can choose now: [{ lvl, options: [id, id], chosen }]. */
  specChoices(site, b) {
    const s = this.at(site)[b], out = [];
    if (!s) return out;
    for (const lvl of CONFIG.specLevels) {
      const o = CONFIG.specs[b]?.[lvl];
      if (o && s.lvl >= lvl) out.push({ lvl, options: Object.keys(o), chosen: s.spec?.[lvl] || null });
    }
    return out;
  }
  /** Choose (or change, for free) a building's specialisation at a level. */
  setSpec(site, b, lvl, id) {
    const s = this.at(site)[b];
    if (!s || s.lvl < lvl || !CONFIG.specs[b]?.[lvl]?.[id]) return false;
    s.spec = { ...(s.spec || {}), [lvl]: id };
    this.events.push({ type: "spec", site, b, lvl, id });
    this.measurePower();
    return true;
  }

  // ---- Foremen: worlds that grow their own buildings ---------------------------------------------------------------
  setAuto(site, on) {
    if (!this.done.has("foremen")) return false;
    if (on) this.auto.add(site); else this.auto.delete(site);
    return true;
  }
  /** The building a foreman would grow next on `site`, and whether the stock allows it now. */
  foremanPick(site) {
    const F = CONFIG.foremen;
    let best = null, low = Infinity;
    for (const b in this.sites[site] || {}) {
      if (!this.known(b)) continue;
      const c = this.cost(site, b);
      let worst = 0;
      for (const r in c) worst = Math.max(worst, c[r] / Math.max(1e-9, this.res[r]));
      if (worst < low) { low = worst; best = b; }
    }
    return best ? { b: best, ok: low <= F.share } : null;
  }
  foremen(dt) {
    if (!this.auto.size || !this.done.has("foremen")) return;
    this.foremanT += dt;
    if (this.foremanT < CONFIG.foremen.every) return;
    this.foremanT = 0;
    for (const site of this.auto) {
      if (!this.claimed.has(site.split("/")[0])) continue;
      const p = this.foremanPick(site);
      if (p?.ok && this.grow(site, p.b)) this.events.push({ type: "auto", site, b: p.b });
    }
  }

  // ---- Research --------------------------------------------------------------------------------------------------
  research(id) { return CONFIG.research.find((r) => r.id === id); }
  /** Research you can see: offered ones (buyable when you can pay), and locked ones whose way in has started. */
  researchList() {
    const out = [];
    // Locked research shows once each thing it waits for is done or on offer itself: the next step, glimpsed.
    const ready = (r) => r.after.every((a) => this.has(a));
    const near = (a) => this.has(a) || (this.research(a) && ready(this.research(a)));
    for (const r of CONFIG.research) {
      if (this.done.has(r.id)) continue;
      if (ready(r)) out.push({ r, state: "open" });
      else if (r.after.every(near)) out.push({ r, state: "locked" });
    }
    return out;
  }
  canResearch(id) {
    const r = this.research(id);
    return !!r && !this.done.has(id) && r.after.every((a) => this.has(a)) && this.canPay(r.cost);
  }
  learn(id) {
    if (!this.canResearch(id)) return false;
    this.pay(this.research(id).cost);
    this.done.add(id);
    this.events.push({ type: "research", id });
    for (const b of CONFIG.effects[id]?.blueprints || []) this.blueprints.add(b);
    for (const sys of this.claimed) for (const b of this.sysDef(sys).bodies) if (b.needs === id) this.events.push({ type: "unfold", id: "body:" + b.id });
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
  shipMax(k) { return CONFIG.ship.upgrades[k].max + this.projFx().shipMax; }
  shipCost(k) { const u = CONFIG.ship.upgrades[k]; return priceAt(u.cost, u.growth, this.shipLevel(k) + 1); }
  canShipUp(k) { return this.ship.repaired && this.shipLevel(k) < this.shipMax(k) && this.canPay(this.shipCost(k)); }
  shipUp(k) {
    if (!this.canShipUp(k)) return false;
    this.pay(this.shipCost(k));
    this.ship.up[k] = this.shipLevel(k) + 1;
    this.events.push({ type: "shipup", k, lvl: this.ship.up[k] });
    return true;
  }
  /** Module slots: from research and the shipyard. */
  slots() {
    let n = 0;
    for (const id of this.done) n += CONFIG.effects[id]?.slots || 0;
    return n + this.projFx().slots;
  }
  /** Fit a module you have the blueprint for (`on`), or take it out. */
  fitModule(id, on = true) {
    if (!CONFIG.modules[id] || this.exp) return false;
    if (!on) { const i = this.fit.indexOf(id); if (i < 0) return false; this.fit.splice(i, 1); this.events.push({ type: "fit", id, on }); return true; }
    if (!this.blueprints.has(id) || this.fit.includes(id) || this.fit.length >= this.slots()) return false;
    this.fit.push(id);
    this.events.push({ type: "fit", id, on });
    return true;
  }
  /** The ship's stats with its upgrades, research and modules (`mods`: what the modules do on an expedition). */
  stats() {
    const s = { ...CONFIG.ship.base };
    for (const k in CONFIG.ship.upgrades) {
      const n = this.shipLevel(k), add = CONFIG.ship.upgrades[k].add;
      for (const a in add) s[a] += add[a] * n;
    }
    for (const id of this.done) for (const a in CONFIG.effects[id]?.ship || {}) s[a] = Math.round(s[a] * CONFIG.effects[id].ship[a]);
    s.speed = Math.round(s.speed * 100) / 100;
    const mods = { reach: 1, rocks: 1, band: 1, time: 1, debris: 1, align: 1, turret: 0, cargo: 1 };
    const fx = [...this.fit.filter((m) => this.blueprints.has(m)).map((m) => CONFIG.modules[m])];
    if (this.done.has("autoscan")) fx.push({ band: CONFIG.ship.autoscan.band, time: CONFIG.ship.autoscan.time });
    for (const f of fx) for (const k in f) mods[k] = k === "turret" ? Math.max(mods[k], f[k]) : mods[k] * f[k];
    s.mods = mods;
    return s;
  }

  // ---- Expeditions and outposts ----------------------------------------------------------------------------------
  /** Can the scout fly this route now? (Fuel aside.) */
  routeOpen(id) {
    const r = this.routeDef(id);
    if (!r || !this.ship.repaired) return false;
    if (!this.claimed.has(r.from) && !(r.also && this.claimed.has(r.also))) return false;
    return !r.needs || this.has(r.needs);
  }
  /** Routes shown on the map: open ones, and ones whose start you hold but whose research is missing. */
  routeSeen(id) {
    const r = this.routeDef(id);
    return !!r && this.ship.repaired && (this.claimed.has(r.from) || (r.also && this.claimed.has(r.also)));
  }
  canLaunch(id) { return !this.exp && this.routeOpen(id) && this.res.fuel >= this.routeDef(id).fuel; }
  launch(id) {
    if (!this.canLaunch(id)) return null;
    const def = this.routeDef(id);
    this.res.fuel -= def.fuel;
    const n = this.runs[id] || 0, rumor = this.rumor === id;
    if (rumor) this.rumor = null;
    this.exp = new Expedition({ route: id, def, stats: this.stats(), seed: (this.seed ^ (n * 7919 + hash32(id) % 100000 * 3 + id.length * 104729)) >>> 0,
      first: n === 0 && !!def.first, story: !!def.first && !this.flags.has("log:" + id), rumor });
    this.events.push({ type: "launch", route: id });
    return this.exp;
  }
  /** The Rift: open once the Rift drive is researched. Each crossing finds a new system. */
  riftCost() { const n = this.gen.order.length; return { fuel: CONFIG.rift.fuel * (1 + n), exotic: CONFIG.rift.exotic * (1 + n) }; }
  /** The next crossing waits until the last shore found has an outpost: a foothold before going further. */
  riftReady() { return this.gen.order.every((id) => this.claimed.has(id)); }
  canCross() { return !this.exp && this.ship.repaired && this.done.has("riftdrive") && this.riftReady() && this.canPay(this.riftCost()); }
  cross() {
    if (!this.canCross()) return null;
    this.pay(this.riftCost());
    const sector = this.gen.order.length + 1, n = this.runs.rift || 0;
    this.exp = new Expedition({ route: "rift", def: null, stats: this.stats(), seed: hash32(this.seed, n, 4242), rift: { sector }, story: true });
    this.events.push({ type: "launch", route: "rift" });
    return this.exp;
  }
  /** The scout is home: unload the cargo and the finds, chart the route on a first arrival. Returns what came in. */
  endExpedition() {
    const e = this.exp;
    if (!e || e.phase !== "done") return null;
    this.exp = null;
    const id = e.route, got = { ...e.cargo };
    for (const r in got) this.gain(r, got[r]);
    this.runs[id] = (this.runs[id] || 0) + 1;
    let chart = null, shore = null;
    if (id === "rift") {
      if (e.result === "arrived") {
        shore = this.makeSystem(e.rift.sector);
        this.charted.add(shore);
        this.flags.add("crossed");
      }
    } else if (e.result === "arrived" && !this.charted.has(id)) {
      this.charted.add(id);
      this.flags.add("charted");
      chart = { ...(this.routeDef(id).chart || {}) };
      for (const r in chart) this.gain(r, chart[r]);
    }
    const finds = e.finds.map((k, i) => this.resolveFind(k, hash32(e.seed, i, 31)));
    for (const f of finds) if (f.kind === "exotic") this.gain("exotic", f.n);
    const logs = [];
    for (const l of e.logs) {
      const key = l === "rift" ? "rift" + Math.min(4, e.rift.sector) : l;
      if (!this.flags.has("log:" + key) || l === "rift") logs.push(key);
      this.flags.add("log:" + key);
    }
    this.events.push({ type: "return", route: id, result: e.result, cargo: got, chart, finds, shore, logs, depth: e.depth });
    if (e.logs.includes("gloam") && !this.flags.has("archive")) {
      this.flags.add("archive");
      this.events.push({ type: "finale" });
    }
    this.unfold();
    return { result: e.result, cargo: got, chart, finds, shore, logs };
  }
  /** What a find turns out to be: a relic not yet found, a blueprint not yet known, a sleeper, or exotic matter. */
  resolveFind(kind, seed) {
    const r = rng(seed);
    if (kind === "relic") {
      const left = Object.keys(CONFIG.relics).filter((id) => !(id in this.relics));
      if (left.length) { const id = left[r.int(left.length)]; this.relics[id] = ""; return { kind, id }; }
    } else if (kind === "blueprint") {
      const left = MODULES.filter((id) => !this.blueprints.has(id));
      if (left.length) { const id = left[r.int(left.length)]; this.blueprints.add(id); return { kind, id }; }
    } else if (kind === "crew") {
      const C = CONFIG.crew, c = { id: "c" + (this.crew.length + 1), kind: C.kinds[r.int(C.kinds.length)], name: C.names[r.int(C.names.length)], at: "" };
      this.crew.push(c);
      return { kind, id: c.id, crew: { ...c } };
    }
    return { kind: "exotic", n: CONFIG.findExotic * 2 };
  }
  canClaim(sys) { const c = this.outpostCost(sys); return !!c && this.charted.has(sys) && !this.claimed.has(sys) && this.canPay(c); }
  claim(sys) {
    if (!this.canClaim(sys)) return false;
    this.pay(this.outpostCost(sys));
    this.claimed.add(sys);
    this.flags.add("claimed");
    this.events.push({ type: "claim", sys });
    this.unfold();
    return true;
  }

  // ---- Relics and crew on worlds -----------------------------------------------------------------------------------
  /** Put a relic on a world (`site`), or take it off (`site` ""). Whatever sat there goes back to the hold. */
  placeRelic(id, site) {
    if (!(id in this.relics)) return false;
    if (site) { const old = this.relicAt(site); if (old) this.relics[old.id] = ""; }
    this.relics[id] = site;
    this.events.push({ type: "place", what: "relic", id, site });
    this.measurePower();
    return true;
  }
  placeCrew(id, site) {
    const c = this.crew.find((x) => x.id === id);
    if (!c) return false;
    if (site) { const old = this.crewAt(site); if (old) old.at = ""; }
    c.at = site;
    this.events.push({ type: "place", what: "crew", id, site });
    this.measurePower();
    return true;
  }

  // ---- Projects --------------------------------------------------------------------------------------------------
  /** Projects you can see: those whose system you hold. */
  projects() { return Object.keys(CONFIG.projects).filter((id) => this.claimed.has(CONFIG.projects[id].sys) && this.has("tab:projects")); }
  projStage(id) { return this.proj[id] || 0; }
  projCost(id) { return CONFIG.projects[id].stages[this.projStage(id)]?.cost || null; }
  canBuild(id) { const c = this.projCost(id); return !!c && this.projects().includes(id) && this.canPay(c); }
  buildStage(id) {
    if (!this.canBuild(id)) return false;
    this.pay(this.projCost(id));
    this.proj[id] = this.projStage(id) + 1;
    this.events.push({ type: "project", id, stage: this.proj[id], last: this.proj[id] === CONFIG.projects[id].stages.length });
    this.measurePower();
    return true;
  }

  // ---- Events: something turns up and waits ---------------------------------------------------------------------
  eventClock(dt) {
    if (this.event || !this.flags.has("claimed")) return;
    this.evT -= dt;
    if (this.evT > 0) return;
    const E = CONFIG.events, r = rng(hash32(this.seed, this.evN, 606));
    this.evN++;
    this.evT = E.gap[0] + r.float() * (E.gap[1] - E.gap[0]);
    this.event = this.makeEvent(r.weighted(E.kinds), r);
    if (this.event) this.events.push({ type: "event", ev: this.event });
  }
  makeEvent(kind, r) {
    const E = CONFIG.events, inc = this.income(), held = [...this.claimed];
    const amt = (res, k = 1) => Math.round(Math.max(E.min[res] || 1, inc[res] * E.secs) * k);
    const sys = held[r.int(held.length)];
    if (kind === "comet") return { kind, sys, opts: [{ id: "mine", gain: { ore: amt("ore"), ice: amt("ice") } }, { id: "study", gain: { data: amt("data") } }] };
    if (kind === "wreck") return { kind, sys, opts: [{ id: "strip", gain: { alloy: amt("alloy") } }, { id: "drain", gain: { fuel: amt("fuel") } }] };
    if (kind === "trader") {
      const pool = ["ore", "ice", "alloy", "fuel", "data"].filter((x) => this.total[x] > 0);
      const val = (x) => this.res[x] * E.value[x];
      const a = pool.slice().sort((p, q) => val(q) - val(p))[0];
      const want = pool.filter((x) => x !== a).sort((p, q) => val(p) - val(q)).slice(0, 2);
      if (!a || !want.length || this.res[a] < 10) return this.makeEvent("comet", r);
      const give = Math.floor(this.res[a] * E.trade.give);
      return { kind, sys, opts: want.map((b) => ({ id: "trade", pay: { [a]: give }, gain: { [b]: Math.floor((give * E.value[a] / E.value[b]) * E.trade.bonus) } })) };
    }
    if (kind === "cryo") return { kind, sys, opts: [{ id: "wake", pay: { fuel: Math.round(Math.max(E.cryo.minFuel, inc.fuel * E.cryo.fuelSecs)) }, crew: true }] };
    if (kind === "rumor") {
      const routes = [...this.charted].filter((id) => this.routeOpen(id));
      if (!routes.length) return this.makeEvent("wreck", r);
      return { kind, sys, route: routes[r.int(routes.length)], opts: [{ id: "mark", rumor: true }] };
    }
    return null;
  }
  canAnswer(i) { const o = this.event?.opts[i]; return !!o && this.canPay(o.pay || {}); }
  /** Answer the waiting event: option `i`, or -1 to let it go. */
  answer(i) {
    const ev = this.event;
    if (!ev) return false;
    if (i >= 0) {
      if (!this.canAnswer(i)) return false;
      const o = ev.opts[i];
      this.pay(o.pay || {});
      for (const r in o.gain || {}) this.gain(r, o.gain[r]);
      if (o.crew) ev.got = this.resolveFind("crew", hash32(this.seed, this.evN, 17));
      if (o.rumor) this.rumor = ev.route;
    }
    this.event = null;
    this.events.push({ type: "answer", ev, i });
    this.unfold();
    return true;
  }

  // ---- Beyond the Rift -----------------------------------------------------------------------------------------
  /** Make the n-th system beyond the Rift from the seed, with its route (already charted: you just flew it). */
  makeSystem(n) {
    const R = CONFIG.rift, r = rng(hash32(this.seed, n, 99)), id = "x" + n;
    const kind = n === 1 ? "blackhole" : r.weighted({ blackhole: 1, white: 2, neutron: 2, binary: 2 });
    const st = R.stars[kind];
    const syl = () => R.syllables[r.int(R.syllables.length)];
    const word = () => { const w = syl() + syl() + (r.chance(0.4) ? syl() : ""); return w[0].toUpperCase() + w.slice(1); };
    const name = word();
    const best = { rocky: "ore", icy: "ice", gas: "fuel", belt: "ore", ruin: "data" };
    const bodies = [];
    const colors = { rocky: ["#a86a4a", "#8a7f78", "#c09060"], icy: ["#bfe2f2", "#9fc4e0"], gas: ["#d0a070", "#a0b8d8", "#c890a0"], ruin: ["#c9b8ff", "#9fe0c8"] };
    if (kind === "blackhole") bodies.push({ id: id + "d", name: name + " Disk", kind: "disk", orbit: 0.24, period: 60 });
    const count = 2 + r.int(2);
    const roman = ["I", "II", "III", "IV"];
    for (let i = 0; i < count; i++) {
      const k = R.kinds[r.int(R.kinds.length)];
      const b = { id: id + "b" + i, name: name + " " + roman[i], kind: k, orbit: 0.4 + i * 0.22, period: 140 + i * 90 + r.int(60), mod: { [best[k]]: Math.round((1.5 + 0.3 * n) * 10) / 10 } };
      if (k !== "belt") { b.size = 8 + r.int(12); b.color = colors[k][r.int(colors[k].length)]; }
      if (k === "gas" && r.chance(0.5)) b.ring = true;
      bodies.push(b);
    }
    const ang = n * 2.39996;
    const sys = { id, name, sector: n, star: { color: st.color, size: st.size, kind }, solar: st.solar, trait: { ...st.trait },
      map: [Math.round((0.5 + 0.36 * Math.sin(ang)) * 100) / 100, Math.round(Math.max(0.08, 0.72 - 0.13 * n + 0.05 * Math.cos(ang)) * 100) / 100], far: true, bodies };
    this.gen.systems[id] = sys;
    this.gen.routes[id] = { ...R.route(n), from: CONFIG.home, needs: "riftdrive", far: true };
    this.gen.order.push(id);
    return id;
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
/** A rate per second: one decimal below 10, two below 0.1 (exotic matter comes slowly). */
export function perSec(n) {
  const a = Math.abs(n);
  return a < 0.0005 ? "0" : a < 0.1 ? n.toFixed(3) : a < 10 ? n.toFixed(1) : short(n);
}
