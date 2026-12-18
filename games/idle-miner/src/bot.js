// Idle Miner's autoplayer: plays the rules in Node (tests/idle-miner/) so a change to a number can't quietly
// break the pace. It digs by hand like a player would (down the ramp, dig a bagful, up the ramp to the plant) until
// the machines take over, and buys what fixes the slowest step, or else the cheapest useful thing.
import { CONFIG } from "./config.js";
import { walkPath, muckAt, dist } from "./site.js";

const S = CONFIG.site;

export class Bot {
  constructor(sim, { digs = true } = {}) {
    this.sim = sim; this.digs = digs; this.log = []; this.wait = 0;
    this.route = null; this.goal = ""; this.k = 0; this.again = 0;
  }

  /** Where the player wants to be: [x, z, inPit], or null to stand still (and dig). */
  goalNow() {
    const sim = this.sim, s = sim.s, pl = s.player, sh = sim.shape;
    const full = pl.bag.n >= sim.playerBag();
    const pit = sim.inPit();
    if (full || (pl.bag.n > 0 && !this.digs)) {
      if (s.trucks.length && pit) return ["muck", ...muckAt(), true];
      return ["plant", ...S.tipByHand, false];
    }
    if (!this.digs) return null;
    if (sim.canDig()) return null;
    return ["floor", sh.fx * 0.45, sh.fz * 0.55, true];
  }

  /** Play dt seconds: steer, then (every few seconds) shop. */
  step(dt) {
    const sim = this.sim, pl = sim.s.player;
    // Once excavators dig, your shovel hardly matters: leave the site to work.
    if (this.digs && sim.s.exc.length > 0 && sim.s.trucks.length > 0) this.digs = false;
    const g = this.goalNow();
    this.again -= dt;
    if (!g) { this.route = null; sim.steer(0, 0, dt); }
    else {
      if (!this.route || this.goal !== g[0] || this.again <= 0) {
        this.route = walkPath(sim.shape, [pl.x, pl.z], [g[1], g[2]], sim.inPit(), g[3]).pts;
        this.goal = g[0]; this.k = 1; this.again = 3;
      }
      let t = this.route[Math.min(this.k, this.route.length - 1)];
      while (this.k < this.route.length - 1 && dist([pl.x, pl.z], t) < 0.3) t = this.route[++this.k];
      const dx = t[0] - pl.x, dz = t[1] - pl.z, d = Math.hypot(dx, dz);
      if (d < 0.05) sim.steer(0, 0, dt);
      else sim.steer(dx / d, dz / d, Math.min(dt, d / sim.playerSpeed() + 1e-3));
    }
    sim.tick(dt);
    this.wait -= dt;
    if (this.wait <= 0) { this.wait = 3; this.shop(); }
  }

  shop() {
    const sim = this.sim;
    for (let n = 0; n < 20; n++) {
      const slow = sim.rates().slow;
      const offers = sim.offers().filter((o) => o.price !== null && !o.locked);
      if (!offers.length) return;
      // What fixes the slowest step counts as three times cheaper,
      // and so does the first truck or excavator: a player wants to see the new machine.
      const score = (o) => o.price / (o.group === slow ? 3 : 1) / ((o.id === "truck" || o.id === "excavator") && o.level === 0 ? 4 : 1);
      offers.sort((a, b) => score(a) - score(b));
      const o = offers[0];
      if (!o.can || !sim.buy(o.id)) return;
      this.log.push({ t: sim.s.time, id: o.id, price: o.price });
    }
  }

  /** When the bot first bought `id` (the n-th time, from 1), in seconds, or null. */
  first(id, n = 1) { const e = this.log.filter((x) => x.id === id)[n - 1]; return e ? e.t : null; }

  /** The longest wait between two purchases from `from` to `to` seconds. */
  longestGap(from, to) {
    let last = from, gap = 0;
    for (const e of this.log) { if (e.t < from) continue; if (e.t > to) break; gap = Math.max(gap, e.t - last); last = e.t; }
    return Math.max(gap, to - last);
  }
}
