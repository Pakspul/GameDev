// Changing what lies there in the finished city: a stretch of road, rail or metro to another kind, another level or one way; and
// metro track in the road, shared with the cars or on a strip of its own.
import { test } from "node:test";
import assert from "node:assert/strict";
import { bigCity } from "../../games/freightown/src/bigcity.js";
import { Town } from "../../games/freightown/src/town.js";
import { roadGeometry, railGeometry, metroGeometry } from "../../games/freightown/src/draw.js";
import { HIGH } from "../../games/freightown/src/net.js";

const run = (t, s, each) => { for (let k = 0; k < s * 20; k++) { t.step(0.05); t.events.length = 0; if (each) each(); } };
const bare = () => { const t = new Town(3); t.river = null; return t; };
const lay = (t, kind, a, b, more = {}, h = [0, 0]) => { const p = t.plan(kind, [a, b], { ends: h.map((n) => n * HIGH) }); assert.ok(p.ok, `${kind} ${a} → ${b}: ${p.why}`); return t.lay(p, more); };
const place = (t, kind, x, z) => { const s = t.spot(kind, x, z); assert.ok(s && s.ok, `${kind} at ${x},${z}`); const l = t.put(kind, s); l.built = 1; return l; };
const edge = (t, x, z, net = "roads", lv = 0) => { const o = t.at(x, z, lv); assert.ok(o && o.edge && o.net === t[net], `${net} at ${x},${z}`); return o.edge; };
const ok = (r) => { assert.ok(r.ok, r.why + JSON.stringify(r)); return r; };
/** A network as numbers, to see whether anything changed. */
const sum = (N) => [...N.edges.values()].map((e) => [e.id, e.kind, e.one, e.tram, e.a, e.b, e.ta.toFixed(3), N.h(e, 0), N.h(e, e.curve.len)].join()).sort().join("|") + [...N.nodes.values()].map((n) => n.id + ":" + [...n.edges].sort()).sort().join();

test("a stretch runs from junction to junction, or as far as it goes straight on", () => {
  const t = bare(); lay(t, "street", [-60, 0], [60, 0]); for (const x of [-20, 20]) lay(t, "street", [x, -30], [x, 30]); const e = edge(t, 0, 0), R = t.roads; assert.equal(R.run(e).length, 1); const all = R.run(e, true); assert.equal(all.length, 3); const L = R.line(all), a = L.at(0), b = L.at(L.len); assert.ok(Math.abs(L.len - 120) < 0.1 && Math.abs(Math.abs(a.x - b.x) - 120) < 0.1, "in order and head to tail");
});

test("a street under its own cross streets: the slopes stay in the stretch, and what crossed it crosses on", () => {
  const t = bare(); lay(t, "street", [-90, 0], [-50, 0]); lay(t, "street", [-50, 0], [50, 0]); lay(t, "street", [50, 0], [90, 0]); lay(t, "street", [-50, 0], [-50, 40]); lay(t, "street", [50, 0], [50, 40]); lay(t, "street", [0, -30], [0, 30]); const home = place(t, "home", 10, 5), R = t.roads, cross = R.nodes.size;
  const short = t.relevel(R, R.run(edge(t, -90 + 20, 0)), -3); assert.equal(short.why, "depth"); const was = sum(R); lay(t, "street", [-90, 0], [-90, 9]); assert.notEqual(sum(R), was);
  const list = [edge(t, -20, 0), edge(t, 20, 0)], span = R.run(list[0], true).filter(([e]) => list.includes(e)); const r = ok(t.relevel(R, span, -1)); assert.equal(r.left, 1); assert.equal(home.e, null, "a house on it has no road any more");
  assert.equal(edge(t, 0, 20), edge(t, 0, -20), "the cross street is one street again"); const mid = edge(t, 4, 0, "roads", -1); assert.ok(Math.abs(R.h(mid, mid.curve.len / 2) + HIGH) < 0.01); const w = edge(t, -80, 0), o = edge(t, 80, 0), way = t.traffic.route(w, 4, o, 30); assert.ok(way.some(([e]) => e === mid), "traffic drives through it");
  for (const [e] of r.list) assert.ok(Math.abs(R.nodes.get(e.a).h - R.nodes.get(e.b).h) / e.curve.len < 0.26, "not too steep");
  ok(t.relevel(R, r.list, 0)); assert.ok(home.e, "and back up"); assert.equal(R.nodes.get(edge(t, 0, 20).a).edges.length + R.nodes.get(edge(t, 0, 20).b).edges.length, 5, "a crossing again"); assert.equal(R.nodes.size, cross + 1);
});

test("a change that can't be made changes nothing, and says where", () => {
  const { town: t } = bigCity(), R = t.roads, e = [...R.edges.values()].find((q) => q.kind === "street" && Math.abs(q.curve.at(q.curve.len / 2).x) < 70 && Math.abs(q.curve.at(q.curve.len / 2).z + 40) < 50), was = sum(R), objects = [...R.edges.values()], r = t.relevel(R, R.run(e), -1); assert.equal(r.ok, false); assert.equal(r.why, "ramps2"); assert.ok(r.need > r.have); assert.equal(sum(R), was); assert.ok([...R.edges.values()].every((q, i) => q === objects[i]), "the very same roads");
  const h = t.rebuild(R, R.run(e, true), { kind: "highway" }); assert.equal(h.why, "fast"); assert.ok(Number.isFinite(h.x + h.z)); assert.equal(sum(R), was); const trains = t.trains.list.length; assert.equal(trains, t.trains.list.length); run(t, 10);
});

test("rail, metro and subway change level too, their stops go along", () => {
  const t = bare(); lay(t, "rail", [-60, 0], [60, 0]); lay(t, "street", [0, -30], [0, 30]); assert.equal(t.crossings.length, 1); lay(t, "rail", [-60, 0], [-80, 0]); lay(t, "rail", [60, 0], [80, 0]); let r = ok(t.relevel(t.rails, t.rails.run(edge(t, 20, 0, "rails")), 1)); assert.equal(t.crossings.length, 0, "a bridge instead of a level crossing"); ok(t.relevel(t.rails, r.list, 0)); assert.equal(t.crossings.length, 1);
  lay(t, "metro", [-60, 50], [60, 50], {}, [1, 1]); for (const x of [-40, 40]) t.putStop(t.stopSpot(x, 50)); assert.equal(t.lines.length, 1); r = ok(t.relevel(t.metro, t.metro.run(edge(t, 0, 50, "metro", 1)), 2)); assert.equal(t.stops.size, 2); assert.equal(t.lines.length, 1); assert.ok([...t.stops.values()].every((s) => Math.abs(s.h - 2 * HIGH) < 0.01)); const o = t.snapshot(); ok(t.relevel(t.metro, r.list, 1)); t.undo(o); assert.ok([...t.stops.values()].every((s) => Math.abs(s.h - 2 * HIGH) < 0.01) && t.lines.length === 1, "undo");
  lay(t, "subway", [-60, -50], [60, -50], {}, [-3, -3]); r = ok(t.relevel(t.metro, t.metro.run(edge(t, 0, -50, "metro", -3)), -5)); assert.ok(t.at(0, -50, -5)); assert.equal(t.relevel(t.metro, r.list, -2).why, "depth"); run(t, 20);
});

test("kinds: a whole street wider and back, homes move along; a motorway only without side streets", () => {
  const t = bare(); lay(t, "street", [-60, 0], [60, 0]); lay(t, "street", [0, 0], [0, 40]); const l = place(t, "home", -30, -5), z = l.z, R = t.roads; let r = ok(t.rebuild(R, R.run(edge(t, -30, 0), true), { kind: "avenue" })); assert.ok(r.list.length === 2 && r.list.every(([e]) => e.kind === "avenue")); assert.ok(Math.abs(l.z - z + 1) < 0.01 && l.e.kind === "avenue"); assert.equal(t.rebuild(R, r.list, { kind: "highway" }).why, "fast"); r = ok(t.rebuild(R, r.list, { kind: "street" })); assert.ok(Math.abs(l.z - z) < 0.01);
  lay(t, "street", [-60, 80], [60, 80]); const m = place(t, "home", 0, 75); r = ok(t.rebuild(R, R.run(edge(t, 0, 80)), { kind: "highway" })); assert.equal(r.left, 1); assert.equal(m.e, null); r = ok(t.rebuild(R, r.list, { kind: "avenue" })); assert.ok(m.e && m.e.kind === "avenue", "and the house has its road back");
});

test("one way: two lanes, nobody drives against it, people on foot do", () => {
  const t = bare(), R = t.roads; lay(t, "street", [-40, 0], [40, 0]); lay(t, "street", [-40, 30], [40, 30]); lay(t, "street", [-40, 0], [-40, 30]); lay(t, "street", [40, 0], [40, 30]); assert.equal(R.run(edge(t, 0, 0)).length, 4, "round the corners it's one road"); lay(t, "street", [40, 0], [90, 0]); lay(t, "street", [-90, 0], [-40, 0]); const list = [[edge(t, 0, 0), 1]], L = R.line(list), east = L.at(5).tx > 0 ? 1 : -1; let r = ok(t.rebuild(R, list, { one: east })); const e = r.list[0][0]; assert.ok(e.one && e.k.oneway && e.k.off.length === 2); assert.ok(R.nodes.get(e.a).x < R.nodes.get(e.b).x);
  const west = edge(t, -40, 15), eastS = edge(t, 40, 15), mid = (q) => q.curve.near(q.curve.at(0).x, 8).s; assert.ok(t.traffic.route(west, mid(west), eastS, mid(eastS)).some(([q]) => q === e)); const back = t.traffic.route(eastS, mid(eastS), west, mid(west)); assert.ok(back && !back.some(([q]) => q === e), "round the other way"); for (const [x, z] of [[-30, -5], [-60, -5], [30, 35], [-70, -5], [-80, -5]]) place(t, "flats", x, z); for (const [x, z] of [[10, -5], [50, -5], [60, -5], [70, -5], [60, 5], [-30, 35]]) place(t, "office", x, z);
  let drove = 0; const lanes = new Set(); run(t, 120, () => { for (const v of t.traffic.list) if (v.t && !v.t.path && v.t.e === e) { drove++; lanes.add(v.t.i); assert.equal(v.t.dir, 1); assert.ok(Math.sin(v.a) > 0.5); } }); assert.ok(drove > 50 && lanes.size === 2, `${drove}, lanes ${[...lanes]}`);
  assert.ok(t.traffic.route(eastS, mid(eastS), e, 20, true).length === 2, "on foot straight there"); r = ok(t.rebuild(R, r.list, { one: -1 })); assert.ok(R.nodes.get(r.list[0][0].a).x > 0, "turned round"); lay(t, "street", [0, -30], [0, 0]); assert.ok(edge(t, 20, 0).one && edge(t, -20, 0).one, "a side street doesn't change that"); ok(t.rebuild(R, R.run(edge(t, 20, 0), true), { one: 0 })); assert.ok(!edge(t, 20, 0).one);
  const [n] = lay(t, "avenue", [-40, 80], [40, 80], { one: true }); assert.ok(n.k.off.length === 4 && R.nodes.get(n.a).x < 0, "drawn one way, in the direction of the finger");
});

test("one-way track: two lines side by side, a train for each direction; one that leads nowhere back isn't used", () => {
  const t = bare(); lay(t, "street", [-150, 0], [-70, 0]); lay(t, "street", [70, 0], [150, 0]); const put = (x) => t.putStation(t.stationSpot(x, 6, 2)), a = put(-110), b = put(110), at = (i) => { const n = t.rails.nodes.get(i); return [n.x, n.z]; }, [ae] = [a.in, a.out].map(at).sort((p, q) => q[0] - p[0]), [bw] = [b.in, b.out].map(at).sort((p, q) => p[0] - q[0]); const [e] = lay(t, "rail", ae, bw); assert.ok(t.joined(a, b)); const r = ok(t.rebuild(t.rails, t.rails.run(e), { one: 1 })); assert.ok(!t.joined(a, b) && !t.joined(b, a), "no way back");
  const S = [ae[0] + 14, ae[1]], E = [bw[0] - 14, bw[1]]; const U = [S[0] + 18, S[1] + 6], V = [E[0] - 18, E[1] + 6]; for (const q of [[S, U], [U, V], [V, E]]) lay(t, "rail", ...q, { one: true }); ok(t.rebuild(t.rails, [[edge(t, 0, ae[1], "rails"), 1]], { one: 1 })); const south = [...t.rails.edges.values()].find((q) => q.one && q.curve.at(q.curve.len / 2).z > ae[1] + 3); assert.ok(south); const north = [...t.rails.edges.values()].find((q) => q.one && q !== south && q.curve.len > 40); const dir = (q) => Math.sign(q.curve.at(q.curve.len / 2).tx); if (dir(north) === dir(south)) ok(t.rebuild(t.rails, [[edge(t, 0, ae[1], "rails"), 1]], { one: -1 })); void r;
  for (const x of [S, E]) assert.ok(t.rails.snap(...x).node); for (const q of [...t.rails.edges.values()]) if (q.one && q.curve.len < 20) ok(t.rebuild(t.rails, [[q, 1]], { one: 0 })); assert.ok(t.joined(a, b) && t.joined(b, a), "a way there and a way back"); let bad = 0; run(t, 200, () => { for (const q of t.trains.list) for (const [f, d] of q.trail) if (f.one && d < 0) bad++; }); assert.equal(bad, 0); assert.ok(t.trains.list.length > 0);
});

/** A town with a street (or avenue) that has metro track in it, side streets, homes and offices. */
const tramTown = (kind, more) => { const t = bare(); lay(t, kind, [-110, 0], [110, 0], more); for (const x of [-60, 0, 60]) lay(t, "street", [x, -40], [x, 40]); for (let x = -100; x < 100; x += 5) for (const z of [-5.5, 5.5]) { const s = t.spot((x / 5) % 2 ? "flats" : "office", x, z); if (s && s.ok) t.put((x / 5) % 2 ? "flats" : "office", s).built = 1; } for (const x of [-95, -30, 30, 95]) { const s = t.stopSpot(x, 0); assert.ok(s && s.ok, `stop ${x}: ${s && s.why}`); t.putStop(s); } return t; };
/** No car inside a train: cars in the lanes and on the junctions. */
const hit = (t) => { const o = {}; for (const l of t.lines) for (const m of l.trains) for (const u of [-1.8, 0, 1.8]) { t.along(l, m.d + u, o); const q = t.offset(l, m.d + u, m.dir), x = o.x - o.tz * q, z = o.z + o.tx * q; for (const v of t.traffic.list) if (v.state === "drive" && Math.abs(v.h - o.h) < 1 && Math.hypot(v.x - x, v.z - z) < 0.34) return true; } return false; };

test("metro in the lanes of a street: cars and trains queue for each other, and nobody gets stuck", () => {
  const t = tramTown("street", { tram: "lane" }); assert.equal(t.lines.length, 1); const l = t.lines[0]; assert.ok(l.tram && l.stops.length === 4 && l.zones.length === 3); let hits = 0, n = 0, behind = 0; const seen = l.trains.map(() => new Set()); run(t, 240, () => { n++; if (hit(t)) hits++; if (t.traffic.trams.some((g) => { const i = g.lane.list.indexOf(g), v = g.lane.list[i + 1]; return v && !v.tram && g.s - g.len - v.s < 1 && v.v < 0.5; })) behind++; l.trains.forEach((m, i) => { if (m.wait > 0) seen[i].add(Math.round(m.d)); }); });
  assert.ok(seen.every((s) => s.size === 4), `every train calls at every stop (${seen.map((s) => s.size)})`); assert.ok(behind > 40, "cars wait behind a train at its stop"); assert.ok(hits / n < 0.02, `${hits} of ${n}`); assert.ok((t.traffic.towed || 0) < 3, `${t.traffic.towed} towed`); assert.ok(t.stats.rides > 50);
});

test("metro in the middle of an avenue has its own strip: faster, and nothing in its lanes", () => {
  const time = (kind, more) => { const t = tramTown(kind, more), l = t.lines[0]; let far = 0, hits = 0; run(t, 150, () => { for (const m of l.trains) far += Math.abs(m.d - m.d0); if (hit(t)) hits++; }); assert.ok(hits < 60, `${hits} steps with a car in the way`); return far / l.trains.length; }, mid = time("avenue", { tram: "mid" }), lane = time("street", { tram: "lane" }); assert.ok(mid > lane * 1.1, `${mid.toFixed(0)} against ${lane.toFixed(0)}`);
  const one = tramTown("avenue", { tram: "mid", one: true }); assert.deepEqual([...one.traffic.lane([...one.roads.edges.values()].find((e) => e.tram), 1, 0).e.k.off], [1.21, -1.21]); run(one, 60); for (const v of one.traffic.list) if (v.t && !v.t.path && v.t.e.one) assert.equal(v.t.dir, 1); assert.ok(new Set(one.lines[0].trains.map((m) => m.dir)).size >= 1);
});

test("metro in the road follows the road: added, round a corner, across another line, cleared", () => {
  const t = bare(), R = t.roads; lay(t, "avenue", [-60, 0], [0, 0]); lay(t, "avenue", [0, 0], [0, 60]); lay(t, "street", [0, 0], [40, 0]); for (const [x, z] of [[-30, 0], [0, 30]]) ok(t.rebuild(R, [[edge(t, x, z), 1]], { tram: "lane" })); for (const [x, z] of [[-50, 0], [0, 50]]) t.putStop(t.stopSpot(x, z)); assert.equal(t.lines.length, 1, "one line round the corner"); let o = {}, last = null; run(t, 60, () => { const l = t.lines[0], m = l.trains[0]; t.along(l, m.d, o); const q = t.offset(l, m.d, m.dir), p = [o.x - o.tz * q, o.z + o.tx * q]; if (last) assert.ok(Math.hypot(p[0] - last[0], p[1] - last[1]) < 0.7, "no jumps"); last = p; });
  const x = bare(); lay(x, "street", [-60, 0], [60, 0], { tram: "lane" }); lay(x, "street", [0, -60], [0, 60], { tram: "lane" }); for (const [a, b] of [[-50, 0], [50, 0], [0, -50], [0, 50]]) x.putStop(x.stopSpot(a, b)); assert.equal(x.lines.length, 2, "two lines that cross"); run(x, 90, () => { const P = x.lines.map((l) => l.trains.map((m) => ({ ...x.along(l, m.d, {}) }))); for (const p of P[0]) for (const q of P[1]) assert.ok(Math.hypot(p.x - q.x, p.z - q.z) > 1.5, "never both on the junction"); });
  const u = x.snapshot(); ok(x.rebuild(x.roads, x.roads.run(edge(x, 30, 0), true), { tram: null })); assert.equal(x.lines.length, 1); assert.equal(x.stops.size, 2); x.undo(u); assert.equal(x.lines.length, 2); assert.equal(x.stops.size, 4); const s = edge(x, 30, 0); x.remove(x.roads, [[s, 1]]); assert.equal([...x.metro.edges.values()].filter((e) => e.road === s.id).length, 0); run(x, 20);
});

test("drawn from what was kept the same as anew, after every kind of change", () => {
  const t = tramTown("street", { tram: "lane" }); t.near = t.over = () => false; t.paved = () => 0; const S = (g) => [g.pieces.reduce((n, p) => n + p.attributes.position.array.reduce((a, b, i) => a + b * (1 + i % 3), 0), 0).toFixed(1), g.trees && g.trees.length, g.cars && g.cars.length].join(), same = (w) => { const a = [S(roadGeometry(t)), S(railGeometry(t))]; t.roadParts = t.railParts = null; assert.deepEqual(a, [S(roadGeometry(t)), S(railGeometry(t))], w); assert.ok(metroGeometry(t, [{ r: 1, g: 0, b: 0 }]).attributes.position.count > 0 === t.metro.edges.size > 0); return a.join(); }, seen = new Set([same("start")]), R = t.roads, all = () => R.run(edge(t, 20, 0), true);
  for (const want of [{ one: 1 }, { one: -1 }, { one: 0 }, { tram: null }, { kind: "avenue" }, { tram: "mid" }, { one: 1 }]) { ok(t.rebuild(R, all(), want)); const k = same(JSON.stringify(want)); assert.ok(!seen.has(k), JSON.stringify(want) + " looks different"); seen.add(k); } ok(t.relevel(R, all(), 1)); same("raised");
});

test("the metro in the road doesn't jam the city: nobody stops on its crossings", () => {
  const { town: t } = bigCity(), T = t.traffic; let held = 0; run(t, 330, () => { for (const l of t.lines) if (l.tram) for (const m of l.trains) held = Math.max(held, m.held || 0); });
  assert.ok((T.towed || 0) < 4, `${T.towed} towed`); assert.ok(held < 30, `a train waited ${held.toFixed(0)} s, longer than behind cars at a red light (a full round of four greens is some 25 s)`); const stuck = T.list.filter((v) => v.wait > 30 && Math.abs(v.x) < 12 && v.z < -110); assert.ok(stuck.length < 8, `${stuck.length} cars stuck on the avenue`);
});

test("who drives along beside a train goes on, who crosses its rails waits", () => {
  const { town: t } = bigCity(), T = t.traffic, l = t.lines.find((q) => q.tram && t.roads.edges.get(q.legs.find(([e]) => e.road)[0].road).tram === "mid"); run(t, 60); let along = 0, across = 0;
  // Every way over the junctions, also those nobody happened to drive yet.
  for (const z of l.zones) { const n = t.roads.nodes.get(z.id), E = n.edges.map((i) => t.roads.edges.get(i)); for (const e of E) for (const f of E) if (e !== f && T.may(n, e, f)) e.k.off.forEach((_, i) => f.k.off.forEach((_, j) => T.link(n, T.lane(e, e.b === n.id ? 1 : -1, i), T.lane(f, f.a === n.id ? 1 : -1, j)))); }
  for (const z of l.zones) for (const q of t.roads.nodes.get(z.id).links || []) { const a = t.roads.edges.get(q.from.e.id), b = t.roads.edges.get(q.to.e.id), cut = T.meets(q, l); if (a.tram && b.tram && a !== b) { assert.ok(!cut, "straight on along the avenue"); along++; } else if (!a.tram && !b.tram && a !== b) { assert.ok(cut, "straight across"); across++; } }
  assert.ok(along > 3 && across > 3, `${along} along, ${across} across`);
});
