// Freightown's harbour and storage: where a terminal can stand, ships that stay in the water and never jump, bridges that
// stop them, a buffer that fills and empties, no load that gets lost, and in the money game prices, undo and saving.
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG as C } from "../../games/freightown/src/config.js";
import { Town, HEAP, LOTS } from "../../games/freightown/src/town.js";
import { City } from "../../games/freightown/src/city.js";
import { SHIP, PORT, stowage } from "../../games/freightown/src/ships.js";
import { Curve, HIGH } from "../../games/freightown/src/net.js";
import { bigCity } from "../../games/freightown/src/bigcity.js";

const run = (t, s, f) => { for (let k = 0; k < s * 20; k++) { t.step(0.05); if (f) f(k); t.events.length = 0; } };
const lay = (t, kind, path, o = {}) => { const p = t.plan(kind, path, o); assert.ok(p.ok, `${kind} ${path}: ${p.why}`); t.buy(() => t.lay(p)); return p; };
/** Land with a gentle river from north to south at x = 60, and a street along it at x = 26. */
const shore = (dx = 0) => { const t = new Town(3); t.brings = []; t.river = { curve: new Curve([[60, -400], [66, -130], [54, 130], [60, 400]]), half: 10 }; lay(t, "street", [[26 - dx, -60], [26 - dx, 60]]); return t; };
const port = (t, x = 34, z = 0) => { const s = t.spot("port", x, z); assert.ok(s && s.ok, `terminal: ${s && s.why}`); const l = t.put("port", s); l.built = 1; t.changed(); return l; };
const put = (t, kind, x, z, more) => { const s = t.spot(kind, x, z); assert.ok(s && s.ok, `${kind} at ${x},${z}: ${s && s.why}`); const l = t.put(kind, s, more); l.built = 1; return l; };
const inside = (l) => l.slots.reduce((a, s) => a + s.n, 0), fill = (l, g, n) => l.slots.filter((s) => !s.g).slice(0, Math.ceil(n / HEAP)).forEach((s) => { s.g = g; s.n = Math.min(HEAP, n); n -= s.n; });

test("a terminal needs a road along the river, not too far and not too near, and reaches the water", () => {
  const t = shore(), s = t.spot("port", 34, 0); assert.ok(s.ok, s.why); assert.ok(s.d >= PORT.min && s.d <= PORT.max); for (const u of [-0.5, 0, 0.5]) { assert.ok(t.wet(...t.world(s, u * s.w, -s.d / 2 - 1)) > -0.2, "water behind the quay"); assert.ok(t.wet(...t.world(s.berth, u * SHIP.len, 0)) > 0.5, "deep enough for a ship"); }
  assert.equal(shore(14).spot("port", 20, 0).why, "shore", "too far"); assert.equal(shore(-12).spot("port", 41, 0).why, "shore", "too near"); const far = new Town(3); far.river = null; lay(far, "street", [[0, 0], [40, 0]]); assert.equal(far.spot("port", 10, 5), null, "no river");
  port(t); assert.equal(t.spot("port", 34, 6).ok, false, "not on top of another"); const b = t.ships.ports[0].berth; assert.equal(t.plan("street", [[b.x - 3, b.z], [b.x + 40, b.z]], { ends: [HIGH, HIGH] }).ok, false, "no bridge over the ship"); assert.equal(t.at(b.x, b.z).lot.kind, "port", "a tap on the ship opens its terminal");
});

test("a low bridge stops ships; a level higher it doesn't", () => {
  const t = shore(), low = (z) => lay(t, "street", [[26, z], [100, z]]); low(-50); assert.ok(t.spot("port", 34, 0).ok, "still open on one side"); low(50); assert.equal(t.spot("port", 34, 0).why, "bridge");
  const e = [...t.roads.edges.values()].find((q) => q.curve.crossings(t.river.curve).length), r = t.relevel(t.roads, [[e, 1]], 1); assert.ok(r.ok, r.why); const l = port(t); assert.ok(t.ships.reached(l)); assert.deepEqual(t.ships.open(t.ships.quay(l).s).filter((o) => o).length, 1);
});

/** Follows the ship for a while: it stays in the water, off the quay, and never jumps. */
function follow(t, l, seconds) {
  const seen = new Set(); let was = null, trips = 0; run(t, seconds, () => {
    const q = t.ships.at(l); if (!q || q.phase === "away") { was = null; return; } seen.add(q.phase); if (Math.abs(q.z) > 380) { was = null; return; } const c = Math.cos(q.a), s = Math.sin(q.a), P = [[0, SHIP.len / 2 - 0.4], [0, -SHIP.len / 2 + 0.4], [1.9, 4], [-1.9, 4], [1.9, -8], [-1.9, -8]].map(([u, v]) => [q.x + u * c + v * s, q.z - u * s + v * c]);
    for (const [x, z] of P) { assert.ok(t.wet(x, z) > -0.9, `${q.phase}: on land by ${(-t.wet(x, z)).toFixed(1)}`); assert.ok(t.away(l, x, z) > 0, `${q.phase}: in the quay`); }
    if (was) { assert.ok(Math.hypot(q.x - was[0], q.z - was[1]) < 0.5, `${q.phase}: a jump`); const da = Math.abs(Math.atan2(Math.sin(q.a - was[2]), Math.cos(q.a - was[2]))); assert.ok(da < 0.05, `${q.phase}: turned ${da.toFixed(2)} at once`); } was = [q.x, q.z, q.a];
  }); trips = l.ships || 0; return { seen, trips };
}

test("a ship comes, loads, and sails on; where it can't it turns round and goes back", () => {
  const t = shore(), l = port(t); fill(l, "steel", 90); fill(l, "food", 40); const a = follow(t, l, 420); assert.ok(a.trips >= 1, `${a.trips} ships`); assert.ok(a.seen.has("out") && !a.seen.has("turn"), "straight on"); assert.ok(t.stats.out >= SHIP.least);
  for (const z of [-50, 50]) { const t = shore(), k = lay(t, "street", [[26, z], [100, z]]), l = port(t); void k; fill(l, "steel", 90); const b = follow(t, l, 420); assert.ok(b.trips >= 1); assert.ok(b.seen.has("back") && b.seen.has("turn") && b.seen.has("out"), [...b.seen].join()); }
});

test("a ship waits for a load, brings what the world sends, and every place in its hold is another one", () => {
  const t = shore(), l = port(t); run(t, 330); assert.equal(l.ships || 0, 0, "with nothing in the yard it stays"); assert.equal(t.ships.at(l).phase, "load"); fill(l, "steel", 20); run(t, 60); assert.equal(l.ships, 1);
  const u = shore(), m = port(u); u.brings = ["cars", "electronics"]; run(u, 220); assert.ok(u.has(m, "cars") > 5 && u.has(m, "electronics") > 5, "unloaded"); assert.equal(u.ships.at(m).cargo.length, 0); fill(m, "cars", 24); const n = u.has(m, "cars"); run(u, 30); assert.equal(u.has(m, "cars"), n, "what it brought doesn't go back aboard");
  const S = new Set(Array.from({ length: SHIP.hold }, (_, j) => stowage(j).slice(0, 3).join())); assert.equal(S.size, SHIP.hold); assert.equal(SHIP.hold, SHIP.bays * SHIP.rows * SHIP.tiers);
});

test("storage: fills to half before the world gets anything, hands it out when somebody wants it, and nothing gets lost", () => {
  const t = new Town(3); t.river = null; t.brings = []; lay(t, "street", [[-150, 0], [60, 0]]); t.gate(t.roads, -156, 0, 0, 0, "west"); lay(t, "street", [[-156, 0], [-150, 0]]); const f = put(t, "factory", 0, 7, { make: "steel" }), d = put(t, "depot", 14, 7), all = () => f.out + inside(d) + t.stats.out + t.traffic.list.reduce((a, v) => a + (v.kind === "truck" ? v.n : 0), 0);
  let made = 0; const feed = (n) => { f.out += n; made += n; }; for (let k = 0; k < 4; k++) { feed(3); run(t, 14); } assert.ok(inside(d) >= 9, `${inside(d)} in storage`); assert.equal(t.stats.out, 0); for (let k = 0; k < 14; k++) { feed(3); run(t, 14); } assert.ok(t.stats.out > 0, "the rest leaves"); assert.ok(inside(d) >= HEAP / 2 && inside(d) <= HEAP, "one good takes one piece of it"); assert.ok(Math.abs(all() - made) < 0.01, `${all()} of ${made}`);
  const was = inside(d), g = put(t, "factory", 28, 7, { make: "furniture" }); run(t, 40); assert.ok(g.stock.steel >= 5, `${g.stock.steel} steel at the furniture factory`); assert.ok(inside(d) < was, "out of storage");
  d.only = "planks"; assert.equal(t.space(d, "steel"), 0); assert.ok(t.space(d, "planks") >= HEAP); d.only = null;
});

test("goods on their way to an empty yard have a place when they arrive", () => {
  const t = shore(), d = put(t, "depot", 20, 0); d.coming = { steel: 3, food: 3 }; assert.equal(t.space(d, "planks"), 0); assert.equal(t.space(d, "food"), HEAP - 3); d.coming = { steel: 3 }; assert.equal(t.space(d, "planks"), HEAP); t.brings = ["cars", "electronics"]; const l = port(t); for (const [k, g] of ["steel", "food", "planks", "glass", "stone", "sand", "wood", "ore"].entries()) Object.assign(l.slots[k], { g, n: 5 }); assert.equal(t.space(l, "concrete"), 0, "the last two are for what ships bring"); assert.equal(t.space(l, "cars"), HEAP);
});

/** A city that owns the land up to the river, with a street along it. */
function riverside(seed = 1) {
  const c = City.start(seed); c.s.cash = 1e6; c.s.all = true; c.land.fill(1); c.ver++; const R = c.river.curve; for (let s = 260; s < 560; s += 12) for (const m of [1, -1]) {
    const P = [-28, 0, 28].map((u) => { const o = R.at(s + u); return [o.x - o.tz * m * 38, o.z + o.tx * m * 38]; }), p = c.plan("street", P); if (!p.ok) continue; const was = c.snapshot(); c.buy(() => c.lay(p)); const o = R.at(s), r = c.spot("port", o.x - o.tz * m * 28, o.z + o.tx * m * 28); if (r && r.ok) return { c, r }; c.undo(was);
  } return null;
}

test("in the money game: room for a terminal on every map, its price, undo, a better price over sea, and it's all in the save", () => {
  for (let s = 1; s <= 12; s++) assert.ok(riverside(s), `map ${s}`); const { c, r } = riverside(1), was = c.s.cash, o = c.snapshot(), l = c.buy(() => c.put("port", r), C.build.port.cost); assert.ok(l.id, l.why); assert.equal(Math.round(was - c.s.cash), C.build.port.cost); c.undo(o); assert.equal(Math.round(c.s.cash), Math.round(was)); assert.equal(c.ships.ports.length, 0); const p = c.buy(() => c.put("port", c.spot("port", r.x, r.z)), C.build.port.cost); p.built = 1; c.changed();
  const price = c.exportPrice("steel"); assert.ok(c.exportPrice("steel", "sea") > c.exportPrice("steel", "rail") && c.exportPrice("steel", "rail") > price); fill(p, "steel", 60); run(c, 330); assert.ok(p.ships >= 1 || c.ships.at(p).cargo.length > 0, "a ship came"); c.s.noExport.food = true; assert.equal(c.bySeaToo("food"), false);
  fill(p, "glass", 20); const q = c.ships.at(p); c.ships.list = []; c.ships.add(p, ["steel", "steel", "glass"]); void q; const e = City.load(JSON.parse(JSON.stringify(c))), n = e.ships.ports[0]; assert.ok(n, "the terminal is in the save"); assert.equal(n.d, p.d); assert.deepEqual(n.slots, p.slots.map((s) => ({ g: s.g, n: Math.round(s.n * 100) / 100 }))); assert.deepEqual(e.ships.at(n).cargo, ["steel", "steel", "glass"]); assert.ok(n.e, "it has its road"); assert.ok(e.ships.reached(n)); run(e, 20);
  const cash = e.s.cash, sold = e.s.counts.export || 0, aboard = e.ships.at(n).cargo.length; assert.ok(aboard > 3, "it goes on loading"); e.ships.leave(e.ships.at(n), n); assert.ok(e.s.cash - cash > 3 * C.goods.steel.price * C.exportFloor); assert.equal(e.s.counts.export - sold, aboard); assert.equal(e.s.counts.ships >= 1, true);
});

test("a save from before the harbour keeps its place in the goals", () => {
  const c = City.start(1), j = JSON.parse(JSON.stringify(c)), at = C.goals.findIndex((g) => g.id === "ships"), old = (n) => { const o = structuredClone(j); delete o.s.goals; o.s.goal = n; return City.load(o).s.goal; }; assert.equal(old(3), 3); assert.equal(old(at), at, "the harbour comes next"); assert.equal(old(at + 1), at + 2); j.s.goal = at + 1; assert.equal(City.load(j).s.goal, at + 1);
});

test("the finished city has its harbour: ships come and go, and storage never holds more than fits", () => {
  const { town: t, stock } = bigCity(), l = t.ships.ports[0]; assert.equal(t.ships.ports.length, 1); assert.ok(t.ships.reached(l)); stock(); assert.equal(t.ships.at(l).phase, "load"); run(t, 300); assert.ok(l.ships >= 1); assert.ok(l.moved > 60, `${l.moved} loads over the quay`);
  for (const q of t.lots.values()) if (q.slots) for (const s of q.slots) assert.ok(s.n >= 0 && s.n <= HEAP + 0.01 && (s.n === 0) === !s.g, `${q.kind}: ${s.g} ${s.n}`); assert.ok([...t.lots.values()].filter((q) => q.kind === "depot" && Math.hypot(q.x - l.x, q.z - l.z) < 75).length >= 12, "storage around it"); assert.equal(LOTS.depot.slots, 2);
});
