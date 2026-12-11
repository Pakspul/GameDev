// TBD's world in Node, no browser: the same seed makes the same planet, the pod lands on firm ground with the fixed
// places around it, zone levels rise slowly and then fast in the Deep Dark, crawlers stay on their leash.
//
//   npm run test:tbd
import test from "node:test";
import assert from "node:assert/strict";
import { World, T, CHUNK, N, DEEP, zoneLevel, darkness, crawlers, MAPPED } from "../../games/tbd/src/world.js";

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
  for (let j = -6; j < 6; j++) for (let i = -6; i < 6; i++) for (const v of w.chunk(i, j).cls) seen.add(v);
  for (const v of Object.values(T)) assert.ok(seen.has(v), "terrain class " + v);
});

test("the pod lands on firm ground with the fixed places around it, on every planet", () => {
  for (const seed of [1, 2, 3, 99, 12345]) {
    const w = new World(seed);
    for (let a = 0; a < 6.28; a += 0.5) for (const r of [0, 100, 200]) assert.notEqual(w.sample(Math.cos(a) * r, Math.sin(a) * r).cls, T.ICE, `ice near the pod on planet ${seed}`);
    const kinds = new Set(w.thingsNear(0, 0, 1300).map((t) => t.kind));
    for (const k of ["pod", "vent", "probe", "wreck", "ruin", "camp", "machine", "cave", "iron", "copper", "crystal", "scrap"]) assert.ok(kinds.has(k), `${k} near the pod on planet ${seed}`);
    assert.ok(w.solidsNear(0, 0).some((s) => s.kind === "pod"), "the pod is solid");
  }
});

test("places spread over the planet, more mob camps further out", () => {
  const w = new World(5), near = { camp: 0, all: 0 }, far = { camp: 0, all: 0 };
  for (const t of w.thingsNear(0, 0, 3000)) if (!["scrap", "iron", "copper", "crystal"].includes(t.kind)) { near.all++; if (t.kind === "camp") near.camp++; }
  for (const t of w.thingsNear(6000, 0, 3000)) if (!["scrap", "iron", "copper", "crystal"].includes(t.kind)) { far.all++; if (t.kind === "camp") far.camp++; }
  assert.ok(near.all > 10 && far.all > 10, `${near.all} and ${far.all} places`);
  assert.ok(far.camp / far.all > near.camp / near.all, "camps are more common in the Deep Dark");
  for (const t of w.thingsNear(0, 0, 3000)) assert.ok(MAPPED.has(t.kind) || t.kind === "scrap");
});

test("zone level rises slowly, then fast in the Deep Dark; darkness goes from 0 to 1", () => {
  assert.equal(zoneLevel(0), 1);
  let prev = 0;
  for (let d = 0; d < 9000; d += 100) { const l = zoneLevel(d); assert.ok(l >= prev); prev = l; }
  assert.ok(zoneLevel(DEEP - 1) <= 10);
  assert.ok(zoneLevel(DEEP + 2000) - zoneLevel(DEEP) > zoneLevel(DEEP - 1) - zoneLevel(DEEP - 2001), "faster past the edge");
  assert.equal(darkness(0), 0);
  assert.equal(darkness(DEEP + 1), 1);
});

test("crawlers stay on their leash, also when the hero comes close", () => {
  const camp = { x: 500, y: 500, v: 0.7 };
  for (let t = 0; t < 60; t += 0.37) for (const [hx, hy] of [[0, 0], [520, 480], [700, 500]])
    for (const c of crawlers(camp, t, hx, hy)) assert.ok(Math.hypot(c.x - camp.x, c.y - camp.y) <= 95.01);
});

test("chunks are forgotten on long walks, and rebuilt the same", () => {
  const w = new World(11);
  const first = [...w.chunk(0, 0).h];
  for (let i = 0; i < 200; i++) w.chunk(i, 50);
  assert.ok(w.chunks.size <= 160);
  assert.deepEqual([...w.chunk(0, 0).h], first);
  assert.equal(CHUNK % 2, 0);
});
