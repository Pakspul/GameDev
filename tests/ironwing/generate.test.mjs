// Ironwing's endless regions, in Node: generated levels are valid and the same every time, threat grows by a
// share a level and sets health, fire (up to the bullet cap), hit damage and pay, a ship's power is in the same
// units as threat (checked with the autopilot), a boss every fifth level, regions open by their gate bosses, and
// old saves keep working.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, W, ENEMIES, PATTERNS, BOSSES, START_SHIP, THREAT, MAX_LV, fireFor, dmgFor, payFor, FIRE_CAP_AT } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import * as L from "../../games/ironwing/src/levels/index.js";
import { BLOCKS, SAM_TYPES } from "../../games/ironwing/src/levels/blocks.js";
import { generateLevel, budgetFor, BOSS_TURN, BUDGET } from "../../games/ironwing/src/levels/generate.js";
import * as Shop from "../../games/ironwing/src/shop.js";
import { World } from "../../games/ironwing/src/engine.js";
import { autoplay } from "../../games/ironwing/src/bot.js";

/** The map features each region's ground can draw (render/regions/ after W2; the Sahara's before). */
const FEATURES = {
  sahara: ["road", "river", "canyon", "base", "flats", "mesa", "armybase"],
  europe: ["road", "river", "rail", "village", "wood", "coast", "base", "armybase"],
  northpole: ["lead", "crack", "ridge", "floes", "bergs", "track", "station", "base", "armybase"],
  mountains: ["road", "tunnel", "cable", "peak", "lake", "dam", "base", "armybase"],
};
const READY = L.ORDER.filter((r) => L.REGIONS[r].ready);
const DROPS = ["power", "shield", "hull"];
const plain = (lv) => { const s = Shop.cloneShip(START_SHIP); for (const k of ["front", "gen", "shield", "hull", "special"]) s[k].lv = lv; return s; };

function checkLevel(Lv) {
  const what = Lv.id;
  assert.ok(Lv.length >= 4000 && Lv.length <= 6000, `${what}: length`);
  assert.ok(!Lv.boss || BOSSES[Lv.boss], `${what}: boss`);
  for (const f of Lv.map.features) {
    if (FEATURES[Lv.region]) assert.ok(FEATURES[Lv.region].includes(f.type), `${what}: feature ${f.type}`);
    assert.ok(f.from < f.to && f.from >= 0 && f.to <= Lv.length, `${what}: feature ${f.type} inside`);
  }
  let last = -1;
  for (const ev of Lv.script) {
    const at = `${what} @${ev.at}`;
    assert.ok(ev.at >= last && ev.at >= 0 && ev.at < Lv.length, `${at}: in order, inside`);
    last = ev.at;
    if (ev.say) { assert.match(ev.say, /^tip\./, at); continue; } // a mission's tip
    if (ev.drop) assert.ok(DROPS.includes(ev.drop), at);
    if (ev.ground) { assert.ok(ENEMIES[ev.ground] && ENEMIES[ev.ground].ground, `${at}: ${ev.ground}`); assert.ok(ev.x >= 0 && ev.x <= W, `${at}: x`); }
    else { assert.ok(ENEMIES[ev.wave] && !ENEMIES[ev.wave].ground, `${at}: ${ev.wave}`); assert.ok(PATHS[ev.path], `${at}: path ${ev.path}`); }
  }
}

test("blocks only use enemies, paths and patterns that exist (SAM blocks once W5's enemies are in)", () => {
  for (const b of BLOCKS) {
    assert.ok(["air", "ground", "mini", "finale", "quiet"].includes(b.kind), b.id);
    assert.ok(b.cost >= 0 && b.len > 0 && b.min >= 0, b.id);
    for (const ev of b.events) {
      if (ev.base) { assert.equal(ev.base, "army", `${b.id}: a base line`); continue; } // bases.test.mjs checks those
      const type = ev.wave || ev.ground;
      assert.ok(ENEMIES[type] || SAM_TYPES.includes(type), `${b.id}: ${type}`);
      if (ev.wave) assert.ok(PATHS[ev.path], `${b.id}: ${ev.path}`);
      for (const f of [].concat(ev.fire || [])) assert.ok(PATTERNS[f], `${b.id}: ${f}`);
      assert.ok(!ev.drop, `${b.id}: drops are the generator's`);
    }
  }
});

test("generated levels are valid for every ready region, many levels deep, and the same every time", () => {
  for (const r of READY) {
    for (let n = L.firstGen(r); n < L.firstGen(r) + 60; n++) checkLevel(L.getLevel(L.idAt(r, n)));
    for (const n of [100, 250, 1000]) checkLevel(L.getLevel(L.idAt(r, n)));
    const a = generateLevel(L.REGIONS[r], 23, L.threatAt(r, 23)), b = generateLevel(L.REGIONS[r], 23, L.threatAt(r, 23));
    assert.deepEqual(a, b, `${r} 23: the same every time`);
  }
  assert.notDeepEqual(L.getLevel("sahara-7").script, L.getLevel("sahara-8").script, "levels differ");
  assert.equal(L.getLevel("mountains-3"), L.REGIONS.mountains.ready ? L.getLevel("mountains-3") : null, "no level without a ground");
  assert.equal(L.getLevel("sahara-3"), null, "the Sahara's 1–5 are the hand-made ones");
  assert.equal(L.getLevel("furnace"), L.LEVELS.furnace);
});

test("a boss every fifth level, the bosses in turn; the others end with a finale", () => {
  for (let n = 6; n <= 40; n++) {
    const Lv = L.getLevel("sahara-" + n);
    if (n % THREAT.bossEvery === 0) assert.equal(Lv.boss, BOSS_TURN[(n / THREAT.bossEvery - 1) % BOSS_TURN.length], `sahara-${n}`);
    else {
      assert.equal(Lv.boss, null, `sahara-${n}`);
      assert.ok(Lv.script.some((e) => e.at >= Lv.length - 240), `sahara-${n}: a fight at the end`);
    }
  }
});

test("threat grows by a share a level; a region starts a bit above the gate boss before it", () => {
  for (const r of L.ORDER) for (let n = L.firstGen(r); n < 40; n++) {
    const k = L.threatAt(r, n + 1) / L.threatAt(r, n);
    assert.ok(Math.abs(k - THREAT.growth) < 1e-9, `${r} ${n}: ×${k}`);
  }
  assert.equal(L.threatAt("sahara", 5), L.LEVELS.furnace.hp, "hand-made levels keep their own");
  assert.ok(L.threatAt("sahara", 6) > L.threatAt("sahara", 5));
  for (const r of L.ORDER.slice(1)) {
    const p = L.prevRegion(r), gate = L.threatAt(p, L.gateOf(p));
    assert.ok(L.regionStart(r) > gate && L.regionStart(r) <= gate * 1.5, `${r} starts a bit above ${p}'s gate boss`);
  }
});

test("threat sets health, fire up to the bullet cap, hit damage past the cap, and pay that grows slower", () => {
  assert.equal(fireFor(1), 1);
  for (const t of [1, 2, 3, 5, 10, 100, 1e4]) {
    assert.ok(fireFor(t) <= THREAT.fireCap + 1e-9, `fire capped at ${t}`);
    assert.ok(dmgFor(t) >= 1);
    if (t <= FIRE_CAP_AT) assert.equal(dmgFor(t), 1, "no extra hit damage below the cap");
  }
  assert.ok(dmgFor(20) > dmgFor(10) && dmgFor(10) > dmgFor(5), "past the cap the hits grow");
  for (let t = 1.5; t < 1000; t *= 1.7) assert.ok(payFor(t * 1.7) / payFor(t) < 1.7, `pay grows slower than threat at ${t.toFixed(1)}`);
  const deep = L.getLevel("sahara-60");
  assert.equal(deep.hp, +L.threatAt("sahara", 60).toFixed(3));
  assert.equal(deep.fire, THREAT.fireCap);
});

test("the level's budget grows with threat, but slowly, and stays within a cap", () => {
  assert.ok(budgetFor(4) > budgetFor(2) && budgetFor(2) > budgetFor(1));
  assert.ok(budgetFor(1e6) <= BUDGET.max);
  const count = (n) => L.getLevel("sahara-" + n).script.length;
  assert.ok(count(60) >= count(6) - 4, "deep levels aren't emptier");
  assert.ok(count(200) < 80, "and never crowded past what the pools hold");
});

test("bullets stay capped however deep: a very deep level never floods the screen", () => {
  const Lv = L.getLevel("sahara-120");
  const w = new World({ level: Lv, ship: Shop.fullShipFor(START_SHIP, Lv.threat * 1.2), seed: 5, god: true });
  let most = 0;
  for (let i = 0; i < 60 * 90 && !w.over; i++) { w.step({ tx: null, ty: null, dx: 0, dy: 0, special: false }); w.events.length = 0; most = Math.max(most, w.bullets.n); }
  assert.ok(most <= 500, `at most ${most} bullets`);
  assert.ok(w.hitDmg > 5, "the hits hurt more instead");
});

test("power: the starting ship is 1, every upgrade adds some, levels past 10 keep growing, and prices keep pace", () => {
  assert.ok(Math.abs(Shop.shipPower(START_SHIP) - 1) < 1e-9);
  let prev = 1;
  for (let lv = 2; lv <= MAX_LV; lv++) { const p = Shop.shipPower(plain(lv)); assert.ok(p > prev, `level ${lv}: ${p}`); prev = p; }
  assert.ok(Shop.shipPower(Shop.fullShip(START_SHIP, 10)) > Shop.shipPower(plain(10)), "better parts, more power");
  assert.ok(Shop.shipPower({ ...plain(1), second: { id: "wings", lv: 1 } }) > 1, "a secondary gun adds");
  for (let lv = 10; lv < MAX_LV; lv++) assert.ok(Shop.upPrice("needle", lv + 1) / Shop.upPrice("needle", lv) > 1.22, `prices past 10 grow faster than power at ${lv}`);
  const s = Shop.fullShipFor(START_SHIP, 30);
  assert.ok(Shop.shipPower(s) >= 30 && Shop.shipPower(Shop.fullShip(START_SHIP, s.front.lv - 1)) < 30, "the selector's full ship for a threat");
});

test("calibration: the autopilot clears levels at threat = power, and fails most at three times its power", () => {
  // A generated level needs one star (half its enemies destroyed) to count as cleared.
  const ships = [plain(1), Shop.fullShip(START_SHIP, 6)];
  for (const ship of ships) {
    const P = Shop.shipPower(ship);
    let atP = 0, at3 = 0;
    for (let k = 0; k < 3; k++) {
      const n = 6 + k * 2;
      if (autoplay(new World({ level: generateLevel(L.REGIONS.sahara, n, P), ship, seed: 100 + k }), { limit: 400 }).status === "won") atP++;
      if (autoplay(new World({ level: generateLevel(L.REGIONS.sahara, n, P * 3), ship, seed: 100 + k }), { limit: 400 }).status === "won") at3++;
    }
    assert.ok(atP >= 2, `power ${P.toFixed(1)}: ${atP}/3 cleared at its own threat`);
    assert.ok(at3 <= 1, `power ${P.toFixed(1)}: ${at3}/3 cleared at three times its threat`);
  }
});

test("a generated level isn't cleared by just surviving: it takes one star", () => {
  const Lv = generateLevel(L.REGIONS.sahara, 7, 2);
  const w = new World({ level: { ...Lv, script: Lv.script.slice(0, 6) }, ship: Shop.cloneShip(START_SHIP), seed: 1, god: true });
  for (let i = 0; i < 60 * 300 && !w.over; i++) { w.step({ tx: null, ty: null, dx: 0, dy: 0, special: false }); w.events.length = 0; }
  // An idle ship with a needle gun straight up hits little of six spread-out waves.
  if (w.destroyed < CONFIG.stars[0]) { assert.equal(w.status, "lost"); assert.ok(w.short); }
  else assert.equal(w.status, "won");
});

test("regions open by their gate bosses; levels open one by one; checkpoints after every boss", () => {
  const done = {};
  assert.ok(L.regionOpen(done, "sahara") && !L.regionOpen(done, "europe"));
  assert.equal(L.nextIn(done, "sahara"), "dustline");
  assert.ok(!L.playable(done, "sahara-6"), "not before The Furnace");
  for (const id of ["dustline", "saltflats", "glasscanyon", "oldriver"]) done[id] = { stars: 1 };
  assert.ok(!L.regionOpen(done, "europe"));
  done.furnace = { stars: 2 };
  assert.equal(L.opens("furnace"), "europe");
  assert.ok(L.regionOpen(done, "europe"), "The Furnace opens Europe");
  assert.equal(L.nextIn(done, "sahara"), "sahara-6");
  assert.equal(L.nextIn(done, "europe"), "europe-1");
  assert.ok(L.playable(done, "sahara-6") && !L.playable(done, "sahara-7"));
  for (let n = 6; n <= 11; n++) done["sahara-" + n] = { stars: 1 };
  assert.equal(L.deepest(done, "sahara"), 11);
  assert.equal(L.nextIn(done, "sahara"), "sahara-12");
  assert.deepEqual(L.checkpoints(done, "sahara"), [1, 6, 11]);
  assert.ok(!L.regionOpen(done, "mountains"));
  done["europe-10"] = { stars: 1 };
  assert.equal(L.opens("europe-10"), "mountains");
  assert.ok(L.regionOpen(done, "mountains"), "Europe 10 opens the Mountains");
  assert.equal(L.after(done, "furnace"), "sahara-6");
  assert.equal(L.after(done, "sahara-9"), "sahara-10");
});

test("ids: hand-made and generated levels parse; junk doesn't", () => {
  assert.deepEqual(L.parseId("redmesa"), { region: "sahara", n: 4, hand: true });
  assert.deepEqual(L.parseId("europe-12"), { region: "europe", n: 12, hand: false });
  for (const bad of ["sahara-2", "nowhere-3", "europe-0", "europe-x", "", null, "__proto__"]) assert.equal(L.parseId(bad), null, String(bad));
});

test("saving: old saves keep their levels; generated ids are kept; junk is dropped", () => {
  const old = { dustline: { stars: 3, pct: 95, diff: "normal" }, furnace: { stars: 1, pct: 60, diff: "hard" } };
  assert.deepEqual(L.cleanDone(old), old);
  const mixed = { ...old, "sahara-9": { stars: 2, pct: 80 }, "europe-1": { stars: 9, pct: 400 }, "sahara-3": { stars: 1 }, nope: { stars: 1 }, "europe-2": 5 };
  const c = L.cleanDone(mixed);
  assert.deepEqual(Object.keys(c).sort(), ["dustline", "europe-1", "furnace", "sahara-9"]);
  assert.equal(c["europe-1"].stars, 3);
  assert.equal(c["europe-1"].pct, 100);
  assert.deepEqual(L.cleanDone(null), {});
});
