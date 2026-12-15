// TBD's world in Node, no browser: the same seed makes the same planet, the pod lands on firm ground with the fixed
// places around it, the rings (crash site, veins, the rest) hold, veins are seams, scenery is never in the way,
// zone levels rise slowly and then fast in the Deep Dark, crawlers stay on their leash, dev scenarios work.
//
//   npm run test:tbd
import test from "node:test";
import assert from "node:assert/strict";
import { World, T, CHUNK, N, DEEP, RING, zoneLevel, darkness, crawlers, MAPPED, VEINS, ringOf, distTo, veinShape } from "../../games/tbd/src/world.js";
import { SCENARIOS, buildScenario, MAX_BAT } from "../../games/tbd/src/scenarios.js";
import { powerNet, baseAt, centreOf } from "../../games/tbd/src/base.js";
import { Factory } from "../../games/tbd/src/factory.js";
import { BUILD } from "../../games/tbd/src/config.js";
import { STYLES, STYLE_IDS } from "../../games/tbd/src/styles.js";

test("the same seed makes the same planet, another seed another one", () => {
  const a = new World(42), b = new World(42), c = new World(43);
  const ca = a.chunk(3, -2), cb = b.chunk(3, -2), cc = c.chunk(3, -2);
  assert.deepEqual([...ca.h], [...cb.h]);
  assert.deepEqual(ca.things.map((t) => t.id), cb.things.map((t) => t.id));
  assert.notDeepEqual([...ca.h], [...cc.h]);
});

test("a chunk has (N+1)² samples of every field, and every terrain class shows up nearby", () => {
  const w = new World(7), S = N + 1, seen = new Set();
  const c = w.chunk(0, 0);
  for (const k of ["h", "shade", "cls"]) assert.equal(c[k].length, S * S);
  for (const k of ["lake", "rock", "rg", "floor"]) assert.equal(c.f[k].length, S * S);
  for (let y = -5000; y < 5000; y += 40) for (let x = -5000; x < 5000; x += 40) seen.add(w.sample(x, y).cls);
  for (const v of Object.values(T)) assert.ok(seen.has(v), "terrain class " + v);
});

test("the pod lands on firm ground, with the same first finds on every planet", () => {
  for (const seed of [1, 2, 3, 99, 12345]) {
    const w = new World(seed);
    for (let a = 0; a < 6.28; a += 0.5) for (const r of [0, 150, 300]) assert.notEqual(w.sample(Math.cos(a) * r, Math.sin(a) * r).cls, T.ICE, `ice near the pod on planet ${seed}`);
    const kinds = new Set(w.thingsNear(0, 0, 4600).map((t) => t.kind));
    for (const k of ["pod", "scrap", "cell", "iron", "copper", "camp", "vent", "wreck", "probe"]) assert.ok(kinds.has(k), `${k} near the pod on planet ${seed}`);
    const scrap = w.thingsNear(0, 0, RING.crash).filter((t) => t.kind === "scrap");
    assert.ok(scrap.length >= 10 && scrap.reduce((n, t) => n + t.n, 0) >= 30, `enough scrap at the crash site on planet ${seed}`);
    assert.ok(w.solidsNear(0, 0).some((s) => s.kind === "pod"), "the pod is solid");
    for (const k of ["iron", "copper"]) assert.notEqual(w.sample(w.starterAt(k).x, w.starterAt(k).y).cls, T.ICE, `the first ${k} vein in a lake on planet ${seed}`);
    // The first vent has a vein of each close by: the first factory goes there.
    const v = w.starterAt("vent");
    for (const k of ["iron", "copper"]) assert.ok(w.thingsNear(v.x, v.y, 520).some((t) => t.kind === k && t.id.startsWith("start:")), `${k} by the vent on planet ${seed}`);
  }
});

test("the rings: only the pod and its wreckage at the crash site, then only veins, then everything", () => {
  for (const seed of [1, 2, 3, 99, 12345]) {
    const w = new World(seed), at = { crash: new Set(), veins: new Set(), open: new Set() };
    for (let j = -24; j < 24; j++) for (let i = -24; i < 24; i++) for (const t of w.thingsOf(i, j)) {
      const r = ringOf(Math.hypot(t.x, t.y));
      if (at[r]) at[r].add(t.kind);
    }
    assert.deepEqual([...at.crash].sort(), ["cell", "pod", "scrap"], `crash site on planet ${seed}`);
    assert.deepEqual([...at.veins].sort(), ["copper", "iron"], `vein ring on planet ${seed}`);
    for (const k of ["vent", "wreck", "probe", "crystal"]) assert.ok(at.open.has(k), `${k} past the vein ring on planet ${seed}`);
  }
});

test("there is room: far fewer things than before, and scenery is never solid", () => {
  const w = new World(5);
  let res = 0, places = 0, solidScenery = 0;
  for (let j = 10; j < 30; j++) for (let i = 10; i < 30; i++) {
    for (const t of w.thingsOf(i, j)) MAPPED.has(t.kind) && !VEINS.has(t.kind) && t.kind !== "crystal" ? places++ : res++;
    for (const s of w.chunk(i, j).scenery) if (s.solid) solidScenery++;
  }
  // 20 × 20 chunks is 5120 wu square: the M0 layout had about 200 resources and 50 places here, M1 about 40 resources.
  // Since 2026-12-15 there are fewer veins and crystals again: room to build factories.
  assert.ok(res < 40 && places < 25, `${res} resources and ${places} places`);
  assert.ok(res > 6 && places > 3, `${res} resources and ${places} places: too empty`);
  assert.equal(solidScenery, 0);
  for (const s of w.solidsNear(5000, 5000)) assert.ok(s.r && s.kind, "only things are solid");
});

test("veins are seams: long, thick in the middle, found anywhere along them", () => {
  const w = new World(3);
  const veins = [];
  for (let j = -16; j < 16; j++) for (let i = -16; i < 16; i++) for (const t of w.thingsOf(i, j)) if (VEINS.has(t.kind)) veins.push(t);
  assert.ok(veins.length > 6, veins.length + " veins");
  for (const v of veins) {
    const L = v.lines[0];
    let len = 0;
    for (let i = 1; i < L.length; i++) len += Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]);
    assert.ok(len > 200 && len < 700, "length " + len);
    assert.ok(L[Math.floor(L.length / 2)][2] > L[0][2] && L[Math.floor(L.length / 2)][2] > L[L.length - 1][2], "tapers");
    assert.ok(v.reach >= Math.hypot(L[0][0] - v.x, L[0][1] - v.y), "reach covers the ends");
    // Standing at one end, far from the centre, still counts as next to it.
    const [ex, ey] = L[1];
    assert.ok(distTo(v, ex, ey) < 1, "next to the end");
    assert.ok(w.thingsNear(ex + 20, ey, 30).some((t) => t.id === v.id), "found from the end");
  }
  assert.deepEqual(veinShape(9, 4, 5, 100, 100), veinShape(9, 4, 5, 100, 100), "same shape from the same numbers");
});

test("places spread over the planet, more mob camps further out", () => {
  const w = new World(5), near = { camp: 0, all: 0 }, far = { camp: 0, all: 0 };
  for (const t of w.thingsNear(0, 0, 7000)) if (!["scrap", "iron", "copper", "crystal", "cell"].includes(t.kind)) { near.all++; if (t.kind === "camp") near.camp++; }
  for (const t of w.thingsNear(DEEP * 1.3, 0, 7000)) if (!["scrap", "iron", "copper", "crystal"].includes(t.kind)) { far.all++; if (t.kind === "camp") far.camp++; }
  assert.ok(near.all > 10 && far.all > 10, `${near.all} and ${far.all} places`);
  assert.ok(far.camp / far.all > near.camp / near.all, "camps are more common in the Deep Dark");
  for (const t of w.thingsNear(0, 0, 3000)) assert.ok(MAPPED.has(t.kind) || t.kind === "scrap");
  // Room to build: the Deep Dark is minutes away, not one.
  assert.ok(DEEP / 125 > 180, "the Deep Dark is more than 3 minutes of driving away");
});

test("dev scenarios: a fresh start, then more of the map seen, more found and more built the longer you played", () => {
  const seed = 4242, w = new World(seed);
  const [fresh, m20, h1] = SCENARIOS.slice(0, 3).map((s) => buildScenario(s.id, seed, w));
  assert.equal(fresh.seen.length + fresh.found.length, 0);
  assert.equal(fresh.built, undefined, "nothing built when you wake up");
  const types = (s) => s.built.map((b) => b.type).sort().join(",");
  assert.equal(types(m20), "dock,miner,solar");
  assert.equal(types(h1), "dock,miner,miner,solar,solar");
  assert.ok(m20.tools.drill && !m20.tools.battery && h1.tools.battery);
  assert.ok(m20.gone.length >= 10, "the wreckage was picked up");
  assert.ok(m20.seen.length > 500 && h1.seen.length > m20.seen.length);
  assert.ok(h1.found.length > m20.found.length);
  const kinds20 = new Set(m20.found.map((f) => f[1])), kinds1h = new Set(h1.found.map((f) => f[1]));
  for (const k of ["pod", "iron", "copper"]) assert.ok(kinds20.has(k), k + " after 20 minutes");
  assert.ok(kinds1h.has("vent"), "the vent after an hour");
  assert.ok(ringOf(Math.hypot(h1.x, h1.y)) === "open", "an hour in, out past the vein ring");
  assert.deepEqual(buildScenario("1h", seed), h1, "the same every time");
  for (const f of h1.found) assert.ok(MAPPED.has(f[1]));
});

test("dev scenario after 2 hours: a second base at the vent, portals, and a factory where drones keep everything moving", () => {
  for (const seed of [4242, 1, 123456]) {
    const w = new World(seed), s = buildScenario("2h", seed, w), n = (t) => s.built.filter((b) => b.type === t).length;
    assert.equal(n("dock"), 2, "two bases");
    assert.equal(n("portal"), 2, "a portal in each base");
    for (const t of ["thermal", "fab", "lab", "assembler"]) assert.equal(n(t), 1, t);
    assert.ok(n("hub") >= 2 && n("smelter") === 2 && n("press") === 2 && n("miner") >= 5);
    const net = powerNet(s.built);
    for (const b of s.built) if (net.sat.has(b)) assert.equal(net.sat.get(b), 1, b.type + " has full power");
    for (const b of s.built.filter((b) => BUILD[b.type].cat === "base")) assert.ok(baseAt(s.built, centreOf(b).x, centreOf(b).y), b.type + " in a base");
    const f = new Factory(s.factory);
    f.setup(s.built);
    for (const b of s.built) if (["smelter", "press", "assembler", "lab"].includes(b.type)) assert.ok(f.hubOf.has(b), b.type + " in a hub's reach");
    const made = { ...f.made };
    for (let t = 0; t < 600; t++) f.step(0.1, net);
    assert.ok(f.made.circuit > made.circuit && f.made.plate > made.plate, "a minute later it made more");
    assert.ok(f.delivered > s.factory.delivered + 100, "drones moved things");
    assert.ok(s.bat <= MAX_BAT);
  }
});

test("two styles, Dead first (the look of the start of the game), then Frost", () => {
  assert.deepEqual(STYLE_IDS, ["dead", "frost"]);
  for (const id of STYLE_IDS) assert.ok(STYLES[id]);
});

test("zone level rises slowly, then fast in the Deep Dark; darkness goes from 0 to 1", () => {
  assert.equal(zoneLevel(0), 1);
  let prev = 0;
  for (let d = 0; d < DEEP + 3000; d += 100) { const l = zoneLevel(d); assert.ok(l >= prev); prev = l; }
  assert.ok(zoneLevel(DEEP - 1) <= 10);
  assert.equal(ringOf(RING.crash - 1), "crash"); assert.equal(ringOf(RING.veins - 1), "veins"); assert.equal(ringOf(DEEP + 1), "deep");
  assert.ok(zoneLevel(DEEP + 2000) - zoneLevel(DEEP) > zoneLevel(DEEP - 1) - zoneLevel(DEEP - 2001), "faster past the edge");
  assert.equal(darkness(0), 0);
  assert.equal(darkness(DEEP + 1), 1);
  assert.ok(darkness(RING.veins) > 0.1 && darkness(RING.veins) < 0.3, "already darker out by the veins");
});

test("crawlers stay on their leash, also when the hero comes close", () => {
  const camp = { x: 500, y: 500, v: 0.7 };
  for (let t = 0; t < 60; t += 0.37) for (const [hx, hy] of [[0, 0], [520, 480], [700, 500]])
    for (const c of crawlers(camp, t, hx, hy)) assert.ok(Math.hypot(c.x - camp.x, c.y - camp.y) <= 95.01);
});

test("taking a thing removes it for good, also from chunks built later", () => {
  const w = new World(21), t = w.thingsNear(0, 0, RING.crash).find((t) => t.kind === "scrap");
  w.take(t);
  assert.ok(!w.thingsNear(0, 0, RING.crash).some((o) => o.id === t.id));
  const w2 = new World(21);
  w2.gone.add(t.id);
  assert.ok(!w2.thingsNear(0, 0, RING.crash).some((o) => o.id === t.id), "gone after a reload too");
});

test("building over scenery clears it", () => {
  const w = new World(8);
  let c = null;
  for (let j = 0; j < 30 && !c; j++) for (let i = 0; i < 30 && !c; i++) if (w.chunk(i, j).scenery.length > 4) c = w.chunk(i, j);
  const s = c.scenery.find((s) => s.x > c.x0 + 8 && s.y > c.y0 + 8 && s.x < c.x0 + 248 && s.y < c.y0 + 248) || c.scenery[0];
  const sq = [Math.floor(s.x / 64), Math.floor(s.y / 64)];
  w.buildOn([sq]);
  assert.ok(!w.chunk(c.cx, c.cy).scenery.some((o) => Math.floor(o.x / 64) === sq[0] && Math.floor(o.y / 64) === sq[1]));
});

test("chunks are forgotten on long walks, and rebuilt the same", () => {
  const w = new World(11);
  const first = [...w.chunk(0, 0).h];
  for (let i = 0; i < 200; i++) w.chunk(i, 50);
  assert.ok(w.chunks.size <= 160);
  assert.deepEqual([...w.chunk(0, 0).h], first);
  assert.equal(CHUNK % 2, 0);
});
