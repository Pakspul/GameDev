// Ironwing's rules, in Node (no browser): every level script is valid, the weapons stay on their damage
// curve and cost energy, the hangar's credits always add up, and the world behaves (energy, shield, power-ups,
// formations, armour, pools). The autopilot finishes the first level with the starting ship, so the start is
// never too hard.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, W, H, PARTS, ENEMIES, PATTERNS, BOSSES, SLOTS, START_SHIP, START_CREDITS, ref, partsFor } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import { LEVELS, CAMPAIGN, FIRST, WORLDS, REGIONS, openLevels, nextLevel, groundLevel } from "../../games/ironwing/src/levels/index.js";
import { GROUND_LENGTH } from "../../games/ironwing/src/levels/ground.js";
import { dps, focusDps, energyPerSecond } from "../../games/ironwing/src/weapons.js";
import * as Shop from "../../games/ironwing/src/shop.js";
import { World } from "../../games/ironwing/src/engine.js";
import { autoplay, botInput } from "../../games/ironwing/src/bot.js";

const GUNS = Object.keys(PARTS).filter((id) => PARTS[id].rate && PARTS[id].eff);
const FRONT = GUNS.filter((id) => PARTS[id].slot === "front");
const FEATURES = ["road", "river", "canyon", "base", "flats", "mesa", "armybase"];
const DROPS = ["power", "shield", "hull"];
const ship = (over = {}) => ({ ...Shop.cloneShip(START_SHIP), ...over });
const empty = (length = 100000) => ({ id: "test", world: "earth", region: "sahara", length, hp: 1, seed: 1, boss: null, map: { features: [] }, script: [] });
const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
function run(w, seconds, input = idle()) { for (let i = 0; i < seconds * 60 && !w.over; i++) { w.step(input); w.events.length = 0; } return w; }

// ---- Levels ---------------------------------------------------------------------------------------------------
test("every level script is valid: known enemies, paths, patterns, drops, events in order", () => {
  for (const [key, L] of Object.entries(LEVELS)) {
    assert.equal(L.id, key, `${key}: id`);
    assert.ok(L.length > 1000 && L.length < 8000, `${key}: length`);
    assert.ok(!L.boss || BOSSES[L.boss], `${key}: boss ${L.boss}`);
    for (const f of L.map.features) {
      assert.ok(FEATURES.includes(f.type), `${key}: feature ${f.type}`);
      assert.ok(f.from < f.to, `${key}: feature ${f.type} from < to`);
    }
    let last = -1;
    for (const ev of L.script) {
      const what = `${key} @${ev.at}`;
      assert.ok(ev.at >= last, `${what}: events in order`);
      assert.ok(ev.at >= 0 && ev.at < L.length, `${what}: inside the level`);
      last = ev.at;
      if (ev.say) { assert.match(ev.say, /^tip\./, what); continue; }
      if (ev.drop) assert.ok(DROPS.includes(ev.drop), `${what}: drop ${ev.drop}`);
      if (ev.fire) for (const f of [].concat(ev.fire)) assert.ok(PATTERNS[f], `${what}: pattern ${f}`);
      if (ev.ground) {
        assert.ok(ENEMIES[ev.ground] && ENEMIES[ev.ground].ground, `${what}: ground enemy ${ev.ground}`);
        assert.ok(ev.x >= 0 && ev.x <= W, `${what}: x on the field`);
      } else {
        assert.ok(ENEMIES[ev.wave] && !ENEMIES[ev.wave].ground, `${what}: air enemy ${ev.wave}`);
        assert.ok(PATHS[ev.path], `${what}: path ${ev.path}`);
        assert.ok(!ev.n || (ev.n >= 1 && ev.n <= 16), `${what}: formation size`);
      }
    }
  }
});

test("enemies, bosses and patterns only use things that exist", () => {
  for (const [k, E] of Object.entries(ENEMIES)) for (const f of [].concat(E.fire || [])) assert.ok(PATTERNS[f], `${k}: ${f}`);
  for (const [k, B] of Object.entries(BOSSES)) {
    assert.equal(B.parts.filter((p) => p.core).length, 1, `${k}: one core`);
    for (const p of B.parts) if (p.fire) assert.ok(PATTERNS[p.fire], `${k}.${p.id}: ${p.fire}`);
    for (const ph of B.phases) for (const f of ph.fire) assert.ok(PATTERNS[f], `${k} phase: ${f}`);
    assert.equal(B.phases[0].at, 1, `${k}: the first phase starts at full health`);
  }
});

test("the campaign: every level is on the map and can be reached; the route splits after level 3", () => {
  assert.deepEqual(new Set(CAMPAIGN.map((c) => c.id)), new Set(Object.keys(LEVELS)));
  for (const c of CAMPAIGN) for (const n of c.next) assert.ok(LEVELS[n], `${c.id} → ${n}`);
  assert.deepEqual([...openLevels({})], [FIRST]);
  const done = {};
  for (const id of ["dustline", "saltflats", "glasscanyon"]) { assert.equal(nextLevel(done), id); done[id] = { stars: 1 }; }
  assert.ok(openLevels(done).has("redmesa") && openLevels(done).has("oldriver"), "both routes open");
  assert.ok(!openLevels(done).has("furnace"));
  done.oldriver = { stars: 1 };
  assert.ok(openLevels(done).has("furnace"), "either route opens the last level");
});

// ---- Weapons --------------------------------------------------------------------------------------------------
test("worlds and regions: every level belongs to a ready region, and every campaign entry to one region", () => {
  assert.deepEqual(WORLDS.map((w) => w.id), ["earth", "space", "unknown"]);
  for (const [key, L] of Object.entries(LEVELS)) {
    const R = REGIONS[L.region];
    assert.ok(R, `${key}: region ${L.region}`);
    assert.equal(L.world, R.world, `${key}: world`);
    assert.ok(R.ready, `${key}: its region's ground can be drawn`);
  }
  const listed = WORLDS.flatMap((w) => w.regions.flatMap((r) => r.levels.map((c) => c.id)));
  assert.deepEqual(listed.sort(), CAMPAIGN.map((c) => c.id).sort());
});

test("just the ground: valid features from a region's seed, the same every time, and no enemies", () => {
  const G = groundLevel("sahara");
  assert.equal(G.id, "ground-sahara");
  assert.equal(G.length, GROUND_LENGTH);
  assert.equal(G.script.length, 0);
  assert.equal(G.boss, null);
  assert.deepEqual(groundLevel("sahara"), G, "the same ground every time");
  assert.ok(G.map.features.length > 30, "plenty to see");
  let last = -1;
  for (const f of G.map.features) {
    const what = `${f.type} @${f.from}`;
    assert.ok(FEATURES.includes(f.type), what);
    assert.ok(f.from >= last, `${what}: in order`);
    assert.ok(f.from < f.to && f.from >= 0 && f.to <= G.length, `${what}: inside the level`);
    if (f.type === "road") assert.ok(f.x >= 0 && f.x <= W, `${what}: x`);
    if (f.w != null) assert.ok(f.x >= 0 && f.x + f.w <= W, `${what}: on the field`);
    last = f.from;
  }
  for (const t of ["road", "flats", "mesa", "canyon", "base", "river"]) assert.ok(G.map.features.some((f) => f.type === t), `has a ${t}`);
  assert.equal(groundLevel("orbit"), null, "Low orbit's ground isn't built yet");
  assert.ok(!REGIONS.orbit.ready);
  const w = run(new World({ level: G, ship: ship(), seed: 3 }), 90);
  assert.equal(w.spawned, 0);
  assert.equal(w.status, "play");
});

test("test flights: the full ship fills every slot at level 10 (or more when asked); a ship that can't be hit isn't", () => {
  const full = Shop.fullShip(ship({ front: { id: "fan", lv: 3 } }));
  for (const k of SLOTS) assert.equal(full[k].lv, 10, k);
  for (const k of SLOTS) assert.equal(Shop.fullShip(full, 20)[k].lv, 20, k);
  assert.equal(full.front.id, "fan", "keeps your own gun");
  const w = new World({ level: empty(), ship: full, seed: 1, god: true });
  run(w, 4);
  const hull = w.ship.hull, shield = w.ship.shield;
  w.hurt(500);
  for (let i = 0; i < 200; i++) w.addBullet(w.ship.x, w.ship.y - 2, 0, 0, "big");
  run(w, 1);
  assert.equal(w.ship.hull, hull);
  assert.ok(w.ship.shield >= shield);
  assert.ok(w.ship.alive);
});

test("every gun sits on the damage curve for its kind, at every level (1 to 50)", () => {
  for (const id of GUNS) {
    const P = PARTS[id];
    for (let lv = 1; lv <= Shop.MAX_LV; lv++) {
      const k = focusDps(id, lv) / (ref(lv) * P.mult);
      assert.ok(k > 0.97 && k < 1.03, `${id} L${lv}: ${k.toFixed(3)} of its curve`);
    }
    if (P.slot === "front") assert.ok(P.mult >= 0.75 && P.mult <= 1.25, `${id}: front gun at ${P.mult} of the curve`);
  }
});

test("every upgrade is worth having, and no gun is free to fire", () => {
  for (const id of GUNS) {
    for (let lv = 1; lv < Shop.MAX_LV; lv++) {
      const g = focusDps(id, lv + 1) / focusDps(id, lv);
      assert.ok(g > 1.04 && g < 1.5, `${id} L${lv}→${lv + 1}: ×${g.toFixed(2)}`);
      assert.ok(dps(id, lv + 1) > dps(id, lv), `${id} L${lv}→${lv + 1}: more against groups too`);
    }
    // Against one target. Spread and chain guns get less here (the fan's outer streams miss, the arc gun
    // can't jump), and make it up against groups.
    for (let lv = 1; lv <= Shop.MAX_LV; lv++) {
      const perEnergy = focusDps(id, lv) / energyPerSecond(id, lv);
      assert.ok(perEnergy > 0.85 && perEnergy < 2.2, `${id} L${lv}: ${perEnergy.toFixed(2)} damage per energy`);
    }
  }
});

test("energy is the trade-off: the start ship fires freely, big guns need a bigger generator, the best one feeds them", () => {
  const eps = (s) => Shop.energyBudget(s);
  const start = eps(ship());
  assert.ok(start.make > start.use, "the starting generator feeds the starting gun");
  const greedy = eps(ship({ front: { id: "fan", lv: 5 }, second: { id: "wings", lv: 5 } }));
  assert.ok(greedy.use > greedy.make, "a cell can't feed a fan and wing guns at level 5");
  for (const lv of [10, 20, Shop.MAX_LV]) for (const f of FRONT) for (const r of partsFor("second")) {
    const b = eps(ship({ front: { id: f, lv }, second: { id: r, lv }, gen: { id: "sun", lv } }));
    assert.ok(b.make >= b.use, `a sun core at level ${lv} feeds ${f} + ${r} at level ${lv}`);
  }
});

test("prices go up with what a part does", () => {
  for (const slot of ["front", "second", "pod", "gen", "shield", "special"]) {
    const ids = Object.keys(PARTS).filter((id) => PARTS[id].slot === slot);
    for (const id of ids) assert.ok(PARTS[id].price >= 0 && PARTS[id].up > 0, id);
  }
  // Generators and shields: dearer means more.
  assert.ok(PARTS.reactor.rate[0] > PARTS.cell.rate[0] && PARTS.sun.rate[0] > PARTS.reactor.rate[0]);
  assert.ok(PARTS.lattice.cap[0] > PARTS.film.cap[0] && PARTS.bastion.cap[0] > PARTS.lattice.cap[0]);
});

// ---- The hangar -------------------------------------------------------------------------------------------------
test("buying, selling and upgrading keep the credits right; selling gives back everything", () => {
  const st = { credits: 2000, ship: ship() };
  const total = () => st.credits + Shop.shipValue(st.ship);
  const t0 = total();
  assert.ok(Shop.buy(st, "front", "fan"));
  assert.equal(st.credits, 2000 - PARTS.fan.price);
  assert.ok(Shop.upgrade(st, "front") && Shop.upgrade(st, "front"));
  assert.equal(st.ship.front.lv, 3);
  assert.equal(total(), t0);
  assert.ok(Shop.downgrade(st, "front"));
  assert.equal(total(), t0);
  assert.ok(Shop.sell(st, "front"));
  assert.deepEqual(st.ship.front, { id: "needle", lv: 1 }, "the front slot is never empty");
  assert.equal(st.credits, 2000, "every credit back");
  assert.ok(!Shop.sell(st, "front"), "nothing to sell for the free gun");
  assert.ok(Shop.buy(st, "podL", "guard"));
  assert.ok(Shop.sell(st, "podL"));
  assert.equal(st.ship.podL, null, "pods can be empty");
  // Not enough credits
  const poor = { credits: 10, ship: ship() };
  assert.ok(!Shop.buy(poor, "front", "arc"));
  assert.ok(!Shop.upgrade(poor, "front"));
  assert.equal(poor.credits, 10);
});

test("any order of shop actions keeps credits plus the ship's worth the same", () => {
  let seed = 7;
  const rnd = (n) => { seed = (seed * 1103515245 + 12345) >>> 0; return seed % n; };
  const st = { credits: 5000, ship: ship() };
  const t0 = st.credits + Shop.shipValue(st.ship);
  for (let i = 0; i < 2000; i++) {
    const slot = SLOTS[rnd(SLOTS.length)], op = rnd(4);
    if (op === 0) { const ids = partsFor(slot); Shop.buy(st, slot, ids[rnd(ids.length)]); }
    else if (op === 1) Shop.sell(st, slot);
    else if (op === 2) Shop.upgrade(st, slot);
    else Shop.downgrade(st, slot);
    assert.ok(st.credits >= 0, "never below zero");
    assert.equal(st.credits + Shop.shipValue(st.ship), t0, `after step ${i}`);
    for (const k of Object.keys(Shop.REQUIRED)) assert.ok(st.ship[k], `${k} is never empty`);
  }
});

test("an old save's rear gun becomes the secondary that fires ahead, at the same level and worth", () => {
  // The old guns' price and upgrade step, so a converted gun is worth what was spent on it.
  for (const [old, now, price, up] of [["tail", "wings", 250, 35], ["sweep", "rockets", 300, 40], ["flak", "flak", 500, 55]]) {
    const s = Shop.cleanShip({ ...START_SHIP, rear: { id: old, lv: 7 } });
    assert.deepEqual(s.second, { id: now, lv: 7 }, old);
    assert.ok(PARTS[now].price === price && PARTS[now].up === up, now + " costs what " + old + " cost");
    assert.ok(!("rear" in s), "no rear slot any more");
  }
  assert.equal(Shop.cleanShip({ ...START_SHIP, rear: null }).second, null);
});

test("a broken save becomes a valid ship", () => {
  assert.deepEqual(Shop.cleanShip(null), Shop.cloneShip(START_SHIP));
  const s = Shop.cleanShip({ front: { id: "fan", lv: 99 }, second: { id: "needle", lv: 2 }, gen: null, podL: { id: "nope" } });
  assert.deepEqual(s.front, { id: "fan", lv: Shop.MAX_LV });
  assert.equal(s.second, null, "a front gun can't sit in the secondary slot");
  assert.deepEqual(s.gen, { id: "cell", lv: 1 }, "the generator can't be empty");
  assert.ok(START_CREDITS > 0);
});

// ---- The world --------------------------------------------------------------------------------------------------
test("the same seed plays out the same way", () => {
  const go = () => {
    const w = new World({ level: LEVELS.dustline, ship: ship(), seed: 42 });
    const input = idle();
    for (let i = 0; i < 60 * 40; i++) { w.step(botInput(w, input)); w.events.length = 0; }
    return [w.credits, w.kills, w.spawned, w.ship.x.toFixed(3), w.ship.hull, w.bullets.n];
  };
  assert.deepEqual(go(), go());
});

test("the autopilot finishes the first level with the starting ship", () => {
  for (const seed of [1, 2, 3]) {
    const w = autoplay(new World({ level: LEVELS.dustline, ship: ship(), difficulty: "normal", seed }));
    assert.equal(w.status, "won", `seed ${seed}: ${w.status} after ${w.t.toFixed(0)} s`);
    assert.ok(w.t < 300, `seed ${seed}: took ${w.t.toFixed(0)} s`);
    assert.ok(w.credits > 300, `seed ${seed}: picked up ${w.credits}`);
  }
});

test("a big gun on a small generator fires slower", () => {
  const volleys = (gen) => {
    const w = new World({ level: empty(), ship: ship({ front: { id: "fan", lv: 8 }, gen }), seed: 1 });
    run(w, CONFIG.flyIn + 0.1);
    let n = 0;
    for (let i = 0; i < 600; i++) { w.step(idle()); if (w.firedFront) n++; w.events.length = 0; }
    return n;
  };
  const small = volleys({ id: "cell", lv: 1 }), big = volleys({ id: "sun", lv: 10 });
  assert.ok(big > small * 1.5, `sun core ${big} volleys, spark cell ${small}`);
  const P = PARTS.fan;
  assert.ok(Math.abs(big - P.rate[7] * 10) <= 2, `full rate with enough energy: ${big} ≈ ${P.rate[7] * 10}`);
});

test("the shield takes hits first, and recharges only from spare energy after a pause", () => {
  const w = new World({ level: empty(), ship: ship(), seed: 1 });
  run(w, CONFIG.flyIn + 0.1);
  const s = w.ship, hull = s.hull;
  w.hurt(4);
  assert.equal(s.hull, hull, "the shield took it");
  assert.equal(s.shield, s.shieldMax - 4);
  s.invuln = 0; w.hurt(20);
  assert.equal(s.shield, 0);
  assert.equal(s.hull, hull - (20 - (s.shieldMax - 4)), "the rest went to the hull");
  run(w, 0.5);
  assert.equal(s.shield, 0, "no recharge right after a hit");
  run(w, 6);
  assert.ok(s.shield > 0, "it comes back");
  s.energy = 0; s.shield = 1; s.wait = 0;
  w.stats.genRate = 0;
  run(w, 1);
  assert.equal(s.shield, 1, "no energy, no recharge");
});

test("power-ups raise the front gun for this level, up to level 10", () => {
  const w = new World({ level: empty(), ship: ship({ front: { id: "needle", lv: 8 } }), seed: 1 });
  for (let i = 0; i < 4; i++) w.collect({ kind: "power", value: 0 });
  assert.equal(w.frontLevel, 10);
  const before = w.credits;
  w.collect({ kind: "power", value: 0 });
  assert.equal(w.frontLevel, 10);
  assert.ok(w.credits > before, "a power-up at full power pays credits instead");
});

test("a formation shot down to the last one drops its reward", () => {
  const level = { ...empty(), script: [{ at: 0, wave: "drone", path: "hold", x: 180, n: 3, gap: 0.2, drop: "power", hp: 100 }] };
  const w = new World({ level, ship: ship(), seed: 1 });
  run(w, CONFIG.flyIn + 2);
  const live = [];
  for (let i = 0; i < w.enemies.n; i++) live.push(w.enemies.items[i]);
  assert.equal(live.length, 3);
  for (const e of live) w.damage(e, 9999);
  assert.ok(w.pickups.items.slice(0, w.pickups.n).some((p) => p.kind === "power"), "a power-up");
  assert.equal(w.kills, 3);
});

test("the boss's core can't be hurt while its armour is on, and the boss dies with its core", () => {
  const w = new World({ level: { ...empty(1), boss: "sentry" }, ship: ship(), seed: 1 });
  run(w, CONFIG.flyIn + CONFIG.bossDelay + 1);
  assert.equal(w.status, "boss");
  const B = w.boss, core = B.core;
  assert.equal(w.damage(core, 50), false, "armoured");
  assert.equal(core.hp, core.max);
  for (const p of B.parts) if (p.armor) w.damage(p, 9999);
  assert.equal(B.armorLeft, 0);
  assert.ok(w.damage(core, 9999));
  assert.equal(w.status, "won");
  assert.ok(B.parts.every((p) => !p.alive), "every part went down with it");
  assert.equal(w.bullets.n, 0, "its bullets are cleared");
});

test("pools never grow: a flood of bullets stays within the budget", () => {
  const w = new World({ level: empty(), ship: ship(), seed: 1 });
  for (let i = 0; i < 2000; i++) w.addBullet(i % W, 10, 0, 50, "orb");
  assert.equal(w.bullets.n, CONFIG.pools.bullets);
  assert.equal(w.bullets.items.length, CONFIG.pools.bullets);
  const t0 = performance.now();
  run(w, 2);
  const ms = (performance.now() - t0) / 120;
  assert.ok(ms < 4, `one step with ${CONFIG.pools.bullets} bullets took ${ms.toFixed(2)} ms`);
});

test("difficulty changes bullets, never enemy health", () => {
  const spawn = (difficulty) => {
    const level = { ...empty(), script: [{ at: 0, wave: "brute", path: "hold", x: 180 }] };
    const w = new World({ level, ship: ship(), difficulty, seed: 1 });
    run(w, CONFIG.flyIn + 1);
    return w;
  };
  const e = spawn("easy"), h = spawn("hard");
  assert.equal(e.enemies.items[0].max, h.enemies.items[0].max);
  assert.ok(h.bspeed > e.bspeed);
});
