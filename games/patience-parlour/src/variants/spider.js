// Spider: two decks' worth of cards in ten columns. Build down on any card one higher, but only a run of
// one suit moves as a whole; a full run from king to ace of one suit leaves the table. When you're out of
// ideas, deal a new card onto every column (not while a column is empty). One, two or four suits.
//
// State: { t: ten columns (bottom first), d: how many cards of each are face down, s: stock (top last, dealt
//          ten at a time), done: the full runs taken off (each its 13 cards), suits: 1 | 2 | 4 }
// Moves: { k: "mv", f, i, t }   cards from column f ("t0".."t9"), from card i on, to column t
//        { k: "deal" }          one card from the stock onto every column
import { suit, rank, top, deck, shuffled } from "../cards.js";

export const id = "spider";
export const opts = ["1", "2", "4"];
export const cols = 10;
const SUITS = { 1: [[0], 8], 2: [[0, 1], 4], 4: [[0, 1, 2, 3], 2] };

export function deal(seed, opt = "2") {
  const n = SUITS[opt] ? +opt : 2;
  const a = shuffled(deck(...SUITS[n]), seed);
  const t = [], d = [];
  let k = 0;
  for (let j = 0; j < 10; j++) { const len = j < 4 ? 6 : 5; t.push(a.slice(k, k + len)); d.push(len - 1); k += len; }
  return { t, d, s: a.slice(k), done: [], suits: n };
}
export const clone = (s) => ({ t: s.t.map((c) => c.slice()), d: s.d.slice(), s: s.s.slice(), done: s.done.slice(), suits: s.suits });
export const won = (s) => s.done.length === 8;

const num = (p) => +p.slice(1);
const follows = (lo, hi) => rank(hi) === rank(lo) + 1 && suit(hi) === suit(lo);
/** Where the run of one suit on top of column j starts. */
function runStart(s, j) {
  const c = s.t[j];
  let i = c.length - 1;
  while (i > s.d[j] && follows(c[i], c[i - 1])) i--;
  return i;
}
/** Take a full king-to-ace run off column j, if it ends in one; then the card below turns up. */
function sweep(s, j) {
  const c = s.t[j];
  if (c.length < 13) return;
  const i = c.length - 13;
  if (i < s.d[j] || rank(c[i]) !== 13) return;
  for (let k = i; k < c.length - 1; k++) if (!follows(c[k + 1], c[k])) return;
  s.done.push(c.splice(i));
  if (c.length && s.d[j] >= c.length) s.d[j] = c.length - 1;
}
const canDeal = (s) => s.s.length > 0 && s.t.every((c) => c.length > 0);

export function legal(s, m) {
  if (m.k === "deal") return canDeal(s);
  if (m.k !== "mv" || m.f === m.t || m.f[0] !== "t" || m.t[0] !== "t") return false;
  const a = num(m.f), b = num(m.t), c = s.t[a];
  if (!c || !s.t[b] || m.i == null || m.i >= c.length || m.i < runStart(s, a)) return false;
  const dst = s.t[b];
  return !dst.length || rank(top(dst)) === rank(c[m.i]) + 1;
}
export function apply(s, m) {
  if (m.k === "deal") {
    for (let j = 0; j < 10 && s.s.length; j++) s.t[j].push(s.s.pop());
    for (let j = 0; j < 10; j++) sweep(s, j);
    return;
  }
  const a = num(m.f), b = num(m.t), c = s.t[a];
  s.t[b].push(...c.splice(m.i));
  if (c.length && s.d[a] >= c.length) s.d[a] = c.length - 1;
  sweep(s, b);
}
export function safe() { return null; }

// ---- For the player -----------------------------------------------------------------------------------------
export function grab(s, p, i) {
  if (p[0] !== "t") return 0;
  const j = num(p), c = s.t[j];
  return i >= runStart(s, j) && i < c.length ? c.length - i : 0;
}
export function drop(s, p, i, t) {
  const m = { k: "mv", f: p, i, t };
  return legal(s, m) ? m : null;
}
export function tap(s, p, i) {
  if (p === "s") return canDeal(s) ? { k: "deal" } : null;
  if (!grab(s, p, i)) return null;
  const c = s.t[num(p)][i];
  // Best: on the same suit; then on any card one higher; then an empty column.
  let any = null, empty = null;
  for (let j = 0; j < 10; j++) {
    if ("t" + j === p) continue;
    const dst = s.t[j];
    if (!dst.length) { if (!empty && i > 0) empty = { k: "mv", f: p, i, t: "t" + j }; continue; }
    if (rank(top(dst)) !== rank(c) + 1) continue;
    if (suit(top(dst)) === suit(c)) return { k: "mv", f: p, i, t: "t" + j };
    if (!any) any = { k: "mv", f: p, i, t: "t" + j };
  }
  return any || empty;
}
export function finishable() { return false; }
export function finishMove() { return null; }
/** Why the stock won't deal, for a toast. */
export const dealBlocked = (s) => (s.s.length && !canDeal(s) ? "empty" : null);

// ---- For the solver -----------------------------------------------------------------------------------------
export function next(s) {
  const out = [];
  const add = (p, m) => out.push([p, out.length, m]);
  const empty = s.t.findIndex((c) => !c.length);
  for (let a = 0; a < 10; a++) {
    const c = s.t[a];
    if (!c.length) continue;
    const r0 = runStart(s, a);
    const base = c[r0], under = r0 > 0 ? c[r0 - 1] : -1;
    const exposes = r0 > 0 && r0 === s.d[a]; // moving the whole run turns a card up
    const onParent = under >= 0 && r0 > s.d[a] && rank(under) === rank(base) + 1; // already on a card one higher
    for (let b = 0; b < 10; b++) {
      if (b === a || !s.t[b].length) continue;
      const y = top(s.t[b]);
      // Which card of the run goes on y (only one rank fits).
      const i = c.length - 1 - (rank(y) - 1 - rank(top(c)));
      if (i < r0 || i >= c.length || rank(c[i]) + 1 !== rank(y)) continue;
      const same = suit(y) === suit(c[i]);
      if (i === r0) {
        if (same) add(exposes ? 0 : onParent && suit(under) === suit(base) ? 9 : 1, { k: "mv", f: "t" + a, i, t: "t" + b });
        else if (exposes || r0 === 0) add(exposes ? 2 : 3, { k: "mv", f: "t" + a, i, t: "t" + b });
        else if (!onParent) add(4, { k: "mv", f: "t" + a, i, t: "t" + b });
      } else if (same) add(2.5, { k: "mv", f: "t" + a, i, t: "t" + b }); // part of a run onto its own suit
    }
    if (empty >= 0 && r0 > 0) {
      add(exposes ? 5 : 6, { k: "mv", f: "t" + a, i: r0, t: "t" + empty });
    }
  }
  if (canDeal(s)) add(8, { k: "deal" });
  out.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  return out.map((x) => x[2]);
}
/** Cards face down, breaks in the columns, cards still to deal, runs not yet off. */
export function h(s) {
  let v = (8 - s.done.length) * 6 + s.s.length * 0.6;
  for (let j = 0; j < 10; j++) {
    const c = s.t[j];
    v += s.d[j] * 3;
    for (let k = s.d[j] + 1; k < c.length; k++) if (!follows(c[k], c[k - 1])) v += rank(c[k - 1]) === rank(c[k]) + 1 ? 0.3 : 1;
    if (!c.length) v -= 2;
  }
  return v;
}
export function key(s) {
  const cs = s.t.map((c, j) => s.d[j] + ":" + String.fromCharCode(...c.map((x) => (x % 52) + 48))).sort();
  return cs.join("|") + "/" + s.s.length + "/" + s.done.length;
}

// ---- For the screen -----------------------------------------------------------------------------------------
export function view(s) {
  const piles = [];
  for (let j = 0; j < 10; j++) piles.push({ id: "t" + j, x: j, y: 0, cards: s.t[j], up: s.d[j], fan: "down", slot: true, mark: "" });
  // The stock in the bottom right corner, one small stack per deal left; the full runs in the bottom left.
  piles.push({ id: "s", x: 9, y: "bottom", cards: s.s, up: s.s.length, slot: false, mark: "", fan: "deals" });
  piles.push({ id: "done", x: 0, y: "bottom", cards: s.done.map((r) => r[0]), up: 0, fan: "runs" });
  return piles;
}
