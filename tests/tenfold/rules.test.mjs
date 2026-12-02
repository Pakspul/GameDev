// Tenfold's rules in Node, no browser: the shared merge, deals and their window, targets and unlocks,
// both variants' moves, undo, saving a run, the daily, frozen deals, and an autoplayer that must get
// somewhere (so a change to the rules can't quietly make the game impossible).
//
//   npm run test:tenfold
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, tierOf } from "../../games/tenfold/src/config.js";
import { topRun, dealWindow, dealWeights, dailySeed, MERGE } from "../../games/tenfold/src/core.js";
import { Chips } from "../../games/tenfold/src/chips.js";
import { Hive, layout } from "../../games/tenfold/src/hive.js";
import { autoplay } from "../../games/tenfold/src/bot.js";
import { hash32 } from "../../games/tenfold/src/rng.js";

const fp = (b) => hash32(JSON.stringify([b.stacks, b.tray || null]));
/** A Chips board with every column empty and open, and the given stacks. */
function chips(stacks, { open, high } = {}) {
  const b = new Chips(1);
  b.stacks = b.stacks.map((_, i) => (stacks[i] || []).slice());
  b.open = b.open.map((o, i) => (open ? open.includes(i) : true));
  if (high) b.high = high;
  b.events.length = 0;
  return b;
}
function hive(stacks, high) {
  const b = new Hive(1);
  b.stacks = b.stacks.map((_, i) => (stacks[i] || []).slice());
  b.open = b.open.map(() => true);
  if (high) b.high = high;
  b.events.length = 0;
  return b;
}

test("shared: top runs, the window, stragglers", () => {
  assert.deepEqual(topRun([1, 2, 2, 2]), { v: 2, n: 3 });
  assert.deepEqual(topRun([]), { v: 0, n: 0 });
  assert.deepEqual(dealWindow(4), [1, 4]);
  assert.deepEqual(dealWindow(7), [4, 7]);
  assert.deepEqual(dealWindow(10), [6, 10], "the window widens to five numbers from 9");
  const w = dealWeights(8, new Set([2, 7]));
  assert.ok(w[2] > 0, "a number below the window still on the board keeps coming");
  assert.ok(!(3 in w), "a number below the window that's gone never comes back");
  assert.equal(tierOf(6), "easy"); assert.equal(tierOf(9), "medium"); assert.equal(tierOf(12), "hard"); assert.equal(tierOf(13), "expert");
});

test("chips: the top run moves onto the same number or into an empty column, as many as fit", () => {
  const b = chips({ 0: [1, 3, 3], 1: [3], 2: [2], 3: [], 4: [3, 3, 3, 3, 3, 3, 3, 3, 3] });
  assert.equal(b.canMove(0, 1), 2);
  assert.equal(b.canMove(0, 2), 0, "not onto a different number");
  assert.equal(b.canMove(0, 3), 2, "into an empty column");
  assert.equal(b.canMove(1, 0), 1);
  assert.equal(b.move(0, 4), 1, "only one fits");
  assert.deepEqual(b.stacks[0], [1, 3]);
});

test("chips: ten of a kind merge into one of the next number, and a new highest number is a target", () => {
  const b = chips({ 0: [2, 5, 5, 5], 1: [5, 5, 5, 5, 5, 5, 5] }, { high: 5 });
  b.move(0, 1);
  assert.deepEqual(b.stacks[1], [6], "a column holds ten, so only a column of one number can merge");
  assert.deepEqual(b.stacks[0], [2]);
  assert.equal(b.high, 6);
  const types = b.events.map((e) => e.type);
  assert.deepEqual(types.slice(0, 3), ["move", "merge", "target"]);
  assert.ok(b.score > 0);
});

test("chips: reaching 6 opens the column for 6", () => {
  const b = new Chips(3);
  const [at, col] = CONFIG.chips.unlocks[0];
  assert.equal(b.open[col], false);
  b.stacks[col] = [];
  b.stacks[4] = Array(MERGE - 1).fill(at - 1); b.stacks[5] = [at - 1];
  b.high = at - 1;
  b.move(5, 4);
  assert.equal(b.open[col], true);
  assert.ok(b.events.some((e) => e.type === "unlock" && e.i === col));
});

test("chips: a deal goes onto the shortest open columns", () => {
  const b = chips({ 0: [1, 1, 1, 1, 1, 1], 1: [2, 2, 2, 2, 2], 2: [3], 3: [] }, { open: [0, 1, 2, 3] });
  const before = b.stacks.map((s) => s.length);
  b.deal();
  assert.equal(b.stacks[0].length, before[0], "the tallest column is spared");
  assert.ok(b.stacks[3].length > 0 && b.stacks[2].length > 1, "the two shortest get chips");
});

test("chips: the run ends when every open column is full", () => {
  const full = [1, 2, 1, 2, 1, 2, 1, 2, 1, 3];
  const b = chips({ 0: full, 1: [1, 2, 1, 2, 1, 2, 1, 2, 1] }, { open: [0, 1] });
  assert.equal(b.status, "play");
  b.deal();
  assert.equal(b.status, "lost");
});

test("undo puts everything back, and the next deal is the same as before", () => {
  const b = new Chips(99);
  const snap = JSON.stringify(b.snapshot());
  b.deal();
  const dealt = JSON.stringify(b.stacks);
  assert.ok(b.undo());
  assert.equal(JSON.stringify(b.snapshot()), snap);
  assert.equal(b.undo(), false, "one step only");
  b.deal();
  assert.equal(JSON.stringify(b.stacks), dealt, "undo can't be used to deal again for something better");
});

test("a saved run carries on exactly as one that never stopped", () => {
  for (const make of [(s) => new Chips(s), (s) => new Hive(s)]) {
    const a = autoplay(make(7), 60);
    const saved = JSON.parse(JSON.stringify(a.toJSON()));
    const b = make(saved.seed).load(saved);
    autoplay(a, 40); autoplay(b, 40);
    assert.equal(fp(a), fp(b));
    assert.equal(a.score, b.score);
  }
});

test("honeycomb: the board, its neighbours and its corners", () => {
  const L = layout(CONFIG.hive.radius);
  assert.equal(L.cells.length, 37);
  L.neighbours.forEach((ns, i) => ns.forEach((j) => assert.ok(L.neighbours[j].includes(i), "neighbours go both ways")));
  assert.equal(L.corners.length, 6);
  L.corners.forEach((c) => assert.equal(L.neighbours[c].length, 3, "a corner touches three cells"));
  const b = new Hive(5);
  assert.equal(b.open.filter((o) => !o).length, 6, "the corners start shut");
  assert.equal(b.tray.filter(Boolean).length, CONFIG.hive.tray);
});

test("honeycomb: touching stacks pass matching tops, and ten merge, with a chain", () => {
  const L = layout(CONFIG.hive.radius);
  const c = 18; // the middle cell
  const [n1, n2] = L.neighbours[c];
  const b = hive({ [n1]: [3, 4, 4, 4, 4, 4, 4], [n2]: [5] }, 5);
  b.tray = [[5, 5, 5, 5, 5, 4, 4, 4], null, null];
  b.place(0, c);
  // The 4s gather (6 + 3 = 9 on one stack): no merge yet.
  const s = b.stacks;
  const all4 = [c, n1].map((i) => s[i].filter((v) => v === 4).length);
  assert.equal(all4[0] + all4[1], 9);
  assert.ok(b.events.some((e) => e.type === "move" && e.v === 4));
  // A fresh board: nine 2s next door, one 2 placed: they merge into a 3.
  const d = hive({ [n1]: Array(9).fill(2) }, 4);
  d.tray = [[2], null, null];
  d.place(0, c);
  assert.ok(d.events.some((e) => e.type === "merge" && e.to === 3));
  assert.equal(d.count(), 1);
});

test("honeycomb: three new stacks come when all three are placed; no free cell ends the run", () => {
  const b = hive({});
  b.tray = [[1], [2], [3]];
  b.place(0, 0); b.place(1, 10); b.place(2, 20);
  assert.equal(b.tray.filter(Boolean).length, 3);
  // Every open cell taken but one: placing the last stack there leaves the new three nowhere to go.
  const c = new Hive(2);
  const last = c.open.indexOf(true);
  c.stacks = c.stacks.map((_, i) => (!c.open[i] || i === last ? [] : [10 + (i % 2)]));
  c.tray = [[1], null, null];
  assert.ok(c.place(0, last));
  assert.equal(c.freeCells().length, 0);
  assert.equal(c.tray.filter(Boolean).length, 3, "the new three came");
  assert.equal(c.status, "lost");
});

test("the daily: the same seed for everyone, stars by the highest number, done at the goal", () => {
  assert.equal(dailySeed("chips", "2026-12-02"), 3214775800);
  assert.equal(dailySeed("hive", "2026-12-02"), 864587589);
  const b = chips({ 0: Array(9).fill(9), 1: [9] }, { high: 9 });
  b.goal = 10;
  assert.equal(b.stars(), 2);
  b.move(1, 0);
  assert.equal(b.status, "won");
  assert.equal(b.stars(), 3);
  const c = chips({}, { high: 7 }); c.goal = 10;
  c.lose();
  assert.equal(c.status, "lost", "stuck before goal − 2 is a loss");
  const d = chips({}, { high: 8 }); d.goal = 10;
  d.lose();
  assert.equal(d.status, "won", "stuck at goal − 2 still earns a star");
});

test("frozen: the first deals of a seed never change (saved runs and the daily depend on it)", () => {
  const c = new Chips(12345); c.deal(); c.deal();
  assert.equal(fp(c), 2601838942, "Chips' deals changed: a saved run would go on differently");
  assert.equal(fp(new Hive(12345)), 3921110156, "Honeycomb's deals changed");
});

test("a plain autoplayer gets somewhere in both variants", () => {
  for (const [name, make, floor] of [["chips", (s) => new Chips(s), 9], ["hive", (s) => new Hive(s), 8]]) {
    const highs = [];
    for (let s = 1; s <= 12; s++) highs.push(autoplay(make(s * 7919), 1500).high);
    highs.sort((a, b) => a - b);
    assert.ok(highs[6] >= floor, `${name}: median highest number ${highs[6]} (want at least ${floor}): ${highs}`);
  }
});
