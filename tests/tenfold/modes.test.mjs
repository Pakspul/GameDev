// Tenfold's extras and the ways to play beside a run, in Node: hold, wild pieces, frozen stacks, orders,
// levels, sprint, the daily's twists, past days, missions, and saves from before all of it.
//
//   npm run test:tenfold
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/tenfold/src/config.js";
import { WILD } from "../../games/tenfold/src/core.js";
import { Chips } from "../../games/tenfold/src/chips.js";
import { Hive, layout } from "../../games/tenfold/src/hive.js";
import { autoplay, chooseHive } from "../../games/tenfold/src/bot.js";
import { make, levelTier, levelStars, buildLevel, sprintSpec, dailySpec, twistOf, pastDates, MISSIONS, fillMissions, progress } from "../../games/tenfold/src/modes.js";

const ALL = { hold: true, orders: true, wild: true, ice: true };
/** A Chips board with every column empty and open, and the given stacks. */
function chips(stacks, { rules = { hold: true }, high } = {}) {
  const b = new Chips(1, { rules });
  b.stacks = b.stacks.map((_, i) => (stacks[i] || []).slice());
  b.open = b.open.map(() => true);
  b.ice = [];
  if (high) b.high = high;
  b.events.length = 0;
  return b;
}
function hive(stacks, { rules = { hold: true } } = {}) {
  const b = new Hive(1, { rules });
  b.stacks = b.stacks.map((_, i) => (stacks[i] || []).slice());
  b.open = b.open.map(() => true);
  b.ice = [];
  b.events.length = 0;
  return b;
}
const state = (b) => JSON.stringify([b.stacks, b.tray || null, b.held, b.ice, b.order, b.high, b.score]);

test("hold: chips park up to three of one number, and come back", () => {
  const b = chips({ 0: [1, 2, 2, 2, 2], 1: [3] });
  assert.equal(b.park(0), CONFIG.hold.cap);
  assert.deepEqual(b.held, [2, 2, 2]);
  assert.deepEqual(b.stacks[0], [1, 2]);
  assert.equal(b.canPark(1), 0, "only one number at a time");
  assert.equal(b.canUnpark(1), 0, "not onto another number");
  assert.equal(b.unpark(2), 3);
  assert.deepEqual(b.stacks[2], [2, 2, 2]);
  assert.ok(b.undo());
  assert.deepEqual(b.held, [2, 2, 2], "undo takes the pocket back too");
  assert.equal(chips({ 0: [2] }, { rules: {} }).canPark(0), 0, "no pocket without the rule");
});

test("hold: a full board is not the end while the pocket has room", () => {
  const full = [1, 2, 1, 2, 1, 2, 1, 2, 1, 3];
  const stacks = Object.fromEntries(Array.from({ length: 12 }, (_, i) => [i, full]));
  const b = chips(stacks);
  b.check();
  assert.equal(b.status, "play");
  b.park(0);
  b.check();
  assert.equal(b.status, "play", "there is room again");
});

test("hold: honeycomb stashes a stack and places it later", () => {
  const b = hive({});
  b.tray = [[1], [2], [3]];
  assert.ok(b.stash(0));
  assert.deepEqual(b.held, [1]);
  assert.equal(b.tray[0], null);
  assert.ok(b.stash(1), "a second stash swaps");
  assert.deepEqual(b.held, [2]);
  assert.deepEqual(b.tray[1], [1]);
  assert.ok(b.place(-1, 18));
  assert.deepEqual(b.stacks[18], [2]);
  assert.equal(b.held.length, 0);
});

test("wild: it takes the number of whatever it touches", () => {
  const b = chips({ 0: [4, WILD], 1: [2, 2], 2: [3, 3], 3: [WILD] });
  b.move(0, 1);
  assert.deepEqual(b.stacks[1], [2, 2, 2], "a wild moved onto a 2 is a 2");
  b.move(2, 3);
  assert.deepEqual(b.stacks[3], [3, 3, 3], "a number moved onto a wild turns it");
  const c = chips({ 0: [WILD] });
  c.move(0, 5);
  assert.deepEqual(c.stacks[5], [WILD], "in an empty column it stays wild");
  const d = chips({ 0: Array(9).fill(2), 1: [WILD] });
  d.move(1, 0);
  assert.deepEqual(d.stacks[0], [3], "a wild can make the tenth");
});

test("wild: in honeycomb a wild tile joins its neighbour", () => {
  const n = layout(CONFIG.hive.radius).neighbours[18][0];
  const b = hive({ [n]: [2, 2, 2] });
  b.tray = [[WILD], [1], [1]];
  b.place(0, 18);
  assert.equal(b.stacks.flat().filter((v) => v === WILD).length, 0);
  assert.equal(b.stacks.flat().filter((v) => v === 2).length, 4);
});

test("ice: a frozen stack can't be touched until a merge next to it", () => {
  const b = chips({ 0: Array(9).fill(2), 4: [2], 1: [5, 5] }, { high: 5 });
  b.ice = [1];
  assert.equal(b.canMove(1, 2), 0);
  assert.equal(b.canClear(1), false);
  assert.equal(b.canPark(1), 0);
  b.move(4, 0);
  assert.deepEqual(b.ice, [], "the merge next door thawed it");
  assert.ok(b.events.some((e) => e.type === "thaw" && e.i === 1));
  for (const make2 of [(s) => new Chips(s, { rules: { ice: true } }), (s) => new Hive(s, { rules: { ice: true } })]) {
    const x = make2(5);
    assert.equal(x.ice.length, 1, "a new game with ice has one frozen stack");
    assert.ok(x.stacks[x.ice[0]].length > 0);
  }
});

test("orders: hand in from a stack with enough on top, then wait for the next", () => {
  const b = chips({ 0: [1, 3, 3, 3, 3, 3] }, { rules: { orders: true } });
  b.order = { v: 3, n: 5 };
  assert.ok(b.canFulfil(0));
  assert.ok(b.fulfil(0));
  assert.deepEqual(b.stacks[0], [1]);
  assert.equal(b.order, null);
  assert.equal(b.canUndo(), false, "a handed-in order can't be undone");
  for (let k = 0; k < CONFIG.orders.wait; k++) b.deal();
  assert.ok(b.order, "the next one came");
  b.skipOrder();
  assert.equal(b.order, null);
});

test("extras never change the deals: a run saved before them goes on the same", () => {
  for (const [variant, seed] of [["chips", 4321], ["hive", 8765]]) {
    const plain = autoplay(make(variant, seed), 60);
    const saved = JSON.parse(JSON.stringify(plain.toJSON()));
    // As an old save looks: no rules, no setup, none of the new fields.
    delete saved.rules; delete saved.setup;
    for (const snap of [saved.now, saved.prev]) for (const k of ["turns", "left", "held", "ice", "order", "wait", "xs"]) delete snap[k];
    const later = make(variant, seed, { rules: { hold: true, orders: true } }).load(saved);
    assert.ok(later.order, "it gets orders");
    assert.equal(later.ice.length, 0, "and nothing frozen");
    autoplay(plain, 40); autoplay(later, 40);
    assert.deepEqual(later.stacks, plain.stacks);
    assert.equal(later.score, plain.score);
  }
});

test("a game with every extra saves and loads exactly", () => {
  for (const variant of ["chips", "hive"]) {
    const a = autoplay(make(variant, 99, { rules: ALL }), 50);
    const saved = JSON.parse(JSON.stringify(a.toJSON()));
    const b = make(variant, saved.seed, saved).load(saved);
    assert.equal(state(b), state(a));
    autoplay(a, 60); autoplay(b, 60);
    assert.equal(state(b), state(a));
  }
});

test("hint: looking ahead leaves the honeycomb as it was", () => {
  const b = autoplay(make("hive", 31, { rules: ALL }), 25);
  const before = state(b);
  assert.ok(chooseHive(b));
  assert.equal(state(b), before);
  assert.equal(b.events.length, 0);
});

test("levels: tiers, stars, and every level proven winnable with the same par each time", () => {
  assert.equal(levelTier(1), "easy"); assert.equal(levelTier(11), "medium"); assert.equal(levelTier(26), "hard"); assert.equal(levelTier(51), "expert"); assert.equal(levelTier(400), "expert");
  assert.equal(levelStars(7, 7), 3); assert.equal(levelStars(8, 7), 2); assert.equal(levelStars(11, 7), 1);
  for (const variant of ["chips", "hive"]) {
    for (const n of [1, 2, 11, 26, 51]) {
      const L = buildLevel(variant, n);
      const b = autoplay(make(variant, L.seed, L), 1500);
      assert.equal(b.status, "won", `${variant} level ${n}`);
      assert.equal(b.turns, L.par);
    }
  }
});

test("sprint: a fixed number of deals, then it ends", () => {
  const c = make("chips", 7, sprintSpec("chips"));
  assert.equal(c.left, CONFIG.sprint.chips.setup.deals);
  // Dealing without sorting fills the board before the deals run out; a full one can't be dealt on.
  while (c.deal()) assert.ok(c.turns <= CONFIG.sprint.chips.setup.deals);
  assert.ok(c.full() || c.left === 0);
  const d = make("chips", 7, sprintSpec("chips"));
  d.left = 0;
  assert.equal(d.canDeal(), false);
  d.finish();
  assert.equal(d.status, "done");
  const h = autoplay(make("hive", 7, sprintSpec("hive")), 500);
  assert.equal(h.cells.length, 19, "a small honeycomb");
  assert.ok(h.status === "done" || h.status === "lost");
  assert.ok(h.turns <= CONFIG.sprint.hive.setup.deals * CONFIG.hive.tray);
});

test("daily twists: one per weekday, each reachable, and the past days back to the first", () => {
  assert.equal(twistOf("2026-12-13"), "classic"); // a Sunday
  assert.equal(twistOf("2026-12-15"), "tight");
  assert.equal(twistOf("2026-12-16"), "noundo");
  assert.equal(dailySpec("chips", "2026-12-15").goal, 9);
  for (const date of ["2026-12-15", "2026-12-17", "2026-12-18", "2026-12-19"]) {
    for (const variant of ["chips", "hive"]) {
      const spec = dailySpec(variant, date);
      let won = 0;
      for (let s = 1; s <= 6; s++) won += autoplay(make(variant, s * 7919, spec), 2000).high >= spec.goal - 2;
      assert.ok(won >= 4, `${variant} ${date}: a star in ${won}/6`);
    }
  }
  const past = pastDates("2026-12-13");
  assert.equal(past[0], "2026-12-12");
  assert.equal(past.at(-1), CONFIG.launch);
  assert.equal(past.length, 11);
});

test("missions: three at a time, a finished one is replaced", () => {
  const m = fillMissions({});
  assert.equal(m.open.length, 3);
  const first = MISSIONS[m.open[0].k];
  assert.deepEqual(progress(m, first.id, first.need - 1), []);
  assert.deepEqual(progress(m, first.id, 5).map((x) => x.id), [first.id]);
  assert.equal(m.open.length, 3);
  assert.equal(new Set(m.open.map((x) => MISSIONS[x.k].id)).size, 3, "no two of a kind");
});
