// The autoplayer: a careful person who only knows what a player can know. It imagines the hunters from the
// traces it left itself (when each one reaches them is on the screen), and from the cars it has seen.
// Used by the tests and by `npm run lie-low:sim` to see whether an escape is fair, and what each trick is worth.
import { CONFIG, dayOf, partOf, NIGHT, LAST } from "./config.js";
import { railPath } from "./map.js";
import { believe } from "./hunters.js";
import { rng, hash32 } from "./rng.js";

const C = CONFIG;

/** Play a whole escape. style: "careful", "honest" (never lays a false trail), "bike" (nor takes a train), "random". */
export function autoplay(g, style = "careful") {
  const R = rng(hash32("lie-low bot", g.seed));
  for (let k = 0; k < 400 && (g.status === "play" || g.status === "cornered"); k++) {
    if (g.status === "cornered") { g.escape(style === "random" ? pickExit(g, R) : bestExit(g)); continue; }
    const quick = style === "random" ? null : quickMove(g, style);
    if (quick) { g.act(quick); continue; }
    g.act(style === "random" ? randomMove(g, R) : mainMove(g, style));
  }
  return g;
}

function pickExit(g, R) { const x = g.exits(); return R.pick(Object.keys(x).filter((k) => x[k].ok)); }
export function bestExit(g) {
  const x = g.exits(), late = g.slot >= LAST - 5;
  if (x.hide.chance >= 0.85 && !(late && x.bluff.ok)) return "hide";
  if (x.bluff.ok) return "bluff";
  if (x.back.ok && x.hide.chance < 0.75) return "back";
  return "hide";
}

/** Everything that takes a slot and is possible now. */
export function moves(g) {
  const m = g.map, out = [{ do: "lie" }];
  if (!g.why({ do: "friend" })) out.push({ do: "friend" });
  for (const to of m.next[g.town]) if (!g.why({ do: "bike", to })) out.push({ do: "bike", to });
  if (m.towns[g.town].station) for (const t of m.towns) if (!g.why({ do: "train", to: t.id }))
    for (const off of railPath(m, g.town, t.id).slice(1)) out.push({ do: "train", to: t.id, off });
  return out;
}
function randomMove(g, R) { return R.pick(moves(g)); }

/** What the hunters will believe about slot `s`, as far as you can tell. */
function guess(g, s, extra = []) {
  const clues = g.traces.filter((t) => !t.hidden && t.known <= s).map(({ kind, town, t, stops }) => ({ kind, town, t, stops }));
  return believe(g.map, clues.concat(extra), s).b;
}

function goalOf(g, at) {
  const m = g.map;
  if (g.announced) return m.steps[at][g.boat];
  return Math.min(...m.harbours.map((h) => m.steps[at][h])); // stay within reach of the coast
}

/** How dangerous it is to be in `at` when the hunters drive on beliefs `b`; `ahead` slots from now. */
function danger(g, at, b, ahead = 0) {
  const m = g.map, reach = C.reach;
  let d = b[at] * 4;
  for (const i in g.lastSeen) {
    const l = g.lastSeen[i], age = g.slot - l.slot + ahead;
    if (age > 1) continue;
    const s = m.steps[at][l.at];
    if (s <= reach * (age + 1)) d += (s === 0 ? 0.35 : 0.22) / (age + 1);
  }
  return d;
}

/** The danger one slot later, once the clues in `extra` have reached them: the best of staying and cycling on. */
function later(g, at, extra) {
  const b = guess(g, g.slot + 1, extra);
  return Math.min(...[at, ...g.map.next[at]].map((n) => danger(g, n, b, 1)));
}

function quickMove(g, style) {
  if (!g.why({ do: "cash" }) && g.cash < 35 && g.slot < LAST - 3) return { do: "cash" };
  if (style !== "careful" || g.cash < C.cash.fake + C.cash.food || g.slot > LAST - 2) return null;
  // Lay a false trail when it takes suspicion away from everywhere we could be when it reaches them.
  const m = g.map, when = g.slot + C.delay;
  if (g.traces.some((t) => t.fake && t.known > g.slot)) return null; // one at a time
  const here = g.announced && LAST - g.slot < 9 ? g.boat : g.town; // towards the end: away from our harbour
  const near = (b) => b.reduce((s, v, i) => s + (m.steps[here][i] <= 2 ? v : 0), 0);
  const before = near(guess(g, when));
  if (before < 0.25) return null;
  let best = null, bv = 0.12;
  for (const t of m.towns) {
    if (g.why({ do: "fake", to: t.id })) continue;
    const v = before - near(guess(g, when, [{ kind: "card", town: t.id, t: g.slot }]));
    if (v > bv) { bv = v; best = t.id; }
  }
  return best === null ? null : { do: "fake", to: best };
}

function mainMove(g, style) {
  const s = g.slot, b0 = guess(g, s), left = LAST - s, m = g.map;
  let best = null, bv = -Infinity;
  for (const a of moves(g)) {
    if (style === "bike" && a.do === "train") continue;
    const at = a.do === "bike" ? a.to : a.do === "train" ? a.off : g.town;
    let e = g.energy, cash = g.cash, extra = [];
    if (a.do === "bike") e -= g.bikeCost();
    if (a.do === "train") {
      const p = railPath(m, g.town, a.to);
      e -= 1; cash -= (p.length - 1) * C.cash.hop;
      extra = [{ kind: "camera", town: g.town, t: s - 1, stops: p.slice(1) }];
    }
    if (a.do === "lie") e = Math.min(C.energy.max, e + g.lieGain());
    if (a.do === "friend") { e = C.energy.max; cash += C.cash.friend; }
    let v = -danger(g, at, b0) - 0.8 * later(g, at, extra);
    // Where it leaves us: energy to run, money to eat, and the coast in reach.
    v += 0.05 * Math.min(e, 7) + 0.002 * Math.min(cash, 60);
    if (e < 4) v -= 0.12;
    if (a.do === "lie") v -= g.lieRisk() * 0.5;
    if (a.do !== "friend") v -= g.posterRisk(at) * 0.5;
    if (a.do === "friend") v -= g.friendRisk() * 0.5;
    const far = goalOf(g, at);
    const need = far * 1.6 + 1; // slots to get there, resting on the way
    if (g.announced && need > left) v -= (need - left) * 0.5;
    if (g.announced && far > left) v -= 4; // the boat would be gone
    if (g.announced && far === 0) v -= dayOf(s) === C.days && partOf(s) >= C.boatSlots[0] ? -5 : 0.3;
    if (!g.announced) v -= Math.max(0, far - 4) * 0.03 + (far === 0 ? 0.3 : 0);
    if (m.towns[at].machine && cash < 30) v += 0.08;
    if (partOf(s) === NIGHT && a.do === "lie") v += 0.05;
    if (v > bv) { bv = v; best = a; }
  }
  return best;
}
