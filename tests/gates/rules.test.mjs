// Gates' rules without a browser: sliding, leaving through gates (width, a clear way, one-way blocks, ice),
// undo and saving, the solver, every stored level and daily board solvable in its par, mirrored levels past
// the list, and frozen fingerprints of the first levels (saved stars point at them).
//
//   node --test tests/gates/rules.test.mjs     (npm run test:gates)
import { test } from "node:test";
import assert from "node:assert/strict";
import { Game, prepare, occupancy, reach, exitAt, pathTo } from "../../games/gates/src/core.js";
import { solve, solveLevel } from "../../games/gates/src/solver.js";
import { makeLevel, dailyLevel, transform, unpack, pack, LEVEL_COUNT } from "../../games/gates/src/boards.js";
import { LEVELS, DAILIES } from "../../games/gates/src/data.js";
import { SHAPES } from "../../games/gates/src/shapes.js";
import { hash32 } from "../../games/gates/src/rng.js";

const I2 = [[0, 0], [1, 0]], V2 = [[0, 0], [0, 1]], ONE = [[0, 0]], L3 = [[0, 0], [0, 1], [1, 1]];
const board = (pieces, gates, extra = {}) => ({ n: 0, cols: 4, rows: 4, par: 1, stones: [], gates, pieces: pieces.map((p) => ({ axis: "", ice: 0, ...p })), ...extra });
/** Drag piece i towards (x, y) and let go. */
function drag(g, i, x, y) { g.grab(i); g.slide(x, y); return g.release(); }

test("a piece slides as far as it is free, and along a wall when one way is blocked", () => {
  const g = new Game(board([{ cells: ONE, colour: 1, x: 0, y: 0 }, { cells: ONE, colour: 2, x: 3, y: 0 }], [{ side: "bottom", at: 3, len: 1, colour: 9 }]));
  assert.ok(drag(g, 0, 3, 0));
  assert.deepEqual([g.px[0], g.py[0]], [2, 0], "stops in front of the other piece");
  assert.equal(g.moves, 1);
  drag(g, 0, 3, 3);
  assert.deepEqual([g.px[0], g.py[0]], [3, 3], "the long way first (down), then sideways");
  drag(g, 0, 3, 0);
  assert.deepEqual([g.px[0], g.py[0]], [3, 1], "up until the other piece");
  assert.equal(drag(g, 0, 3, 0), false, "a drag that goes nowhere is not a move");
  assert.equal(g.moves, 3);
});

test("a piece leaves through a gate of its colour when it reaches it, fits, and the way is clear", () => {
  const gates = [{ side: "right", at: 1, len: 2, colour: 1 }];
  let g = new Game(board([{ cells: I2, colour: 1, x: 0, y: 1 }], gates));
  drag(g, 0, 5, 1);
  assert.ok(g.gone[0], "reached the right wall inside the gate: out");
  assert.equal(g.status, "won");
  assert.deepEqual(g.events.map((e) => e.type), ["exit", "move", "won"]);
  // too tall for the gate
  g = new Game(board([{ cells: [[0, 0], [0, 1], [0, 2]], colour: 1, x: 0, y: 0 }], gates));
  drag(g, 0, 3, 0);
  assert.ok(!g.gone[0], "three high doesn't fit a gate two high");
  // wrong colour
  g = new Game(board([{ cells: I2, colour: 2, x: 0, y: 1 }], gates));
  drag(g, 0, 3, 1);
  assert.ok(!g.gone[0] && g.px[0] === 2, "a gate of another colour is a wall");
  // the way out blocked: an L whose top cell is short of the wall has another piece in front of it
  const spec = prepare(board([{ cells: L3, colour: 1, x: 0, y: 0 }, { cells: ONE, colour: 2, x: 3, y: 0 }], [{ side: "right", at: 0, len: 2, colour: 1 }]));
  const occ = occupancy(spec, [2, 3], [0, 0], [false, false]);
  assert.equal(exitAt(spec, occ, 0, 2, 0), -1, "not at the wall");
  const spec2 = prepare(board([{ cells: [[1, 0], [0, 1], [1, 1]], colour: 1, x: 2, y: 0 }, { cells: ONE, colour: 2, x: 3, y: 0 }], [{ side: "left", at: 0, len: 2, colour: 1 }]));
  void spec2;
  const spec3 = prepare(board([{ cells: [[0, 0], [1, 0], [1, 1]], colour: 1, x: 2, y: 2 }, { cells: ONE, colour: 2, x: 2, y: 3 }], [{ side: "bottom", at: 2, len: 2, colour: 1 }]));
  const occ3 = occupancy(spec3, [2, 2], [2, 3], [false, false]);
  assert.equal(exitAt(spec3, occ3, 0, 2, 2), -1, "touches the bottom with one column, but a piece sits under the other");
  const occ3b = occupancy(spec3, [2, 0], [2, 0], [false, false]);
  assert.equal(exitAt(spec3, occ3b, 0, 2, 2), 0, "with nothing under it, it leaves");
});

test("one-way pieces slide only along their arrows and leave only that way", () => {
  const g = new Game(board([{ cells: ONE, colour: 1, x: 1, y: 1, axis: "h" }], [{ side: "top", at: 1, len: 1, colour: 1 }, { side: "left", at: 1, len: 1, colour: 1 }]));
  drag(g, 0, 1, 0);
  assert.deepEqual([g.px[0], g.py[0], g.gone[0]], [1, 1, false], "can't go up");
  drag(g, 0, -1, 1);
  assert.ok(g.gone[0], "leaves to the left");
  const v = new Game(board([{ cells: ONE, colour: 1, x: 1, y: 2, axis: "v" }], [{ side: "top", at: 1, len: 1, colour: 1 }]));
  drag(v, 0, 3, 2);
  assert.equal(v.px[0], 1, "can't go sideways");
  drag(v, 0, 1, -1);
  assert.ok(v.gone[0]);
});

test("iced pieces wait until enough others have left, and shake when touched before", () => {
  const g = new Game(board([
    { cells: ONE, colour: 1, x: 1, y: 1, ice: 1 },
    { cells: ONE, colour: 2, x: 2, y: 2 },
  ], [{ side: "top", at: 1, len: 1, colour: 1 }, { side: "bottom", at: 2, len: 1, colour: 2 }]));
  assert.equal(g.grab(0), false);
  assert.deepEqual(g.events.pop(), { type: "stuck", i: 0, ice: 1 });
  drag(g, 1, 2, 5);
  assert.ok(g.gone[1]);
  assert.ok(g.events.some((e) => e.type === "thaw" && e.i === 0));
  assert.equal(g.iceLeft(0), 0);
  drag(g, 0, 1, -2);
  assert.equal(g.status, "won");
});

test("undo puts the board back but keeps counting moves; a game saves and loads", () => {
  const g = new Game(makeLevel(5));
  const first = solve(g.spec, { px: g.px, py: g.py, gone: g.gone, exited: g.exited }).first;
  g.moveTo(...first);
  const after = JSON.stringify(g.toJSON());
  assert.equal(g.moves, 1);
  assert.ok(g.undo());
  assert.deepEqual([g.px, g.py, g.gone], [makeLevel(5).pieces.map((p) => p.x), makeLevel(5).pieces.map((p) => p.y), g.gone.map(() => false)]);
  assert.equal(g.moves, 1, "the undone move still counts");
  assert.equal(g.undo(), false);
  g.moveTo(...first);
  const h = new Game(makeLevel(5)).load(JSON.parse(JSON.stringify(g.toJSON())));
  assert.deepEqual([h.px, h.py, h.gone, h.exited], [g.px, g.py, g.gone, g.exited]);
  assert.ok(h.undo(), "history comes back with a save");
  assert.throws(() => new Game(makeLevel(30)).load(JSON.parse(after)), "a save of another level doesn't load");
});

test("stars: three at par, two for a few more, one after that", () => {
  const g = new Game({ ...makeLevel(1), par: 6 });
  assert.equal(g.stars(6), 3);
  assert.equal(g.stars(8), 2);
  assert.equal(g.stars(9), 1);
});

test("shapes: every orientation is distinct and starts at 0, 0", () => {
  for (const s of SHAPES) {
    const keys = s.turns.map((t) => JSON.stringify(t));
    assert.equal(new Set(keys).size, keys.length, s.id);
    for (const t of s.turns) assert.equal(Math.min(...t.map((c) => c[0])) + Math.min(...t.map((c) => c[1])), 0);
  }
  assert.deepEqual(SHAPES.map((s) => s.turns.length), [1, 2, 2, 4, 1, 8, 4, 4, 2, 8, 2]);
});

test("pathTo: the way a piece slides, cell by cell, round a stone", () => {
  const spec = prepare(board([{ cells: ONE, colour: 1, x: 0, y: 0 }], [], { stones: [1, 5] }));
  const occ = occupancy(spec, [0], [0], [false]);
  const p = pathTo(spec, occ, 0, 2, 0, 0, 0);
  assert.ok(p && p.length === 7, "down, round the two stones and up again: " + JSON.stringify(p));
  for (let k = 1; k < p.length; k++) assert.equal(Math.abs(p[k][0] - p[k - 1][0]) + Math.abs(p[k][1] - p[k - 1][1]), 1);
  assert.equal(pathTo(spec, occ, 0, 1, 0, 0, 0), null, "never onto a stone");
  assert.ok(reach(spec, occ, 0, 0, 0).list.length === 14);
});

test("every level and daily board can be cleared in its par, no fewer, and every board is sound", () => {
  const check = (lv, name) => {
    const spec = prepare(lv), { cols, rows } = lv;
    // nothing overlaps, nothing stands at its gate already
    const seen = new Set(lv.stones);
    lv.pieces.forEach((p, i) => {
      for (const [cx, cy] of p.cells) {
        const x = p.x + cx, y = p.y + cy;
        assert.ok(x >= 0 && y >= 0 && x < cols && y < rows, `${name}: piece ${i} on the board`);
        assert.ok(!seen.has(y * cols + x), `${name}: cell ${x},${y} used twice`);
        seen.add(y * cols + x);
      }
    });
    const occ = occupancy(spec, lv.pieces.map((p) => p.x), lv.pieces.map((p) => p.y), lv.pieces.map(() => false));
    lv.pieces.forEach((p, i) => assert.equal(exitAt(spec, occ, i, p.x, p.y), -1, `${name}: piece ${i} starts at its gate`));
    const colours = new Set(lv.pieces.map((p) => p.colour));
    for (const g of lv.gates) assert.ok(colours.has(g.colour), `${name}: a gate without pieces`);
    const r = solveLevel(lv, 200000);
    assert.equal(r.moves, lv.par, `${name}: par ${lv.par}, solver ${r.moves}`);
  };
  for (let n = 1; n <= LEVEL_COUNT; n++) check(makeLevel(n), "level " + n);
  DAILIES.forEach((row, k) => check(unpack(row), "daily board " + k));
});

test("the solver's moves, played on the game, clear the tray in par", () => {
  for (const n of [1, 2, 3, 7, 12, 20, 33, 47, 60, 90, 150, 200]) {
    const g = new Game(makeLevel(n));
    for (let guard = 0; g.status === "play" && guard < 60; guard++) {
      const r = solve(g.spec, { px: g.px, py: g.py, gone: g.gone, exited: g.exited });
      assert.ok(r.first, `level ${n}: a move from here`);
      assert.ok(g.moveTo(...r.first), `level ${n}: the move is legal`);
    }
    assert.equal(g.status, "won", `level ${n}`);
    assert.equal(g.moves, g.level.par, `level ${n}: in par`);
  }
});

test("past the list, levels repeat mirrored and recoloured with the same par; the daily changes by date", () => {
  for (const n of [LEVEL_COUNT + 1, LEVEL_COUNT + 37, LEVEL_COUNT * 3]) {
    const lv = makeLevel(n);
    assert.equal(lv.n, n);
    assert.equal(solveLevel(lv, 200000).moves, lv.par, "level " + n);
  }
  const a = dailyLevel("2026-12-17"), b = dailyLevel("2026-12-18");
  assert.notDeepEqual(pack(a), pack(b));
  assert.deepEqual(pack(dailyLevel("2026-12-17")), pack(a), "the same day, the same board");
  assert.equal(solveLevel(a, 200000).moves, a.par);
  // a mirror image is the same puzzle
  const lv = makeLevel(40), m = transform(lv, true, true, [0, 2, 3, 4, 5, 6, 7, 8, 1]);
  assert.equal(solveLevel(m, 200000).moves, lv.par);
});

test("frozen: the first levels and the daily pool (saved stars point at them)", () => {
  const fp = (rows) => hash32(JSON.stringify(rows)).toString(16);
  assert.equal(LEVELS.length, 200);
  assert.equal(DAILIES.length, 60);
  assert.deepEqual([fp(LEVELS.slice(0, 10)), fp(LEVELS.slice(0, 100)), fp(LEVELS), fp(DAILIES)], FROZEN);
});
const FROZEN = ["1a4feb73", "4a5d0a5b", "5d50cf80", "a53b86db"];
