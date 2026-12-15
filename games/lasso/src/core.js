// Lasso's rules, without a browser. A board of dots in rows and columns; fireflies sit in the gaps
// between four dots. Draw a line through neighbouring dots of one colour (up, down, left, right) and they
// clear. Close the line into a loop and it is a lasso: every dot of that colour clears, and so does
// everything the loop goes round, whatever its colour, and every firefly inside is caught. Dots fall,
// new ones drop in from the top (never of the colour just looped). A level asks for dots of some colours
// and for fireflies, in a number of moves.
//
// The game changes its state at once and lists what happened in `events` (clear, fall, drift, shuffle,
// won, lost); render.js turns those into animations. Everything random comes from one seeded generator
// whose state is saved with the game, so a saved game goes on exactly as it would have.
import { CONFIG } from "./config.js";
import { rng } from "./rng.js";

export const COLS = CONFIG.cols, ROWS = CONFIG.rows, N = COLS * ROWS;
export const GCOLS = COLS - 1, GROWS = ROWS - 1, GAPS = GCOLS * GROWS;
export const rowOf = (i) => (i / COLS) | 0;
export const colOf = (i) => i % COLS;
export const adjacent = (a, b) => Math.abs(rowOf(a) - rowOf(b)) + Math.abs(colOf(a) - colOf(b)) === 1;
/** The gap whose top-left dot is (r, c): between (r, c), (r, c+1), (r+1, c) and (r+1, c+1). */
export const gapAt = (r, c) => r * GCOLS + c;
export const gapRow = (g) => (g / GCOLS) | 0;
export const gapCol = (g) => g % GCOLS;

/** Where a path closes into a loop: the index in the path of the dot it returns to, or -1. */
export function loopStart(path) {
  if (path.length < 5) return -1;
  const k = path.indexOf(path[path.length - 1]);
  return k < path.length - 1 ? k : -1;
}

/**
 * The finger moved onto dot i: the path it makes. Returns the new path, or null if i can't be added.
 * Moving back onto the dot before the last takes the last one off; returning to a dot already in the
 * path closes a loop (at least four dots round), after which the path can only be taken back.
 */
export function extendPath(cells, path, i) {
  if (i < 0 || i >= N || !cells[i]) return null;
  const n = path.length;
  if (!n) return [i];
  const last = path[n - 1];
  if (i === last) return path;
  if (n >= 2 && i === path[n - 2]) return path.slice(0, -1);
  if (loopStart(path) >= 0) return null;
  if (!adjacent(last, i) || cells[i] !== cells[path[0]]) return null;
  const k = path.indexOf(i);
  if (k >= 0) return n - k >= 4 ? [...path, i] : null;
  return [...path, i];
}

/** Dots and gaps strictly inside a loop of dots (a closed lattice path, in order, without the repeat). */
export function enclosed(cycle) {
  const pts = cycle.map((i) => [colOf(i), rowOf(i)]);
  const inside = (x, y) => {
    let inn = false;
    for (let k = 0, j = pts.length - 1; k < pts.length; j = k++) {
      const [xi, yi] = pts[k], [xj, yj] = pts[j];
      if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inn = !inn;
    }
    return inn;
  };
  const on = new Set(cycle);
  let r0 = ROWS, r1 = 0, c0 = COLS, c1 = 0;
  for (const [x, y] of pts) { r0 = Math.min(r0, y); r1 = Math.max(r1, y); c0 = Math.min(c0, x); c1 = Math.max(c1, x); }
  const cells = [], gaps = [];
  for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
    const i = r * COLS + c;
    if (!on.has(i) && inside(c, r)) cells.push(i);
  }
  for (let r = r0; r < r1; r++) for (let c = c0; c < c1; c++) if (inside(c + 0.5, r + 0.5)) gaps.push(gapAt(r, c));
  return { cells, gaps };
}

export class Game {
  /**
   * level: { n, seed, colours, goal: [0, dots of colour 1, …], flies, drift, limit, par } (levels.js).
   * The starting board and every refill come from level.seed.
   */
  constructor(level) {
    this.level = level;
    this.K = level.colours;
    this.rand = rng(level.seed);
    this.cells = new Uint8Array(N);
    this.flies = new Uint8Array(GAPS);
    this.goal = level.goal.slice();
    while (this.goal.length <= CONFIG.maxColours) this.goal.push(0);
    this.goalFlies = level.flies || 0;
    this.got = new Array(CONFIG.maxColours + 1).fill(0);
    this.caught = 0;
    this.moves = 0;
    this.limit = level.limit;
    this.status = "play";
    this.events = [];
    for (let i = 0; i < N; i++) this.cells[i] = 1 + this.rand.int(this.K);
    const free = [...Array(GAPS).keys()];
    for (let k = 0; k < Math.min(this.goalFlies, GAPS); k++) this.flies[free.splice(this.rand.int(free.length), 1)[0]] = 1;
    if (!this.hasMove()) this.shuffle(true);
  }

  get movesLeft() { return Math.max(0, this.limit - this.moves); }
  /** Dots of colour c (or fireflies, c = "flies") still to collect. */
  left(c) { return c === "flies" ? Math.max(0, this.goalFlies - this.caught) : Math.max(0, this.goal[c] - this.got[c]); }
  done() {
    for (let c = 1; c <= CONFIG.maxColours; c++) if (this.left(c)) return false;
    return this.left("flies") === 0;
  }
  fliesOnBoard() { let n = 0; for (const f of this.flies) n += f; return n; }

  /** Is this path a move? Returns { loopAt } or null. */
  check(path) {
    if (this.status !== "play" || !Array.isArray(path) || path.length < 2) return null;
    const colour = this.cells[path[0]];
    if (!colour) return null;
    const seen = new Set();
    const loopAt = loopStart(path);
    for (let k = 0; k < path.length; k++) {
      const i = path[k];
      if (!Number.isInteger(i) || i < 0 || i >= N || this.cells[i] !== colour) return null;
      if (k && !adjacent(path[k - 1], i)) return null;
      if (seen.has(i) && !(k === path.length - 1 && loopAt >= 0)) return null;
      seen.add(i);
    }
    if (loopAt >= 0 && path.length - 1 - loopAt < 4) return null;
    return { loopAt };
  }

  /** Play a path (a list of dot indices). Returns false if it isn't a move. */
  move(path) {
    const v = this.check(path);
    if (!v) return false;
    const colour = this.cells[path[0]];
    const order = [], clear = new Set();
    const add = (i) => { if (!clear.has(i)) { clear.add(i); order.push(i); } };
    for (const i of path) add(i);
    let loop = null, inside = { cells: [], gaps: [] };
    if (v.loopAt >= 0) {
      loop = path.slice(v.loopAt, -1);
      inside = enclosed(loop);
      for (const i of inside.cells) add(i);
      for (let i = 0; i < N; i++) if (this.cells[i] === colour) add(i);
    }
    const cells = order.map((i) => ({ i, c: this.cells[i] }));
    for (const { i, c } of cells) { this.got[c]++; this.cells[i] = 0; }
    const caught = inside.gaps.filter((g) => this.flies[g]);
    for (const g of caught) { this.flies[g] = 0; this.caught++; }
    this.events.push({ type: "clear", colour, path: path.slice(), loop, cells, inside: inside.cells, gaps: inside.gaps, caught });
    this.fall(loop ? colour : 0);
    this.moves++;
    if (this.fliesOnBoard()) this.drift();
    if (this.done()) { this.status = "won"; this.events.push({ type: "won" }); }
    else if (this.moves >= this.limit) { this.status = "lost"; this.events.push({ type: "lost" }); }
    else if (!this.hasMove()) this.shuffle(false);
    return true;
  }

  /** A new dot's colour; after a loop never the colour just looped (if there are more than two). */
  draw(exclude) {
    if (!exclude || this.K <= 2) return 1 + this.rand.int(this.K);
    const x = 1 + this.rand.int(this.K - 1);
    return x >= exclude ? x + 1 : x;
  }
  fall(exclude) {
    const moves = [], spawn = [];
    for (let c = 0; c < COLS; c++) {
      let w = ROWS - 1;
      for (let r = ROWS - 1; r >= 0; r--) {
        const i = r * COLS + c;
        if (!this.cells[i]) continue;
        if (r !== w) { const to = w * COLS + c; this.cells[to] = this.cells[i]; this.cells[i] = 0; moves.push({ from: i, to }); }
        w--;
      }
      for (let r = w; r >= 0; r--) {
        const i = r * COLS + c;
        this.cells[i] = this.draw(exclude);
        spawn.push({ i, drop: w + 1 });
      }
    }
    this.events.push({ type: "fall", moves, spawn });
  }
  /** Is gap g inside a square of four dots of one colour (a firefly there stays, and others are drawn to it)? */
  lit(g) {
    const i = gapRow(g) * COLS + gapCol(g), v = this.cells[i];
    return !!v && this.cells[i + 1] === v && this.cells[i + COLS] === v && this.cells[i + COLS + 1] === v;
  }
  /**
   * After a move the fireflies wander. One in a square of one colour stays put. One within reach of such a
   * square (CONFIG.flyReach gaps, counted along rows and columns) flies into the nearest. Any other may hop
   * to a free gap next to it (chance: the level's drift).
   */
  drift() {
    const hops = [], reach = CONFIG.flyReach;
    const litFree = [];
    for (let g = 0; g < GAPS; g++) if (!this.flies[g] && this.lit(g)) litFree.push(g);
    for (let g = 0; g < GAPS; g++) {
      if (this.flies[g] !== 1 || this.lit(g)) continue;
      const r = gapRow(g), c = gapCol(g);
      let best = [], bd = reach + 1;
      for (const o of litFree) {
        if (this.flies[o]) continue;
        const d = Math.abs(gapRow(o) - r) + Math.abs(gapCol(o) - c);
        if (d < bd) { bd = d; best = [o]; } else if (d === bd) best.push(o);
      }
      let to = -1, lit = false;
      if (best.length) { to = best[best.length > 1 ? this.rand.int(best.length) : 0]; lit = true; }
      else if (this.level.drift && this.rand.chance(this.level.drift)) {
        const free = [];
        if (r > 0) free.push(g - GCOLS);
        if (r < GROWS - 1) free.push(g + GCOLS);
        if (c > 0) free.push(g - 1);
        if (c < GCOLS - 1) free.push(g + 1);
        const open = free.filter((o) => !this.flies[o]);
        if (open.length) to = open[this.rand.int(open.length)];
      }
      if (to < 0) continue;
      this.flies[g] = 0; this.flies[to] = 2; // 2: moved this turn, so it doesn't move twice
      hops.push({ from: g, to, lit });
    }
    for (let g = 0; g < GAPS; g++) if (this.flies[g]) this.flies[g] = 1;
    if (hops.length) this.events.push({ type: "drift", hops });
  }
  hasMove() {
    for (let i = 0; i < N; i++) {
      const v = this.cells[i];
      if (!v) continue;
      if (colOf(i) < COLS - 1 && this.cells[i + 1] === v) return true;
      if (rowOf(i) < ROWS - 1 && this.cells[i + COLS] === v) return true;
    }
    return false;
  }
  /** No two neighbours share a colour: mix the dots up until some do. */
  shuffle(quiet) {
    for (let tries = 0; tries < 30 && !this.hasMove(); tries++) {
      for (let i = N - 1; i > 0; i--) {
        const j = this.rand.int(i + 1);
        [this.cells[i], this.cells[j]] = [this.cells[j], this.cells[i]];
      }
    }
    if (!this.hasMove()) this.cells[1] = this.cells[0];
    if (!quiet) this.events.push({ type: "shuffle" });
  }

  /** Stars for a won game: three for par moves or fewer, two up to halfway to the limit, else one. */
  stars() {
    if (this.status !== "won") return 0;
    const par = this.level.par;
    if (this.moves <= par) return 3;
    return this.moves <= par + Math.ceil((this.limit - par) / 2) ? 2 : 1;
  }

  clone() {
    const g = Object.create(Game.prototype);
    Object.assign(g, this);
    g.rand = rng(0); g.rand.state = this.rand.state;
    g.cells = this.cells.slice(); g.flies = this.flies.slice();
    g.goal = this.goal.slice(); g.got = this.got.slice();
    g.events = [];
    return g;
  }
  toJSON() {
    return { cells: [...this.cells], flies: [...this.flies], got: this.got.slice(), caught: this.caught, moves: this.moves, status: this.status, r: this.rand.state };
  }
  load(j) {
    if (!j || j.cells.length !== N || j.flies.length !== GAPS) throw new Error("not a Lasso game");
    this.cells.set(j.cells); this.flies.set(j.flies);
    this.got = j.got.slice(); this.caught = j.caught; this.moves = j.moves; this.status = j.status;
    this.rand.state = j.r;
    this.events = [];
    return this;
  }
}
