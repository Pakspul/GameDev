// Ironwing's weapons in Intel (src/armoury.js), in Node: every gun, pod and special is in the chapter once, with
// its texts in both languages; the numbers per level are sound and follow weapons.js and shop.js; the range's ship
// carries only that weapon; the range's level is valid; and in the range every weapon really does something
// (damage that lands, or bullets blocked), more at level 10 than at level 1.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { PARTS, MAX_LV, ENEMIES } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import { dps } from "../../games/ironwing/src/weapons.js";
import { spent, upPrice } from "../../games/ironwing/src/shop.js";
import { groundLevel } from "../../games/ironwing/src/levels/index.js";
import { World, DT } from "../../games/ironwing/src/engine.js";
import * as A from "../../games/ironwing/src/armoury.js";

/** The strings file, run with a stand-in for I18n, so its keys can be checked. */
function strings() {
  const D = { en: {}, nl: {} };
  const I18n = { add: (d) => { for (const l in d) Object.assign(D[l], d[l]); } };
  new Function("I18n", readFileSync(new URL("../../games/ironwing/strings.js", import.meta.url), "utf8"))(I18n);
  return D;
}

test("every gun, pod and special is in the chapter once, in its group, in the order of PARTS", () => {
  const want = Object.keys(PARTS).filter((id) => A.ARM_GROUPS.includes(PARTS[id].slot));
  const ids = A.WEAPONS.map((w) => w.id);
  assert.equal(new Set(ids).size, ids.length);
  assert.deepEqual([...ids].sort(), [...want].sort());
  for (const w of A.WEAPONS) assert.equal(w.group, PARTS[w.id].slot);
  for (const g of A.ARM_GROUPS) assert.deepEqual(A.WEAPONS.filter((w) => w.group === g).map((w) => w.id), want.filter((id) => PARTS[id].slot === g));
  assert.ok(!ids.includes("cell") && !ids.includes("film") && !ids.includes("frame"), "no generators, shields or hull");
});

test("texts: names, groups, units and every stat row in English and Dutch, the same arms keys in both", () => {
  const D = strings();
  for (const lang of ["en", "nl"]) {
    const keys = new Set();
    for (const w of A.WEAPONS) {
      keys.add("part." + w.id).add("part." + w.id + ".what").add("arms.group." + w.group).add("arms.unit." + A.strengthUnit(w.id));
      for (const L of [1, 10, MAX_LV]) for (const r of A.statsAt(w.id, L)) keys.add("arms.stat." + r.k);
    }
    for (const k of ["arms", "arms.stat.times", "arms.stat.curve", "hangar.try", "intel.part", "intel.part.units"]) keys.add(k);
    for (const k of keys) assert.ok(D[lang][k], `${lang}: ${k}`);
  }
  const en = Object.keys(D.en).filter((k) => k.startsWith("arms")), nl = Object.keys(D.nl).filter((k) => k.startsWith("arms"));
  assert.deepEqual(nl.sort(), en.sort());
});

test("numbers per level: finite, the same rows at every level, strength never falls and grows from 1 to 10", () => {
  for (const { id } of A.WEAPONS) {
    const rows = A.statsAt(id, 1).map((r) => r.k);
    let prev = 0;
    for (let L = 1; L <= MAX_LV; L++) {
      const S = A.statsAt(id, L);
      assert.deepEqual(S.map((r) => r.k), rows, `${id} Lv ${L} rows`);
      for (const r of S) assert.ok(Number.isFinite(r.v) && r.v >= 0, `${id} Lv ${L} ${r.k} = ${r.v}`);
      const s = A.strength(id, L);
      assert.ok(s >= prev - 1e-9, `${id}: strength falls at Lv ${L}`);
      prev = s;
    }
    assert.ok(A.strength(id, 10) > A.strength(id, 1) * 1.5, id + " grows from 1 to 10");
    if (PARTS[id].rate) {
      assert.equal(A.statsAt(id, 7).find((r) => r.k === "dps").v, dps(id, 7));
      assert.ok(A.vsCurve(id, 30) > 0.2 && A.vsCurve(id, 30) < 2, id + " near the curve");
    }
  }
  assert.ok(A.strength("needle", 11) / A.strength("needle", 10) > 1.2, "past 10, a curve step a level");
  assert.equal(A.strength("guard", 20), A.strength("guard", 10), "a guard pod holds past 10");
});

test("costs follow the shop, and the upgrade table shows 1–10 then every fifth level", () => {
  for (const { id } of A.WEAPONS) for (const L of [1, 9, 10, 25, MAX_LV]) {
    const C = A.costAt(id, L);
    assert.equal(C.price, PARTS[id].price);
    assert.equal(C.total, spent(id, L));
    assert.equal(C.next, L < MAX_LV ? upPrice(id, L) : 0);
  }
  assert.deepEqual(A.TABLE_LEVELS.slice(0, 11), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15]);
  assert.equal(A.TABLE_LEVELS.at(-1), MAX_LV);
});

test("the range's ship carries only that weapon (both pods for a pod), at the level asked", () => {
  for (const { id } of A.WEAPONS) {
    const s = A.rangeShip(id, 12), P = PARTS[id];
    const held = ["front", "rear", "podL", "podR", "special"].filter((k) => s[k]);
    assert.deepEqual(held, P.slot === "pod" ? ["podL", "podR"] : [P.slot], id);
    for (const k of held) assert.deepEqual(s[k], { id, lv: 12 });
    assert.ok(s.gen && s.shield && s.hull, id + " still flies");
  }
  assert.equal(A.rangeShip("needle", 999).front.lv, MAX_LV);
  const own = { ...A.rangeShip("fan", 1), gen: { id: "sun", lv: 7 } };
  assert.deepEqual(A.rangeShip("lance", 3, own).gen, { id: "sun", lv: 7 }, "your own generator");
});

test("the range's level: known enemies and paths, in order, no boss, no pay; no fire unless asked", () => {
  const ground = groundLevel("sahara");
  for (const fire of [false, true]) {
    const L = A.rangeLevel(ground, { fire, armour: 2 });
    assert.equal(L.boss, null); assert.ok(L.pay < 0.001, "no pay"); assert.equal(L.hp, 2); assert.ok(L.range);
    assert.ok(L.script.length > 100, "rounds all the way");
    let at = 0;
    for (const e of L.script) {
      assert.ok(e.at >= at && e.at < L.length, "in order, on the map"); at = e.at;
      assert.ok(ENEMIES[e.wave || e.ground], JSON.stringify(e));
      if (e.wave) assert.ok(PATHS[e.path], e.path);
      assert.equal(e.fire === null, !fire);
    }
  }
  assert.ok(A.rangeFire("guard", false), "a guard pod's targets always fire");
  assert.equal(A.armourFor("fixed", 30), 1);
  assert.ok(A.armourFor("level", 10) > 5);
});

/** Fly the range (as render/range.js does, without drawing) for `secs`: damage landed, kills, bullets blocked. */
function fly(id, lv, armour = 1, secs = 60) {
  const w = new World({ level: A.rangeLevelFor(groundLevel("sahara"), id, { armour }), ship: A.rangeShip(id, lv), god: true, seed: 7 });
  A.asRange(w);
  w.status = "play"; w.ship.y = 560;
  let dealt = 0, blocks = 0, special = 1;
  const hurt = w.damage;
  w.damage = (t, d) => { const b = t.alive ? Math.max(0, t.hp) : 0, r = hurt.call(w, t, d); dealt += b - (t.alive ? Math.max(0, t.hp) : 0); return r; };
  const aim = { x: w.ship.x, y: w.ship.y };
  for (let k = 0; k < secs / DT; k++) {
    const want = A.rangeAim(w, id);
    const k = DT * A.rangeEase(id); aim.x += (want.x - aim.x) * k; aim.y += (want.y - aim.y) * k;
    let sp = false;
    if (w.stats.special && (special -= DT) <= 0) { special = 4; w.ship.charge = 1; sp = true; }
    w.step({ tx: aim.x, ty: aim.y, dx: 0, dy: 0, special: sp });
    for (const e of w.events) if (e.type === "block") blocks++;
    w.events.length = 0;
  }
  assert.ok(w.ship.alive && !w.over, id + " still flying");
  return { dealt, kills: w.kills, blocks };
}

test("in the range every weapon does something, and more at level 10 than at level 1", () => {
  for (const { id } of A.WEAPONS) {
    const a = fly(id, 1);
    if (PARTS[id].guard) { const b = fly(id, 10); assert.ok(a.blocks > 0 && b.blocks >= a.blocks, `${id} blocks ${a.blocks} → ${b.blocks}`); continue; }
    assert.ok(a.dealt > 0, `${id} Lv 1: ${JSON.stringify(a)}`);
    if (PARTS[id].slot !== "rear") assert.ok(a.kills > 0, `${id} Lv 1 shoots something down: ${JSON.stringify(a)}`);
    // Against tough targets (×8 hit points), so neither level kills everything it touches with one hit. A special
    // hits everything on the screen, so it runs out of targets sooner.
    const t1 = fly(id, 1, 8), t10 = fly(id, 10, 8), k = PARTS[id].slot === "special" ? 1.2 : 1.5;
    assert.ok(t10.kills >= t1.kills && t10.dealt > t1.dealt * k, `${id}: Lv 1 ${JSON.stringify(t1)} → Lv 10 ${JSON.stringify(t10)}`);
  }
});
