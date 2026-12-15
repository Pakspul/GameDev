// Lasso's rules in Node, no browser: drawing a line (joining, taking back, closing a loop), what a move
// clears, the lasso (every dot of its colour, everything inside, fireflies in the gaps inside), dots
// falling and new ones never of the colour just looped, fireflies flying into squares and staying,
// shuffling when nothing joins, winning and losing, stars, saving and carrying on exactly, the levels
// (won by the autoplayer within their limit) and the frozen fingerprints.
//
//   npm run test:lasso
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/lasso/src/config.js";
import { Game, extendPath, loopStart, enclosed, COLS, N, gapAt } from "../../games/lasso/src/core.js";
import { makeLevel, dailyLevel } from "../../games/lasso/src/levels.js";
import { playOut } from "../../games/lasso/src/bot.js";
import { hash32 } from "../../games/lasso/src/rng.js";

const at = (r, c) => r * COLS + c;
/** A game on a known board: rows of colour digits ("1234…"), fireflies at [r, c] gaps. */
function board(rows, { flies = [], goal = [0, 99, 99, 99, 99, 99], goalFlies = 0, limit = 50, colours = 4, drift = 0 } = {}) {
  const g = new Game({ n: 1, seed: 7, colours, goal, flies: 0, drift, limit, par: 5 });
  rows.forEach((s, r) => [...s].forEach((ch, c) => { g.cells[at(r, c)] = +ch; }));
  g.flies.fill(0);
  for (const [r, c] of flies) g.flies[gapAt(r, c)] = 1;
  g.goalFlies = goalFlies;
  g.events.length = 0;
  return g;
}
// A board with no two neighbours alike except where a test puts them (colours 1–3 in a pattern).
const PLAIN = ["1231231", "2312312", "3123123", "1231231", "2312312", "3123123", "1231231"];
const with4 = (cells) => PLAIN.map((s, r) => [...s].map((ch, c) => (cells.some(([rr, cc]) => rr === r && cc === c) ? "4" : ch)).join(""));

test("a line joins neighbours of one colour, takes back, and closes a loop of four or more", () => {
  const g = board(with4([[0, 0], [0, 1], [1, 0], [1, 1], [0, 2]]));
  let p = extendPath(g.cells, [], at(0, 0));
  assert.deepEqual(p, [at(0, 0)]);
  assert.equal(extendPath(g.cells, p, at(1, 1)), null, "not diagonally");
  assert.equal(extendPath(g.cells, p, at(0, 3)), null, "not far away");
  p = extendPath(g.cells, p, at(0, 1));
  p = extendPath(g.cells, p, at(0, 2));
  assert.equal(p.length, 3);
  assert.deepEqual(extendPath(g.cells, p, at(0, 1)), [at(0, 0), at(0, 1)], "going back takes the last dot off");
  assert.equal(extendPath(g.cells, p, at(1, 2)), null, "not another colour");
  p = [at(0, 0), at(0, 1), at(1, 1), at(1, 0)];
  const closed = extendPath(g.cells, p, at(0, 0));
  assert.equal(loopStart(closed), 0, "back to the first dot closes the loop");
  assert.equal(extendPath(g.cells, closed, at(0, 2)), null, "a closed loop can't grow");
  assert.deepEqual(extendPath(g.cells, closed, at(1, 0)), p, "but it can be taken back");
  assert.equal(extendPath(g.cells, [at(0, 0), at(0, 1)], at(0, 0)).length, 1, "two dots back and forth is not a loop");
});

test("a line clears its dots, counts them, and dots fall with new ones from the top", () => {
  const g = board(with4([[6, 0], [6, 1], [6, 2]]));
  const above = g.cells[at(5, 1)];
  assert.ok(g.move([at(6, 0), at(6, 1), at(6, 2)]));
  assert.equal(g.got[4], 3);
  assert.equal(g.moves, 1);
  assert.equal(g.cells[at(6, 1)], above, "the dot above fell into place");
  assert.ok(g.cells.every((v) => v >= 1 && v <= g.K), "the board is full again");
  const fall = g.events.find((e) => e.type === "fall");
  assert.equal(fall.spawn.length, 3);
  assert.ok(!g.move([at(0, 0), at(0, 2)]), "not neighbours: no move");
  assert.ok(!g.move([at(0, 0)]), "one dot is not a move");
});

test("a loop clears every dot of its colour and everything inside it, fireflies too", () => {
  const ring = [[1, 1], [1, 2], [1, 3], [2, 3], [3, 3], [3, 2], [3, 1], [2, 1]];
  const g = board(with4([...ring, [6, 6]]), { flies: [[1, 1], [2, 2], [4, 4]], goalFlies: 3 });
  const inside = g.cells[at(2, 2)];
  const path = [...ring.map(([r, c]) => at(r, c)), at(1, 1)];
  const res = enclosed(path.slice(0, -1));
  assert.deepEqual(res.cells, [at(2, 2)]);
  assert.deepEqual(res.gaps.sort((a, b) => a - b), [gapAt(1, 1), gapAt(1, 2), gapAt(2, 1), gapAt(2, 2)]);
  assert.ok(g.move(path));
  const ev = g.events.find((e) => e.type === "clear");
  assert.ok(ev.loop);
  assert.equal(g.got[4], 9, "the ring and the far-off dot of its colour");
  assert.equal(g.got[inside], 1, "the dot inside, whatever its colour");
  assert.equal(g.caught, 2, "the two fireflies inside; not the one outside");
  assert.equal(g.flies[gapAt(4, 4)], 1);
});

test("a 2×2 square catches the firefly in its middle, and new dots are never of the looped colour", () => {
  for (let seed = 0; seed < 20; seed++) {
    const g = board(with4([[2, 2], [2, 3], [3, 2], [3, 3]]), { flies: [[2, 2]], goalFlies: 2 });
    g.rand.state = seed;
    assert.ok(g.move([at(2, 2), at(2, 3), at(3, 3), at(3, 2), at(2, 2)]));
    assert.equal(g.caught, 1);
    const fall = g.events.find((e) => e.type === "fall");
    for (const s of fall.spawn) assert.notEqual(g.cells[s.i], 4);
  }
});

test("fireflies fly into a square of one colour within reach, and stay in one", () => {
  // A square of 4s at gap (4, 4); a firefly two gaps away at (4, 2), another already in a square of 1s.
  const rows = with4([[4, 4], [4, 5], [5, 4], [5, 5], [0, 5], [0, 6]]);
  rows[0] = "1123144"; rows[1] = "1131231";
  const g = board(rows, { flies: [[4, 2], [0, 0]], goalFlies: 5 });
  assert.ok(g.lit(gapAt(0, 0)) && g.lit(gapAt(4, 4)));
  g.drift();
  assert.equal(g.flies[gapAt(4, 4)], 1, "flew into the square");
  assert.equal(g.flies[gapAt(4, 2)], 0);
  assert.equal(g.flies[gapAt(0, 0)], 1, "stayed in its square");
  const far = board(with4([[4, 4], [4, 5], [5, 4], [5, 5]]), { flies: [[0, 0]], goalFlies: 5 });
  far.drift();
  assert.equal(far.flies[gapAt(0, 0)], 1, "out of reach, no drift: it stays");
  assert.equal(CONFIG.flyReach, 2);
});

test("when nothing joins any more the dots are mixed up", () => {
  const g = board(PLAIN);
  assert.ok(!g.hasMove());
  g.shuffle(false);
  assert.ok(g.hasMove());
  assert.ok(g.events.some((e) => e.type === "shuffle"));
});

test("collecting everything wins; running out of moves loses; stars count moves against par", () => {
  const g = board(with4([[6, 0], [6, 1]]), { goal: [0, 0, 0, 0, 2, 0], limit: 3 });
  g.move([at(6, 0), at(6, 1)]);
  assert.equal(g.status, "won");
  assert.equal(g.stars(), 3);
  const h = board(with4([[6, 0], [6, 1]]), { goal: [0, 0, 0, 0, 99, 0], limit: 1 });
  h.move([at(6, 0), at(6, 1)]);
  assert.equal(h.status, "lost");
  assert.ok(!h.move([at(6, 0), at(6, 1)]), "no moves after the end");
  const s = board(PLAIN, { limit: 15 });
  s.status = "won";
  s.moves = 5; assert.equal(s.stars(), 3);
  s.moves = 10; assert.equal(s.stars(), 2, "par 5, limit 15: two stars up to 10");
  s.moves = 11; assert.equal(s.stars(), 1);
});

test("a saved game carries on exactly", () => {
  const L = makeLevel(8);
  const a = new Game(L);
  for (let k = 0; k < 3; k++) { a.move(playMove(a)); a.events.length = 0; }
  const b = new Game(L).load(JSON.parse(JSON.stringify(a.toJSON())));
  for (let k = 0; k < 4 && a.status === "play"; k++) {
    const p = playMove(a);
    a.move(p); b.move(p);
    assert.deepEqual([...a.cells], [...b.cells]);
    assert.deepEqual([...a.flies], [...b.flies]);
  }
});
function playMove(g) { for (let i = 0; i < N; i++) { if (i % COLS < COLS - 1 && g.cells[i] === g.cells[i + 1]) return [i, i + 1]; if (i + COLS < N && g.cells[i] === g.cells[i + COLS]) return [i, i + COLS]; } }

test("levels grow, and the autoplayer wins each within its limit (most of the times it tries)", () => {
  let prevFlies = 0;
  for (let n = 1; n <= 40; n++) {
    const L = makeLevel(n);
    assert.ok(L.par >= 1 && L.limit > L.par, `level ${n}: par ${L.par}, limit ${L.limit}`);
    assert.ok(L.limit < CONFIG.levels.botCap, `level ${n} fell back to the cap`);
    assert.ok(L.flies >= prevFlies, "fireflies never get fewer");
    prevFlies = L.flies;
    const g = new Game(L);
    assert.equal(g.fliesOnBoard(), L.flies);
    assert.ok(g.hasMove());
    // the same plays the level was made with: enough of them win within the limit
    let wins = 0;
    for (let k = 0; k < CONFIG.levels.runs; k++) if (playOut(new Game(L), L.limit, hash32("guess", k)).won) wins++;
    assert.ok(wins > CONFIG.levels.limitRun, `level ${n}: the autoplayer won ${wins} of ${CONFIG.levels.runs} within ${L.limit}`);
  }
  assert.equal(makeLevel(1).flies, 0, "level 1 is dots only");
  assert.equal(makeLevel(2).flies, 1, "level 2 brings the first firefly");
});

test("the daily is the same for everyone on a day, and differs between days", () => {
  const a = dailyLevel("2026-12-15"), b = dailyLevel("2026-12-15"), c = dailyLevel("2026-12-16");
  assert.equal(a.seed, b.seed);
  assert.notEqual(a.seed, c.seed);
  assert.ok(a.limit > a.par);
});

test("frozen: the first levels and a daily are the same as when they were made", () => {
  const fp = (L) => hash32(JSON.stringify([L.seed, L.goal, L.flies, L.drift, L.par, L.limit, [...new Game(L).cells], [...new Game(L).flies]]));
  const got = [1, 2, 3, 5, 10, 20, 40].map((n) => fp(makeLevel(n))).concat(fp(dailyLevel("2026-12-15")));
  // Pinned on 15 December 2026. A change here changes levels people may have stars on: only on purpose
  // (see docs/LASSO.md, "Frozen").
  const FROZEN = [2158143745,171145384,1999601747,1585000620,1536148379,1535894362,3674582460,510179309];
  assert.deepEqual(got, FROZEN, "fingerprints changed: " + JSON.stringify(got));
});
