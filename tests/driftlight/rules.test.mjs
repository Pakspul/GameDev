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
import { Expedition, generate } from "../../games/driftlight/src/expedition.js";
import { autoplay } from "../../games/driftlight/src/bot.js";

const rich = (extra = {}) => ({ res: { ore: 1e6, ice: 1e6, alloy: 1e6, fuel: 1e6, data: 1e6 }, total: { ore: 1e6, ice: 1e6, alloy: 1e6, fuel: 1e6, data: 1e6 }, ...extra });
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
  assert.ok(!w.canResearch("riftdrive"), "the Rift drive is a teaser: never offered in this part");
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

test("the first run of a route is always the same; later runs are seeded mixes", () => {
  const a = generate("kestrel", 1, true), b = generate("kestrel", 999, true);
  assert.deepEqual(a.map((e) => e.type), CONFIG.routes.kestrel.first);
  assert.deepEqual(a.map((e) => e.type), b.map((e) => e.type));
  const c = generate("kestrel", 5, false), d = generate("kestrel", 5, false);
  assert.deepEqual(c, d);
  assert.equal(c.length, CONFIG.routes.kestrel.count);
  assert.ok(!c.some((e) => e.type === "log"), "no story message once it's been found");
  assert.equal(generate("gloam", 5, false, true).filter((e) => e.type === "log").length, 1, "until then, it comes back");
  for (const id in CONFIG.routes) for (const e of generate(id, 3, true)) assert.ok(e.x > 0 && e.x < CONFIG.routes[id].length);
});

/** Fly an expedition to the end with a simple pilot. */
function fly(e, { brace = true, scan = true, choose = "study" } = {}) {
  for (let i = 0; i < 4000 && e.phase !== "done"; i++) {
    if (e.phase === "choice") e.choose(choose);
    if (brace && e.braceReady && (e.phase === "fight" || e.rocksNear(1))) e.brace();
    if (scan && e.scanTarget()) e.scan();
    e.tick(0.1);
  }
  return e;
}

test("Kestrel's first run: debris, a scanned anomaly, a studied derelict, rocks, and the beacon", () => {
  const e = fly(new Expedition({ route: "kestrel", stats: CONFIG.ship.base, first: true }));
  assert.equal(e.result, "arrived");
  assert.ok(e.cargo.ore > 0 && e.cargo.data > 0);
  assert.deepEqual(e.logs, ["kestrel"]);
  assert.ok(e.hull > 0);
});

test("an anomaly not scanned is gone; Auto-scan scans it", () => {
  const miss = fly(new Expedition({ route: "kestrel", stats: CONFIG.ship.base, first: true }), { scan: false, choose: "salvage" });
  assert.ok(!miss.cargo.data, "no data: anomaly missed, derelict salvaged");
  const auto = fly(new Expedition({ route: "kestrel", stats: CONFIG.ship.base, first: true, auto: true }), { scan: false, choose: "salvage" });
  assert.ok(auto.cargo.data > 0);
});

test("Brace takes most of a rock swarm's damage", () => {
  const swarm = () => { const e = new Expedition({ route: "pyre", stats: { ...CONFIG.ship.base, hull: 999, shield: 0, regen: 0 }, first: true }); e.enc = [{ type: "rocks", x: 2, span: 6, damage: 30, done: false }]; return e; };
  const a = fly(swarm(), { brace: false }), b = fly(swarm(), { brace: true });
  assert.ok(Math.abs(999 - a.hull - 30) < 1e-6);
  assert.ok(999 - b.hull < 30 * 0.5, "braced: " + (999 - b.hull));
});

test("a drone stops the ship and fights; a destroyed drone leaves alloy", () => {
  const e = new Expedition({ route: "pyre", stats: CONFIG.ship.base, first: true });
  e.enc = [{ type: "drone", x: 1, hp: 8, maxHp: 8, dps: 1, loot: { alloy: 5 }, done: false }];
  e.tick(1);
  assert.equal(e.phase, "fight");
  fly(e);
  assert.equal(e.result, "arrived");
  assert.equal(e.cargo.alloy, 5);
});

test("wrecked: home with half the cargo; turning back keeps it all; the hold has a limit", () => {
  const e = new Expedition({ route: "gloam", stats: { ...CONFIG.ship.base, hull: 5, shield: 0, regen: 0 }, first: true });
  e.cargo = { ore: 40 };
  e.damage(10);
  assert.equal(e.result, "wrecked");
  assert.equal(e.cargo.ore, 20);
  const r = new Expedition({ route: "kestrel", stats: CONFIG.ship.base });
  r.cargo = { ore: 12 };
  r.retreat();
  assert.equal(r.result, "retreat");
  assert.equal(r.cargo.ore, 12);
  const f = new Expedition({ route: "kestrel", stats: { ...CONFIG.ship.base, cargo: 10 } });
  f.take({ ore: 25 });
  assert.equal(f.used, 10);
  assert.ok(f.events.some((x) => x.type === "full"));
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

test("survey drones fly every charted route while you do other things", () => {
  const w = new World({ charted: ["kestrel"], research: ["drones"] });
  w.tick(10);
  assert.ok(Math.abs(w.res.ore - CONFIG.routes.kestrel.survey.ore * 10) < 1e-6);
});

test("the archive at Gloam ends this part of the story", () => {
  const w = new World(rich({ ship: { repaired: true }, claimed: ["wren", "kestrel"], research: ["scanner"] }));
  w.stats = () => ({ ...CONFIG.ship.base, hull: 1e6, laser: 1000 });
  const e = w.launch("gloam");
  fly(e);
  w.endExpedition();
  assert.ok(w.has("archive"));
  assert.ok(w.events.some((x) => x.type === "finale"));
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
  e.tick(5); e.scan();
  const copy = new World(JSON.parse(JSON.stringify(w.toJSON())));
  assert.deepEqual(copy.toJSON(), w.toJSON());
  assert.equal(copy.exp.x, e.x);
  assert.deepEqual(copy.exp.enc.map((n) => n.done), e.enc.map((n) => n.done));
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
  for (const k of need) assert.equal(src.split(`"${k}":`).length - 1, 2, k);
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
