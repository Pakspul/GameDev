// The rules both variants share: stacks of numbers, the merge, the deal window, targets and unlocks,
// score, undo and saving a run. Pure logic, no DOM, so Node tests and the autoplayer use it as is.
//
// A stack is an array of numbers, bottom first. Its "top run" is the pieces of one number on top.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

export const MERGE = CONFIG.merge;
/** A wild piece. It takes the number of whatever it touches; on its own it never merges. */
export const WILD = 99;

/** The pieces of one number on top of a stack: { v, n } (v = 0 for an empty stack). */
export function topRun(stack) {
  const L = stack.length;
  if (!L) return { v: 0, n: 0 };
  const v = stack[L - 1];
  let n = 1;
  while (n < L && stack[L - 1 - n] === v) n++;
  return { v, n };
}
export const top = (stack) => (stack.length ? stack[stack.length - 1] : 0);
export const isPure = (stack) => stack.length > 0 && stack.every((x) => x === stack[0]);

/** The numbers a deal brings when `high` is the highest made: [lo, hi]. */
export function dealWindow(high, W = CONFIG.window) {
  const span = spanFor(high, W);
  const hi = Math.max(span, high);
  return [Math.max(1, hi - span + 1), hi];
}
/** How many numbers the window holds: it widens as the run climbs, which is what makes a run end. */
export function spanFor(high, W = CONFIG.window) {
  let span = W.span[0][1];
  for (const [from, n] of W.span) if (high >= from) span = n;
  return span;
}
/**
 * What a deal draws from, as weights: the window, plus any lower number still on the board (a straggler).
 * Without stragglers a few leftover low pieces could never reach ten and would block a stack for good;
 * with them, a deal keeps bringing a number until it has gone from the board, and then never again.
 */
export function dealWeights(high, onBoard, Wn = CONFIG.window) {
  const [lo, hi] = dealWindow(high, Wn);
  const w = {};
  for (let v = lo; v <= hi; v++) w[v] = Wn.weights[v - lo] ?? 1;
  if (onBoard) for (const v of [...onBoard].sort((a, b) => a - b)) if (v < lo) w[v] = Wn.straggler;
  return w;
}
/** A packet of runs: `runs` runs, each of a different number than the one before. */
export function makeRuns(r, weights, runs, runLen) {
  const draw = () => Number(r.weighted(weights));
  const out = [];
  let last = 0;
  for (let i = 0; i < runs; i++) {
    let v = draw();
    for (let k = 0; k < 4 && v === last; k++) v = draw();
    const n = r.range(runLen[0], runLen[1]);
    for (let k = 0; k < n; k++) out.push(v);
    last = v;
  }
  return out;
}

/** The seed of a fresh run (random) or of a day's daily (the same for everyone that day). */
export const runSeed = () => (Math.random() * 4294967296) >>> 0;
export const dailySeed = (variant, date) => hash32("tenfold", variant, date);

/**
 * What both boards have in common. A variant keeps its stacks in `this.stacks` (one per slot or cell, with
 * `this.open[i]`), says which stacks touch (`adjacent`), and how a run deals; this class does the rest.
 *
 * `rules` switches the extras on (hold, orders, wild, ice, noUndo) and `setup` shapes the board (open,
 * unlocks, deals, radius, startStacks, strict). Both are saved with a run, and with both empty a seed
 * plays exactly as it always has. The extras draw from their own generator (`this.x`), never from the deals'.
 */
export class Board {
  constructor(variant, seed, { goal = 0, rules = {}, setup = {} } = {}) {
    this.variant = variant;
    this.seed = seed >>> 0;
    this.r = rng(this.seed);
    this.x = rng(hash32("tenfold", "extras", this.seed));
    this.rules = { ...rules };
    this.setup = { ...setup };
    this.high = CONFIG.startHigh;   // the highest number made in this run (or the start value)
    this.score = 0;
    this.merges = 0;
    this.actions = 0;               // moves, placements and deals: for the daily's tie-break and the stats
    this.status = "play";           // play | won | lost | done (a sprint that used up its deals)
    this.goal = goal;               // daily: the number to reach; 0 in a run
    this.events = [];               // what happened, for the renderer and the sounds; the shell drains it
    this.prev = null;               // one step of undo
    this.chain = 0;                 // merges so far in the current action
    this.turns = 0;                 // deals (Chips) or placements (Honeycomb): what a level's stars count
    this.left = this.setup.deals ?? -1; // deals or trays still to come; -1 = no limit
    this.held = [];                 // the hold pocket: pieces (Chips) or one stack (Honeycomb)
    this.ice = [];                  // frozen stacks
    this.thawed = [];               // ...and those freed during the current action
    this.order = null;              // { v, n }
    this.wait = 0;                  // turns until the next order
  }

  // ---- Shared rules ----------------------------------------------------------------------------------
  /** Merge on stack i while its top run is ten or more. Returns the number of merges. */
  mergeAt(i) {
    const s = this.stacks[i];
    let made = 0;
    for (;;) {
      const { v, n } = topRun(s);
      if (!v || v === WILD || n < MERGE) break;
      s.length -= MERGE;
      s.push(v + 1);
      made++;
      this.merges++;
      const pts = CONFIG.score.merge * (v + 1) * (1 + CONFIG.score.chain * this.chain);
      this.chain++;
      this.score += pts;
      this.events.push({ type: "merge", i, v, to: v + 1, pts, chain: this.chain });
      if (v + 1 > this.high) this.reach(v + 1);
    }
    if (made) this.thaw(i);
    return made;
  }
  /** A merge on stack i frees the frozen stacks next to it. */
  thaw(i) {
    if (!this.ice.length) return;
    for (const j of this.adjacent(i)) {
      if (!this.iced(j)) continue;
      this.ice = this.ice.filter((k) => k !== j);
      this.thawed.push(j);
      this.events.push({ type: "thaw", i: j });
    }
  }
  iced(i) { return this.ice.includes(i); }
  /** Turn `n` wild pieces of stack i, from position `from` up, into number v. */
  unwild(i, from, n, v) {
    if (!n || v === WILD) return;
    for (let k = from; k < from + n; k++) this.stacks[i][k] = v;
    this.events.push({ type: "wild", i, from, n, v });
  }
  /** How many wild pieces lie on top of stack i. */
  wildTop(i) { const t = topRun(this.stacks[i]); return t.v === WILD ? t.n : 0; }
  /** A number for a frozen stack or an order: any in the deal window. */
  windowNumber() { const [lo, hi] = dealWindow(this.high, this.win); return lo + this.x.int(hi - lo + 1); }
  /** A new highest number: the next target, maybe a slot or cell opens, maybe the daily is done. */
  reach(n) {
    const was = this.high;
    this.high = n;
    this.events.push({ type: "target", n, was });
    for (const [at, i] of this.unlockList()) {
      if (at <= n && !this.open[i]) { this.open[i] = true; this.events.push({ type: "unlock", i, at }); }
    }
    if (this.goal && n >= this.goal && this.status === "play") { this.status = "won"; this.events.push({ type: "won" }); }
  }
  /** The next targets after `high`, and what each one opens (for the progress bar). */
  targets(count = 5) {
    const out = [];
    for (let n = this.high + 1; out.length < count; n++) {
      const opens = this.unlockList().some(([at, i]) => at === n && !this.open[i]);
      out.push({ n, opens, goal: this.goal === n });
      if (this.goal && n >= this.goal) break;
    }
    return out;
  }
  /** Stars in a daily, by the highest number reached. */
  stars() {
    if (!this.goal) return 0;
    return this.high >= this.goal ? 3 : this.high >= this.goal - 1 ? 2 : this.high >= this.goal - 2 ? 1 : 0;
  }
  lose() {
    if (this.status !== "play") return;
    this.status = this.goal && !this.setup.strict && this.stars() > 0 ? "won" : "lost";
    this.events.push({ type: this.status, stuck: true });
  }
  /** A sprint that has nothing left to deal. */
  finish() {
    if (this.status !== "play") return;
    this.status = "done";
    this.events.push({ type: "done" });
  }
  begin() { this.chain = 0; this.thawed = []; this.prev = this.snapshot(); this.actions++; }
  turn() { this.turns++; if (this.wait > 0) this.wait--; }
  /** After every action: keep the order possible, and see whether the board is stuck. */
  check() {
    this.upkeep();
    if (this.status === "play" && this.stuck()) this.lose();
  }

  // ---- Orders ------------------------------------------------------------------------------------------
  upkeep() {
    if (!this.rules.orders || this.status !== "play") return;
    // A number the deals have left behind and the board no longer holds can't be asked for.
    if (this.order && this.order.v < dealWindow(this.high, this.win)[0] && !this.numbers().has(this.order.v)) this.order = null;
    if (!this.order && this.wait <= 0) {
      const [a, b] = CONFIG.orders.n[this.variant];
      const v = this.windowNumber();
      this.order = { v, n: a + this.x.int(b - a + 1) };
    }
  }
  canFulfil(i) {
    if (!this.order || this.status !== "play" || !this.open[i] || this.iced(i)) return false;
    const t = topRun(this.stacks[i]);
    return t.v === this.order.v && t.n >= this.order.n;
  }
  /** Hand the order in from stack i. It can't be undone (its sparks are paid at once). */
  fulfil(i) {
    if (!this.canFulfil(i)) return false;
    this.begin();
    const { v, n } = this.order;
    this.stacks[i].length -= n;
    this.order = null;
    this.wait = CONFIG.orders.wait;
    this.events.push({ type: "order", i, v, n });
    this.prev = null;
    this.afterClear(i);
    return true;
  }
  skipOrder() {
    if (!this.order || this.status !== "play") return false;
    this.order = null;
    this.wait = CONFIG.orders.wait;
    return true;
  }

  // ---- Help --------------------------------------------------------------------------------------------
  canUndo() { return !!this.prev && this.status === "play"; }
  undo() {
    if (!this.canUndo()) return false;
    const p = this.prev;
    this.restore(p);
    this.prev = null;
    this.upkeep();
    this.events.push({ type: "undo" });
    return true;
  }
  /** Take the top run off stack i (the Clear help). */
  canClear(i) { return this.status === "play" && this.open[i] && !this.iced(i) && this.stacks[i].length > 0; }
  clear(i) {
    if (!this.canClear(i)) return false;
    this.begin();
    const { v, n } = topRun(this.stacks[i]);
    this.stacks[i].length -= n;
    this.events.push({ type: "clear", i, v, n });
    this.afterClear(i);
    return true;
  }
  afterClear() {}

  // ---- Saving ------------------------------------------------------------------------------------------
  snapshot() {
    return {
      stacks: this.stacks.map((s) => s.slice()), open: this.open.slice(), extra: this.saveExtra(),
      high: this.high, score: this.score, merges: this.merges, actions: this.actions, status: this.status, rs: this.r.state,
      turns: this.turns, left: this.left, held: this.held.slice(), ice: this.ice.slice(), order: this.order && { ...this.order }, wait: this.wait, xs: this.x.state,
    };
  }
  restore(p) {
    this.stacks = p.stacks.map((s) => s.slice());
    this.open = p.open.slice();
    this.loadExtra(p.extra);
    this.high = p.high; this.score = p.score; this.merges = p.merges; this.actions = p.actions; this.status = p.status;
    this.r.state = p.rs;
    // Runs saved before the extras have none of these.
    this.turns = p.turns ?? 0;
    this.left = p.left ?? this.left;
    this.held = (p.held || []).slice();
    this.ice = (p.ice || []).slice();
    this.order = p.order ? { ...p.order } : null;
    this.wait = p.wait ?? 0;
    if (p.xs != null) this.x.state = p.xs;
  }
  toJSON() { return { variant: this.variant, seed: this.seed, goal: this.goal, rules: this.rules, setup: this.setup, now: this.snapshot(), prev: this.prev }; }
  /** Carry on a saved game. The board must have been made with the same seed, rules and setup. */
  load(j) { this.restore(j.now); this.prev = j.prev || null; this.upkeep(); return this; }
  saveExtra() { return null; }
  loadExtra() {}
  count() { return this.stacks.reduce((a, s) => a + s.length, 0); }
  /** The numbers on the board now (and waiting in a tray), for the deal's stragglers. */
  numbers() {
    const set = new Set();
    for (const s of this.stacks) for (const v of s) set.add(v);
    for (const s of this.tray || []) if (s) for (const v of s) set.add(v);
    for (const v of this.held) set.add(v);
    set.delete(WILD);
    return set;
  }
  /** The variant's own window (config.js), or the shared one. */
  get win() { return CONFIG[this.variant].window || CONFIG.window; }
  weights() { return dealWeights(this.high, this.numbers(), this.win); }
}
