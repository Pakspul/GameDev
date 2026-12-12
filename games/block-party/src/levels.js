// Gem levels, made from a seed: level n always gives the same board and goal on every device.
// A level asks for gems of one to three kinds. Some sit in blocks already on the board, the rest come in
// dealt pieces; a gem counts when its block is cleared (a full row or column, or a bomb).
//
// FROZEN: changing anything here changes every level, so saved stars would point at a different board.
// tests/block-party/rules.test.mjs fingerprints the first levels and the daily.
import { CONFIG, kindsFor, levelTier } from "./config.js";
import { SHAPES } from "./shapes.js";
import { rng, hash32 } from "./rng.js";
import { Board, dailySeed } from "./core.js";
import { autoplay } from "./bot.js";

const N = CONFIG.size;

/** Level n. A board is only kept if the autoplayer can win it (from a fresh start, without help); if it
 *  can't, the next seed is tried. So no level starts as a trap. The autoplayer is part of what's frozen. */
export function makeLevel(n, seed = hash32("block-party.level", n)) {
  let L = null;
  for (let attempt = 0; attempt < 12; attempt++) {
    L = build(n, attempt ? hash32(seed, attempt) : seed);
    if (autoplay(new Board({ level: L }), { max: 300 }).status === "won") break;
  }
  return L;
}

function build(n, seed) {
  const r = rng(seed);
  const L = CONFIG.levels;
  // Which gems, and how many of each.
  const kinds = [1, 2, 3, 4];
  for (let i = kinds.length - 1; i > 0; i--) { const j = r.int(i + 1); [kinds[i], kinds[j]] = [kinds[j], kinds[i]]; }
  const use = kinds.slice(0, kindsFor(n)).sort();
  const total = L.gems(n);
  const goal = new Array(CONFIG.gemTypes + 1).fill(0);
  let left = total;
  use.forEach((type, k) => {
    const share = k === use.length - 1 ? left : Math.max(2, Math.round((left / (use.length - k)) * (0.85 + r.float() * 0.3)));
    goal[type] = share; left -= share;
  });

  // Blocks already on the board: random shapes, more often low down, never completing a line.
  const cells = new Array(N * N).fill(0), gems = new Array(N * N).fill(0);
  const target = Math.round(L.fill(n) * N * N);
  let filled = 0;
  for (let tries = 0; tries < 400 && filled < target; tries++) {
    const sh = SHAPES[r.int(SHAPES.length)];
    const row = Math.max(r.int(N - sh.h + 1), r.int(N - sh.h + 1)), col = r.int(N - sh.wd + 1);
    const at = sh.cells.map(([y, x]) => (row + y) * N + col + x);
    if (at.some((i) => cells[i])) continue;
    if (filled + at.length > target + 2) continue;
    const colour = r.range(1, CONFIG.colours);
    for (const i of at) cells[i] = colour;
    if (completesLine(cells)) { for (const i of at) cells[i] = 0; continue; }
    filled += at.length;
  }

  // Gems in some of those blocks.
  const spots = [];
  cells.forEach((v, i) => { if (v) spots.push(i); });
  for (let i = spots.length - 1; i > 0; i--) { const j = r.int(i + 1); [spots[i], spots[j]] = [spots[j], spots[i]]; }
  let onBoard = Math.min(spots.length, Math.round(total * L.onBoard));
  let k = 0;
  for (const type of use) {
    const want = Math.min(goal[type], Math.round(onBoard * goal[type] / total));
    for (let j = 0; j < want && k < spots.length; j++) gems[spots[k++]] = type;
  }

  return { n, seed, tier: levelTier(n), goal, cells, gems, pieceGem: L.pieceGem(n), par: L.par(total), total };
}

/** Today's daily: a gem level as hard as CONFIG.daily.level, from the date. */
export function dailyLevel(date) {
  return makeLevel(CONFIG.daily.level, dailySeed(date));
}

function completesLine(cells) {
  for (let a = 0; a < N; a++) {
    let row = true, col = true;
    for (let b = 0; b < N; b++) { if (!cells[a * N + b]) row = false; if (!cells[b * N + a]) col = false; }
    if (row || col) return true;
  }
  return false;
}
