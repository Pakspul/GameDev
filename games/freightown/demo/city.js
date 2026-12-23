// Freightown demo: the city you start with, always the same one. It's laid with the same calls your finger makes, so
// everything in it can be built by hand. `lost` lists what didn't fit: a test keeps it empty.
import { Town, LOTS, RECIPES } from "./town.js";
import { Curve, HIGH } from "./net.js";

export function demoCity() {
  const t = new Town(7), lost = [];
  t.river = { curve: new Curve([[128, -230], [96, -80], [132, 40], [92, 230]]), half: 8.5 };
  const say = (what, why) => lost.push(what + ": " + why);
  /** A way from a to b: straight, by a point (c), or by directions at both ends (d). h: heights at the ends. */
  const way = (kind, a, b, { c = null, d = null, h = [0, 0] } = {}) => { if (kind === "street" && !h[0] && !h[1] && !(Math.abs(b[0] - 192) < 1 && Math.abs(b[1] - 6) < 1)) [a, b] = [a, b].map((q) => { const s = t.roads.snap(q[0], q[1], 5.5); return s.node || s.edge ? [s.x, s.z] : q; }); const curve = d ? Curve.join(a, unit(d[0]), b, unit(d[1])) : Curve.make(a, b, c), o = { curve, ends: h, r: 1.6 }; let p = t.plan(kind, [a, b], o); if (!p.ok) p = t.plan(kind, [a, b], { ...o, r: 4.5 }); if (!p.ok) return say(`${kind} ${a} → ${b}`, p.why); t.lay(p); };
  const unit = (v) => { const l = Math.hypot(...v); return [v[0] / l, v[1] / l]; };
  const put = (kind, x, z, more) => { const s = t.spot(kind, x, z); if (!s || !s.ok) return say(`${kind} ${x},${z}`, s ? "taken" : "no road"); return t.put(kind, s, more); };
  /** Fills one side of a road with lots, from a to b, as you do by dragging along it. */
  const row = (kinds, a, b, n = 60) => { const list = [].concat(kinds); let k = 0; for (let i = 0; i <= n; i++) { const s = t.spot(list[k % list.length], a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); if (s && s.ok && Math.hypot(s.x - a[0] - (b[0] - a[0]) * i / n, s.z - a[1] - (b[1] - a[1]) * i / n) < 5) { t.put(list[k % list.length], s); k++; } } if (!k) say(`${kinds} ${a} → ${b}`, "nothing fits"); return k; };
  const land = (type, a, b) => { const r = t.areaSpot(type, a, b); if (!r.ok) return say(`${type} ${a} ${b}`, "taken"); t.putArea(r); };

  // ---- The motorway, and its exit to the main avenue
  const gate = (net, x, z, kind) => t.gate(net, x, z, 0, 0, kind);
  gate(t.roads, -236, 88, "west"); gate(t.roads, 236, 14, "east");
  way("highway", [-236, 88], [-96, 62], { d: [[1, -0.05], [1, 0]] }); way("highway", [-96, 62], [60, 62]); way("highway", [60, 62], [236, 14], { d: [[1, 0], [1, -0.35]] });
  way("avenue", [-20, 118], [-20, 92]); way("avenue", [-20, 92], [-20, 71], { h: [0, HIGH] }); way("avenue", [-20, 71], [-20, 53], { h: [HIGH, HIGH] }); way("avenue", [-20, 53], [-20, 32], { h: [HIGH, 0] });
  way("ramp", [-72, 62], [-20, 92], { d: [[1, 0.06], [1, 0]] }); way("ramp", [-20, 92], [32, 62], { d: [[1, 0], [1, -0.06]] });
  way("ramp", [32, 62], [-20, 32], { d: [[-1, -0.06], [-1, 0]] }); way("ramp", [-20, 32], [-72, 62], { d: [[-1, 0], [-1, 0.06]] });

  // ---- Avenues and the centre
  way("avenue", [-20, 32], [-20, -20]); way("avenue", [-20, -20], [-12, -100], { d: [[0, -1], [0.35, -1]] });
  way("avenue", [-20, -20], [-150, -52], { d: [[-1, 0], [-1, -0.5]] }); way("avenue", [-20, -20], [66, -20]); way("avenue", [66, -20], [186, -52], { d: [[1, 0], [1, -0.1]] });
  way("avenue", [-12, -100], [44, -88], { d: [[1, -0.1], [1, 0.3]] });
  way("street", [10, -20], [16, -99], { d: [[0, -1], [0.2, -1]] }); way("street", [38, -20], [44, -88], { d: [[0, -1], [0.2, -1]] }); way("street", [66, -20], [70, -80], { d: [[0, -1], [0.1, -1]] });
  way("street", [-20, -48], [68, -48]); way("street", [-17, -74], [70, -72], { c: [30, -80] });
  way("street", [44, -88], [70, -80], { d: [[1, 0.3], [1, 0.3]] });
  way("street", [10, -20], [10, 26]); way("street", [38, -20], [38, 22]); way("street", [-20, 6], [66, 6]); way("street", [66, 6], [66, -20]); 
  way("street", [10, 26], [38, 22], { c: [26, 34] });

  // ---- The suburb: streets that bend round each other
  way("street", [-60, -23], [-62, 26], { d: [[0, 1], [-0.3, 1]] }); way("street", [-62, 26], [-122, -2], { d: [[-1, 0.5], [-0.2, -1]] }); way("street", [-122, -2], [-112, -39], { d: [[0, -1], [0.5, -1]] });
  way("street", [-62, 2], [-120, -8], { c: [-92, 6] }); way("street", [-90, -31], [-90, 1], { d: [[0.1, 1], [-0.1, 1]] });
  way("street", [-62, -23], [-60, -78], { d: [[-0.1, -1], [0.3, -1]] }); way("street", [-60, -78], [-14, -90], { d: [[0.4, -1], [1, 0.1]] }); way("street", [-60, -78], [-104, -74], { d: [[-0.6, -1], [-0.3, 1]] }); way("street", [-104, -74], [-104, -36], { d: [[-0.1, 1], [0, 1]] });
  way("street", [-61, -52], [-20, -46], { d: [[1, 0.2], [1, 0]] });

  // ---- South: industry along one road, the tracks behind it
  way("street", [-150, 112], [-20, 118], { d: [[1, 0.1], [1, 0]] }); way("street", [-20, 118], [84, 118]); way("street", [-84, 117], [-84, 158]); way("street", [-150, 112], [-196, 150], { d: [[-1, -0.1], [-0.3, 1]] });
  // ---- East of the river: farms and mines, on a road that goes over the motorway
  way("street", [186, -52], [192, 6], { d: [[0.2, 1], [0, 1]] }); way("street", [192, 6], [192, 20], { h: [0, HIGH] }); way("street", [192, 20], [192, 34], { h: [HIGH, HIGH] }); way("street", [192, 34], [192, 48], { h: [HIGH, 0] }); way("street", [192, 48], [192, 88]);
  way("street", [192, 88], [140, 88]); way("street", [192, 88], [212, 150], { d: [[0, 1], [0.2, 1]] }); way("street", [186, -52], [206, -130], { d: [[0.1, -1], [0.2, -1]] }); way("street", [150, -47], [148, -130], { d: [[0, -1], [0, -1]] });
  way("street", [-150, -52], [-186, -110], { d: [[-1, -0.5], [-0.2, -1]] }); way("street", [-150, -52], [-190, -20], { d: [[-1, 0.4], [-0.4, 1]] });

  // ---- Rail
  const station = (x, z, n, yards, name) => { const s = t.stationSpot(x, z, n); if (!s || !s.ok) { say("station " + name, "taken"); return null; } return t.putStation(s, { yards, name }); };
  const A = station(38, 124, 3, 3, "city"), B = station(166, 94, 2, 3, "east"), ends = (s) => [t.rails.nodes.get(s.in), t.rails.nodes.get(s.out)].sort((p, q) => p.x - q.x).map((n) => [n.x, n.z]);
  const W = t.putStation({ x: -272, z: 137, a: Math.PI, w: 42.9, d: 14, n: 3, len: 20.9 }, { world: true, yards: 0, name: "world" });
  if (A && B) { const [aw, ae] = ends(A), [bw] = ends(B), [, we] = ends(W); way("rail", ae, bw, { d: [[1, 0], [1, 0]] }); const m = [-60, aw[1] + 4]; way("rail", aw, m, { d: [[-1, 0], [-1, 0]] }); way("rail", m, we, { d: [[-1, 0], [-1, 0]] }); }

  // ---- The metro: over the main avenue, then round the centre
  const ave = (x0, z0, x1, z1) => { const p = t.plan("metro", [[x0, z0], [x1, z1]], { r: 1.6 }); if (!p.ok) return say(`metro ${x0},${z0}`, p.why); t.lay(p); };
  ave(-20, 28, -20, -20); ave(-20, -20, -12, -100); ave(-12, -100, 44, -88);
  for (const [x, z] of [[-20, 22], [-20, -12], [-18, -58], [-9, -100], [38, -90]]) { const s = t.stopSpot(x, z); if (s && s.ok) t.putStop(s); else say(`stop ${x},${z}`, "taken"); }

  // ---- What stands there
  for (const [k, x, z] of [["sky", -10, -36], ["office4", 2, -36], ["sky", 4, -62], ["office4", 20, -56], ["mall", 20, -28], ["tower", 30, -62], ["office3", 30, -28], ["tower", -30, -34], ["tower", -32, -64], ["office3", -4, -10], ["mall", -28, -8], ["office3", 2, -86], ["tower", 50, -60], ["tower", 58, -40]]) put(k, x, z);
  put("school", 48, -12); put("clinic", 20, 14); put("school", -70, 6); for (const [x, z] of [[0, 10], [46, 12], [-56, -14], [-82, -20], [-104, 12], [-54, -62], [56, -28], [-98, -60], [-26, 12]]) put("park", x, z);
  row(["shop", "shop", "office"], [-17, 28], [-17, 10]); row(["office", "shop"], [-24, 28], [-24, -2]); row(["shop"], [14, -16], [62, -16]); row(["shop", "office"], [42, -24], [62, -24]);
  row(["flats"], [14, 2], [62, 2]); row(["flats"], [14, 10], [62, 10]); row(["flats", "flats", "shop"], [-16, 2], [6, 2]); row(["flats"], [6, 20], [6, 12]); row(["flats"], [34, 18], [34, 10]); row(["flats"], [42, -44], [64, -44]); row(["flats", "shop"], [42, -52], [64, -52]); row(["flats"], [48, -76], [66, -74]); row(["flats"], [40, -68], [40, -52]); row(["home", "flats"], [74, -26], [76, -76]); row(["flats"], [62, -26], [66, -68]);
  row(["shop", "shop", "flats"], [-30, -24], [-84, -36]); row(["flats", "shop"], [-34, -14], [-54, -16]); row(["home"], [-66, -18], [-106, -32]);
  for (const [a, b] of [[[-56, -10], [-56, 24]], [[-66, 8], [-68, 24]], [[-70, 32], [-118, 8]], [[-126, -4], [-120, -36]], [[-66, 6], [-116, -2]], [[-70, -2], [-114, -10]], [[-94, -26], [-94, -4]], [[-86, -26], [-86, -4]], [[-66, -28], [-66, -72]], [[-56, -30], [-54, -76]], [[-52, -84], [-20, -94]], [[-50, -76], [-22, -84]], [[-66, -84], [-100, -88]], [[-70, -76], [-98, -74]], [[-108, -72], [-108, -44]], [[-100, -70], [-100, -42]], [[-54, -56], [-26, -52]], [[-54, -46], [-26, -42]]]) row(["home"], a, b);
  // Raw materials and factories, each with its own land.
  for (const [g, x, z] of [["planks", -112, 122], ["furniture", -98, 122], ["steel", -64, 124], ["steel", -50, 124], ["plastic", -36, 124], ["food", -40, 112], ["food", -54, 112], ["electronics", -68, 111], ["concrete", -98, 108], ["glass", -112, 107], ["cars", -128, 106], ["planks", -126, 120]]) put("factory", x, z, { make: g });
  row(["office", "shop"], [2, 112], [30, 112]);
  for (const [x, z] of [[-92, 142], [-76, 146]]) put("lumber", x, z); land("wood", [-128, 138], [-100, 160]); land("wood", [-68, 141], [-42, 162]); put("lumber", -194, 128); land("wood", [-180, 140], [-160, 160]);
  for (const [k, x, z] of [["farm", 184, 56], ["farm", 200, 62], ["farm", 178, 82], ["farm", 152, 82], ["mine", 204, 106], ["mine", 196, 122], ["well", 212, 122], ["quarry", 202, 140], ["farm", 182, -20], ["farm", 198, -8], ["farm", 142, -66], ["farm", 156, -84], ["mine", 142, -112], ["well", 156, -112], ["sandpit", 196, -80], ["quarry", 208, -96]]) put(k, x, z);
  for (const [a, b] of [[[160, 62], [178, 74]], [[140, 64], [158, 77]], [[206, 54], [226, 74]], [[160, -32], [176, -10]], [[205, -26], [226, 4]], [[162, -96], [184, -66]], [[164, 4], [180, -8]]]) land("field", a, b);
  // The rest of the city: along every road, high in the middle, lower further out, houses at the edge.
  const far = (x, z) => Math.hypot((x - 18) * 0.9, z + 46), near = [["shop", "office", "flats", "tower", "office"], ["flats", "shop", "office", "flats"], ["flats", "home", "flats", "shop"]]; let turn = 0;
  for (const e of [...t.roads.edges.values()]) if (e.k.front && Math.abs(t.roads.h(e, e.curve.len / 2)) < 0.1) for (const m of [-1, 1]) for (let s = e.ta + 1; s < e.curve.len - e.tb - 1; s += 1.3) {
    const o = e.curve.at(s), l = m * (e.k.half + 2.6), x = o.x - o.tz * l, z = o.z + o.tx * l; if (z > 40 || x > 96 || x < -146) continue; const d = far(x, z), list = d < 42 ? near[0] : d < 62 ? near[1] : d < 84 ? near[2] : ["home"], kind = list[turn % list.length], p = t.spot(kind, x, z);
    if (p && p.ok && Math.hypot(p.x - x, p.z - z) < LOTS[kind].d / 2 + 3) { t.put(kind, p); turn++; } else if (kind === "tower") turn++;
  }
  put("airport", -200, -84); for (const [x, z] of [[-176, -60], [-182, -40]]) put("park", x, z); row(["office"], [-164, -52], [-182, -78]);
  for (const l of t.lots.values()) { l.built = 1; l.age = 0; if (l.make || t.makes(l)) l.out = 2 + (l.v % 5); if (l.kind === "factory") l.stock = Object.fromEntries(Object.keys(RECIPES[l.make].in).map((g) => [g, 4])); }
  // What lies in the yards when you come in (called once the city has run for a while).
  const stock = () => { const fill = (s, list) => { if (s) list.forEach(([g, n], k) => { if (s.slots[k]) Object.assign(s.slots[k], { g, n }); }); }; fill(A, [["electronics", 15], ["wood", 14], ["ore", 13], ["grain", 12]]); fill(B, [["grain", 17], ["oil", 14], ["stone", 12]]); };
  stock(); t.changed(); return { town: t, lost, stock };
}
