// Ironwing's SAM sites (W5), in Node: a site warns before it fires, its missiles turn slowly enough that a
// sharp sidestep shakes them off, can be shot down for a credit, pop when their fuel runs out, smoke within
// a fixed pool, and ground enemies leave wrecks and craters that stay for the rest of the level.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, W, H, ENEMIES, START_SHIP } from "../../games/ironwing/src/config.js";
import { LEVELS } from "../../games/ironwing/src/levels/index.js";
import { cloneShip } from "../../games/ironwing/src/shop.js";
import { World } from "../../games/ironwing/src/engine.js";
import { botInput } from "../../games/ironwing/src/bot.js";

const empty = () => ({ id: "test", world: "earth", region: "sahara", length: 100000, hp: 1, seed: 1, boss: null, map: { features: [] }, script: [] });
const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
/** A world past its fly-in, the ship parked at (180, 560), guns off (no energy) so nothing gets shot. */
function world(opts = {}) {
  const w = new World({ level: empty(), ship: cloneShip(START_SHIP), seed: 7, ...opts });
  for (let i = 0; i < 3 * 60; i++) { w.step(idle()); w.events.length = 0; }
  w.mounts.length = 0; w.shots.clear();
  w.ship.x = 180; w.ship.y = 560;
  return w;
}
function steps(w, n, input = idle(), onEvent = null) {
  for (let i = 0; i < n && !w.over; i++) {
    w.step(input);
    if (onEvent) for (const e of w.events) onEvent(e, w.t);
    w.events.length = 0;
  }
}
const missiles = (w) => w.enemies.items.slice(0, w.enemies.n).filter((e) => e.alive && e.type === "missile");

test("SAM sites, the missile and the levels that use them are defined", () => {
  for (const k of ["sam", "sam2", "samtruck"]) {
    assert.ok(ENEMIES[k].ground && ENEMIES[k].launcher, k);
    assert.ok(ENEMIES[k].launcher.warn >= 0.7, `${k}: warns long enough`);
  }
  assert.equal(ENEMIES.sam2.launcher.n, 2);
  assert.ok(ENEMIES.missile.missile && ENEMIES.missile.hp >= 1 && ENEMIES.missile.hp <= 3);
  const has = (id) => LEVELS[id].script.some((e) => ENEMIES[e.ground] && ENEMIES[e.ground].launcher);
  for (const id of ["glasscanyon", "redmesa", "furnace"]) assert.ok(has(id), `${id} has SAM sites`);
  assert.ok(!has("dustline"), "not in the first level");
  const gc = LEVELS.glasscanyon.script;
  assert.ok(gc.findIndex((e) => e.say === "tip.sam") < gc.findIndex((e) => e.ground === "sam"), "the tip comes before the first site");
});

test("a SAM site warns (aims, blinks) for at least 0.75 s before every launch", () => {
  const w = world();
  const e = w.spawnEnemy("sam", 120, 120, {}, null);
  let lock = -1, launches = [], warnedFor = [];
  steps(w, 9 * 60, idle(), (ev, t) => {
    if (ev.type === "lock") lock = t;
    if (ev.type === "launch") { launches.push(t); warnedFor.push(t - lock); }
  });
  assert.ok(launches.length >= 2, `launched ${launches.length} times`);
  for (const d of warnedFor) assert.ok(d >= 0.75, `warned ${d.toFixed(2)} s`);
  assert.ok(Math.abs(e.gun - Math.atan2(w.ship.y - e.y, w.ship.x - e.x)) < 1e-6, "the rack points at the ship");
});

test("a double site fires two missiles; missiles don't count towards the stars", () => {
  const w = world();
  w.spawnEnemy("sam2", 180, 120, {}, null);
  const spawned = w.spawned;
  let n = 0, flying = 0;
  steps(w, 4 * 60, idle(), (ev) => { if (ev.type === "launch" && !n) { n = ev.n; flying = missiles(w).length; } });
  assert.equal(n, 2);
  assert.equal(flying, 2, "two missiles in the air");
  assert.equal(w.spawned, spawned, "missiles aren't targets for the stars");
});

test("a missile turns slowly: a ship that sidesteps when it gets close is never hit, one that sits still is", () => {
  const run = (dodge) => {
    const w = world();
    const m = w.launch(180, 120, Math.PI / 2);
    let hurt = 0, side = -1;
    const input = { tx: 180, ty: 560, dx: 0, dy: 0, special: false };
    for (let i = 0; i < 6 * 60 && m.alive && m.type === "missile"; i++) {
      const d = Math.hypot(m.x - w.ship.x, m.y - w.ship.y), closing = (m.x - w.ship.x) * m.vx + (m.y - w.ship.y) * m.vy < 0;
      if (dodge && d < 80 && closing && Math.abs(input.tx - w.ship.x) < 1) { input.tx = Math.max(30, Math.min(W - 30, w.ship.x + side * 110)); side = -side; }
      w.step(input);
      for (const ev of w.events) if (ev.type === "hurt") hurt++;
      w.events.length = 0;
    }
    return hurt;
  };
  assert.equal(run(true), 0, "dodged");
  assert.equal(run(false), 1, "hit once, then it's gone");
});

test("a missile can be shot down for a small credit; a missile out of fuel pops with no credit", () => {
  const w = world();
  const m = w.launch(180, 200, Math.PI / 2);
  w.damage(m, 50);
  assert.ok(!m.alive);
  const credits = w.pickups.items.slice(0, w.pickups.n).filter((p) => p.kind === "credit");
  assert.ok(credits.length >= 1, "a credit");
  assert.equal(w.kills, 0, "not counted as a kill for the stars");

  const w2 = world();
  const m2 = w2.launch(180, 100, -Math.PI / 2);
  let popped = false;
  steps(w2, 60 * (CONFIG.missile.fuel + 0.5), idle(), (ev) => { if (ev.type === "pop") popped = true; });
  assert.ok(popped || !m2.alive, "gone");
  const w3 = world();
  const m3 = w3.launch(180, 300, Math.PI);
  m3.fuel = 0.2;
  let pop = false;
  steps(w3, 30, idle(), (ev) => { if (ev.type === "pop") pop = true; });
  assert.ok(pop && !m3.alive, "out of fuel: it pops");
  assert.equal(w3.pickups.n, 0, "no credit");
});

test("a missile that hits the ship pops; a ship that can't be hit loses nothing", () => {
  const w = world({ god: true });
  const hull = w.ship.hull, shield = w.ship.shield;
  const m = w.launch(180, 470, Math.PI / 2);
  let pop = false;
  steps(w, 60, idle(), (ev) => { if (ev.type === "pop") pop = true; });
  assert.ok(pop && !m.alive);
  assert.equal(w.ship.hull, hull);
  assert.ok(w.ship.shield >= shield);
});

test("missiles fly faster and turn quicker on hard than on easy", () => {
  const speed = (difficulty) => { const w = world({ difficulty }); const m = w.launch(180, 100, Math.PI / 2); steps(w, 30); return Math.hypot(m.vx, m.vy); };
  assert.ok(speed("hard") > speed("normal") && speed("normal") > speed("easy"));
});

test("smoke and dust stay within their pool, and fade", () => {
  const w = world({ god: true });
  const cap = w.smoke.items.length;
  assert.equal(cap, CONFIG.pools.smoke);
  for (let i = 0; i < 60; i++) w.launch(20 + (i % 12) * 28, 60 + Math.floor(i / 12) * 30, Math.PI / 2);
  for (let i = 0; i < 4; i++) w.spawnEnemy("sam2", 40 + i * 90, 60, {}, null);
  let most = 0;
  for (let i = 0; i < 3 * 60; i++) { w.step(idle()); w.events.length = 0; most = Math.max(most, w.smoke.n); }
  assert.ok(most > 50, "plenty of smoke");
  assert.ok(most <= cap, "never more than the pool");
  assert.equal(w.smoke.items.length, cap, "the pool never grows");
  w.enemies.clear();
  steps(w, 3 * 60);
  assert.equal(w.smoke.n, 0, "all faded");
});

test("a destroyed ground enemy leaves a decal at its map position, for the rest of the level", () => {
  const w = world();
  const t = w.spawnEnemy("turret", 90, 200, {}, null), k = w.spawnEnemy("tank", 250, 260, {}, null), s = w.spawnEnemy("sam", 180, 150, {}, null);
  const at = (e) => ({ x: e.x, m: w.scroll + (H - e.y) });
  const want = [at(t), at(k), at(s)];
  w.damage(t, 999); w.damage(k, 999); w.damage(s, 999);
  assert.equal(w.decals.length, 3);
  w.decals.forEach((d, i) => { assert.ok(Math.abs(d.x - want[i].x) < 1e-9 && Math.abs(d.m - want[i].m) < 1e-9, `decal ${i} where it died`); });
  assert.deepEqual(w.decals.map((d) => d.kind), ["turret", "tank", "sam"]);
  const before = JSON.stringify(w.decals);
  steps(w, 10 * 60);
  assert.equal(JSON.stringify(w.decals), before, "they stay");
  // Air enemies leave nothing on the ground.
  const m = w.launch(180, 100, Math.PI / 2);
  w.damage(m, 50);
  assert.equal(w.decals.length, 3);
});

test("the autopilot steers clear of missiles: it gets through Glass Canyon's first SAM site with a full ship", () => {
  const ship = { front: { id: "needle", lv: 6 }, second: null, podL: null, podR: null, gen: { id: "reactor", lv: 6 }, shield: { id: "lattice", lv: 6 }, hull: { id: "frame", lv: 6 }, special: { id: "pulse", lv: 4 } };
  const lvl = { ...LEVELS.glasscanyon, script: LEVELS.glasscanyon.script.filter((e) => e.ground === "sam" || e.say), length: 2000, boss: null };
  const w = new World({ level: lvl, ship, seed: 3 });
  let launches = 0, hits = 0;
  const input = idle();
  for (let i = 0; i < 70 * 60 && !w.over; i++) {
    w.step(botInput(w, input));
    for (const ev of w.events) { if (ev.type === "launch") launches++; if (ev.type === "hurt") hits++; }
    w.events.length = 0;
  }
  assert.ok(launches >= 1, `${launches} launches`);
  assert.ok(hits <= launches / 2, `hit ${hits} times by ${launches} missiles`);
});
