// Ironwing's North Pole (W9), in Node: its ground maker, the open water an icebreaker sails (levels/ice.js),
// hovercraft that stay on the field, the submarine that surfaces through the ice, the mission "Under the Ice"
// at level 5, the region's blocks and generated levels, its blueprint parts, and snow only over the North Pole.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { W, H, CONFIG, ENEMIES, BOSSES, PATTERNS, PARTS, START_SHIP, MAX_LV } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import * as L from "../../games/ironwing/src/levels/index.js";
import { GROUND } from "../../games/ironwing/src/levels/ground.js";
import { BLOCKS } from "../../games/ironwing/src/levels/blocks.js";
import { MISSIONS, missionAt } from "../../games/ironwing/src/levels/missions/index.js";
import { leadAt, leadX, leadHalf, waterX, LEAD_KEEP } from "../../games/ironwing/src/levels/ice.js";
import { GROUNDS, weatherOf } from "../../games/ironwing/src/render/regions/index.js";
import { World } from "../../games/ironwing/src/engine.js";
import { autoplay } from "../../games/ironwing/src/bot.js";
import * as Shop from "../../games/ironwing/src/shop.js";
import { rng } from "../../games/ironwing/src/rng.js";

const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
const KNOWN = GROUNDS.northpole.FEATURES;
const NP = ["hover", "icebreaker"];

test("the North Pole can be flown: a maker, a painter, snow over it and nowhere else", () => {
  assert.ok(L.REGIONS.northpole.ready);
  assert.equal(typeof GROUND.northpole, "function");
  assert.deepEqual([...KNOWN].sort(), ["armybase", "base", "bergs", "crack", "floes", "lead", "ridge", "station", "track"]);
  assert.equal(weatherOf("northpole"), "snow");
  for (const r of Object.keys(GROUNDS)) if (r !== "northpole") assert.equal(weatherOf(r), null, `${r}: no weather`);
  assert.equal(weatherOf("nowhere"), null);
});

test("the ice: leads keep water along most of the map, never off the field, and nothing big is built on them", () => {
  for (const seed of [1, 9, 123]) {
    const F = GROUND.northpole(rng(seed), 40000);
    let wet = 0;
    for (let m = 0; m < 40000; m += 50) if (leadAt(F, m)) wet++;
    assert.ok(wet / 800 > 0.5, `${seed}: an icebreaker can sail ${(wet / 8).toFixed(0)}% of the map`);
    for (const f of F.filter((g) => g.type === "lead")) {
      for (let m = f.from; m <= f.to; m += 20) {
        const x = leadX(seed, f, m), half = leadHalf(seed, f, m);
        assert.ok(x - half >= 0 && x + half <= W, `${seed}: lead @${m} on the field`);
      }
    }
    for (const f of F.filter((g) => ["station", "bergs", "floes", "base"].includes(g.type))) {
      for (const l of F.filter((g) => g.type === "lead" && g.from < f.to && g.to > f.from)) {
        assert.ok(f.x + f.w < l.x - 30 || f.x > l.x + l.w + 30, `${seed}: ${f.type} @${f.from} clear of the lead @${l.from}`);
      }
    }
  }
  assert.equal(waterX([{ type: "lead", from: 0, to: 1000, x: 100, w: 80 }], 1, 2000), null, "no water past a lead");
  assert.equal(waterX([{ type: "lead", from: 0, to: 1000, x: 100, w: 80 }], 1, LEAD_KEEP - 1), null, "not at its very end");
});

test("the submarine: a North Pole boss with one core, two missile hatches as its armour, and fire that exists", () => {
  const B = BOSSES.submarine;
  assert.deepEqual(B.regions, ["northpole"]);
  assert.ok(B.surface > 0 && B.surface < 1);
  assert.equal(B.parts.filter((p) => p.core).length, 1);
  const hatches = B.parts.filter((p) => p.launch);
  assert.equal(hatches.length, 2);
  for (const p of hatches) assert.ok(p.armor && p.launch >= 4, p.id);
  for (const p of B.parts) if (p.fire) assert.ok(PATTERNS[p.fire], p.id);
  for (const ph of B.phases) for (const f of ph.fire) assert.ok(PATTERNS[f]);
  assert.ok(ENEMIES.hover.ground && ENEMIES.hover.hover && ENEMIES.icebreaker.ground && ENEMIES.icebreaker.water);
});

test("Under the Ice: the mission at North Pole 5, with the submarine, valid, and every icebreaker on a lead", () => {
  const M = missionAt("northpole", 5);
  assert.ok(M && MISSIONS.includes(M));
  assert.equal(M.boss, "submarine");
  const Lv = L.getLevel("northpole-5");
  assert.equal(Lv.mission, "submarine");
  assert.equal(Lv.id, "northpole-5");
  assert.ok(Lv.hp === Lv.threat && Lv.threat > 10, "the region's threat sets it");
  assert.ok(Lv.length >= 4000 && Lv.length <= 6000);
  for (const f of Lv.map.features) {
    assert.ok(KNOWN.includes(f.type), f.type);
    assert.ok(f.from < f.to && f.from >= 0 && f.to <= Lv.length, `${f.type} inside`);
    if (f.x != null) assert.ok(f.x >= 0 && f.x + f.w <= W, `${f.type} on the field`);
  }
  let last = -1;
  for (const ev of Lv.script) {
    assert.ok(ev.at >= last && ev.at < Lv.length, `@${ev.at}: in order`);
    last = ev.at;
    if (ev.say) continue;
    const D = ENEMIES[ev.wave || ev.ground];
    assert.ok(D, `@${ev.at}: ${ev.wave || ev.ground}`);
    if (ev.wave) assert.ok(PATHS[ev.path], `@${ev.at}: ${ev.path}`);
    if (D.water) assert.ok(leadAt(Lv.map.features, ev.at + H + D.r + 6), `@${ev.at}: an icebreaker with a lead to sail`);
  }
  assert.ok(Lv.script.filter((e) => e.ground === "icebreaker").length >= 4);
});

test("icebreakers sail their leads, up the map, on the water; hovercraft turn back at the edges", () => {
  const w = new World({ level: L.getLevel("northpole-5"), ship: Shop.fullShip(START_SHIP), seed: 3, god: true });
  w.mounts.length = 0; // guns off, so they live long enough to watch
  let breakers = 0, hovers = 0;
  const seen = new Set();
  for (let i = 0; i < 60 * 150 && w.status !== "boss"; i++) {
    w.step(idle());
    w.events.length = 0;
    for (let k = 0; k < w.enemies.n; k++) {
      const e = w.enemies.items[k];
      if (!e.alive) continue;
      if (e.type === "icebreaker") {
        if (!seen.has(e.id)) { seen.add(e.id); breakers++; }
        const m = w.scroll + (H - e.y);
        assert.ok(Math.abs(m - e.lm) < 0.01, "where it's drawn is where it sails");
        assert.ok(m >= e.lead.from && m <= e.lead.to, "inside its lead");
        assert.ok(Math.abs(e.x - leadX(w.level.seed, e.lead, m)) < 0.01, "in the middle of the lead");
        assert.ok(leadHalf(w.level.seed, e.lead, m) > e.r * 0.5, "where the lead is wide enough");
      }
      if (e.type === "hover") {
        if (!seen.has(e.id)) { seen.add(e.id); hovers++; }
        assert.ok(e.x > -2 && e.x < W + 2, "a hovercraft stays on the field");
      }
    }
  }
  assert.ok(breakers >= 4 && hovers >= 8, `${breakers} icebreakers, ${hovers} hovercraft`);
  // An icebreaker drifts down the screen slower than the ice does.
  const e = { def: ENEMIES.icebreaker };
  assert.ok(e.def.sail > 0 && e.def.sail < CONFIG.scroll);
});

test("the submarine surfaces: under the ice it can't be hit; then it breaks through, leaving a hole, and its hatches warn before every missile", () => {
  const level = { id: "t", world: "earth", region: "northpole", length: 1200, hp: 1, seed: 1, boss: "submarine", map: { features: [] }, script: [] };
  const w = new World({ level, ship: Shop.fullShip(START_SHIP), seed: 2, god: true });
  w.mounts.length = 0;
  let surfaced = -1, launches = 0, under = 0;
  const locks = [];
  for (let i = 0; i < 60 * 60 && !w.over; i++) {
    w.step(idle());
    const B = w.boss;
    if (B && B.under) {
      under++;
      let n = 0; w.targets(() => n++);
      assert.equal(n, 0, "nothing to aim at under the ice");
      assert.equal(B.y, BOSSES.submarine.y, "it doesn't fly in: it comes up where it is");
    }
    for (const e of w.events) {
      if (e.type === "surface") surfaced = w.t;
      if (e.type === "lock") locks.push(w.t);
      if (e.type === "launch") { launches++; const t0 = locks.shift(); assert.ok(t0 != null && w.t - t0 >= 0.79, "a warning first"); }
    }
    w.events.length = 0;
    if (launches >= 4) break;
  }
  assert.ok(under > 30, "a while under the ice");
  assert.ok(surfaced > 0, "it broke through");
  assert.ok(w.decals.some((d) => d.kind === "icehole"), "a hole in the ice stays");
  assert.ok(launches >= 4, `${launches} missiles from its hatches`);
});

test("the autopilot with a ship matched to the threat clears Under the Ice, submarine and all", () => {
  const Lv = L.getLevel("northpole-5");
  let won = 0;
  for (const seed of [1, 2]) {
    const w = autoplay(new World({ level: Lv, ship: Shop.fullShipFor(START_SHIP, Lv.threat * 1.2), seed }), { limit: 400 });
    if (w.status === "won") won++;
  }
  assert.ok(won >= 1, `won ${won} of 2`);
});

test("North Pole blocks use only the North Pole's and the shared army's enemies, and generated levels carry them", () => {
  const own = BLOCKS.filter((b) => b.regions && b.regions.includes("northpole"));
  assert.ok(own.length >= 5);
  for (const b of own) for (const ev of b.events) if (!ev.base) assert.ok(ENEMIES[ev.wave || ev.ground], `${b.id}: ${ev.wave || ev.ground}`);
  for (const b of BLOCKS.filter((x) => !x.regions || !x.regions.includes("northpole"))) {
    for (const ev of b.events) assert.ok(!NP.includes(ev.ground), `${b.id}: North Pole enemies stay at the North Pole`);
  }
  let breakers = 0, own40 = 0;
  for (let n = 1; n <= 40; n++) {
    const Lv = L.getLevel("northpole-" + n);
    if (Lv.script.some((e) => NP.includes(e.ground))) own40++; // an army base can take the only open water, and its icebreakers with it
    for (const f of Lv.map.features) assert.ok(KNOWN.includes(f.type), `northpole-${n}: ${f.type}`);
    for (const e of Lv.mission ? [] : Lv.script.filter((x) => x.ground === "icebreaker")) {
      breakers++;
      const x = waterX(Lv.map.features, Lv.seed, e.at + H + ENEMIES.icebreaker.r + 6);
      assert.ok(x != null && Math.abs(x - e.x) <= 0.5, `northpole-${n} @${e.at}: on a lead`);
    }
  }
  assert.ok(own40 >= 36, `${own40} of 40 levels with North Pole enemies`);
  assert.ok(breakers >= 20, `${breakers} icebreakers in 40 levels`);
  for (let n = 1; n <= 10; n++) assert.ok(!L.getLevel("sahara-" + (n + 5)).script.some((e) => NP.includes(e.ground)), "none in the Sahara");
  assert.ok([10, 15, 20, 25, 30].map((n) => L.getLevel("northpole-" + n).boss).includes("submarine"), "the submarine comes back in the generated boss levels");
});

test("the North Pole's blueprint parts: a cold-proof generator and a quick shield, on the curve to level 50", () => {
  const { frostcore, rime, sun, reactor, bastion } = PARTS;
  assert.equal(frostcore.bp, "northpole"); assert.equal(rime.bp, "northpole");
  assert.equal(frostcore.slot, "gen"); assert.equal(rime.slot, "shield");
  for (const k of ["rate", "cap"]) assert.equal(frostcore[k].length, MAX_LV);
  for (const k of ["cap", "regen"]) assert.equal(rime[k].length, MAX_LV);
  assert.ok(frostcore.cap[0] > sun.cap[0] && frostcore.rate[0] > reactor.rate[0] && frostcore.rate[0] < sun.rate[0], "stores more than a sun core, makes less");
  assert.ok(rime.delay < bastion.delay && rime.regen[0] > bastion.regen[0] && rime.cap[0] < bastion.cap[0], "comes back quicker, holds less");
  for (let lv = 2; lv <= MAX_LV; lv++) assert.ok(frostcore.rate[lv - 1] >= frostcore.rate[lv - 2] && rime.cap[lv - 1] >= rime.cap[lv - 2], `level ${lv} is worth having`);
  const s = Shop.cloneShip(START_SHIP);
  s.gen = { id: "frostcore", lv: 5 }; s.shield = { id: "rime", lv: 5 };
  assert.ok(Shop.shipPower(s) > Shop.shipPower(Shop.cloneShip(START_SHIP)), "they add to a ship's power");
});
