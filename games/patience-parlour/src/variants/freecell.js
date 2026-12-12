// FreeCell: every card face up from the start, eight columns, four free cells that hold one card each.
// Build down in alternating colours; a stack moves as a whole when there are enough free cells and empty
// columns to move it one card at a time. Nearly every deal can be won, so it's all skill.
//
// State: { t: eight columns (bottom first), c: four free cells (−1 when empty), f: cards on each suit's foundation }
// Moves: { k: "mv", f, i?, t }   cards from pile f ("t0".."t7", "c0".."c3") to pile t ("t…", "c…", "f0".."f3")
import { suit, rank, red, card, top, deck, shuffled } from "../cards.js";

export const id = "freecell";
export const opts = [""];
export const cols = 8;

export function deal(seed) {
  const a = shuffled(deck(), seed);
  const t = [[], [], [], [], [], [], [], []];
  a.forEach((c, k) => t[k % 8].push(c));
  return { t, c: [-1, -1, -1, -1], f: [0, 0, 0, 0] };
}
export const clone = (s) => ({ t: s.t.map((c) => c.slice()), c: s.c.slice(), f: s.f.slice() });
export const won = (s) => s.f[0] + s.f[1] + s.f[2] + s.f[3] === 52;

const num = (p) => +p.slice(1);
const onFoundation = (s, c) => s.f[suit(c)] === rank(c) - 1;
const builds = (lo, hi) => rank(hi) === rank(lo) + 1 && red(hi) !== red(lo);
/** The most cards one move can carry: (free cells + 1) × 2 per empty column (not counting the one moved into). */
export function capacity(s, toEmpty) {
  const cells = s.c.filter((x) => x < 0).length;
  let e = s.t.filter((c) => !c.length).length;
  if (toEmpty) e--;
  return (cells + 1) * 2 ** Math.max(0, e);
}
function take(s, f, i) {
  if (f[0] === "c") { const x = s.c[num(f)]; return x >= 0 ? [x] : null; }
  if (f[0] !== "t") return null;
  const c = s.t[num(f)];
  if (!c || i == null || i < 0 || i >= c.length) return null;
  for (let k = i; k < c.length - 1; k++) if (!builds(c[k + 1], c[k])) return null;
  return c.slice(i);
}
export function legal(s, m) {
  if (m.k !== "mv" || m.f === m.t) return false;
  const cards = take(s, m.f, m.i);
  if (!cards) return false;
  const t = m.t;
  if (t[0] === "f") return cards.length === 1 && num(t) === suit(cards[0]) && onFoundation(s, cards[0]);
  if (t[0] === "c") return cards.length === 1 && s.c[num(t)] < 0;
  const dst = s.t[num(t)];
  if (!dst) return false;
  if (!dst.length) return cards.length <= capacity(s, true);
  return builds(cards[0], top(dst)) && cards.length <= capacity(s, false);
}
export function apply(s, m) {
  let cards;
  if (m.f[0] === "c") { cards = [s.c[num(m.f)]]; s.c[num(m.f)] = -1; }
  else cards = s.t[num(m.f)].splice(m.i);
  if (m.t[0] === "f") s.f[num(m.t)]++;
  else if (m.t[0] === "c") s.c[num(m.t)] = cards[0];
  else s.t[num(m.t)].push(...cards);
}

/** Safe to play at once (and the game does, like most FreeCells): nothing could still want to go on it. */
export function safe(s) {
  const ok = (c) => {
    if (!onFoundation(s, c)) return false;
    const r = rank(c);
    if (r <= 2) return true;
    const a = red(c) ? s.f[0] : s.f[1], b = red(c) ? s.f[3] : s.f[2];
    return a >= r - 1 && b >= r - 1;
  };
  for (let k = 0; k < 4; k++) if (s.c[k] >= 0 && ok(s.c[k])) return { k: "mv", f: "c" + k, t: "f" + suit(s.c[k]) };
  for (let j = 0; j < 8; j++) { const c = s.t[j]; if (c.length && ok(top(c))) return { k: "mv", f: "t" + j, i: c.length - 1, t: "f" + suit(top(c)) }; }
  return null;
}
export const autos = safe;

// ---- For the player -----------------------------------------------------------------------------------------
export function grab(s, p, i) {
  if (p[0] === "c") return s.c[num(p)] >= 0 ? 1 : 0;
  if (p[0] !== "t") return 0;
  const cards = take(s, p, i);
  return cards ? cards.length : 0;
}
export function drop(s, p, i, t) {
  const m = { k: "mv", f: p, t };
  if (p[0] === "t") m.i = i;
  return legal(s, m) ? m : null;
}
export function tap(s, p, i) {
  const n = grab(s, p, i);
  if (!n) return null;
  const m = (t) => drop(s, p, i, t);
  const c = p[0] === "c" ? s.c[num(p)] : s.t[num(p)][i];
  if (n === 1) { const f = m("f" + suit(c)); if (f) return f; }
  for (let j = 0; j < 8; j++) if (s.t[j].length && "t" + j !== p) { const x = m("t" + j); if (x) return x; }
  if (!(p[0] === "t" && i === 0)) for (let j = 0; j < 8; j++) if (!s.t[j].length) { const x = m("t" + j); if (x) return x; }
  if (n === 1 && p[0] === "t") for (let k = 0; k < 4; k++) if (s.c[k] < 0) return m("c" + k);
  return null;
}
/** Every column is in order (each card lower than the one under it): the rest can go up by itself. */
export function finishable(s) {
  if (won(s)) return false;
  return s.t.every((c) => c.every((x, k) => k === 0 || rank(x) < rank(c[k - 1])));
}
export function finishMove(s) {
  let best = null, r = 99;
  for (let k = 0; k < 4; k++) { const x = s.c[k]; if (x >= 0 && onFoundation(s, x) && rank(x) < r) { r = rank(x); best = { k: "mv", f: "c" + k, t: "f" + suit(x) }; } }
  for (let j = 0; j < 8; j++) { const c = s.t[j], x = top(c); if (c.length && onFoundation(s, x) && rank(x) < r) { r = rank(x); best = { k: "mv", f: "t" + j, i: c.length - 1, t: "f" + suit(x) }; } }
  return best;
}

// ---- For the solver: whole runs move at once, like a player's moves --------------------------------------
export function next(s) {
  const out = [];
  const add = (p, m) => out.push([p, out.length, m]);
  const freeCell = s.c.indexOf(-1);
  const empty = s.t.findIndex((c) => !c.length);
  for (let k = 0; k < 4; k++) {
    const x = s.c[k];
    if (x < 0) continue;
    if (onFoundation(s, x)) add(0, { k: "mv", f: "c" + k, t: "f" + suit(x) });
    for (let b = 0; b < 8; b++) if (s.t[b].length && builds(x, top(s.t[b]))) add(1, { k: "mv", f: "c" + k, t: "t" + b });
    if (empty >= 0) add(4, { k: "mv", f: "c" + k, t: "t" + empty });
  }
  const capE = capacity(s, true), capN = capacity(s, false);
  for (let a = 0; a < 8; a++) {
    const c = s.t[a];
    if (!c.length) continue;
    const x = top(c), last = c.length - 1;
    let run = last; // where the ordered run on top starts
    while (run > 0 && builds(c[run], c[run - 1])) run--;
    if (onFoundation(s, x)) add(0, { k: "mv", f: "t" + a, i: last, t: "f" + suit(x) });
    for (let b = 0; b < 8; b++) {
      if (b === a || !s.t[b].length) continue;
      const y = top(s.t[b]);
      const i = c.length - 1 - (rank(y) - 1 - rank(x)); // the card of the run that goes on y
      if (i < run || i > last || !builds(c[i], y) || last - i + 1 > capN) continue;
      add(i === run ? (run === 0 ? 5 : 1.5) : 6, { k: "mv", f: "t" + a, i, t: "t" + b });
    }
    if (empty >= 0 && run > 0) add(4.5, { k: "mv", f: "t" + a, i: Math.max(run, c.length - capE), t: "t" + empty });
    if (freeCell >= 0) add(run === last ? 3 : 7, { k: "mv", f: "t" + a, i: last, t: "c" + freeCell });
  }
  out.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  return out.map((x) => x[2]);
}
/** How far from won it looks: cards still to go up, cards lying on top of lower cards, full cells, few empty columns. */
export function h(s) {
  let v = (52 - s.f[0] - s.f[1] - s.f[2] - s.f[3]) * 1;
  for (const c of s.t) {
    let low = 99;
    for (let k = 0; k < c.length; k++) {
      const r = rank(c[k]);
      if (r > low) v += 1;      // above a lower card: it has to move before that one can go up
      low = Math.min(low, r);
      if (k && !builds(c[k], c[k - 1])) v += 0.5;
    }
    if (!c.length) v -= 1;
  }
  for (const x of s.c) if (x >= 0) v += 0.5;
  return v;
}
export function key(s) {
  const cs = s.t.map((c) => String.fromCharCode(...c.map((x) => x + 48))).sort();
  return cs.join("|") + "/" + s.c.filter((x) => x >= 0).sort((a, b) => a - b).join(",") + "/" + s.f.join(",");
}

// ---- For the screen -----------------------------------------------------------------------------------------
export function view(s) {
  const piles = [];
  for (let k = 0; k < 4; k++) piles.push({ id: "c" + k, x: k, y: 0, cards: s.c[k] >= 0 ? [s.c[k]] : [], up: 0, slot: true, mark: "cell" });
  for (let su = 0; su < 4; su++) piles.push({ id: "f" + su, x: 4 + su, y: 0, cards: Array.from({ length: s.f[su] }, (_, r) => card(su, r + 1)), up: 0, slot: true, mark: "suit" + su });
  for (let j = 0; j < 8; j++) piles.push({ id: "t" + j, x: j, y: 1.18, cards: s.t[j], up: 0, fan: "down", slot: true, mark: "" });
  return piles;
}
