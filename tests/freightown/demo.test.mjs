// The demo city (games/freightown/demo/): the fixed city fits, what the finger draws follows the rules, and cargo really
// travels: by truck, over the station's storage, by train.
import { test } from "node:test";
import assert from "node:assert/strict";
import { demoCity } from "../../games/freightown/demo/city.js";
import { Town, HEAP } from "../../games/freightown/demo/town.js";
import { HIGH } from "../../games/freightown/demo/net.js";

const run = (t, s) => { for (let k = 0; k < s * 20; k++) { t.step(0.05); t.events.length = 0; } };
const lay = (t, kind, path, o = {}) => { const p = t.plan(kind, path, o); assert.ok(p.ok, `${kind} ${path}: ${p.why}`); t.lay(p); return p; };
/** A bare piece of land without the river. */
const bare = () => { const t = new Town(3); t.river = null; return t; };
const place = (t, kind, x, z, more) => { const s = t.spot(kind, x, z); assert.ok(s && s.ok, `${kind} at ${x},${z}`); const l = t.put(kind, s, more); l.built = 1; return l; };

test("the demo city: everything fits, every time the same", () => {
  const a = demoCity(), b = demoCity(), sum = (c) => [...c.town.lots.values()].map((l) => `${l.kind}${l.x.toFixed(2)},${l.z.toFixed(2)}`).join();
  assert.deepEqual(a.lost, []); assert.equal(sum(a), sum(b)); const t = a.town; for (const l of t.lots.values()) assert.ok(l.e, `${l.kind} has a road`);
  assert.equal([...t.stations.values()].length, 3); assert.ok(t.trains.list.length >= 3); assert.equal(t.lines.length, 1); assert.ok(t.crossings.length >= 1);
  const kinds = new Set([...t.roads.edges.values()].map((e) => e.kind)); assert.deepEqual([...kinds].sort(), ["avenue", "highway", "ramp", "street"]);
  const L = [...t.lots.values()]; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) if (Math.hypot(L[i].x - L[j].x, L[i].z - L[j].z) < 12) assert.ok(!t.overlap(L[i], L[j]), `${L[i].kind} and ${L[j].kind} overlap`);
});

test("the demo city keeps going: traffic, trains, factories, metro", () => {
  const { town: t } = demoCity(); let there = 0; const step = t.traffic.step.bind(t.traffic); t.traffic.step = (dt) => { const g = step(dt); for (const v of g) if (v.there) there++; return g; };
  run(t, 200); assert.ok(there > 500, `${there} vehicles arrived`); assert.ok((t.traffic.towed || 0) < 8, `${t.traffic.towed} towed`); assert.ok(t.stats.rail > 40, `${t.stats.rail} loads by train`); assert.ok(t.stats.made > 40); assert.ok(t.stats.rides > 500);
  for (const s of t.stations.values()) for (const q of s.slots) assert.ok(q.n >= 0 && q.n <= HEAP + 0.01);
  for (const v of t.traffic.list) assert.ok(Number.isFinite(v.x + v.z + v.h + v.a));
});

test("a street joins another one, and a crossing becomes a junction", () => {
  const t = bare(); lay(t, "street", [[-40, 0], [40, 0]]); lay(t, "street", [[0, 0.8], [6, 20], [20, 40]]); assert.equal(t.roads.edges.size, 3); lay(t, "street", [[-20, -30], [-20, 30]]); assert.equal(t.roads.edges.size, 6);
  assert.equal(t.plan("street", [[-40, 1], [-38, 1]]).ok, false);
});

test("raised: over a road without a junction, too low is refused, too steep too", () => {
  const t = bare(); lay(t, "street", [[-60, 0], [60, 0]]); lay(t, "avenue", [[0, 30], [0, 10]], { ends: [0, HIGH] }); lay(t, "avenue", [[0, 10], [0, -10]], { ends: [HIGH, HIGH] }); lay(t, "avenue", [[0, -10], [0, -30]], { ends: [HIGH, 0] });
  assert.equal(t.roads.edges.size, 4); assert.equal(t.plan("street", [[30, 30], [30, 25]], { ends: [0, HIGH] }).ok, false);
});

test("a motorway takes ramps on its right side only, and no streets", () => {
  const t = bare(); lay(t, "highway", [[-100, 0], [100, 0]]); assert.equal(t.plan("street", [[0, 40], [0, 0]]).ok, false);
  const off = t.plan("ramp", [[-40, 0], [-20, 6], [0, 24], [4, 40]]); assert.ok(off.ok, off.why);
});

test("lots line up along a bend and turn with the road", () => {
  const t = bare(); lay(t, "street", [[-40, 0], [-10, 14], [20, 14], [50, 0]]); let n = 0; for (let x = -35; x < 45; x += 1.5) { const e = t.roads.snap(x, 0, 30), s = t.spot("home", x, 22); if (s && s.ok) { t.put("home", s); n++; } void e; } assert.ok(n >= 6, `${n} homes`); const turns = new Set([...t.lots.values()].map((l) => l.a.toFixed(2))); assert.ok(turns.size > 2, "they turn with the road");
});

test("cargo by train: farm, station, train, station, factory; and a station grows", () => {
  const t = bare(); lay(t, "street", [[-150, 0], [-70, 0]]); lay(t, "street", [[70, 0], [150, 0]]);
  const put = (x) => { const s = t.stationSpot(x, 6, 2); assert.ok(s && s.ok, "room for a station"); return t.putStation(s, { yards: 2 }); }, a = put(-110), b = put(110), node = (i) => { const n = t.rails.nodes.get(i); return [n.x, n.z]; }, [ae] = [a.in, a.out].map(node).sort((p, q) => q[0] - p[0]), [bw] = [b.in, b.out].map(node).sort((p, q) => p[0] - q[0]);
  lay(t, "rail", [ae, bw]); assert.ok(t.joined(a, b)); assert.ok(t.trains.list.length >= 1);
  const f = place(t, "farm", -80, -6), field = t.areaSpot("field", [-90, -30], [-64, -14]); assert.ok(field.ok); t.putArea(field); assert.ok(f.land > 100); const k = place(t, "factory", 80, -6, { make: "food" }); assert.ok(f.e && k.e);
  run(t, 240); assert.ok(t.stats.rail > 0, "loads by train"); assert.ok(k.made > 0, "food made of grain that came by train");
  const undo = t.snapshot(), was = t.trains.list.length; assert.ok(t.addTrack(a)); assert.equal(a.tracks.length, 3); assert.ok(t.addTrack(b)); assert.ok(t.trains.list.length > was, "more tracks, more trains"); assert.ok(t.addYard(a)); assert.equal(a.slots.length, 3); run(t, 30);
  t.undo(undo); const s = [...t.stations.values()][0]; assert.equal(s.tracks.length, 2); assert.equal(s.slots.length, 2); run(t, 60);
});

test("clearing and undo give the same town back", () => {
  const { town: t } = demoCity(), n = [t.lots.size, t.roads.edges.size, t.areas.size, t.stations.size]; const o = t.snapshot(); const e = [...t.roads.edges.values()].find((q) => q.kind === "street"), c = e.curve.at(e.curve.len / 2); assert.ok(t.clear(c.x, c.z)); const l = [...t.lots.values()][9]; assert.ok(t.clear(l.x, l.z)); run(t, 3); assert.notDeepEqual([t.lots.size, t.roads.edges.size], n.slice(0, 2)); t.undo(o); assert.deepEqual([t.lots.size, t.roads.edges.size, t.areas.size, t.stations.size], n); run(t, 20);
});
