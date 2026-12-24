// Lie Low's rules: one game of four nights. No browser. A game is its seed, level and list of moves, so it's
// saved as that and played again on loading.
//
// First you choose a hideout. Every night: choose a break-in, then move from street to street until you're home,
// in at most CONFIG.moves moves. After each move every officer walks up to two corners, and then asks about the
// streets there, one at a time until he finds a trace ("was he here tonight?", never when), or tries an arrest.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";
import { makeMap, route, jobsFor } from "./map.js";
import { think, posts, walkTo, deed, walks } from "./hunters.js";

const C = CONFIG;

export class Game {
  constructor(seed, level = "normal") {
    this.seed = seed >>> 0; this.level = level; this.rules = C.levels[level];
    this.map = makeMap(this.seed);
    this.rng = rng(hash32("lie-low officers", this.seed));
    this.status = "hide";        // hide (choose a hideout) | job (choose a break-in) | run | won | lost
    this.why = null;             // lost: arrest | dawn | stuck
    this.night = 0; this.turn = 0; this.home = -1; this.at = -1;
    this.officers = []; this.path = [];   // the streets of tonight, the break-in first
    this.facts = [];             // what everybody knows, per night (see hunters.js): never the hideout or where you are
    this.log = [];               // moves, for saving
    this.history = [];           // one record per move, for the screen and for watching back
    this.toNight();
  }

  get now() { return this.facts[this.facts.length - 1]; }
  get left() { return C.moves - this.turn; }
  /** Streets still between you and home. */
  get far() { return this.map.steps[this.at][this.home]; }

  toNight() {
    this.night++; this.turn = 0; this.path = [];
    this.cabs = C.cabs; this.yards = C.yards;
    this.officers = posts(this.map, this.facts, this.level, this.rng);
  }
  /** Tonight's break-ins you may choose. */
  jobs() { return jobsFor(this.map, this.map.nights[this.night - 1], this.home); }

  /** Streets you can move to: walk (past no officer), cab (two streets on, never home), yard (round the same block). */
  options(kind) {
    if (this.status !== "run") return [];
    if (kind === "walk") return walks(this.map, this.at, this.officers);
    if (kind === "cab") return this.cabs ? this.map.cab[this.at].filter((s) => s !== this.home) : [];
    return this.yards ? this.map.yard[this.at] : [];
  }
  can(a) {
    if (a.do === "hide") return this.status === "hide" && !!this.map.streets[a.s];
    if (a.do === "job") return this.status === "job" && this.jobs().includes(a.s);
    return ["walk", "cab", "yard"].includes(a.do) && this.options(a.do).includes(a.s);
  }

  act(a) {
    if (!this.can(a)) return false;
    this.log.push(a);
    if (a.do === "hide") { this.home = a.s; this.status = "job"; return true; }
    if (a.do === "job") {
      this.at = a.s; this.path = [a.s]; this.status = "run";
      this.facts.push({ job: a.s, kinds: [], posts: [], asks: [], fails: [], home: null });
      return true;
    }
    const f = this.now, rec = { night: this.night, turn: ++this.turn, kind: a.do, from: this.at, to: a.s, before: this.officers.slice(), men: [], end: null };
    this.history.push(rec);
    if (a.do === "cab") this.cabs--;
    if (a.do === "yard") this.yards--;
    f.kinds.push(a.do); f.posts.push(this.officers.slice());
    this.at = a.s; this.path.push(a.s);
    if (this.at === this.home) {
      f.home = this.turn; rec.end = "home";
      if (this.night === C.nights) this.status = "won"; else { this.status = "job"; this.toNight(); }
    } else if (this.turn >= C.moves) this.lose(rec, "dawn");
    else {
      this.hunt(rec);
      if (this.status === "run" && !["walk", "cab", "yard"].some((k) => this.options(k).length)) this.lose(rec, "stuck");
    }
    return true;
  }
  lose(rec, why) { this.status = "lost"; this.why = why; rec.end = why; }

  /** The officers' turn: everybody walks, then one after the other they ask or arrest, knowing what the others found. */
  hunt(rec) {
    if (this.turn <= C.head) return;
    const m = this.map, f = this.now, been = new Set(this.path);
    const to = walkTo(m, this.facts, this.officers, this.level, this.rng);
    rec.men = to.map((c, i) => ({ path: route(m, this.officers[i], c, C.walk), asks: [], arrest: null }));
    this.officers = to;
    for (const [i, c] of to.entries()) {
      if (rec.men[i].path.length > C.busy) continue;
      const d = deed(m, this.facts, c, this.level), man = rec.men[i];
      if (d.arrest !== undefined) {
        man.arrest = d.arrest;
        if (d.arrest === this.at) return this.lose(rec, "arrest");
        f.fails.push({ s: d.arrest, t: this.turn });
      } else for (const s of d.ask) {
        const yes = been.has(s);
        f.asks.push({ s, t: this.turn, yes }); man.asks.push({ s, yes });
        if (yes) break;
      }
    }
  }

  /** What the officers believe right now: from the same facts they have. */
  belief() { return think(this.map, this.facts, this.rules.doubt); }
  /** What they believed after move `turn` of a night, for watching back: only the facts they had by then. */
  beliefAt(night, turn) {
    const F = this.facts.slice(0, night), f = F[night - 1];
    F[night - 1] = { ...f, kinds: f.kinds.slice(0, turn), posts: f.posts.slice(0, turn), asks: f.asks.filter((q) => q.t <= turn), fails: f.fails.filter((q) => q.t <= turn), home: f.home !== null && f.home <= turn ? f.home : null };
    return think(this.map, F, this.rules.doubt);
  }

  toJSON() { return { v: C.version, seed: this.seed, level: this.level, log: this.log }; }
  static load(o) {
    if (!o || o.v !== C.version || !C.levels[o.level]) return null;
    const g = new Game(o.seed, o.level);
    for (const a of o.log) if (!g.act(a)) return null;
    return g;
  }

  /** The numbers of the result. */
  summary() {
    const asks = this.facts.flatMap((f) => f.asks);
    return { moves: this.history.length, traces: asks.filter((q) => q.yes).length, asks: asks.length, fails: this.facts.reduce((k, f) => k + f.fails.length, 0), nights: this.facts.filter((f) => f.home !== null).length };
  }
}
