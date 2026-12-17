// The solver: the fewest moves that clear a board, and the next move towards that (the hint).
//
// Taking a piece out as soon as it can reach its gate is never a mistake: an empty cell only ever opens
// ways, and every piece costs one move to take out anyway. So the solver takes out whatever can leave
// (a "free" exit, counted as one move each) and searches breadth first over the other moves only: a
// piece slid somewhere else to make room. The fewest moves = pieces + the fewest of those relocations.
import { prepare, occupancy, reach } from "./core.js";

/** Take out every piece that can reach its gate, until none can. Returns the exits as [i, x, y]. */
function drain(spec, px, py, gone, exited) {
  const out = [];
  for (let again = true; again;) {
    again = false;
    const occ = occupancy(spec, px, py, gone);
    for (let i = 0; i < spec.pieces.length; i++) {
      if (gone[i] || spec.pieces[i].ice > exited + out.length) continue;
      const r = reach(spec, occ, i, px[i], py[i]);
      if (r.exits.length) { const [x, y] = r.exits[0]; gone[i] = true; out.push([i, x, y]); again = true; break; }
    }
  }
  return out;
}
const keyOf = (px, py, gone) => {
  let s = "";
  for (let i = 0; i < px.length; i++) s += gone[i] ? "-," : px[i] + "." + py[i] + ",";
  return s;
};

/**
 * Solve from a position. spec from prepare(); state { px, py, gone, exited }. Returns
 * { extra: relocations needed (or -1 when the search ran past `cap` states), nodes, first: the first move
 * as [i, x, y] (an exit when one is free, else the first relocation), or null when already won }.
 */
export function solve(spec, state, cap = 30000) {
  const px = state.px.slice(), py = state.py.slice(), gone = state.gone.slice();
  const exited0 = state.exited | 0;
  const free = drain(spec, px, py, gone, exited0);
  if (free.length) {
    // An exit is free now: that's the move to make. Measure the rest from after the free exits.
    const rest = solveFrom(spec, px, py, gone, exited0 + free.length, cap);
    return { ...rest, first: free[0] };
  }
  return solveFrom(spec, px, py, gone, exited0, cap);
}

function solveFrom(spec, px0, py0, gone0, exited0, cap) {
  if (gone0.every(Boolean)) return { extra: 0, nodes: 1, first: null };
  const n = spec.pieces.length;
  let frontier = [{ px: px0, py: py0, gone: gone0, exited: exited0, first: null }];
  const seen = new Set([keyOf(px0, py0, gone0)]);
  let nodes = 1;
  for (let depth = 1; frontier.length; depth++) {
    const next = [];
    for (const s of frontier) {
      const occ = occupancy(spec, s.px, s.py, s.gone);
      for (let i = 0; i < n; i++) {
        if (s.gone[i] || spec.pieces[i].ice > s.exited) continue;
        const r = reach(spec, occ, i, s.px[i], s.py[i]);
        for (let k = 1; k < r.list.length; k++) {
          const [x, y] = r.list[k];
          const px = s.px.slice(), py = s.py.slice(), gone = s.gone.slice();
          px[i] = x; py[i] = y;
          const out = drain(spec, px, py, gone, s.exited);
          const key = keyOf(px, py, gone);
          if (seen.has(key)) continue;
          seen.add(key);
          const first = s.first || [i, x, y];
          if (gone.every(Boolean)) return { extra: depth, nodes, first };
          if (++nodes > cap) return { extra: -1, nodes, first: null };
          next.push({ px, py, gone, exited: s.exited + out.length, first });
        }
      }
    }
    frontier = next;
  }
  return { extra: -1, nodes, first: null }; // no way out (never for a level built by levels.js)
}

/** The fewest moves for a level from its start. */
export function solveLevel(level, cap) {
  const spec = prepare(level);
  const r = solve(spec, { px: level.pieces.map((p) => p.x), py: level.pieces.map((p) => p.y), gone: level.pieces.map(() => false), exited: 0 }, cap);
  return { ...r, moves: r.extra < 0 ? -1 : spec.pieces.length + r.extra };
}
