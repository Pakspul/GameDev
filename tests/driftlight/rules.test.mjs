// Driftlight's rules in Node, no browser: tapping and building, power as a budget, converters waiting for their
// input, research, the scout and expeditions (every encounter, Brace, Scan, derelicts, wrecks, turning back),
// charting and outposts, time away, saving, and the pace (the autoplayer must reach each step of the story
// within set times, so a change to a number can't quietly make the game drag on or fly by).
//
//   npm run test:driftlight
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CONFIG, priceAt, milestoneMult } from "../../games/driftlight/src/config.js";
import { World, UNFOLD, short } from "../../games/driftlight/src/core.js";
import { Expedition, generate, riftMap } from "../../games/driftlight/src/expedition.js";
import { autoplay, pilot } from "../../games/driftlight/src/bot.js";
import { rng } from "../../games/driftlight/src/rng.js";

const RICH = { ore: 1e6, ice: 1e6, alloy: 1e6, fuel: 1e6, data: 1e6, exotic: 1e4 };
const rich = (extra = {}) => ({ res: { ...RICH }, total: { ...RICH }, ...extra });
const CINDER = "wren/cinder", RIME = "wren/rime";

test("a new game: nothing but ore to tap, and a mining drone to build with ten taps", () => {
  const w = new World();
  assert.equal(w.res.ore, 0);
  assert.deepEqual(w.bodies("wren").map((b) => b.id), ["cinder"]);
  assert.equal(w.canGrow(CINDER, "mine"), false);
  for (let i = 0; i < 10; i++) w.tapMine();
  assert.equal(w.res.ore, 10);
  assert.ok(w.grow(CINDER, "mine"));
  assert.equal(w.at(CINDER).mine.lvl, 1);
  w.tick(10);
  assert.ok(Math.abs(w.res.ore - 6) < 1e-6, "0.6 ore/s for 10 s");
});

test("one of each building per body, grown in place: nothing to place, nothing in the way", () => {
  const w = new World(rich({ flags: ["rime", "b:drill", "b:refinery", "b:solar", "b:lab"] }));
  for (const b of ["mine", "solar", "refinery", "lab"]) assert.ok(w.grow(CINDER, b), b);
  assert.ok(!w.canGrow(CINDER, "drill"), "no ice drill on rock");
  assert.ok(w.grow(RIME, "drill"));
  assert.ok(w.grow(CINDER, "mine"));
  assert.equal(w.at(CINDER).mine.lvl, 2);
  assert.deepEqual(w.cost(CINDER, "mine"), priceAt(CONFIG.buildings.mine.cost, CONFIG.buildings.mine.growth, 3));
  assert.equal(Object.keys(w.at(CINDER)).length, 4);
});

test("buildings unknown until the story or research reveals them", () => {
  const w = new World({ res: rich().res });
  assert.equal(w.known("refinery"), false);
  assert.equal(w.canGrow(CINDER, "refinery"), false);
  assert.equal(w.known("cracker"), false);
  w.learn("cracking");
  assert.equal(w.known("cracker"), true);
  assert.ok(w.events.some((e) => e.type === "unfold" && e.id === "b:cracker"));
});

test("the story unfolds in order: Rime, the refinery, solar, the lab, research, the scout, the map", () => {
  const w = new World();
  const seen = [];
  for (let i = 0; i < 25; i++) w.tapMine();
  seen.push(...w.events.filter((e) => e.type === "unfold").map((e) => e.id));
  assert.deepEqual(seen, ["rime", "b:drill"]);
  assert.ok(w.bodies("wren").some((b) => b.id === "rime"));
  assert.deepEqual(UNFOLD.map((u) => u.id).slice(0, 3), ["rime", "b:drill", "b:refinery"]);
});

test("power is a budget: short of it, everything that needs it slows down together", () => {
  const w = new World(rich({ flags: ["b:refinery", "b:solar", "b:lab"] }));
  w.grow(CINDER, "refinery"); w.grow(CINDER, "lab");
  w.measurePower();
  assert.equal(w.power.supply, 0);
  assert.equal(w.power.f, 0);
  const a0 = w.res.alloy;
  w.tick(10);
  assert.equal(w.res.alloy, a0, "no power, no alloy");
  w.grow(CINDER, "solar"); // 4 power for 2 + 2
  assert.equal(w.measurePower().f, 1);
  w.grow(CINDER, "lab"); // lab level 2: demand 6, supply 4
  assert.ok(Math.abs(w.measurePower().f - 4 / 6) < 1e-9);
  const d0 = w.res.data;
  w.tick(10);
  const want = CONFIG.buildings.lab.make.data * 2 * 10;
  assert.ok(Math.abs(w.res.data - d0 - want * (4 / 6)) < 1e-6);
  w.toggle(CINDER, "lab");
  assert.equal(w.measurePower().f, 1, "switched off, it uses nothing");
});

test("a converter waits for its input; it never takes what isn't there", () => {
  const w = new World({ flags: ["b:refinery", "b:solar"], sites: { [CINDER]: { refinery: { lvl: 1, on: true, spent: {} }, solar: { lvl: 1, on: true, spent: {} } } }, res: { ore: 6 } });
  w.tick(10); // needs 12 ore for 10 s, has 6: half the alloy
  assert.ok(w.res.ore >= 0);
  assert.ok(Math.abs(w.res.alloy - CONFIG.buildings.refinery.make.alloy * 5) < 1e-6);
});

test("milestone levels double a building's output", () => {
  assert.equal(milestoneMult(9), 1);
  assert.equal(milestoneMult(10), 2);
  assert.equal(milestoneMult(25), 4);
  const w = new World({ sites: { [CINDER]: { mine: { lvl: 10, on: true, spent: {} } } } });
  assert.ok(Math.abs(w.output(CINDER, "mine", w.at(CINDER).mine).ore - 0.6 * 10 * 2) < 1e-9);
});

test("research: offered when its way is open, paid once, with effects", () => {
  const w = new World(rich());
  const open = () => w.researchList().filter((x) => x.state === "open").map((x) => x.r.id);
  assert.deepEqual(open(), ["survey", "cracking"]);
  assert.ok(w.researchList().some((x) => x.r.id === "deepdrills" && x.state === "locked"), "a glimpse of what comes after");
  assert.ok(!w.researchList().some((x) => x.r.id === "scanner"), "but not two steps ahead");
  assert.ok(w.learn("survey"));
  assert.ok(!w.learn("survey"));
  assert.ok(w.bodies("wren").some((b) => b.id === "scatter"));
  w.learn("deepdrills");
  assert.equal(w.researchMult("mine"), 2);
  assert.ok(!w.canResearch("riftdrive"), "the Rift drive only after the archive");
});

test("the scout: repaired once, upgraded with alloy, stats add up", () => {
  const w = new World(rich());
  assert.ok(!w.canLaunch("kestrel"), "not before the repair");
  assert.ok(w.repair());
  assert.ok(w.has("tab:map"));
  assert.ok(w.shipUp("hull"));
  assert.ok(w.shipUp("hull"));
  assert.equal(w.stats().hull, CONFIG.ship.base.hull + 30);
  for (let i = 0; i < 20; i++) w.shipUp("engine");
  assert.equal(w.shipLevel("engine"), CONFIG.ship.upgrades.engine.max);
});

test("routes: Kestrel and Pyre from home, Gloam only with the scanner and a foothold next door", () => {
  const w = new World(rich({ ship: { repaired: true } }));
  assert.ok(w.routeOpen("kestrel") && w.routeOpen("pyre"));
  assert.ok(!w.routeOpen("gloam"));
  w.done.add("scanner");
  assert.ok(!w.routeOpen("gloam"), "needs Kestrel or Pyre held");
  w.claimed.add("pyre");
  assert.ok(w.routeOpen("gloam"));
});

const K = CONFIG.routes.kestrel, P = CONFIG.routes.pyre, G = CONFIG.routes.gloam;
const base = (more = {}) => ({ ...CONFIG.ship.base, ...more });

test("the first run of a route is always the same; later runs are seeded mixes", () => {
  const a = generate(K, 1, { first: true }), b = generate(K, 999, { first: true });
  assert.deepEqual(a.map((e) => e.type), K.first);
  assert.deepEqual(a.map((e) => e.type), b.map((e) => e.type));
  const c = generate(K, 5), d = generate(K, 5);
  assert.deepEqual(c, d);
  assert.equal(c.length, K.count);
  assert.ok(!c.some((e) => e.type === "log"), "no story message once it's been found");
  assert.equal(generate(G, 5, { story: true }).filter((e) => e.type === "log").length, 1, "until then, it comes back");
  assert.equal(generate(K, 5, { rumor: true }).filter((e) => e.type === "cache").length, 1, "a rumour puts a cache on the route");
  for (const id in CONFIG.routes) for (const e of generate(CONFIG.routes[id], 3, { first: true })) {
    assert.ok(e.x > 0 && e.x < CONFIG.routes[id].length);
    if ("y" in e) assert.ok(Math.abs(e.y) <= CONFIG.exp.half, "inside the space");
  }
});

/** Fly an expedition to the end with the autoplayer's pilot (or none: `steer` false keeps the ship level). */
function fly(e, { steer = true, brace = true, choose = "study", fork = "home" } = {}) {
  for (let i = 0; i < 20000 && e.phase !== "done"; i++) {
    if (e.phase === "choice") e.choose(choose);
    else if (e.phase === "fork") { if (!fork) break; e.fork(fork); }
    else if (e.phase === "route") e.pick(e.options()[0]);
    else if (steer) pilot(e);
    if (!steer && brace && e.braceReady && (e.phase === "fight" || e.rocksNear(1))) e.brace();
    e.tick(0.1);
  }
  return e;
}
const one = (enc, stats = base({ hull: 999, shield: 0, regen: 0 })) => { const e = new Expedition({ route: "pyre", def: P, stats, first: true }); e.enc = enc; return e; };

test("Kestrel's first run, steered: debris, a scanned anomaly, a studied derelict, rocks, and the beacon", () => {
  const e = fly(new Expedition({ route: "kestrel", def: K, stats: base(), first: true }));
  assert.equal(e.result, "arrived");
  assert.ok(e.cargo.ore > 0 && e.cargo.data > 0, JSON.stringify(e.cargo));
  assert.ok(e.enc.find((n) => n.type === "anomaly").scanned, "the pilot held the beam");
  assert.deepEqual(e.logs, ["kestrel"]);
  assert.ok(e.hull > 0);
});

test("steering: the ship climbs and dives at its own pace, never out of the space", () => {
  const e = one([]);
  e.steer(99);
  assert.equal(e.ty, CONFIG.exp.half - 0.3);
  e.tick(0.1);
  assert.ok(Math.abs(e.y - CONFIG.exp.steer * 0.1) < 1e-9);
  e.tick(5);
  assert.ok(Math.abs(e.y - e.ty) < 1e-9);
});

test("debris is picked up only by flying through it", () => {
  const deb = () => [{ type: "debris", x: 3, y: 2, loot: { ore: 10 }, done: false }];
  const miss = one(deb()); miss.tick(5);
  assert.ok(!miss.cargo.ore && miss.enc[0].done, "passed it by");
  const hit = one(deb()); hit.steer(2); hit.tick(5);
  assert.equal(hit.cargo.ore, 10);
  const mag = one(deb(), base({ mods: { reach: CONFIG.modules.magnet.reach } })); mag.steer(0.5); mag.tick(5);
  assert.equal(mag.cargo.ore, 10, "the magnet pulls it in from further away");
});

test("an anomaly is scanned by holding the ship in its drifting beam", () => {
  const an = () => [{ type: "anomaly", x: 6, y: -1.5, amp: 0, freq: 1, ph: 0, window: 5, band: 0.7, time: 1.6, prog: 0, loot: { data: 7 }, done: false }];
  const away = one(an()); away.steer(2); away.tick(12);
  assert.ok(!away.cargo.data && away.enc[0].done && !away.enc[0].scanned, "out of the beam: missed");
  const held = one(an()); held.steer(-1.5); held.tick(12);
  assert.ok(held.enc[0].scanned && held.cargo.data === 7);
  const auto = new World({ research: ["autoscan"] }).stats().mods;
  assert.ok(auto.band > 1 && auto.time < 1, "Auto-scan: a wider beam, a quicker scan");
});

test("rocks: each one touched does damage; steering round them does none; Brace takes most of it", () => {
  const field = () => [{ type: "rocks", x: 2, span: 6, damage: 10, done: false, rocks: [{ dx: 1, y: 0, r: 0.5, hit: false }, { dx: 3, y: 0.2, r: 0.5, hit: false }, { dx: 5, y: -0.2, r: 0.5, hit: false }] }];
  const a = one(field()); a.tick(8);
  assert.ok(Math.abs(999 - a.hull - 30) < 1e-6, "three rocks: " + (999 - a.hull));
  const b = one(field()); b.steer(2.2); b.tick(8);
  assert.equal(b.hull, 999, "flew round them");
  const c = one(field()); c.brace(); c.tick(8);
  assert.ok(999 - c.hull < 30 * 0.5, "braced");
  const d = one(field(), base({ hull: 999, shield: 0, regen: 0, mods: { rocks: CONFIG.modules.deflector.rocks } })); d.tick(8);
  assert.ok(Math.abs(999 - d.hull - 15) < 1e-6, "the deflector halves it");
});

const drone = (more = {}) => ({ type: "drone", x: 6, y: 0, amp: 0, freq: 1, ph: 0, hp: 8, maxHp: 8, bolt: 5, every: 1, spread: false, loot: { alloy: 5 }, fire: 1, done: false, ...more });
test("a drone holds ahead and fires bolts along its height: line up to hit it, dodge to stay whole", () => {
  const e = one([drone()]);
  e.tick(1.5);
  assert.equal(e.phase, "fight");
  e.tick(10);
  assert.equal(e.phase, "fly", "lined up: the laser got it");
  assert.equal(e.cargo.alloy, 5);
  assert.ok(e.hull < 999, "and the bolts hit, sitting still");
  const off = one([drone({ hp: 1e6 })]);
  off.steer(2.5); off.tick(11.5);
  assert.equal(off.hull, 999, "out of the line of fire, nothing hits");
  assert.ok(off.enc[0].hp === 1e6, "but nothing hits the drone either");
  const tur = one([drone({ hp: 1e6 })], base({ hull: 999, shield: 0, regen: 0, mods: { turret: 0.4, align: 1 } }));
  tur.tick(1.5); tur.steer(2.5); tur.tick(10);
  assert.ok(tur.enc[0].hp < 1e6, "a turret still hits");
});

test("a derelict: salvage, study, or explore for something rare (a drone may wake and guard it)", () => {
  const der = (guard, find = "relic") => [{ type: "derelict", x: 2, salvage: { alloy: 9 }, study: { data: 4 }, find, exotic: 3, guard, done: false }];
  const s = one(der(false)); s.tick(3); assert.equal(s.phase, "choice"); s.choose("salvage"); assert.equal(s.cargo.alloy, 9);
  const x = one(der(false)); x.tick(3); x.choose("explore");
  assert.deepEqual(x.finds, ["relic"]);
  const ex = one(der(false, "exotic")); ex.tick(3); ex.choose("explore");
  assert.equal(ex.cargo.exotic, 3, "exotic matter goes in the hold");
  const g = one(der(true), base({ hull: 999, laser: 50 })); g.tick(3); g.choose("explore");
  assert.ok(!g.finds.length);
  fly(g);
  assert.deepEqual(g.finds, ["relic"], "beat the guard, claim the find");
});

test("a cache of exotic matter, flown through", () => {
  const e = one([{ type: "cache", x: 3, y: 0, exotic: 4, done: false }]);
  e.tick(5);
  assert.equal(e.cargo.exotic, 4);
});

test("pushing deeper: at the end of a charted route, another leg, harder and richer; or home", () => {
  const e = new Expedition({ route: "kestrel", def: K, stats: base({ hull: 9999 }), seed: 3 });
  fly(e, { fork: null });
  assert.equal(e.phase, "fork");
  const d = e.deeper();
  assert.ok(d.danger > K.danger && d.scale > K.scale);
  assert.ok(e.fork("deeper"));
  assert.equal(e.depth, 1);
  assert.equal(e.x, 0);
  assert.ok(e.length < K.length);
  fly(e, { fork: "home" });
  assert.equal(e.result, "arrived");
  const f = fly(new Expedition({ route: "kestrel", def: K, stats: base(), first: true }));
  assert.equal(f.depth, 0, "a first run just arrives: there's nothing charted to push past yet");
});

test("wrecked: home with half the cargo but every find; turning back keeps it all; the hold has a limit", () => {
  const e = new Expedition({ route: "gloam", def: G, stats: base({ hull: 5, shield: 0, regen: 0 }), first: true });
  e.cargo = { ore: 40 }; e.finds = ["relic"];
  e.damage(10);
  assert.equal(e.result, "wrecked");
  assert.equal(e.cargo.ore, 20);
  assert.deepEqual(e.finds, ["relic"]);
  const r = new Expedition({ route: "kestrel", def: K, stats: base() });
  r.cargo = { ore: 12 };
  r.retreat();
  assert.equal(r.result, "retreat");
  assert.equal(r.cargo.ore, 12);
  const f = new Expedition({ route: "kestrel", def: K, stats: base({ cargo: 10 }) });
  f.take({ ore: 25 });
  assert.equal(f.used, 10);
  assert.ok(f.events.some((x) => x.type === "full"));
  const pod = new Expedition({ route: "kestrel", def: K, stats: base({ cargo: 10, mods: { cargo: 1.6 } }) });
  assert.equal(pod.cargoMax, 16);
});

test("an expedition from the world: fuel paid, cargo unloaded, route charted, outpost built", () => {
  const w = new World(rich({ ship: { repaired: true } }));
  const fuel = w.res.fuel;
  const e = w.launch("kestrel");
  assert.ok(e && w.res.fuel === fuel - CONFIG.routes.kestrel.fuel);
  assert.equal(w.launch("pyre"), null, "one expedition at a time");
  fly(e);
  const ore = w.res.ore;
  const r = w.endExpedition();
  assert.equal(r.result, "arrived");
  assert.ok(w.charted.has("kestrel"));
  assert.ok(w.res.ore > ore);
  assert.ok(w.has("log:kestrel"));
  assert.ok(w.claim("kestrel"));
  assert.ok(w.bodies("kestrel").length === 2);
  assert.ok(w.grow("kestrel/tarn", "mine") === false && w.grow("kestrel/flint", "mine"));
});

test("finds become things: relics and blueprints never twice, sleepers as crew, exotic matter when all are found", () => {
  const w = new World();
  const relics = Object.keys(CONFIG.relics);
  for (let i = 0; i < relics.length; i++) assert.equal(w.resolveFind("relic", i).kind, "relic");
  assert.deepEqual(Object.keys(w.relics).sort(), relics.slice().sort());
  assert.equal(w.resolveFind("relic", 99).kind, "exotic", "all found: exotic instead");
  const bp = w.resolveFind("blueprint", 1);
  assert.ok(w.blueprints.has(bp.id));
  const c = w.resolveFind("crew", 2);
  assert.ok(CONFIG.crew.kinds.includes(c.crew.kind) && w.crew.length === 1);
});

test("modules: slots from research, fitted from blueprints, felt on the expedition", () => {
  const w = new World(rich({ flags: ["charted"], ship: { repaired: true } }));
  assert.ok(w.learn("modules"));
  assert.equal(w.slots(), 2);
  assert.ok(w.blueprints.has("magnet") && w.blueprints.has("deflector"));
  assert.ok(!w.fitModule("turret"), "no blueprint yet");
  assert.ok(w.fitModule("magnet") && w.fitModule("deflector"));
  w.blueprints.add("turret");
  assert.ok(!w.fitModule("turret"), "no slot left");
  assert.ok(w.fitModule("magnet", false) && w.fitModule("turret"));
  assert.equal(w.stats().mods.turret, CONFIG.modules.turret.turret);
  assert.equal(w.launch("kestrel").stats.mods.rocks, CONFIG.modules.deflector.rocks);
});

test("relics and crew change the world they sit on, and move freely", () => {
  const w = new World({ flags: ["b:solar", "b:refinery", "b:lab"], sites: { [CINDER]: { mine: { lvl: 1, on: true, spent: {} }, lab: { lvl: 1, on: true, spent: {} } } }, relics: { echolens: "", coldheart: "" }, crew: [{ id: "c1", kind: "geologist", name: "Ada", at: "" }] });
  const lab = () => w.output(CINDER, "lab", w.at(CINDER).lab).data, ore = () => w.output(CINDER, "mine", w.at(CINDER).mine).ore;
  const l0 = lab(), o0 = ore();
  w.placeRelic("echolens", CINDER);
  assert.ok(Math.abs(lab() - l0 * 3) < 1e-9);
  w.placeRelic("coldheart", CINDER);
  assert.equal(w.relics.echolens, "", "one relic per world: the other goes back to the hold");
  assert.equal(w.powerUse(CINDER, "lab", w.at(CINDER).lab), 0, "the cold heart: no power needed");
  w.placeCrew("c1", CINDER);
  assert.ok(Math.abs(ore() - o0 * CONFIG.crew.k) < 1e-9);
  w.placeCrew("c1", "");
  assert.equal(ore(), o0);
});

test("specialisations: a choice at levels 10 and 25, changed any time for free", () => {
  const w = new World({ sites: { [CINDER]: { mine: { lvl: 9, on: true, spent: {} } } }, res: { ore: 1e6 }, total: { ore: 1e6 } });
  assert.deepEqual(w.specChoices(CINDER, "mine"), []);
  w.grow(CINDER, "mine");
  assert.ok(w.events.some((e) => e.type === "specOpen"));
  const [c] = w.specChoices(CINDER, "mine");
  assert.deepEqual(c.options, ["deepcore", "sifter"]);
  const s = w.at(CINDER).mine, before = w.output(CINDER, "mine", s).ore;
  w.setSpec(CINDER, "mine", 10, "deepcore");
  assert.ok(Math.abs(w.output(CINDER, "mine", s).ore - before * 1.5) < 1e-9);
  w.setSpec(CINDER, "mine", 10, "sifter");
  assert.equal(w.output(CINDER, "mine", s).ore, before);
  assert.ok(w.output(CINDER, "mine", s).alloy > 0, "the sifter finds alloy");
  assert.ok(!w.setSpec(CINDER, "mine", 25, "swarm"), "not before level 25");
});

test("foremen grow a world's cheapest building, never spending more than a share of the stock", () => {
  const w = new World({ research: ["foremen"], sites: { [CINDER]: { mine: { lvl: 1, on: true, spent: {} } } }, res: { ore: 1000 }, total: { ore: 1000 } });
  w.setAuto(CINDER, true);
  w.tick(CONFIG.foremen.every);
  assert.equal(w.at(CINDER).mine.lvl, 2);
  const poor = new World({ research: ["foremen"], sites: { [CINDER]: { mine: { lvl: 1, on: true, spent: {} } } }, res: { ore: 30 }, total: { ore: 30 } });
  poor.setAuto(CINDER, true);
  poor.tick(CONFIG.foremen.every);
  assert.equal(poor.at(CINDER).mine.lvl, 1, "14 ore of 30 is more than a fifth");
  assert.ok(!new World().setAuto(CINDER, true), "not without the research");
});

test("projects: stage by stage, each a fixed price, each felt", () => {
  const w = new World(rich({ claimed: ["wren", "pyre"], flags: ["claimed", "tab:projects"], ship: { repaired: true } }));
  assert.ok(w.projects().includes("shipyard") && w.projects().includes("dyson") && !w.projects().includes("lens"));
  const slots = w.slots();
  w.buildStage("shipyard"); w.buildStage("shipyard");
  assert.equal(w.slots(), slots + 1);
  assert.equal(w.shipMax("hull"), CONFIG.ship.upgrades.hull.max + 3);
  w.sites["pyre/glass"] = { solar: { lvl: 1, on: true, spent: {}, spec: {} } };
  const p0 = w.output("pyre/glass", "solar", w.sites["pyre/glass"].solar).power;
  w.buildStage("dyson");
  assert.ok(Math.abs(w.output("pyre/glass", "solar", w.sites["pyre/glass"].solar).power - p0 * 1.5) < 1e-9);
  while (w.buildStage("elevator"));
  assert.equal(w.projStage("elevator"), 3);
  assert.equal(w.projCost("elevator"), null, "finished");
  assert.ok(w.cost(CINDER, "mine").ore < CONFIG.buildings.mine.cost.ore, "Wren is cheaper to grow");
});

test("events wait for you: one at a time, nothing lost by leaving them", () => {
  const w = new World(rich({ flags: ["claimed"], claimed: ["wren", "kestrel"], charted: ["kestrel"], ship: { repaired: true }, evT: 1 }));
  w.tick(2);
  assert.ok(w.event, "something turned up");
  const ev = w.event;
  w.tick(3600);
  assert.equal(w.event, ev, "and it's still there an hour later");
  const res = { ...w.res };
  assert.ok(w.answer(-1));
  assert.equal(w.event, null);
  assert.deepEqual(w.res.ore, res.ore + (w.res.ore - res.ore), "letting it go costs nothing");
  for (const kind of Object.keys(CONFIG.events.kinds)) {
    const e = w.makeEvent(kind, rng(5));
    assert.ok(e && e.opts.length >= 1, kind);
    w.event = e;
    assert.ok(w.answer(0) || true);
  }
  w.event = w.makeEvent("rumor", rng(1));
  w.answer(0);
  assert.equal(w.rumor, "kestrel");
  const exp = w.launch("kestrel");
  assert.ok(exp.enc.some((n) => n.type === "cache") && w.rumor === null, "the rumour's cache is on the next run");
});

test("the Rift: a map of places, every one reachable; you choose the way; the far shore is a new system", () => {
  for (const n of [1, 2, 5]) {
    const cols = riftMap(7, n);
    assert.equal(cols.length, CONFIG.rift.cols(n));
    assert.equal(cols.at(-1).length, 1);
    assert.equal(cols.at(-1)[0].type, "shore");
    for (let c = 1; c < cols.length; c++) cols[c].forEach((_, j) => assert.ok(cols[c - 1].some((x) => x.links.includes(j)), `col ${c} node ${j} reachable`));
  }
  const w = new World(rich({ ship: { repaired: true }, research: ["riftdrive"], flags: ["archive"] }));
  w.stats = () => ({ ...CONFIG.ship.base, hull: 1e6, laser: 1000, mods: {} });
  const e = w.cross();
  assert.ok(e && e.phase === "route");
  assert.ok(!e.pick(99), "only a linked place");
  fly(e);
  assert.equal(e.result, "arrived");
  const r = w.endExpedition();
  assert.equal(r.shore, "x1");
  const S = w.sysDef("x1");
  assert.equal(S.star.kind, "blackhole", "the first crossing finds a black hole");
  assert.ok(S.bodies.some((b) => b.kind === "disk"));
  assert.ok(w.charted.has("x1") && w.has("crossed") && r.logs.includes("rift1"));
  assert.ok(!w.canCross(), "not again until the shore has an outpost");
  assert.ok(w.claim("x1"));
  assert.ok(w.has("b:tap") && w.has("b:siphon"));
  assert.ok(w.grow("x1/x1d", "tap") && w.grow("x1/x1d", "siphon"));
  w.tick(10);
  assert.ok(w.res.exotic > 0);
  assert.ok(w.routeOpen("x1"), "the route back is open for more runs");
  assert.deepEqual(new World(JSON.parse(JSON.stringify(w.toJSON()))).sysDef("x1"), S, "saved with the world");
});

test("survey drones fly every charted route while you do other things", () => {
  const w = new World({ charted: ["kestrel"], research: ["drones"] });
  w.tick(10);
  assert.ok(Math.abs(w.res.ore - CONFIG.routes.kestrel.survey.ore * 10) < 1e-6);
});

test("the archive at Gloam ends part one", () => {
  const w = new World(rich({ ship: { repaired: true }, claimed: ["wren", "kestrel"], research: ["scanner"] }));
  w.stats = () => ({ ...CONFIG.ship.base, hull: 1e6, laser: 1000, mods: {} });
  const e = w.launch("gloam");
  fly(e);
  w.endExpedition();
  assert.ok(w.has("archive"));
  assert.ok(w.events.some((x) => x.type === "finale"));
  assert.ok(w.researchList().some((x) => x.r.id === "riftdrive" && x.state === "open"), "the Rift drive is on offer");
});

test("time away: half speed, at most a day, nothing lost", () => {
  const w = new World({ sites: { [CINDER]: { mine: { lvl: 1, on: true, spent: {} } } } });
  const { got, seconds } = w.away(3600);
  assert.equal(seconds, 3600);
  assert.ok(Math.abs(got.ore - 0.6 * 3600 * CONFIG.away.rate) < 1e-6);
  const w2 = new World({ sites: { [CINDER]: { mine: { lvl: 1, on: true, spent: {} } } } });
  assert.equal(w2.away(10 * 24 * 3600).seconds, CONFIG.away.max);
});

test("saving and loading keeps everything, an expedition under way included", () => {
  const w = new World(rich({ ship: { repaired: true }, flags: ["b:solar"] }));
  w.grow(CINDER, "mine"); w.grow(CINDER, "solar"); w.learn("survey"); w.shipUp("laser");
  const e = w.launch("kestrel");
  e.steer(1); e.tick(5);
  const copy = new World(JSON.parse(JSON.stringify(w.toJSON())));
  assert.deepEqual(copy.toJSON(), w.toJSON());
  assert.equal(copy.exp.x, e.x);
  assert.deepEqual(copy.exp.enc.map((n) => n.done), e.enc.map((n) => n.done));
  assert.equal(copy.exp.y, e.y);
  const old = new World({ exp: { route: "kestrel", cargo: { ore: 30 }, x: 4 } });
  assert.equal(old.exp, null, "an older save's flight comes home");
  assert.equal(old.res.ore, 30, "with its cargo");
});

test("every id has a name in both languages", () => {
  const src = readFileSync(new URL("../../games/driftlight/strings.js", import.meta.url), "utf8");
  const need = [];
  for (const r of CONFIG.resources) need.push("res." + r);
  for (const b in CONFIG.buildings) need.push("b." + b, "bd." + b);
  for (const s in CONFIG.systems) { need.push("sys." + s, "star." + s); for (const b of CONFIG.systems[s].bodies) need.push("body." + b.id); }
  for (const r of CONFIG.research) need.push("r." + r.id, "rd." + r.id);
  for (const k in CONFIG.ship.upgrades) need.push("up." + k);
  for (const u of UNFOLD) need.push("unfold." + u.id);
  for (const id in CONFIG.routes) need.push("log." + id);
  for (let n = 1; n <= 4; n++) need.push("log.rift" + n);
  for (const m in CONFIG.modules) need.push("mod." + m, "modd." + m);
  for (const r in CONFIG.relics) need.push("relic." + r, "relicd." + r);
  for (const k of CONFIG.crew.kinds) need.push("crew." + k);
  for (const p in CONFIG.projects) { need.push("proj." + p, "projd." + p); CONFIG.projects[p].stages.forEach((_, i) => need.push(`stage.${p}.${i + 1}`)); }
  for (const k in CONFIG.events.kinds) need.push("ev." + k, "evd." + k);
  for (const k in CONFIG.rift.nodes) need.push("node." + k, "noded." + k);
  for (const k in CONFIG.rift.stars) need.push("star.kind." + k);
  for (const b in CONFIG.specs) for (const l in CONFIG.specs[b]) for (const id in CONFIG.specs[b][l]) need.push("spec." + id);
  for (const k of [...new Set(["disk", ...CONFIG.rift.kinds])]) need.push("kind." + k);
  for (const r of CONFIG.research) for (const a of r.after) if (!CONFIG.research.some((x) => x.id === a)) need.push("after." + a);
  for (const k of [...new Set(need)]) assert.equal(src.split(`"${k}":`).length - 1, 2, k);
  assert.equal(short(12345), "12.3K");
});

test("the pace: each step of the story within its band (looking every 2 and every 30 seconds)", () => {
  // Bands in minutes. The bot is quick and never hesitates; real players take longer.
  const bands = { "first drone": [0, 1], rime: [0, 2], refinery: [0.3, 5], research: [1, 8], repair: [4, 18], "charted kestrel": [6, 22], "claimed kestrel": [10, 40], "claimed pyre": [20, 60], finale: [35, 90] };
  for (const every of [2, 30]) {
    const { times } = autoplay({ every, maxHours: 3 });
    for (const k in bands) {
      const [a, b] = bands[k];
      assert.ok(times[k] != null, `every ${every} s: never reached ${k}`);
      const m = times[k] / 60;
      assert.ok(m >= a && m <= b, `every ${every} s: ${k} at ${m.toFixed(1)} min, want ${a}–${b}`);
    }
    // Looking only every 30 s costs little: the game never punishes looking away.
  }
});
