// Europe as a region of its own, in Node: blueprints (locked until a boss in their region hands them out, in a
// fixed order, and old saves get the ones they earned), the railway and the coast as pure functions the painter,
// the world and the generator share, the armoured train that follows the rails, gunboats that keep to the sea,
// Europe's blocks, its boss and the Harbour Raid mission.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { W, H, PARTS, ENEMIES, PATTERNS, BOSSES, START_SHIP, TRAIN, ref } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import * as L from "../../games/ironwing/src/levels/index.js";
import { BLOCKS } from "../../games/ironwing/src/levels/blocks.js";
import { bossTurn } from "../../games/ironwing/src/levels/generate.js";
import { MISSIONS, missionAt } from "../../games/ironwing/src/levels/missions/index.js";
import { railX, shoreX, seaWidth, railAt } from "../../games/ironwing/src/track.js";
import { EuropeGround } from "../../games/ironwing/src/render/regions/europe.js";
import { focusDps } from "../../games/ironwing/src/weapons.js";
import * as Shop from "../../games/ironwing/src/shop.js";
import { World } from "../../games/ironwing/src/engine.js";

const ship = () => Shop.cloneShip(START_SHIP);
const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
const level = (features, script, seed = 5) => ({ id: "test", world: "earth", region: "europe", length: 20000, hp: 1, seed, boss: null, map: { features }, script });
/** Step a world, calling `each(w)` after every step. */
function run(w, seconds, each) { for (let i = 0; i < seconds * 60 && !w.over; i++) { w.step(idle()); w.events.length = 0; if (each) each(w); } return w; }
const alive = (w, pred) => w.enemies.items.slice(0, w.enemies.n).filter((e) => e.alive && pred(e));

// ---- Blueprints ---------------------------------------------------------------------------------------------------
test("blueprint parts are locked until their blueprint is owned", () => {
  const bp = Shop.blueprintsOf("europe");
  assert.deepEqual(bp, ["twin", "dynamo"], "Europe's blueprints, in the order its bosses hand them out");
  const st = { credits: 99999, ship: ship(), bp: [] };
  assert.ok(!Shop.owns(st, "twin") && !Shop.canBuy(st, "front", "twin") && !Shop.buy(st, "front", "twin"));
  assert.equal(st.credits, 99999, "nothing paid");
  assert.ok(Shop.owns(st, "fan") && Shop.canBuy(st, "front", "fan"), "ordinary parts are never locked");
  st.bp.push("twin");
  assert.ok(Shop.buy(st, "front", "twin"));
  assert.equal(st.credits, 99999 - PARTS.twin.price);
  assert.ok(!Shop.canBuy({ credits: 99999, ship: ship() }, "gen", "dynamo"), "a save without a list owns none");
});

test("bosses hand out a region's blueprints one by one, in order, the first time each boss level is beaten", () => {
  assert.deepEqual(L.earnedBlueprints({}), []);
  assert.deepEqual(L.earnedBlueprints({ "europe-4": {}, "europe-6": {} }), [], "no boss, no blueprint");
  assert.deepEqual(L.earnedBlueprints({ "europe-5": {} }), ["twin"]);
  assert.deepEqual(L.earnedBlueprints({ "europe-5": {}, "europe-7": {} }), ["twin", "dynamo"], "the mission has a boss too");
  assert.deepEqual(L.earnedBlueprints({ "europe-10": {} }), ["twin"], "whichever boss comes first gives the first");
  assert.deepEqual(L.earnedBlueprints({ "europe-5": {}, "europe-7": {}, "europe-10": {}, "europe-15": {} }), ["twin", "dynamo"], "until all are found");
  assert.deepEqual(L.earnedBlueprints({ furnace: {}, "sahara-10": {} }), [], "the Sahara has no blueprints");
  assert.ok(L.hasBoss("europe-5") && L.hasBoss("europe-7") && !L.hasBoss("europe-6") && L.hasBoss("furnace"));
});

test("saved blueprints are checked; an old save gets the ones its beaten bosses earned", () => {
  assert.deepEqual(Shop.cleanBp(["twin", "twin", "nope", "fan", 3], null), ["twin"], "known blueprint parts, each once");
  assert.deepEqual(Shop.cleanBp("broken", null), []);
  // What loadSave does: the stored list plus what the finished levels earned, plus anything already fitted.
  const done = L.cleanDone({ "europe-5": { stars: 2, pct: 80 }, "europe-6": { stars: 1, pct: 60 } });
  assert.deepEqual(Shop.cleanBp([...[], ...L.earnedBlueprints(done)], ship()), ["twin"]);
  const fitted = { ...ship(), gen: { id: "dynamo", lv: 3 } };
  assert.deepEqual(Shop.cleanBp([], fitted), ["dynamo"], "a part on the ship is never locked");
});

test("Europe's blueprint parts are real parts: the twin cannon on the damage curve, the dynamo a strong generator", () => {
  for (const lv of [1, 5, 10, 20, 50]) {
    const k = focusDps("twin", lv) / (ref(lv) * PARTS.twin.mult);
    assert.ok(k > 0.97 && k < 1.03, `twin L${lv}: ${k.toFixed(3)}`);
  }
  assert.ok(PARTS.dynamo.rate[0] > PARTS.sun.rate[0] && PARTS.dynamo.cap[0] < PARTS.sun.cap[0], "more a second, a smaller store");
  assert.ok(Shop.shipPower({ ...ship(), front: { id: "twin", lv: 1 } }) > 1, "a better gun than the needle");
});

// ---- The railway and the coast -------------------------------------------------------------------------------------
test("the railway and the shoreline are one function for the painter and the world", () => {
  const rail = { type: "rail", from: 0, to: 4000, x: 200 }, coast = { type: "coast", from: 0, to: 3000, side: "right", w: 110 };
  const g = new EuropeGround(77, [rail, coast]);
  for (let m = 0; m < 4000; m += 37) {
    assert.equal(g.railX(rail, m), railX(77, rail, m));
    assert.ok(Math.abs(railX(77, rail, m) - 200) <= 30, "the rails wander at most 30 units");
    assert.equal(g.shore(coast, m), shoreX(77, coast, m));
  }
  assert.equal(railX(77, rail, 1234), railX(77, rail, 1234), "the same every time");
  assert.ok(seaWidth(77, coast, 1500) > 60 && seaWidth(77, coast, 3500) === 0, "open sea along the coast, none past it");
  assert.equal(railAt([rail], 5000), null);
});

test("an armoured train comes down the railway car by car, always on the rails, and stops at the line's end", () => {
  const rail = { type: "rail", from: 200, to: 2400, x: 160 };
  const w = new World({ level: level([rail], [{ at: 100, ground: "loco", cars: 3, x: 300 }]), ship: ship(), seed: 1, god: true });
  w.mounts.length = 0; // guns off: watch it drive
  let most = 0, off = 0;
  run(w, 40, (w) => {
    const cars = alive(w, (e) => e.def.rail);
    most = Math.max(most, cars.length);
    for (const e of cars) if (Math.abs(e.x - railX(w.level.seed, rail, e.m)) > 1e-9 || e.m < rail.from) off++;
    const ms = cars.map((e) => e.m).sort((a, b) => a - b);
    for (let i = 1; i < ms.length; i++) assert.ok(Math.abs(ms[i] - ms[i - 1] - TRAIN.gap) < 1e-6 || ms[i - 1] <= rail.from + 10, "the cars keep their gap");
  });
  assert.equal(most, 4, "the locomotive and three cars");
  assert.equal(off, 0, "every car on the rails, never past their end");
  assert.equal(w.spawned, 4);
  // No railway where it comes in: no train.
  const none = new World({ level: level([], [{ at: 100, ground: "loco", cars: 3, x: 180 }]), ship: ship(), seed: 1 });
  run(none, 8);
  assert.equal(none.spawned, 0);
});

test("shooting a train apart pays per car and leaves wrecks on the line", () => {
  const rail = { type: "rail", from: 0, to: 6000, x: 180 };
  const w = new World({ level: level([rail], [{ at: 60, ground: "loco", cars: 2, x: 180 }]), ship: ship(), seed: 2, god: true });
  w.mounts.length = 0;
  run(w, 9);
  const cars = alive(w, (e) => e.def.rail && e.y > 0);
  assert.ok(cars.length >= 2, "the train is on the screen");
  for (const e of cars) w.damage(e, 1e4);
  assert.equal(w.kills, cars.length);
  assert.ok(w.decals.length >= cars.length && w.decals.every((d) => ["loco", "gunwagon", "armorwagon"].includes(d.kind)), "a wreck for every car");
});

test("gunboats keep to the open sea of a coast, and only come where there is sea", () => {
  const coast = { type: "coast", from: 0, to: 6000, side: "left", w: 120 };
  const script = [0, 200, 400, 600].map((at) => ({ at, ground: "gunboat", x: 300 }));
  const w = new World({ level: level([coast], script, 9), ship: ship(), seed: 3, god: true });
  w.mounts.length = 0;
  let seen = 0, dry = 0;
  run(w, 40, (w) => {
    for (const e of alive(w, (e) => e.def.sea)) { seen++; if (!(e.x < shoreX(w.level.seed, coast, e.m) - 10)) dry++; }
  });
  assert.equal(w.spawned, 4);
  assert.ok(seen > 0);
  assert.equal(dry, 0, "every boat on the water, clear of the shore");
  // Sunk boats leave no crater on the water.
  const v = new World({ level: level([coast], [{ at: 0, ground: "gunboat", x: 40 }], 9), ship: ship(), seed: 3, god: true });
  run(v, 4);
  for (const e of alive(v, (e) => e.def.sea)) v.damage(e, 1e4);
  assert.equal(v.decals.length, 0);
  const land = new World({ level: level([], [{ at: 0, ground: "gunboat", x: 40 }]), ship: ship(), seed: 3 });
  run(land, 6);
  assert.equal(land.spawned, 0, "no sea, no boat");
});

// ---- Blocks, boss, mission, generated levels -----------------------------------------------------------------------
test("Europe's blocks on the ground use Europe's enemies and say what they need", () => {
  // Army bases fit every Earth region; the zeppelin's blocks are in the air (zeppelin.test.mjs).
  const own = BLOCKS.filter((b) => b.kind === "ground" && b.regions && b.regions.includes("europe") && !b.events.some((e) => e.base));
  assert.ok(own.length >= 4);
  for (const b of own) {
    assert.ok(["rail", "coast"].includes(b.needs), `${b.id}: needs`);
    for (const ev of b.events) {
      const t = ev.wave || ev.ground;
      assert.ok(ENEMIES[t], `${b.id}: ${t}`);
      if (ev.wave) assert.ok(PATHS[ev.path], `${b.id}: ${ev.path}`);
    }
    const first = ENEMIES[b.events[0].ground];
    assert.ok(first && (b.needs === "rail" ? first.rail : first.sea), `${b.id}: starts with what it needs`);
  }
});

test("the Bulwark is Europe's boss: valid, and the first boss Europe's boss levels meet", () => {
  const B = BOSSES.bulwark;
  assert.deepEqual(B.regions, ["europe"]);
  assert.equal(B.parts.filter((p) => p.core).length, 1);
  assert.ok(B.parts.some((p) => p.armor));
  for (const p of B.parts) if (p.fire) assert.ok(PATTERNS[p.fire], p.id);
  for (const ph of B.phases) for (const f of ph.fire) assert.ok(PATTERNS[f]);
  assert.equal(bossTurn("europe")[0], "bulwark");
  assert.deepEqual(bossTurn("sahara"), ["sentry", "hive", "crawler"], "the Sahara keeps its order");
  assert.equal(L.getLevel("europe-5").boss, "bulwark");
  assert.ok(L.getLevel("europe-10").boss, "the gate level has a boss");
});

test("the Harbour Raid is Europe 7: registered, valid, scaled by Europe's threat, with a boss", () => {
  const m = missionAt("europe", 7);
  assert.ok(m && MISSIONS.includes(m) && m.name === "harbour");
  assert.notEqual(m.n, L.gateOf("europe"), "not the gate level");
  const Lv = L.getLevel("europe-7");
  assert.equal(Lv.id, "europe-7");
  assert.equal(Lv.mission, "harbour");
  assert.equal(Lv.threat, +L.threatAt("europe", 7).toFixed(3));
  assert.equal(Lv.hp, Lv.threat);
  assert.ok(Lv.boss && BOSSES[Lv.boss]);
  for (const f of Lv.map.features) {
    assert.ok(EuropeGround.FEATURES.includes(f.type), f.type);
    assert.ok(f.from < f.to && f.from >= 0 && f.to <= Lv.length, `${f.type} inside`);
  }
  let last = -1;
  for (const ev of Lv.script) {
    assert.ok(ev.at >= last && ev.at < Lv.length, `@${ev.at} in order`);
    last = ev.at;
    if (ev.say) { assert.match(ev.say, /^tip\./); continue; }
    const t = ev.wave || ev.ground;
    assert.ok(ENEMIES[t], `@${ev.at}: ${t}`);
    if (ev.wave) assert.ok(PATHS[ev.path]);
    else assert.ok(ev.x >= 0 && ev.x <= W);
    // Its trains and boats find their rails and their sea when they come in.
    const top = ev.at + H + 20;
    if (ev.ground === "loco") assert.ok(railAt(Lv.map.features, top), `@${ev.at}: rails`);
    if (ev.ground === "gunboat") assert.ok(Lv.map.features.some((f) => f.type === "coast" && seaWidth(Lv.seed, f, top) >= 34), `@${ev.at}: sea`);
  }
  // Flown, every train and boat in it comes in.
  const w = new World({ level: Lv, ship: Shop.fullShip(ship(), 20), seed: 1, god: true });
  w.mounts.length = 0;
  const ids = new Set();
  run(w, 170, (w) => { for (const e of alive(w, (e) => e.def.rail || e.def.sea)) ids.add(e.id); });
  const want = Lv.script.filter((e) => e.ground === "gunboat").length + Lv.script.filter((e) => e.ground === "loco").reduce((a, e) => a + 1 + e.cars, 0);
  assert.equal(ids.size, want);
});

test("generated Europe levels bring trains and gunboats, always on rails and on the sea", () => {
  // Europe's own: a train, gunboats, or (since 2026-12-04) a zeppelin, which takes some of the budget.
  let own = 0, onMap = 0;
  for (let n = 1; n <= 40; n++) {
    const Lv = L.getLevel("europe-" + n);
    if (Lv.mission) continue;
    const map = Lv.script.some((e) => ENEMIES[e.ground] && (ENEMIES[e.ground].rail || ENEMIES[e.ground].sea));
    if (map) onMap++;
    if (map || Lv.script.some((e) => e.wave === "zeppelin")) own++;
    for (const ev of Lv.script) {
      const top = ev.at + H + 20;
      if (ev.ground === "loco") assert.ok(railAt(Lv.map.features, top), `europe-${n} @${ev.at}: rails`);
      if (ev.ground === "gunboat") assert.ok(Lv.map.features.some((f) => f.type === "coast" && seaWidth(Lv.seed, f, top) >= 34), `europe-${n} @${ev.at}: sea`);
    }
  }
  assert.ok(own >= 25, `${own} of 39 levels have Europe's own enemies`);
  assert.ok(onMap >= 17, `${onMap} of 39 levels have a train or gunboats`);
  for (let n = 6; n <= 30; n++) assert.ok(!L.getLevel("sahara-" + n).script.some((e) => e.ground === "loco" || e.ground === "gunboat"), "never in the Sahara");
});
