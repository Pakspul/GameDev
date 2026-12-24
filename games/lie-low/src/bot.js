// The autoplayer, for the tests and `npm run lie-low:sim`. It only uses what a player can see: everything the
// officers know is on the screen, so "sly" asks itself what they'd believe after each move.
//   sly      goes where they don't expect it, and away from home when that pays
//   direct   the shortest way home that isn't shut
//   random   anything
import { CONFIG as C } from "./config.js";
import { think, walks } from "./hunters.js";
import { rng, hash32 } from "./rng.js";

export function autoplay(g, style = "sly", until = Infinity) {
  const R = rng(hash32("lie-low bot", g.seed));
  while (g.status !== "won" && g.status !== "lost" && g.log.length < until) g.act(choose(g, style, R));
  return g;
}

export function choose(g, style, R) {
  const m = g.map;
  if (g.status === "hide") return { do: "hide", s: R.int(m.streets.length) };
  if (g.status === "job") {
    const jobs = g.jobs();
    if (style === "random") return { do: "job", s: R.pick(jobs) };
    if (style === "direct") return { do: "job", s: jobs.reduce((a, b) => (m.steps[a][g.home] <= m.steps[b][g.home] ? a : b)) };
    const clear = (s) => Math.min(...g.officers.map((o) => m.to[o][s])) - 0.4 * Math.abs(m.steps[s][g.home] - 6);
    return { do: "job", s: jobs.reduce((a, b) => (clear(a) >= clear(b) ? a : b)) };
  }
  const all = ["walk", "cab", "yard"].flatMap((k) => g.options(k).map((s) => ({ do: k, s })));
  if (style === "random") return R.pick(all);
  const home = all.filter((a) => a.s === g.home);
  if (home.length) return home[0];
  const cost = (a) => (style === "sly" ? sly(g, a) : m.steps[a.s][g.home] + (a.do === "walk" ? 0 : 1.5));
  let best = null, bv = Infinity;
  for (const a of all) { const v = cost(a) + R.float() * 0.01; if (v < bv) { bv = v; best = a; } }
  return best;
}

/** What the sly player cares about. */
export const CARE = { grab: 2, tell: 0.8, far: 0.4, special: 0.5, trap: 0.6, men: 0.1 };

/** Moves home from a street, past the officers where they stand now; standing on both ends of it costs a detour. */
function around(g, from) {
  const m = g.map, d = new Array(m.streets.length).fill(Infinity), q = [from];
  d[from] = 0;
  for (let i = 0; i < q.length; i++) for (const n of walks(m, q[i], g.officers)) if (d[n] === Infinity) { d[n] = d[q[i]] + 1; q.push(n); }
  return Math.min(d[g.home], m.steps[from][g.home] + 3);
}

/** How bad a move is: being where they look, telling them where you live, and not getting home. */
function sly(g, a) {
  const m = g.map, left = g.left - 1, d = m.steps[a.s][g.home], f = g.now, W = CARE;
  const b = think(m, [...g.facts.slice(0, -1), { ...f, kinds: [...f.kinds, a.do], posts: [...f.posts, g.officers] }], g.rules.doubt);
  // Only an officer within one corner still has time to grab you, and he only does when he's sure enough.
  const men = g.turn + 1 > C.head ? g.officers.filter((o) => m.to[o][a.s] < C.busy).length : 0, way = around(g, a.s);
  let v = men ? W.grab * Math.min(1, (b.at[a.s] * (1 + 0.5 * men)) / g.rules.arrest) ** 2 + W.men * men : 0;
  v += b.hide[g.home] * W.tell * (C.nights - g.night) / 3;
  v += way * W.far + (way > left ? 1 : 0) + (d > left ? 6 : 0);
  if (a.do !== "walk") v += W.special;
  // Both ends of the street within their reach, and no cab or yard left to slip away with.
  const end = (c) => g.officers.filter((o) => m.walk[o][c] <= C.walk).length, { a: x, b: y } = m.streets[a.s];
  if (g.turn + 1 > C.head && men && end(x) && end(y) && g.cabs + g.yards - (a.do === "walk" ? 0 : 1) <= 0) v += W.trap * Math.min(1, 3 * b.at[a.s]);
  return v;
}
