// Chips: numbered chips in columns. Move the top run of one number onto the same number or into an empty
// column, as many as fit. Deal brings new chips onto some columns. Ten of one number in a column merge into
// one chip of the next number. The run ends when every open column is full.
//
// Extras: a hold pocket (park / unpark), wild chips, and a frozen column.
import { CONFIG } from "./config.js";
import { Board, WILD, topRun, top, makeRuns } from "./core.js";

const C = CONFIG.chips;

export class Chips extends Board {
  constructor(seed, opts = {}) {
    super("chips", seed, opts);
    const n = C.cols * C.rows;
    const open = this.setup.open || C.open;
    this.stacks = Array.from({ length: n }, () => []);
    this.open = Array.from({ length: n }, (_, i) => open.includes(i));
    for (let k = 0; k < C.startDeals; k++) this.dealInto(true);
    if (this.rules.ice) this.freeze();
    this.events.length = 0;
    this.upkeep();
  }
  unlockList() { return this.setup.unlocks || C.unlocks; }
  get cap() { return C.cap; }
  room(i) { return this.iced(i) ? 0 : C.cap - this.stacks[i].length; }
  usable(i) { return this.open[i] && !this.iced(i); }
  /** The columns next to one, in the grid. */
  adjacent(i) {
    const c = i % C.cols, r = Math.floor(i / C.cols), out = [];
    if (c > 0) out.push(i - 1);
    if (c < C.cols - 1) out.push(i + 1);
    if (r > 0) out.push(i - C.cols);
    if (r < C.rows - 1) out.push(i + C.cols);
    return out;
  }
  /** One open column starts frozen. */
  freeze() {
    const pool = this.stacks.map((_, i) => i).filter((i) => this.open[i]);
    const i = pool[this.x.int(pool.length)];
    this.stacks[i] = Array(CONFIG.ice.pieces).fill(this.windowNumber());
    this.ice = [i];
  }

  /** How many chips would move from column a to column b (0 if it can't). */
  canMove(a, b) {
    if (this.status !== "play" || a === b || !this.usable(a) || !this.usable(b)) return 0;
    const s = this.stacks[a];
    if (!s.length) return 0;
    const { v, n } = topRun(s);
    return this.fits(v, b) ? Math.min(n, this.room(b)) : 0;
  }
  /** Can a piece of number v go on column b? A wild goes anywhere, and anything goes onto a wild. */
  fits(v, b) { const t = this.stacks[b]; return !t.length || v === WILD || top(t) === v || top(t) === WILD; }
  /** Put n pieces of v on column b, turning wilds (theirs or the column's) into the number they meet. */
  put(b, v, n) {
    const wilds = this.wildTop(b);
    if (v !== WILD && wilds) this.unwild(b, this.stacks[b].length - wilds, wilds, v);
    const base = this.stacks[b].length, under = top(this.stacks[b]);
    for (let k = 0; k < n; k++) this.stacks[b].push(v);
    return () => { if (v === WILD && under && under !== WILD) this.unwild(b, base, n, under); };
  }
  move(a, b) {
    const n = this.canMove(a, b);
    if (!n) return 0;
    this.begin();
    const v = top(this.stacks[a]);
    this.stacks[a].length -= n;
    const join = this.put(b, v, n);
    this.events.push({ type: "move", from: a, to: b, v, n });
    join();
    this.mergeAt(b);
    this.check();
    return n;
  }

  // ---- The hold pocket -----------------------------------------------------------------------------------
  /** How many chips of column a's top run the pocket would take. */
  canPark(a) {
    if (!this.rules.hold || this.status !== "play" || !this.usable(a) || !this.stacks[a].length) return 0;
    const { v, n } = topRun(this.stacks[a]);
    if (this.held.length && this.held[0] !== v) return 0;
    return Math.min(n, CONFIG.hold.cap - this.held.length);
  }
  park(a) {
    const n = this.canPark(a);
    if (!n) return 0;
    this.begin();
    const v = top(this.stacks[a]);
    this.stacks[a].length -= n;
    for (let k = 0; k < n; k++) this.held.push(v);
    this.events.push({ type: "park", from: a, v, n });
    this.check();
    return n;
  }
  canUnpark(b) {
    if (this.status !== "play" || !this.held.length || !this.usable(b) || !this.fits(this.held[0], b)) return 0;
    return Math.min(this.held.length, this.room(b));
  }
  unpark(b) {
    const n = this.canUnpark(b);
    if (!n) return 0;
    this.begin();
    const v = this.held[0];
    this.held.length -= n;
    const join = this.put(b, v, n);
    this.events.push({ type: "unpark", to: b, v, n });
    join();
    this.mergeAt(b);
    this.check();
    return n;
  }

  // ---- Dealing -------------------------------------------------------------------------------------------
  full() { return !this.stacks.some((s, i) => this.usable(i) && s.length < C.cap); }
  canDeal() { return this.status === "play" && this.left !== 0 && !this.full(); }
  deal() {
    if (!this.canDeal()) return false;
    this.begin();
    if (this.left > 0) this.left--;
    this.turn();
    this.dealInto();
    this.check();
    return true;
  }
  dealInto(start = false) {
    const r = this.r, D = C.deal;
    const free = [];
    for (let i = 0; i < this.stacks.length; i++) if (this.usable(i) && this.stacks[i].length < C.cap) free.push(i);
    const openCount = this.open.filter((o, i) => o && !this.iced(i)).length;
    const want = Math.min(free.length, Math.ceil(openCount * D.share));
    // The shortest columns get the chips (ties broken from the seed), so a tall column you are building
    // stays yours: what you see is what the next deal will spare.
    const tie = free.map(() => r.next());
    const order = free.map((i, k) => [i, k]).sort((x, y) => this.stacks[x[0]].length - this.stacks[y[0]].length || tie[x[1]] - tie[y[1]]).map((x) => x[0]);
    free.splice(0, free.length, ...order);
    const put = [], w = this.weights();
    for (const i of free.slice(0, want).sort((a, b) => a - b)) {
      const chips = makeRuns(r, w, r.range(D.runs[0], D.runs[1]), D.runLen).slice(0, this.room(i));
      put.push({ i, chips });
    }
    if (!start && this.rules.wild && put.length && this.x.next() < CONFIG.wild.chance) {
      const p = put[this.x.int(put.length)];
      if (p.chips.length < this.room(p.i)) p.chips.push(WILD);
    }
    // Wild chips already on top of a column take the number that lands on them.
    const joins = [];
    for (const p of put) {
      const wilds = this.wildTop(p.i);
      if (wilds) joins.push([p.i, this.stacks[p.i].length - wilds, wilds, p.chips[0]]);
      this.stacks[p.i].push(...p.chips);
    }
    this.events.push({ type: "deal", put });
    for (const j of joins) this.unwild(...j);
    for (const p of put) this.mergeAt(p.i);
  }

  /** Every open column full (nothing can move or be dealt) and no room in the pocket either. */
  stuck() { return this.full() && !this.stacks.some((_, i) => this.canPark(i)); }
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
