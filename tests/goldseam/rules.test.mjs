// Goldseam's rules without a browser: every pot breaks into whole shards that can all be put back, what counts as a
// slip, gold for lost shards, turned and borrowed ones, stars, saving, the gold's geometry, and frozen fingerprints
// (saved pots and stars point at them).
//
//   node --test tests/goldseam/rules.test.mjs     (npm run test:goldseam)
import { test } from "node:test";
import assert from "node:assert/strict";
import { Game, GOLD, FOOT, LIP } from "../../games/goldseam/src/core.js";
import { FORMS, Vessel } from "../../games/goldseam/src/vessel.js";
import { fracture } from "../../games/goldseam/src/fracture.js";
import { levelPot, dailyPot, band, PARCELS, STORIES } from "../../games/goldseam/src/pots.js";
import { shardGeometry, footGeometry, ghostGeometry, seamGeometry, outline } from "../../games/goldseam/src/mesh.js";
import { hash32 } from "../../games/goldseam/src/rng.js";

const drop = (g, item, at = item) => g.drop(item, ...g.F.cells[at].c);
/** Play a pot to the end the way the hint would. */
function mend(g) {
  for (let k = 0; !g.done; k++) {
    assert.ok(k <= g.count, "stuck");
    const n = g.next();
    assert.ok(n, `nothing to set with ${g.left} to go`);
    if (n.item < GOLD) while (g.turn[n.item]) g.rotate(n.item);
    assert.equal(drop(g, n.item, n.at).what, "set");
  }
  return g;
}
const day = (i) => new Date(Date.UTC(2027, 0, 1 + i)).toISOString().slice(0, 10);

test("every shape breaks into shards that each know their own middle, with a foot to start from", () => {
  for (const f of Object.keys(FORMS)) for (const n of [4, 9, 17, 20]) {
    const V = new Vessel(f), F = fracture(V, n, hash32(f, n));
    assert.equal(F.cells.length, n);
    F.cells.forEach((c, i) => { assert.equal(F.cellAt(...c.c), i, `${f}/${n}: middle of ${i}`); assert.ok(c.size > 0.08, `${f}/${n}: a crumb`); });
    assert.ok(F.edges.some((e) => e.b === FOOT));
    assert.ok(F.edges.every((e) => e.a !== e.b && e.b !== LIP && e.pts.length > 1));
  }
});

test("levels 1 to 150 and 120 daily pots can be mended without a slip, for three stars", () => {
  const specs = [...Array.from({ length: 150 }, (_, i) => levelPot(i + 1)), ...Array.from({ length: 120 }, (_, i) => dailyPot(day(i)))];
  for (const s of specs) {
    const g = new Game(s);
    assert.equal(g.kind.filter((k) => k === "lost").length, s.lost, s.key + ": lost");
    assert.equal(g.kind.filter((k) => k === "borrowed").length, s.borrowed, s.key + ": borrowed");
    mend(g);
    assert.equal(g.stars(), 3, s.key);
    assert.equal(g.tray.length, 0);
  }
});

test("the first 36 pots are the stories, each once, in parcels of six", () => {
  assert.equal(PARCELS.length, 6);
  assert.ok(PARCELS.every((p) => p.pots.length === 6));
  assert.equal(new Set(STORIES.map((s) => s.id)).size, 36);
  STORIES.forEach((s, i) => { const l = levelPot(i + 1); assert.equal(l.id, s.id); assert.ok(!l.later); });
  assert.ok(levelPot(37).later);
  assert.ok(band(1).guide && !band(4).guide && !band(12).turned && band(13).turned);
});

test("every pot has a name and a story in English and Dutch", async () => {
  let T = null;
  globalThis.I18n = { add: (t) => { T = t; }, apply() {} };
  await import("../../games/goldseam/strings.js");
  assert.deepEqual(Object.keys(T.en).sort(), Object.keys(T.nl).sort());
  for (const l of ["en", "nl"]) {
    for (const s of STORIES) for (const k of ["pot.", "story."]) assert.ok(T[l][k + s.id], `${l} ${k}${s.id}`);
    for (const p of PARCELS) assert.ok(T[l]["parcel." + p.id]);
    for (let i = 0; i < 10; i++) assert.ok(T[l]["later." + i]);
  }
});

test("a shard needs something to hold on to", () => {
  const g = new Game(levelPot(8)), F = g.F;
  const high = g.kind.findIndex((k, i) => k === "own" && !F.cells[i].nb.some((x) => x.j === FOOT));
  assert.ok(high >= 0);
  assert.equal(drop(g, high).what, "loose");
  assert.equal(g.slips, 0, "trying too early costs nothing");
  for (let k = 0; !g.holds(high); k++) { const n = g.next(); assert.ok(k < 20 && n); drop(g, n.item, n.at); }
  const r = drop(g, high);
  assert.equal(r.what, "set");
  assert.ok(r.seams.length >= 1, "its cracks close");
});

test("on somebody else's place is a slip; on one that's taken nothing happens", () => {
  const g = new Game(levelPot(6)), a = g.next().item;
  const far = g.tray.filter((i) => i !== a).sort((x, y) => Math.abs(g.F.cells[y].c[0] - g.F.cells[a].c[0]) - Math.abs(g.F.cells[x].c[0] - g.F.cells[a].c[0]))[0];
  assert.equal(drop(g, a, far).what, "slip");
  assert.equal(g.slips, 1);
  assert.equal(drop(g, a).what, "set");
  assert.equal(drop(g, far, a).what, "none");
  assert.equal(g.slips, 1);
});

test("a turned shard only goes in the right way round", () => {
  const g = new Game(levelPot(14)), i = g.tray.find((x) => x < GOLD && g.turn[x] && g.holds(x));
  assert.ok(i !== undefined);
  assert.equal(drop(g, i).what, "turned");
  assert.equal(g.slips, 1);
  while (g.turn[i]) assert.ok(g.rotate(i));
  assert.equal(drop(g, i).what, "set");
  assert.ok(!g.rotate(i), "it stays put once it's in");
  assert.ok(!new Game(levelPot(3)).rotate(0), "nothing turns before pot 13");
});

test("gold fills a lost shard's gap, once everything round it stands", () => {
  const g = new Game(levelPot(7)), gap = g.kind.indexOf("lost"), lump = g.tray.find((i) => i >= GOLD);
  assert.ok(gap >= 0 && lump >= GOLD);
  assert.ok(!g.tray.includes(gap), "the lost shard isn't on the cloth");
  assert.equal(drop(g, lump, gap).what, "wait");
  assert.equal(g.slips, 0);
  assert.equal(drop(g, lump, g.tray.find((i) => i < GOLD)).what, "kept");
  assert.equal(g.slips, 1);
  mend(g);
  assert.equal(g.log.at(-1), gap);
});

test("stars: slips and hints cost them, never more than two", () => {
  const g = new Game(levelPot(20));
  assert.equal(g.stars(), 3);
  g.hints = 1; assert.equal(g.stars(), 2);
  g.hints = 3; assert.equal(g.stars(), 1);
  g.hints = 0; g.slips = 1; assert.equal(g.stars(), 3, "one wrong try in a big pot is forgiven");
  g.slips = 3; assert.equal(g.stars(), 2);
  g.slips = 40; assert.equal(g.stars(), 1);
});

test("a pot comes back from a save exactly as it was, and a broken save is refused", () => {
  const g = new Game(levelPot(21));
  for (let k = 0; k < 7; k++) { const n = g.next(); while (n.item < GOLD && g.turn[n.item]) g.rotate(n.item); drop(g, n.item, n.at); }
  g.slips = 2; g.hints = 1; g.rotate(g.tray[0]);
  const h = new Game(levelPot(21)).load(JSON.parse(JSON.stringify(g.toJSON())));
  assert.deepEqual([h.placed, h.turn, h.tray, h.slips, h.hints, h.log], [g.placed, g.turn, g.tray, g.slips, g.hints, g.log]);
  assert.throws(() => new Game(levelPot(22)).load(g.toJSON()));
  assert.throws(() => new Game(levelPot(21)).load({ ...g.toJSON(), l: [1, 1] }));
  assert.throws(() => new Game(levelPot(21)).load({ ...g.toJSON(), l: [99] }));
});

test("the geometry is whole: no missing numbers, painted on the painted side, small enough for a phone", () => {
  for (const n of [1, 7, 10, 22, 33]) {
    const g = new Game(levelPot(n)), { V, F } = g;
    let tris = 0;
    for (const geo of [footGeometry(V, F), ghostGeometry(V), ...F.cells.map((_, i) => shardGeometry(V, F, i)), ...F.edges.map((_, k) => seamGeometry(V, F, k, false))]) {
      for (const a of Object.values(geo.attributes)) assert.ok(a.array.every(Number.isFinite), `pot ${n}`);
      assert.ok(geo.index.array.every((i) => i < geo.attributes.position.count));
      tris += geo.index.count / 3;
    }
    assert.ok(tris < 160000, `pot ${n}: ${tris} triangles`);
    assert.ok(outline(V, F, 0).attributes.position.count > 8);
    F.edges.forEach((_, k) => assert.equal(seamGeometry(V, F, k, false).index.count % 24, 0, "the gold flows a ring at a time"));
  }
});

test("the pots are frozen: a change here breaks saved pots and stars", () => {
  const print = (s) => { const g = new Game(s); return hash32(JSON.stringify([s, g.kind, g.turn, g.tray, g.F.cells.map((c) => c.c.map((x) => Math.round(x * 1000))), g.F.edges.length])).toString(36); };
  const got = [1, 2, 7, 12, 20, 36, 37, 90].map((n) => print(levelPot(n))).concat(["2027-01-01", "2027-06-15"].map((d) => print(dailyPot(d))));
  assert.deepEqual(got, ["13ck9so", "11fkxwy", "5hp15", "oc6wvb", "1ltb7pa", "18g5h2e", "1tc5hti", "c6yq0w", "ffrd5m", "t4r2s0"]);
});
