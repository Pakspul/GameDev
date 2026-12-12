// TBD's base and crawlers in Node, no browser: the build grid (vein squares take miners only, frozen lakes and solid
// things take nothing), placing buildings, power within reach, the pack, the goals of the first 20 minutes in order,
// and crawlers that chase on a leash, bite, die and come back.
//
//   npm run test:tbd
import test from "node:test";
import assert from "node:assert/strict";
import { World, T } from "../../games/tbd/src/world.js";
import { Squares, canPlace, footprint, powerNet, gap, room, canPay, pay, needs, GOALS, currentGoal, squareAt } from "../../games/tbd/src/base.js";
import { Mobs } from "../../games/tbd/src/mobs.js";
import { spotNear } from "../../games/tbd/src/scenarios.js";
import { SQ, BUILD, CRAWLER, PACK, POWER_R } from "../../games/tbd/src/config.js";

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

test("buildings take their footprint, can't overlap, and there is only one dock", () => {
  const w = new World(5), sq = new Squares(w), built = [];
  const at = spotNear(sq, built, "dock", 200, 150);
  assert.ok(at);
  built.push({ type: "dock", i: at[0], j: at[1] });
  assert.equal(footprint("dock", ...at).length, 4);
  assert.equal(canPlace(sq, built, "solar", at[0] + 1, at[1] + 1).why, "taken");
  const other = spotNear(sq, [], "dock", -400, 300);
  assert.equal(canPlace(sq, built, "dock", ...other).why, "max");
});

test("power: a source feeds machines within reach, as many as it has power for", () => {
  const solar = { type: "solar", i: 0, j: 0 };
  const near = (i) => ({ type: "miner", i, j: 0 });
  assert.equal(gap(solar, near(1)), 0, "touching");
  assert.equal(gap(solar, near(3)), 2);
  assert.equal(gap({ type: "dock", i: 0, j: 0 }, near(2)), 0, "a dock is two squares wide");
  const ms = [near(2), near(3), near(4)];
  let net = powerNet([solar, ...ms]);
  assert.equal(net.powered.size, BUILD.solar.power, "a solar panel powers two machines");
  const far = near(POWER_R + 2);
  net = powerNet([solar, far]);
  assert.equal(net.powered.size, 0, "out of reach");
  net = powerNet([solar, { type: "solar", i: 10, j: 0 }, near(2), near(3), near(9)]);
  assert.equal(net.powered.size, 3);
  assert.equal(net.links.length, 3);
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

test("the goals of the first 20 minutes come in order: dock, drill, ore, core, miner, power, haul, battery, vent", () => {
  const g = { pack: {}, tools: {}, buildings: [], found: new Set(), collected: 0, powered: 0 };
  const order = [];
  const step = () => { const c = currentGoal(g); order.push(c ? c.id : null); return c; };
  step(); g.buildings.push({ type: "dock" });
  step(); g.tools.drill = true;
  step(); g.pack.iron = 8; g.pack.copper = 4;
  step(); g.pack.core = 1;
  step(); g.buildings.push({ type: "miner" });
  step(); g.powered = 1;
  step(); g.collected = 20;
  step(); g.tools.battery = true;
  step(); g.found.add("vent");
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
