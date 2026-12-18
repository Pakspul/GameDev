// Idle Miner's autoplayer: plays the rules in Node (tests/idle-miner/) so a change to a number can't quietly
// break the pace. It digs by hand like a player would (walk to the ladder, climb down, dig, climb up, tip
// into the bin) until it owns a lift, then mostly lets the site work, and buys the cheapest useful thing.
import { CONFIG } from "./config.js";
import { plotOrigin } from "./sim.js";

const P = CONFIG.plot;
const PRIORITY = ["worker", "lift", "tools", "liftLevel", "excavator", "dynamite", "excLevel", "dynLevel", "pBag", "pTool", "pBoots", "plot"];

export class Bot {
  constructor(sim, { digs = true } = {}) { this.sim = sim; this.digs = digs; this.log = []; this.wait = 0; }

  /** Where the player wants to go next (world x, z), or null to stand still (and dig). */
  target() {
    const s = this.sim.s, pl = s.player, k = this.sim.plotAt(pl.z), p = s.plots[k], o = plotOrigin(k);
    const W = (spot) => [o[0] + spot[0], o[1] + spot[1]];
    const full = pl.bag.n >= this.sim.playerBag();
    if (pl.where === "pit") {
      if (!full) return null;
      return W(p.lift ? P.liftFoot : P.ladderFoot);
    }
    if (pl.bag.n > 0) return this.around(W(P.binFront));
    if (!this.digs) return null;
    return this.around(W(p.lift ? P.liftTop : P.ladderTop));
  }

  /** On the surface, a straight line to the north rim would cross the pit: go round its west side. */
  around(t) {
    const pl = this.sim.s.player, k = this.sim.plotAt(pl.z), o = plotOrigin(k), op = P.opening;
    const lz = pl.z - o[1], lx = pl.x - o[0];
    if (lz > op.z0 - 0.2 && lx > op.x0 - 1.2) return [o[0] + op.x0 - 1.4, o[1] + op.z0 - 0.8];
    return t;
  }

  /** Play dt seconds: steer, then (every few seconds) shop. */
  step(dt) {
    const sim = this.sim, pl = sim.s.player;
    const t = this.target();
    if (t && !pl.leg) {
      const dx = t[0] - pl.x, dz = t[1] - pl.z, d = Math.hypot(dx, dz);
      // Re-arm the spots by stepping off them if we're standing on one we've used.
      if (d < 0.05) sim.steer(0, 1, dt);
      else sim.steer(dx / d, dz / d, Math.min(dt, d / sim.playerSpeed() + 1e-3));
    } else sim.steer(0, 0, dt);
    sim.tick(dt);
    this.wait -= dt;
    if (this.wait <= 0) { this.wait = 3; this.shop(); }
  }

  shop() {
    const sim = this.sim;
    for (let bought = true, n = 0; bought && n < 20; n++) {
      bought = false;
      const offers = [];
      sim.s.plots.forEach((p, k) => { if (p.owned) offers.push(...sim.offers(k).map((o) => ({ ...o, k }))); });
      offers.sort((a, b) => a.price - b.price || PRIORITY.indexOf(a.id) - PRIORITY.indexOf(b.id));
      // A plot is a big step: save up for it once it's within reach of an hour's income.
      const plot = offers.find((o) => o.id === "plot" && o.price !== null);
      const income = sim.s.plots.reduce((a, p, k) => a + sim.rate(k).cash, 0);
      for (const o of offers) {
        if (!o.can) continue;
        if (plot && o.id !== "plot" && o.price > plot.price - sim.s.cash && plot.price < income * 3600 && o.id.startsWith("p")) continue;
        if (sim.buy(o.k, o.id)) { this.log.push({ t: sim.s.time, id: o.id, k: o.k, price: o.price }); bought = true; break; }
      }
    }
  }

  /** When the bot first bought `id` (on plot k, if given), in seconds, or null. */
  first(id, k) { const e = this.log.find((x) => x.id === id && (k === undefined || x.k === k)); return e ? e.t : null; }
}
