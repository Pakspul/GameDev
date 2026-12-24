// The finished city (games/freightown/src/): the fixed city fits, what the finger draws follows the rules, and cargo really
// travels: by truck, over the station's storage, by train.
import { test } from "node:test";
import assert from "node:assert/strict";
import { bigCity, PLACES } from "../../games/freightown/src/bigcity.js";
import { Town, HEAP, LOTS, SEATS } from "../../games/freightown/src/town.js";
import { roadGeometry, railGeometry } from "../../games/freightown/src/draw.js";
import { HIGH } from "../../games/freightown/src/net.js";

const run = (t, s) => { for (let k = 0; k < s * 20; k++) { t.step(0.05); t.events.length = 0; } };
const lay = (t, kind, path, o = {}) => { const p = t.plan(kind, path, o); assert.ok(p.ok, `${kind} ${path}: ${p.why}`); t.lay(p); return p; };
/** A bare piece of land without the river. */
const bare = () => { const t = new Town(3); t.river = null; return t; };
const place = (t, kind, x, z, more) => { const s = t.spot(kind, x, z); assert.ok(s && s.ok, `${kind} at ${x},${z}`); const l = t.put(kind, s, more); l.built = 1; return l; };

test("the finished city: everything fits, every time the same", () => {
  const a = bigCity(), b = bigCity(), sum = (c) => [...c.town.lots.values()].map((l) => `${l.kind}${l.x.toFixed(2)},${l.z.toFixed(2)}`).join();
  assert.deepEqual(a.lost, []); assert.equal(sum(a), sum(b)); const t = a.town; for (const l of t.lots.values()) assert.ok(l.e, `${l.kind} has a road`);
  const S = [...t.stations.values()]; assert.equal(S.filter((q) => q.pax).length, 3); assert.equal(S.filter((q) => !q.pax && !q.world).length, 5); assert.ok(t.trains.list.length >= 14, `${t.trains.list.length} trains`); assert.equal(t.lines.length, 6); assert.equal(t.lines.filter((l) => l.loop).length, 1); assert.equal(t.lines.filter((l) => l.tram && l.trains.length > 1).length, 2, "two lines in the road"); assert.ok([...t.roads.edges.values()].filter((e) => e.one).length >= 8, "one-way streets");
  // Everything has to hang together by rail, freight and passengers apart.
  for (const a of S) for (const b of S) if (a !== b && a.world !== true) assert.ok(!a.pax !== !b.pax ? !t.joined(a, b) : a.pax ? t.hop(a, b) : t.joined(a, b), `${a.name} to ${b.name}`);
  const kinds = new Set([...t.roads.edges.values()].map((e) => e.kind)); assert.deepEqual([...kinds].sort(), ["avenue", "highway", "ramp", "street"]); assert.ok(t.lots.size > 2500); assert.ok(t.pop > 25000);
  const L = [...t.lots.values()]; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) if (Math.hypot(L[i].x - L[j].x, L[i].z - L[j].z) < 12) assert.ok(!t.overlap(L[i], L[j]), `${L[i].kind} and ${L[j].kind} overlap`);
});

test("the finished city keeps going: traffic, trains, factories, metro", () => {
  const { town: t } = bigCity(); let there = 0; const step = t.traffic.step.bind(t.traffic); t.traffic.step = (dt) => { const g = step(dt); for (const v of g) if (v.there) there++; return g; };
  run(t, 240); assert.ok(there > 1200, `${there} vehicles arrived`); assert.ok((t.traffic.towed || 0) < 8, `${t.traffic.towed} towed`); assert.ok(t.stats.rail > 90, `${t.stats.rail} loads by train`); assert.ok(t.stats.made > 40); assert.ok(t.stats.rides > 4000); assert.ok(t.stats.trips > 400, `${t.stats.trips} people by train`); assert.ok(t.stats.out > 30, `${t.stats.out} loads out into the world`);
  for (const s of t.stations.values()) for (const q of s.slots) assert.ok(q.n >= 0 && q.n <= HEAP + 0.01);
  for (const v of t.traffic.list) assert.ok(Number.isFinite(v.x + v.z + v.h + v.a));
  // The Works: nobody can drive there, and yet most of the work is done; what it makes left by train.
  const far = [...t.lots.values()].filter((l) => l.far), crew = far.reduce((n, l) => n + l.crew, 0), jobs = far.reduce((n, l) => n + LOTS[l.kind].jobs, 0), st = (n) => [...t.stations.values()].find((q) => q.name === n); assert.ok(far.length > 30 && far.every((l) => Math.hypot(l.x - PLACES.works[0], l.z - PLACES.works[1]) < 90)); assert.ok(crew > jobs * 0.4 && crew <= jobs, `${crew} of ${jobs} at work`);
  assert.ok(!t.traffic.list.some((v) => v.kind === "car" && v.x > 215 && v.x < 355 && v.z > 165 && v.z < 211), "no private cars at the Works"); assert.ok(st("The Works").moved > 100); assert.equal(st("Works: out").moved, 0, "nothing is brought where goods only leave"); for (const q of t.trains.list) assert.ok(q.riders.reduce((n, g) => n + g.n, 0) <= SEATS);
});

test("metro: a corner becomes a bend, a ring goes round, trains keep apart and never jump", () => {
  const t = bare(), metro = (...P) => { for (let i = 1; i < P.length; i++) lay(t, "metro", [P[i - 1], P[i]]); }, stop = (x, z) => { const s = t.stopSpot(x, z); assert.ok(s && s.ok, `stop ${x},${z}`); t.putStop(s); };
  metro([-80, 0], [0, 0], [0, 80], [80, 80]); for (const e of t.metro.edges.values()) assert.ok(e.curve.radius > 7, `radius ${e.curve.radius.toFixed(1)}`); stop(-70, 0); stop(-35, 0); stop(0, 40); stop(35, 80); stop(70, 80);
  metro([200, 0], [280, 0], [280, 70], [200, 70], [200, 0]); stop(240, 0); stop(240, 70); assert.deepEqual(t.lines.map((l) => l.loop).sort(), [false, true]);
  const o = {}, at = (l, m, off = 0) => { t.along(l, m.d + off, o); const q = 0.46 * t.side(l, m.d + off, m.dir); return [o.x - o.tz * q, o.z + o.tx * q, Math.atan2(o.tx * m.dir, o.tz * m.dir)]; }, was = new Map();
  for (let k = 0; k < 20 * 150; k++) { t.step(0.05); for (const l of t.lines) { const P = l.trains.map((m) => at(l, m)), cars = l.trains.map((m) => [-2, -1, 0, 1, 2].map((c) => at(l, m, c))); P.forEach((p, i) => { const m = l.trains[i], q = was.get(m); if (q) { assert.ok(Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.6, "no jumps"); const w = Math.abs(Math.atan2(Math.sin(p[2] - q[2]), Math.cos(p[2] - q[2]))); assert.ok(w < 0.2 || w > 3, `no sudden turns (${w.toFixed(2)})`); } was.set(m, p); for (let j = 0; j < i; j++) for (const a of cars[i]) for (const b of cars[j]) assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) > 0.8, "trains don't touch"); }); } } assert.ok(t.stats.rides >= 0);
});

test("a works no road leads to gets its people by train", () => {
  const t = bare(); lay(t, "street", [[-150, 0], [-70, 0]]); lay(t, "street", [[70, 0], [150, 0]]); const put = (x) => { const s = t.stationSpot(x, 6, 2, undefined, true); assert.ok(s && s.ok, "room for a station"); return t.putStation(s); }, a = put(-110), b = put(110); assert.ok(a.pax && !a.slots.length);
  for (let x = -146; x < -74; x += 4.5) { const s = t.spot("flats", x, -5); if (s && s.ok) t.put("flats", s).built = 1; } const w = place(t, "office", 100, -5), v = place(t, "office", 112, -5); run(t, 40); assert.ok(w.far); assert.equal(w.crew, 0); assert.ok(t.pace(w) < 0.3, "without people it hardly works");
  const node = (i) => { const n = t.rails.nodes.get(i); return [n.x, n.z]; }, [ae] = [a.in, a.out].map(node).sort((p, q) => q[0] - p[0]), [bw] = [b.in, b.out].map(node).sort((p, q) => p[0] - q[0]); lay(t, "rail", [ae, bw]); assert.ok(t.trains.list.length >= 1 && t.trains.list.every((q) => q.pax)); run(t, 260); assert.ok(w.crew + v.crew > 12, `${w.crew} and ${v.crew} at work`); assert.ok(t.pace(w) > 0.4); assert.ok(t.stats.trips > 12);
  lay(t, "street", [[-70, 0], [70, 0]].reverse()); run(t, 1); assert.ok(!w.far, "a road there, and people can drive");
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
  const { town: t } = bigCity(), n = [t.lots.size, t.roads.edges.size, t.areas.size, t.stations.size]; const o = t.snapshot(); const e = [...t.roads.edges.values()].find((q) => q.kind === "street"), c = e.curve.at(e.curve.len / 2); assert.ok(t.clear(c.x, c.z)); const l = [...t.lots.values()][9]; assert.ok(t.clear(l.x, l.z)); run(t, 3); assert.notDeepEqual([t.lots.size, t.roads.edges.size], n.slice(0, 2)); t.undo(o); assert.deepEqual([t.lots.size, t.roads.edges.size, t.areas.size, t.stations.size], n); run(t, 20);
});

test("roads and rails drawn from what was kept are the same as drawn anew", () => {
  const { town: t } = bigCity(), sum = (g) => { let n = 0, h = 0; for (const p of g.pieces) for (const k of ["position", "normal", "color"]) { const a = p.attributes[k].array; n += a.length; for (let i = 0; i < a.length; i++) h += a[i] * (1 + i % 3); } return [n, Math.round(h * 10), ...["trees", "lamps", "cars", "lights"].map((k) => (g[k] || []).reduce((q, v) => q + v[0] + 3 * v[1], 0).toFixed(1))].join(); };
  t.near = (x, z) => [...t.lots.values()].some((l) => Math.abs(l.x - x) < 6 && Math.abs(l.z - z) < 6); t.over = (x, z) => { const q = t.metro.snap(x, z, 1.3, { lo: 0 }); return !!(q.node || q.edge); }; t.paved = (x, z) => Math.hypot(x, z) < 110 ? 1 : 0;
  const same = (what) => { const a = sum(roadGeometry(t)), b = sum(railGeometry(t)); t.roadParts = t.railParts = null; assert.equal(a, sum(roadGeometry(t)), `roads after ${what}`); assert.equal(b, sum(railGeometry(t)), `rails after ${what}`); }; same("the start");
  const o = t.snapshot(); lay(t, "street", [[-283, -170], [-260, -162], [-238, -172]]); same("a street"); lay(t, "street", [[-260, -204], [-260, -186]]); lay(t, "street", [[-260, -186, HIGH], [-260, -152, HIGH]]); same("a flyover");
  const e = [...t.roads.edges.values()].find((q) => q.kind === "street" && q.curve.len > 20 && Math.abs(q.curve.at(q.curve.len / 2).x) < 100); t.convert(e, "avenue"); t.changed(); same("a wider street"); const far = [...t.roads.edges.values()].find((q) => q.kind === "street" && q.curve.at(1).x < -150), c = far.curve.at(far.curve.len / 2); assert.ok(t.clear(c.x, c.z)); same("clearing"); t.undo(o); same("undo");
});

test("building something beside the roads doesn't leave a junction waiting for cars that are gone", () => {
  const { town: t } = bigCity(), T = t.traffic; run(t, 40); assert.ok([...t.roads.nodes.values()].some((n) => (n.links || []).some((l) => l.held)), "junctions in use");
  t.changed(); run(t, 1); for (const n of t.roads.nodes.values()) if (n.linkVer === T.era) for (const l of n.links) { assert.equal(T.tracks.get(l.k), l, "a way over a junction that's no longer in use"); assert.ok(l.held <= T.list.filter((v) => v.link === l).length, `${l.k} held by nobody`); }
});
