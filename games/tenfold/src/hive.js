// Honeycomb: stacks of numbered hexagons on a honeycomb. Place one of the three offered stacks on an empty
// cell. Touching stacks with the same number on top pass those pieces to one of them; ten of one number on
// top merge into one of the next number, and the new top may match again: chain reactions. A new three come
// when all three are placed. The run ends when a stack is waiting and no cell is free.
import { CONFIG } from "./config.js";
import { Board, topRun, top, isPure, makeRuns } from "./core.js";

const H = CONFIG.hive;
const DIRS = [[1, 0], [1, -1], [0, -1], [-1, 0], [-1, 1], [0, 1]];

/** The cells of a hexagon of hexagons, in axial coordinates, row by row. */
export function hexCells(radius) {
  const cells = [];
  for (let r = -radius; r <= radius; r++)
    for (let q = Math.max(-radius, -r - radius); q <= Math.min(radius, -r + radius); q++) cells.push({ q, r });
  return cells;
}
/** The board's layout for a radius: cells, each cell's neighbours, and the corners of the outer ring in the
 *  order they open (top-left, then clockwise). Built once per radius. */
const LAYOUTS = new Map();
export function layout(radius) {
  if (LAYOUTS.has(radius)) return LAYOUTS.get(radius);
  const cells = hexCells(radius);
  const index = new Map(cells.map((c, i) => [c.q + "," + c.r, i]));
  const neighbours = cells.map(({ q, r }) => DIRS.map(([dq, dr]) => index.get(q + dq + "," + (r + dr))).filter((i) => i !== undefined));
  const R = radius;
  const corners = [[0, -R], [R, -R], [R, 0], [0, R], [-R, R], [-R, 0]].map(([q, r]) => index.get(q + "," + r));
  const L = { cells, neighbours, corners };
  LAYOUTS.set(radius, L);
  return L;
}

export class Hive extends Board {
  constructor(seed, opts = {}) {
    super("hive", seed, opts);
    const L = layout(H.radius);
    this.cells = L.cells;
    this.neighbours = L.neighbours;
    this.corners = L.corners;
    this.stacks = L.cells.map(() => []);
    this.open = L.cells.map((_, i) => !L.corners.includes(i));
    this.tray = [];
    // A few stacks on the board to start, on cells apart from each other.
    for (let k = 0; k < H.startStacks; k++) {
      const free = this.freeCells().filter((i) => this.neighbours[i].every((j) => !this.stacks[j].length));
      const pool = free.length ? free : this.freeCells();
      this.stacks[pool[this.r.int(pool.length)]] = this.makeStack();
    }
    this.refill();
    this.events.length = 0;
  }
  unlockList() { return H.unlocks.map((at, k) => [at, this.corners[k]]); }
  makeStack() {
    const S = H.stack, r = this.r;
    const runs = r.range(S.runs[0], S.runs[1]);
    const total = r.range(S.min, S.max);
    // Split `total` pieces over `runs` runs of at least one each.
    const lens = Array(Math.min(runs, total)).fill(1);
    for (let k = lens.length; k < total; k++) lens[r.int(lens.length)]++;
    const out = [], w = this.weights();
    let last = 0;
    for (const n of lens) {
      let v = makeRuns(r, w, 1, [1, 1])[0];
      for (let k = 0; k < 4 && v === last; k++) v = makeRuns(r, w, 1, [1, 1])[0];
      for (let k = 0; k < n; k++) out.push(v);
      last = v;
    }
    return out;
  }
  refill() {
    this.tray = Array.from({ length: H.tray }, () => this.makeStack());
    this.events.push({ type: "deal", tray: this.tray.map((s) => s.slice()) });
  }
  freeCells() { const out = []; for (let i = 0; i < this.stacks.length; i++) if (this.open[i] && !this.stacks[i].length) out.push(i); return out; }

  canPlace(t, i) { return this.status === "play" && !!this.tray[t] && this.open[i] && !this.stacks[i].length; }
  place(t, i) {
    if (!this.canPlace(t, i)) return false;
    this.begin();
    this.stacks[i] = this.tray[t];
    this.tray[t] = null;
    this.events.push({ type: "place", t, i, stack: this.stacks[i].slice() });
    this.settle([i]);
    if (this.status === "play" && this.tray.every((s) => !s)) this.refill();
    this.check();
    return true;
  }

  /** Pass matching tops between touching stacks and merge, until nothing changes. */
  settle(active) {
    for (let guard = 0; active.length && guard < 400; guard++) {
      const c = active.shift();
      const s = this.stacks[c];
      if (!s.length) continue;
      const v = top(s);
      const group = [c, ...this.neighbours[c].filter((j) => this.open[j] && this.stacks[j].length && top(this.stacks[j]) === v)];
      if (group.length > 1) {
        const dest = this.pickDest(group, c);
        for (const g of group) {
          if (g === dest) continue;
          const { n } = topRun(this.stacks[g]);
          this.stacks[g].length -= n;
          for (let k = 0; k < n; k++) this.stacks[dest].push(v);
          this.events.push({ type: "move", from: g, to: dest, v, n });
          active.push(g);
        }
        this.mergeAt(dest);
        active.unshift(dest);
      } else if (this.mergeAt(c)) active.unshift(c);
    }
  }
  /** Where a group's matching pieces gather: a stack of only that number first (so mixed stacks open up),
   *  then the one with the most of it on top, then the stack that just changed. */
  pickDest(group, c) {
    let best = c, bestScore = -1;
    for (const g of group) {
      const s = this.stacks[g];
      const sc = (isPure(s) ? 1000 : 0) + topRun(s).n * 2 + (g === c ? 1 : 0);
      if (sc > bestScore) { best = g; bestScore = sc; }
    }
    return best;
  }

  stuck() { return this.tray.some(Boolean) && !this.freeCells().length; }
  check() { if (this.status === "play" && this.stuck()) this.lose(); }
  afterClear(i) { this.settle([i]); this.check(); }

  saveExtra() { return { tray: this.tray.map((s) => (s ? s.slice() : null)) }; }
  loadExtra(x) { this.tray = (x && x.tray ? x.tray : []).map((s) => (s ? s.slice() : null)); }
}
