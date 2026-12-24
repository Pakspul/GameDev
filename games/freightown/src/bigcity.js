// Freightown: the finished city from the menu, always the same one. It's laid with the same calls your finger makes, so
// everything in it can be built by hand. `lost` lists what didn't fit: a test keeps it empty.
//
//   NW  airport            N  round suburbs            NE  farms, mines, a freight station
//   W   the garden city    C  the centre in its ring   E   Eastbank, over the river
//   SW  forest, quarry     S  station, motorway, city industry   SE  the Works: no road leads there, only rail
//                          and the harbour on the river
//
// The Works is the test of the railway: raw materials, products and everybody who works there come and go by train.
import { Town, LOTS, RECIPES, ST } from "./town.js";
import { Curve, HIGH } from "./net.js";

const PI = Math.PI, TOP = 2 * HIGH;
/** Where things are, for the tour and the tests. */
export const PLACES = { centre: [0, -40], central: [0, 66], works: [286, 190], garden: [-290, -40], river: [166, 16], harbour: [148, 266] };

export function bigCity() {
  const t = new Town(7), lost = []; t.quiet = true;
  t.river = { curve: new Curve([[236, -400], [70, -130], [232, 60], [150, 400]]), half: 10 };
  const say = (what, why) => lost.push(what + ": " + why), unit = (v) => { const l = Math.hypot(...v); return [v[0] / l, v[1] / l]; };
  /** A way from a to b: straight, by a point (c), or by directions at both ends (d). h: heights at the ends. */
  const way = (kind, a, b, { c = null, d = null, h = [0, 0], k = 0.42, more = {} } = {}) => {
    if (kind === "street" && !h[0] && !h[1]) [a, b] = [a, b].map((q) => { const s = t.roads.snap(q[0], q[1], 4, { lo: -0.3 }); return s.node || s.edge ? [s.x, s.z] : q; });
    const curve = d ? Curve.join(a, unit(d[0]), b, unit(d[1]), k) : Curve.make(a, b, c), o = { curve, ends: h, r: kind === "rail" ? 0.6 : 1.6 }; let p = t.plan(kind, [a, b], o); if (!p.ok && kind !== "rail") p = t.plan(kind, [a, b], { ...o, r: 3.5 }); if (!p.ok) return say(`${kind} ${a.map(Math.round)} → ${b.map(Math.round)}`, p.why); for (const e of t.lay(p)) Object.assign(e, more);
  };
  const street = (...P) => { for (let i = 1; i < P.length; i++) way("street", P[i - 1], P[i]); }, avenue = (...P) => { for (let i = 1; i < P.length; i++) way("avenue", P[i - 1], P[i]); };
  /** A quarter of a circle, or any bend between two directions. */
  const bend = (kind, a, da, b, db) => way(kind, a, b, { d: [da, db], k: 0.39 });
  const put = (kind, x, z, more) => { const s = t.spot(kind, x, z); if (!s || !s.ok) return say(`${kind} ${x},${z}`, s ? "taken" : "no road"); return t.put(kind, s, more); };
  const land = (type, a, b) => { const r = t.areaSpot(type, a, b); if (!r.ok) return say(`${type} ${a} ${b}`, "taken"); return t.putArea(r); };
  /** Lots along one side of a road (1 is right, from a to b), as close together as they go: `pick(s, x, z)` gives the kinds to try. */
  const line = (e, side, pick) => {
    if (!e.k.front) return; const c = e.curve; if (Math.abs(t.roads.h(e, c.len / 2)) > 0.1) return;
    for (let s = e.ta + 1.5; s < c.len - e.tb - 1.2;) { const o = c.at(s), l = side * (e.k.half + 2.5), x = o.x - o.tz * l, z = o.z + o.tx * l; let step = 2.1; for (const kind of pick(s, x, z) || []) { const p = t.spot(kind, x, z, undefined, undefined, { e, s: s + LOTS[kind].w / 2 - 1.2, side }); if (p && p.ok) { t.put(kind, p); step = Math.max(1, p.s0 + p.w / 2 - s + 0.6); break; } } s += step; }
  };

  // ---- The centre: an avenue all round, a cross of avenues in it, and blocks that are full --------------------------------------
  const X = 92, N = -118, S = 38, M = -40, R = 28, ring = [["avenue", [-X + R, S], [X - R, S]], ["avenue", [X - R, S], [X, S - R], [1, 0], [0, -1]], ["avenue", [X, S - R], [X, N + R]], ["avenue", [X, N + R], [X - R, N], [0, -1], [-1, 0]], ["avenue", [X - R, N], [-X + R, N]], ["avenue", [-X + R, N], [-X, N + R], [-1, 0], [0, 1]], ["avenue", [-X, N + R], [-X, S - R]], ["avenue", [-X, S - R], [-X + R, S], [0, 1], [1, 0]]];
  for (const [k, a, b, da, db] of ring) if (da) bend(k, a, da, b, db); else way(k, a, b);
  // The metro follows the avenue under it. The first line goes round; the second climbs over it, twice.
  const metro = (a, b, h) => { const p = t.plan("metro", [a, b], { r: 1.2, ends: h || [HIGH, HIGH] }); if (!p.ok) return say(`metro ${a} → ${b}`, p.why); t.lay(p); };
  for (const [, a, b] of ring) metro(a, b);
  avenue([-392, M], [-184.5, M], [-X, M], [X, M], [330, M]); let last = [-352, HIGH]; for (const [x, h] of [[-142, HIGH], [-114, TOP], [-70, TOP], [-44, HIGH], [44, HIGH], [70, TOP], [114, TOP], [142, HIGH], [306, HIGH]]) { metro([last[0], M], [x, M], [last[1], h]); last = [x, h]; }
  avenue([0, S], [0, M], [0, N], [0, -232], [0, -288]);
  const EW = [M - 58.7, M - 41.4, M - 21.2, M + 21.2, M + 41.4, M + 58.7], NS = [-60, -30.5, 30.5, 60]; for (const x of NS) street([x, S], [x, N]); for (const z of EW) street([-X, z], [X, z]);

  // ---- South: the station, the motorway with two exits, industry along one avenue ---------------------------------------------
  const Q = 54.3, HW = 104, IND = 150, W1 = -184.5;
  way("street", [-64, S], [-64, Q]); street([-64, Q], [110.3, Q]); way("street", [0, S], [0, Q]);
  t.gate(t.roads, -406, 126, 0, 0, "west"); t.gate(t.roads, 406, HW, 0, 0, "east"); way("highway", [-406, 126], [-262, HW], { d: [[1, 0], [1, 0]] }); way("highway", [-262, HW], [-60, HW]); way("highway", [-60, HW], [150, HW]); way("highway", [150, HW], [340, HW]); way("highway", [340, HW], [406, HW]);
  const exit = (x, ...top) => {
    avenue(...top.map((z) => [x, z]), [x, 76]); way("avenue", [x, 76], [x, 94], { h: [0, HIGH] }); way("avenue", [x, 94], [x, 114], { h: [HIGH, HIGH] }); way("avenue", [x, 114], [x, 132], { h: [HIGH, 0] }); avenue([x, 132], [x, IND]);
    way("ramp", [x - 52, HW], [x, 132], { d: [[1, 0.06], [1, 0]] }); way("ramp", [x, 132], [x + 52, HW], { d: [[1, 0], [1, -0.06]] }); way("ramp", [x + 52, HW], [x, 76], { d: [[-1, -0.06], [-1, 0]] }); way("ramp", [x, 76], [x - 52, HW], { d: [[-1, 0], [-1, 0.06]] });
  };
  exit(46, S); exit(W1, -110, M); avenue([-250, IND], [W1, IND], [46, IND], [128, IND]);

  // ---- Round the ring: streets of flats and shops ----------------------------------------------------------------------------------
  const west = [-110.3, -124.7, -139.1, -153.5, -167.9]; street([W1, -96], [-X, -88]); street([W1, 20], [-X, 6]); for (const x of west) street([x, x < -160 ? -97 : -91], [x, x < -160 ? 20 : 15]);
  for (const z of [-136.3, -150.7, -165.1]) street([-86, z], [86, z]); for (const x of [-86, -44, 44, 86]) street([x, -165.1], [x, -150.7], [x, -136.3]); street([-44, -136.3], [-44, N]); street([44, -136.3], [44, N]);
  for (const x of [110.3, 124.7]) street([x, x > 120 ? -78 : -84], [x, 36]); street([X, -84], [124.7, -78]); street([X, -8], [124.7, -8]); street([110.3, 36], [124.7, 36]); street([110.3, Q], [110.3, 36]);

  // ---- Suburbs: streets in rings round a green, with gardens back to back --------------------------------------------------------------
  /** Rings of street round (x, z) that end on the road through the middle: `flat` when that runs west to east. */
  const rings = (x, z, radii, flat, sides = [1, -1]) => { for (const m of sides) { for (const r of radii) { const P = (u, v) => (flat ? [x + u, z + v * m] : [x + v * m, z + u]), D = (u, v) => (flat ? [u, v * m] : [v * m, u]); bend("street", P(-r, 0), D(0, 1), P(0, r), D(1, 0)); bend("street", P(0, r), D(1, 0), P(r, 0), D(0, -1)); } const a = radii[0], b = radii[radii.length - 1]; street(flat ? [x, z + a * m] : [x + a * m, z], flat ? [x, z + b * m] : [x + b * m, z]); } };
  rings(-290, M, [20, 35, 50, 65, 80], true); street([-340, Q], [W1, Q]); street([-290, 40], [-290, Q]); rings(0, -232, [20, 35, 50], false);
  street([-50, -232], [-176, -232]); rings(-112, -232, [20, 35, 50], true); way("street", [-176, -232], [-340, -214], { d: [[-1, 0], [-1, 0.2]] }); way("street", [-340, -214], [-376, M], { d: [[-1, 0.2], [0.05, 1]] }); street([W1, -110], [W1, -232]);

  // ---- Eastbank, over the river, and the country behind it -----------------------------------------------------------------------------------
  const EB = [214, 244.5, 275, 305.5]; for (const x of EB) street([x, M - 41.4], [x, M + 41.4]); for (const z of [M - 41.4, M - 21.2, M + 21.2, M + 41.4]) street(...EB.map((x) => [x, z])); street([124.7, -78], [EB[0], M - 41.4]);
  way("street", [330, M], [370, M]); way("street", [370, M], [370, 56]); way("street", [370, M], [370, -230]); way("street", [370, -230], [330, -270], { d: [[0, -1], [-1, 0]] }); way("street", [330, -270], [244.5, -190], { d: [[-1, 0], [0, 1]] }); way("street", [244.5, -190], [244.5, M - 41.4]); street([244.5, -170], [370, -160]);

  // ---- South-west and south: forest, quarry, farms ---------------------------------------------------------------------------------------------------
  const FOR = 206; way("street", [-222, IND], [-222, FOR]); street([-222, FOR], [-384, FOR]); way("street", [-222, FOR], [-222, 284]); street([-222, 250], [-384, 250]); street([-350, FOR], [-350, 250]);
  way("street", [-120, IND], [-120, 280]); street([-222, 236], [-120, 236]); way("street", [-120, 236], [84, 236]); way("street", [84, 236], [84, IND]); way("street", [-10, 236], [-10, 284]);

  // ---- The harbour, on the west bank below the railway: a terminal at the river, and three streets of storage and industry
  const H0 = 246, H1 = 294, HX = (x, z) => x - (z - H0) * 0.085, HS = [137.5, 116, 94.5]; street([84, 236], [HX(HS[2], H0), H0]); for (const z of [H0, H1]) street(...[...HS].reverse().map((x) => [HX(x, z), z])); for (const x of HS) street([HX(x, H0), H0], [HX(x, H1), H1]); street([HX(HS[2], H1), H1], [HX(HS[2], H1) - 34, H1]);

  // ---- The Works: streets of its own. Nothing leads to them but rail
  const WX = [217, 262.5, 308, 353.5], WZ = [168, 188.2, 208.4]; for (const z of WZ) street(...WX.map((x) => [x, z])); for (const x of WX) street(...WZ.map((z) => [x, z]));

  // ---- Rail ---------------------------------------------------------------------------------------------------------------------------------------------
  const cars = (n) => n * ST.slot + 0.3, station = (name, x, z, n, slots, more = {}) => { const s = t.stationSpot(x, z, n, slots ? cars(slots) : undefined, !!more.pax); if (!s || !s.ok) { say("station " + name, "taken"); return null; } return t.putStation(s, { yards: slots, name, ...more }); };
  const node = (i) => { const n = t.rails.nodes.get(i); return [n.x, n.z]; }, ends = (s, k = 0) => [node(s.in), node(s.out)].sort((p, q) => p[k] - q[k]);
  /** One track, and two side by side. Points are [x, z, direction x, direction z, height, true where both tracks meet]. The second
   *  track lies to the right (or, with -1.9 there, to the left), for trains that go from the first point to the last. */
  const rail = (a, b) => way("rail", [a[0], a[1]], [b[0], b[1]], { d: [[a[2], a[3]], [b[2], b[3]]], h: [a[4] || 0, b[4] || 0], k: 0.4 });
  const tracks = (...P) => { for (const m of [-1, 1]) for (let i = 1; i < P.length; i++) { const f = (p, j) => { const u = unit([p[2], p[3]]), w = m < 0 || p[5] === true || j === 0 || j === P.length - 1 ? 0 : p[5] || 1.9; return [p[0] - u[1] * w, p[1] + u[0] * w]; }, a = P[i - 1], b = P[i]; way("rail", f(a, i - 1), f(b, i), { d: [[a[2], a[3]], [b[2], b[3]]], h: [a[4] || 0, b[4] || 0], k: 0.4, more: { pref: m } }); } };
  // Passengers: the garden city, the centre, the Works.
  const PW = station("Garden City", -260, 62, 2, 0, { pax: true }), PC = station("Central", -6, 62, 4, 0, { pax: true }), PF = station("The Works", 286, 160, 2, 0, { pax: true });
  if (PW && PC && PF) { const [, a] = ends(PW), [b, c] = ends(PC), [d] = ends(PF); tracks([...a, 1, 0], [a[0] + 20, a[1], 1, 0], [b[0] - 20, b[1], 1, 0], [...b, 1, 0]); tracks([...c, 1, 0], [c[0] + 16, c[1], 1, 0], [176, c[1], 1, 0], [212, 84, 0.8, 1, HIGH, 2.6], [234, 122, 0.55, 1, HIGH, 2.6], [d[0] - 14, d[1], 1, 0], [...d, 1, 0]); }
  // Freight: one line of two tracks through the south, with every station beside it, so that nobody has to wait for a stop.
  const L = 180, LW = 236, world = t.putStation({ x: -442, z: L - 1.3, a: PI, w: 42.9, d: 14, n: 3, len: 20.9 }, { world: true, yards: 0, name: "world" }); t.outRail = L;
  const FF = station("Forest", -290, FOR - 5, 2, 5), FC = station("City", -12, IND + 5, 4, 7), FO = station("Works: out", WX[0] - 5, 187, 3, 7, { mode: "out" }), FI = station("Works: in", 286, WZ[2] + 5, 4, 9, { mode: "in" }), FL = station("Country", 375, -72, 4, 7);
  if (FF && FC && FO && FI && FL) {
    const j = (x, z) => [x, z, 1, 0, 0, true], J = { f1: j(-352, L), f2: j(-240, L), c1: j(-84, L), c2: j(60, L), o: j(166, LW), i1: j(228, LW), i2: j(354, LW) }, on = ([x, z], u, w) => [x + u, z, 1, 0, 0, w], [f1, f2] = ends(FF), [c1, c2] = ends(FC), [i1, i2] = ends(FI), [, o] = ends(FO, 1), [, l] = ends(FL, 1), [, w] = ends(world);
    tracks([...w, 1, 0], on(w, 14), on(J.f1, -14), J.f1, on(J.f1, 14, -1.9), on(J.f2, -14, -1.9), J.f2, on(J.f2, 14), on(J.c1, -14), J.c1, on(J.c1, 14), on(J.c2, -14), J.c2, on(J.c2, 14), on(J.c2, 34), [122, 208, 1, 1], on(J.o, -14), J.o, on(J.o, 14), on(J.i1, -14), J.i1, on(J.i1, 14), on(J.i2, -14), J.i2,
      [375.2, 227.2, 1, -1], [384, 206, 0, -1], [384, 150, 0, -1], [384, 122, 0, -1, -HIGH], [384, 88, 0, -1, -HIGH], [384, 58, 0, -1], [l[0] + 1, l[1] + 16, 0, -1], [...l, 0, -1]);
    rail(J.f1, [...f1, 1, 0]); rail([...f2, 1, 0], J.f2); rail(J.c1, [...c1, 1, 0]); rail([...c2, 1, 0], J.c2); rail(J.o, [...o, 0, -1]); rail([...o, 0, 1], J.i1); rail(J.i1, [...i1, 1, 0]); rail([...i2, 1, 0], J.i2);
  }

  // ---- Under the ground: a street below the river, and two subway lines, one a level below the other ------------------------
  const E2 = [EB[0], M + 41.4]; way("street", [124.7, 20], [146, 20], { h: [0, -HIGH] }); way("street", [146, 20], [190, 12], { d: [[1, 0], [1, -0.25]], h: [-HIGH, -HIGH] }); way("street", [190, 12], E2, { d: [[1, -0.25], [1, -0.5]], h: [-HIGH, 0] });
  const D3 = -3 * HIGH, D4 = -4 * HIGH, sub = (h, ...P) => { for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i]; way("subway", [a[0], a[1]], [b[0], b[1]], { d: [[a[2], a[3]], [b[2], b[3]]], h: [h, h] }); } };
  sub(D3, [-14, -262, 0, 1], [-14, -200, 0, 1], [15, -140, 0, 1], [15, 20, 0, 1], [24, 80, 0, 1], [24, 166, 0, 1]);
  sub(D4, [-352, 46, 1, 0], [-200, 46, 1, 0], [-120, 10, 1, -0.2], [-40, -2, 1, 0], [100, -2, 1, 0], [200, -30, 1, 0], [324, -30, 1, 0]);
  for (const [x, z, l] of [[-14, -246, -3], [-14, -206, -3], [15, -128, -3], [15, -70, -3], [15, -14, -3], [22, 48, -3], [24, 146, -3], [-330, 46, -4], [-270, 46, -4], [-208, 46, -4], [-104, 6, -4], [-20, -2, -4], [60, -2, -4], [228, -30, -4], [300, -30, -4]]) { const s = t.stopSpot(x, z, l); if (s && s.ok) t.putStop(s); else say(`subway stop ${x},${z}`, s ? s.why : "no track"); }

  // ---- What a road can be besides: metro down the middle of the avenue north and in the lanes of the street along the station,
  //      and two streets north of the centre that are one way, one there and one back ---------------------------------------------------
  const along = (x0, z0, x1, z1) => {
    const o = {}, l = Math.hypot(x1 - x0, z1 - z0), u = [(x1 - x0) / l, (z1 - z0) / l], on = (e) => { e.curve.at(e.curve.len / 2, o); const a = (o.x - x0) * u[0] + (o.z - z0) * u[1]; return a > 0 && a < l && Math.abs((o.x - x0) * u[1] - (o.z - z0) * u[0]) < 1 && Math.abs(o.tx * u[0] + o.tz * u[1]) > 0.9; };
    const e = [...t.roads.edges.values()].find(on), list = e ? t.roads.run(e, true).filter(([f]) => on(f)) : []; if (!e) return list; const a = t.roads.line(list).at(0); return a.tx * u[0] + a.tz * u[1] > 0 ? list : list.reverse().map(([f, d]) => [f, -d]);
  };
  const alter = (list, want) => { const r = list.length ? t.rebuild(t.roads, list, want) : { why: "no road" }; if (!r.ok) say("change " + Object.keys(want), r.why); };
  alter(along(0, N, 0, -288), { tram: "mid" }); alter(along(-64, Q, 110.3, Q), { tram: "lane" }); alter(along(-86, -136.3, 86, -136.3), { one: 1 }); alter(along(86, -150.7, -86, -150.7), { one: 1 }); t.trams();
  for (const [x, z] of [[0, -127], [0, -190], [0, -222], [0, -276], [-54, Q], [-6, Q], [34, Q], [100, Q]]) { const s = t.stopSpot(x, z, 0); if (s && s.ok) t.putStop(s); else say(`road stop ${x},${z}`, s ? s.why : "no track"); }

  // ---- Metro stops ----------------------------------------------------------------------------------------------------------------------------------------------
  for (const [x, z] of [[14, S], [-44, S], [X, 0], [X, -72], [46, N], [-46, N], [-X, -72], [-X, 0], [-318, M], [-262, M], [-200, M], [-150, M], [-16, M], [16, M], [144.5, M], [229, M], [290, M]]) { const s = t.stopSpot(x, z, null); if (s && s.ok) t.putStop(s); else say(`stop ${x},${z}`, "taken"); }

  // ---- What stands there: first what has its own place ----------------------------------------------------------------------------------------------------------------
  const few = (list) => { let k = 0; return () => list[k++ % list.length]; };
  for (const x of [-26, -21, -16, -11, -6]) for (const z of [M + 21.2 + 3, M + 41.4 - 3]) put("park", x, z); land("wood", [-27, M + 27.2], [-3.5, M + 35.4]);
  put("school", 20, M - 41.4 + 6); put("clinic", 74, M + 21.2 + 6); put("school", -146, 20); put("clinic", -146, -96); put("school", -290, -33); put("clinic", -290, -47); put("school", 8, -238); put("school", 236, M + 21.2 + 6); put("clinic", 262, M - 21.2 - 6); for (const [x, z] of [[-298, -26], [-298, -54], [-282, -54], [-8, -238], [-8, -226], [-104, -226], [-120, -238], [-120, -226], [-104, -238]]) put("park", x, z);
  put("airport", -262, -240); for (const [x, z] of [[-215, -236], [-300, -230], [-232, -236]]) put("office3", x, z);
  // Raw materials, each with its land.
  const raw = [["lumber", -262, 212], ["lumber", -300, 212], ["lumber", -336, 212], ["lumber", -262, 244], ["lumber", -310, 244], ["lumber", -372, 212], ["quarry", -240, 256], ["quarry", -270, 256], ["sandpit", -300, 256], ["sandpit", -330, 256], ["quarry", -372, 256],
    ["farm", -60, 230], ["farm", -30, 242], ["farm", 24, 230], ["farm", 56, 242], ["farm", -126, 200], ["farm", -150, 242], ["farm", -190, 230], ["farm", 78, 206],
    ["farm", 364, -12], ["well", 364, 2], ["farm", 364, 14], ["well", 364, 30], ["farm", 364, 44], ["farm", 364, -80], ["farm", 364, -110], ["farm", 250, -120], ["farm", 238, -150], ["farm", 290, -172], ["mine", 376, -112], ["mine", 376, -124], ["mine", 376, -136], ["mine", 376, -150], ["well", 364, -190], ["mine", 376, -190], ["mine", 376, -204], ["quarry", 330, -276], ["sandpit", 300, -262], ["well", 238, -200]]; for (const [k, x, z] of raw) put(k, x, z);
  for (const [a, b] of [[[-288, 216], [-268, 236]], [[-326, 216], [-306, 236]], [[-346, 222], [-332, 244]], [[-252, 216], [-230, 246]], [[-388, 263], [-345, 292]], [[-341, 263], [-292, 292]], [[-288, 263], [-232, 292]], [[-388, 216], [-356, 246]]]) land("wood", a, b);
  for (const [a, b] of [[[-108, 190], [-74, 224]], [[-70, 190], [-36, 224]], [[-32, 190], [8, 224]], [[12, 190], [50, 224]], [[54, 190], [74, 224]], [[-112, 250], [-70, 290]], [[-66, 250], [-18, 290]], [[0, 250], [44, 288]], [[-170, 190], [-136, 228]], [[-212, 194], [-178, 224]], [[-212, 248], [-170, 288]], [[-166, 248], [-130, 288]],
    [[320, -22], [356, 0]], [[322, 6], [356, 26]], [[316, 32], [356, 56]], [[320, -72], [356, -50]], [[318, -100], [356, -78]], [[314, -128], [356, -106]], [[312, -152], [356, -134]], [[258, -112], [304, -90]], [[258, -160], [304, -134]], [[262, -200], [304, -180]], [[310, -198], [352, -176]], [[200, -140], [230, -100]]]) land("field", a, b);
  // The Works: two rows of factories a street, storage between them, offices near the passengers' station.
  const make = few(["planks", "steel", "food", "plastic", "glass", "furniture", "electronics", "steel", "cars", "food", "planks", "concrete", "electronics", "plastic", "furniture", "cars"]); let slot = 0;
  for (const e of [...t.roads.edges.values()]) { const o = e.curve.at(e.curve.len / 2); if (o.x < 210 || o.z < 160 || Math.abs(o.tz) > 0.5) continue; for (const m of [1, -1]) line(e, m, (s, x, z) => (z < WZ[0] ? ["office2", "park"] : z > WZ[2] ? ["park"] : [slot++ % 2 ? "depot" : "factory", "office2", "park"])); }
  for (const l of t.lots.values()) if (l.kind === "factory" && l.x > 200) t.setMake(l, make());
  // The harbour: the terminal, storage along the first two streets, factories that use what's near behind them.
  put("port", 150, 266); const north = few(["food", "furniture", "food", "steel", "concrete", "food"]); let turn = 0;
  for (const e of [...t.roads.edges.values()]) { const o = e.curve.at(e.curve.len / 2); if (o.x < 76 || o.x > 150 || o.z < 243) continue; const across = Math.abs(o.tx) > 0.7, first = o.x > 125; for (const m of [1, -1]) line(e, m, (s, x, z) => (across ? (z < H0 ? ["office2", "shop2", "park"] : z > H1 ? null : [["shop2", "park", "office2"][turn++ % 3], "park"]) : first ? ["depot", "park"] : [["depot", "factory", "depot"][turn++ % 3], "office2", "park"])); }
  for (const l of t.lots.values()) if (l.kind === "factory" && l.x > 76 && l.x < 150 && l.z > 240) t.setMake(l, north());
  // The city's own industry, along the avenue south of the motorway.
  for (const [g, x, z] of [["food", -40, IND - 6], ["food", -56, IND + 6], ["planks", -100, IND + 6], ["furniture", -84, IND + 6], ["concrete", 104, IND + 6], ["steel", 92, IND - 6], ["food", 68, IND - 6], ["plastic", -146, IND + 6], ["glass", -160, IND - 6]]) put("factory", x, z, { make: g });

  // ---- Then every road in the city, both sides, high in the middle and lower further out
  const some = (list) => list[Math.floor(t.rand() * list.length)], SMALL = ["flats", "office2", "shop2", "flats", "park"], sizes = (big, small) => [some(big), some(small), "shop2", "park"], round = (x, z, cx, cz) => Math.hypot(x - cx, z - cz);
  const zone = (x, z) => {
    if (x > 196 && z > 140) return null; if (z > 140) return z < 162 && x > -215 && x < 126 ? [some(["depot", "depot", "office3"]), "office2", "shop2"] : z > 225 && z < 247 && x > -108 && x < 80 ? ["home"] : null; if (z > 74 || x > 318) return null;
    if (Math.abs(x) < X && z < S && z > N) { const d = round(x * 0.9, z, 0, M); return d < 40 ? sizes(["sky", "office4", "tower", "office4", "office3", "mall"], ["office2", "shop2"]) : d < 66 ? sizes(["tower", "office3", "tower", "tower", "office3", "mall"], ["office2", "shop2", "flats"]) : sizes(["tower", "office3", "flats", "flats"], SMALL); }
    if (x > 196) return z > M + 60 || z < M - 60 ? (z < -100 ? null : ["flats", "home"]) : round(x, z, 260, M) < 34 ? sizes(["office4", "tower", "office3", "sky", "tower"], ["office2", "shop2"]) : sizes(["tower", "office3", "flats", "flats"], SMALL);
    if (z > S) return x > -100 ? sizes(["office3", "flats", "flats", "flats"], ["shop2", "flats", "office2", "flats"]) : Math.abs(z - Q) < 9 ? sizes(["flats", "shop2"], ["flats", "home"]) : ["home"];
    if (x > W1 - 9 && x < 140 && z > -174) return Math.abs(x) < 104 && z > N - 12 ? sizes(["tower", "office3", "flats"], SMALL) : Math.abs(z - M) < 9 ? sizes(["office3", "shop2", "tower"], ["shop2", "flats"]) : [some(["flats", "flats", "home", "shop2", "flats", "office2"]), "home", "shop2", "park"];
    if (Math.abs(z - M) < 9) return x < -375 ? null : [some(["shop2", "flats", "flats", "home"]), "shop2"]; if (Math.abs(x) < 9 && z < -170) return [some(["shop2", "flats", "home"]), "home"]; if (x < -168 && z < -130) return x < W1 + 9 && x > W1 - 9 ? ["home"] : null; return ["home", "park"];
  };
  for (const pass of [2.4, 0]) for (const e of [...t.roads.edges.values()]) if (pass ? e.k.half >= 2.4 : true) for (const m of [1, -1]) line(e, m, (s, x, z) => zone(x, z));
  for (const l of t.lots.values()) { l.built = 1; l.age = 0; l.kept = 1; if (l.make || t.makes(l)) l.out = 2 + (l.v % 5); if (l.kind === "factory") l.stock = Object.fromEntries(Object.keys(RECIPES[l.make].in).map((g) => [g, 4])); }
  // Storage has something in it from the start: products, and what the factories nearby work with.
  const has = { works: few(["steel", "ore", "plastic", "planks", "glass", "furniture", "sand", "oil"]), port: few(["food", "grain", "concrete", "planks", "food", "furniture", "steel", "grain", "glass", "stone"]) }; for (const l of t.lots.values()) if (l.kind === "depot") for (const s of l.slots) { const g = has[l.x > 200 ? "works" : "port"](); if (t.has(l, g)) continue; s.g = g; s.n = 11 + Math.floor(t.rand() * 6); }
  t.quiet = false; t.works(); t.changed(); t.reach(); for (const l of t.lots.values()) if (l.far) l.crew = Math.floor(LOTS[l.kind].jobs * 0.7);
  // What lies in the yards when you come in (called once the city has run for a while).
  const stock = () => { const fill = (s, list) => { if (s) list.forEach(([g, n], k) => { if (s.slots[k]) Object.assign(s.slots[k], { g, n }); }); }; fill(FC, [["food", 15], ["electronics", 14], ["grain", 13], ["furniture", 12]]); fill(FL, [["grain", 17], ["oil", 14], ["ore", 18]]); fill(FF, [["wood", 20], ["stone", 14], ["sand", 12]]); fill(FO, [["cars", 9], ["furniture", 12], ["steel", 10]]); fill(FI, [["ore", 20], ["wood", 16], ["oil", 12], ["sand", 10], ["grain", 15]]);
    // A ship lies at the quay, half loaded.
    for (const l of t.ships.ports) { [["food", 24], ["furniture", 18], ["food", 9], ["concrete", 14], ["cars", 8], ["planks", 21], ["electronics", 11], ["glass", 13], ["steel", 16]].forEach(([g, n], k) => Object.assign(l.slots[k], { g, n })); t.ships.list = []; const S = ["food", "furniture", "steel", "food", "glass", "planks"]; t.ships.add(l, Array.from({ length: 34 }, (_, k) => S[(k >> 2) % 6])); } };
  stock(); return { town: t, lost, stock };
}
