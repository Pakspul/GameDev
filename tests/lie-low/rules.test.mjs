// Lie Low's rules in Node: the town, walking, cabs and back yards, officers who never cheat and whose sums are
// right (checked against every route written out), the ways to lose, saving, and that being sly pays.
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG as C, LEVELS } from "../../games/lie-low/src/config.js";
import { makeMap, route } from "../../games/lie-low/src/map.js";
import { think, homes, walks, deed } from "../../games/lie-low/src/hunters.js";
import { Game } from "../../games/lie-low/src/core.js";
import { autoplay } from "../../games/lie-low/src/bot.js";

/** A game after its first `n` moves by the autoplayer. */
const after = (seed, level, n, style = "sly") => autoplay(new Game(seed, level), style, n);
const share = (m, a, b) => [m.streets[a].a, m.streets[a].b].filter((c) => c === m.streets[b].a || c === m.streets[b].b);

test("200 towns: every street reachable, names unique, big enough to tap, three break-ins far apart every night", () => {
  for (let s = 0; s < 200; s++) {
    const m = makeMap(s);
    assert.equal(m.streets.length, C.map.streets);
    assert.ok(m.steps.every((r) => r.every((d) => d <= C.moves + 3)), `seed ${s}: a street too far away`);
    assert.equal(new Set(m.streets.map((x) => x.name)).size, m.streets.length, `seed ${s}: two streets with one name`);
    assert.equal(m.streets.filter((x) => x.bridge).length, C.map.bridges);
    assert.ok(m.corners.every((c) => c.streets.length >= 2 && c.x > 0 && c.x < m.w && c.y > 0 && c.y < m.h), `seed ${s}: a dead end, or off the map`);
    for (let i = 0; i < m.streets.length; i++) for (let j = 0; j < i; j++) assert.ok(Math.hypot(m.streets[i].x - m.streets[j].x, m.streets[i].y - m.streets[j].y) > 5.5, `seed ${s}: streets too close to tap`);
    assert.equal(new Set(m.nights.flat()).size, C.nights * C.targets, "a break-in twice");
    for (const n of m.nights) for (const a of n) for (const b of n) assert.ok(a === b || m.steps[a][b] >= C.apart);
  }
  assert.deepEqual(JSON.stringify(makeMap(5)), JSON.stringify(makeMap(5)));
});

test("walking: to streets that share a corner, never past an officer", () => {
  const m = makeMap(3);
  for (let s = 0; s < m.streets.length; s++) {
    assert.deepEqual(walks(m, s, []).sort(), m.next[s].slice().sort());
    for (const t of m.next[s]) assert.equal(share(m, s, t).length, 1);
    const { a, b } = m.streets[s];
    assert.ok(walks(m, s, [a]).every((t) => share(m, s, t)[0] === b));
    assert.deepEqual(walks(m, s, [a, b]), []);
  }
  const p = route(m, 0, 20, 2);
  assert.equal(p.length, 3); assert.equal(m.walk[p[2]][20], m.walk[0][20] - 2);
  assert.deepEqual(route(m, 4, 4, 2), [4]);
});

test("a night: the hideout first, then a break-in that isn't close to home, then moving", () => {
  let g;
  for (let s = 0; ; s++) { g = new Game(s); const near = g.map.nights[0][0]; g.act({ do: "hide", s: g.map.next[near][0] }); if (g.jobs().length === 2) break; }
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

test("a cab goes two streets, past officers, but never home; a back yard round the block, home too; both back every night", () => {
  const g = new Game(8), m = g.map;
  g.act({ do: "hide", s: 0 }); g.act({ do: "job", s: g.jobs()[0] });
  const { a, b } = m.streets[g.at];
  g.officers = [a, b, g.officers[2]];
  assert.deepEqual(g.options("walk"), []);
  assert.ok(g.options("cab").length && g.options("cab").every((s) => m.steps[g.at][s] === 2));
  for (const s of g.options("yard")) assert.ok(m.blocks.some((x) => x.streets.includes(s) && x.streets.includes(g.at)));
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
      const been = new Set([g.facts[r.night - 1].job, ...g.history.filter((x) => x.night === r.night && x.turn <= r.turn).map((x) => x.to)]);
      const ends = r.men.map((o) => o.path[o.path.length - 1]);
      assert.equal(new Set(ends).size, ends.length, "two officers on one corner");
      for (const o of r.men) {
        const at = o.path[o.path.length - 1];
        assert.ok(o.path.length <= C.walk + 1);
        if (o.path.length > C.busy) assert.ok(!o.asks.length && o.arrest === null);
        for (const [i, q] of o.asks.entries()) { asked++; assert.ok(m.corners[at].streets.includes(q.s)); assert.equal(q.yes, been.has(q.s)); assert.ok(!q.yes || i === o.asks.length - 1); }
        if (o.arrest !== null) { assert.ok(m.corners[at].streets.includes(o.arrest)); assert.ok(o.arrest !== r.to || r.end === "arrest"); };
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
      for (const f of g.facts) assert.deepEqual(Object.keys(f).sort(), ["asks", "fails", "home", "job", "kinds", "posts"], "something they can't know");
      const b = think(g.map, g.facts);
      assert.ok(b.hide[g.home] > 0, `seed ${s}: your own hideout ruled out`);
      if (g.status === "run") { assert.ok(b.at[g.at] > 0, `seed ${s}: where you are ruled out`); assert.ok(g.path.every((x) => b.seen[x] > 0)); }
    }
    const copy = structuredClone(g.facts).map((f) => ({ ...f, home: f.home === null ? null : 1 }));
    assert.deepEqual(think(g.map, copy), think(g.map, g.facts));
  }
});

test("their sums are right: the same streets as writing out every route", () => {
  let checked = 0;
  for (let s = 0; checked < 12; s++) {
    const g = after(s, "hard", 6); // hideout, break-in, four moves
    if (g.status !== "run" || g.night !== 1) continue;
    const m = g.map, f = g.now, ends = new Set(), seen = new Set(), T = f.kinds.length;
    const go = (path) => {
      const t = path.length - 1;
      if (f.fails.some((q) => q.t === t && q.s === path[t]) || f.asks.some((q) => q.t === t && q.yes !== path.includes(q.s))) return;
      if (t === T) { ends.add(path[t]); path.forEach((x) => seen.add(x)); return; }
      for (const n of f.kinds[t] === "walk" ? walks(m, path[t], f.posts[t]) : m[f.kinds[t]][path[t]]) go([...path, n]);
    };
    go([f.job]);
    const b = think(m, g.facts);
    assert.deepEqual(b.at.flatMap((p, i) => (p > 0 ? [i] : [])), [...ends].sort((x, y) => x - y), `seed ${s}`);
    assert.deepEqual(b.seen.flatMap((p, i) => (p > 0 ? [i] : [])), [...seen].sort((x, y) => x - y), `seed ${s}`);
    assert.ok(Math.abs(b.at.reduce((x, y) => x + y) - 1) < 1e-9);
    checked++;
  }
});

test("a trace is never your hideout, and every night leaves fewer streets", () => {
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
  const g = after(4, "hard", 3), c = g.map.streets[g.at].a;
  const facts = [{ job: g.at, kinds: [], posts: [], asks: [], fails: [], home: null }];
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
  for (let k = 0; k <= g.log.length; k += 3) {
    const o = JSON.parse(JSON.stringify({ ...g.toJSON(), log: g.log.slice(0, k) })), h = Game.load(o);
    assert.deepEqual(h.log, o.log);
  }
  const h = Game.load(JSON.parse(JSON.stringify(g)));
  for (const k of ["status", "why", "night", "turn", "at", "home", "cabs", "yards", "officers", "path", "facts", "history"]) assert.deepEqual(h[k], g[k], k);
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
  assert.ok(sly >= 25 && sly <= 65, `sly ${sly}%`);
});
