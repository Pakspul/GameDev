// The pieces. Each shape is a list of [row, col] blocks, its top-left at [0, 0]. Pieces never rotate:
// you play the shape you're given, as is usual in the genre. Weights decide how often each comes up.
//
// FROZEN: the order of this list and its weights shape every deal (the daily, saved runs carry on from
// their rng state). Add shapes only at the end, with a new save key if their weight is not zero.

const S = (w, ...rows) => {
  const cells = [];
  rows.forEach((r, y) => [...r].forEach((ch, x) => { if (ch === "#") cells.push([y, x]); }));
  return { w, cells, h: rows.length, wd: Math.max(...rows.map((r) => r.length)) };
};

export const SHAPES = [
  S(4, "#"),
  S(6, "##"), S(6, "#", "#"),
  S(7, "###"), S(7, "#", "#", "#"),
  S(5, "####"), S(5, "#", "#", "#", "#"),
  S(3, "#####"), S(3, "#", "#", "#", "#", "#"),
  S(8, "##", "##"),
  S(3, "###", "###", "###"),
  S(4, "###", "###"), S(4, "##", "##", "##"),
  // small corners
  S(4, "##", "#."), S(4, "##", ".#"), S(4, "#.", "##"), S(4, ".#", "##"),
  // L and J of four
  S(3, "#.", "#.", "##"), S(3, ".#", ".#", "##"), S(3, "##", "#.", "#."), S(3, "##", ".#", ".#"),
  S(3, "###", "#.."), S(3, "###", "..#"), S(3, "#..", "###"), S(3, "..#", "###"),
  // T
  S(3, "###", ".#."), S(3, ".#.", "###"), S(3, "#.", "##", "#."), S(3, ".#", "##", ".#"),
  // S and Z
  S(2, ".##", "##."), S(2, "##.", ".##"), S(2, "#.", "##", ".#"), S(2, ".#", "##", "#."),
  // big corners of five
  S(2, "###", "#..", "#.."), S(2, "###", "..#", "..#"), S(2, "#..", "#..", "###"), S(2, "..#", "..#", "###"),
  // diagonals of two (a little nasty, rare)
  S(1, "#.", ".#"), S(1, ".#", "#."),
];
