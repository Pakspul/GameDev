// The variants, their deals, and a game in progress (Table): moves, automatic moves, unlimited undo,
// the move count and the clock, saving as a list of moves that replays exactly.
import { hash32 } from "./rng.js";
import { DEALS } from "./deals.js";
import * as klondike from "./variants/klondike.js";
import * as freecell from "./variants/freecell.js";
import * as spider from "./variants/spider.js";
import * as pyramid from "./variants/pyramid.js";
import * as tripeaks from "./variants/tripeaks.js";

export const VARIANTS = { klondike, freecell, spider, pyramid, tripeaks };
export const ORDER = ["klondike", "freecell", "spider", "pyramid", "tripeaks"];
/** Each variant's choices (draw one or three; one, two or four suits) and the one for its daily deal. */
export const CHOICES = { klondike: ["1", "3"], freecell: [""], spider: ["1", "2", "4"], pyramid: [""], tripeaks: [""] };
export const DAILY_OPT = { klondike: "1", freecell: "", spider: "2", pyramid: "", tripeaks: "" };
/** The key of a variant and choice in the deal list: "klondike-3", "freecell". */
export const listKey = (v, o) => (o ? v + "-" + o : v);

/** How many checked deals there are for a variant and choice. */
export const dealCount = (v, o) => DEALS[listKey(v, o)].k.length;
/** The seed of deal n (1-based): the k-th try at that number was the first the solver could win. FROZEN. */
export function candidate(key, n, k) { return hash32("patience", key, n, k); }
export function dealSeed(v, o, n) {
  const L = DEALS[listKey(v, o)], i = (n - 1) % L.k.length;
  return candidate(listKey(v, o), i + 1, L.k[i]);
}
/** Today's deal number for a variant: the same for everyone. */
export function dailyDeal(v, date) { return 1 + (hash32("daily", v, date) % dealCount(v, DAILY_OPT[v])); }

export class Table {
  /** A fresh deal: variant v, choice o, deal number n. */
  constructor(v, o, n) {
    this.v = v; this.o = o; this.n = n;
    this.V = VARIANTS[v];
    this.seed = dealSeed(v, o, n);
    this.s = this.V.deal(this.seed, o);
    // FreeCell sends cards nothing could want up by itself; also an ace lying on top at the start.
    if (this.V.autos) for (let a = this.V.autos(this.s); a; a = this.V.autos(this.s)) this.V.apply(this.s, a);
    this.log = [];      // the player's moves (each with the automatic moves that followed it)
    this.past = [];     // states before each of them, for undo
    this.moves = 0;     // moves counted for the result (undo doesn't take them back)
    this.undos = 0;
    this.hints = 0;
    this.time = 0;      // seconds of play
    this.changed = 0;   // bumped on every change, so the screen knows to look
  }
  get won() { return this.V.won(this.s); }
  get over() { return !!(this.V.over && this.V.over(this.s)); }
  legal(m) { return !!m && this.V.legal(this.s, m); }
  /** Play a move; then any automatic moves (FreeCell sends safe cards up). Returns the automatic moves, or null. */
  play(m) {
    if (!this.legal(m)) return null;
    this.past.push(this.V.clone(this.s));
    this.V.apply(this.s, m);
    const autos = [];
    if (this.V.autos) for (let a = this.V.autos(this.s); a; a = this.V.autos(this.s)) { this.V.apply(this.s, a); autos.push(a); }
    this.log.push(m);
    this.moves++;
    this.changed++;
    return autos;
  }
  canUndo() { return this.past.length > 0; }
  undo() {
    if (!this.past.length) return false;
    this.s = this.past.pop();
    this.log.pop();
    this.undos++;
    this.changed++;
    return true;
  }
  toJSON() { return { v: this.v, o: this.o, n: this.n, log: this.log, moves: this.moves, undos: this.undos, hints: this.hints, time: Math.round(this.time) }; }
  /** A saved game, replayed move by move from its deal. Throws when a move doesn't fit (the rules changed). */
  static load(j) {
    const t = new Table(j.v, j.o, j.n);
    for (const m of j.log) if (!t.play(m)) throw new Error("saved move no longer fits: " + JSON.stringify(m));
    t.moves = j.moves || t.log.length; t.undos = j.undos || 0; t.hints = j.hints || 0; t.time = j.time || 0;
    return t;
  }
}
