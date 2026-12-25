// The autoplayer, for the tests and `npm run lie-low:sim`. It only uses what a player can see: everything the
// officers know is on the screen, so "sly" asks itself what they'd believe after each move.
//   sly      goes where they don't expect it, and away from home when that pays; lays a false clue where it's about to be when that's risky
//   direct   the shortest way home that isn't shut
//   random   anything
import { CONFIG as C } from "./config.js";
import { think, walks, shielded } from "./hunters.js";
import { rng, hash32 } from "./rng.js";

export function autoplay(g, style = "sly", until = Infinity) {
  const R = rng(hash32("lie-low bot", g.seed));
  while (g.status !== "won" && g.status !== "lost" && g.log.length < until) g.act(choose(g, style, R));
  return g;
}

export function choose(g, style, R) {
  const m = g.map;
  if (g.status === "hide") return { do: "hide", s: R.int(m.spots.length) };
  if (g.status === "job") {
    const jobs = g.jobs();
    const clear = (s) => Math.min(...g.officers.map((o) => m.to[o][s])) - 0.4 * Math.abs(m.steps[s][g.home] - C.minJob - 1);
    const best = (list) => (style === "random" ? R.pick(list) : style === "direct" ? list.reduce((a, b) => (m.steps[a][g.home] <= m.steps[b][g.home] ? a : b)) : list.reduce((a, b) => (clear(a) >= clear(b) ? a : b)));
    const s = best(jobs);
    return g.double ? { do: "job", s, first: best(jobs.filter((j) => j !== s)) } : { do: "job", s };
  }
  const all = ["walk", "cab", "yard"].flatMap((k) => g.options(k).map((s) => ({ do: k, s })));
  if (style === "random") return R.pick(all);
  const home = all.filter((a) => a.s === g.home);
  if (home.length) return home[0];
  const cost = (a) => (style === "sly" ? sly(g, a) : m.steps[a.s][g.home] + (a.do === "walk" ? 0 : 1.5));
  let best = null, bv = Infinity;
  for (const a of all) { const v = cost(a) + R.float() * 0.01; if (v < bv) { bv = v; best = a; } }
  // A false clue goes where you're about to be, when an officer could come and grab you there.
  if (style === "sly" && g.fakes > 0 && !shielded(g.now, best.s) && men(g, best.s) && risk(g, best) > CARE.fake) return { do: "fake", s: best.s };
  return best;
}

/** What the sly player cares about. */
export const CARE = { grab: 2, tell: 0.8, far: 0.4, special: 0.5, trap: 0.6, men: 0.1, fake: 0.08 };

/** Moves home from a spot, past the officers where they stand now; standing on every way out costs a detour. */
function around(g, from) {
  const m = g.map, d = new Array(m.spots.length).fill(Infinity), q = [from];
  d[from] = 0;
  for (let i = 0; i < q.length; i++) for (const n of walks(m, q[i], g.officers)) if (d[n] === Infinity) { d[n] = d[q[i]] + 1; q.push(n); }
  return Math.min(d[g.home], m.steps[from][g.home] + 3);
}

/** Officers who can walk to a spot and still have time to grab you there. */
const men = (g, s) => (g.turn + 1 > C.head && !shielded(g.now, s) ? g.officers.filter((o) => g.map.to[o][s] < C.busy).length : 0);
/** What they'd believe after a move. */
const after = (g, a) => think(g.map, [...g.facts.slice(0, -1), { ...g.now, kinds: [...g.now.kinds, a.do], posts: [...g.now.posts, g.officers] }], g.rules.doubt);
const risk = (g, a) => after(g, a).at[a.s];

/** How bad a move is: being where they look, telling them where you live, and not getting home. */
function sly(g, a) {
  const m = g.map, left = g.left - 1, d = m.steps[a.s][g.home], W = CARE, b = after(g, a), k = men(g, a.s), way = around(g, a.s);
  // They only grab you when they're sure enough.
  let v = k ? W.grab * Math.min(1, (b.at[a.s] * (1 + 0.5 * k)) / g.rules.arrest) ** 2 + W.men * k : 0;
  v += b.hide[g.home] * W.tell * (C.nights - g.night) / 3;
  v += way * W.far + (way > left ? 1 : 0) + (d > left ? 6 : 0);
  if (a.do !== "walk") v += W.special;
  // Every way out within their reach, and no cab or yard left to slip away with.
  const shut = m.spots[a.s].ends.every((c) => g.officers.some((o) => m.walk[o][c] <= C.walk));
  if (k && shut && g.cabs + g.yards - (a.do === "walk" ? 0 : 1) <= 0) v += W.trap * Math.min(1, 3 * b.at[a.s]);
  return v;
}
