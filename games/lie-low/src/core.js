// Lie Low's rules: one escape. No browser. The whole game is its seed, level and list of moves, so it is
// saved as that and played again on loading.
//
// A slot (a quarter of a day) goes like this: you may do quick things first (cash machine, spare card),
// then one thing that takes the slot (cycle, train, friend, lie low). The hunters drive in that same slot,
// on what they knew at its start. If a team ends in your town you're cornered and choose a way out.
import { CONFIG, dayOf, partOf, NIGHT, LAST, ANNOUNCE } from "./config.js";
import { rng, hash32 } from "./rng.js";
import { makeMap, railPath } from "./map.js";
import { believe, plan } from "./hunters.js";

const C = CONFIG;
/** What the hunters get to see of a trace: never whether it was a trick. */
const clueOf = (tr) => ({ kind: tr.kind, town: tr.town, t: tr.t, ...(tr.stops ? { stops: tr.stops } : {}) });

export class Game {
  constructor(seed, level = "normal") {
    this.seed = seed >>> 0; this.level = level; this.rules = C.levels[level];
    this.map = makeMap(this.seed);
    this.rng = rng(hash32("lie-low play", this.seed));
    const pickHarbour = rng(hash32("lie-low boat", this.seed));
    this.boat = pickHarbour.pick(this.map.harbours);
    this.slot = 0; this.town = this.map.start; this.energy = C.energy.start; this.cash = C.cash.start;
    this.status = "play";          // play | cornered | escaped | caught | missed
    this.traces = [];              // { kind, town, t, known (slot the hunters use it from), fake?, stops?, at (slot it happened) }
    this.visited = {};             // friends used
    this.friendIntel = false;      // a friend told you where every car is (until the next slot)
    this.lie = 0;                  // slots in a row in this town
    this.bluffed = false; this.lastCash = -1; this.fakeSlot = -1;
    this.teams = []; this.lastSeen = {};
    this.log = [];                 // moves, for saving
    this.history = [];             // one record per slot, for the replay
    this.notes = [];               // what happened since the last move, for the screen
    this.cornered = null;
    this.joinTeams(); this.look();
  }

  // ---- What you know ----------------------------------------------------------------------------------------
  get announced() { return this.slot >= ANNOUNCE; }
  get boatOpen() { return dayOf(this.slot) === C.days && C.boatSlots.includes(partOf(this.slot)); }
  get night() { return partOf(this.slot) === NIGHT; }
  /** Teams you can see now: close by, or anywhere right after a friend told you. */
  sees() { return this.teams.map((t, i) => ({ ...t, i })).filter((t) => this.friendIntel || this.map.steps[this.town][t.at] <= C.sight); }
  look() { for (const t of this.sees()) this.lastSeen[t.i] = { at: t.at, slot: this.slot }; }
  bikeCost() { return this.night ? C.energy.bikeNight : C.energy.bike; }
  lieGain() { return this.night ? C.energy.lieNight : C.energy.lie; }
  lieRisk() { return C.lieTip[Math.min(this.lie, C.lieTip.length - 1)]; }
  /** The chance that somebody in this town recognises you in this slot. */
  posterRisk(town) { return this.night || dayOf(this.slot) < C.poster.from ? 0 : this.map.towns[town].station ? C.poster.chance : C.poster.village; }
  friendRisk() { return C.friendWatched.base + C.friendWatched.perDay * (dayOf(this.slot) - 1); }

  /** Why a move isn't possible (a key for the texts), or null when it is. */
  why(a) {
    if (this.status !== "play") return "over";
    const me = this.map.towns[this.town], m = this.map;
    switch (a.do) {
      case "bike": return !m.next[this.town].includes(a.to) ? "far" : this.energy < this.bikeCost() ? "tired" : null;
      case "train": {
        if (!me.station || !m.towns[a.to] || !m.towns[a.to].station || a.to === this.town) return "noTrain";
        if (this.night) return "nightTrain";
        const p = railPath(m, this.town, a.to), off = a.off ?? a.to;
        if (!p || p.length - 1 > C.maxTicket || p.indexOf(off) < 1) return "noTrain";
        return this.cash < (p.length - 1) * C.cash.hop ? "poor" : this.energy < C.energy.train ? "tired" : null;
      }
      case "lie": return null;
      case "friend": return !me.friend ? "noFriend" : this.visited[this.town] ? "friendDone" : null;
      case "cash": return !me.machine ? "noMachine" : this.lastCash === dayOf(this.slot) ? "cashDone" : null;
      case "fake": return a.to === this.town || !m.towns[a.to] || !m.towns[a.to].machine || m.steps[this.town][a.to] > C.fakeRange ? "noFake"
        : this.fakeSlot === this.slot ? "fakeDone" : this.cash < C.cash.fake ? "poor" : null;
      default: return "over";
    }
  }

  // ---- Playing ------------------------------------------------------------------------------------------------
  trace(kind, town, t, extra = {}) {
    const tr = { kind, town, t, at: this.slot, known: this.slot + C.delay, ...extra };
    this.traces.push(tr);
    return tr;
  }

  act(a) {
    if (this.why(a)) return false;
    this.log.push(a);
    this.notes = [];
    if (a.do === "cash") {
      this.cash += C.cash.machine; this.lastCash = dayOf(this.slot);
      this.trace("card", this.town, this.slot - 1);
      this.extra = [...(this.extra || []), { do: "cash", town: this.town }];
      return true;
    }
    if (a.do === "fake") {
      this.cash -= C.cash.fake; this.fakeSlot = this.slot;
      this.trace("card", a.to, this.slot, { fake: true });
      this.extra = [...(this.extra || []), { do: "fake", town: a.to }];
      return true;
    }
    const from = this.town;
    this.move = { ...a, from };
    this.friendIntel = false;
    if (a.do === "bike") { this.energy -= this.bikeCost(); this.town = a.to; }
    if (a.do === "train") {
      const p = railPath(this.map, from, a.to), off = a.off ?? a.to;
      this.cash -= (p.length - 1) * C.cash.hop; this.energy -= C.energy.train;
      this.town = off; this.move.off = off; this.move.path = p.slice(0, p.indexOf(off) + 1);
      this.trace("camera", from, this.slot - 1, { stops: p.slice(1) });
    }
    if (a.do === "lie") {
      this.energy = Math.min(C.energy.max, this.energy + this.lieGain());
      const seen = this.rng.float() < this.lieRisk();
      if (seen) { this.trace("tip", this.town, this.slot); this.notes.push({ k: "tipped", town: this.town }); }
    }
    if (a.do === "friend") {
      this.visited[this.town] = true; this.energy = C.energy.max; this.cash += C.cash.friend;
      const watched = this.rng.float() < this.friendRisk();
      if (watched) this.trace("friend", this.town, this.slot);
      this.notes.push({ k: watched ? "friendWatched" : "friendFine", town: this.town });
      this.willTell = true;
    }
    if (a.do !== "friend" && this.rng.float() < this.posterRisk(this.town) && !this.notes.some((n) => n.k === "tipped")) { this.trace("tip", this.town, this.slot); this.notes.push({ k: "tipped", town: this.town }); }
    this.lie = this.town === from ? this.lie + 1 : 0;
    this.hunt(from);
    return true;
  }

  joinTeams() {
    const day = dayOf(this.slot);
    this.rules.teams.forEach((d, i) => { if (d <= day && !this.teams[i]) this.teams[i] = { at: this.map.hq, busy: 0 }; });
  }

  /** What the hunters know at the start of a slot, as clues. */
  clues(slot = this.slot) { return this.traces.filter((t) => t.known <= slot).map(clueOf); }

  /** The hunters' half of the slot. */
  hunt(from) {
    const s = this.slot, m = this.map;
    const { b, seen } = believe(m, this.clues(), s);
    const rec = {
      slot: s, from, to: this.town, move: this.move, extra: this.extra || [], belief: b, notes: this.notes,
      teams: this.teams.map((t) => ({ from: t.at, path: [t.at], target: t.at })),
      news: this.traces.filter((t) => t.known === s), energy: this.energy, cash: this.cash,
    };
    this.extra = null;
    this.history.push(rec);
    for (const c of seen) { // a trick they saw through: tell it once
      const tr = this.traces.find((t) => t.kind === "card" && t.t === c.t && t.town === c.town);
      if (tr && tr.fake && !tr.seen) { tr.seen = true; this.notes.push({ k: "seenThrough", town: tr.town }); }
    }
    if (s >= C.headStart) {
      const fresh = this.traces.some((t) => t.known === s && !t.hidden);
      const orders = plan(m, b, this.teams, C.reach, fresh);
      orders.forEach((o, i) => {
        const t = this.teams[i], to = o.path[o.path.length - 1], wasBusy = t.busy > 0;
        t.at = to;
        t.busy = wasBusy ? t.busy - 1 : o.lead && to === o.target ? C.search : 0; // got there on a lead: they search it
        t.order = o.lead && to !== o.target ? o.target : null;
        rec.teams[i] = { from: o.path[0], path: o.path, target: o.target, cold: o.cold };
        if (to !== this.town && !wasBusy) {
          this.traces.push({ kind: "empty", town: to, t: s, at: s, known: s + 1, hidden: true });
          const trick = this.traces.find((x) => x.fake && !x.seen && x.known <= s && x.known > s - 3 && (x.town === o.target));
          if (trick) { rec.notes.push({ k: "fooled", town: trick.town, team: i, first: !trick.worked }); trick.worked = true; }
          else if (to === from && this.town !== from) rec.notes.push({ k: "missed", town: to, team: i });
          else if (this.history.length > 1 && to === this.history[this.history.length - 2].from) rec.notes.push({ k: "missedBy", town: to, team: i });
        }
      });
      const i = this.teams.findIndex((t) => t.at === this.town);
      if (i >= 0) {
        this.cornered = { team: i, sure: b[this.town], slot: s };
        this.status = "cornered";
        rec.notes.push({ k: "cornered", town: this.town, team: i });
        this.look();
        return;
      }
    }
    this.endSlot();
  }

  // ---- Cornered: three ways out -----------------------------------------------------------------------------
  /** Which ways out there are, and what they cost: { bluff, hide, back } each { ok, … }. */
  exits() {
    const H = C.hide, sure = this.cornered ? this.cornered.sure : 0, m = this.map;
    const free = m.next[this.town].filter((n) => !this.teams.some((t) => t.at === n));
    const room = (n) => Math.min(...this.teams.map((t) => m.steps[n][t.at])) * 100 + m.next[n].length * 10 - n / 100;
    const to = free.sort((a, b) => room(b) - room(a))[0];
    return {
      hide: { ok: true, chance: Math.round(Math.max(H.min, Math.min(H.max, H.best - H.slope * sure)) * 20) / 20 },
      back: { ok: this.energy >= C.energy.backdoor && to !== undefined, to, why: to === undefined ? "noWay" : "tired" },
      bluff: { ok: !this.bluffed && this.cash >= C.cash.bluff, why: this.bluffed ? "bluffDone" : "poor" },
    };
  }

  escape(how) {
    if (this.status !== "cornered") return false;
    const x = this.exits(), s = this.slot, here = this.town, rec = this.history[this.history.length - 1];
    if (!x[how] || !x[how].ok) return false;
    this.log.push({ exit: how });
    this.notes = [];
    const at = this.teams.filter((t) => t.at === here);
    const calm = () => this.traces.push({ kind: "empty", town: here, t: s, at: s, known: s + 1, hidden: true });
    rec.exit = { how, ok: true };
    if (how === "hide") {
      if (this.rng.float() >= x.hide.chance) { rec.exit.ok = false; this.status = "caught"; rec.caught = true; return true; }
      calm();
    }
    if (how === "bluff") {
      this.bluffed = true; this.cash -= C.cash.bluff; calm();
      const m = this.map, away = m.next[here].slice().sort((a, b) => this.teams.filter((t) => t.at === a).length - this.teams.filter((t) => t.at === b).length || a - b)[0];
      this.traces.push({ kind: "tip", town: away, t: s, at: s, known: s + 1, bluff: true });
      rec.exit.to = away;
    }
    if (how === "back") {
      this.energy -= C.energy.backdoor;
      this.traces.push({ kind: "fled", town: here, t: s, at: s, known: s + 1 });
      this.town = x.back.to; this.lie = 0; rec.exit.to = x.back.to; rec.end = this.town;
      for (const t of at) { t.busy = C.search; t.order = null; } // they turn the house over first
    }
    this.notes.push({ k: "out." + how, town: here, to: rec.exit.to });
    this.status = "play"; this.cornered = null;
    this.endSlot();
    return true;
  }

  // ---- The end of a slot --------------------------------------------------------------------------------------
  endSlot() {
    if (this.boatOpen && this.town === this.boat) { this.status = "escaped"; return; }
    if (this.slot >= LAST) { this.status = "missed"; return; }
    this.slot++;
    if (this.willTell) { this.friendIntel = true; this.willTell = false; }
    if (partOf(this.slot) === 0) {
      if (this.cash >= C.cash.food) this.cash -= C.cash.food;
      else { this.energy = Math.max(0, this.energy - C.energy.hungry); this.notes.push({ k: "hungry" }); }
      const had = this.teams.length;
      this.joinTeams();
      if (this.teams.length > had) this.notes.push({ k: "newTeam", n: this.teams.length });
      if (this.slot === ANNOUNCE) this.notes.push({ k: "boat", town: this.boat });
    }
    for (const t of this.traces) if (t.known === this.slot && !t.hidden) this.notes.push({ k: "known", kind: t.kind, town: t.town, fake: !!t.fake });
    this.look();
  }

  // ---- Saving ---------------------------------------------------------------------------------------------------
  toJSON() { return { v: C.version, seed: this.seed, level: this.level, log: this.log }; }
  static load(o) {
    if (!o || o.v !== C.version || !C.levels[o.level]) return null;
    const g = new Game(o.seed, o.level);
    for (const a of o.log) if (!(a.exit ? g.escape(a.exit) : g.act(a))) return null;
    return g;
  }

  /** The numbers under the replay. */
  summary() {
    const n = (k) => this.history.reduce((s, r) => s + r.notes.filter((x) => x.k === k).length, 0);
    return {
      slots: this.history.length,
      cornered: n("cornered"), missed: n("missed"),
      tricks: this.traces.filter((t) => t.fake).length, worked: this.traces.filter((t) => t.fake && t.worked).length,
      towns: new Set(this.history.flatMap((r) => [r.from, r.to])).size,
    };
  }
}
