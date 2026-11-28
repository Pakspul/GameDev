// The Mountains (W8), in Node: the ground maker's roads, tunnels, cables and summits; the enemies that sit on
// them (tunnel tanks at a tunnel's lower mouth, gondolas on a cable, radar posts on a summit) in generated levels
// and in the dam mission; how they move and act in the world; the dam, a boss on the ground; the mission at
// Mountains 10; the Mountains' blocks and blueprint parts.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { W, H, ENEMIES, BOSSES, PATTERNS, PARTS, START_SHIP, CONFIG } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import * as L from "../../games/ironwing/src/levels/index.js";
import { GROUND, roadXAt, cableM, tunnelMouths } from "../../games/ironwing/src/levels/ground.js";
import { BLOCKS } from "../../games/ironwing/src/levels/blocks.js";
import { anchored } from "../../games/ironwing/src/levels/generate.js";
import { MISSIONS, missionAt } from "../../games/ironwing/src/levels/missions/index.js";
import { GROUNDS } from "../../games/ironwing/src/render/regions/index.js";
import { rng } from "../../games/ironwing/src/rng.js";
import { cloneShip, fullShipFor, shipPower, MAX_LV } from "../../games/ironwing/src/shop.js";
import { World } from "../../games/ironwing/src/engine.js";
import { autoplay } from "../../games/ironwing/src/bot.js";

const MTN = ["tunneltank", "gondola", "radarpost"];
const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
const flat = (script = [], extra = {}) => ({ id: "test", world: "earth", region: "mountains", length: 100000, hp: 1, seed: 1, boss: null, map: { features: [] }, script, ...extra });
function steps(w, n, input = idle()) { for (let i = 0; i < n && !w.over; i++) { w.step(input); w.events.length = 0; } return w; }
const alive = (w, type) => w.enemies.items.slice(0, w.enemies.n).filter((e) => e.alive && e.type === type);
/** Where a ground event's enemy appears on the map: map position m = at + H − y. */
const mapM = (ev) => ev.at + H - ev.y;
const levels = () => { const out = []; for (let n = 1; n <= 30; n++) out.push(L.getLevel("mountains-" + n)); return out; };

// ---- The ground ------------------------------------------------------------------------------------------------
test("the Mountains' ground: roads through their points, tunnels on a road, lakes and dams off the roads", () => {
  for (const seed of [1, 5, 99]) {
    const F = GROUND.mountains(rng(seed), 40000);
    assert.deepEqual(F, GROUND.mountains(rng(seed), 40000), "the same for the same seed");
    for (const f of F) assert.ok(GROUNDS.mountains.FEATURES.includes(f.type), f.type);
    const roads = F.filter((f) => f.type === "road");
    for (const r of roads) {
      for (let i = 1; i < r.pts.length; i++) assert.ok(r.pts[i][0] >= r.pts[i - 1][0], "points in order");
      for (const [, x] of r.pts) assert.ok(x >= 0 && x <= W, "on the field");
    }
    const tunnels = F.filter((f) => f.type === "tunnel");
    assert.ok(tunnels.length > 0, "tunnels");
    for (const t of tunnels) {
      const road = roads.find((r) => r.from <= t.from && r.to >= t.to);
      assert.ok(road, `tunnel @${t.from} lies on a road`);
      assert.ok(Math.abs(roadXAt(road.pts, t.from) - t.x0) <= 1, "the lower mouth is on the road");
      assert.ok(Math.abs(roadXAt(road.pts, t.to) - t.x1) <= 1, "the upper mouth too");
    }
    assert.deepEqual(tunnelMouths(F), tunnels.map((t) => ({ m: t.from, x: t.x0 })));
    for (const p of F.filter((f) => f.type === "peak")) assert.ok(p.cx >= 0 && p.cx <= W && p.r > 0 && p.cm > p.from && p.cm < p.to);
    for (const c of F.filter((f) => f.type === "cable")) assert.ok(Math.abs(c.slope) < 0.3 && c.from < cableM(c, 0) && cableM(c, 0) < c.to);
    for (const f of F.filter((f) => f.type === "lake" || f.type === "dam" || f.type === "base")) {
      for (const r of roads) for (let m = Math.max(f.from, r.from); m <= Math.min(f.to, r.to); m += 15) {
        const x = roadXAt(r.pts, m);
        if (x != null) assert.ok(x < f.x - 10 || x > f.x + f.w + 10, `${f.type} @${f.from} keeps off the road`);
      }
    }
  }
});

// ---- Enemies on their features -------------------------------------------------------------------------------
/** Every Mountains enemy in a level sits on its feature: tanks at a tunnel's lower mouth, gondolas on a cable,
 *  radar posts on a summit. */
function onFeatures(Lv) {
  const F = Lv.map.features;
  for (const ev of Lv.script) {
    if (!MTN.includes(ev.ground)) continue;
    const what = `${Lv.id} @${ev.at} ${ev.ground}`;
    assert.ok(ev.y != null, `${what}: placed on its feature`);
    if (ev.ground === "tunneltank") {
      const m = mapM(ev) + 8; // a tank starts 8 units inside the mouth
      assert.ok(F.some((t) => t.type === "tunnel" && Math.abs(t.from - m) <= 1 && Math.abs(t.x0 - ev.x) <= 1), `${what}: at a tunnel mouth`);
    } else if (ev.ground === "gondola") {
      assert.ok(F.some((c) => c.type === "cable" && Math.abs(cableM(c, ev.x) - mapM(ev)) <= 1.5 && Math.abs(c.slope - ev.slope) < 1e-9), `${what}: on a cable`);
    } else {
      assert.ok(F.some((p) => p.type === "peak" && Math.abs(p.cm - mapM(ev)) <= 1 && Math.abs(p.cx - ev.x) <= 1), `${what}: on a summit`);
    }
  }
}

test("generated Mountains levels have the Mountains' enemies, each on its piece of map, mirrored or not", () => {
  const count = Object.fromEntries(MTN.map((t) => [t, 0]));
  let withAny = 0;
  for (const Lv of levels()) {
    onFeatures(Lv);
    for (const f of Lv.map.features) assert.ok(GROUNDS.mountains.FEATURES.includes(f.type), `${Lv.id}: ${f.type}`);
    let any = false;
    for (const ev of Lv.script) if (MTN.includes(ev.ground)) { count[ev.ground]++; any = true; }
    if (any) withAny++;
  }
  for (const t of MTN) assert.ok(count[t] >= 10, `${t}: ${count[t]} in 30 levels`);
  assert.ok(withAny >= 27, `${withAny} of 30 levels have Mountains enemies`);
  // Other regions don't get them.
  for (let n = 6; n <= 30; n++) for (const ev of L.getLevel("sahara-" + n).script) assert.ok(!MTN.includes(ev.ground), `sahara-${n}`);
});

test("the Mountains' blocks: only in the Mountains, with known enemies, paths and features", () => {
  const mine = BLOCKS.filter((b) => b.regions && b.regions.includes("mountains") && !b.events.some((e) => e.base)); // army bases fit every Earth region
  assert.ok(mine.length >= 4);
  for (const b of mine) {
    assert.deepEqual(b.regions, ["mountains"], b.id);
    for (const ev of b.events) {
      assert.ok(ENEMIES[ev.ground || ev.wave], `${b.id}: ${ev.ground || ev.wave}`);
      if (ev.wave) assert.ok(PATHS[ev.path], `${b.id}: ${ev.path}`);
      if (ev.ground) assert.ok(ev.x >= 0 && ev.x <= W, `${b.id}: x`);
    }
    for (const f of b.features || []) assert.ok(GROUNDS.mountains.FEATURES.includes(f.type) && f.from < f.to, `${b.id}: ${f.type}`);
  }
});

test("an enemy whose piece of map is gone (a base cleared it) is left out; the rest stay", () => {
  const Lv = L.getLevel("mountains-10");
  const F = Lv.map.features, tunnel = F.find((f) => f.type === "tunnel");
  const without = F.filter((f) => f !== tunnel);
  const kept = anchored(Lv.script, without);
  const tanks = (sc) => sc.filter((e) => e.ground === "tunneltank" && Math.abs(e.at + H - e.y + 8 - tunnel.from) <= 1).length;
  assert.ok(tanks(Lv.script) > 0 && tanks(kept) === 0, "its tanks go");
  assert.equal(kept.length, Lv.script.length - tanks(Lv.script), "nothing else does");
  assert.deepEqual(anchored(Lv.script, F), Lv.script, "with the whole map, nothing goes");
});

// ---- In the world ------------------------------------------------------------------------------------------------
test("a tunnel tank drives out towards you, faster than the ground; a gondola keeps to its cable", () => {
  const w = new World({ level: flat([
    { at: 0, ground: "tunneltank", x: 100, y: 120 },
    { at: 0, ground: "gondola", x: 2, dir: 1, slope: 0.12, y: 200 },
  ]), ship: cloneShip(START_SHIP), seed: 2 });
  steps(w, 1);
  const tank = alive(w, "tunneltank")[0], g = alive(w, "gondola")[0];
  assert.ok(tank && g);
  assert.ok(w.smoke.n > 0, "dust as it drives out");
  const m0 = w.scroll + (H - g.y), gx0 = g.x, ty = tank.y, s0 = w.scroll;
  steps(w, 120); // 2 s
  assert.ok(tank.y - ty > (w.scroll - s0) + 40, "faster than the ground");
  assert.equal(tank.x, 100, "straight down its road");
  assert.ok(g.x - gx0 > 50, "the gondola rides across");
  const m1 = w.scroll + (H - g.y);
  assert.ok(Math.abs((m1 - m0) - 0.12 * (g.x - gx0)) < 0.5, "along the cable's slope");
});

test("a radar post calls drones down on where you are, at most three times; shot down, it stops", () => {
  const ship = cloneShip(START_SHIP);
  const w = new World({ level: flat([{ at: 0, ground: "radarpost", x: 300, y: 200 }]), ship, seed: 4 });
  steps(w, 60 * 4);
  w.ship.x = 80;
  const radar = alive(w, "radarpost")[0];
  w.scroll = w.scroll; // keep it on the screen: the ground still moves, so check before it leaves
  let calls = 0;
  for (let i = 0; i < 60 * 9 && radar.alive; i++) {
    w.step(idle());
    for (const e of w.events) if (e.type === "radarcall") { calls++; assert.ok(Math.abs(e.tx - w.ship.x) < 40, "on the ship's x"); }
    w.events.length = 0;
    radar.y = 200; // hold it in view
  }
  assert.ok(calls >= 2 && calls <= ENEMIES.radarpost.call.max, `${calls} calls`);
  assert.ok(alive(w, "drone").length + w.forms.reduce((a, f) => a + f.n, 0) > 0, "drones came");
  const w2 = new World({ level: flat([{ at: 0, ground: "radarpost", x: 300, y: 200 }]), ship, seed: 4 });
  steps(w2, 30);
  w2.damage(alive(w2, "radarpost")[0], 1e6);
  let more = 0;
  for (let i = 0; i < 60 * 8; i++) { w2.step(idle()); for (const e of w2.events) if (e.type === "radarcall") more++; w2.events.length = 0; }
  assert.equal(more, 0, "a dead radar calls no one");
});

// ---- The dam ---------------------------------------------------------------------------------------------------
test("the dam: a boss of the Mountains, on the ground; it comes into view with the ground and only then fires", () => {
  const D = BOSSES.dam;
  assert.deepEqual(D.regions, ["mountains"]);
  assert.ok(D.ground);
  assert.equal(D.parts.filter((p) => p.core).length, 1);
  for (const p of D.parts) if (p.fire) assert.ok(PATTERNS[p.fire], p.fire);
  for (const ph of D.phases) for (const f of ph.fire) assert.ok(PATTERNS[f], f);
  const w = new World({ level: flat([], { length: 400, boss: "dam" }), ship: cloneShip(START_SHIP), seed: 6 });
  let s0 = null, fired = false;
  for (let i = 0; i < 60 * 30 && !(w.boss && w.boss.landed); i++) {
    w.step(idle()); w.events.length = 0;
    if (w.boss && s0 == null) s0 = { scroll: w.scroll, y: w.boss.y };
    if (w.boss && !w.boss.landed && w.bullets.n) fired = true;
  }
  assert.ok(w.boss && w.boss.landed && w.boss.y === D.y, "in place");
  assert.ok(Math.abs((w.scroll - s0.scroll) - (w.boss.y - s0.y)) < 2, "moved with the ground");
  assert.ok(!fired, "no fire on the way in");
  const s1 = w.scroll;
  steps(w, 120);
  assert.equal(w.scroll, s1, "the ground stops once it's in place");
  assert.ok(w.bullets.n > 0, "and then it fires");
  // generated boss levels of the Mountains take turns with the dam
  const bosses = [5, 15, 20, 25, 30, 35, 40].map((n) => L.getLevel("mountains-" + n).boss);
  assert.ok(bosses.includes("dam"), bosses.join());
});

test("the dam mission: Mountains 10, the gate to the North Pole, with the dam as its boss", () => {
  assert.ok(MISSIONS.some((m) => m.name === "dam"));
  assert.equal(missionAt("mountains", 10).name, "dam");
  assert.equal(L.gateOf("mountains"), 10);
  const Lv = L.getLevel("mountains-10");
  assert.equal(Lv.mission, "dam");
  assert.equal(Lv.boss, "dam");
  assert.equal(Lv.id, "mountains-10");
  assert.ok(Math.abs(Lv.hp - L.threatAt("mountains", 10)) < 0.01, "threat sets its hit points");
  let last = -1;
  for (const ev of Lv.script) {
    assert.ok(ev.at >= last && ev.at < Lv.length, `@${ev.at}: in order`);
    last = ev.at;
    if (ev.say) continue;
    const type = ev.ground || ev.wave;
    assert.ok(ENEMIES[type], type);
    if (ev.wave) assert.ok(PATHS[ev.path], ev.path);
  }
  for (const f of Lv.map.features) assert.ok(GROUNDS.mountains.FEATURES.includes(f.type) && f.from < f.to && f.to <= Lv.length, f.type);
  onFeatures(Lv);
  assert.equal(L.opens("mountains-10"), "northpole");
});

test("the autopilot wins the dam mission with a ship a little stronger than its threat", () => {
  const t = L.threatAt("mountains", 10), ship = fullShipFor(cloneShip(START_SHIP), t * 1.25);
  assert.ok(shipPower(ship) >= t * 1.25);
  let won = 0;
  for (const seed of [1, 2, 3]) if (autoplay(new World({ level: L.getLevel("mountains-10"), ship, seed })).status === "won") won++;
  assert.ok(won >= 2, `won ${won} of 3`);
});

// ---- Blueprints ----------------------------------------------------------------------------------------------
test("the Mountains' blueprints: a generator and a shield beyond the best you can buy", () => {
  const bp = Object.keys(PARTS).filter((id) => PARTS[id].bp === "mountains");
  assert.deepEqual(bp.sort(), ["glacier", "torrent"]);
  const T = PARTS.torrent, G = PARTS.glacier;
  assert.equal(T.slot, "gen"); assert.equal(G.slot, "shield");
  assert.equal(T.rate.length, MAX_LV); assert.equal(G.cap.length, MAX_LV);
  for (let i = 0; i < MAX_LV; i++) {
    assert.ok(T.rate[i] > PARTS.sun.rate[i] && T.cap[i] > PARTS.sun.cap[i], `torrent beats the sun core at ${i + 1}`);
    assert.ok(G.cap[i] > PARTS.bastion.cap[i] && G.regen[i] > PARTS.bastion.regen[i], `glacier beats the bastion at ${i + 1}`);
  }
  assert.ok(T.price > PARTS.sun.price && G.price > PARTS.bastion.price);
});
