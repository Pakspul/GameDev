// Chips: numbered chips in columns. Move the top run of one number onto the same number or into an empty
// column, as many as fit. Deal brings new chips onto some columns. Ten of one number in a column merge into
// one chip of the next number. The run ends when every open column is full.
import { CONFIG } from "./config.js";
import { Board, topRun, top, makeRuns } from "./core.js";

const C = CONFIG.chips;

export class Chips extends Board {
  constructor(seed, opts = {}) {
    super("chips", seed, opts);
    const n = C.cols * C.rows;
    this.stacks = Array.from({ length: n }, () => []);
    this.open = Array.from({ length: n }, (_, i) => C.open.includes(i));
    for (let k = 0; k < C.startDeals; k++) this.dealInto();
    this.events.length = 0;
  }
  unlockList() { return C.unlocks; }
  get cap() { return C.cap; }
  room(i) { return C.cap - this.stacks[i].length; }

  /** How many chips would move from column a to column b (0 if it can't). */
  canMove(a, b) {
    if (this.status !== "play" || a === b || !this.open[a] || !this.open[b]) return 0;
    const s = this.stacks[a], t = this.stacks[b];
    if (!s.length) return 0;
    const { v, n } = topRun(s);
    if (t.length && top(t) !== v) return 0;
    return Math.min(n, this.room(b));
  }
  move(a, b) {
    const n = this.canMove(a, b);
    if (!n) return 0;
    this.begin();
    const v = top(this.stacks[a]);
    this.stacks[a].length -= n;
    for (let k = 0; k < n; k++) this.stacks[b].push(v);
    this.events.push({ type: "move", from: a, to: b, v, n });
    this.mergeAt(b);
    this.check();
    return n;
  }

  canDeal() { return this.status === "play" && this.stacks.some((s, i) => this.open[i] && s.length < C.cap); }
  deal() {
    if (!this.canDeal()) return false;
    this.begin();
    this.dealInto();
    this.check();
    return true;
  }
  dealInto() {
    const r = this.r, D = C.deal;
    const free = [];
    for (let i = 0; i < this.stacks.length; i++) if (this.open[i] && this.stacks[i].length < C.cap) free.push(i);
    const openCount = this.open.filter(Boolean).length;
    const want = Math.min(free.length, Math.ceil(openCount * D.share));
    // The shortest columns get the chips (ties broken from the seed), so a tall column you are building
    // stays yours: what you see is what the next deal will spare.
    const tie = free.map(() => r.next());
    const order = free.map((i, k) => [i, k]).sort((x, y) => this.stacks[x[0]].length - this.stacks[y[0]].length || tie[x[1]] - tie[y[1]]).map((x) => x[0]);
    free.splice(0, free.length, ...order);
    const put = [], w = this.weights();
    for (const i of free.slice(0, want).sort((a, b) => a - b)) {
      const chips = makeRuns(r, w, r.range(D.runs[0], D.runs[1]), D.runLen).slice(0, this.room(i));
      this.stacks[i].push(...chips);
      put.push({ i, chips });
    }
    this.events.push({ type: "deal", put });
    for (const p of put) this.mergeAt(p.i);
  }

  /** Every open column full: nothing can move and nothing can be dealt. */
  stuck() { return !this.canDeal(); }
  check() { if (this.status === "play" && this.stuck()) this.lose(); }
  afterClear() { this.check(); }

  /** Every legal move, for hints and the autoplayer: [from, to, n]. */
  moves() {
    const out = [];
    for (let a = 0; a < this.stacks.length; a++) for (let b = 0; b < this.stacks.length; b++) {
      const n = this.canMove(a, b);
      if (n) out.push([a, b, n]);
    }
    return out;
  }
}
