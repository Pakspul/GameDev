// The autoplayer. It looks one move ahead: it lists moves (every rectangle of one colour as a loop, the
// longest line through each group of dots, and every pair of neighbours), plays each on a copy, and keeps
// the one that brings the goals closest, with a little weight for squares it leaves ready to loop, most of
// all around fireflies. Levels use it to prove a level can be won, and to set the move limit and par.
//
// FROZEN with levels.js: the move limit and par of every level come from how this plays.
import { CONFIG } from "./config.js";
import { mix32 } from "./rng.js";
import { COLS, ROWS, N, GCOLS, GROWS, colOf, rowOf, gapAt } from "./core.js";

/** A rectangle's edge as a closed path, clockwise from its top-left dot. */
function ring(r0, c0, h, w) {
  const p = [];
  for (let c = c0; c < c0 + w; c++) p.push(r0 * COLS + c);
  for (let r = r0 + 1; r < r0 + h; r++) p.push(r * COLS + c0 + w - 1);
  for (let c = c0 + w - 2; c >= c0; c--) p.push((r0 + h - 1) * COLS + c);
  for (let r = r0 + h - 2; r > r0; r--) p.push(r * COLS + c0);
  p.push(p[0]);
  return p;
}

export function candidates(game) {
  const cells = game.cells, out = [];
  // Loops: the edge of every rectangle (2×2 and up) whose edge is all one colour.
  for (let h = 2; h <= ROWS; h++) for (let w = 2; w <= COLS; w++)
    for (let r0 = 0; r0 + h <= ROWS; r0++) for (let c0 = 0; c0 + w <= COLS; c0++) {
      const v = cells[r0 * COLS + c0];
      const p = ring(r0, c0, h, w);
      let ok = true;
      for (const i of p) if (cells[i] !== v) { ok = false; break; }
      if (ok) out.push(p);
    }
  // Every pair of neighbours.
  for (let i = 0; i < N; i++) {
    if (colOf(i) < COLS - 1 && cells[i + 1] === cells[i]) out.push([i, i + 1]);
    if (rowOf(i) < ROWS - 1 && cells[i + COLS] === cells[i]) out.push([i, i + COLS]);
  }
  // The longest line through each group of three or more (a capped search).
  const seen = new Uint8Array(N);
  for (let s = 0; s < N; s++) {
    if (seen[s]) continue;
    const v = cells[s], comp = [s];
    seen[s] = 1;
    for (let k = 0; k < comp.length; k++) for (const j of nbrs(comp[k])) if (!seen[j] && cells[j] === v) { seen[j] = 1; comp.push(j); }
    if (comp.length < 3) continue;
    let best = [], budget = 3000;
    const on = new Uint8Array(N), path = [];
    const dfs = (i) => {
      if (--budget < 0) return;
      on[i] = 1; path.push(i);
      if (path.length > best.length) best = path.slice();
      if (best.length < comp.length) for (const j of nbrs(i)) if (!on[j] && cells[j] === v) dfs(j);
      on[i] = 0; path.pop();
    };
    for (const st of comp) { if (best.length === comp.length || budget < 0) break; dfs(st); }
    if (best.length >= 3) out.push(best);
  }
  return out;
}
function nbrs(i) {
  const r = rowOf(i), c = colOf(i), o = [];
  if (r > 0) o.push(i - COLS);
  if (r < ROWS - 1) o.push(i + COLS);
  if (c > 0) o.push(i - 1);
  if (c < COLS - 1) o.push(i + 1);
  return o;
}

/** How good a board is to go on from: squares ready to loop, and squares nearly ready round a firefly. */
function promise(g) {
  const cells = g.cells, wantFlies = g.left("flies") > 0;
  let v = 0;
  for (let r = 0; r < GROWS; r++) for (let c = 0; c < GCOLS; c++) {
    const i = r * COLS + c, a = cells[i], b = cells[i + 1], d = cells[i + COLS], e = cells[i + COLS + 1];
    // 1: a firefly in this gap; 0.5: one next to it (it flies in once the square is one colour)
    const fly = wantFlies ? (g.flies[gapAt(r, c)] ? 1 : near(g, gapAt(r, c))) : 0;
    if (a === b && b === d && d === e) { v += fly ? 6 * fly : g.left(a) ? 0.8 : 0.3; continue; }
    if (!fly) continue;
    const counts = {};
    for (const x of [a, b, d, e]) counts[x] = (counts[x] || 0) + 1;
    const most = Math.max(...Object.values(counts));
    if (most === 3) v += 1.2 * fly;
    else if (most === 2) v += 0.25 * fly;
  }
  return v;
}

function value(before, after) {
  if (after.status === "won") return 10000 - after.moves;
  let v = 0;
  for (let c = 1; c < before.got.length; c++) v += Math.min(before.left(c), after.got[c] - before.got[c]) * 1;
  v += Math.min(before.left("flies"), after.caught - before.caught) * 40;
  let n = 0;
  for (let c = 1; c < after.got.length; c++) n += after.got[c] - before.got[c];
  v += n * 0.03;
  // Stir the dots round a firefly: clearing at or below a firefly's dots brings new ones to its square.
  if (before.left("flies") > 0) {
    const ev = after.events.find((e) => e.type === "clear");
    let stir = 0;
    for (let gp = 0; gp < before.flies.length; gp++) {
      if (!before.flies[gp]) continue;
      const r = (gp / GCOLS) | 0, c = gp % GCOLS;
      for (const { i } of ev.cells) if (rowOf(i) >= r && (colOf(i) === c || colOf(i) === c + 1)) stir++;
    }
    v += Math.min(stir, 6) * 0.12;
  }
  return v + promise(after);
}

/** The move the autoplayer would make, or null. */
export function bestMove(game, salt = 0x5bd1e995) {
  let best = null, bv = -Infinity;
  // It doesn't peek at the real refill: every move is tried with the same made-up new dots, as a person
  // can't know which dots will drop in either.
  // A different salt makes different guesses, so the same level can be played a few different ways.
  const guess = mix32(game.rand.state ^ salt);
  for (const p of candidates(game)) {
    const g = game.clone();
    g.rand.state = guess;
    if (!g.move(p)) continue;
    const v = value(game, g);
    if (v > bv) { bv = v; best = p; }
  }
  return best;
}

/** Play a game to the end (or `cap` moves). Returns { won, moves }. */
export function playOut(game, cap = 200, salt = 0x5bd1e995) {
  const g = game.clone();
  g.limit = Math.max(g.limit || 0, cap);
  while (g.status === "play" && g.moves < cap) {
    const p = bestMove(g, salt);
    if (!p || !g.move(p)) break;
    g.events.length = 0;
  }
  return { won: g.status === "won", moves: g.moves };
}
/** 0.5 if a firefly is within reach of gap `gap` (it would fly into a square there), else 0. */
function near(g, gap) {
  const r = (gap / GCOLS) | 0, c = gap % GCOLS, k = CONFIG.flyReach;
  for (let rr = Math.max(0, r - k); rr <= Math.min(GROWS - 1, r + k); rr++)
    for (let cc = Math.max(0, c - k); cc <= Math.min(GCOLS - 1, c + k); cc++)
      if (Math.abs(rr - r) + Math.abs(cc - c) <= k && g.flies[gapAt(rr, cc)]) return 0.5;
  return 0;
}
