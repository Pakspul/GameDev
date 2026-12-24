// The levels of the finished city: roads and rails to two levels down, subways on -3 to -5 that never meet, stops with stairs,
// and what the ground above them doesn't notice.
import { test } from "node:test";
import assert from "node:assert/strict";
import { bigCity } from "../../games/freightown/src/bigcity.js";
import { Town } from "../../games/freightown/src/town.js";
import { roadGeometry, railGeometry } from "../../games/freightown/src/draw.js";
import { KINDS, HIGH } from "../../games/freightown/src/net.js";

const H = (n) => n * HIGH, run = (t, s) => { for (let k = 0; k < s * 20; k++) { t.step(0.05); t.events.length = 0; } };
const bare = () => { const t = new Town(3); t.river = null; return t; };
/** Lays a way between levels; gives its edges. */
const lay = (t, kind, a, b, la = 0, lb = la, o = {}) => { const p = t.plan(kind, [a, b], { ends: [H(la), H(lb)], ...o }); assert.ok(p.ok, `${kind} ${a} → ${b}: ${p.why}`); return t.lay(p); };
const why = (t, kind, a, b, la = 0, lb = la, o = {}) => { const p = t.plan(kind, [a, b], { ends: [H(la), H(lb)], ...o }); return p.ok ? null : p.why; };
const stop = (t, x, z, l) => { const s = t.stopSpot(x, z, l); assert.ok(s && s.ok, `stop at ${x},${z}: ${s && s.why}`); return t.putStop(s); };

test("every kind keeps to its own levels", () => {
  const t = bare(); for (const kind of ["street", "avenue", "highway", "rail"]) { assert.equal(why(t, kind, [0, 0], [40, 0], -2), null, kind); assert.equal(why(t, kind, [0, 0], [40, 0], 2), null, kind); assert.equal(why(t, kind, [0, 0], [40, 0], -3), "depth", kind); assert.equal(why(t, kind, [0, 0], [40, 0], 3), "depth", kind); }
  for (const l of [-3, -4, -5]) assert.equal(why(t, "subway", [0, 0], [40, 0], l), null); for (const l of [-2, 0, 1, -6]) assert.equal(why(t, "subway", [0, 0], [40, 0], l), "depth"); assert.equal(why(t, "metro", [0, 0], [40, 0], -3), "depth");
});

test("a street ramps down, runs on under a street and houses, and comes up again; cars drive through it", () => {
  const t = bare(); lay(t, "street", [0, -40], [0, 40]); const at = [...t.roads.edges.values()][0]; for (let z = -30; z < 30; z += 4.5) { const s = t.spot("home", 5, z); if (s && s.ok) t.put("home", s).built = 1; } const n = t.lots.size; assert.ok(n > 6);
  lay(t, "street", [-60, 0], [-40, 0]); lay(t, "street", [-40, 0], [-22, 0], 0, -1); lay(t, "street", [-22, 0], [22, 0], -1); lay(t, "street", [22, 0], [40, 0], -1, 0); lay(t, "street", [40, 0], [60, 0]);
  assert.equal(t.roads.edges.size, 6, "no junction with the street above"); assert.ok(t.roads.edges.has(at.id)); assert.equal(t.lots.size, n); for (const l of t.lots.values()) assert.ok(l.e && Math.abs(t.roads.h(l.e, l.s)) < 0.3, "houses belong to the street on the ground");
  const s = t.spot("home", 14, 3); assert.ok(!s || s.e.id === at.id || !s.ok, "no houses along a tunnel"); const E = [...t.roads.edges.values()], w = E.find((e) => e.curve.at(1).x < -41), o = E.find((e) => e.curve.at(1).x > 40.5), r = t.traffic.route(w, 5, o, 10); assert.ok(r && r.length === 5, "there's a way through it");
});

test("a cutting needs free, dry ground; a tunnel doesn't", () => {
  const { town: t } = bigCity(), l = [...t.lots.values()].find((q) => q.kind === "tower"); const a = [l.x - 9, l.z], b = [l.x + 9, l.z]; assert.equal(why(t, "rail", a, b, -2), null, "below a tower"); assert.notEqual(why(t, "street", a, b, -0.4), null, "not through its cellar");
  const c = t.river.curve, m = c.at(c.len / 2), n = [-m.tz, m.tx], w = t.river.half, P = (d) => [m.x + n[0] * d, m.z + n[1] * d]; const p = t.plan("street", [P(-w - 1), P(5)], { ends: [0, H(-1)] }); assert.equal(p.ok, false, "no open cutting in the river");
});

test("tracks and streets pass below each other from one level to the next, and join only on their own", () => {
  const t = bare(); lay(t, "street", [-40, 0], [40, 0], -1); assert.equal(why(t, "street", [0, -30], [0, 30], -2), null); lay(t, "street", [0, -30], [0, 30], -2); assert.equal(t.roads.edges.size, 2); assert.equal(why(t, "rail", [20, -30], [20, 30], -1), "low", "no level crossing in a tunnel"); lay(t, "rail", [20, -30], [20, 30], -2); assert.equal(t.crossings.length, 0);
  lay(t, "street", [-20, -30], [-20, 30], -1); assert.equal(t.roads.edges.size, 5, "a junction on their own level"); assert.equal(why(t, "street", [-30, -30], [-30, 30], -1.4), "low", "neither the same level nor the next");
});

test("subways never cross, join or branch on one level; they pass a level deeper", () => {
  const t = bare(); lay(t, "subway", [-60, 0], [60, 0], -3); assert.equal(why(t, "subway", [0, -40], [0, 40], -3), "cross"); assert.equal(why(t, "subway", [0, 0], [0, 40], -3), "cross", "and no branch"); assert.equal(why(t, "subway", [0, -40], [0, 40], -4), null); assert.equal(why(t, "subway", [-50, 1.4], [50, 1.4], -3), "close"); lay(t, "subway", [0, -40], [0, 40], -4);
  assert.equal(why(t, "subway", [60, 0], [62, 40], -3), "switch", "no corners"); lay(t, "subway", [60, 0], [100, 0], -3, -4); assert.equal(t.metro.edges.size, 3, "but it goes on from a loose end, to another level too"); lay(t, "metro", [-60, 0], [60, 0], 1); assert.equal(t.metro.edges.size, 4);
  for (const n of t.metro.nodes.values()) assert.ok(n.edges.length <= 2);
});

test("a subway line: stops with stairs in the street, and trains at full speed between them", () => {
  const t = bare(); lay(t, "street", [-120, 6], [120, 6]); lay(t, "subway", [-110, 0], [0, 0], -3); lay(t, "subway", [0, 0], [110, 0], -3); assert.equal(t.stopSpot(-90, 0, 0), null, "nothing on the ground to stop at");
  const a = stop(t, -90, 0, -3), b = stop(t, 90, 0, -3); assert.ok(a.deep && Math.abs(a.h - H(-3)) < 0.01 && a.ent && b.ent); assert.ok(Math.hypot(a.ent.x - a.x, a.ent.z - a.z) < 30, "stairs nearby"); assert.equal(t.stopSpot(-86, 0, -3).ok, false, "not two in one place"); assert.equal(t.lines.length, 1); const l = t.lines[0]; assert.equal(l.stops.length, 2); assert.ok(l.trains.length >= 1);
  let top = 0; const was = new Map(); for (let k = 0; k < 20 * 60; k++) { t.step(0.05); for (const m of l.trains) { if (was.has(m)) top = Math.max(top, Math.abs(m.d - was.get(m)) / 0.05); was.set(m, m.d); } } assert.ok(top > KINDS.subway.speed * 0.97 && top < KINDS.subway.speed * 1.03, `${top.toFixed(1)} of ${KINDS.subway.speed}`);
});

test("you touch only what's on your level", () => {
  const t = bare(); lay(t, "street", [-40, 0], [40, 0]); lay(t, "street", [-20, -30], [-20, 30], -1); lay(t, "rail", [-40, 0], [40, 0], -2); lay(t, "subway", [-40, 0], [40, 0], -3); const all = () => [t.roads.edges.size, t.rails.edges.size, t.metro.edges.size];
  assert.deepEqual(all(), [2, 1, 1]); assert.ok(!t.at(10, 0, -1) && t.at(10, 0, -2) && t.at(10, 0, -3) && !t.at(10, 0, -4)); assert.ok(t.clear(10, 0, -2)); assert.deepEqual(all(), [2, 0, 1]); assert.ok(t.clear(10, 0, 0)); assert.deepEqual(all(), [1, 0, 1]); assert.ok(!t.clear(10, 0, 0), "the subway below stays"); assert.ok(t.clear(10, 0, -3)); assert.deepEqual(all(), [1, 0, 0]);
});

test("fine-tuning: through a place halfway, straight at a neat angle, and it says where it goes wrong", () => {
  const t = bare(), v = t.plan("street", [[0, 0], [40, 0]], { via: [20, 9] }), m = v.curve.at(v.curve.len / 2); assert.ok(v.ok && Math.hypot(m.x - 20, m.z - 9) < 0.1, `${m.x},${m.z}`);
  const s = t.plan("street", [[0, 0], [15, 3], [39.6, 21]], { straight: true }), g = Math.atan2(s.b.z, s.b.x) * 12 / Math.PI; assert.ok(Math.abs(g - Math.round(g)) < 1e-6 && Math.abs(s.curve.len - Math.round(s.curve.len)) < 0.01);
  lay(t, "highway", [30, -40], [30, 40]); const x = t.plan("street", [[0, 0], [60, 0]]); assert.equal(x.why, "fast"); assert.ok(Math.abs(x.flaw - 30) < 1);
});

test("under the city: complete, and drawn from what was kept the same as anew, openings in the ground too", () => {
  const { town: t, lost } = bigCity(); assert.deepEqual(lost, []); const deep = [...t.stops.values()].filter((s) => s.deep); assert.equal(deep.length, 15); assert.ok(deep.every((s) => s.ent)); const lines = t.lines.filter((l) => l.stops.some((o) => o.s.deep)); assert.equal(lines.length, 2); assert.ok(lines.every((l) => l.trains.length > 4));
  t.near = t.over = () => false; t.paved = () => 0; const sum = (g) => [g.pieces.reduce((n, p) => n + p.attributes.position.array.reduce((a, b, i) => a + b * (1 + i % 3), 0), 0).toFixed(1), g.holes.length, g.holes.flat().reduce((a, b) => a + b, 0).toFixed(2), g.dark.length].join(), same = () => { const a = [sum(roadGeometry(t)), sum(railGeometry(t))]; t.roadParts = t.railParts = null; assert.deepEqual(a, [sum(roadGeometry(t)), sum(railGeometry(t))]); return a; };
  const o = t.snapshot(), was = same(); assert.ok(roadGeometry(t).holes.length > 5 && railGeometry(t).holes.length > 5); lay(t, "street", [-300, -170], [-288, -170]); lay(t, "street", [-288, -170], [-270, -170], 0, -1); assert.notDeepEqual(same(), was); t.undo(o); assert.deepEqual(same(), was, "undo"); run(t, 30);
});
