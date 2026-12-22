// Freightown's rules in Node, without a browser: building and getting the money back, roads and rail that cross,
// trucks that find a buyer, trains, saving, and the autoplayer's pace on two maps held to bands.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CONFIG as C, TERRAIN as T, GOODS } from "../../games/freightown/src/config.js";
import { City, GATE } from "../../games/freightown/src/sim.js";
import { Bot } from "../../games/freightown/src/bot.js";

const N = C.size, idx = (x, y) => y * N + x;
/** A city on flat grass with plenty of money. */
function flat(cash = 1e6) { const c = new City(1); c.terrain.fill(T.grass); c.s.cash = cash; c.s.all = true; return c; }
const ground = (c, x, y, w, h, t) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) c.terrain[idx(x + i, y + j)] = t; };
const build = (c, tool, a, b = a, first = 0) => { const p = c.plan(tool, a, b, first), op = c.build(p); assert.ok(op, `${tool} at ${a} → ${b}: ${p.why}`); return op; };
const run = (c, s) => { for (let t = 0; t < s; t += 0.1) { c.step(0.1); } };

test("the start: a depot, a road at it, money, and the same map for the same seed", () => {
  const a = new City(7), b = new City(7);
  assert.deepEqual([...a.terrain], [...b.terrain]); assert.equal(a.s.cash, C.start); assert.ok(a.road[idx(...a.gate)]);
  for (let s = 1; s <= 25; s++) {
    const c = new City(s), n = {}; for (const t of c.terrain) n[t] = (n[t] || 0) + 1;
    for (const t of ["forest", "fertile", "ore", "oil"]) assert.ok(n[T[t]] >= 12, `seed ${s}: enough ${t} (${n[T[t]]})`);
  }
});

test("a street costs what the plan says, undo and clearing give it all back", () => {
  const c = flat(), [gx, gy] = c.gate, before = c.s.cash;
  const p = c.plan("street", [gx + 3, gy], [gx + 9, gy + 4], 0);
  assert.equal(p.cost, C.roads[1].cost * 10); const op = c.build(p);
  assert.equal(c.s.cash, before - p.cost); assert.ok(c.reach[idx(gx + 9, gy + 4)], "the depot reaches it");
  c.undo(op); assert.equal(c.s.cash, before); assert.ok(!c.road[idx(gx + 9, gy)]);
  build(c, "street", [gx + 3, gy], [gx + 9, gy]); build(c, "avenue", [gx + 3, gy], [gx + 9, gy]); build(c, "ind", [gx + 5, gy + 1]);
  c.clear(gx + 6, gy + 2); for (let x = gx + 4; x <= gx + 9; x++) c.clear(x, gy);
  assert.equal(Math.round(c.s.cash), before - (C.roads[2].cost - C.roads[1].cost), "only the widened start of the road is still paid for");
});

test("you can't build on water, on something else, or without the money or the residents", () => {
  const c = flat(), [gx, gy] = c.gate; ground(c, 20, 20, 3, 3, T.water);
  assert.equal(c.plan("home", [20, 20]).why, "water"); assert.ok(c.plan("street", [19, 21], [24, 21]).cost > 5 * C.roads[1].cost, "a bridge costs more");
  assert.equal(c.plan("home", [gx, gy]).why, "taken"); assert.equal(c.plan("raw", [30, 30]).why, "ground");
  c.s.cash = 10; assert.equal(c.build(c.plan("home", [10, 30])), null); assert.equal(c.s.cash, 10);
  c.s.all = false; for (const t of ["avenue", "rail", "airport", "park"]) assert.equal(c.unlocked(t), false, t);
});

test("a tap for something of two by two picks the way it fits, at the road", () => {
  const c = flat(), [gx, gy] = c.gate; build(c, "street", [gx + 3, gy], [gx + 12, gy]);
  for (const [dy, top] of [[1, 1], [-1, -2]]) { const it = c.plan("ind", [gx + 6, gy + dy]).items[0]; assert.ok(it.ok); assert.equal(it.y, gy + top, "right against the road"); }
});

test("rail crosses a road straight on only, and the road stays open", () => {
  const c = flat(), [gx, gy] = c.gate; build(c, "street", [gx + 3, gy], [gx + 12, gy]);
  build(c, "rail", [gx + 8, gy - 4], [gx + 8, gy + 4]); assert.ok(c.cross[idx(gx + 8, gy)]);
  assert.ok(c.reach[idx(gx + 12, gy)], "the road goes on past the crossing");
  assert.equal(c.build(c.plan("rail", [gx + 5, gy], [gx + 5, gy + 3], 1)), null, "not from the middle of a road");
});

test("raw material goes to a factory when one wants it, else to the depot, and pays where it's used up", () => {
  const c = flat(), [gx, gy] = c.gate; ground(c, gx + 6, gy + 1, 4, 2, T.forest);
  build(c, "street", [gx + 3, gy], [gx + 14, gy]); build(c, "raw", [gx + 6, gy + 1], [gx + 9, gy + 2]);
  assert.equal([...c.lots.values()].filter((l) => l.zone === "raw").length, 2);
  run(c, 120); assert.ok(c.s.counts["sold.wood"] > 0, "wood is exported"); assert.ok(c.money.export > 0);
  build(c, "ind", [gx + 11, gy + 1]); run(c, 180);
  const mill = c.lot(gx + 11, gy + 1); assert.equal(mill.recipe, "planks", "it picks what the ground around it gives"); assert.ok(c.s.counts["made.planks"] > 0 && c.s.counts["sold.planks"] > 0, "planks made and sold");
  c.s.noExport.planks = true; run(c, 40); const n = c.s.counts["sold.planks"]; run(c, 60); assert.ok(c.s.counts["sold.planks"] - n <= 1, "no export, no sale");
  c.setRecipe(mill, "food"); assert.equal(mill.recipe, "food"); run(c, 5);
});

test("nothing works without a road, and clearing one doesn't lose the game", () => {
  const c = flat(), [gx, gy] = c.gate; ground(c, gx + 6, gy + 1, 2, 2, T.forest);
  build(c, "raw", [gx + 6, gy + 1]); run(c, 20); assert.ok(!c.lot(gx + 6, gy + 1).k);
  build(c, "street", [gx + 3, gy], [gx + 10, gy]); run(c, 60); assert.ok(c.veh.length > 0);
  for (let x = gx + 4; x <= gx + 10; x++) c.clear(x, gy); run(c, 30); assert.equal(c.veh.length, 0, "no truck is left on a road that's gone");
});

test("a train takes cargo to the north edge, and pays more than the depot", () => {
  const c = flat(), [gx, gy] = c.gate, [rx] = c.railGate; ground(c, gx + 6, gy + 1, 8, 2, T.forest);
  build(c, "street", [gx + 3, gy], [rx - 3, gy]); build(c, "raw", [gx + 6, gy + 1], [gx + 13, gy + 2]);
  build(c, "station", [rx - 2, gy - 1]);   // a station lies round the finger, not from it
  assert.equal(c.lot(rx - 3, gy - 1)?.zone, "station"); build(c, "rail", [rx - 1, gy - 1], [rx, 0], 0);
  run(c, 400); assert.equal(c.trains.length, 1); assert.ok(c.s.counts.rail > 0, "loads went by rail"); assert.ok(C.railPay > 1);
});

test("a save comes back the same, and a broken one doesn't crash", () => {
  const c = new City(3); new Bot(c).run(400); const s = JSON.parse(JSON.stringify(c.toJSON())), d = City.load(s);
  assert.equal(d.lots.size, c.lots.size); assert.ok(Math.abs(d.s.cash - c.s.cash) < 0.01); assert.equal(d.pop, c.pop); assert.deepEqual([...d.road], [...c.road]); assert.deepEqual([...d.rail], [...c.rail]);
  run(d, 60); assert.ok(d.veh.length > 0 && Number.isFinite(d.s.cash));
  assert.ok(JSON.stringify(s).length < 200000, "a save is small"); for (const bad of [null, {}, { v: 99 }, "x"]) assert.equal(City.load(bad), null);
});

for (const seed of [1, 2]) test(`the autoplayer's pace, map ${seed}: a village in 3 minutes, a real city in 25, and cargo that adds up`, () => {
  const c = new City(seed), b = new Bot(c), at = (m) => { b.run(m * 60 - c.s.time); return c.pop; };
  const p3 = at(3), p10 = at(10), p25 = at(25);
  assert.ok(p3 > 60 && p3 < 260, `3 min: ${p3}`); assert.ok(p10 > 300 && p10 < 1000, `10 min: ${p10}`); assert.ok(p25 > 900, `25 min: ${p25}`);
  assert.equal(c.goalAt(), null, "every goal can be done"); assert.ok(c.s.cash > 0);
  for (const g of GOODS) { const made = c.s.counts["made." + g] || 0, sold = c.s.counts["sold." + g] || 0; assert.ok(made > 0, g + " is made"); assert.ok(sold <= made, `${g}: never more sold (${sold}) than made (${made})`); }
  for (const l of c.lots.values()) for (const o of [l.out, l.inp, l.coming]) for (const g in o) assert.ok(o[g] > -1e-6, `${l.zone} has ${o[g]} ${g}`);
});

test("every model the game draws is in town.glb, with one tile to four units", () => {
  const b = readFileSync(new URL("../../games/freightown/models/town.glb", import.meta.url)), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()), have = new Set(j.nodes.map((n) => n.name));
  const src = readFileSync(new URL("../../games/freightown/src/render.js", import.meta.url), "utf8"), list = src.match(/this\.names = \[([^\]]+)\]/)[1].match(/"(\w+)"/g).map((s) => s.slice(1, -1));
  for (const n of [...list, "truck", "truck_load", "crate", "car_a", "car_b", "loco", "wagon", "wagon_load", "plane"]) assert.ok(have.has(n), n);
  assert.equal(GATE, -1);
});
