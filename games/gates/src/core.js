// Gates' rules, without a browser. A board of cells with a wall round it; parts of the wall are gates,
// each in a colour. Pieces (blocks of one to six cells) slide around the board, up, down and sideways,
// as far as the cells around them are free. A piece leaves the board through a gate of its colour: it
// has to reach the wall at the gate, fit inside the gate's width, and nothing may stand between it and
// the wall. It leaves the moment it gets there. Clear every piece to win.
//
// Some pieces only slide one way (a stripe across them: left and right, or up and down). Iced pieces
// can't move until a number of other pieces have left. Stones never move.
//
// Positions are offsets: piece i's cell [cx, cy] is on the board at (x + cx, y + cy).
import { extent } from "./shapes.js";
import { CONFIG } from "./config.js";

export const SIDES = ["top", "right", "bottom", "left"];
const STONE = -1;

/** Fill in what every piece needs (its box), once per level. */
export function prepare(level) {
  const pieces = level.pieces.map((p) => ({ ...p, ...extent(p.cells), axis: p.axis || "", ice: p.ice || 0 }));
  const stone = new Uint8Array(level.cols * level.rows);
  for (const i of level.stones || []) stone[i] = 1;
  return { cols: level.cols, rows: level.rows, gates: level.gates, stone, pieces };
}

/** Who stands on each cell: piece index + 1, STONE, or 0 for free. */
export function occupancy(spec, px, py, gone) {
  const { cols, rows } = spec, occ = new Int16Array(cols * rows);
  for (let k = 0; k < occ.length; k++) if (spec.stone[k]) occ[k] = STONE;
  spec.pieces.forEach((p, i) => {
    if (gone[i]) return;
    for (const [cx, cy] of p.cells) occ[(py[i] + cy) * cols + px[i] + cx] = i + 1;
  });
  return occ;
}

/** Can piece i stand at (x, y)? Its own cells don't count as taken. */
export function fits(spec, occ, i, x, y) {
  const p = spec.pieces[i], { cols, rows } = spec;
  if (x < 0 || y < 0 || x + p.w > cols || y + p.h > rows) return false;
  for (const [cx, cy] of p.cells) {
    const o = occ[(y + cy) * cols + x + cx];
    if (o && o !== i + 1) return false;
  }
  return true;
}

/** The gate piece i leaves through from (x, y), or -1. */
export function exitAt(spec, occ, i, x, y) {
  const p = spec.pieces[i], { cols, rows, gates } = spec;
  for (let g = 0; g < gates.length; g++) {
    const G = gates[g];
    if (G.colour !== p.colour) continue;
    const across = G.side === "top" || G.side === "bottom";
    if ((across && p.axis === "h") || (!across && p.axis === "v")) continue;
    if (across) {
      if (G.side === "top" ? y !== 0 : y + p.h !== rows) continue;
      if (x < G.at || x + p.w > G.at + G.len) continue;
    } else {
      if (G.side === "left" ? x !== 0 : x + p.w !== cols) continue;
      if (y < G.at || y + p.h > G.at + G.len) continue;
    }
    if (clearWay(spec, occ, i, x, y, G.side)) return g;
  }
  return -1;
}

/** Nothing between the piece and the wall on that side, in any of its rows or columns. */
function clearWay(spec, occ, i, x, y, side) {
  const p = spec.pieces[i], { cols, rows } = spec;
  for (const [cx, cy] of p.cells) {
    const bx = x + cx, by = y + cy;
    let dx = 0, dy = 0;
    if (side === "top") dy = -1; else if (side === "bottom") dy = 1; else if (side === "left") dx = -1; else dx = 1;
    let ax = bx + dx, ay = by + dy;
    while (ax >= 0 && ay >= 0 && ax < cols && ay < rows) {
      const o = occ[ay * cols + ax];
      if (o && o !== i + 1) return false;
      ax += dx; ay += dy;
    }
  }
  return true;
}

const STEPS = [[1, 0], [-1, 0], [0, 1], [0, -1]];
/**
 * Everywhere piece i can slide to from (x0, y0) in one go, as a list of positions [x, y] (the start first),
 * and the places on that way where it would leave (it leaves on arrival, so the search doesn't go past
 * them): `exits` as [x, y, gate].
 */
export function reach(spec, occ, i, x0, y0) {
  const p = spec.pieces[i], { cols } = spec;
  const W = cols + 1, seen = new Uint8Array(W * (spec.rows + 1));
  const list = [[x0, y0]], exits = [];
  seen[y0 * W + x0] = 1;
  // Already at its gate (a piece whose way was blocked until another left): it leaves when touched.
  const g0 = exitAt(spec, occ, i, x0, y0);
  if (g0 >= 0) { exits.push([x0, y0, g0]); return { list, exits }; }
  for (let k = 0; k < list.length; k++) {
    const [x, y] = list[k];
    for (const [dx, dy] of STEPS) {
      if ((dx && p.axis === "v") || (dy && p.axis === "h")) continue;
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || seen[ny * W + nx] || !fits(spec, occ, i, nx, ny)) continue;
      seen[ny * W + nx] = 1;
      const g = exitAt(spec, occ, i, nx, ny);
      if (g >= 0) exits.push([nx, ny, g]);
      else list.push([nx, ny]);
    }
  }
  return { list, exits };
}

/**
 * The way piece i slides from where it stands to (tx, ty) (a place reach() lists, or one of its exits): the
 * cells it passes, start and end included, or null. For the tests' drags.
 */
export function pathTo(spec, occ, i, tx, ty, x0, y0) {
  const p = spec.pieces[i], W = spec.cols + 1;
  const prev = new Map([[y0 * W + x0, -1]]), queue = [[x0, y0]];
  for (let k = 0; k < queue.length; k++) {
    const [x, y] = queue[k];
    if (x === tx && y === ty) {
      const out = [];
      for (let key = y * W + x; key >= 0; key = prev.get(key)) out.unshift([key % W, Math.floor(key / W)]);
      return out;
    }
    if (k > 0 && exitAt(spec, occ, i, x, y) >= 0) continue; // it would leave here
    for (const [dx, dy] of STEPS) {
      if ((dx && p.axis === "v") || (dy && p.axis === "h")) continue;
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || prev.has(ny * W + nx) || !fits(spec, occ, i, nx, ny)) continue;
      prev.set(ny * W + nx, y * W + x);
      queue.push([nx, ny]);
    }
  }
  return null;
}

/** A game being played: where the pieces are, what has left, moves, undo. */
export class Game {
  /** level: { n, seed, cols, rows, gates, stones, pieces, par } (levels.js) */
  constructor(level) {
    this.level = level;
    this.spec = prepare(level);
    const n = level.pieces.length;
    this.px = level.pieces.map((p) => p.x);
    this.py = level.pieces.map((p) => p.y);
    this.gone = new Array(n).fill(false);
    this.exited = 0;
    this.moves = 0;
    this.history = [];
    this.events = [];
    this.status = "play";
    this.drag = null;  // { i, x, y } where the piece was when the finger took it
  }
  get count() { return this.spec.pieces.length; }
  get left() { return this.gone.filter((g) => !g).length; }
  occ() { return occupancy(this.spec, this.px, this.py, this.gone); }
  /** Pieces left to leave before piece i thaws (0: it can move). */
  iceLeft(i) { return Math.max(0, this.spec.pieces[i].ice - this.exited); }
  canMove(i) { return this.status === "play" && !this.gone[i] && this.iceLeft(i) === 0; }
  /** The piece on cell (x, y), or -1. */
  pieceAt(x, y) {
    const { cols, rows } = this.spec;
    if (x < 0 || y < 0 || x >= cols || y >= rows) return -1;
    const o = this.occ()[y * cols + x];
    return o > 0 ? o - 1 : -1;
  }

  /** The finger took piece i. False if it can't move (the renderer shakes it). */
  grab(i) {
    if (this.drag || !this.canMove(i)) { if (!this.gone[i]) this.events.push({ type: "stuck", i, ice: this.iceLeft(i) }); return false; }
    this.drag = { i, x: this.px[i], y: this.py[i], snap: this.snapshot() };
    // A piece that already stands at its gate (only ever at the start of a level) leaves when touched.
    const g = exitAt(this.spec, this.occ(), i, this.px[i], this.py[i]);
    if (g >= 0) this.leave(i, g);
    return true;
  }
  /**
   * The finger wants piece i at (tx, ty). The piece slides there a cell at a time, the longer way first,
   * and along a wall when one way is blocked; it stops where it can't go on, and leaves when it reaches its
   * gate. Returns true if it moved.
   */
  slide(tx, ty) {
    const d = this.drag;
    if (!d || this.gone[d.i]) return false;
    const i = d.i, p = this.spec.pieces[i], occ = this.occ();
    let x = this.px[i], y = this.py[i], moved = false;
    for (let guard = 0; guard < 64 && (x !== tx || y !== ty); guard++) {
      const ex = tx - x, ey = ty - y;
      const sx = p.axis === "v" ? 0 : Math.sign(ex), sy = p.axis === "h" ? 0 : Math.sign(ey);
      const tries = Math.abs(ex) >= Math.abs(ey) ? [[sx, 0], [0, sy]] : [[0, sy], [sx, 0]];
      let step = null;
      for (const [dx, dy] of tries) if ((dx || dy) && fits(this.spec, occ, i, x + dx, y + dy)) { step = [dx, dy]; break; }
      if (!step) break;
      x += step[0]; y += step[1];
      this.px[i] = x; this.py[i] = y; moved = true;
      const g = exitAt(this.spec, occ, i, x, y);
      if (g >= 0) { this.leave(i, g); break; }
    }
    return moved;
  }
  /** The finger let go. A drag that moved the piece (or took it out) is one move. */
  release() {
    const d = this.drag;
    if (!d) return false;
    this.drag = null;
    const i = d.i, moved = this.gone[i] || this.px[i] !== d.x || this.py[i] !== d.y;
    if (moved) {
      this.moves++;
      this.history.push(d.snap);
      if (this.history.length > 200) this.history.shift();
      this.events.push({ type: "move", i });
      if (this.left === 0) { this.status = "won"; this.events.push({ type: "won" }); }
    }
    return moved;
  }
  leave(i, g) {
    this.gone[i] = true;
    this.exited++;
    this.events.push({ type: "exit", i, gate: g, x: this.px[i], y: this.py[i] });
    for (let k = 0; k < this.count; k++) if (!this.gone[k] && this.spec.pieces[k].ice && this.spec.pieces[k].ice === this.exited) this.events.push({ type: "thaw", i: k });
  }

  /** Play a whole move at once (the hint, the tests): piece i to (x, y), the way reach() finds it. */
  moveTo(i, x, y) {
    if (!this.grab(i)) return false;
    if (!this.gone[i]) {
      const r = reach(this.spec, this.occ(), i, this.px[i], this.py[i]);
      const e = r.exits.find((q) => q[0] === x && q[1] === y);
      if (e) { this.px[i] = x; this.py[i] = y; this.leave(i, e[2]); }
      else if (r.list.some((q) => q[0] === x && q[1] === y)) { this.px[i] = x; this.py[i] = y; }
    }
    return this.release();
  }

  snapshot() { return { px: this.px.slice(), py: this.py.slice(), gone: this.gone.slice(), exited: this.exited, moves: this.moves }; }
  restore(s) { this.px = s.px.slice(); this.py = s.py.slice(); this.gone = s.gone.slice(); this.exited = s.exited; this.moves = s.moves; }
  undo() {
    if (this.drag || !this.history.length || this.status !== "play") return false;
    const moves = this.moves; // an undo takes the move back on the board, not off the count
    this.restore(this.history.pop());
    this.moves = moves;
    this.events.push({ type: "undo" });
    return true;
  }
  /** Stars for the moves used so far (3 at par or under). */
  stars(moves = this.moves) {
    const par = this.level.par;
    return moves <= par ? 3 : moves <= par + CONFIG.stars.two(par) ? 2 : 1;
  }

  toJSON() { return { ...this.snapshot(), history: this.history.slice(-40), status: this.status }; }
  load(s) {
    if (!s || s.px.length !== this.count) throw new Error("not this level");
    this.restore(s);
    this.history = (s.history || []).filter((h) => h && h.px && h.px.length === this.count);
    this.status = this.left === 0 ? "won" : "play";
    return this;
  }
}
