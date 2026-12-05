// The autoplayer: plays Driftlight's rules in Node for the balance simulation (`npm run driftlight:sim`) and the
// tests. It looks at the game every `every` seconds, like a player who keeps it open, and does the sensible
// thing: tap Mine early on, fill free slots, keep power and inputs up, upgrade what is cheapest, research,
// repair and upgrade the scout, fly every new route (bracing, scanning, studying or salvaging), and claim what it
// charts. It is not clever, and that's the point: a real player who thinks a little should do at least as well.
import { CONFIG } from "./config.js";
import { World } from "./core.js";

const RES = CONFIG.resources;
const sum = (o) => { let n = 0; for (const r in o) n += o[r]; return n; };

/** Plays a fresh game. Returns when each milestone was first reached (seconds of play) and the world. */
export function autoplay({ every = 2, maxHours = 6, taps = 3, world = new World(), log = false } = {}) {
  const w = world;
  const times = {};
  const mark = (k) => { if (times[k] == null) { times[k] = Math.round(w.time); if (log) console.log(fmt(w.time), k); } };
  const end = maxHours * 3600;
  let wrecks = 0, wantUps = 0;
  while (w.time < end) {
    // Time passes until the next look; early on the player taps Mine while waiting.
    const mineRate = w.rate.ore;
    if (mineRate < 3 && w.time < 900) for (let i = 0; i < taps * every; i++) { w.tick(1 / taps); w.tapMine(); }
    else w.tick(every);
    w.events.length = 0;

    look();
    if (w.count("mine")) mark("first drone");
    if (w.has("rime")) mark("rime");
    if (w.count("refinery")) mark("refinery");
    if (w.has("tab:research")) mark("research");
    if (w.ship.repaired) mark("repair");
    for (const id in CONFIG.routes) if (w.charted.has(id)) mark("charted " + id);
    for (const s in CONFIG.systems) if (s !== CONFIG.home && w.claimed.has(s)) mark("claimed " + s);
    for (const r of CONFIG.research) if (w.done.has(r.id)) mark("research " + r.id);
    if (w.has("archive")) { mark("finale"); break; }
  }
  return { times, world: w, wrecks };

  function look() {
    for (let guard = 0; guard < 40; guard++) if (!act()) break;
  }
  /** One sensible action, or false when there's nothing worth doing now. */
  function act() {
    if (!w.ship.repaired && w.canPay(CONFIG.ship.repair)) return w.repair();
    // Research: cheapest first.
    const open = w.researchList().filter((x) => x.state === "open").map((x) => x.r).sort((a, b) => sum(a.cost) - sum(b.cost));
    for (const r of open) if (w.canResearch(r.id)) return w.learn(r.id);
    for (const s in CONFIG.outpost) if (w.canClaim(s)) return w.claim(s);
    // The scout: a new route when the ship looks ready for it.
    if (w.ship.repaired) {
      if (wantUps > 0) {
        const k = shipPick();
        if (k && w.canShipUp(k)) { w.shipUp(k); wantUps--; return true; }
      }
      for (const id in CONFIG.routes) if (!w.charted.has(id) && w.canLaunch(id) && wantUps <= 0) { fly(id); return true; }
      if (w.charted.size && w.ship.up.cargo == null && w.canShipUp("cargo")) return w.shipUp("cargo");
    }
    // Something new in a free slot.
    if (fill()) return true;
    // Keep power and inputs up, then upgrade what is cheapest for what it gives.
    return upgradeSomething();
  }
  function saving() {
    // Resources held back for the next goal (research, outpost, repair, ship), so upgrades don't eat them.
    const goals = [];
    for (const x of w.researchList()) if (x.state === "open") goals.push(x.r.cost);
    if (!w.ship.repaired) goals.push(CONFIG.ship.repair);
    for (const s in CONFIG.outpost) if (w.charted.has(s) && !w.claimed.has(s)) goals.push(CONFIG.outpost[s]);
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
    const order = ["drill", "refinery", "lab", "cracker", "skimmer", "mine"];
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
      if (b === "solar") weight = pw.f < 1 ? 0.2 : pw.supply < pw.demand * 1.2 + 2 ? 0.8 : 4;
      else if (CONFIG.buildings[b].power && pw.f < 1) weight = 6;
      else if (b === "mine") weight = ore < 1 ? 0.4 : 1;
      else if (b === "drill") weight = ice < 0.5 ? 0.5 : 1.3;
      else if (b === "refinery") weight = ore < 0.5 ? 6 : 1;
      else if (b === "cracker") weight = ice < 0.3 ? 6 : 1.2;
      else if (b === "lab") weight = 1;
      const score = (sum(cost) / (sum(w.res) + 1)) * weight;
      if (score < bestScore) { bestScore = score; best = { site, b }; }
    }
    if (best && bestScore < 0.6) return w.grow(best.site, best.b);
    return false;
  }
  function shipPick() {
    const order = ["hull", "shield", "laser", "hull", "shield", "engine"];
    let pick = null, low = Infinity;
    for (const k of order) {
      const c = sum(w.shipCost(k));
      if (w.shipLevel(k) < CONFIG.ship.upgrades[k].max && c < low) { low = c; pick = k; }
    }
    return pick;
  }
  /** Fly a route to the end, ticking the world alongside (production goes on during an expedition). */
  function fly(id) {
    const e = w.launch(id);
    const dt = 0.25;
    while (e.phase !== "done") {
      if (e.phase === "choice") {
        const needData = w.researchList().some((x) => x.state === "open" && (x.r.cost.data || 0) > w.res.data);
        e.choose(needData ? "study" : "salvage");
      }
      if (e.braceReady && (e.phase === "fight" || e.rocksNear(e.stats.speed * 0.5))) e.brace();
      if (e.scanTarget()) e.scan();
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
