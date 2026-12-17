// The pieces' shapes: cells as [x, y], x to the right and y down, the top-left of the bounding box at 0, 0.
// Pieces never turn in play; the generator picks one orientation when it makes a level.
//
// FROZEN with levels.js: the order of this list and of orientations() is part of every level.

const BASE = [
  { id: "I1", w: 1, cells: [[0, 0]] },
  { id: "I2", w: 4, cells: [[0, 0], [1, 0]] },
  { id: "I3", w: 4, cells: [[0, 0], [1, 0], [2, 0]] },
  { id: "L3", w: 4, cells: [[0, 0], [0, 1], [1, 1]] },
  { id: "O4", w: 3, cells: [[0, 0], [1, 0], [0, 1], [1, 1]] },
  { id: "L4", w: 3, cells: [[0, 0], [0, 1], [0, 2], [1, 2]] },
  { id: "T4", w: 2, cells: [[0, 0], [1, 0], [2, 0], [1, 1]] },
  { id: "S4", w: 1, cells: [[1, 0], [2, 0], [0, 1], [1, 1]] },
  { id: "I4", w: 1, cells: [[0, 0], [1, 0], [2, 0], [3, 0]] },
  { id: "P5", w: 1, cells: [[0, 0], [1, 0], [0, 1], [1, 1], [0, 2]] },
  { id: "R6", w: 1, cells: [[0, 0], [1, 0], [0, 1], [1, 1], [0, 2], [1, 2]] },
];

function norm(cells) {
  const mx = Math.min(...cells.map((c) => c[0])), my = Math.min(...cells.map((c) => c[1]));
  return cells.map(([x, y]) => [x - mx, y - my]).sort((a, b) => a[1] - b[1] || a[0] - b[0]);
}
const key = (cells) => cells.map((c) => c.join(",")).join(";");

/** Every distinct orientation of a shape (turned and mirrored), in a fixed order. */
export function orientations(cells) {
  const out = [], seen = new Set();
  let cur = cells;
  for (let m = 0; m < 2; m++) {
    for (let r = 0; r < 4; r++) {
      const n = norm(cur), k = key(n);
      if (!seen.has(k)) { seen.add(k); out.push(n); }
      cur = cur.map(([x, y]) => [-y, x]);
    }
    cur = cells.map(([x, y]) => [-x, y]);
  }
  return out;
}

export const SHAPES = BASE.map((s) => ({ ...s, size: s.cells.length, turns: orientations(s.cells) }));

/** Width and height of a shape's bounding box. */
export function extent(cells) {
  let w = 0, h = 0;
  for (const [x, y] of cells) { w = Math.max(w, x + 1); h = Math.max(h, y + 1); }
  return { w, h };
}
