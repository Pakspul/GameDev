// Block Party's rules, without a browser: the board, placing a piece, clearing full rows and columns, the
// combo and the score, gems and their goal, dealing a fair tray, help (undo, swap, bomb), and saving.
//
// The game changes its state at once and lists what happened in `events` (place, clear, perfect, deal,
// gems, won, stuck, lost, undo, swap, bomb). The renderer and the sounds play those events.
import { CONFIG, dealTries } from "./config.js";
import { SHAPES } from "./shapes.js";
import { rng, hash32 } from "./rng.js";

const N = CONFIG.size;
export const idx = (r, c) => r * N + c;

/** A new random seed for a classic run (not for anything that has to be the same for everyone). */
export const runSeed = () => (Math.random() * 4294967296) >>> 0;
export const dailySeed = (date) => hash32("block-party.daily", date);

export class Board {
  /** opts: { mode: "classic" | "gems", seed, level? (from levels.js, for gems) } */
  constructor(opts = {}) {
    this.mode = opts.mode || "classic";
    this.seed = opts.seed >>> 0;
    this.cells = new Array(N * N).fill(0);   // colour of the block in each cell, 0 = empty
    this.gems = new Array(N * N).fill(0);    // gem in that block, 0 = none
    this.tray = new Array(CONFIG.tray).fill(null);
    this.score = 0; this.combo = 0; this.since = 0; this.placed = 0; this.dealt = 0;
    this.status = "play";                    // play | stuck | won | lost
    this.goal = null; this.got = null;       // gems: per gem type (index 1..gemTypes)
    this.level = 0; this.pieceGem = 0; this.par = 0;
    this.prev = null;
    this.events = [];
    const L = opts.level;
    if (L) {
      this.mode = "gems";
      this.level = L.n; this.seed = L.seed >>> 0;
      this.cells = L.cells.slice(); this.gems = L.gems.slice();
      this.goal = L.goal.slice(); this.got = L.goal.map(() => 0);
      this.pieceGem = L.pieceGem; this.par = L.par;
    }
    this.r = rng(hash32(this.seed, "deal"));
    this.deal();
    this.events.length = 0;
    this.prev = null;
    this.check();
    this.events.length = 0;
  }

  // ---- Looking ----------------------------------------------------------------------------------------------
  shape(p) { return SHAPES[p.s]; }
  /** Can piece p go with its top-left on (r, c)? */
  fits(p, r, c) {
    const sh = SHAPES[p.s];
    if (r < 0 || c < 0 || r + sh.h > N || c + sh.wd > N) return false;
    for (const [y, x] of sh.cells) if (this.cells[idx(r + y, c + x)]) return false;
    return true;
  }
  canPlace(t, r, c) { const p = this.tray[t]; return !!p && this.status === "play" && this.fits(p, r, c); }
  fitsAnywhere(p) {
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (this.fits(p, r, c)) return true;
    return false;
  }
  anyMove() { return this.tray.some((p) => p && this.fitsAnywhere(p)); }
  filled() { let n = 0; for (const v of this.cells) if (v) n++; return n; }
  /** The rows and columns that placing tray piece t on (r, c) would complete (for the preview). */
  linesIf(t, r, c) {
    const p = this.tray[t];
    if (!p || !this.fits(p, r, c)) return { rows: [], cols: [] };
    const occ = this.cells.map((v) => v > 0);
    for (const [y, x] of SHAPES[p.s].cells) occ[idx(r + y, c + x)] = true;
    return fullLines(occ);
  }
  /** Gems still needed, per type (gems mode). */
  need(type) { return this.goal ? Math.max(0, this.goal[type] - this.got[type]) : 0; }
  won() { return !!this.goal && this.goal.every((g, k) => this.got[k] >= g); }
  /** Stars for a won gem level: by pieces used against par. */
  stars() {
    if (this.status !== "won") return 0;
    return this.placed <= this.par ? 3 : this.placed <= Math.round(this.par * CONFIG.levels.twoStar) ? 2 : 1;
  }

  // ---- Playing ----------------------------------------------------------------------------------------------
  place(t, r, c) {
    if (!this.canPlace(t, r, c)) return false;
    this.prev = this.snapshot();
    const p = this.tray[t], sh = SHAPES[p.s];
    const at = [];
    sh.cells.forEach(([y, x], k) => {
      const i = idx(r + y, c + x);
      this.cells[i] = p.c;
      this.gems[i] = 0;
      for (const [gk, type] of p.g) if (gk === k) this.gems[i] = type;
      at.push(i);
    });
    this.tray[t] = null;
    this.placed++;
    const pts = sh.cells.length * CONFIG.score.perBlock;
    this.score += pts;
    this.events.push({ type: "place", t, r, c, cells: at, colour: p.c, points: pts });
    this.clearLines(r + sh.h / 2, c + sh.wd / 2);
    if (this.mode === "gems" && this.won()) {
      this.status = "won";
      this.events.push({ type: "won" });
      return true;
    }
    if (this.tray.every((x) => !x)) this.deal();
    this.check();
    return true;
  }

  /** Clear every full row and column; (or, oc) is where the blast starts, for the animation's order. */
  clearLines(or, oc) {
    const occ = this.cells.map((v) => v > 0);
    const { rows, cols } = fullLines(occ);
    const S = CONFIG.score;
    const lines = rows.length + cols.length;
    if (!lines) {
      this.since++;
      if (this.since >= S.grace) this.combo = 0;
      return;
    }
    const set = new Set();
    for (const r of rows) for (let c = 0; c < N; c++) set.add(idx(r, c));
    for (const c of cols) for (let r = 0; r < N; r++) set.add(idx(r, c));
    const cells = [];
    for (const i of set) {
      cells.push({ i, c: this.cells[i], g: this.gems[i] });
      if (this.gems[i] && this.got) this.got[this.gems[i]]++;
      this.cells[i] = 0; this.gems[i] = 0;
    }
    cells.sort((a, b) => dist(a.i, or, oc) - dist(b.i, or, oc));
    this.combo++; this.since = 0;
    const points = S.pointsPerCell * set.size * lines * this.combo;
    this.score += points;
    this.events.push({ type: "clear", rows, cols, cells, lines, combo: this.combo, points, at: [or, oc] });
    if (this.cells.every((v) => !v)) {
      const bonus = S.perfect * this.combo;
      this.score += bonus;
      this.events.push({ type: "perfect", points: bonus });
    }
  }

  /** After a move: stuck when no piece in the tray fits anywhere. Stuck is not the end: help can get you out. */
  check() {
    if (this.status === "won" || this.status === "lost") return;
    const was = this.status;
    this.status = this.anyMove() ? "play" : "stuck";
    if (this.status === "stuck" && was !== "stuck") this.events.push({ type: "stuck" });
  }
  /** Give up when stuck: the run or level is over. */
  end() {
    if (this.status === "won" || this.status === "lost") return;
    this.status = "lost";
    this.events.push({ type: "lost" });
  }

  // ---- Dealing ----------------------------------------------------------------------------------------------
  drawPiece(crowded) {
    const r = this.r;
    const w = SHAPES.map((s) => s.w * (crowded && s.cells.length >= 5 ? CONFIG.deal.bigFactor : 1));
    let total = 0;
    for (const x of w) total += x;
    let x = r.float() * total, s = 0;
    for (; s < w.length - 1; s++) { x -= w[s]; if (x < 0) break; }
    const p = { s, c: r.range(1, CONFIG.colours), g: [] };
    if (this.mode === "gems" && r.chance(this.pieceGem)) {
      const weights = this.goal.map((_, k) => (k ? this.need(k) : 0));
      let sum = 0;
      for (const v of weights) sum += v;
      if (sum > 0) {
        let y = r.float() * sum, type = 1;
        for (; type < weights.length - 1; type++) { y -= weights[type]; if (y < 0) break; }
        while (!weights[type]) type--;
        p.g.push([r.int(SHAPES[s].cells.length), type]);
      }
    }
    return p;
  }
  /** Three new pieces, as fair as the deal rules say (config.js deal). */
  drawTray(count) {
    const tries = this.mode === "gems" ? CONFIG.deal.levelTries : dealTries(this.score);
    const crowded = this.filled() / (N * N) > CONFIG.deal.crowded;
    let first = null, some = null;
    for (let k = 0; k < tries; k++) {
      const tray = [];
      for (let j = 0; j < count; j++) tray.push(this.drawPiece(crowded));
      const fit = tray.map((p) => this.fitsAnywhere(p));
      if (fit.every(Boolean)) return tray;
      if (!some && fit.some(Boolean)) some = tray;
      if (!first) first = tray;
    }
    return some || first;
  }
  deal() {
    this.tray = this.drawTray(CONFIG.tray);
    this.dealt++;
    this.events.push({ type: "deal", slots: this.tray.map((_, k) => k) });
  }

  // ---- Help -------------------------------------------------------------------------------------------------
  canUndo() { return !!this.prev && this.status !== "won" && this.status !== "lost"; }
  undo() {
    if (!this.canUndo()) return false;
    this.restore(this.prev);
    this.prev = null;
    this.events.push({ type: "undo" });
    return true;
  }
  /** New pieces for the ones not yet placed. Can't be undone (undo would be a free reroll otherwise). */
  canSwap() { return this.status === "play" || this.status === "stuck"; }
  swap() {
    if (!this.canSwap()) return false;
    const slots = [];
    this.tray.forEach((p, k) => { if (p) slots.push(k); });
    const fresh = this.drawTray(slots.length);
    slots.forEach((k, j) => { this.tray[k] = fresh[j]; });
    this.prev = null;
    this.events.push({ type: "deal", slots, swap: true });
    this.check();
    return true;
  }
  /** Blow up the 3×3 around (r, c): its blocks go, and their gems count. */
  canBomb() { return (this.status === "play" || this.status === "stuck") && this.filled() > 0; }
  bomb(r, c) {
    if (!this.canBomb()) return false;
    const cells = [];
    for (let y = r - 1; y <= r + 1; y++) for (let x = c - 1; x <= c + 1; x++) {
      if (y < 0 || x < 0 || y >= N || x >= N) continue;
      const i = idx(y, x);
      if (!this.cells[i]) continue;
      cells.push({ i, c: this.cells[i], g: this.gems[i] });
      if (this.gems[i] && this.got) this.got[this.gems[i]]++;
      this.cells[i] = 0; this.gems[i] = 0;
    }
    if (!cells.length) return false;
    this.prev = null;
    this.events.push({ type: "bomb", r, c, cells });
    if (this.mode === "gems" && this.won()) { this.status = "won"; this.events.push({ type: "won" }); return true; }
    this.check();
    return true;
  }

  // ---- Saving -----------------------------------------------------------------------------------------------
  snapshot() {
    return {
      cells: this.cells.slice(), gems: this.gems.slice(), tray: this.tray.map((p) => p && { s: p.s, c: p.c, g: p.g.map((x) => x.slice()) }),
      score: this.score, combo: this.combo, since: this.since, placed: this.placed, dealt: this.dealt,
      got: this.got && this.got.slice(), status: this.status, rng: this.r.state,
    };
  }
  restore(s) {
    this.cells = s.cells.slice(); this.gems = s.gems.slice();
    this.tray = s.tray.map((p) => p && { s: p.s, c: p.c, g: p.g.map((x) => x.slice()) });
    this.score = s.score; this.combo = s.combo; this.since = s.since; this.placed = s.placed; this.dealt = s.dealt;
    this.got = s.got && s.got.slice(); this.status = s.status; this.r.state = s.rng;
  }
  toJSON() {
    return {
      v: 1, mode: this.mode, seed: this.seed, level: this.level, goal: this.goal, pieceGem: this.pieceGem, par: this.par,
      now: this.snapshot(), prev: this.prev,
    };
  }
  /** Carry on a saved game exactly where it was. */
  load(j) {
    this.mode = j.mode; this.seed = j.seed; this.level = j.level || 0;
    this.goal = j.goal ? j.goal.slice() : null; this.pieceGem = j.pieceGem || 0; this.par = j.par || 0;
    this.restore(j.now);
    this.prev = j.prev || null;
    this.events.length = 0;
    return this;
  }
}

function fullLines(occ) {
  const rows = [], cols = [];
  for (let r = 0; r < N; r++) { let f = true; for (let c = 0; c < N && f; c++) f = occ[idx(r, c)]; if (f) rows.push(r); }
  for (let c = 0; c < N; c++) { let f = true; for (let r = 0; r < N && f; r++) f = occ[idx(r, c)]; if (f) cols.push(c); }
  return { rows, cols };
}
function dist(i, r, c) { const y = Math.floor(i / N) + 0.5, x = (i % N) + 0.5; return Math.abs(y - r) + Math.abs(x - c); }
