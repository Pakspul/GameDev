// TriPeaks: three peaks of cards, only the bottom row face up. Play a card that is one higher or one lower
// than the waste card (a king and an ace are next to each other), and it becomes the new waste card. A card
// turns up once nothing lies on it. Stuck? Draw from the stock. Clear all three peaks to win; long chains
// of cards without drawing score the most.
//
// State: { p: the peaks, 28 places (−1 once played), s: stock (top last), w: waste (top last),
//          chain: cards played since the last draw, best: the longest chain, score }
// Moves: { k: "play", a: "p0".."p27" }   a card onto the waste
//        { k: "draw" }                   the next stock card onto the waste
import { adjacent, top, deck, shuffled } from "../cards.js";

export const id = "tripeaks";
export const opts = [""];
export const cols = 10;
// Rows: 3 peak tops (0–2), 6 (3–8), 9 (9–17), 10 face up at the bottom (18–27).
const ROW = (i) => (i < 3 ? 0 : i < 9 ? 1 : i < 18 ? 2 : 3);
export const COVER = Array.from({ length: 28 }, (_, i) => {
  if (i < 3) return [3 + 2 * i, 4 + 2 * i];
  if (i < 9) { const k = i - 3, pk = k >> 1, q = k & 1; return [9 + 3 * pk + q, 10 + 3 * pk + q]; }
  if (i < 18) return [i + 9, i + 10];
  return [];
});
const X = Array.from({ length: 28 }, (_, i) => {
  if (i < 3) return 3 * i + 1.5;
  if (i < 9) { const k = i - 3; return 3 * (k >> 1) + 1 + (k & 1); }
  if (i < 18) return i - 9 + 0.5;
  return i - 18;
});
export const SCORE = { card: 10, chain: 5, peak: 150, cleared: 500 };

export function deal(seed) {
  const a = shuffled(deck(), seed);
  return { p: a.slice(0, 28), w: [a[28]], s: a.slice(29), chain: 0, best: 0, score: 0 };
}
export const clone = (s) => ({ p: s.p.slice(), s: s.s.slice(), w: s.w.slice(), chain: s.chain, best: s.best, score: s.score });
export const won = (s) => s.p.every((c) => c < 0);
export const free = (s, i) => s.p[i] >= 0 && COVER[i].every((k) => s.p[k] < 0);

export function legal(s, m) {
  if (m.k === "draw") return s.s.length > 0;
  if (m.k !== "play" || !m.a || m.a[0] !== "p") return false;
  const i = +m.a.slice(1);
  return free(s, i) && adjacent(s.p[i], top(s.w), true);
}
export function apply(s, m) {
  if (m.k === "draw") { s.w.push(s.s.pop()); s.chain = 0; return; }
  const i = +m.a.slice(1);
  s.w.push(s.p[i]);
  s.p[i] = -1;
  s.chain++;
  s.best = Math.max(s.best, s.chain);
  s.score += SCORE.card + SCORE.chain * (s.chain - 1);
  if (i < 3) s.score += won(s) ? SCORE.cleared : SCORE.peak;
}

// ---- For the player -----------------------------------------------------------------------------------------
export function grab(s, p) { return p[0] === "p" && free(s, +p.slice(1)) ? 1 : 0; }
/** Dropping a card on the waste plays it. */
export function drop(s, p, i, t) { return t === "w" && legal(s, { k: "play", a: p }) ? { k: "play", a: p } : null; }
export function tap(s, p) {
  if (p === "s") return s.s.length ? { k: "draw" } : null;
  const m = { k: "play", a: p };
  return legal(s, m) ? m : null;
}
export function finishable() { return false; }
export function finishMove() { return null; }
export function over(s) { return !won(s) && !s.s.length && next(s).length === 0; }

// ---- For the solver -----------------------------------------------------------------------------------------
export function safe() { return null; }
export function next(s) {
  const out = [];
  for (let i = 27; i >= 0; i--) if (free(s, i) && adjacent(s.p[i], top(s.w), true)) out.push({ k: "play", a: "p" + i });
  if (s.s.length) out.push({ k: "draw" });
  return out;
}
export function key(s) { return s.p.map((c) => (c < 0 ? "." : "x")).join("") + "/" + s.s.length + "/" + top(s.w); }

// ---- For the screen -----------------------------------------------------------------------------------------
export function view(s) {
  const piles = [];
  for (let i = 0; i < 28; i++) {
    if (s.p[i] < 0) continue;
    piles.push({ id: "p" + i, x: X[i], y: ROW(i) * 0.5, cards: [s.p[i]], up: free(s, i) ? 0 : 1 });
  }
  piles.push({ id: "s", x: 2.6, y: 2.95, cards: s.s, up: s.s.length, slot: true, mark: "", fan: "stockRight" });
  piles.push({ id: "w", x: 6.2, y: 2.95, cards: s.w, up: 0, slot: true, mark: "" });
  return piles;
}
