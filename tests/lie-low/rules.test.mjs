// Lie Low's rules in Node: the town, walking, cabs and back yards, false clues, the night with two break-ins, officers who never cheat and whose sums are
// right (checked against every route written out), the ways to lose, saving, and that being sly pays.
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG as C, LEVELS } from "../../games/lie-low/src/config.js";
import { makeMap, route } from "../../games/lie-low/src/map.js";
import { think, homes, walks, deed, shielded } from "../../games/lie-low/src/hunters.js";
import { Game } from "../../games/lie-low/src/core.js";
import { autoplay } from "../../games/lie-low/src/bot.js";

/** A game after its first `n` moves by the autoplayer. */
const after = (seed, level, n, style = "sly") => autoplay(new Game(seed, level), style, n);
/** The corners you pass between two spots next to each other; none between the two spots of one long street. */
const share = (m, a, b) => (m.spots[a].mate === b ? [] : m.spots[a].ends.filter((c) => m.spots[b].ends.includes(c)));

test("200 towns: every spot reachable, addresses unique, far enough apart to tap, the break-ins far apart every night", () => {
  for (let s = 0; s < 200; s++) {
    const m = makeMap(s);
    assert.equal(m.spots.length, C.map.spots);
    assert.ok(m.steps.every((r) => r.every((d) => d <= C.moves + 8)), `seed ${s}: a spot too far away`);
    assert.equal(new Set(m.spots.map((x) => x.name)).size, m.spots.length, `seed ${s}: two spots with one address`);
    assert.equal(m.spots.filter((x) => x.bridge).length, C.map.bridges);
    assert.ok(m.corners.every((c, i) => m.roads[i].length >= 2 && c.spots.length === m.roads[i].length && c.x > 0 && c.x < m.w && c.y > 0 && c.y < m.h), `seed ${s}: a dead end, or off the map`);
    assert.ok(m.spots.some((x) => x.mate >= 0), "no long street");
    for (const x of m.spots) assert.ok(x.mate < 0 ? x.ends.length === 2 : x.ends.length === 1 && m.spots[x.mate].mate === x.id);
    for (let i = 0; i < m.spots.length; i++) for (let j = 0; j < i; j++) assert.ok(Math.hypot(m.spots[i].x - m.spots[j].x, m.spots[i].y - m.spots[j].y) > 5.5, `seed ${s}: spots too close to tap`);
    assert.equal(new Set(m.nights.flat()).size, C.nights * C.targets, "a break-in twice");
    for (const n of m.nights) for (const a of n) for (const b of n) assert.ok(a === b || m.steps[a][b] >= C.apart);
  }
  assert.deepEqual(JSON.stringify(makeMap(5)), JSON.stringify(makeMap(5)));
});

test("walking: to the next spot, never past an officer; between the two spots of a long street nobody stops you", () => {
  const m = makeMap(3);
  for (let s = 0; s < m.spots.length; s++) {
    assert.deepEqual(walks(m, s, []).sort(), m.next[s].slice().sort());
    const { ends, mate } = m.spots[s];
    for (const t of m.next[s]) assert.equal(share(m, s, t).length, t === mate ? 0 : 1);
    assert.ok(walks(m, s, [ends[0]]).every((t) => t === mate || share(m, s, t)[0] !== ends[0]));
    assert.deepEqual(walks(m, s, ends), mate < 0 ? [] : [mate]);
  }
  const p = route(m, 0, 40, 2);
  assert.equal(p.length, 3); assert.equal(m.walk[p[2]][40], m.walk[0][40] - 2);
  assert.deepEqual(route(m, 4, 4, 2), [4]);
});

test("a night: the hideout first, then a break-in that isn't close to home, then moving", () => {
  let g;
  for (let s = 0; ; s++) { g = new Game(s); const near = g.map.nights[0][0]; g.act({ do: "hide", s: g.map.next[near][0] }); if (g.jobs().length >= 2 && g.jobs().length < C.targets) break; }
  const close = g.map.nights[0].find((s) => !g.jobs().includes(s));
  assert.ok(!g.act({ do: "job", s: close }), "too close to home");
  assert.ok(!g.act({ do: "walk", s: 1 }));
  assert.ok(g.act({ do: "job", s: g.jobs()[0] }));
  assert.equal(g.status, "run"); assert.equal(g.left, C.moves);
  const officers = g.officers.slice();
  assert.ok(g.act({ do: "walk", s: g.options("walk")[0] }));
  assert.deepEqual(g.officers, officers, "they set off after your first move");
  assert.equal(g.left, C.moves - 1);
});

test("a cab goes two steps, past officers, but never home; a back yard round the block, home too; both back every night", () => {
  const g = new Game(8), m = g.map;
  g.act({ do: "hide", s: 0 }); g.act({ do: "job", s: g.jobs()[0] });
  const { ends, mate } = m.spots[g.at];
  g.officers = [...ends, ...g.officers].slice(0, g.officers.length);
  assert.deepEqual(g.options("walk"), mate < 0 ? [] : [mate]);
  assert.ok(g.options("cab").length && g.options("cab").every((s) => m.steps[g.at][s] === 2));
  for (const s of g.options("yard")) assert.ok(m.blocks.some((x) => x.spots.includes(s) && x.spots.includes(g.at)));
  g.home = g.options("cab")[0];
  assert.ok(!g.options("cab").includes(g.home), "a cab to your own door");
  g.home = g.options("yard")[0];
  g.cabs = 0;
  assert.ok(g.act({ do: "yard", s: g.home }));
  assert.equal(g.status, "job"); assert.equal(g.night, 2);
  assert.deepEqual([g.cabs, g.yards], [C.cabs, C.yards]);
});

test("officers walk two corners at most; after two there's no time to ask; answers are true and stop at the first trace", () => {
  let asked = 0;
  for (const level of LEVELS) for (let s = 0; s < 25; s++) {
    const g = autoplay(new Game(s, level), "sly"), m = g.map;
    for (const r of g.history) {
      const been = new Set([...g.facts[r.night - 1].jobs, ...g.history.filter((x) => x.night === r.night && x.turn <= r.turn).map((x) => x.to)]);
      const ends = r.men.map((o) => o.path[o.path.length - 1]);
      assert.equal(new Set(ends).size, ends.length, "two officers on one corner");
      for (const o of r.men) {
        const at = o.path[o.path.length - 1];
        assert.ok(o.path.length <= C.walk + 1);
        if (o.path.length > C.busy) assert.ok(!o.asks.length && o.arrest === null);
        for (const [i, q] of o.asks.entries()) { asked++; assert.ok(m.corners[at].spots.includes(q.s)); assert.equal(q.yes, been.has(q.s)); assert.ok(!q.yes || i === o.asks.length - 1); }
        if (o.arrest !== null) { assert.ok(m.corners[at].spots.includes(o.arrest)); assert.ok(o.arrest !== r.to || r.end === "arrest"); };
      }
    }
  }
  assert.ok(asked > 500);
});

test("they never cheat: only public facts, the truth is never ruled out, and they don't use when you got home", () => {
  for (let s = 0; s < 30; s++) {
    const g = new Game(s, LEVELS[s % 3]);
    while (g.status !== "won" && g.status !== "lost") {
      autoplay(g, "sly", g.log.length + 1);
      for (const f of g.facts) assert.deepEqual(Object.keys(f).sort(), ["asks", "fails", "fakes", "home", "jobs", "kinds", "posts"], "something they can't know");
      for (const f of g.facts) assert.deepEqual(f.jobs, f.jobs.slice().sort((x, y) => x - y), "the order of two break-ins gives away where you started");
      const b = think(g.map, g.facts);
      assert.ok(b.hide[g.home] > 0, `seed ${s}: your own hideout ruled out`);
      if (g.status === "run") { assert.ok(b.at[g.at] > 0, `seed ${s}: where you are ruled out`); assert.ok(g.path.every((x) => b.seen[x] > 0)); }
    }
    const copy = structuredClone(g.facts).map((f) => ({ ...f, home: f.home === null ? null : 1 }));
    assert.deepEqual(think(g.map, copy), think(g.map, g.facts));
  }
});

test("their sums are right: the same spots as writing out every route, also from two break-ins", () => {
  for (const night of [1, C.double]) for (let s = 0, checked = 0; checked < 8; s++) {
    const g = new Game(s, "hard");
    while (g.status !== "won" && g.status !== "lost" && !(g.night === night && g.turn === 4)) autoplay(g, "sly", g.log.length + 1);
    if (g.status !== "run" || g.night !== night) continue;
    const m = g.map, f = g.now, ends = new Set(), seen = new Set(f.jobs), T = f.kinds.length;
    const go = (path) => {
      const t = path.length - 1, been = [...f.jobs, ...path];
      if (f.fails.some((q) => q.t === t && q.s === path[t]) || f.asks.some((q) => q.t === t && q.yes !== been.includes(q.s))) return false;
      if (t === T) { ends.add(path[t]); path.forEach((x) => seen.add(x)); return; }
      for (const n of f.kinds[t] === "walk" ? walks(m, path[t], f.posts[t]) : m[f.kinds[t]][path[t]]) go([...path, n]);
    };
    assert.equal(f.jobs.length, night === C.double ? 2 : 1);
    for (const j of f.jobs) go([j]);
    const b = think(m, [f]); // tonight on its own: earlier nights only rule out hideouts
    assert.deepEqual(b.at.flatMap((p, i) => (p > 0 ? [i] : [])), [...ends].sort((x, y) => x - y), `seed ${s}`);
    assert.deepEqual(b.seen.flatMap((p, i) => (p > 0 ? [i] : [])), [...seen].sort((x, y) => x - y), `seed ${s}`);
    assert.ok(Math.abs(b.at.reduce((x, y) => x + y) - 1) < 1e-9);
    checked++;
  }
});

test("night 3: two break-ins, you start from the second, and they don't know which that is", () => {
  let g;
  for (let s = 0; ; s++) { g = new Game(s, "easy"); while (!["won", "lost"].includes(g.status) && !(g.night === C.double && g.status === "job")) autoplay(g, "sly", g.log.length + 1); if (g.status === "job") break; }
  const [a, b] = g.jobs();
  assert.ok(g.double);
  assert.ok(!g.act({ do: "job", s: a }) && !g.act({ do: "job", s: a, first: a }), "one is enough");
  const other = Game.load(g.toJSON());
  assert.ok(g.act({ do: "job", s: a, first: b }) && other.act({ do: "job", s: b, first: a }));
  assert.equal(g.at, a); assert.equal(other.at, b);
  assert.deepEqual(g.facts, other.facts, "the order shows in what they know");
  assert.ok(g.belief().at[a] > 0 && g.belief().at[b] > 0);
  assert.ok(!new Game(1).act({ do: "job", s: 0, first: 1 }));
});

test("a false clue for every few traces; nobody asks or raids there that night", () => {
  let laid = 0;
  for (let s = 0; s < 40; s++) {
    const g = autoplay(new Game(s, LEVELS[s % 3]), "sly");
    assert.ok(g.laid <= Math.floor(g.traces / C.fake));
    g.facts.forEach((f, n) => {
      for (const q of f.fakes) {
        laid++;
        assert.ok(![...f.asks, ...f.fails].some((x) => x.s === q.s && x.t > q.t), "asked or raided at a false clue");
        for (const r of g.history) if (r.night === n + 1 && r.turn > q.t) assert.ok(r.men.every((o) => o.arrest !== q.s));
      }
    });
  }
  assert.ok(laid > 10, `${laid} laid`);
  let g;
  for (let s = 0; ; s++) { g = new Game(s, "normal"); while (!["won", "lost"].includes(g.status) && !(g.status === "run" && g.fakes)) g.act(g.status === "run" ? { do: "walk", s: g.options("walk")[0] ?? -1 } : g.status === "hide" ? { do: "hide", s: 5 } : { do: "job", s: g.jobs()[0], ...(g.double ? { first: g.jobs()[1] } : {}) }) || autoplay(g, "random", g.log.length + 1); if (g.status === "run") break; }
  const turn = g.turn, k = g.fakes;
  assert.ok(g.act({ do: "fake", s: g.at }), "a false clue where you are");
  assert.equal(g.turn, turn, "it costs a move"); assert.equal(g.fakes, k - 1); assert.ok(shielded(g.now, g.at));
  assert.ok(!g.can({ do: "fake", s: g.at }), "twice on one spot");
  const c = g.map.spots[g.at].ends[0], d = deed(g.map, g.facts, c, "hard");
  assert.ok(d.arrest !== g.at && !(d.ask || []).includes(g.at));
});

test("a trace is never your hideout, and every night leaves fewer spots", () => {
  for (let s = 0; s < 20; s++) {
    const g = autoplay(new Game(s, "easy"), "sly");
    let was = Infinity;
    for (let n = 1; n <= g.facts.length; n++) { const k = homes(g.map, g.facts.slice(0, n)); assert.ok(k >= 1 && k <= was); was = k; }
    const b = think(g.map, g.facts, 0.5);
    for (const f of g.facts) for (const q of f.asks) if (q.yes) assert.equal(b.hide[q.s], 0);
  }
});

test("they raid when they're sure, and that ends it; not being home at dawn and being shut in too", () => {
  const why = new Set();
  for (let s = 0; why.size < 3 && s < 400; s++) { const g = autoplay(new Game(s, LEVELS[s % 3]), "random"); assert.equal(g.status, "lost"); assert.equal(g.history.at(-1).end, g.why); why.add(g.why); if (g.why === "dawn") assert.equal(g.turn, C.moves); }
  assert.deepEqual([...why].sort(), ["arrest", "dawn", "stuck"]);
  const g = after(4, "hard", 3), c = g.map.spots[g.at].ends[0];
  const facts = [{ jobs: [g.at], kinds: [], posts: [], asks: [], fails: [], fakes: [], home: null }];
  assert.deepEqual(deed(g.map, facts, c, "hard"), { arrest: g.at }, "they know exactly where you are, and leave you there");
});

test("winning takes four nights at home", () => {
  let g;
  for (let s = 0; ; s++) { g = autoplay(new Game(s, "easy"), "sly"); if (g.status === "won") break; }
  assert.equal(g.facts.length, C.nights);
  assert.ok(g.facts.every((f) => f.home >= 1 && f.home <= C.moves));
  assert.equal(g.at, g.home);
  assert.equal(g.summary().nights, C.nights);
});

test("saving: the same game back after any move; another version is dropped", () => {
  const g = autoplay(new Game(21, "normal"), "sly");
  for (let k = 0; k <= g.log.length; k += 6) {
    const o = JSON.parse(JSON.stringify({ ...g.toJSON(), log: g.log.slice(0, k) })), h = Game.load(o);
    assert.deepEqual(h.log, o.log);
  }
  const h = Game.load(JSON.parse(JSON.stringify(g)));
  for (const k of ["status", "why", "night", "turn", "at", "home", "cabs", "yards", "laid", "fakes", "officers", "path", "facts", "history"]) assert.deepEqual(h[k], g[k], k);
  assert.equal(Game.load({ ...g.toJSON(), v: C.version - 1 }), null);
  assert.equal(Game.load({ ...g.toJSON(), log: [{ do: "walk", s: 3 }] }), null);
  assert.equal(Game.load(null), null);
});

test("watching back shows what they thought at that moment", () => {
  let g;
  for (let s = 0; ; s++) { g = after(s, "normal", 12); if (g.status === "run" && g.night === 2 && g.turn > 2) break; }
  assert.deepEqual(g.beliefAt(g.night, g.turn), g.belief());
  const h = Game.load({ ...g.toJSON(), log: g.log.slice(0, -1) });
  assert.deepEqual(g.beliefAt(h.night, h.turn), h.belief());
});

test("being sly pays: far more often home than running there the short way", () => {
  const N = 100, won = (style) => { let k = 0; for (let s = 0; s < N; s++) k += autoplay(new Game(9000 + s, "normal"), style).status === "won"; return k; };
  const sly = won("sly"), direct = won("direct");
  assert.ok(sly >= direct + 12, `sly ${sly}%, direct ${direct}%`);
  assert.ok(sly >= 22 && sly <= 60, `sly ${sly}%`);
});
