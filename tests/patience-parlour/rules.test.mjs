// Patience Parlour's rules in Node, no browser: the decks, every variant's deal and moves, automatic moves,
// undo, saving and replaying, the dailies, and the deal lists: the first deals of every list are won again by
// the solver within the list's budget, and their solutions replay to a win as player moves. Fingerprints of
// the first deals catch a change to the frozen randomness or dealing.
//
//   npm run test:patience-parlour
import test from "node:test";
import assert from "node:assert/strict";
import { deck, suit, rank, card, shuffled } from "../../games/patience-parlour/src/cards.js";
import { hash32 } from "../../games/patience-parlour/src/rng.js";
import { solve } from "../../games/patience-parlour/src/solver.js";
import { VARIANTS, ORDER, CHOICES, Table, listKey, dealSeed, dealCount, dailyDeal } from "../../games/patience-parlour/src/table.js";
import { DEALS } from "../../games/patience-parlour/src/deals.js";
import { LISTS } from "../../scripts/patience-deals.mjs";
import * as K from "../../games/patience-parlour/src/variants/klondike.js";
import * as F from "../../games/patience-parlour/src/variants/freecell.js";
import * as S from "../../games/patience-parlour/src/variants/spider.js";
import * as P from "../../games/patience-parlour/src/variants/pyramid.js";
import * as T from "../../games/patience-parlour/src/variants/tripeaks.js";

const C = (r, su) => card(su, r); // C(7, 1): seven of hearts
const SP = 0, HE = 1, DI = 2, CL = 3;

test("decks: one deck is 52 different cards; Spider's are 104 with the right suits", () => {
  const d = deck();
  assert.equal(new Set(d).size, 52);
  assert.deepEqual([0, 1, 2, 3].map((s) => d.filter((c) => suit(c) === s).length), [13, 13, 13, 13]);
  for (const [suits, copies, n] of [[[0], 8, 1], [[0, 1], 4, 2], [[0, 1, 2, 3], 2, 4]]) {
    const x = deck(suits, copies);
    assert.equal(x.length, 104);
    assert.equal(new Set(x).size, 104, "every card has an id of its own");
    assert.equal(new Set(x.map(suit)).size, n);
    for (let r = 1; r <= 13; r++) assert.equal(x.filter((c) => rank(c) === r).length, 8);
  }
  assert.deepEqual(shuffled(d, 7), shuffled(d, 7), "the same seed shuffles the same");
  assert.notDeepEqual(shuffled(d, 7), shuffled(d, 8));
});

test("every variant deals the right cards to the right places", () => {
  const k = K.deal(1, "1");
  assert.deepEqual(k.t.map((c) => c.length), [1, 2, 3, 4, 5, 6, 7]);
  assert.deepEqual(k.d, [0, 1, 2, 3, 4, 5, 6], "only the top card of each column is face up");
  assert.equal(k.s.length, 24);
  assert.equal(new Set([...k.t.flat(), ...k.s]).size, 52);
  const f = F.deal(1);
  assert.deepEqual(f.t.map((c) => c.length), [7, 7, 7, 7, 6, 6, 6, 6]);
  for (const o of ["1", "2", "4"]) {
    const s = S.deal(1, o);
    assert.deepEqual(s.t.map((c) => c.length), [6, 6, 6, 6, 5, 5, 5, 5, 5, 5]);
    assert.equal(s.s.length, 50);
    assert.equal(new Set([...s.t.flat(), ...s.s]).size, 104);
    assert.equal(s.suits, +o);
  }
  const p = P.deal(1);
  assert.equal(p.p.length, 28); assert.equal(p.s.length, 24);
  const t = T.deal(1);
  assert.equal(t.p.length, 28); assert.equal(t.w.length, 1); assert.equal(t.s.length, 23);
  assert.equal(T.view(t).filter((x) => x.id[0] === "p" && x.up === 0).length, 10, "only TriPeaks' bottom row is face up");
});

test("Klondike: alternate colours down, kings into empty columns, the card below turns up", () => {
  const s = K.deal(1, "1");
  s.t = [[C(9, CL), C(8, HE)], [C(7, SP)], [], [C(7, DI)], [C(13, HE)], [], []];
  s.d = [1, 0, 0, 0, 0, 0, 0];
  assert.ok(K.legal(s, { k: "mv", f: "t1", i: 0, t: "t0" }), "black 7 on red 8");
  assert.ok(!K.legal(s, { k: "mv", f: "t3", i: 0, t: "t0" }), "red 7 not on red 8");
  assert.ok(!K.legal(s, { k: "mv", f: "t1", i: 0, t: "t2" }), "only a king into an empty column");
  assert.ok(K.legal(s, { k: "mv", f: "t4", i: 0, t: "t2" }));
  assert.ok(!K.legal(s, { k: "mv", f: "t0", i: 0, t: "t2" }), "a face-down card doesn't move");
  K.apply(s, { k: "mv", f: "t1", i: 0, t: "t0" });
  assert.deepEqual(s.t[0], [C(9, CL), C(8, HE), C(7, SP)]);
  s.t[6] = [C(9, SP)];
  K.apply(s, { k: "mv", f: "t0", i: 1, t: "t6" });
  assert.deepEqual(s.t[6], [C(9, SP), C(8, HE), C(7, SP)], "a run moves as a whole");
  assert.equal(s.d[0], 0, "the 9 of clubs turned face up");
});

test("Klondike: foundations by suit from the ace; draw one or three; through the stock again", () => {
  const s = K.deal(1, "3");
  s.t = [[C(1, HE)], [C(2, HE)], [C(3, SP)], [], [], [], []]; s.d = [0, 0, 0, 0, 0, 0, 0];
  assert.ok(!K.legal(s, { k: "mv", f: "t1", i: 0, t: "f1" }), "a 2 needs its ace first");
  K.apply(s, { k: "mv", f: "t0", i: 0, t: "f1" });
  assert.ok(K.legal(s, { k: "mv", f: "t1", i: 0, t: "f1" }));
  assert.ok(!K.legal(s, { k: "mv", f: "t2", i: 0, t: "f1" }), "wrong suit");
  s.s = [C(5, CL), C(6, CL), C(7, CL), C(8, CL)]; s.w = [];
  K.apply(s, { k: "draw" });
  assert.deepEqual(s.w, [C(8, CL), C(7, CL), C(6, CL)], "three at a time, the last one on top");
  K.apply(s, { k: "draw" });
  assert.deepEqual(s.s, []);
  K.apply(s, { k: "draw" });
  assert.equal(s.pass, 1);
  assert.deepEqual(s.s, [C(5, CL), C(6, CL), C(7, CL), C(8, CL)], "the waste goes back in the same order");
  // The solver's shortcut: every card the stock can bring up.
  const tal = K.talon(s).map((x) => x.c);
  assert.ok(tal.includes(C(6, CL)) && tal.includes(C(5, CL)));
});

test("Klondike: tap sends a card to its foundation first, then to a column", () => {
  const s = K.deal(1, "1");
  s.t = [[C(1, SP)], [C(8, HE)], [C(9, CL)], [C(13, DI)], [], [], []]; s.d = [0, 0, 0, 0, 0, 0, 0];
  assert.deepEqual(K.tap(s, "t0", 0), { k: "mv", f: "t0", i: 0, t: "f0" });
  assert.deepEqual(K.tap(s, "t1", 0), { k: "mv", f: "t1", i: 0, t: "t2" });
  assert.equal(K.tap(s, "t3", 0), null, "a king at the bottom stays put");
  assert.deepEqual(K.tap(s, "s", 0), { k: "draw" });
});

test("FreeCell: free cells, runs as big as the free space allows, safe cards go up by themselves", () => {
  const s = F.deal(1);
  s.t = [[C(10, SP), C(9, HE), C(8, CL), C(7, DI)], [C(11, HE)], [C(5, SP)], [C(4, CL)], [C(12, CL)], [C(12, SP)], [C(13, HE)], [C(13, DI)]];
  s.c = [C(2, CL), -1, -1, C(3, CL)];
  assert.equal(F.capacity(s, false), 3, "two free cells, no empty column: 3 cards");
  assert.ok(F.legal(s, { k: "mv", f: "t0", i: 1, t: "t4" }) === false, "9♥ doesn't go on Q♣");
  assert.ok(F.legal(s, { k: "mv", f: "t0", i: 0, t: "t1" }) === false, "four cards are too many");
  s.c[3] = -1;
  assert.equal(F.capacity(s, false), 4);
  assert.ok(F.legal(s, { k: "mv", f: "t0", i: 0, t: "t1" }), "with three free cells they fit");
  s.t[2] = []; s.t[3] = [];
  assert.equal(F.capacity(s, false), 4 * 4, "each empty column doubles it");
  assert.equal(F.capacity(s, true), 4 * 2, "but not the one moved into");
  // Autos: the A♠ goes up at once when dealt on top.
  const t = new Table("freecell", "", 1);
  assert.ok(t.s.t.every((c) => !c.length || rank(c[c.length - 1]) > 2 || F.safe(t.s) === null));
});

test("Spider: only one-suit runs move; a full run leaves; no deal onto an empty column", () => {
  const s = S.deal(1, "2");
  const run = [];
  for (let r = 13; r >= 2; r--) run.push(C(r, SP));
  s.t = [run.slice(), [C(1, SP)], [C(9, HE), C(8, SP)], [C(9, SP)], [C(10, HE)], [C(3, HE)], [C(4, HE)], [C(5, HE)], [C(6, HE)], [C(7, HE)]];
  s.d = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
  assert.ok(S.legal(s, { k: "mv", f: "t2", i: 1, t: "t3" }), "8♠ on 9♠");
  assert.ok(!S.legal(s, { k: "mv", f: "t2", i: 0, t: "t4" }), "9♥ 8♠ is mixed: it doesn't move as one");
  assert.ok(S.legal(s, { k: "mv", f: "t1", i: 0, t: "t0" }), "A♠ on 2♠");
  S.apply(s, { k: "mv", f: "t1", i: 0, t: "t0" });
  assert.equal(s.done.length, 1, "K to A of spades left the table");
  assert.equal(s.t[0].length, 0);
  assert.ok(!S.legal(s, { k: "deal" }), "two empty columns: no deal");
  assert.equal(S.dealBlocked(s), "empty");
});

test("Pyramid: pairs that make 13, kings alone, only uncovered cards, three times through the stock", () => {
  const s = P.deal(1);
  assert.ok(!P.free(s, 0) && P.free(s, 27), "the top is covered, the bottom row is free");
  s.p = Array(28).fill(-1); s.p[21] = C(6, SP); s.p[22] = C(7, HE); s.p[15] = C(13, CL); s.p[0] = C(4, DI);
  assert.ok(!P.legal(s, { k: "king", a: "p15" }), "a king under cards waits");
  assert.ok(P.legal(s, { k: "pair", a: "p21", b: "p22" }), "6 + 7");
  P.apply(s, { k: "pair", a: "p21", b: "p22" });
  assert.ok(P.legal(s, { k: "king", a: "p15" }));
  s.s = [C(9, HE)]; s.w = [];
  P.apply(s, { k: "draw" });
  P.apply(s, { k: "king", a: "p15" });
  assert.ok(P.legal(s, { k: "pair", a: "w", b: "p0" }), "9 from the waste + 4");
  // Passes.
  const q = P.deal(2);
  q.s = []; q.w = [C(2, SP)];
  for (let k = 0; k < P.PASSES - 1; k++) { assert.ok(P.legal(q, { k: "draw" })); P.apply(q, { k: "draw" }); P.apply(q, { k: "draw" }); }
  assert.ok(!P.legal(q, { k: "draw" }), "after the last pass the stock is done");
});

test("TriPeaks: one up or down (king and ace too), cards turn up, a draw ends the chain", () => {
  const s = T.deal(1);
  s.w = [C(13, SP)];
  s.p[18] = C(1, HE); s.p[19] = C(12, CL);
  assert.ok(T.legal(s, { k: "play", a: "p18" }), "ace on king");
  assert.ok(T.legal(s, { k: "play", a: "p19" }), "queen on king");
  assert.ok(!T.legal(s, { k: "play", a: "p9" }), "a covered card waits");
  T.apply(s, { k: "play", a: "p19" });
  assert.equal(s.chain, 1);
  s.p[18] = C(11, DI);
  T.apply(s, { k: "play", a: "p18" });
  assert.equal(s.chain, 2);
  assert.equal(s.score, T.SCORE.card * 2 + T.SCORE.chain);
  assert.ok(T.free(s, 9), "both cards on it are gone: it turns up");
  T.apply(s, { k: "draw" });
  assert.equal(s.chain, 0);
  assert.equal(s.best, 2);
});

test("a table: undo puts back exactly, a saved game replays exactly", () => {
  for (const v of ORDER) for (const o of CHOICES[v]) {
    if (!DEALS[listKey(v, o)]) continue;
    const t = new Table(v, o, 3);
    const start = JSON.parse(JSON.stringify(t.s));
    let played = 0;
    for (let k = 0; k < 12; k++) { const m = t.V.next(t.s)[0]; if (!m || m.d) break; t.play(m); played++; }
    const mid = JSON.parse(JSON.stringify(t.s));
    const back = Table.load(JSON.parse(JSON.stringify(t.toJSON())));
    assert.deepEqual(JSON.parse(JSON.stringify(back.s)), mid, `${v}${o}: replayed from the save`);
    for (let k = 0; k < played; k++) t.undo();
    assert.deepEqual(JSON.parse(JSON.stringify(t.s)), start, `${v}${o}: undone to the deal`);
    assert.ok(!t.canUndo());
  }
});

test("every deal list is as long as asked, and its first deals are won again by the solver", () => {
  for (const key of Object.keys(LISTS)) {
    const L = DEALS[key];
    assert.ok(L, "a list for " + key);
    assert.equal(L.k.length, LISTS[key].count, key + " length");
    assert.equal(L.budget, LISTS[key].budget, key + " budget");
    const [v, o = ""] = key.split("-");
    const V = VARIANTS[v];
    for (let n = 1; n <= (key === "spider-4" ? 1 : 3); n++) {
      const t = new Table(v, o, n);
      const r = solve(V, V.deal(dealSeed(v, o, n), o), L.budget);
      assert.ok(r.ok, `${key} deal ${n} is won by the solver`);
      // ...and the solution replays as a player's moves (Klondike's stock shortcut as draws).
      for (const m of r.moves) {
        if (m.d) for (let k = 0; k < m.d; k++) assert.ok(t.play({ k: "draw" }), "draw");
        const mm = { ...m }; delete mm.d;
        if (t.V.autos && !t.legal(mm)) continue; // FreeCell already sent it up by itself
        assert.ok(t.play(mm), `${key} deal ${n}: ${JSON.stringify(mm)}`);
      }
      assert.ok(t.won, `${key} deal ${n} won by replaying`);
    }
  }
});

test("deal numbers past the end of a list wrap around; the daily is the same for a date and in range", () => {
  assert.equal(dealSeed("klondike", "1", 1), dealSeed("klondike", "1", dealCount("klondike", "1") + 1));
  for (const v of ORDER) {
    const a = dailyDeal(v, "2026-12-12"), b = dailyDeal(v, "2026-12-12");
    assert.equal(a, b);
    assert.ok(a >= 1 && a <= 500);
  }
  assert.notEqual(dailyDeal("klondike", "2026-12-12"), dailyDeal("klondike", "2026-12-13"));
});

test("FROZEN: the first deal of every list and the randomness stay the same", () => {
  const fp = (v, o) => hash32(JSON.stringify(VARIANTS[v].deal(dealSeed(v, o, 1), o))) % 1000000;
  assert.equal(hash32("patience", "klondike-1", 1, 0), 3583742191, "hash32");
  const got = {};
  for (const key of Object.keys(LISTS)) { const [v, o = ""] = key.split("-"); got[key] = fp(v, o); }
  assert.deepEqual(got, FINGERPRINTS);
});
const FINGERPRINTS = { "klondike-1": 517915, "klondike-3": 78591, freecell: 581758, "spider-1": 864108, "spider-2": 465813, "spider-4": 420462, pyramid: 371384, tripeaks: 988479 };
