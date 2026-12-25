// Wildpost's rules in Node: routes, strength and paying for it, trails, weather, the camp, huts, parcels, the eagle,
// the end of a race, saving and taking back, and computer players who play by the rules and differ in strength.
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG as C, ANIMALS, START, WEATHER, LEVELS } from "../../games/wildpost/src/config.js";
import { makeMap, spread, dist } from "../../games/wildpost/src/map.js";
import { Game, empty, total } from "../../games/wildpost/src/core.js";
import { think, autoplay } from "../../games/wildpost/src/bot.js";
import { portrait, SIGNS, ink } from "../../games/wildpost/src/animals.js";

const O = { tiles: 5, rivals: 2, level: "normal" };
/** A race where it's this player's turn with these animals in hand, on a given spot. */
function stage(kinds, { seed = 1, at, weather = "clear", o = O } = {}) {
  const g = new Game(seed, o), p = g.me;
  let id = 1000;
  p.hand = kinds.map((k) => ({ id: id++, k }));
  if (at !== undefined) p.at = at;
  g.weather = weather;
  return { g, p, ids: p.hand.map((c) => c.id) };
}
/** The first spot next to another that fits, over many routes. */
function find(fit, seeds = 60) {
  for (let seed = 1; seed <= seeds; seed++) {
    const m = makeMap(seed, 5);
    for (let i = 0; i < m.cells.length; i++) if (m.cells[i].k !== "x") for (const j of m.cells[i].next) if (fit(m.cells[j], m.cells[i], m)) return { seed, from: i, to: j };
  }
  throw new Error("no such spot");
}

test("every length gives a route of so many tiles, the same for the same seed, that nobody can shut", () => {
  for (let n = C.tiles.min; n <= C.tiles.max; n++) for (let seed = 1; seed <= 12; seed++) {
    const m = makeMap(seed, n);
    assert.equal(m.cells.length, n * 19);
    assert.equal(new Set(m.cells.map((c) => c.q + "," + c.r)).size, n * 19, "tiles overlap");
    assert.deepEqual(makeMap(seed, n), m);
    assert.equal(m.start.length, 4); assert.equal(m.finish.length, 3);
    const way = (skip) => { const d = spread(m.cells, m.finish, (c) => (c.k === "x" || c === skip ? Infinity : 1)); return m.start.every((s) => d[s] < Infinity); };
    for (const c of m.cells) if (!"xsf".includes(c.k)) assert.ok(way(c), `seed ${seed}, ${n} tiles: one courier shuts the route`);
    for (const c of m.cells) assert.ok(c.k === "x" ? c.c === 0 : c.c >= 1 && c.c <= 3);
    for (const s of m.start) { const by = m.cells[s].next.map((i) => m.cells[i]); assert.ok(by.every((c) => c.c <= 1) && by.some((c) => c.k === "m" || c.k === "h"), "a hard first step"); }
    assert.ok(m.cells.filter((c) => c.box).length >= n - 1, "too few parcels");
    // Tiles that don't follow each other don't touch.
    m.cells.forEach((c) => c.next.forEach((j) => assert.ok(Math.abs(m.cells[j].tile - c.tile) <= 1)));
  }
});

test("a route is different every time, and winds", () => {
  const seen = new Set();
  for (let s = 1; s <= 40; s++) seen.add(makeMap(s, 6).tiles.map((t) => `${t.q},${t.r}`).join(" "));
  assert.ok(seen.size > 20, `only ${seen.size} different courses`);
});

test("animals of one kind add up, another kind doesn't help, and any-kind does", () => {
  const { seed, from, to } = find((c, a) => c.k === "w" && c.c === 2 && a.k !== "s");
  const go = (kinds) => { const { g, p, ids } = stage(kinds, { seed, at: from }); const e = g.act({ do: "go", cards: ids, path: [to] }); return e && { g, p }; };
  assert.ok(go(["hare", "hare"])); assert.ok(go(["fox"])); assert.ok(go(["hare", "pony"])); assert.ok(go(["sheepdog"]));
  assert.equal(go(["hare"]), null); assert.equal(go(["otter"]), null); assert.equal(go(["squirrel", "squirrel"]), null); assert.equal(go(["hare", "duckling"]), null);
  const { g, p } = go(["badger"]);
  assert.equal(p.at, to); assert.equal(p.pool.w, 1, "what's over is kept");
  assert.equal(p.hand.length, 0); assert.equal(p.used.length, 1);
  g.act({ do: "end", swap: [] });
  assert.equal(total(p.pool), 0, "but not until the next turn"); assert.equal(p.hand.length, C.hand);
});

test("a meadow takes any animal; a peak and an occupied spot nobody", () => {
  const a = find((c, b) => c.k === "m" && b.k !== "s");
  for (const k of ["hare", "duckling", "kid", "squirrel"]) { const { g, ids } = stage([k], { seed: a.seed, at: a.from }); assert.ok(g.act({ do: "go", cards: ids, path: [a.to] }), k); }
  const { g, ids } = stage(["hare"], { seed: a.seed, at: a.from });
  g.players[(g.turn + 1) % 3].at = a.to;
  assert.equal(g.act({ do: "go", cards: ids, path: [a.to] }), null);
  const x = find((c) => c.k === "x"), peak = stage(["elk", "ibex", "sheepdog"], { seed: x.seed, at: x.from });
  assert.equal(peak.g.act({ do: "go", cards: peak.ids, path: [x.to] }), null);
});

test("walking on makes a trail: 1 cheaper for whoever comes after, never below 1", () => {
  const { seed, from, to } = find((c, a) => c.k === "r" && c.c === 3 && a.k !== "s"), { g, ids } = stage(["lynx"], { seed, at: from });
  assert.equal(g.cost(to).c, 3);
  g.act({ do: "go", cards: ids, path: [to] });
  assert.equal(g.cost(to).c, 2);
  const one = find((c) => c.k === "r" && c.c === 1), h = new Game(one.seed, O);
  h.trod[one.to] = 1;
  assert.equal(h.cost(one.to).c, 1);
});

test("the weather: frost, and one more for water, rock or woods; it changes every two rounds as forecast", () => {
  const g = new Game(3, O), of = (k) => g.map.cells.findIndex((c) => c.k === k && c.c === 2);
  for (const [w, k] of [["rain", "a"], ["wind", "r"], ["fog", "w"]]) for (const t of ["w", "a", "r"]) assert.equal(g.cost(of(t), w).c, t === k ? 3 : 2);
  assert.deepEqual(g.cost(of("a"), "frost"), { k: "m", c: 1 });
  const { g: s, p, ids } = stage(["hare"], { weather: "sun" });
  s.act({ do: "forage", cards: ids });
  assert.equal(p.berries, 2);
  const h = new Game(4, O);
  let next = h.next, round = 1, changes = 0;
  while (!h.over && round < 9) { const e = h.act(think(h)); if (e.round) { round = e.round; if ((round - 1) % C.weatherEvery === 0) { assert.equal(h.weather, next); next = h.next; changes++; } else assert.equal(e.weather, undefined); } }
  assert.ok(changes >= 2);
  for (const w in WEATHER) assert.ok(SIGNS[w], w);
});

test("the camp: one a turn, for berries, into the resting pile; the first is cheaper and leaves after the round", () => {
  const { g, p } = stage(["hare"]);
  const k = g.camp[1], n = g.whole(p);
  assert.equal(g.act({ do: "join", slot: 1 }), null, "no berries");
  assert.equal(g.price(1), ANIMALS[k].cost); assert.equal(g.price(0), Math.max(1, ANIMALS[g.camp[0]].cost - 1));
  p.berries = 20;
  assert.ok(g.act({ do: "join", slot: 1 }));
  assert.equal(p.berries, 20 - ANIMALS[k].cost); assert.equal(p.pile.at(-1).k, k); assert.equal(g.whole(p), n + 1);
  assert.equal(g.act({ do: "join", slot: 0 }), null, "a second one");
  g.act({ do: "end", swap: [] });
  assert.equal(g.camp.length, C.camp); assert.equal(p.berries, C.pouch, "the pouch holds only so many");
  const first = g.camp[0];
  let e; do e = g.act({ do: "end", swap: [] }); while (!e.round);
  assert.equal(e.left, first); assert.equal(g.camp.length, C.camp);
});

test("a hut gives one rest per courier, a rest sends an animal home, and a team never gets too small", () => {
  const { seed, from, to } = find((c, a) => c.k === "h" && a.k !== "s"), { g, p, ids } = stage(["hare", "hare", "hare"], { seed, at: from });
  assert.equal(g.act({ do: "rest", card: ids[1] }), null, "without a rest");
  assert.deepEqual(g.act({ do: "go", cards: [ids[0]], path: [to] }).found.filter((f) => f === "hut"), ["hut"]);
  const n = g.whole(p);
  assert.ok(g.act({ do: "rest", card: ids[1] })); assert.equal(g.whole(p), n - 1); assert.equal(p.rests, 0);
  p.at = from;
  g.act({ do: "go", cards: [ids[2]], path: [to] });
  assert.equal(p.rests, 0, "the same hut twice");
  const s = stage(["hare"]); s.p.rests = 9; s.p.deck.length = C.smallest - 1; s.p.pile = [];
  assert.equal(s.g.act({ do: "rest", card: s.ids[0] }), null);
});

test("parcels are for whoever gets there first, for one use", () => {
  const { seed, from, to } = find((c, a) => c.box && a.k !== "x"), { g, p, ids } = stage(["elk", "swan", "ibex"], { seed, at: from }), box = g.boxes.get(to);
  assert.deepEqual(g.act({ do: "go", cards: ids, path: [to] }).found, [box]);
  assert.ok(!g.boxes.has(to)); assert.deepEqual(p.boxes, [box]); assert.equal(p.opened, 1);
  p.boxes = ["jam", "whistle", "rope", "leave"]; p.berries = 0; p.pool = empty();
  const n = p.hand.length;
  for (let i = 0; i < 4; i++) assert.ok(g.act({ do: "open", n: 0 }));
  assert.deepEqual([p.berries, p.hand.length - n, p.pool.y, p.rests, p.boxes.length], [3, 2, 2, 1, 0]);
  assert.equal(g.act({ do: "open", n: 0 }), null);
});

test("clever animals draw; the eagle flies over anything, once", () => {
  const { g, p, ids } = stage(["magpie", "owl"]);
  assert.equal(g.act({ do: "go", cards: [ids[0]], path: [g.map.cells[p.at].next[0]] }), null, "a magpie doesn't pull");
  g.act({ do: "clever", card: ids[0] }); assert.equal(p.hand.length, 3);
  g.act({ do: "clever", card: ids[1] }); assert.equal(p.hand.length, 3); assert.equal(p.rests, 1);
  const { seed, from } = find((c, a) => c.k === "x" && a.k !== "s"), e = stage(["eagle", "hare", "hare"], { seed, at: from }), n = e.g.whole(e.p), to = e.g.flights(e.p);
  assert.ok(to.length && to.every((i) => e.g.map.cells[i].k !== "x" && dist(e.g.map.cells[i], e.g.map.cells[from]) <= 2));
  assert.ok(e.g.act({ do: "fly", card: e.ids[0], to: to[0] }));
  assert.equal(e.p.at, to[0]); assert.equal(e.g.whole(e.p), n - 1);
});

test("plans: every lit spot can really be reached, with no animal too many", () => {
  let n = 0;
  for (let seed = 1; seed <= 12; seed++) {
    const g = autoplay(new Game(seed, O), 25);
    while (!g.over && g.log.at(-1).do !== "end") g.act(think(g)); // somebody's turn has just begun
    if (g.over) continue;
    const saved = JSON.stringify(g.toJSON());
    for (const [i, plan] of g.plans(g.me)) {
      const h = Game.load(JSON.parse(saved)), p = h.me;
      assert.ok(h.act({ do: "go", cards: plan.cards, path: plan.path }), "a plan that isn't allowed");
      assert.equal(p.at, i); n++;
      if (n % 4 || plan.cards.length < 2) continue;
      for (const c of plan.cards) { const f = Game.load(JSON.parse(saved)); assert.equal(f.reach(f.me, f.strength(f.me, f.me.hand.filter((x) => plan.cards.includes(x.id) && x.id !== c))).has(i), false, "one animal too many"); }
    }
  }
  assert.ok(n > 80, `${n} plans`);
});

test("moves that make no sense are refused and change nothing", () => {
  const g = new Game(1, O), was = JSON.stringify([g.players, g.log]), id = g.me.hand[0].id;
  for (const m of [null, {}, { do: "dance" }, { do: "go", cards: [id], path: [] }, { do: "go", cards: [id, id], path: [0] }, { do: "go", cards: [999], path: [0] }, { do: "forage", cards: [] }, { do: "forage", cards: [id, id] }, { do: "fly", card: id, to: 0 }, { do: "clever", card: id }, { do: "join", slot: 9 }, { do: "open", n: 0 }, { do: "end", swap: [999] }]) assert.equal(g.act(m), null, JSON.stringify(m));
  assert.equal(JSON.stringify([g.players, g.log]), was);
});

test("the race ends when everybody has had as many turns, and the first one there wins", () => {
  for (let seed = 1; seed <= 25; seed++) {
    const g = new Game(seed, { tiles: 4, rivals: 1 + (seed % 3), level: "hard" }), turns = g.players.map(() => 0);
    while (!g.over) { const m = think(g), e = g.act(m); assert.ok(e, JSON.stringify(m)); if (e.do === "end" || e.ended) turns[e.by]++; }
    assert.equal(new Set(turns).size, 1, "not as many turns: " + turns);
    const w = g.players[g.winner];
    assert.equal(w.there, g.round); assert.ok(g.players.every((p) => !p.there || p.opened <= w.opened));
    assert.equal(g.act({ do: "end", swap: [] }), null, "goes on after the end");
    for (const p of g.players) { const all = [...p.deck, ...p.hand, ...p.used, ...p.pile]; assert.equal(new Set(all.map((c) => c.id)).size, all.length); assert.ok(all.length >= C.smallest); }
  }
});

test("a race is saved as its moves and comes back the same; broken saves give null", () => {
  for (const moves of [0, 7, 30, 1000]) {
    const g = autoplay(new Game(9, O), moves), h = Game.load(JSON.parse(JSON.stringify(g.toJSON())));
    assert.deepEqual(JSON.parse(JSON.stringify([h.players, h.camp, h.weather, h.round, h.turn, h.winner, h.log])), JSON.parse(JSON.stringify([g.players, g.camp, g.weather, g.round, g.turn, g.winner, g.log])));
  }
  for (const s of [null, {}, { v: 2 }, { v: 1, seed: 1 }, { v: 1, seed: 1, o: O, log: [{ do: "join", slot: 0 }] }]) assert.equal(Game.load(s), null);
});

test("a move can be taken back, but not once an animal was drawn or the turn is over", () => {
  const g = new Game(2, O), was = JSON.stringify(g.players);
  assert.equal(g.canUndo, false);
  g.act({ do: "forage", cards: [g.me.hand[0].id] });
  assert.ok(g.canUndo && g.undo()); assert.equal(JSON.stringify(g.players), was);
  g.act({ do: "end", swap: [] });
  assert.equal(g.canUndo, false);
  const s = stage(["magpie"]);
  s.g.act({ do: "clever", card: s.ids[0] });
  assert.equal(s.g.canUndo, false);
});

test("every animal has a portrait, an ink and a number of them; the first team is weak in everything", () => {
  for (const k in ANIMALS) { assert.ok(portrait(k).startsWith("<svg")); assert.ok(["w", "a", "r", "y", "m", "clever"].includes(ink(k))); assert.ok(START.includes(k) || (ANIMALS[k].n && ANIMALS[k].cost)); }
  assert.ok(START.every((k) => Object.values(ANIMALS[k].pull)[0] === 1));
});

test("harder computer players win more often, and all races finish", () => {
  const wins = {};
  for (const level of LEVELS) {
    let w = 0;
    for (let s = 1; s <= 60; s++) { const g = new Game(s, { tiles: 4, rivals: 1, level: "normal" }); while (!g.over) { g.o.level = g.turn === 0 ? level : "normal"; g.act(think(g)); } w += g.winner === 0; assert.ok(g.round < C.rounds); }
    wins[level] = w;
  }
  assert.ok(wins.easy < 20 && wins.hard > wins.easy + 15 && wins.hard >= wins.normal, JSON.stringify(wins));
});
