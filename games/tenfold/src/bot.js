// A simple autoplayer for both variants. It is not clever: it looks one move ahead with a rough idea of a
// tidy board. It exists to tune config.js (scripts/tenfold-sim.mjs) and for the tests, which check that a
// plain strategy gets somewhere, so a change to the rules can't quietly make the game impossible.
import { topRun, isPure } from "./core.js";

/** How tidy a board looks: pure stacks are good (the taller the better), mixed ones bad, empty ones useful. */
export function tidiness(b) {
  let s = 0;
  b.stacks.forEach((st, i) => {
    if (!b.open[i]) return;
    if (!st.length) { s += 6; return; }
    let runs = 1;
    for (let k = 1; k < st.length; k++) if (st[k] !== st[k - 1]) runs++;
    if (isPure(st)) s += st.length * st.length * 0.6 + 4;
    else s += topRun(st).n * 1.5 - runs * 5 - st.length;
  });
  return s + b.merges * 40 + b.high * 30;
}

/** How promising a Honeycomb looks: free cells above all, then stacks that are one number, then numbers
 *  next to the same number one layer down (a gather waiting to happen). */
export function hiveScore(b) {
  let s = 0;
  b.stacks.forEach((st, i) => {
    if (!b.open[i]) return;
    if (!st.length) { s += 25; return; }
    let runs = 1;
    for (let k = 1; k < st.length; k++) if (st[k] !== st[k - 1]) runs++;
    s -= runs * 4;
    if (isPure(st)) s += st.length;
    const v = st[st.length - 1];
    for (const j of b.neighbours[i]) if (b.stacks[j].length && b.stacks[j].includes(v)) s += 1;
  });
  return s + b.merges * 30 + b.high * 40;
}

/** Try `fn` on the board, score the result, and put everything back. */
function tryOn(b, fn) {
  const snap = b.snapshot(), prev = b.prev, ev = b.events.length;
  fn();
  const v = b.status === "lost" ? -1e9 : b.variant === "hive" ? hiveScore(b) : tidiness(b);
  b.restore(snap); b.prev = prev; b.events.length = ev;
  return v;
}

/** How good a Chips move is, as a person sorting by hand would see it (0 = not worth making). */
function chipsMoveValue(b, a, c, n) {
  const s = b.stacks[a], t = b.stacks[c];
  const { v, n: run } = topRun(s);
  const all = n === run;                       // the whole run goes
  const uncovers = all && s.length > run;      // something underneath comes to the top
  const srcPure = isPure(s);
  if (t.length && topRun(t).n + n >= b.cap && isPure(t)) return 100; // completes ten: a merge
  if (t.length && isPure(t)) {
    if (srcPure && s.length > t.length) return 0;  // pour the taller pure column into the shorter? no
    return 50 + n + (uncovers ? 10 : 0);
  }
  if (!t.length) {
    // Into an empty column: only to start a home for a number that has none, from a mixed column.
    if (srcPure) return 0;
    const home = b.stacks.some((x, i) => b.open[i] && x.length && isPure(x) && x[0] === v);
    return home ? 0 : 20 + run;
  }
  // Onto a mixed column with the same top: worth it only if the source opens up.
  if (all && (s.length === run || uncovers)) return 10 + n;
  return 0;
}

/** The Chips move the autoplayer would make, or null (then it deals). */
export function chooseChips(b, lastMove) {
  let best = null, bestV = 0;
  for (const [a, c, n] of b.moves()) {
    if (lastMove && lastMove[0] === c && lastMove[1] === a) continue; // never straight back
    const v = chipsMoveValue(b, a, c, n);
    if (v > bestV) { bestV = v; best = [a, c]; }
  }
  return best;
}
/** One action for Chips: the most useful move, else a deal. Returns what it did. */
export function stepChips(b, lastMove) {
  const best = chooseChips(b, lastMove);
  if (best) { b.move(best[0], best[1]); return { move: best }; }
  if (b.deal()) return { deal: true };
  return null;
}

/** The Honeycomb placement the autoplayer would make: [tray slot, cell], or null. */
export function chooseHive(b) {
  let best = null, bestV = -Infinity;
  const free = b.freeCells();
  [-1, ...b.tray.keys()].forEach((t) => {
    if (!b.offered(t)) return;
    for (const i of free) {
      const v = tryOn(b, () => b.place(t, i));
      if (v > bestV) { bestV = v; best = [t, i]; }
    }
  });
  return best;
}
/** One action for Honeycomb: the placement that leaves the most promising board. */
export function stepHive(b) {
  const best = chooseHive(b);
  if (!best) return null;
  b.place(best[0], best[1]);
  return { place: best };
}

/** Play until the run ends or `max` actions; returns the board. */
export function autoplay(b, max = 3000) {
  let last = null, sinceDeal = 0;
  for (let k = 0; k < max && b.status === "play"; k++) {
    if (b.variant === "chips") {
      const r = sinceDeal > 40 ? (b.deal() ? { deal: true } : null) : stepChips(b, last);
      if (!r) break;
      if (r.move) { last = r.move; sinceDeal++; } else { last = null; sinceDeal = 0; }
    } else if (!stepHive(b)) break;
    b.events.length = 0;
  }
  return b;
}
