// TBD's base and crawlers in Node, no browser: the build grid (vein squares take miners only, frozen lakes and solid
// things take nothing), placing buildings, power within reach, the pack, the goals of the first 20 minutes in order,
// and crawlers that chase on a leash, bite, die and come back.
//
//   npm run test:tbd
import test from "node:test";
import assert from "node:assert/strict";
import { World, T } from "../../games/tbd/src/world.js";
import { Squares, canPlace, footprint, powerNet, gap, room, canPay, pay, needs, GOALS, currentGoal, squareAt, costOf, baseAt, funds, payFrom } from "../../games/tbd/src/base.js";
import { Mobs } from "../../games/tbd/src/mobs.js";
import { spotNear } from "../../games/tbd/src/scenarios.js";
import { SQ, BUILD, CRAWLER, PACK, POWER_R, BASE, CRAFT, FAB, RESEARCH } from "../../games/tbd/src/config.js";
import { MAPPED } from "../../games/tbd/src/world.js";

test("the squares of the first veins take miners: several per vein, on every planet", () => {
  for (const seed of [1, 2, 3, 99, 4242, 777]) {
    const w = new World(seed), sq = new Squares(w);
    for (const kind of ["iron", "copper"]) {
      const v = w.starters.find((t) => t.kind === kind), [ci, cj] = squareAt(v.x, v.y);
      let n = 0;
      for (let j = cj - 10; j <= cj + 10; j++) for (let i = ci - 10; i <= ci + 10; i++) {
        const s = sq.at(i, j);
        if (s.vein === v.id) { n++; assert.equal(s.kind, "ore"); assert.equal(s.ore, kind); }
      }
      assert.ok(n >= 6, `${n} ${kind} squares on planet ${seed}`);
    }
  }
});

test("what goes where: miners only on ore, everything else only on free ground, never on ice or under the pod", () => {
  const w = new World(5), sq = new Squares(w);
  const find = (kind) => { for (let j = -80; j < 80; j++) for (let i = -80; i < 80; i++) if (sq.at(i, j).kind === kind) return [i, j]; return null; };
  const ore = find("ore"), ice = find("ice"), free = find("free");
  assert.ok(ore && ice && free);
  assert.ok(canPlace(sq, [], "miner", ...ore).ok);
  assert.equal(canPlace(sq, [], "solar", ...ore).why, "ore");
  assert.equal(canPlace(sq, [], "miner", ...free).why, "noore");
  assert.ok(canPlace(sq, [], "solar", ...free).ok);
  assert.equal(canPlace(sq, [], "solar", ...ice).why, "ice");
  assert.equal(canPlace(sq, [], "miner", ...ice).why, "ice");
  assert.equal(sq.at(0, 0).kind, "blocked", "the pod's square");
  assert.equal(canPlace(sq, [], "dock", -1, -1).why, "blocked");
  // Squares on the frozen lakes really are ice.
  const [i, j] = ice;
  assert.equal(w.sample((i + 0.5) * SQ, (j + 0.5) * SQ).cls, T.ICE);
});

test("buildings take their footprint and can't overlap; more docks, each a base of its own, kept apart", () => {
  const w = new World(5), sq = new Squares(w), built = [];
  const at = spotNear(sq, built, "dock", 200, 150);
  assert.ok(at);
  assert.deepEqual(costOf("dock", built), BUILD.dock.cost, "the first dock uses the solar cell");
  built.push({ type: "dock", i: at[0], j: at[1] });
  assert.deepEqual(costOf("dock", built), BUILD.dock.costMore, "the next ones are built from ore");
  assert.equal(footprint("dock", ...at).length, 4);
  assert.equal(canPlace(sq, built, "solar", at[0] + 1, at[1] + 1).why, "taken");
  // A second dock close by is refused; far enough away it is a new base.
  const close = spotNear(sq, [], "dock", (at[0] + 6) * SQ, at[1] * SQ, 3);
  assert.equal(canPlace(sq, built, "dock", ...close).why, "nearbase");
  const far = spotNear(sq, built, "dock", (at[0] + BASE.apart + 4) * SQ, (at[1] + 2) * SQ);
  assert.ok(far && canPlace(sq, built, "dock", ...far).ok, "a second base");
  // Base buildings only inside a base; factory buildings anywhere.
  const inBase = spotNear(sq, built, "storage", (at[0] + 4) * SQ, at[1] * SQ);
  assert.ok(canPlace(sq, built, "storage", ...inBase).ok);
  assert.ok(baseAt(built, (inBase[0] + 0.5) * SQ, (inBase[1] + 0.5) * SQ));
  const out = spotNear(sq, built, "smelter", (at[0] + BASE.r + 6) * SQ, at[1] * SQ);
  assert.ok(canPlace(sq, built, "smelter", ...out).ok, "a smelter outside the base");
  assert.equal(canPlace(sq, built, "storage", ...out).why, "nobase");
  // A thermal tap goes on a vent only.
  const v = w.starterAt("vent"), [vi, vj] = squareAt(v.x, v.y);
  assert.equal(sq.at(vi, vj).kind, "vent");
  assert.ok(canPlace(sq, [], "thermal", vi, vj).ok);
  assert.equal(canPlace(sq, [], "solar", vi, vj).why, "vent");
  assert.equal(canPlace(sq, [], "thermal", ...out).why, "novent");
});

test("power: buildings within reach share one grid; short of power, everything in it runs slower", () => {
  const solar = { type: "solar", i: 0, j: 0 };
  const near = (i) => ({ type: "miner", i, j: 0 });
  assert.equal(gap(solar, near(1)), 0, "touching");
  assert.equal(gap(solar, near(3)), 2);
  assert.equal(gap({ type: "dock", i: 0, j: 0 }, near(2)), 0, "a dock is two squares wide");
  const ms = [near(2), near(3), near(4)];
  let net = powerNet([solar, ...ms]);
  assert.equal(net.powered.size, 3, "all three in the grid");
  assert.ok(Math.abs(net.sat.get(ms[0]) - BUILD.solar.power / 3) < 1e-9, "two power for three miners");
  net = powerNet([solar, near(POWER_R + 2)]);
  assert.equal(net.powered.size, 0, "out of reach");
  net = powerNet([solar, { type: "solar", i: 10, j: 0 }, near(2), near(3), near(7)]);
  assert.equal(net.powered.size, 3);
  assert.equal(net.grids.length, 1, "the miners in between link both panels");
  assert.equal(net.sat.get(net.grids[0].members.find((b) => b.type === "miner")), 1);
});

test("paying from the pack first, then from a base's storage", () => {
  const pack = { iron: 5 }, st = { type: "storage", inv: { iron: 10, copper: 3 } };
  assert.deepEqual(funds(pack, [st]), { iron: 15, copper: 3 });
  assert.ok(!payFrom(pack, [st], { iron: 20 }));
  assert.equal(pack.iron, 5, "nothing taken when it can't pay");
  assert.ok(payFrom(pack, [st], { iron: 8, copper: 3 }));
  assert.deepEqual([pack.iron, st.inv.iron, st.inv.copper], [0, 7, undefined]);
});

test("the pack: room, paying, and what is still missing", () => {
  const pack = { scrap: 7, iron: 0 };
  assert.equal(room(pack, "scrap"), PACK.scrap - 7);
  assert.equal(room({ cell: 1 }, "cell"), 0, "one cell at a time");
  assert.ok(!canPay(pack, { scrap: 8 }));
  assert.deepEqual(needs(pack, { scrap: 8, iron: 2 }), [["scrap", 7, 8], ["iron", 0, 2]]);
  pack.scrap = 10; pay(pack, { scrap: 8 });
  assert.equal(pack.scrap, 2);
});

test("the goals come in order: the first 20 minutes, then the first factory", () => {
  const g = { pack: {}, tools: {}, buildings: [], found: new Set(), collected: 0, powered: 0, made: {}, delivered: 0, research: {}, vent: { x: 3700, y: -1500 } };
  const order = [];
  const step = () => { const c = currentGoal(g); order.push(c ? c.id : null); return c; };
  step(); g.buildings.push({ type: "dock", i: 0, j: 0 });
  step(); g.tools.drill = true;
  step(); g.pack.iron = 8; g.pack.copper = 4;
  step(); g.pack.core = 1;
  step(); g.buildings.push({ type: "miner", i: 20, j: 9 });
  step(); g.powered = 1;
  step(); g.collected = 20;
  step(); g.tools.battery = true;
  step(); g.found.add("vent");
  step(); g.buildings.push({ type: "dock", i: 54, j: -26 });
  step(); g.buildings.push({ type: "thermal", i: 57, j: -24 });
  step(); g.buildings.push({ type: "portal", i: 2, j: 3 }, { type: "portal", i: 50, j: -25 });
  step(); g.made.ironbar = 10;
  step(); g.delivered = 5;
  step(); g.buildings.push({ type: "storage", i: 4, j: 4 });
  step(); g.made.plate = 10; g.made.wire = 12;
  step(); g.research.automation = 1;
  step(); g.made.circuit = 5;
  step(); g.research.battery = 1;
  step();
  assert.deepEqual(order, [...GOALS.map((x) => x.id), null]);
});

test("crawlers chase on a leash, bite, die from the zapper and come back later", () => {
  const w = new World(3), nest = w.starters.find((t) => t.id === "start:nest"), m = new Mobs();
  // Standing next to the nest: they come and bite.
  const hero = { x: nest.x + 60, y: nest.y, down: 0 };
  let bites = 0, t = 0;
  for (; t < 6; t += 0.05) for (const e of m.update(0.05, w, hero, t)) { assert.equal(e.type, "bite"); bites++; }
  assert.ok(bites > 3, bites + " bites");
  // Standing far off (but still simulated): they stay on their leash.
  hero.x = nest.x + 600;
  for (; t < 12; t += 0.05) m.update(0.05, w, hero, t);
  const s = m.simulated.get("start:nest");
  for (const c of s.list) assert.ok(Math.hypot(c.x - nest.x, c.y - nest.y) <= CRAWLER.leash + 0.01);
  // Killing one: it is gone, then back after the respawn time.
  const c = s.list[0];
  let dead = false;
  for (let k = 0; k < 20 && !dead; k++) dead = m.hit(c, 12, t);
  assert.ok(dead && c.dead);
  assert.ok(m.nearest(c.x, c.y, 1) !== c, "a dead crawler can't be targeted");
  hero.x = nest.x + 400;
  for (let k = 0; k < 10; k++) m.update(0.1, w, hero, t + CRAWLER.respawn + k * 0.1);
  assert.ok(!c.dead && c.hp === c.max, "back after the respawn time");
  // A shut-down hero is left alone.
  hero.x = nest.x + 30; hero.down = 1;
  let quiet = 0;
  for (let k = 0; k < 40; k++) quiet += m.update(0.05, w, hero, t + 200 + k * 0.05).length;
  assert.equal(quiet, 0);
});

test("scrap is a side branch: the hero's upgrades, never the factory", () => {
  // Only the crash-site start pays in scrap: the first dock (with the pod's cell). Every dock after it, power,
  // factory and logistics buildings are paid in what miners dig up, so the factory never waits on scrap you found.
  for (const [id, b] of Object.entries(BUILD)) {
    assert.ok(!(b.costMore && b.costMore.scrap), id + ": a later dock costs scrap");
    if (id !== "dock") assert.ok(!b.cost.scrap, id + " costs scrap");
  }
  assert.ok(!RESEARCH.automation.unit.scrap && !RESEARCH.logistics.unit.scrap && !RESEARCH.drones.unit.scrap, "factory research uses scrap");
  // Scrap does buy things: the hero's upgrades and the hero's endless research.
  assert.ok(CRAFT.battery.cost.scrap && FAB.plating.cost.scrap && FAB.scanner.cost.scrap && FAB.missiles.cost.scrap);
  assert.ok(RESEARCH.battery.unit.scrap && RESEARCH.weapons.unit.scrap);
  // And it can be found: scrap goes on the map when you pass it or scan it.
  assert.ok(MAPPED.has("scrap"));
});
