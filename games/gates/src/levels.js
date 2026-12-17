// How Gates' levels are made: built backwards from an empty board. Gates go in the wall first, then the
// pieces come in one at a time, each through a gate of its colour, and slide to a spot where they block
// others; now and then a piece already on the board slides somewhere else to block the newcomer. Played
// forwards that is a way to clear the board, so every level can be won. Then the board is made harder:
// pieces slide to other places they can reach (a slide can always be slid back, so it stays solvable)
// where the solver (solver.js) says more relocations are needed. A seed whose board needs more or fewer
// relocations than its band asks for (CONFIG.levels.bands, `extra`) is skipped.
//
// The game doesn't run this: hard boards take up to seconds to make. `npm run gates:levels` makes the
// level list and the daily boards offline into src/data.js, and the game reads them there (boards.js).
// So this file can change without changing anyone's levels, until the list is made again.
import { CONFIG, bandFor } from "./config.js";
import { prepare, occupancy, reach, fits, exitAt } from "./core.js";
import { SHAPES, extent } from "./shapes.js";
import { solve, solveLevel } from "./solver.js";
import { hash32, rng } from "./rng.js";

/** Level n as the generator makes it (deterministic: the same board from the same n). */
export function generate(n) {
  return build(n, bandFor(n), (attempt) => hash32("gates", n, attempt));
}

/** Daily board k of the pool, as hard as CONFIG.daily.level. */
export function generateDaily(k) {
  return build(CONFIG.daily.level, bandFor(CONFIG.daily.level), (attempt) => hash32("gates-daily", k, attempt));
}

function build(n, band, seedFor) {
  const L = CONFIG.levels;
  let best = null, bestGap = Infinity;
  for (let attempt = 0; attempt < L.attempts; attempt++) {
    const seed = seedFor(attempt);
    const r = rng(seed);
    const lv = construct(band, r);
    if (!lv) continue;
    harden(lv, band, r);
    addIce(lv, band, r);
    if (startsAtGate(lv)) continue; // a slide opened the way for a piece standing at its gate: it would leave when touched
    const res = solveLevel(lv, L.solverCap);
    if (res.extra < 0) continue;
    lv.n = n; lv.seed = seed; lv.par = res.moves; lv.extra = res.extra;
    const [lo, hi] = band.extra;
    const gap = res.extra < lo ? lo - res.extra : res.extra > hi ? res.extra - hi : 0;
    if (gap === 0) return lv;
    if (gap < bestGap) { best = lv; bestGap = gap; }
  }
  return best;
}

/** Put gates in the wall: one per colour, apart from each other. */
function placeGates(cols, rows, colours, r) {
  const gates = [], used = { top: [], bottom: [], left: [], right: [] };
  for (const colour of colours) {
    for (let t = 0; t < 40; t++) {
      const side = r.pick(["top", "right", "bottom", "left"]);
      const span = side === "top" || side === "bottom" ? cols : rows;
      const len = r.range(2, Math.min(4, span - 1));
      const at = r.range(0, span - len);
      // keep a cell of wall between two gates on one side
      if (used[side].some(([a, b]) => at < b + 1 && at + len > a - 1)) continue;
      used[side].push([at, at + len]);
      gates.push({ side, at, len, colour });
      break;
    }
  }
  return gates;
}

/** The orientations of a shape that can leave through one of the gates of a colour. */
function fitsAGate(cells, gates, colour) {
  const { w, h } = extent(cells);
  return gates.some((g) => g.colour === colour && ((g.side === "top" || g.side === "bottom") ? w <= g.len : h <= g.len));
}

/** Choose the pieces: shapes and colours that fill about `fill` of the board, every colour at least once. */
function choosePieces(band, gates, colours, area, r) {
  const count = r.range(band.pieces[0], band.pieces[1]);
  const out = [];
  let left = Math.round(area * band.fill);
  for (let k = 0; k < count; k++) {
    const colour = k < colours.length ? colours[k] : r.pick(colours);
    const want = left / (count - k);
    const weights = {};
    SHAPES.forEach((s, j) => { const d = Math.abs(s.size - want); weights[j] = s.w * Math.max(0.15, 1.6 - d * 0.7); });
    for (let t = 0; t < 30; t++) {
      const s = SHAPES[+r.weighted(weights)];
      const cells = r.pick(s.turns);
      if (!fitsAGate(cells, gates, colour)) continue;
      out.push({ colour, cells, shape: s.id });
      left -= s.size;
      break;
    }
  }
  return out;
}

/** How many pieces on the board can't reach a gate as things stand (ice not counted). */
function stuckCount(spec, px, py, gone) {
  const occ = occupancy(spec, px, py, gone);
  let stuck = 0;
  for (let i = 0; i < spec.pieces.length; i++) if (!gone[i] && !reach(spec, occ, i, px[i], py[i]).exits.length) stuck++;
  return stuck;
}

/** Breadth-first steps from the start to each place in a reach() list. */
function stepsOf(list) {
  const d = new Map([[list[0].join(), 0]]);
  for (const [x, y] of list) {
    const k = d.get(x + "," + y);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = x + dx + "," + (y + dy); if (!d.has(q) && list.some((p) => p[0] === x + dx && p[1] === y + dy)) d.set(q, k + 1); }
  }
  return d;
}

/** Where piece i could come in: every place at a gate of its colour with a clear way out. */
function doorsOf(spec, px, py, gone, i) {
  const occ = occupancy(spec, px, py, gone), doors = [];
  for (let y = 0; y < spec.rows; y++) for (let x = 0; x < spec.cols; x++) if (fits(spec, occ, i, x, y) && exitAt(spec, occ, i, x, y) >= 0) doors.push([x, y]);
  return doors;
}

/**
 * The best place in `list` (not the start) for piece i: the most pieces stuck, without shutting the door on
 * a piece still to come in, then far from the start.
 */
function bestSpot(ctx, i, list) {
  const { spec, px, py, gone, waiting, r, pull } = ctx;
  const steps = stepsOf(list);
  let best = null, bestScore = -Infinity;
  for (let k = 1; k < list.length; k++) {
    const [x, y] = list[k];
    const ox = px[i], oy = py[i];
    px[i] = x; py[i] = y;
    let shut = 0;
    for (const w of waiting) if (!doorsOf(spec, px, py, gone, w).length) shut++;
    const score = stuckCount(spec, px, py, gone) * pull - shut * 4 + (steps.get(x + "," + y) || 0) * 0.35 + r.float() * 1.2;
    px[i] = ox; py[i] = oy;
    if (score > bestScore) { bestScore = score; best = [x, y]; }
  }
  return best;
}

/** One board from one seed, or null if the pieces didn't fit. */
export function construct(band, r) {
  const { cols, rows } = band;
  // Colours: a different set each level, so the board doesn't always look the same.
  const pool = [...Array(CONFIG.maxColours).keys()].map((k) => k + 1);
  const colours = [];
  for (let k = 0; k < band.colours; k++) colours.push(pool.splice(r.int(pool.length), 1)[0]);
  const gates = placeGates(cols, rows, colours, r);
  if (gates.length < colours.length) return null;

  // Stones: inside the wall, never on the first row or column in front of a gate.
  const stones = [];
  for (let t = 0; t < 40 && stones.length < band.stones; t++) {
    const x = r.range(1, cols - 2), y = r.range(1, rows - 2), i = y * cols + x;
    if (!stones.includes(i)) stones.push(i);
  }

  const chosen = choosePieces(band, gates, colours, cols * rows - stones.length, r);
  // Pieces that only slide one way, along their gate.
  for (let k = 0, made = 0; k < chosen.length && made < band.locked; k++) {
    const p = chosen[(k * 3 + 1) % chosen.length];
    if (p.axis) continue;
    const g = gates.find((q) => q.colour === p.colour && fitsAGate(p.cells, [q], p.colour));
    p.axis = g.side === "top" || g.side === "bottom" ? "v" : "h";
    made++;
  }

  const level = { cols, rows, gates, stones, pieces: chosen.map((p) => ({ ...p, x: 0, y: 0, axis: p.axis || "", ice: 0 })) };
  const spec = prepare(level);
  const n = spec.pieces.length;
  const px = new Array(n).fill(0), py = new Array(n).fill(0), gone = new Array(n).fill(true);
  const pull = 1.4 + band.extra[1] * 0.5;
  // The big pieces first: they are the hardest to fit in later.
  const placed = [], waiting = [...Array(n).keys()].sort((a, b) => spec.pieces[b].cells.length - spec.pieces[a].cells.length || a - b);
  const ctx = { spec, px, py, gone, waiting, r, pull };
  for (let progress = true; progress && waiting.length;) {
    progress = false;
    for (const i of waiting.slice()) {
      // Come in through a gate: every place where the piece would stand at its gate with a clear way out.
      const doors = doorsOf(spec, px, py, gone, i);
      if (!doors.length) continue; // no room at its gate yet: try again after the others
      const [ex, ey] = r.pick(doors);
      gone[i] = false; px[i] = ex; py[i] = ey;
      waiting.splice(waiting.indexOf(i), 1);
      // From the door, slide in somewhere (not onto another door).
      const list = reachFromDoor(spec, px, py, gone, i);
      if (list.length < 2) { gone[i] = true; waiting.push(i); continue; }
      const spot = bestSpot(ctx, i, list);
      px[i] = spot[0]; py[i] = spot[1];
      progress = true;
      // Now and then a piece already in slides over to block the newcomer's way out.
      if (placed.length && r.chance(0.35 + 0.15 * band.extra[1])) {
        const j = r.pick(placed);
        const rj = reach(spec, occupancy(spec, px, py, gone), j, px[j], py[j]);
        if (rj.list.length > 1) {
          const s2 = bestSpot(ctx, j, rj.list);
          px[j] = s2[0]; py[j] = s2[1];
        }
      }
      placed.push(i);
    }
  }
  const keep = [...Array(n).keys()].filter((i) => !gone[i]);
  if (keep.length < band.pieces[0] - 1) return null;
  // A gate whose pieces didn't fit goes (nothing would ever use it); at least two colours stay.
  const onBoard = new Set(keep.map((i) => spec.pieces[i].colour));
  const used = gates.filter((g) => onBoard.has(g.colour));
  if (used.length < Math.min(2, gates.length)) return null;

  const pieces = keep.map((i) => ({ ...level.pieces[i], x: px[i], y: py[i] }));
  return { cols, rows, gates: used, stones, pieces };
}

/** reach() for a piece standing in its door: the places it can slide to, the door first. */
function reachFromDoor(spec, px, py, gone, i) {
  const occ = occupancy(spec, px, py, gone);
  // reach() stops at once on a door; search from the door by hand, one step in, then on as usual.
  const p = spec.pieces[i], out = [[px[i], py[i]]], seen = new Set([px[i] + "," + py[i]]);
  for (let k = 0; k < out.length; k++) {
    const [x, y] = out[k];
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      if ((dx && p.axis === "v") || (dy && p.axis === "h")) continue;
      const nx = x + dx, ny = y + dy, key = nx + "," + ny;
      if (seen.has(key) || !fits(spec, occ, i, nx, ny)) continue;
      seen.add(key);
      if (exitAt(spec, occ, i, nx, ny) >= 0) continue; // another door: going there it would leave
      out.push([nx, ny]);
    }
  }
  return out;
}

const startOf = (lv) => ({ px: lv.pieces.map((p) => p.x), py: lv.pieces.map((p) => p.y), gone: lv.pieces.map(() => false), exited: 0 });
const HARD_CAP = 4000;

/**
 * Make a board harder without making it unsolvable: slide pieces to other places they can reach. A slide
 * can always be slid back, so a board stays solvable whatever is moved where. Each round tries the places
 * one piece can reach and keeps the one that needs the most relocations (the solver says), until the
 * board needs as many as a random target in its band.
 */
function harden(lv, band, r) {
  const spec = prepare(lv), n = lv.pieces.length;
  const target = r.range(band.extra[0], band.extra[1]);
  let cur = solve(spec, startOf(lv), HARD_CAP).extra;
  for (let round = 0; round < 3 * n && cur < target; round++) {
    const i = r.int(n), st = startOf(lv);
    const list = reach(spec, occupancy(spec, st.px, st.py, st.gone), i, st.px[i], st.py[i]).list;
    if (list.length < 2) continue;
    let best = null, bestExtra = cur;
    for (let t = 0; t < 10; t++) {
      const [x, y] = list[1 + r.int(list.length - 1)];
      st.px[i] = x; st.py[i] = y;
      const e = solve(spec, st, HARD_CAP).extra;
      if (e > bestExtra || (e === bestExtra && e >= 0 && r.chance(0.3))) { bestExtra = e; best = [x, y]; }
    }
    if (best) { lv.pieces[i].x = best[0]; lv.pieces[i].y = best[1]; cur = bestExtra; }
  }
}

/** Ice on a few pieces: each must wait for 2 to 4 others to leave, where the board can still be cleared. */
function addIce(lv, band, r) {
  for (let k = 0, made = 0; k < 3 * band.ice && made < band.ice; k++) {
    const p = lv.pieces[r.int(lv.pieces.length)];
    if (p.ice) continue;
    p.ice = Math.min(lv.pieces.length - 1, r.range(2, 4));
    if (solve(prepare(lv), startOf(lv), HARD_CAP).extra < 0) p.ice = 0; else made++;
  }
}

/** Does any piece stand where it would leave? (A board where touching a piece takes it out is no puzzle.) */
function startsAtGate(lv) {
  const spec = prepare(lv), st = startOf(lv), occ = occupancy(spec, st.px, st.py, st.gone);
  return lv.pieces.some((p, i) => exitAt(spec, occ, i, p.x, p.y) >= 0);
}
