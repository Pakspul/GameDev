// Ironwing's regions, in Node: every region that can be flown has a ground maker (levels/ground.js) and a
// painter (render/regions/), every feature a maker makes is one its painter knows, the ground is the same
// for the same seed, and features stay on the field. The painters themselves draw on a canvas and are
// checked in the browser (e2e.mjs).
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { W } from "../../games/ironwing/src/config.js";
import { WORLDS, REGIONS, LEVELS, groundLevel } from "../../games/ironwing/src/levels/index.js";
import { GROUND } from "../../games/ironwing/src/levels/ground.js";
import { GROUNDS } from "../../games/ironwing/src/render/regions/index.js";
import { rng } from "../../games/ironwing/src/rng.js";

const ready = WORLDS.flatMap((w) => w.regions).filter((r) => r.ready);

test("the Sahara, Europe and the North Pole can be flown; every ready region has a maker and a painter", () => {
  assert.deepEqual(ready.map((r) => r.id), ["sahara", "europe", "mountains", "northpole"]);
  for (const r of ready) {
    assert.equal(typeof GROUND[r.id], "function", `${r.id}: a ground maker`);
    assert.ok(GROUNDS[r.id], `${r.id}: a painter`);
    assert.ok(Array.isArray(GROUNDS[r.id].FEATURES) && GROUNDS[r.id].FEATURES.length, `${r.id}: the features it draws`);
    assert.equal(typeof GROUNDS[r.id].prototype.paint, "function", `${r.id}: paint()`);
  }
  for (const id of Object.keys(GROUNDS)) assert.ok(REGIONS[id] && REGIONS[id].ready, `${id}: a painter for a region that is ready`);
});

test("every level's features are ones its region's painter draws", () => {
  for (const [id, L] of Object.entries(LEVELS)) {
    const known = GROUNDS[L.region].FEATURES;
    for (const f of L.map.features) assert.ok(known.includes(f.type), `${id}: ${f.type}`);
  }
});

for (const r of ready) {
  test(`${r.id}: the ground maker makes known, ordered features on the field, the same for the same seed`, () => {
    const known = GROUNDS[r.id].FEATURES;
    for (const seed of [1, 2, 77, 4242]) {
      const length = seed === 1 ? 40000 : 6000;
      const a = GROUND[r.id](rng(seed), length), b = GROUND[r.id](rng(seed), length);
      assert.deepEqual(a, b, "deterministic");
      let last = -Infinity;
      for (const f of a) {
        const what = `${r.id}/${seed}: ${f.type} @${f.from}`;
        assert.ok(known.includes(f.type), `${what}: known to the painter`);
        assert.ok(f.from >= last, `${what}: in order`);
        assert.ok(f.from < f.to && f.from >= 0 && f.to <= length, `${what}: inside the level`);
        if (f.type === "road" || f.type === "rail") assert.ok(f.x >= 0 && f.x <= W, `${what}: x`);
        else if (f.x != null) assert.ok(f.x >= 0 && f.x + f.w <= W, `${what}: on the field`);
        if (f.type === "coast") assert.ok((f.side === "left" || f.side === "right") && f.w > 0 && f.w < W / 2, `${what}: side and width`);
        last = f.from;
      }
    }
    const G = groundLevel(r.id);
    // Army bases come from base lines in a level's script (levels/bases.js), not from the ground maker.
    for (const t of known) if (t !== "armybase" && (t !== "flats" && t !== "mesa" || r.id === "sahara")) assert.ok(G.map.features.some((f) => f.type === t), `${r.id}: has a ${t}`);
  });
}

test("Europe: roads and the railway keep out of the sea and apart from each other", () => {
  const F = groundLevel("europe").map.features;
  const lines = F.filter((f) => f.type === "road" || f.type === "rail");
  for (const l of lines) {
    for (const c of F.filter((f) => f.type === "coast" && f.from < l.to && f.to > l.from)) {
      assert.ok(c.side === "left" ? l.x > c.w + 40 : l.x < W - c.w - 40, `${l.type} @${l.from} out of the sea`);
    }
    for (const o of lines) if (o !== l && o.from < l.to && o.to > l.from) assert.ok(Math.abs(o.x - l.x) >= 80, `${l.type} @${l.from} apart from ${o.type} @${o.from}`);
  }
  assert.ok(F.some((f) => f.type === "river" && f.x == null), "rivers across the map, for bridges");
});
