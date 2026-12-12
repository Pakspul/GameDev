// Cards as plain integers, so states are small arrays that copy, compare and save cheaply.
//
//   id = copy × 52 + suit × 13 + (rank − 1)
//
// suit 0 ♠ spades, 1 ♥ hearts, 2 ♦ diamonds, 3 ♣ clubs; rank 1 (ace) to 13 (king). One deck is ids 0–51.
// Spider plays with two decks' worth of cards, and with one or two suits it has eight or four copies of a
// suit: copy tells those apart, so every card on the table has an id of its own (the renderer animates by id).
import { rng } from "./rng.js";

export const suit = (c) => ((c / 13) | 0) % 4;
export const rank = (c) => (c % 13) + 1;
export const red = (c) => { const s = ((c / 13) | 0) % 4; return s === 1 || s === 2; };
/** The card of `suit` and `rank` in the first deck. */
export const card = (s, r) => s * 13 + r - 1;
export const top = (a) => a[a.length - 1];

/** Cards of the given suits, `copies` of each suit. */
export function deck(suits = [0, 1, 2, 3], copies = 1) {
  const out = [];
  const per = {};
  for (let k = 0; k < copies; k++) for (const s of suits) {
    const n = per[s] = (per[s] || 0);
    per[s]++;
    for (let r = 0; r < 13; r++) out.push(n * 52 + s * 13 + r);
  }
  return out;
}

/** A shuffled copy of `cards` from `seed` (Fisher–Yates). FROZEN, like rng.js. */
export function shuffled(cards, seed) {
  const R = rng(seed), a = cards.slice();
  for (let i = a.length - 1; i > 0; i--) { const j = R.int(i + 1); const t = a[i]; a[i] = a[j]; a[j] = t; }
  return a;
}

/** Kings 13 and aces 1 are next to each other in TriPeaks; in every game ranks one apart are. */
export const adjacent = (a, b, wrap = false) => { const d = Math.abs(rank(a) - rank(b)); return d === 1 || (wrap && d === 12); };

export const RANKS = ["", "A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
export const SUIT_CHARS = ["♠", "♥", "♦", "♣"];
