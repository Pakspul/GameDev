// The officers' heads: what they believe, where they walk, and what they do there. They never cheat: these
// functions only get what everybody in the town could know (`facts`), never the game, so a detour that fools
// them really fools them.
//
// facts: one entry per night: { jobs, kinds, posts, asks, fails, fakes, home }
//   jobs   the spots of tonight's break-ins, in no order. You started from one of them; with two they don't know which
//   kinds  how you moved, per move: walk | cab | yard. They see that, not where you went
//   posts  the corners the officers stood on, per move (you can't walk past them)
//   asks   { s, t, yes }  "has he been at spot s tonight?", asked after move t
//   fails  { s, t }       an arrest at spot s after move t, and you weren't there
//   fakes  { s, t }       a false clue at spot s, laid after move t: they can't ask or arrest there any more tonight.
//                         They don't wonder why you laid it there
//   home   the move you got home on, or null while the night goes on. They only use that you did, never when
//
// They count every route through the town that fits all of that. Where those routes are now is where you
// could be; where the routes of earlier nights ended is where you could live.
import { CONFIG } from "./config.js";
import { jobsFor } from "./map.js";

const C = CONFIG, M = C.mind;
const powers = (b, n = 40) => { const p = [1]; for (let i = 1; i < n; i++) p.push(p[i - 1] * b); return p; };
let NEAR, HOME;
/** The tables behind the two "a little less per step" numbers. Again after changing CONFIG (the simulator does). */
export function tables() { NEAR = powers(M.near); HOME = powers(M.home); }
tables();

/** Where you can go from each spot, by the way you moved, past the officers standing there. */
function goer(map, kind, posts) {
  if (kind === "cab") return (s) => map.cab[s];
  if (kind === "yard") return (s) => map.yard[s];
  const shut = new Array(map.corners.length).fill(false);
  for (const p of posts) shut[p] = true;
  return (s) => walkable(map, s, shut);
}
const walkable = (map, s, shut) => {
  const { ends, mate } = map.spots[s], out = mate < 0 ? [] : [mate];
  for (const c of ends) if (!shut[c]) for (const n of map.corners[c].spots) if (n !== s && !out.includes(n)) out.push(n);
  return out;
};

/** Every route of a night from break-in `start` that fits the facts. Returns the layers: F[t][mask][spot], the weight
 *  of the routes that are at `spot` after move t and have been at the spots of `mask` (the traces found) by then. */
function routes(map, night, start, last = night.kinds.length) {
  const n = map.spots.length;
  const clues = night.asks.filter((q) => q.yes && !night.jobs.includes(q.s)), full = (1 << clues.length) - 1;
  const bit = new Array(n).fill(-1);
  clues.forEach((c, i) => { bit[c.s] = i; });
  const not = night.asks.filter((q) => !q.yes);
  const can = (s, t) => !not.some((q) => q.s === s && t <= q.t) && !night.fails.some((f) => f.s === s && f.t === t);
  const ways = [], ok = [], F = [];
  for (let t = 0; t <= last; t++) { ok.push(map.spots.map((_, s) => can(s, t))); F.push(new Map()); }
  const first = new Float64Array(n); first[start] = 1; F[0].set(0, first);
  for (let t = 1; t <= last; t++) {
    const go = goer(map, night.kinds[t - 1], night.posts[t - 1]), list = map.spots.map((_, s) => go(s));
    ways.push(list);
    // A trace has to be made before the question was asked; masks that can't be completed any more are dropped.
    let must = 0;
    clues.forEach((c, i) => { if (c.t <= t) must |= 1 << i; });
    for (const [mask, row] of F[t - 1]) for (let s = 0; s < n; s++) {
      const v = row[s];
      if (!v) continue;
      const to = list[s], w = v / to.length;
      for (const d of to) {
        if (!ok[t][d]) continue;
        const m = bit[d] >= 0 && t <= clues[bit[d]].t ? mask | (1 << bit[d]) : mask;
        if ((m & must) !== must) continue;
        let r = F[t].get(m);
        if (!r) F[t].set(m, (r = new Float64Array(n)));
        r[d] += w;
      }
    }
  }
  return { F, ways, ok, bit, clues, full, last };
}

/** How likely each spot is your hideout after a finished night, on its own. They hear at dawn that you got away,
 *  not when you got home: it may have been any move, also one after their last question. Most people go home the
 *  short way, so every move more than that makes a spot less likely. Kept: a finished night doesn't change. */
const done = new WeakMap();
function lived(map, night, nr) {
  if (done.has(night)) return done.get(night);
  const n = map.spots.length, l = new Array(n).fill(0), go = goer(map, "walk", []), can = l.map((_, h) => couldLive(map, night, nr, h));
  for (const start of night.jobs) {
    const R = routes(map, night, start);
    const count = (row, t) => { for (let h = 0; h < n; h++) if (row[h] && can[h]) l[h] += Math.sqrt(row[h]) * HOME[Math.max(0, t - map.steps[start][h])]; };
    for (let t = 1; t <= R.last; t++) if (R.F[t].has(R.full)) count(R.F[t].get(R.full), t);
    let row = R.F[R.last].get(R.full);
    for (let t = R.last + 1; row && t <= C.moves; t++) {
      const on = new Float64Array(n);
      for (let s = 0; s < n; s++) if (row[s]) { const to = go(s); for (const d of to) on[d] += row[s] / to.length; }
      count((row = on), t);
    }
  }
  done.set(night, l);
  return l;
}
/** You don't break in close to home, and a spot with a trace isn't home either: the night ends when you get there. */
function couldLive(map, night, nr, h) {
  if (night.asks.some((q) => q.yes && q.s === h) || night.jobs.includes(h)) return false;
  if (night.jobs.every((j) => map.nights[nr - 1].includes(j))) { const ok = jobsFor(map, nr, h); return night.jobs.every((j) => ok.includes(j)); }
  return true;
}

const norm = (a) => { let s = 0; for (const v of a) s += v; if (s > 0) for (let i = 0; i < a.length; i++) a[i] /= s; return a; };

/** What they believe: { at: chance per spot that you're there now, seen: chance that you've been there tonight,
 *  hide: chance per spot that you live there }. Between two nights `at` and `seen` are empty.
 *  doubt: how little they trust the sums of earlier nights (0: completely, so 0 in `hide` is proof). */
export function think(map, facts, doubt = 0) {
  const n = map.spots.length;
  let hide = new Array(n).fill(1);
  facts.forEach((f, i) => {
    const l = f.home !== null ? lived(map, f, i + 1) : null, most = l ? Math.max(...l) : 0;
    hide = hide.map((v, h) => (!v || !couldLive(map, f, i + 1, h) ? 0 : l ? v * ((l[h] / most) * (1 - doubt) + doubt * 0.5) : v));
  });
  norm(hide);
  const now = facts[facts.length - 1], at = new Array(n).fill(0), seen = new Array(n).fill(0);
  if (!now || now.home !== null) return { at, seen, hide };
  // With two break-ins you may have started from either: both are worked out, and count as they fit.
  const joint = new Array(n).fill(0);
  let total = 0;
  for (const start of now.jobs) total += fromStart(map, now, start, hide, at, seen, joint);
  norm(at); norm(joint);
  for (let s = 0; s < n; s++) seen[s] = total > 0 ? Math.min(1, seen[s] / total) : 0;
  for (const s of now.jobs) seen[s] = 1;
  return { at, seen, hide: joint.some((v) => v) ? joint : hide };
}
/** Add the routes from one break-in to the sums of think(); gives their weight. */
function fromStart(map, now, start, hide, at, seen, joint) {
  const n = map.spots.length, R = routes(map, now, start), T = R.last, left = C.moves - T, end = R.F[T].get(R.full);
  if (!end) return 0;
  // You're going home, more or less: count a hideout more when you've come closer to it. That is a guess, and
  // the one thing you can lie about.
  const heads = new Float64Array(n), live = [];
  for (let h = 0; h < n; h++) if (hide[h]) live.push([h, hide[h] / HOME[map.steps[start][h]]]);
  let total = 0;
  for (let s = 0; s < n; s++) if (end[s]) {
    for (const [h, v] of live) if (h !== s) {
      const d = map.steps[s][h], w = v * HOME[d] * (d > left ? M.late : 1);
      heads[s] += w; joint[h] += w * end[s];
    }
    at[s] += end[s] * heads[s]; total += end[s] * heads[s];
  }
  // Back through the night, for where you've been.
  let B = new Map([[R.full, heads]]);
  const add = (t) => { for (const [m, row] of R.F[t]) { const b = B.get(m); if (b) for (let s = 0; s < n; s++) seen[s] += row[s] * b[s]; } };
  add(T);
  for (let t = T; t > 0; t--) {
    const P = new Map(), list = R.ways[t - 1];
    for (const [mask, row] of R.F[t - 1]) {
      const back = new Float64Array(n);
      for (let s = 0; s < n; s++) if (row[s] && list[s].length) {
        let v = 0;
        for (const d of list[s]) if (R.ok[t][d]) {
          const m = R.bit[d] >= 0 && t <= R.clues[R.bit[d]].t ? mask | (1 << R.bit[d]) : mask, b = B.get(m);
          if (b) v += b[d];
        }
        back[s] = v / list[s].length;
      }
      P.set(mask, back);
    }
    B = P;
    add(t - 1);
  }
  return total;
}

/** The spots that could still be your hideout, as far as anybody can prove. */
export const homes = (map, facts) => think(map, facts).hide.reduce((k, v) => k + (v > 0 ? 1 : 0), 0);

/** Nothing new to ask here: a break-in, or a trace already. */
const known = (night, s) => night.jobs.includes(s) || night.asks.some((q) => q.s === s && q.yes);
/** A false clue: no asking and no arrest here tonight. */
export const shielded = (night, s) => night.fakes.some((q) => q.s === s);

/** Pick corners one officer at a time; what one covers counts less for the next. `extra(corner, officer)` is what he can do there. */
function share(map, officers, options, mass, extra, blur, R) {
  const cover = mass.map(() => 1), taken = new Set(), out = [];
  for (let i = 0; i < officers; i++) {
    let best = -1, bv = -1;
    for (const c of options(i)) {
      if (taken.has(c)) continue;
      let v = extra ? extra(c, i) : 0;
      for (let s = 0; s < mass.length; s++) if (mass[s]) v += mass[s] * cover[s] * NEAR[map.to[c][s]];
      v *= 1 + (R.float() - 0.5) * blur;
      if (v > bv) { bv = v; best = c; }
    }
    taken.add(best); out.push(best);
    for (let s = 0; s < mass.length; s++) cover[s] *= 1 - M.cover * NEAR[map.to[best][s]];
  }
  return out;
}

/** Where they stand when a night begins: partly near where they think you live, partly all over the town. */
export function posts(map, facts, level, R) {
  const L = C.levels[level], { hide } = think(map, facts, L.doubt), k = facts.length ? M.post : 0, n = hide.length;
  const all = map.corners.map((_, i) => i);
  return share(map, L.officers, () => all, hide.map((v) => v * k + (1 - k) / n), null, L.blur, R);
}

/** Where every officer walks this turn: at most two corners each. */
export function walkTo(map, facts, officers, level, R) {
  const L = C.levels[level], now = facts[facts.length - 1], b = think(map, facts, L.doubt), t = now.kinds.length / C.moves;
  const g = M.guard[0] + (M.guard[1] - M.guard[0]) * t;
  const mass = b.at.map((v, s) => v * (1 - g) + b.hide[s] * g);
  // Something to do there: a spot where the answer is anybody's guess, or where you may be right now.
  const extra = (c, i) => {
    if (map.walk[officers[i]][c] >= C.busy) return 0; // no time left to do anything there
    let ask = 0, grab = 0;
    for (const s of map.corners[c].spots) { if (shielded(now, s)) continue; if (!known(now, s)) ask = Math.max(ask, 4 * b.seen[s] * (1 - b.seen[s])); grab = Math.max(grab, b.at[s]); }
    return M.ask * ask * 0.5 + grab;
  };
  const options = (i) => map.corners.map((_, c) => c).filter((c) => map.walk[officers[i]][c] <= C.walk);
  return share(map, officers.length, options, mass, extra, L.blur, R);
}

/** What an officer does on his corner: { arrest: spot }, or { ask: [spots, in this order, until there's a trace] }. */
export function deed(map, facts, corner, level) {
  const L = C.levels[level], now = facts[facts.length - 1], b = think(map, facts, L.doubt), here = map.corners[corner].spots.filter((s) => !shielded(now, s));
  if (!here.length) return { ask: [] };
  const top = here.reduce((x, s) => (b.at[s] > b.at[x] ? s : x), here[0]);
  if (b.at[top] >= L.arrest) return { arrest: top };
  const ask = here.filter((s) => !known(now, s) && b.seen[s] > 0).sort((x, y) => b.seen[y] - b.seen[x] || x - y);
  if (ask.length) return { ask };
  return b.at[top] > 0.05 ? { arrest: top } : { ask: [] };
}

/** Spots you can walk to, for the game and the autoplayer: the same rule the officers count with. */
export const walks = (map, s, officers) => goer(map, "walk", officers)(s);
