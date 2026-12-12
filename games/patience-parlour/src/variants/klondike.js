// Klondike, the solitaire most people mean: seven columns, the first card of each face up, build down in
// alternating colours, kings into empty columns, aces up to the foundations by suit. Draw one or three
// cards at a time from the stock, as many passes as you like.
//
// State: { t: seven columns (bottom first), d: how many cards of each are face down, s: stock (top last),
//          w: waste (top last), f: cards on each suit's foundation, draw: 1 | 3, pass: passes through the stock }
// Moves: { k: "draw" }                          the next card(s) from the stock, or the waste back when it's empty
//        { k: "mv", f, i?, t, d? }              cards from pile f ("t0".."t6", "w", "f0".."f3"; i: from which card
//                                               of a column) to pile t; d: draws first (the solver's shortcut)
import { suit, rank, red, card, top, deck, shuffled } from "../cards.js";

export const id = "klondike";
export const opts = ["1", "3"];
export const cols = 7;

export function deal(seed, opt = "1") {
  const a = shuffled(deck(), seed);
  const t = [], d = [];
  let k = 0;
  for (let i = 0; i < 7; i++) { t.push(a.slice(k, k + i + 1)); d.push(i); k += i + 1; }
  return { t, d, s: a.slice(k), w: [], f: [0, 0, 0, 0], draw: opt === "3" ? 3 : 1, pass: 0 };
}
export const clone = (s) => ({ t: s.t.map((c) => c.slice()), d: s.d.slice(), s: s.s.slice(), w: s.w.slice(), f: s.f.slice(), draw: s.draw, pass: s.pass });
export const won = (s) => s.f[0] + s.f[1] + s.f[2] + s.f[3] === 52;

function draw(s) {
  if (s.s.length) { for (let n = 0; n < s.draw && s.s.length; n++) s.w.push(s.s.pop()); }
  else if (s.w.length) { s.s = s.w.reverse(); s.w = []; s.pass++; }
}
const col = (p) => (p[0] === "t" ? +p.slice(1) : -1);
/** The cards a move takes from its pile, or null. */
function take(s, f, i) {
  if (f === "w") return s.w.length ? [top(s.w)] : null;
  if (f[0] === "f") { const su = +f[1]; return s.f[su] ? [card(su, s.f[su])] : null; }
  const c = s.t[col(f)];
  if (!c || i == null || i < s.d[col(f)] || i >= c.length) return null;
  return c.slice(i);
}
const onFoundation = (s, c) => s.f[suit(c)] === rank(c) - 1;
const onColumn = (s, j, c) => {
  const x = top(s.t[j]);
  return x === undefined ? rank(c) === 13 : rank(x) === rank(c) + 1 && red(x) !== red(c);
};
function fits(s, cards, t) {
  if (t[0] === "f") return cards.length === 1 && +t[1] === suit(cards[0]) && onFoundation(s, cards[0]);
  const j = col(t);
  return j >= 0 && j < 7 && onColumn(s, j, cards[0]);
}

export function legal(s, m) {
  if (m.k === "draw") return s.s.length > 0 || s.w.length > 0;
  if (m.k !== "mv" || m.f === m.t) return false;
  let x = s;
  if (m.d) { x = clone(s); for (let n = 0; n < m.d; n++) draw(x); }
  const cards = take(x, m.f, m.i);
  return !!cards && fits(x, cards, m.t);
}
export function apply(s, m) {
  if (m.k === "draw") { draw(s); return; }
  for (let n = 0; n < (m.d || 0); n++) draw(s);
  let cards;
  if (m.f === "w") cards = [s.w.pop()];
  else if (m.f[0] === "f") { const su = +m.f[1]; cards = [card(su, s.f[su])]; s.f[su]--; }
  else {
    const j = col(m.f), c = s.t[j];
    cards = c.splice(m.i);
    if (c.length && s.d[j] >= c.length) s.d[j] = c.length - 1; // the card below turns face up
  }
  if (m.t[0] === "f") s.f[+m.t[1]]++;
  else s.t[col(m.t)].push(...cards);
}

// ---- For the player -----------------------------------------------------------------------------------------
/** How many cards a finger can pick up at card i of pile p. */
export function grab(s, p, i) {
  if (p === "w") return s.w.length && i === s.w.length - 1 ? 1 : 0;
  if (p[0] === "f") return s.f[+p[1]] ? 1 : 0;
  const j = col(p);
  return j >= 0 && i >= s.d[j] && i < s.t[j].length ? s.t[j].length - i : 0;
}
/** The move for dropping the cards from (p, i) on pile t, or null. */
export function drop(s, p, i, t) {
  const m = { k: "mv", f: p, t };
  if (p[0] === "t") m.i = i;
  return legal(s, m) ? m : null;
}
/** What a tap on card i of pile p does: draw from the stock, or send the cards to the best place. */
export function tap(s, p, i) {
  if (p === "s") return s.s.length || s.w.length ? { k: "draw" } : null;
  const n = grab(s, p, i);
  if (!n) return null;
  const m = (t) => drop(s, p, i, t);
  if (n === 1 && p[0] !== "f") { const f = m("f" + suit(p === "w" ? top(s.w) : s.t[col(p)][i])); if (f) return f; }
  // A column that takes it: one with cards first, then an empty one (not for a king already at the bottom).
  for (let j = 0; j < 7; j++) if (s.t[j].length && "t" + j !== p) { const x = m("t" + j); if (x) return x; }
  if (p[0] === "t" && i === 0) return null;
  for (let j = 0; j < 7; j++) if (!s.t[j].length) { const x = m("t" + j); if (x) return x; }
  return null;
}
/** Every card can go up without thinking: nothing face down, nothing left in the stock. */
export function finishable(s) { return !s.s.length && !s.w.length && s.d.every((x) => x === 0) && !won(s); }
/** The next card to send up when finishing: the lowest one that can go. */
export function finishMove(s) {
  let best = null, r = 99;
  for (let j = 0; j < 7; j++) {
    const c = s.t[j], x = top(c);
    if (c.length && onFoundation(s, x) && rank(x) < r) { r = rank(x); best = { k: "mv", f: "t" + j, i: c.length - 1, t: "f" + suit(x) }; }
  }
  if (s.w.length && onFoundation(s, top(s.w)) && rank(top(s.w)) < r) best = { k: "mv", f: "w", t: "f" + suit(top(s.w)) };
  return best;
}

// ---- For the solver -----------------------------------------------------------------------------------------
/** Every card the stock can bring to the top of the waste without anything else changing, with the draws it takes. */
export function talon(s) {
  const out = [], seen = new Set();
  if (s.w.length) { out.push({ c: top(s.w), d: 0 }); seen.add(top(s.w)); }
  const total = s.s.length + s.w.length;
  if (!total) return out;
  const x = { s: s.s.slice(), w: s.w.slice(), draw: s.draw, pass: 0 };
  for (let d = 1; d <= 2 * total + 4; d++) {
    draw(x);
    if (x.w.length && !seen.has(top(x.w))) { seen.add(top(x.w)); out.push({ c: top(x.w), d }); }
    if (x.s.length === s.s.length && x.w.length === s.w.length) break;
  }
  return out;
}
/** Safe to play at once: a card up to its foundation when nothing could still want to go on it. */
export function safe(s) {
  const ok = (c) => {
    if (!onFoundation(s, c)) return false;
    const r = rank(c);
    if (r <= 2) return true;
    const a = red(c) ? s.f[0] : s.f[1], b = red(c) ? s.f[3] : s.f[2];
    return a >= r - 1 && b >= r - 1;
  };
  for (let j = 0; j < 7; j++) { const c = s.t[j]; if (c.length && ok(top(c))) return { k: "mv", f: "t" + j, i: c.length - 1, t: "f" + suit(top(c)) }; }
  if (s.w.length && ok(top(s.w))) return { k: "mv", f: "w", t: "f" + suit(top(s.w)) };
  return null;
}
export function next(s) {
  const out = [];
  const add = (p, m) => out.push([p, out.length, m]);
  const empties = [];
  for (let j = 0; j < 7; j++) if (!s.t[j].length) empties.push(j);
  // Is there a king somewhere that wants an empty column?
  for (let a = 0; a < 7; a++) {
    const c = s.t[a];
    if (!c.length) continue;
    const t = top(c);
    if (onFoundation(s, t)) add(0, { k: "mv", f: "t" + a, i: c.length - 1, t: "f" + suit(t) });
    for (let i = s.d[a]; i < c.length; i++) {
      const x = c[i], whole = i === s.d[a];
      // Only a whole face-up run, unless what it uncovers can go up.
      if (!whole && !onFoundation(s, c[i - 1])) continue;
      for (let b = 0; b < 7; b++) {
        if (b === a) continue;
        if (!s.t[b].length) {
          if (rank(x) !== 13 || i === 0 || b !== empties[0]) continue;
          add(s.d[a] ? 3 : 6, { k: "mv", f: "t" + a, i, t: "t" + b });
        } else if (onColumn(s, b, x)) {
          add(whole ? (s.d[a] ? 2 - s.d[a] * 0.01 : i === 0 ? 5 : 7) : 2.5, { k: "mv", f: "t" + a, i, t: "t" + b });
        }
      }
    }
  }
  for (const { c, d } of talon(s)) {
    if (onFoundation(s, c)) add(1 + d * 0.001, { k: "mv", f: "w", t: "f" + suit(c), d });
    for (let b = 0; b < 7; b++) {
      if (!s.t[b].length) { if (rank(c) === 13 && b === empties[0]) add(4 + d * 0.001, { k: "mv", f: "w", t: "t" + b, d }); }
      else if (onColumn(s, b, c)) add(4 + d * 0.001, { k: "mv", f: "w", t: "t" + b, d });
    }
  }
  out.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  return out.map((x) => x[2]);
}
export function key(s) {
  const cs = s.t.map((c, j) => s.d[j] + ":" + String.fromCharCode(...c.map((x) => x + 48))).sort();
  return cs.join("|") + "/" + String.fromCharCode(...s.s.map((x) => x + 48)) + "/" + String.fromCharCode(...s.w.map((x) => x + 48)) + "/" + s.f.join(",");
}

// ---- For the screen -----------------------------------------------------------------------------------------
/** Where every pile goes, in card widths (x) and card heights (y). */
export function view(s) {
  const piles = [
    { id: "s", x: 0, y: 0, cards: s.s, up: s.s.length, slot: true, mark: s.w.length ? "redeal" : "" },
    { id: "w", x: 1, y: 0, cards: s.w, up: 0, fan: s.draw === 3 ? "right3" : null },
  ];
  for (let su = 0; su < 4; su++) piles.push({ id: "f" + su, x: 3 + su, y: 0, cards: Array.from({ length: s.f[su] }, (_, r) => card(su, r + 1)), up: 0, slot: true, mark: "suit" + su });
  for (let j = 0; j < 7; j++) piles.push({ id: "t" + j, x: j, y: 1.18, cards: s.t[j], up: s.d[j], fan: "down", slot: true, mark: "K" });
  return piles;
}
