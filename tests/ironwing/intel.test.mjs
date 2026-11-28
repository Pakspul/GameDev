// Ironwing's Intel (the unit manual), in Node: every page is a real enemy with its texts in both languages, the
// stats and where-found make sense, every unit has a Watch it fly level in its own region that brings it in
// early (trains on the railway, boats at sea, tanks out of their tunnels), the level is valid and the same every
// time, the engine records the enemy types met, and the rules are off while Ironwing is experimental.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { ENEMIES } from "../../games/ironwing/src/config.js";
import { REGIONS, getLevel } from "../../games/ironwing/src/levels/index.js";
import { demoLevel, demoFits, countOf, DEMO_LENGTH } from "../../games/ironwing/src/levels/generate.js";
import * as I from "../../games/ironwing/src/intel.js";
import { World } from "../../games/ironwing/src/engine.js";
import { fullShipFor } from "../../games/ironwing/src/shop.js";
import { START_SHIP } from "../../games/ironwing/src/config.js";

const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
/** The strings file, run with a stand-in for I18n, so its keys can be checked. */
function strings() {
  const D = { en: {}, nl: {} };
  const I18n = { add: (d) => { for (const l in d) Object.assign(D[l], d[l]); } };
  new Function("I18n", readFileSync(new URL("../../games/ironwing/strings.js", import.meta.url), "utf8"))(I18n);
  return D;
}

test("every Intel page is a known enemy, once, in a region with a chapter and a known group", () => {
  const ids = I.INTEL.map((u) => u.id);
  assert.equal(new Set(ids).size, ids.length, "no page twice");
  for (const u of I.INTEL) {
    assert.ok(ENEMIES[u.id], u.id);
    assert.ok(REGIONS[u.region], u.id + " region");
    assert.ok(I.GROUPS.includes(u.group), u.id + " group");
    for (const t of u.also || []) assert.ok(ENEMIES[t], u.id + " also " + t);
  }
  assert.deepEqual(I.CHAPTERS, ["sahara", "europe", "mountains", "northpole"]);
  // Every enemy type is on a page (its own, or as `also` of another), so nothing you meet is missing.
  const covered = new Set(I.INTEL.flatMap((u) => [u.id, ...(u.also || [])]));
  for (const t of Object.keys(ENEMIES)) assert.ok(covered.has(t), t + " has a page");
});

test("every page has its name, its text and its attack texts in English and Dutch", () => {
  const D = strings();
  for (const lang of ["en", "nl"]) {
    for (const u of I.INTEL) {
      for (const k of ["intel." + u.id, "intel." + u.id + ".what", ...I.statsOf(u.id).fire.map((f) => "intel.fire." + f)]) assert.ok(D[lang][k], `${lang}: ${k}`);
    }
    for (const g of I.GROUPS) assert.ok(D[lang]["intel.group." + g], `${lang}: group ${g}`);
  }
  const en = Object.keys(D.en).filter((k) => k.startsWith("intel")), nl = Object.keys(D.nl).filter((k) => k.startsWith("intel"));
  assert.deepEqual(nl.sort(), en.sort(), "the same Intel keys in both languages");
});

test("stats: armour and pay are 1–5 bars, the weakest and the strongest at the ends", () => {
  for (const u of I.INTEL) {
    const S = I.statsOf(u.id);
    for (const k of ["armour", "pay"]) assert.ok(S[k] >= 1 && S[k] <= 5, `${u.id} ${k} ${S[k]}`);
    assert.ok(S.fire.length >= 1, u.id + " fights somehow");
  }
  assert.equal(I.statsOf("drone").armour, 1);
  assert.equal(I.statsOf("warden").armour, 5);
  assert.deepEqual(I.statsOf("sam2").fire, ["missiles2"]);
  assert.deepEqual(I.statsOf("radar").fire, ["radar"]);
  assert.deepEqual(I.statsOf("armorwagon").fire, ["none"]);
});

test("where a unit is found: hand-made levels by id, missions by name, regions whose generated levels have it", () => {
  assert.deepEqual(I.foundIn("sam").levels, ["glasscanyon", "redmesa", "furnace"]);
  assert.ok(I.foundIn("hangar").levels.includes("furnace"), "a base in The Furnace");
  assert.ok(I.foundIn("loco").missions.includes("harbour"), "trains in the Harbour Raid");
  assert.deepEqual(I.foundIn("loco").regions, ["europe"]);
  assert.deepEqual(I.foundIn("icebreaker").regions, ["northpole"]);
  assert.ok(I.foundIn("dart").regions.length >= 4, "darts everywhere");
  for (const u of I.INTEL) {
    const f = I.foundIn(u.id);
    assert.ok(f.levels.length + f.missions.length + f.regions.length > 0, u.id + " is found somewhere");
    assert.ok(f.regions.includes(u.region) || f.levels.length, `${u.id}: its own region ${u.region} has it`);
  }
});

test("Watch it fly: every unit has a demo level in its own region that brings it in early, at least three times", () => {
  for (const u of I.INTEL) {
    assert.ok(demoFits(u.id, u.region), u.id + " fits " + u.region);
    const L = demoLevel(u.id, REGIONS[u.region], 1);
    assert.ok(L, u.id);
    assert.equal(L.length, DEMO_LENGTH);
    assert.equal(L.boss, null);
    const mine = L.script.filter((e) => countOf([e], u.id));
    assert.ok(mine.length >= 3, `${u.id}: ${mine.length} in the demo`);
    assert.ok(mine[0].at <= 700, `${u.id}: the first at ${mine[0].at}`);
    for (let i = 1; i < L.script.length; i++) assert.ok(L.script[i].at >= L.script[i - 1].at, u.id + " events in order");
  }
});

test("a demo level is the same every time, and a unit that can't be somewhere flies in its own region", () => {
  assert.deepEqual(demoLevel("tank", REGIONS.europe, 1.5), demoLevel("tank", REGIONS.europe, 1.5));
  assert.equal(demoLevel("loco", REGIONS.sahara, 1), null, "no railway in the desert");
  assert.equal(I.demoRegion("loco", "sahara"), "europe");
  assert.equal(I.demoRegion("tank", "mountains"), "mountains");
  assert.equal(I.demoRegion("hover", "europe"), "northpole");
});

test("a demo level flies: the unit comes into play, and the world records the types it met", () => {
  for (const [id, region] of [["loco", "europe"], ["gunboat", "europe"], ["tunneltank", "mountains"], ["icebreaker", "northpole"], ["heli", "sahara"], ["sam2", "sahara"]]) {
    const level = demoLevel(id, REGIONS[region], 1);
    const w = new World({ level, ship: fullShipFor(START_SHIP, 1.25), difficulty: "normal", assist: false, god: true, seed: 7 });
    for (let i = 0; i < 60 * 40 && !w.met.has(id); i++) { w.step(idle()); w.events.length = 0; }
    assert.ok(w.met.has(id), `${id} came into play in ${region}`);
  }
  // A campaign level records what it brings in.
  const w = new World({ level: getLevel("dustline"), ship: START_SHIP, difficulty: "normal", assist: false, god: true, seed: 3 });
  for (let i = 0; i < 60 * 20; i++) { w.step(idle()); w.events.length = 0; }
  assert.ok(w.met.has("dart"), "darts met in level 1");
});

test("the rules are off while experimental: every page and chapter open; a saved `seen` is cleaned", () => {
  assert.equal(I.INTEL_RULES, false);
  const save = { done: {}, seen: [] };
  for (const u of I.INTEL) assert.equal(I.pageState(save, u), "open");
  for (const r of I.CHAPTERS) assert.ok(I.chapterOpen({}, r));
  assert.deepEqual(I.cleanSeen(["dart", "dart", "nope", 3, "sam"]), ["dart", "sam"]);
  assert.deepEqual(I.cleanSeen(null), []);
  assert.ok(I.isSeen(["parked"], I.byId("jet")), "a parked plane counts for the jet's page");
});
