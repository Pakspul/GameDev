// The rules both variants share: stacks of numbers, the merge, the deal window, targets and unlocks,
// score, undo and saving a run. Pure logic, no DOM, so Node tests and the autoplayer use it as is.
//
// A stack is an array of numbers, bottom first. Its "top run" is the pieces of one number on top.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

export const MERGE = CONFIG.merge;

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
 * `this.open[i]`), says which stacks touch (`touching`), and how a run deals; this class does the rest.
 */
export class Board {
  constructor(variant, seed, { goal = 0 } = {}) {
    this.variant = variant;
    this.seed = seed >>> 0;
    this.r = rng(this.seed);
    this.high = CONFIG.startHigh;   // the highest number made in this run (or the start value)
    this.score = 0;
    this.merges = 0;
    this.actions = 0;               // moves, placements and deals: for the daily's tie-break and the stats
    this.status = "play";           // play | won | lost
    this.goal = goal;               // daily: the number to reach; 0 in a run
    this.events = [];               // what happened, for the renderer and the sounds; the shell drains it
    this.prev = null;               // one step of undo
    this.chain = 0;                 // merges so far in the current action
  }

  // ---- Shared rules ----------------------------------------------------------------------------------
  /** Merge on stack i while its top run is ten or more. Returns the number of merges. */
  mergeAt(i) {
    const s = this.stacks[i];
    let made = 0;
    for (;;) {
      const { v, n } = topRun(s);
      if (!v || n < MERGE) break;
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
    return made;
  }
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
    this.status = this.goal && this.stars() > 0 ? "won" : "lost";
    this.events.push({ type: this.status, stuck: true });
  }
  begin() { this.chain = 0; this.prev = this.snapshot(); this.actions++; }

  // ---- Help --------------------------------------------------------------------------------------------
  canUndo() { return !!this.prev && this.status === "play"; }
  undo() {
    if (!this.canUndo()) return false;
    const p = this.prev;
    this.restore(p);
    this.prev = null;
    this.events.push({ type: "undo" });
    return true;
  }
  /** Take the top run off stack i (the Clear help). */
  canClear(i) { return this.status === "play" && this.open[i] && this.stacks[i].length > 0; }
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
    };
  }
  restore(p) {
    this.stacks = p.stacks.map((s) => s.slice());
    this.open = p.open.slice();
    this.loadExtra(p.extra);
    this.high = p.high; this.score = p.score; this.merges = p.merges; this.actions = p.actions; this.status = p.status;
    this.r.state = p.rs;
  }
  toJSON() { return { variant: this.variant, seed: this.seed, goal: this.goal, now: this.snapshot(), prev: this.prev }; }
  load(j) { this.restore(j.now); this.prev = j.prev || null; return this; }
  saveExtra() { return null; }
  loadExtra() {}
  count() { return this.stacks.reduce((a, s) => a + s.length, 0); }
  /** The numbers on the board now (and waiting in a tray), for the deal's stragglers. */
  numbers() {
    const set = new Set();
    for (const s of this.stacks) for (const v of s) set.add(v);
    for (const s of this.tray || []) if (s) for (const v of s) set.add(v);
    return set;
  }
  /** The variant's own window (config.js), or the shared one. */
  get win() { return CONFIG[this.variant].window || CONFIG.window; }
  weights() { return dealWeights(this.high, this.numbers(), this.win); }
}
