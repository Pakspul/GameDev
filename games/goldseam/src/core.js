// The rules of mending one pot. No drawing, no clock: the tests play it in Node.
//
//   - The foot of the pot stands on the wheel. Everything else is broken off and lies in the tray.
//   - A shard can be set when it touches something that is already standing (the foot counts): gold needs two
//     edges to hold on to.
//   - Set down on somebody else's place it doesn't fit: that's a slip. Slips and hints cost stars, nothing else.
//   - Some shards may lie turned (a quarter turn at a time); some are lost: a lump of gold fills their gap, once
//     everything round the gap is standing and the gap's own shard really isn't in the tray.
import { hash32, rng } from "./rng.js";
import { CONFIG } from "./config.js";
import { Vessel, dist } from "./vessel.js";
import { fracture, FOOT, LIP } from "./fracture.js";

export { FOOT, LIP };
export const GOLD = 1000; // tray items from GOLD on are lumps of gold

export class Game {
  constructor(spec) {
    this.spec = spec;
    this.V = new Vessel(spec.form);
    this.F = fracture(this.V, spec.shards, spec.seed);
    const n = this.count = spec.shards, R = rng(hash32("goldseam.tray", spec.seed));
    this.kind = Array(n).fill("own"); // own | lost | borrowed
    // Lost and borrowed shards: not the biggest ones, not next to each other, and never the only way up.
    const order = [...Array(n).keys()].sort((a, b) => this.F.cells[a].size - this.F.cells[b].size);
    const pool = order.slice(0, Math.max(2, Math.ceil(n * 0.7)));
    const take = (kind, k) => {
      for (let tries = 0; k > 0 && tries < 80; tries++) {
        const i = R.pick(pool);
        if (this.kind[i] !== "own" || (kind === "lost" && this.F.cells[i].nb.some((x) => x.j >= 0 && this.kind[x.j] === "lost"))) continue;
        this.kind[i] = kind;
        if (kind === "lost" && !this.reachable()) { this.kind[i] = "own"; continue; }
        k--;
      }
    };
    take("lost", spec.lost); take("borrowed", spec.borrowed);
    this.turn = this.kind.map((k) => (spec.turned && k !== "lost" ? R.int(4) : 0));
    this.placed = Array(n).fill(false);
    this.tray = [...Array(n).keys()].filter((i) => this.kind[i] !== "lost");
    for (let i = this.tray.length - 1; i > 0; i--) { const j = R.int(i + 1); [this.tray[i], this.tray[j]] = [this.tray[j], this.tray[i]]; }
    for (let i = 0; i < this.kind.filter((k) => k === "lost").length; i++) this.tray.push(GOLD + i);
    this.slips = 0; this.hints = 0;
    this.log = []; // in the order they were set
  }
  /** Can every shard that isn't lost be set without the gold? (Lost ones wait for all their neighbours.) */
  reachable() {
    const on = new Set([FOOT]);
    for (let grew = true; grew;) {
      grew = false;
      for (let i = 0; i < this.count; i++) if (this.kind[i] !== "lost" && !on.has(i) && this.F.cells[i].nb.some((x) => on.has(x.j) && x.len > this.hold)) { on.add(i); grew = true; }
    }
    return this.kind.every((k, i) => k === "lost" || on.has(i));
  }
  /** The shortest edge that holds a shard. */
  get hold() { return 0.09; }
  holds(i) { return this.F.cells[i].nb.some((x) => (x.j === FOOT || this.placed[x.j]) && x.len > this.hold); }
  get left() { return this.placed.filter((p) => !p).length; }
  get done() { return this.placed.every(Boolean); }
  rotate(i) { if (this.spec.turned && i < GOLD && !this.placed[i]) { this.turn[i] = (this.turn[i] + 1) % 4; return true; } return false; }

  /** Let go of tray item `i` with its middle over (u, q). What happened:
   *    set     it's in (gold: `at` is the gap it filled)
   *    slip    it doesn't belong here
   *    turned  the right gap, the wrong way round (a slip too)
   *    loose   the right gap, but nothing there to hold it yet
   *    wait    gold: something round this gap is still missing      kept  gold: this gap's shard is in the tray (a slip)
   *    none    let go over something that's already there: nothing happens */
  drop(i, u, q) {
    const at = this.F.cellAt(u, q);
    if (i >= GOLD) {
      if (at === FOOT || this.placed[at]) return { what: "none" };
      if (this.kind[at] !== "lost") { this.slips++; return { what: "kept", at }; }
      if (this.F.cells[at].nb.some((x) => x.j >= 0 && !this.placed[x.j])) return { what: "wait", at };
      return this.set(i, at);
    }
    const c = this.F.cells[i], near = dist(this.V.point(u, q), c.home.p) < c.size * CONFIG.near;
    if (at !== i && !near) {
      if (at === FOOT || this.placed[at]) return { what: "none" };
      this.slips++;
      return { what: "slip", at };
    }
    if (this.turn[i]) { this.slips++; return { what: "turned", at: i }; }
    if (!this.holds(i)) return { what: "loose", at: i };
    return this.set(i, i);
  }
  set(item, at) {
    this.placed[at] = true;
    this.tray.splice(this.tray.indexOf(item), 1);
    this.log.push(at);
    return { what: "set", at, seams: this.seams(at) };
  }
  /** The cracks that close when `at` is in: indexes into F.edges. */
  seams(at) {
    const out = [];
    this.F.edges.forEach((e, k) => { if ((e.a === at && (e.b === FOOT || this.placed[e.b])) || (e.b === at && this.placed[e.a])) out.push(k); });
    return out;
  }
  /** A shard to set next and where: { item, at }: the one with the longest edges to hold on to. */
  next() {
    let best = null, bl = 0;
    for (const i of this.tray) {
      if (i >= GOLD) continue;
      if (!this.holds(i)) continue;
      const l = this.F.cells[i].nb.reduce((s, x) => s + (x.j === FOOT || this.placed[x.j] ? x.len : 0), 0) / this.F.cells[i].size;
      if (l > bl) { bl = l; best = { item: i, at: i }; }
    }
    if (best) return best;
    const g = this.tray.find((i) => i >= GOLD);
    const at = this.kind.findIndex((k, i) => k === "lost" && !this.placed[i]);
    return g !== undefined && at >= 0 ? { item: g, at } : null;
  }
  stars() {
    const n = this.count, s = CONFIG.stars;
    if (this.slips <= Math.floor(n * s.three) && !this.hints) return 3;
    return this.slips <= Math.max(1, Math.floor(n * s.two)) && this.hints <= s.twoHints ? 2 : 1;
  }
  toJSON() { return { k: this.spec.key, l: this.log, t: this.turn, s: this.slips, h: this.hints }; }
  load(o) {
    if (!o || o.k !== this.spec.key) throw new Error("another pot");
    for (const at of o.l) {
      if (!(at >= 0 && at < this.count) || this.placed[at]) throw new Error("bad save");
      const item = this.kind[at] === "lost" ? this.tray.find((i) => i >= GOLD) : at;
      this.set(item, at);
    }
    if (Array.isArray(o.t) && o.t.length === this.count) this.turn = o.t.map((x) => x & 3);
    this.slips = o.s | 0; this.hints = o.h | 0;
    return this;
  }
}
