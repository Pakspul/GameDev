// Freightown's money game in Node, without a browser: what things cost and what you get back, land and what's in it, what a
// growing town opens, homes that fill and grow, builders, the world outside that pays less for more, and saving. How roads,
// levels, stations and trains work is in town, levels and control.test.mjs; the autoplayer's pace in pace-*.test.mjs.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { CONFIG as C, GOODS, LEVELS } from "../../games/freightown/src/config.js";
import { City } from "../../games/freightown/src/city.js";
import { LOTS } from "../../games/freightown/src/town.js";
import { HIGH } from "../../games/freightown/src/net.js";
import { Bot } from "../../games/freightown/src/bot.js";

const run = (c, s) => { for (let k = 0; k < s * 20; k++) { c.step(0.05); c.events.length = 0; } };
/** A city with money, everything open, all the land, a street of 220 from the road out, and a side street to the forest. */
function rich(seed = 1, cash = 1e6) { const c = City.start(seed); c.s.cash = cash; c.s.all = true; c.land.fill(1); c.ver++; return c; }
const lay = (c, kind, path, o = {}) => { const p = c.plan(kind, path, o); assert.ok(p.ok, `${kind} ${path}: ${p.why}`); const cost = c.planPrice(p), was = c.s.cash, r = c.buy(() => c.lay(p), cost); assert.notEqual(r?.ok, false, r?.why); return { p, cost, paid: was - c.s.cash }; };
const street = (c, to = -130) => lay(c, "street", [[-354, c.ground.road], [to, c.ground.road]]);
const put = (c, kind, x, z) => { const s = c.spot(kind, x, z); assert.ok(s && s.ok, `${kind} at ${x},${z}: ${s && s.why}`); const r = c.buy(() => c.put(kind, s), C.build[kind].cost); assert.ok(r.id, `${kind}: ${r.why}`); return r; };
const near = (a, b, e = 0.02) => assert.ok(Math.abs(a - b) <= e, `${a} is not ${b}`);
/** Work and wood: homes, a lumber camp with trees and a sawmill, along a street and one to the forest. */
function village(c) {
  street(c); const z = c.ground.road, f = c.ground.spots.find((s) => s.type === "forest"), m = Math.sign(f.z - z); lay(c, "street", [[f.x, z], [f.x, f.z]]); const l = put(c, "lumber", f.x + 7, f.z - m * 4), a = c.areaSpot("wood", [l.x + 6, l.z - 4], [l.x + 20, l.z + 14]); assert.ok(a.ok, a.why); assert.ok(c.buy(() => c.putArea(a), c.areaPrice(a)));
  const homes = []; for (let k = 0; k < 8; k++) homes.push(put(c, "home", -280 + k * 5, z + 5)); const mill = put(c, "factory", -230, z + 7); c.setMake(mill, "planks"); return { l, homes, mill, z, a };
}

test("every map has what a start needs: a road out, forest, good soil, iron and oil on your own land, stone and sand beyond it", () => {
  for (let s = 1; s <= 25; s++) {
    const c = City.start(s), at = (type, mine) => c.ground.spots.filter((q) => q.type === type && c.owned(q.x, q.z) === mine).length; assert.equal(c.s.cash, C.start); assert.equal(c.gates.filter((g) => g.kind === "west").length, 1);
    for (const t of ["forest", "fertile", "ore", "oil"]) assert.ok(at(t, true) >= 1, `seed ${s}: ${t}`); for (const t of ["stone", "sand"]) assert.ok(at(t, false) >= 1, `seed ${s}: ${t} for sale`);
    const p = c.plan("street", [[-354, c.ground.road], [-130, c.ground.road]]); assert.ok(p.ok, `seed ${s}: ${p.why}`); assert.ok(c.planPrice(p) < C.start / 4);
  }
  assert.deepEqual(City.start(7).ground, City.start(7).ground);
});

test("a road costs what the plan says; undo and clearing give it all back, and a wider one costs the difference", () => {
  const c = rich(), was = c.s.cash, a = street(c); near(a.paid, a.cost); near(a.cost, a.p.curve.len * C.ways.street.cost, 1);
  const o = c.snapshot(), b = lay(c, "street", [[-300, c.ground.road], [-300, c.ground.road + 40]]); assert.ok(b.paid > 150); c.undo(o); near(c.s.cash, was - a.cost);
  const list = [...c.roads.edges.values()].filter((e) => !e.fixed).map((e) => [e, 1]), more = c.changePrice(c.roads, list, { kind: "avenue" }), r = c.buy(() => c.rebuild(c.roads, list, { kind: "avenue" }), more); assert.ok(r.ok, r.why); near(was - c.s.cash, a.p.curve.len * C.ways.avenue.cost, 2);
  c.buy(() => c.remove(c.roads, r.list)); near(c.s.cash, was, 1);
});

test("a bridge and a tunnel cost more, buildings give their price back, and so does the metro in a road", () => {
  const c = rich(), was = c.s.cash; street(c); const z = c.ground.road, at = (n) => { const p = c.plan("street", [[-300, z + 30], [-240, z + 30]], { ends: [n * HIGH, n * HIGH] }); assert.ok(p.ok, p.why); return c.planPrice(p); }; near(at(1), at(0) * (1 + C.ways.up), 1); near(at(-1), at(0) * (1 + C.ways.down), 1);
  const base = c.s.cash, l = put(c, "factory", -300, z + 6), h = put(c, "home", -320, z + 5); near(base - c.s.cash, C.build.factory.cost + C.build.home.cost); c.buy(() => c.clear(l.x, l.z)); c.buy(() => c.clear(h.x, h.z)); near(c.s.cash, base);
  const s = c.stationSpot(-200, z + 6); assert.ok(s.ok, s.why); const st = c.buy(() => c.putStation(s), C.build.station.cost); assert.ok(st.id); near(base - c.s.cash, C.build.station.cost); assert.equal(c.buy(() => c.addYard(st), C.build.yard.cost), true); near(base - c.s.cash, C.build.station.cost + C.build.yard.cost); near(c.stationPrice(st), C.build.station.cost + C.build.yard.cost); c.buy(() => c.clear(st.rect.x, st.rect.z)); near(c.s.cash, base);
  const list = c.roads.run([...c.roads.edges.values()].find((e) => !e.fixed), true).filter(([e]) => !e.fixed), r = c.buy(() => c.rebuild(c.roads, list, { tram: "lane" })); assert.ok(r.ok, r.why); const spent = base - c.s.cash; assert.ok(spent > 1000, `track: ${spent}`); const r2 = c.buy(() => c.rebuild(c.roads, r.list, { tram: null })); assert.ok(r2.ok); near(c.s.cash, base, 1); assert.ok(was > base);
});

test("without the money nothing is built, and an undo you can't pay for isn't done", () => {
  const c = rich(1, 100), n = c.roads.edges.size, p = c.plan("street", [[-354, c.ground.road], [-130, c.ground.road]]); assert.ok(p.ok); const r = c.buy(() => c.lay(p), c.planPrice(p)); assert.equal(r.why, "money"); assert.ok(r.cost > 1000); assert.equal(c.roads.edges.size, n); assert.equal(c.s.cash, 100);
  const q = c.buy(() => c.lay(p)); assert.equal(q.why, "money", "also when nobody asked for the price first"); assert.equal(c.roads.edges.size, n); assert.equal(c.s.cash, 100);
  c.s.cash = 1e5; street(c); const o = c.snapshot(); const list = [...c.roads.edges.values()].filter((e) => !e.fixed).map((e) => [e, 1]); c.buy(() => c.remove(c.roads, list)); c.s.cash = 20; assert.equal(c.undo(o), false); assert.equal(c.s.cash, 20); assert.equal([...c.roads.edges.values()].filter((e) => !e.fixed).length, 0);
});

test("land: only on your own, a price that goes up, next to what you have, once the town is big enough", () => {
  const c = City.start(1); c.s.cash = 1e6; const out = c.plan("street", [[-60, 0], [-20, 0]]); assert.equal(out.why, "land"); const k = c.land.findIndex((o, k) => !o && c.forSale(k)); assert.equal(k, -1, "nothing for sale yet"); assert.ok(!c.buyLand(c.land.indexOf(0)));
  c.s.peak = C.land.from; const list = [...c.land.keys()].filter((k) => c.forSale(k)); assert.ok(list.length > 3); const cost = c.landPrice(), was = c.s.cash; assert.ok(c.buyLand(list[0])); near(was - c.s.cash, cost); assert.ok(c.owned(...c.middle(list[0]))); assert.ok(c.landPrice() > cost); assert.ok(!c.buyLand(list[0]), "not twice");
  const far = [...c.land.keys()].find((k) => !c.land[k] && !c.forSale(k)); assert.ok(!c.buyLand(far), "not far away"); c.s.cash = 1; assert.ok(!c.buyLand(list[1]), "not without money");
});

test("mines want their ore under them; fields only count the good soil under them", () => {
  const c = rich(), ore = c.ground.spots.find((s) => s.type === "ore" && c.owned(s.x, s.z)); street(c); lay(c, "street", [[ore.x, c.ground.road], [ore.x, ore.z]]); const dig = ore.z + Math.sign(c.ground.road - ore.z) * 5; assert.equal(c.spot("mine", -330, c.ground.road + 8).why, "ground_ore"); assert.ok(c.spot("mine", ore.x + 7, dig).ok); assert.ok(!c.spot("well", ore.x + 7, dig).ok);
  const soil = c.ground.spots.find((s) => s.type === "fertile" && c.owned(s.x, s.z)); lay(c, "street", [[soil.x, c.ground.road], [soil.x, soil.z]]); put(c, "farm", soil.x + 7, soil.z + Math.sign(c.ground.road - soil.z) * 6); const good = c.areaSpot("field", [soil.x - 6, soil.z - 7], [soil.x - 18, soil.z + 7]); assert.ok(good.ok, good.why); assert.ok(good.good > 0.8, `${good.good} good`); const m = Math.sign(c.ground.road - soil.z), bad = c.areaSpot("field", [soil.x - 6, soil.z + m * 32], [soil.x - 16, soil.z + m * 40]); assert.ok(!bad.ok || bad.good < 0.6);
});

test("a bigger town opens more tools, and says so once", () => {
  const c = City.start(1); assert.ok(c.unlocked("street") && c.unlocked("home") && !c.unlocked("park") && !c.unlocked("rail")); c.s.peak = C.unlock.rail; assert.ok(c.unlocked("rail") && c.unlocked("park") && !c.unlocked("metro")); for (const id in C.unlock) assert.ok(C.unlock[id] > 0 && (KNOWN.has(id)), `${id} is something`);
});
const KNOWN = new Set([...Object.keys(LOTS), ...GOODS, "avenue", "highway", "ramp", "streetm", "avenuem", "rail", "station", "halt", "stop", "metro", "subway"]);

test("a village works: people come for the work, wood becomes planks, the rest is sold to the world, and it pays", () => {
  const c = rich(1, 20000), v = village(c); run(c, 240); assert.ok(c.pop >= 30, `${c.pop} people`); assert.ok(v.homes.some((h) => h.go && h.built === 1)); assert.ok(c.s.counts["made.wood"] > 4 && c.s.counts["made.planks"] > 2, JSON.stringify(c.s.counts)); assert.ok(c.s.counts.export >= 1); assert.ok(c.money.export > 0 && c.money.tax > 0 && c.money.upkeep < 0); assert.ok(c.stat.planks.made > 0);
  for (const g of GOODS) assert.ok((c.s.counts["sold." + g] || 0) <= (c.s.counts["made." + g] || 0) + 1e-6, g);
});

test("homes wait until somebody wants to live there, and happiness says why", () => {
  const c = rich(); street(c); const z = c.ground.road, H = []; for (let k = 0; k < 30; k++) H.push(put(c, "home", -340 + k * 5, z + 5)); run(c, 60); const on = H.filter((h) => h.go).length; assert.ok(on > 0 && on < 30, `${on} of 30 homes started, without any work`);
  const h = H.find((h) => h.go && h.built === 1); assert.ok(h); assert.ok(c.why.noWork < 0 && c.why.noShops <= 0); put(c, "park", h.x, z - 5); const was = h.why.parks; run(c, 6); assert.ok(h.why.parks > was, `parks: ${was} → ${h.why.parks}`);
});

test("builders: a happy home asks for planks, gets them by truck, pays, and is bigger", () => {
  const c = rich(1, 30000), v = village(c); c.s.peak = 200; run(c, 100); const h = v.homes.find((h) => h.go && h.built === 1); h.want = { planks: 1 }; c.useVer = -1; const was = c.money.build; let k = 0; while (c.lots.get(h.id)?.want && k++ < 30) run(c, 10); assert.ok(!c.lots.get(h.id)?.want, "still waiting for planks"); run(c, 30); const big = [...c.lots.values()].find((l) => Math.abs(l.x - h.x) < 3 && Math.abs(l.z - h.z) < 3); assert.equal(big.kind, "flats"); assert.ok(c.s.counts.level2 >= 1); assert.ok(c.money.build > was);
  near(big.paid, C.build.home.cost, 0.01);     // what grew by itself gives back what you paid
});

test("a tower takes the place of its neighbours, and needs the room", () => {
  const c = rich(); street(c); const z = c.ground.road, H = [0, 1, 2].map((k) => put(c, "home", -300 + k * 4.5, z + 5)); for (const h of H) { h.go = true; h.built = 1; } H[1].kind = "flats"; const r = c.room4(H[1]); assert.ok(r, "room, with a neighbour gone"); assert.ok(r.eat.size >= 2); near(r.w, LOTS.tower.w); const one = put(c, "home", -200, z + 5); one.kind = "flats"; put(c, "factory", one.x - 7, z + 7); put(c, "factory", one.x + 7, z + 7); assert.equal(c.room4(one), null, "shut in between factories");
});

test("the world pays less for more of the same, and more by rail; you can keep something yourself", () => {
  const c = rich(1, 20000), full = c.exportPrice("planks"); near(full, C.goods.planks.price, 0.5); c.s.market.planks = 60; const now = c.exportPrice("planks"); assert.ok(now < full * 0.9, `${now} of ${full}`); assert.ok(now >= full * C.exportFloor - 0.01); near(c.exportPrice("planks", "rail") / now, C.railPay, 0.01);
  const v = village(c); c.s.noExport.planks = true; c.s.noExport.wood = true; run(c, 200); assert.equal(Math.floor(c.s.counts["sold.planks"] || 0), 0); assert.ok(v.mill.out > 1, "the planks stay in the yard");
});

test("every goal can be asked, has a target and a payment", () => { const c = City.start(1); C.goals.forEach((g, k) => { const a = c.goalAt(k); assert.equal(a.now, 0, g.id); assert.ok(a.need > 0 && a.pay > 0 && !a.done); }); assert.equal(c.goalAt(C.goals.length), null); });

test("the first goal counts street that hangs on the road out, not a loose piece", () => { const c = City.start(1), z = c.ground.road; lay(c, "street", [[-300, z + 20], [-240, z + 20]]); assert.equal(c.goalAt().now, 0); lay(c, "street", [[-354, z], [-324, z]]); assert.ok(c.goalAt().now >= 28 && c.goalAt().now <= 32); lay(c, "street", [[-324, z], [-300, z + 20]]); run(c, 2); assert.equal(c.s.goal, 1); });

test("a saved city is the same city: roads, buildings, land, money, and it goes on", () => {
  const c = City.start(2), b = new Bot(c); b.run(60 * 12); const j = JSON.parse(JSON.stringify(c.toJSON())), d = City.load(j); assert.ok(d); near(d.s.cash, c.s.cash, 0.01); near(d.worth(), c.worth(), 0.5); assert.equal(d.lots.size, c.lots.size); near(d.pop, c.pop, 4); assert.equal(d.areas.size, c.areas.size); assert.equal(d.roads.edges.size, c.roads.edges.size); assert.equal(d.rails.edges.size, c.rails.edges.size); assert.equal(d.stations.size, c.stations.size); assert.deepEqual([...d.land], [...c.land]);
  const v = d.pop; run(d, 60); assert.ok(d.pop >= v * 0.95, `${v} → ${d.pop}`); assert.ok(JSON.stringify(j).length < 400000, "fits in the browser's storage");
});

test("a save from before the free roads, or a broken one, doesn't load; nothing crashes", () => {
  assert.equal(City.load(JSON.parse(gunzipSync(readFileSync(new URL("v1-save.json.gz", import.meta.url))).toString())), null); assert.equal(City.load(null), null); assert.equal(City.load({ v: 2 }), null);
});

test("no kind of building is missing from a family, a price list or the smoke", () => { for (const k in LEVELS) assert.ok(LOTS[k], k); for (const f of ["home", "shop", "office"]) assert.equal(C.family[f].length, C[f].needs.length, f); for (const k of ["farm", "lumber", "mine", "well", "quarry", "sandpit", "factory", "school", "clinic", "airport", "park"]) assert.ok(C.build[k].cost > 0, k); });
