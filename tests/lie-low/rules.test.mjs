// Lie Low's rules in Node: the country, what each move costs and gives away, hunters who never cheat,
// false trails, being cornered, the boat, saving, and escapes that a careful player can win.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CONFIG as C, LEVELS, LAST, ANNOUNCE, dayOf } from "../../games/lie-low/src/config.js";
import { makeMap, railPath, drive } from "../../games/lie-low/src/map.js";
import { believe, plan } from "../../games/lie-low/src/hunters.js";
import { Game } from "../../games/lie-low/src/core.js";
import { autoplay, moves } from "../../games/lie-low/src/bot.js";

const near = (a, b, e = 1e-9) => Math.abs(a - b) < e;
const top = (b) => b.indexOf(Math.max(...b));

test("200 countries: every town reachable, stations joined by rail, enough machines and friends, the sea far away", () => {
  for (let s = 0; s < 200; s++) {
    const m = makeMap(s);
    assert.equal(m.towns.length, C.map.towns);
    assert.ok(m.steps[m.start].every((d) => d < Infinity), `seed ${s}: a town can't be reached`);
    assert.equal(new Set(m.towns.map((t) => t.name)).size, m.towns.length, `seed ${s}: two towns with one name`);
    const st = m.towns.filter((t) => t.station);
    for (const a of st) assert.ok(railPath(m, st[0].id, a.id), `seed ${s}: station without a line`);
    assert.ok(m.sea[m.start] >= 3 && m.towns[m.start].station && m.hq !== m.start);
    assert.ok(m.towns.filter((t) => t.friend).length >= 4);
    assert.ok(!m.towns.some((t) => ["Beverwijk", "Zandvoort", "Oosterbeek", "Roermond"].includes(t.name)), "a real place");
    for (const h of m.harbours) assert.ok(m.towns[h].machine, "every harbour has a cash machine, so it can be a false trail");
    for (let i = 0; i < m.towns.length; i++) for (let j = 0; j < i; j++) assert.ok(Math.hypot(m.towns[i].x - m.towns[j].x, m.towns[i].y - m.towns[j].y) > 8, `seed ${s}: towns too close to tap`);
  }
  assert.deepEqual(makeMap(5).towns.map((t) => [t.x, t.y, t.name]), makeMap(5).towns.map((t) => [t.x, t.y, t.name]));
});

test("cars drive the shortest way, two roads at most", () => {
  const m = makeMap(3), far = m.steps[m.hq].findIndex((d) => d === 5), p = drive(m, m.hq, far, 2);
  assert.equal(p.length, 3);
  assert.equal(m.steps[p[2]][far], 3);
  assert.deepEqual(drive(m, 4, 4, 2), [4]);
});

test("each move costs what it says and leaves the right trace", () => {
  const g = new Game(11), m = g.map, a = m.start, b = m.next[a][0];
  assert.ok(g.act({ do: "cash" }));
  assert.equal(g.cash, C.cash.start + C.cash.machine);
  assert.equal(g.slot, 0, "the cash machine takes no time");
  assert.equal(g.why({ do: "cash" }), "cashDone");
  assert.ok(g.act({ do: "bike", to: b }));
  assert.equal(g.town, b); assert.equal(g.slot, 1); assert.equal(g.energy, C.energy.max - C.energy.bike);
  assert.deepEqual(g.traces.filter((t) => !t.hidden).map((t) => [t.kind, t.town, t.known]), [["card", a, 1]], "cycling leaves nothing");
  assert.equal(g.why({ do: "bike", to: m.steps[b].findIndex((d) => d === 3) }), "far");
});

test("a train ticket: paid to its end, you may get off early, the cameras only know the ticket, no trains at night", () => {
  let g, p;
  for (let s = 0; ; s++) { g = new Game(s); const end = g.map.towns.find((t) => t.station && t.id !== g.town && railPath(g.map, g.town, t.id).length === 4); if (end) { p = railPath(g.map, g.town, end.id); break; } }
  assert.ok(g.act({ do: "train", to: p[3], off: p[1] }));
  assert.equal(g.town, p[1]);
  assert.equal(g.cash, C.cash.start - 3 * C.cash.hop);
  const tr = g.traces.find((t) => t.kind === "camera");
  assert.deepEqual([tr.town, tr.stops], [p[0], p.slice(1)]);
  const b = believe(g.map, g.clues(), 0).b;
  assert.equal(top(b), p[3], "they expect you where the ticket says");
  assert.ok(b[p[1]] > 0.1 && b[p[1]] < 0.3, "but don't forget the stops before it");
  g.slot = 3; g.town = p[0];
  assert.equal(g.why({ do: "train", to: p[1] }), "nightTrain");
});

test("beliefs always add up to one, spread while there's no news, and jump to a certain clue", () => {
  const m = makeMap(2);
  for (let t = 0; t <= LAST; t++) assert.ok(near(believe(m, [], t).b.reduce((a, x) => a + x, 0), 1));
  assert.ok(Math.max(...believe(m, [], 2).b) > Math.max(...believe(m, [], 10).b), "a trail goes cold");
  const at = m.steps[m.start].findIndex((d) => d === 3), b = believe(m, [{ kind: "friend", town: at, t: 6 }], 6).b;
  assert.ok(b[at] > 0.95);
});

test("a false trail convinces where you could have been, and not where you couldn't", () => {
  const m = makeMap(2), d = (n) => m.towns.findIndex((t) => t.machine && m.steps[m.start][t.id] === n);
  const ok = believe(m, [{ kind: "card", town: d(2), t: 3 }], 3), no = believe(m, [{ kind: "card", town: d(4), t: 1 }], 1);
  assert.equal(top(ok.b), d(2)); assert.ok(ok.b[d(2)] > 0.6); assert.equal(ok.seen.length, 0);
  assert.equal(no.seen.length, 1, "seen through"); assert.ok(no.b[d(4)] < 0.05);
  // After a trick they saw through, the same card says less.
  const again = believe(m, [{ kind: "card", town: d(4), t: 1 }, { kind: "card", town: d(2), t: 3 }], 3);
  assert.ok(again.b[d(2)] < ok.b[d(2)] - 0.05);
});

test("the hunters never cheat: they get clues only, and a trick looks exactly like the real thing", () => {
  const src = readFileSync(new URL("../../games/lie-low/src/hunters.js", import.meta.url), "utf8");
  assert.ok(!/core\.js|\.fake/.test(src), "hunters.js must not see the game");
  const g = autoplay(new Game(1003, "normal"));
  assert.ok(g.traces.some((t) => t.fake), "this escape should have a false trail");
  for (const c of g.clues(99)) assert.deepEqual(Object.keys(c).filter((k) => !["kind", "town", "t", "stops"].includes(k)), []);
  // Two players who left the same traces are hunted in the same way, wherever they really are.
  const a = new Game(20), b = new Game(20), n = a.map.next[a.town].filter((x) => !a.map.towns[x].station);
  assert.ok(n.length >= 1);
  a.act({ do: "bike", to: n[0] }); b.act({ do: "lie" });
  assert.deepEqual(a.history[0].belief, b.history[0].belief);
});

test("a team with a lead commits to it until something new comes in; without one it drives slowly", () => {
  const m = makeMap(4), far = m.steps[m.hq].findIndex((d) => d === 5), b = m.towns.map((_, i) => (i === far ? 0.9 : 0.1 / 23));
  const [o] = plan(m, b, [{ at: m.hq }], 2, true);
  assert.deepEqual([o.target, o.lead, o.path.length], [far, true, 3]);
  const flat = m.towns.map(() => 1 / 24), at = o.path[2];
  assert.equal(plan(m, flat, [{ at, order: far }], 2, false)[0].target, far);
  const cold = plan(m, flat, [{ at }], 2, false)[0];
  assert.ok(cold.cold && cold.path.length <= 2);
  assert.deepEqual(plan(m, b, [{ at: 5, busy: true }], 2, true)[0].path, [5]);
});

/** A game with a team in your town. */
function cornered(seed, tweak = () => {}) {
  const g = new Game(seed);
  g.act({ do: "lie" }); g.act({ do: "lie" });
  g.teams[0].at = g.town; g.teams[0].order = null; tweak(g);
  for (let k = 0; k < 6 && g.status === "play"; k++) { g.teams[0].at = g.town; g.teams[0].order = g.town; g.act({ do: "lie" }); }
  assert.equal(g.status, "cornered");
  return g;
}

test("cornered: the back door costs energy and tells them, a paid lie works once, hiding depends on how sure they are", () => {
  let g = cornered(30, (x) => { x.energy = 10; });
  const at = g.town, to = g.exits().back.to;
  assert.ok(!g.act({ do: "lie" }), "nothing else first");
  g.energy = 9;
  assert.ok(g.escape("back"));
  assert.equal(g.town, to); assert.equal(g.energy <= 5, true); assert.ok(g.map.next[at].includes(to));
  assert.ok(g.traces.some((t) => t.kind === "fled" && t.town === at)); assert.ok(g.teams[0].busy);

  g = cornered(31); g.cash = 50;
  assert.ok(g.escape("bluff")); assert.equal(g.status, "play"); assert.ok(g.bluffed);
  g.status = "cornered"; g.cornered = { team: 0, sure: 0.05, slot: g.slot };
  assert.equal(g.exits().bluff.why, "bluffDone"); assert.ok(!g.escape("bluff"));
  const low = g.exits().hide.chance; g.cornered.sure = 0.6;
  assert.ok(low >= 0.85 && g.exits().hide.chance <= 0.35);
  g.energy = 3; assert.equal(g.exits().back.why, "tired");
});

test("the boat: announced on day 6, only leaves on the last day, and doesn't wait", () => {
  const g = new Game(40);
  g.rules = { teams: [] }; g.teams = [];
  while (g.slot < ANNOUNCE) { assert.ok(!g.announced); g.act({ do: "lie" }); }
  assert.ok(g.announced && g.notes.some((n) => n.k === "boat" && n.town === g.boat));
  g.town = g.boat;
  g.act({ do: "lie" }); assert.equal(g.status, "play", "no boat on day 6");
  while (g.status === "play") g.act({ do: "lie" });
  assert.equal(g.status, "escaped"); assert.equal(dayOf(g.slot), C.days);
  const late = new Game(40); late.rules = { teams: [] }; late.teams = [];
  while (late.status === "play") late.act({ do: "lie" });
  assert.equal(late.status, "missed");
});

test("food: ten euros every morning, or energy", () => {
  const g = new Game(41); g.rules = { teams: [] }; g.teams = []; g.cash = 10;
  for (let k = 0; k < 4; k++) g.act({ do: "lie" });
  assert.equal(g.cash, 0); assert.equal(g.energy, 10);
  for (let k = 0; k < 4; k++) g.act({ do: "lie" });
  assert.equal(g.energy, 10 - C.energy.hungry); assert.ok(g.notes.some((n) => n.k === "hungry"));
});

test("a saved escape is its seed and moves, and comes back exactly, at any point", () => {
  for (const s of [1, 2, 3, 4]) {
    const g = autoplay(new Game(s, "hard")), j = JSON.parse(JSON.stringify(g));
    for (const k of [0, 5, 11, j.log.length]) {
      const a = Game.load({ ...j, log: j.log.slice(0, k) });
      assert.ok(a, `seed ${s}, ${k} moves`);
      if (k === j.log.length) for (const f of ["slot", "town", "energy", "cash", "status", "teams", "traces", "history"]) assert.deepEqual(a[f], g[f], f);
    }
  }
  assert.equal(Game.load({ v: 0, seed: 1, level: "easy", log: [] }), null, "an older version is dropped");
  assert.equal(Game.load({ v: C.version, seed: 1, level: "easy", log: [{ do: "bike", to: 99 }] }), null);
  assert.equal(Game.load(null), null);
});

test("every offered move works, and there's always one", () => {
  const g = new Game(50);
  for (let k = 0; g.status === "play" || g.status === "cornered"; k++) {
    if (g.status === "cornered") { const x = g.exits(); assert.ok(x.hide.ok); g.escape(["bluff", "back", "hide"].find((h) => x[h].ok)); continue; }
    const mv = moves(g); assert.ok(mv.length >= 1);
    for (const a of mv) assert.equal(g.why(a), null);
    assert.ok(g.act(mv[(k * 7) % mv.length]));
    assert.ok(g.energy >= 0 && g.cash >= 0);
  }
});

test("fair: a careful player mostly gets away, a careless one hardly ever, and false trails are worth it", () => {
  const away = (level, style, n = 150) => { let k = 0; for (let i = 0; i < n; i++) k += autoplay(new Game(9000 + i, level), style).status === "escaped"; return k / n; };
  const r = Object.fromEntries(LEVELS.map((l) => [l, away(l, "careful")]));
  assert.ok(r.easy >= 0.8, `easy ${r.easy}`); assert.ok(r.normal >= 0.7 && r.normal <= 0.95, `normal ${r.normal}`); assert.ok(r.hard >= 0.5 && r.hard < r.easy, `hard ${r.hard}`);
  assert.ok(away("normal", "random") < 0.1);
  // The point of the game: lying to the hunters pays (about 8 points, see docs/LIE-LOW.md).
  const lie = away("normal", "careful", 400), honest = away("normal", "honest", 400);
  assert.ok(lie >= honest + 0.03, `with false trails ${lie}, without ${honest}`);
});
