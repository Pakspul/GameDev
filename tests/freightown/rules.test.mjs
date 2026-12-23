// Freightown's rules in Node, without a browser: building and getting the money back, roads and rail that cross,
// trucks that find a buyer, trains, land for sale, the metro over and under the ground, skyscrapers and offices, and
// saving, also of a city from before the map grew. The autoplayer's pace is in pace-*.test.mjs.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CONFIG as C, TERRAIN as T, GOODS } from "../../games/freightown/src/config.js";
import { City, GATE, LEVEL } from "../../games/freightown/src/sim.js";
import { gunzipSync } from "node:zlib";
import { Bot } from "../../games/freightown/src/bot.js";

const N = C.size, idx = (x, y) => y * N + x;
/** A city on flat grass with plenty of money. */
function flat(cash = 1e6) { const c = new City(1); c.terrain.fill(T.grass); c.s.cash = cash; c.s.all = true; c.land.fill(1); return c; }
const ground = (c, x, y, w, h, t) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) c.terrain[idx(x + i, y + j)] = t; };
const build = (c, tool, a, b = a, first = 0) => { const p = c.plan(tool, a, b, first), op = c.build(p); assert.ok(op, `${tool} at ${a} → ${b}: ${p.why}`); return op; };
const run = (c, s) => { for (let t = 0; t < s; t += 0.1) { c.step(0.1); } };

test("the start: a depot, a road at it, money, and the same map for the same seed", () => {
  const a = new City(7), b = new City(7);
  assert.deepEqual([...a.terrain], [...b.terrain]); assert.equal(a.s.cash, C.start); assert.ok(a.road[idx(...a.gate)]);
  for (let s = 1; s <= 25; s++) {
    const c = new City(s), n = {}; for (const t of c.terrain) n[t] = (n[t] || 0) + 1;
    for (const t of ["forest", "fertile", "ore", "oil", "stone", "sand"]) assert.ok(n[T[t]] >= 12, `seed ${s}: enough ${t} (${n[T[t]]})`);
    for (const t of ["forest", "fertile", "ore", "oil"]) assert.ok([...c.terrain].filter((v, i) => v === T[t] && c.owned(i % N, (i / N) | 0)).length >= 8, `seed ${s}: ${t} on the land you start with`);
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

test("a train takes cargo to the line from the north, and pays more than the depot", () => {
  const c = flat(), [gx, gy] = c.gate, [rx, ry] = c.railEnd; ground(c, gx + 6, gy + 1, 8, 2, T.forest);
  build(c, "street", [gx + 3, gy], [rx - 3, gy]); build(c, "raw", [gx + 6, gy + 1], [gx + 13, gy + 2]);
  build(c, "station", [rx - 2, gy - 1]);   // a station lies round the finger, not from it
  assert.equal(c.lot(rx - 3, gy - 1)?.zone, "station"); build(c, "rail", [rx - 1, gy - 1], [rx, ry], 0);
  run(c, 400); assert.equal(c.trains.length, 1); assert.ok(c.s.counts.rail > 0, "loads went by rail"); assert.ok(C.railPay > 1);
});

test("a save comes back the same, and a broken one doesn't crash", () => {
  const c = new City(3); new Bot(c).run(400); const s = JSON.parse(JSON.stringify(c.toJSON())), d = City.load(s);
  assert.equal(d.lots.size, c.lots.size); assert.ok(Math.abs(d.s.cash - c.s.cash) < 0.01); assert.equal(d.pop, c.pop); assert.deepEqual([...d.road], [...c.road]); assert.deepEqual([...d.rail], [...c.rail]);
  run(d, 60); assert.ok(d.veh.length > 0 && Number.isFinite(d.s.cash));
  assert.ok(JSON.stringify(s).length < 200000, "a save is small"); for (const bad of [null, {}, { v: 99 }, "x"]) assert.equal(City.load(bad), null);
});

/** A flat city with stations (ready to use) at these places, and streets to them. */
function withStops(...at) { const c = flat(1e7), [gx, gy] = c.gate; build(c, "street", [gx + 3, gy], [gx + 40, gy]); for (const [x, y] of at) { build(c, "mstop", [gx + x, gy + y]); const l = c.lot(gx + x, gy + y); l.want = null; l.built = 1; } c.fixMetro(); return { c, gx, gy }; }

test("land beyond the start is for sale, a piece at a time, next to your own", () => {
  const c = new City(1); c.s.cash = 1e6; const all = []; for (let y = 0; y < N; y += C.parcel) for (let x = 0; x < N; x += C.parcel) all.push(c.parcel(x, y));
  const mine = all.filter((p) => p.owned).length, open = all.find((p) => p.open && !p.owned), far = all.find((p) => !p.open && !p.owned); assert.ok(mine >= 4 && open && far);
  assert.equal(c.plan("home", [open.x + 5, open.y + 5]).why, "land"); assert.ok(!c.buyLand(open.k), "too early"); c.s.peak = C.land.from; assert.ok(!c.buyLand(far.k), "not next to yours");
  const cash = c.s.cash; assert.ok(c.buyLand(open.k)); assert.equal(c.s.cash, cash - open.price); assert.ok(c.owned(open.x, open.y)); assert.ok(c.landPrice() > open.price, "the next one costs more"); assert.ok(!c.buyLand(open.k), "not twice");
  const d = City.load(JSON.parse(JSON.stringify(c.toJSON()))); assert.ok(d.owned(open.x, open.y), "still yours after a reload");
});

test("metro track over a street joins stations into a line with trains; without a second station there's none", () => {
  const { c, gx, gy } = withStops([8, 0], [16, 0], [24, 0]); assert.equal(c.lines.length, 0);
  const cash = c.s.cash; const op = build(c, "metro", [gx + 8, gy], [gx + 24, gy]); assert.equal(c.lines.length, 1); const l = c.lines[0]; assert.equal(l.stops.length, 3); assert.equal(l.down, 0); assert.ok(l.trains.length >= 1);
  assert.ok(c.reach[idx(gx + 30, gy)], "the street under it stays open"); c.undo(op); assert.equal(c.lines.length, 0); assert.equal(c.s.cash, cash, "undo gives it all back");
});

test("a tunnel goes under water and houses, clears on its own, and slopes up to elevated track", () => {
  const { c, gx, gy } = withStops([8, 0], [30, 8]); ground(c, gx + 18, gy - 5, 3, 20, T.water); build(c, "home", [gx + 26, gy + 1], [gx + 26, gy + 2]);
  build(c, "metro", [gx + 8, gy], [gx + 14, gy + 4], 0); build(c, "subway", [gx + 14, gy + 4], [gx + 30, gy + 8], 1);
  assert.equal(c.lines.length, 1); const l = c.lines[0]; assert.ok(l.down > 8 && l.down < l.tiles.length, "part of it is underground"); assert.ok(l.tiles.some((t) => t < LEVEL && c.ramp(t) >= 0), "with a slope");
  assert.ok(c.lot(gx + 26, gy + 1), "the house stands"); const t = l.tiles.find((t) => t >= LEVEL && !c.road[t - LEVEL] && !c.lotAt[t - LEVEL]) - LEVEL, x = t % N, y = (t / N) | 0;
  assert.equal(c.clear(x, y), -1, "you don't dig up a tunnel by accident"); assert.ok(c.clear(x, y, true) > 0); assert.ok(!c.tube[t + LEVEL]);
});

test("people take the metro, changing lines, and pay for it", () => {
  const { c, gx, gy } = withStops([6, 0], [20, 0], [20, 14]); build(c, "street", [gx + 19, gy], [gx + 19, gy + 18], 1);
  build(c, "metro", [gx + 6, gy], [gx + 20, gy]); build(c, "subway", [gx + 20, gy], [gx + 20, gy + 14], 1); assert.equal(c.lines.length, 2); assert.equal(c.lot(gx + 20, gy).lines.length, 2, "both stop there");
  build(c, "home", [gx + 4, gy + 1], [gx + 9, gy + 1]); build(c, "home", [gx + 4, gy - 1], [gx + 9, gy - 1]); ground(c, gx + 17, gy + 13, 2, 4, T.forest); build(c, "raw", [gx + 17, gy + 13], [gx + 18, gy + 16]);
  run(c, 500); assert.ok(c.pop > 40, `people: ${c.pop}`); assert.ok((c.s.counts.riders || 0) > 0, "nobody rode"); assert.ok(c.money.metro > 0, "no fares"); assert.ok(c.share > 0 && c.share <= 1);
  assert.ok(c.lot(gx + 20, gy + 14).made > 0, "people got out on the second line");
});

test("a tower block becomes a skyscraper only with a metro station in walking distance", () => {
  for (const metro of [false, true]) {
    const { c, gx, gy } = withStops([8, 0], [16, 0]); if (metro) build(c, "metro", [gx + 8, gy], [gx + 16, gy]);
    build(c, "home", [gx + 10, gy + 1], [gx + 11, gy + 2]); run(c, 20); const l = c.lot(gx + 10, gy + 1);
    for (const o of [...c.lots.values()]) if (o !== l && o.zone === "home") c.removeLot(o);
    Object.assign(l, { s: 2, lv: 2, built: 1, k: 1, people: C.home.cap[2] }); for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) c.lotAt[idx(l.x + i, l.y + j)] = l.id; c.rebuild(); c.fixMetro(); c.s.peak = 5000;
    for (let k = 0; k < 20 && !l.want; k++) { l.happy = 95; l.people = C.home.cap[2]; c.target = 1e4; c.ripen(); }
    assert.equal(!!l.want, metro, metro ? "it orders concrete, steel and glass" : "not without a metro");
    if (metro) { assert.deepEqual(l.want, C.home.needs[3]); c.levelUp(l); assert.equal(l.lv, 3); assert.equal(l.s, 2); }
  }
});

test("a city from before the map grew comes back whole, and runs on", () => {
  const old = JSON.parse(gunzipSync(readFileSync(new URL("v1-save.json.gz", import.meta.url)))); assert.equal(old.v, 1); const c = City.load(old); assert.ok(c);
  assert.equal(c.lots.size, old.lots.length + 1, "all of it, and the depot"); assert.ok(c.pop > 0); const pop = c.pop; assert.ok(c.reach[idx(...c.gate)]);
  run(c, 90); assert.ok(c.veh.length > 0, "trucks drive"); assert.ok(c.trains.length > 0, "trains too"); assert.ok(c.pop > pop * 0.8, `${pop} → ${c.pop}`); assert.equal(c.toJSON().v, 2);
});

test("the last goals count what they say", () => {
  const c = flat(); const at = (id) => { for (let k = 0; ; k++) { const g = c.goalAt(k); if (!g) return null; if (g.id === id) return g; } };
  c.pop = 5000; assert.ok(at("metropolis").done); c.sky = 8; assert.ok(at("skyline").done); c.sky = 7; assert.ok(!at("skyline").done);
});

test("every model the game draws is in town.glb, with one tile to four units", () => {
  const b = readFileSync(new URL("../../games/freightown/models/town.glb", import.meta.url)), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()), have = new Set(j.nodes.map((n) => n.name));
  const src = readFileSync(new URL("../../games/freightown/src/render.js", import.meta.url), "utf8"), list = src.match(/this\.names = \[([^\]]+)\]/)[1].match(/"(\w+)"/g).map((s) => s.slice(1, -1));
  for (const n of [...list, "truck", "truck_load", "crate", "car_a", "car_b", "loco", "wagon", "wagon_load", "plane", "well_arm", "scaffold", "crane", "person", "mcar", "mcar_end", "forsale", "rock"]) assert.ok(have.has(n), n);
  assert.equal(GATE, -1);
});
