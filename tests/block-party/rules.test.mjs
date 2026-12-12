// Block Party's rules in Node, no browser: placing, clearing rows and columns (also both at once), the
// combo and its grace, the perfect-board bonus, fair deals, stuck and ending, gems and winning a level,
// stars against par, help (undo can't reroll, swap, bomb), saving and carrying on exactly, the frozen
// levels and deals, and an autoplayer that must get somewhere.
//
//   npm run test:block-party
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, milestonesUpTo, nextMilestone, classicTier, levelTier } from "../../games/block-party/src/config.js";
import { Board, idx, dailySeed } from "../../games/block-party/src/core.js";
import { SHAPES } from "../../games/block-party/src/shapes.js";
import { makeLevel, dailyLevel } from "../../games/block-party/src/levels.js";
import { autoplay } from "../../games/block-party/src/bot.js";
import { hash32 } from "../../games/block-party/src/rng.js";

const N = CONFIG.size;
const shapeId = (rows) => SHAPES.findIndex((s) => JSON.stringify(s.cells) === JSON.stringify(rows));
const ONE = shapeId([[0, 0]]);
const BAR4 = shapeId([[0, 0], [0, 1], [0, 2], [0, 3]]);
const SQUARE = shapeId([[0, 0], [0, 1], [1, 0], [1, 1]]);
/** A classic board with the given filled cells and tray. */
function board(filled = [], tray = [ONE, ONE, ONE], extra = {}) {
  const b = new Board({ mode: "classic", seed: 1 });
  b.cells.fill(0); b.gems.fill(0);
  for (const i of filled) b.cells[i] = 3;
  b.tray = tray.map((s) => (s == null ? null : { s, c: 2, g: [] }));
  Object.assign(b, extra);
  b.status = "play"; b.prev = null; b.events.length = 0;
  return b;
}
const row = (r, except = []) => [...Array(N).keys()].filter((c) => !except.includes(c)).map((c) => idx(r, c));
const col = (c, except = []) => [...Array(N).keys()].filter((r) => !except.includes(r)).map((r) => idx(r, c));

test("every shape is in the list once and fits the board", () => {
  const seen = new Set();
  for (const s of SHAPES) {
    const key = JSON.stringify(s.cells);
    assert.ok(!seen.has(key), "duplicate shape " + key);
    seen.add(key);
    assert.ok(s.h <= 5 && s.wd <= 5 && s.w > 0);
  }
  assert.ok(ONE >= 0 && BAR4 >= 0 && SQUARE >= 0);
});

test("placing a piece fills its cells, scores a point per block, and empties its slot", () => {
  const b = board([], [SQUARE, ONE, ONE]);
  assert.ok(b.place(0, 2, 3));
  for (const i of [idx(2, 3), idx(2, 4), idx(3, 3), idx(3, 4)]) assert.equal(b.cells[i], 2);
  assert.equal(b.score, 4);
  assert.equal(b.tray[0], null);
  assert.equal(b.events[0].type, "place");
  assert.ok(!b.canPlace(0, 0, 0), "an empty slot can't be placed");
  assert.ok(!b.canPlace(1, 2, 3), "not on a filled cell");
  assert.ok(!b.canPlace(1, 8, 0) && !b.canPlace(1, -1, 0), "not off the board");
});

test("a full row clears, and scores per block times lines times combo", () => {
  const b = board(row(5, [7]));
  b.place(0, 5, 7);
  assert.ok(row(5).every((i) => !b.cells[i]));
  const clear = b.events.find((e) => e.type === "clear");
  assert.deepEqual(clear.rows, [5]);
  assert.equal(clear.points, CONFIG.score.pointsPerCell * N * 1 * 1);
  assert.equal(b.combo, 1);
});

test("a row and a column at once both clear, the shared block counted once", () => {
  const b = board([...row(2, [4]), ...col(4, [2])]);
  b.place(0, 2, 4);
  const clear = b.events.find((e) => e.type === "clear");
  assert.equal(clear.lines, 2);
  assert.equal(clear.cells.length, 2 * N - 1);
  assert.equal(clear.points, CONFIG.score.pointsPerCell * (2 * N - 1) * 2);
  assert.equal(b.filled(), 0);
  assert.ok(b.events.some((e) => e.type === "perfect"), "an empty board is a perfect clear");
});

test("the combo grows with each clear and lasts `grace` placements without one", () => {
  const b = board([...row(0, [0]), ...row(1, [0]), ...row(7, [0])], [ONE, ONE, ONE]);
  b.cells[idx(4, 4)] = 3; // so no clear empties the board
  b.place(0, 0, 0); assert.equal(b.combo, 1);
  b.place(1, 1, 0); assert.equal(b.combo, 2);
  assert.equal(b.events.filter((e) => e.type === "clear").at(-1).combo, 2);
  // two placements without a clear: the combo holds; the third ends it
  b.tray = [{ s: ONE, c: 1, g: [] }, { s: ONE, c: 1, g: [] }, { s: ONE, c: 1, g: [] }];
  b.place(0, 3, 3); b.place(1, 3, 5);
  assert.equal(b.combo, 2);
  b.place(2, 7, 0);
  assert.equal(b.combo, 3, "a clear within the grace keeps the combo going");
  b.tray = [{ s: ONE, c: 1, g: [] }, { s: ONE, c: 1, g: [] }, { s: ONE, c: 1, g: [] }];
  b.place(0, 5, 1); b.place(1, 5, 3); b.place(2, 5, 5);
  assert.equal(b.combo, 0, "three placements without a clear end it");
});

test("three new pieces come only when all three are placed", () => {
  const b = board([], [ONE, ONE, ONE]);
  b.place(0, 0, 0); b.place(1, 0, 2);
  assert.ok(!b.events.some((e) => e.type === "deal"));
  b.place(2, 0, 4);
  assert.ok(b.events.some((e) => e.type === "deal"));
  assert.ok(b.tray.every(Boolean));
});

test("deals are fair: on an empty board every piece of a new tray fits", () => {
  for (let s = 0; s < 50; s++) {
    const b = new Board({ mode: "classic", seed: s });
    assert.ok(b.tray.every((p) => b.fitsAnywhere(p)));
  }
});

test("stuck when nothing fits; help can get you out; End ends it", () => {
  // Everything full except one cell: a square can't go anywhere.
  const all = [...Array(N * N).keys()].filter((i) => i !== idx(0, 0) && i !== idx(7, 7) && i !== idx(3, 3));
  const b = board(all, [SQUARE, null, null]);
  b.check();
  assert.equal(b.status, "stuck");
  assert.ok(b.events.some((e) => e.type === "stuck"));
  assert.ok(b.canBomb() && b.canSwap());
  b.bomb(3, 3);
  assert.equal(b.status, "play", "a 3×3 hole fits the square");
  const c = board(all, [SQUARE, null, null]);
  c.check();
  c.end();
  assert.equal(c.status, "lost");
  assert.ok(!c.place(0, 0, 0));
});

test("undo puts everything back, and the same move then deals the same pieces (no reroll)", () => {
  const b = new Board({ mode: "classic", seed: 42 });
  for (let k = 0; k < 2; k++) { const p = b.tray.findIndex(Boolean); b.place(p, ...first(b, p)); }
  const before = JSON.stringify(b.snapshot());
  const p = b.tray.findIndex(Boolean), at = first(b, p);
  b.place(p, ...at);
  const after = JSON.stringify(b.tray);
  assert.ok(b.undo());
  assert.equal(JSON.stringify(b.snapshot()), before);
  assert.ok(!b.canUndo(), "one step only");
  b.place(p, ...at);
  assert.equal(JSON.stringify(b.tray), after, "the deal after the same move is the same");
});
function first(b, t) { for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (b.fits(b.tray[t], r, c)) return [r, c]; }

test("swap gives new pieces for the ones not placed, and can't be undone", () => {
  const b = new Board({ mode: "classic", seed: 5 });
  b.place(0, ...first(b, 0));
  const kept = b.tray[0];
  assert.ok(b.swap());
  assert.equal(b.tray[0], kept, "a placed slot stays empty");
  assert.ok(b.tray[1] && b.tray[2]);
  assert.ok(!b.canUndo());
});

test("a bomb takes the 3×3 around a cell, and its gems count", () => {
  const L = makeLevel(5);
  const b = new Board({ level: L });
  b.cells.fill(0); b.gems.fill(0);
  const type = L.goal.findIndex((g, k) => k && g);
  for (const i of [idx(3, 3), idx(4, 4), idx(2, 2), idx(6, 6)]) b.cells[i] = 1;
  b.gems[idx(4, 4)] = type;
  b.bomb(3, 3);
  assert.equal(b.filled(), 1, "only the block outside the 3×3 is left");
  assert.equal(b.got[type], 1);
});

test("gems count when their line clears; finding them all wins", () => {
  const L = makeLevel(1);
  const b = new Board({ level: L });
  const type = L.goal.findIndex((g, k) => k && g);
  b.cells.fill(0); b.gems.fill(0);
  b.goal = b.goal.map((g, k) => (k === type ? 2 : 0)); b.got = b.goal.map(() => 0);
  for (const i of row(6, [0])) b.cells[i] = 4;
  b.gems[idx(6, 3)] = type; b.gems[idx(6, 5)] = type;
  b.tray = [{ s: ONE, c: 1, g: [] }, { s: ONE, c: 1, g: [] }, null];
  b.events.length = 0;
  b.place(0, 6, 0);
  assert.equal(b.got[type], 2);
  assert.equal(b.status, "won");
  assert.ok(b.events.some((e) => e.type === "won"));
});

test("a gem in a placed piece goes on the board with it", () => {
  const b = new Board({ level: makeLevel(8) });
  b.cells.fill(0); b.gems.fill(0);
  b.tray[0] = { s: BAR4, c: 2, g: [[2, 3]] };
  b.place(0, 1, 1);
  assert.equal(b.gems[idx(1, 3)], 3);
});

test("dealt pieces carry gems only of kinds still needed", () => {
  const L = makeLevel(20);
  const b = new Board({ level: L });
  const wanted = new Set(L.goal.map((g, k) => (g ? k : 0)).filter(Boolean));
  let gems = 0;
  for (let k = 0; k < 200; k++) for (const p of b.drawTray(3)) for (const [, type] of p.g) { gems++; assert.ok(wanted.has(type)); }
  assert.ok(gems > 50, "pieces bring gems");
});

test("stars count pieces against par", () => {
  const b = new Board({ level: makeLevel(10) });
  b.status = "won";
  b.placed = b.par; assert.equal(b.stars(), 3);
  b.placed = b.par + 1; assert.equal(b.stars(), 2);
  b.placed = Math.round(b.par * CONFIG.levels.twoStar) + 1; assert.equal(b.stars(), 1);
  b.status = "lost"; assert.equal(b.stars(), 0);
});

test("a saved game carries on exactly", () => {
  for (const make of [() => new Board({ mode: "classic", seed: 77 }), () => new Board({ level: makeLevel(14) })]) {
    const a = make();
    for (let k = 0; k < 7; k++) { const t = a.tray.findIndex((p) => p && a.fitsAnywhere(p)); if (t < 0) break; a.place(t, ...first(a, t)); }
    const j = JSON.parse(JSON.stringify(a.toJSON()));
    const b = (a.mode === "classic" ? new Board({ mode: "classic", seed: j.seed }) : new Board({ level: makeLevel(14) })).load(j);
    for (let k = 0; k < 9; k++) {
      const t = a.tray.findIndex((p) => p && a.fitsAnywhere(p));
      if (t < 0) break;
      const at = first(a, t);
      a.place(t, ...at); b.place(t, ...at);
    }
    assert.equal(JSON.stringify(b.snapshot()), JSON.stringify(a.snapshot()));
  }
});

test("levels: the first ones are easy, the goal grows, no level starts with a full line", () => {
  let prev = 0;
  for (let n = 1; n <= 60; n++) {
    const L = makeLevel(n);
    const total = L.goal.reduce((s, g) => s + g, 0);
    assert.equal(total, L.total);
    assert.ok(total >= prev - 0, `level ${n}: the goal doesn't shrink`);
    prev = total;
    const b = new Board({ level: L });
    assert.equal(b.events.length, 0);
    assert.ok(b.cells.some(Boolean));
    for (let a = 0; a < N; a++) {
      assert.ok(!row(a).every((i) => L.cells[i]), `level ${n}: full row ${a}`);
      assert.ok(!col(a).every((i) => L.cells[i]), `level ${n}: full column ${a}`);
    }
    assert.equal(L.goal.filter(Boolean).length, n < 4 ? 1 : n < 11 ? 2 : 3);
  }
  assert.equal(levelTier(1), "easy"); assert.equal(levelTier(11), "medium"); assert.equal(levelTier(26), "hard"); assert.equal(levelTier(51), "expert");
});

test("the autoplayer wins every one of the first 40 levels, and classic gets somewhere", () => {
  for (let n = 1; n <= 40; n++) assert.equal(autoplay(new Board({ level: makeLevel(n) }), { max: 400 }).status, "won", "level " + n);
  const scores = [];
  for (let s = 0; s < 12; s++) scores.push(autoplay(new Board({ mode: "classic", seed: 900 + s }), { max: 600 }).score);
  scores.sort((a, b) => a - b);
  assert.ok(scores[6] > 3000, "median classic score " + scores[6]);
});

test("classic milestones and price tiers", () => {
  assert.deepEqual(milestonesUpTo(999), []);
  assert.deepEqual(milestonesUpTo(2600).map(([s]) => s), [1000, 2500]);
  assert.deepEqual(milestonesUpTo(41000).slice(-2), [[30000, "expert"], [40000, "expert"]]);
  assert.equal(nextMilestone(0), 1000);
  assert.equal(nextMilestone(20000), 30000);
  assert.equal(classicTier(0), "easy"); assert.equal(classicTier(9000), "hard");
});

test("frozen: the first levels, the first deals and the daily stay the same", () => {
  const fp = (x) => hash32(JSON.stringify(x));
  const levels = [1, 2, 3, 10, 25, 50].map((n) => { const L = makeLevel(n); return fp([L.goal, L.cells, L.gems, L.seed]); });
  const deals = [1, 2, 3].map((s) => fp(new Board({ mode: "classic", seed: s }).tray));
  const daily = fp(dailyLevel("2026-12-12").cells);
  const got = { levels, deals, daily, seed: dailySeed("2026-12-12") };
  // Recorded when the game was made (12 December 2026). Change only on purpose, with a new save key.
  assert.deepEqual(got, FROZEN, "fingerprints changed: " + JSON.stringify(got));
});
const FROZEN = { levels: [2729807363, 888196466, 2120244600, 540193126, 3770025945, 1577778126], deals: [42221617, 3430431699, 3172915881], daily: 963470312, seed: 2647998453 };
