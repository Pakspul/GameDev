// Pyramid: 28 cards in a pyramid, all face up. Take away two cards that add up to 13 (a jack is 11, a queen
// 12; a king is 13 on its own). A card can go once nothing lies on it. The top card of the waste plays too.
// Three times through the stock. Clear the pyramid to win.
//
// State: { p: the pyramid, 28 places row by row (−1 once taken), s: stock (top last), w: waste (top last),
//          pass: times the waste went back into the stock (at most PASSES − 1) }
// Moves: { k: "pair", a, b }   two cards ("p0".."p27" or "w") that make 13
//        { k: "king", a }      a king
//        { k: "draw" }         the next stock card onto the waste, or the waste back when the stock is empty
import { rank, top, deck, shuffled } from "../cards.js";

export const id = "pyramid";
export const opts = [""];
export const cols = 7;
export const PASSES = 3;
const row = (i) => Math.floor((Math.sqrt(8 * i + 1) - 1) / 2);
/** The two places lying on place i (none for the bottom row). */
export const COVER = Array.from({ length: 28 }, (_, i) => {
  const r = row(i), j = i - (r * (r + 1)) / 2;
  return r === 6 ? [] : [((r + 1) * (r + 2)) / 2 + j, ((r + 1) * (r + 2)) / 2 + j + 1];
});

export function deal(seed) {
  const a = shuffled(deck(), seed);
  return { p: a.slice(0, 28), s: a.slice(28), w: [], pass: 0 };
}
export const clone = (s) => ({ p: s.p.slice(), s: s.s.slice(), w: s.w.slice(), pass: s.pass });
export const won = (s) => s.p.every((c) => c < 0);
export const free = (s, i) => s.p[i] >= 0 && COVER[i].every((k) => s.p[k] < 0);
/** The card at a place, if it can be played now. */
function at(s, a) {
  if (a === "w") return s.w.length ? top(s.w) : -1;
  if (a[0] !== "p") return -1;
  const i = +a.slice(1);
  return free(s, i) ? s.p[i] : -1;
}
const canDraw = (s) => s.s.length > 0 || (s.w.length > 0 && s.pass < PASSES - 1);

export function legal(s, m) {
  if (m.k === "draw") return canDraw(s);
  if (m.k === "king") { const c = at(s, m.a); return c >= 0 && rank(c) === 13; }
  if (m.k !== "pair" || m.a === m.b) return false;
  const x = at(s, m.a), y = at(s, m.b);
  return x >= 0 && y >= 0 && rank(x) + rank(y) === 13;
}
function remove(s, a) { if (a === "w") s.w.pop(); else s.p[+a.slice(1)] = -1; }
export function apply(s, m) {
  if (m.k === "draw") {
    if (s.s.length) s.w.push(s.s.pop());
    else { s.s = s.w.reverse(); s.w = []; s.pass++; }
  } else if (m.k === "king") remove(s, m.a);
  else { remove(s, m.a); remove(s, m.b); }
}

// ---- For the player -----------------------------------------------------------------------------------------
export function grab(s, p) { return at(s, p) >= 0 ? 1 : 0; }
/** Dropping a card on another one pairs them. */
export function drop(s, p, i, t) {
  const m = { k: "pair", a: p, b: t };
  return legal(s, m) ? m : null;
}
/** A tap draws from the stock or takes a king; other cards are picked (game.js pairs them with the next tap). */
export function tap(s, p) {
  if (p === "s") return canDraw(s) ? { k: "draw" } : null;
  const c = at(s, p);
  return c >= 0 && rank(c) === 13 ? { k: "king", a: p } : null;
}
export function finishable() { return false; }
export function finishMove() { return null; }
/** Every card that can be played now, as places. */
export function open(s) {
  const out = [];
  for (let i = 0; i < 28; i++) if (free(s, i)) out.push("p" + i);
  if (s.w.length) out.push("w");
  return out;
}
/** No pair, no king, nothing left to draw: the game is over. */
export function over(s) {
  if (won(s) || canDraw(s)) return false;
  return next(s).length === 0 && !safe(s);
}

// ---- For the solver -----------------------------------------------------------------------------------------
export function safe(s) {
  for (const a of open(s)) if (rank(at(s, a)) === 13) return { k: "king", a };
  return null;
}
export function next(s) {
  const out = [], o = open(s);
  for (let x = 0; x < o.length; x++) for (let y = x + 1; y < o.length; y++) {
    if (rank(at(s, o[x])) + rank(at(s, o[y])) === 13) out.push({ k: "pair", a: o[x], b: o[y] });
  }
  out.sort((m, n) => (m.b === "w") - (n.b === "w"));
  if (canDraw(s)) out.push({ k: "draw" });
  return out;
}
export function key(s) {
  return s.p.map((c) => (c < 0 ? "." : "x")).join("") + "/" + s.s.length + "/" + s.pass + "/" + String.fromCharCode(...s.w.map((x) => x + 48));
}

// ---- For the screen -----------------------------------------------------------------------------------------
export function view(s) {
  const piles = [];
  for (let i = 0; i < 28; i++) {
    if (s.p[i] < 0) continue;
    const r = row(i), j = i - (r * (r + 1)) / 2;
    piles.push({ id: "p" + i, x: (6 - r) / 2 + j, y: r * 0.5, cards: [s.p[i]], up: 0, dim: !free(s, i) });
  }
  piles.push({ id: "s", x: 2, y: 4.35, cards: s.s, up: s.s.length, slot: true, mark: s.pass < PASSES - 1 && s.w.length ? "redeal" : "", left: PASSES - 1 - s.pass });
  piles.push({ id: "w", x: 4, y: 4.35, cards: s.w, up: 0, slot: true, mark: "" });
  return piles;
}
