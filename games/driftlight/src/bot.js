// The autoplayer: plays Driftlight's rules in Node for the balance simulation (`npm run driftlight:sim`) and the
// tests. It looks at the game every `every` seconds, like a player who keeps it open, and does the sensible
// thing: tap Mine early on, build what's new, keep power and inputs up, upgrade what is cheapest, choose
// specialisations, research, repair and upgrade the scout, fit modules, fly every new route (steering round rocks,
// through debris and along scan beams, dodging bolts), push deeper for exotic matter once part one is done, answer
// events, place relics and crew, build projects, claim what it charts, and cross the Rift. It is not clever, and
// that's the point: a real player who thinks a little should do at least as well.
import { CONFIG } from "./config.js";
import { World } from "./core.js";

const RES = CONFIG.resources;
const sum = (o) => { let n = 0; for (const r in o) n += o[r]; return n; };

/** Where a simple pilot points the ship: round rocks, into debris and caches, along a scan beam, out of a bolt's
 *  way and in line with a drone. Also braces when a hit is coming. Used by the autoplayer and the tests. */
export function pilot(e) {
  const H = e.half - 0.35, X = CONFIG.exp, m = e.stats.mods, ys = [];
  for (let y = -H; y <= H + 1e-9; y += 0.2) ys.push(y);
  let best = e.y, low = Infinity;
  if (e.phase === "fight") {
    const d = e.enc[e.cur], dy = e.yOf(d), soon = e.bolts.filter((b) => b.d < 3.2);
    for (const y of ys) {
      let s = Math.abs(y - dy) + Math.abs(y - e.y) * 0.15;
      for (const b of soon) if (Math.abs(y - b.y) < X.bolt.r + X.ship + 0.35) s += 50;
      if (s < low) { low = s; best = y; }
    }
    if (e.braceReady && soon.some((b) => b.d < 1 && Math.abs(e.y - b.y) < X.bolt.r + X.ship)) e.brace();
    e.steer(best);
    return best;
  }
  const look = e.stats.speed * 1.8, x0 = e.x, x1 = e.x + look;
  for (const y of ys) {
    let s = Math.abs(y - e.y) * 0.3;
    const reach = (yy) => Math.abs(y - yy) / X.steer; // seconds to get there
    for (const n of e.enc) {
      if (n.done) continue;
      if (n.type === "rocks") {
        for (const r of n.rocks) {
          const rx = n.x + r.dx;
          if (r.hit || rx < x0 - 0.5 || rx > x1 + 1.5) continue;
          if (Math.abs(y - r.y) < r.r + X.ship + 0.25) s += 60 / (1 + Math.max(0, rx - x0) * 0.3);
        }
      } else if ((n.type === "debris" || n.type === "cache") && n.x >= x0 && n.x <= x1 + 1) {
        const ok = Math.abs(y - n.y) < (n.type === "cache" ? 0.8 : X.reach) * m.reach * 0.8 && reach(n.y) < (n.x - x0) / e.stats.speed + 0.2;
        if (ok) s -= n.type === "cache" ? 30 : 12;
      } else if (n.type === "anomaly" && n.x + n.window >= x0 && n.x - n.window <= x1) {
        s += Math.abs(y - e.yOf(n)) * 10;
      }
    }
    if (s < low) { low = s; best = y; }
  }
  if (e.braceReady && e.rocksNear(e.stats.speed * 0.4)) e.brace();
  e.steer(best);
  return best;
}

/** Plays a fresh game. Returns when each milestone was first reached (seconds of play) and the world. */
export function autoplay({ every = 2, maxHours = 6, taps = 3, world = new World(), log = false, until = "finale" } = {}) {
  const w = world;
  const times = {};
  const mark = (k) => { if (times[k] == null) { times[k] = Math.round(w.time); if (log) console.log(fmt(w.time), k); } };
  const end = maxHours * 3600;
  let wrecks = 0, wantUps = 0, runs = 0;
  while (w.time < end) {
    // Time passes until the next look; early on the player taps Mine while waiting.
    const mineRate = w.rate.ore;
    if (mineRate < 3 && w.time < 900) for (let i = 0; i < taps * every; i++) { w.tick(1 / taps); w.tapMine(); }
    else w.tick(every);
    w.events.length = 0;

    look();
    marks();
    if (times[until] != null) break;
  }
  return { times, world: w, wrecks, runs };

  function marks() {
    if (w.count("mine")) mark("first drone");
    if (w.has("rime")) mark("rime");
    if (w.count("refinery")) mark("refinery");
    if (w.has("tab:research")) mark("research");
    if (w.ship.repaired) mark("repair");
    for (const id of w.allRoutes()) if (w.charted.has(id)) mark("charted " + id);
    for (const s of w.allSystems()) if (s !== CONFIG.home && w.claimed.has(s)) mark("claimed " + s);
    for (const r of CONFIG.research) if (w.done.has(r.id)) mark("research " + r.id);
    if (w.total.exotic > 0) mark("first exotic");
    if (Object.keys(w.relics).length) mark("first relic");
    if (w.crew.length) mark("first crew");
    for (const p in w.proj) mark("project " + p + " " + w.proj[p]);
    if (w.has("archive")) mark("finale");
    if (w.has("crossed")) mark("crossed");
  }
  function look() {
    for (let guard = 0; guard < 60; guard++) { if (!act()) break; marks(); }
  }
  /** One sensible action, or false when there's nothing worth doing now. */
  function act() {
    if (!w.ship.repaired && w.canPay(CONFIG.ship.repair)) return w.repair();
    if (w.event) {
      const i = w.event.opts.findIndex((_, k) => w.canAnswer(k));
      return w.answer(i);
    }
    // Research: cheapest first.
    const open = w.researchList().filter((x) => x.state === "open").map((x) => x.r).sort((a, b) => sum(a.cost) - sum(b.cost));
    for (const r of open) if (w.canResearch(r.id)) return w.learn(r.id);
    for (const s of w.allSystems()) if (w.canClaim(s)) return w.claim(s);
    if (w.done.has("foremen") && !w.auto.size) { for (const s in w.sites) w.setAuto(s, true); }
    if (specs()) return true;
    if (place()) return true;
    // Modules: fill the slots.
    for (const m of ["deflector", "magnet", "turret", "cargopod", "scanner", "drillarm"]) if (w.fit.length < w.slots() && w.blueprints.has(m) && !w.fit.includes(m)) return w.fitModule(m);
    // The scout: a new route when the ship looks ready for it.
    if (w.ship.repaired) {
      if (wantUps > 0) {
        const k = shipPick();
        if (k && w.canShipUp(k)) { w.shipUp(k); wantUps--; return true; }
      }
      for (const id of w.allRoutes()) if (!w.charted.has(id) && w.canLaunch(id) && wantUps <= 0) { fly(() => w.launch(id)); return true; }
      if (w.charted.size && w.ship.up.cargo == null && w.canShipUp("cargo")) return w.shipUp("cargo");
      // After part one: exotic matter, from Gloam pushed deeper, then across the Rift.
      if (w.has("archive") && wantUps <= 0) {
        if (w.canCross() && w.stats().hull >= 150) { fly(() => w.cross()); return true; }
        const need = w.done.has("riftdrive") ? CONFIG.rift.exotic + 20 : 40;
        if (w.res.exotic < need && w.canLaunch("gloam") && w.res.fuel > 200) { fly(() => w.launch("gloam"), true); return true; }
        const k = shipPick();
        if (k && w.canShipUp(k) && sum(w.shipCost(k)) < sum(w.res) * 0.05) return w.shipUp(k);
      }
    }
    for (const id of w.projects()) if (w.canBuild(id) && sum(w.projCost(id)) < sum(w.res) * 0.5) return w.buildStage(id);
    // Something new in a free slot.
    if (fill()) return true;
    // Keep power and inputs up, then upgrade what is cheapest for what it gives.
    return upgradeSomething();
  }
  function specs() {
    for (const { site, b } of w.each()) for (const c of w.specChoices(site, b)) if (!c.chosen) return w.setSpec(site, b, c.lvl, c.options[0]);
    return false;
  }
  function place() {
    const sites = [...w.each()].sort((a, b) => b.s.lvl - a.s.lvl);
    for (const id in w.relics) if (!w.relics[id]) {
      const free = sites.find((x) => !w.relicAt(x.site));
      if (free) return w.placeRelic(id, free.site);
    }
    for (const c of w.crew) if (!c.at) {
      const r = CONFIG.crew.res[c.kind];
      const free = sites.find((x) => !w.crewAt(x.site) && (!r || r in w.output(x.site, x.b, x.s)));
      if (free) return w.placeCrew(c.id, free.site);
    }
    return false;
  }
  function saving() {
    // Resources held back for the next goal (research, outpost, repair, ship), so upgrades don't eat them.
    const goals = [];
    for (const x of w.researchList()) if (x.state === "open") goals.push(x.r.cost);
    if (!w.ship.repaired) goals.push(CONFIG.ship.repair);
    for (const s of w.allSystems()) if (w.charted.has(s) && !w.claimed.has(s) && w.outpostCost(s)) goals.push(w.outpostCost(s));
    const hold = {};
    for (const g of goals) for (const r in g) hold[r] = Math.max(hold[r] || 0, g[r] * 0.5);
    return hold;
  }
  function affordable(cost, hold) {
    for (const r in cost) if (w.res[r] - (hold[r] || 0) < cost[r]) return false;
    return true;
  }
  /** Build something not built yet, most useful first. */
  function fill() {
    const pw = w.measurePower();
    const order = ["drill", "refinery", "lab", "cracker", "skimmer", "mine", "tap", "siphon"];
    if (w.known("solar") && pw.supply < pw.demand + 2) order.unshift("solar");
    for (const b of order) {
      if (!w.known(b)) continue;
      for (const sys of w.claimed) for (const body of w.bodies(sys)) {
        const site = sys + "/" + body.id;
        if (w.at(site)[b] || !CONFIG.buildings[b].on.includes(body.kind)) continue;
        if (CONFIG.buildings[b].power && pw.supply < pw.demand + CONFIG.buildings[b].power && b !== "solar") continue;
        if (w.canGrow(site, b)) return w.grow(site, b);
      }
    }
    return false;
  }
  /** Grow the building that is cheapest for what it gives, keeping power and inputs up. */
  function upgradeSomething() {
    const hold = saving();
    const pw = w.measurePower();
    const ore = w.rate.ore, ice = w.rate.ice;
    let best = null, bestScore = Infinity;
    for (const { site, b } of w.each()) {
      const cost = w.cost(site, b);
      if (!affordable(cost, hold)) continue;
      let weight = 1;
      if (b === "solar" || b === "tap") weight = pw.f < 1 ? 0.2 : pw.supply < pw.demand * 1.2 + 2 ? 0.8 : 4;
      else if (CONFIG.buildings[b].power && pw.f < 1) weight = 6;
      else if (b === "mine") weight = ore < 1 ? 0.4 : 1;
      else if (b === "drill") weight = ice < 0.5 ? 0.5 : 1.3;
      else if (b === "refinery") weight = ore < 0.5 ? 6 : 1;
      else if (b === "cracker") weight = ice < 0.3 ? 6 : 1.2;
      const score = (sum(cost) / (sum(w.res) + 1)) * weight;
      if (score < bestScore) { bestScore = score; best = { site, b }; }
    }
    if (best && bestScore < 0.6) return w.grow(best.site, best.b);
    return false;
  }
  function shipPick() {
    const order = ["hull", "shield", "laser", "hull", "shield", "engine", "cargo"];
    let pick = null, low = Infinity;
    for (const k of order) {
      const c = sum(w.shipCost(k));
      if (w.shipLevel(k) < w.shipMax(k) && c < low) { low = c; pick = k; }
    }
    return pick;
  }
  /** Fly an expedition to the end, ticking the world alongside (production goes on during an expedition). */
  function fly(start, deep = false) {
    const e = start();
    if (!e) return null;
    runs++;
    const dt = 0.1;
    for (let i = 0; i < 40000 && e.phase !== "done"; i++) {
      if (e.phase === "choice") {
        const needData = w.researchList().some((x) => x.state === "open" && (x.r.cost.data || 0) > w.res.data);
        e.choose(e.hull > e.stats.hull * 0.6 ? "explore" : needData ? "study" : "salvage");
      } else if (e.phase === "fork") {
        e.fork(deep && e.hull > e.stats.hull * 0.55 && e.used < e.cargoMax * 0.85 && e.depth < 3 ? "deeper" : "home");
      } else if (e.phase === "route") {
        const opts = e.options(), cols = e.rift.cols[e.rift.c + 1];
        const haven = opts.find((j) => cols[j].type === "haven");
        e.pick(e.hull < e.stats.hull * 0.5 && haven != null ? haven : opts.find((j) => cols[j].type !== "hunt") ?? opts[0]);
      } else {
        pilot(e);
        if (e.hull < e.stats.hull * 0.2 && e.rift) { e.retreat(); break; }
      }
      e.tick(dt);
      e.events.length = 0;
      w.tick(dt);
      w.events.length = 0;
    }
    const res = w.endExpedition();
    w.events.length = 0;
    if (res.result === "wrecked") { wrecks++; wantUps += 3; }
    return res;
  }
}

export function fmt(s) {
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = Math.floor(s % 60);
  return h ? `${h} h ${String(m).padStart(2, "0")}` : `${m} min ${String(sec).padStart(2, "0")}`;
}
export { RES };
