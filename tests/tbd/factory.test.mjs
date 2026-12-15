// TBD's factory in Node, no browser: machines run recipes at the speed their power allows, drone hubs make networks
// and move items between buildings (inputs first, surplus to storage), research takes units and opens more.
//
//   npm run test:tbd
import test from "node:test";
import assert from "node:assert/strict";
import { Factory, techUnits, techOpen, bonus, wants, storageRoom } from "../../games/tbd/src/factory.js";
import { powerNet } from "../../games/tbd/src/base.js";
import { RECIPES, RESEARCH, HUB, BUFFER, BUILD } from "../../games/tbd/src/config.js";

const run = (f, bs, secs, dt = 0.1) => { const p = powerNet(bs); const ev = []; for (let t = 0; t < secs; t += dt) ev.push(...f.step(dt, p)); return ev; };

test("a smelter turns ore into bars at full speed with power, slower when the grid is short", () => {
  const sm = { type: "smelter", i: 0, j: 0, inv: { iron: 10 } };
  const f = new Factory();
  f.setup([sm, { type: "solar", i: 2, j: 0 }]);
  run(f, f.buildings, RECIPES.ironbar.time * 3 + 0.35);
  assert.equal(sm.out.ironbar, 3, "three bars in three runs");
  // Two smelters on one panel: half the power, half the speed.
  const a = { type: "smelter", i: 0, j: 0, inv: { iron: 10 } }, b = { type: "smelter", i: 3, j: 0, inv: { iron: 10 } };
  const g = new Factory();
  g.setup([a, b, { type: "solar", i: 2, j: 2 }]);
  assert.equal(powerNet(g.buildings).sat.get(a), 0.5);
  run(g, g.buildings, RECIPES.ironbar.time * 3 + 0.05);
  assert.equal(a.out.ironbar, 1);
  assert.equal(g.made.ironbar, 2);
  // Without power nothing happens; the recipe can be changed.
  const c = { type: "smelter", i: 0, j: 0, inv: { copper: 5 }, recipe: "copperbar" };
  const h = new Factory(); h.setup([c]); run(h, h.buildings, 10);
  assert.ok(!c.out.copperbar, "made something without power");
});

test("the power grid: connected within reach, a pylon reaches further, separate groups are separate grids", () => {
  const s = { type: "thermal", i: 0, j: 0 }, m = { type: "smelter", i: 3, j: 0 }, far = { type: "smelter", i: 20, j: 0 };
  let p = powerNet([s, m, far]);
  assert.equal(p.sat.get(m), 1);
  assert.equal(p.sat.get(far), 0, "out of reach");
  assert.equal(p.grids.length, 2);
  p = powerNet([s, m, far, { type: "pylon", i: 12, j: 0 }]);
  assert.equal(p.sat.get(far), 1, "a pylon carries it");
  assert.equal(p.grids.length, 1);
  assert.equal(p.grids[0].supply, BUILD.thermal.power);
  assert.equal(p.grids[0].demand, 4);
});

test("drone hubs: buildings in reach form a network; drones carry ore to the smelter and bars to storage", () => {
  // A miner, a smelter and a storage around a hub; a thermal tap powers it all.
  const miner = { type: "miner", i: 0, j: 0, ore: "iron", hopper: 20 };
  const sm = { type: "smelter", i: 3, j: 2 }, st = { type: "storage", i: 6, j: 0 };
  const hub = { type: "hub", i: 2, j: -3 }, pw = { type: "thermal", i: 5, j: -3 };
  const f = new Factory();
  f.setup([miner, sm, st, hub, pw]);
  assert.equal(f.nets.length, 1);
  assert.equal(f.nets[0].members.length, 4);
  assert.equal(f.drones.length, HUB.drones);
  const ev = run(f, f.buildings, 60);
  assert.equal(ev.length, 0);
  assert.ok(f.delivered > 10, "delivered " + f.delivered);
  assert.ok((sm.out.ironbar || 0) + (st.inv.ironbar || 0) + f.made.ironbar > 0, "no bars made");
  assert.ok(f.made.ironbar >= 10, "made " + f.made.ironbar);
  assert.ok((st.inv.ironbar || 0) > 0, "no bars stored: " + JSON.stringify(st.inv));
  // Nothing in flight is lost: what drones carry is counted at the destination when saving.
  const flying = f.inFlight();
  for (const [b, items] of flying) for (const [k, n] of Object.entries(items)) assert.ok(n > 0 && b.incoming[k] >= n);
  assert.ok(storageRoom(st) <= BUILD.storage.cap);
});

test("hub networks: overlapping hubs join, a distant hub is a network of its own; the source's hub flies", () => {
  const f = new Factory();
  const h1 = { type: "hub", i: 0, j: 0 }, h2 = { type: "hub", i: HUB.reach * 2 - 1, j: 0 }, h3 = { type: "hub", i: 60, j: 0 };
  const m = { type: "miner", i: -3, j: 0, ore: "copper", hopper: 10 }, sm = { type: "smelter", i: HUB.reach * 2 + 1, j: 0, recipe: "copperbar" };
  f.setup([h1, h2, h3, m, sm, { type: "thermal", i: 1, j: 3 }, { type: "pylon", i: 9, j: 3 }, { type: "solar", i: 13, j: 3 }]);
  assert.equal(f.nets.length, 2);
  assert.equal(f.hubOf.get(m), h1);
  assert.equal(f.hubOf.get(sm), h2);
  run(f, f.buildings, 1);
  const busy = f.drones.filter((d) => d.job);
  assert.ok(busy.length >= 1 && busy.every((d) => d.hub === h1), "the miner's hub delivers");
  run(f, f.buildings, 30);
  assert.ok(f.made.copperbar > 0);
});

test("machines ask for BUFFER runs of input, the emptiest first; removing a building cancels its deliveries", () => {
  const sm = { type: "smelter", i: 0, j: 0, inv: { iron: 1 }, incoming: { iron: 1 } };
  const f = new Factory(); f.setup([sm]);
  assert.deepEqual(wants(sm, f.research), { iron: { n: BUFFER - 2, fill: 2 / BUFFER } });
  const miner = { type: "miner", i: 0, j: -4, ore: "iron", hopper: 30 }, hub = { type: "hub", i: 3, j: -3 }, pw = { type: "thermal", i: 6, j: 0 };
  const sm2 = { type: "smelter", i: 2, j: 1 };
  const g = new Factory(); g.setup([miner, sm2, hub, pw]);
  run(g, g.buildings, 0.4);
  assert.ok(sm2.incoming.iron > 0, "nothing on its way");
  g.setup([miner, hub, pw]); // the smelter is dismantled
  run(g, g.buildings, 20);
  assert.ok(g.drones.every((d) => !d.job || d.job.dst !== sm2));
});

test("research: Automation first, then the rest; endless techs cost more every level and multiply", () => {
  assert.ok(techOpen("automation", {}));
  assert.ok(!techOpen("logistics", {}) && !techOpen("battery", {}));
  assert.ok(techOpen("battery", { automation: 1 }) && !techOpen("automation", { automation: 1 }));
  assert.ok(techUnits("battery", 3) > techUnits("battery", 2));
  assert.ok(Math.abs(bonus({ battery: 2 }, "battery") - 1.25 ** 2) < 1e-9);
  // A battery 135 times bigger (2 kWh to about 1 GJ) takes 22 levels: endless, but it gets there.
  assert.ok(bonus({ battery: 22 }, "battery") > 135);
  const lab = { type: "lab", i: 0, j: 0, inv: { plate: 50, wire: 50 } };
  const f = new Factory({ research: { cur: "automation" } });
  f.setup([lab, { type: "thermal", i: 3, j: 0 }]);
  const ev = run(f, f.buildings, RESEARCH.automation.units * RESEARCH.automation.time + 1, 0.05);
  assert.deepEqual(ev, [{ type: "research", id: "automation", level: 1 }]);
  assert.equal(f.research.cur, null, "done: nothing to research");
  assert.equal(lab.inv.plate, 50 - RESEARCH.automation.units);
  // Saved and loaded.
  const g = new Factory(JSON.parse(JSON.stringify(f.toSave())));
  assert.equal(g.research.lvl.automation, 1);
});
