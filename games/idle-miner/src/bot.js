// Idle Miner's autoplayer: plays the rules in Node (tests/idle-miner/) so a change to a number can't quietly
// break the pace. It plays like a manager would: it starts a dig site where the hint says, puts every free worker
// and excavator on a site with room (or starts a new site near a plant when they're all full), moves a plant
// that's in a hole's way, and buys what fixes the slowest step, or else the cheapest useful thing. A site stuck
// at the fence (or the office, or a plant with nowhere to go) is parked: mothballed, and opened again once the
// way is clear. Land is bought on the side where most sites are stuck at the fence (while there's land left there);
// next to a fence that can't move any more, a new site needs room to go deep.
import { CONFIG } from "./config.js";
import { room, rectDist, limit } from "./site.js";

const S = CONFIG.site;
const FENCE_ROOM = 60;      // metres a new site wants from a fence that can't move: about 300 m deep in rock

export class Bot {
  constructor(sim) {
    this.sim = sim; this.log = []; this.wait = 0; this.manageT = 0;
    this.moves = 0; this.sites = 0;
    this.parked = new Set();     // sites the bot mothballed because they were stuck
    // A site removed (swallowed by another pit): the later ones move up one.
    sim.onRemove.push((k) => { this.parked = new Set([...this.parked].filter((i) => i !== k).map((i) => (i > k ? i - 1 : i))); });
  }

  /** Which side of the fence site i is stuck at: "n", "e", "s" or "w". */
  side(i) { const h = this.sim.shapes[i]; return this.sideAt(h.x, h.z); }
  /** The side of the fence nearest (x, z). */
  sideAt(x, z) {
    const f = this.sim.fence, d = { w: x - f.x0, e: f.x1 - x, n: z - f.z0, s: f.z1 - z };
    return Object.keys(d).reduce((a, b) => (d[b] < d[a] ? b : a));
  }
  /** Whether there's land left to buy on a side. */
  canGrow(side) { return this.sim.s.land[side] < CONFIG.land.max[side]; }

  /** The side to buy land on: where most sites are stuck at the fence (null if none is). */
  landSide() {
    const sim = this.sim, n = { n: 0, e: 0, s: 0, w: 0 };
    sim.s.sites.forEach((site, i) => { const b = sim.blocker(i); if (b && b.by === "fence" && (!site.off || this.parked.has(i)) && this.canGrow(this.side(i))) n[this.side(i)]++; });
    const best = Object.keys(n).reduce((a, b) => (n[b] > n[a] ? b : a));
    return n[best] ? best : null;
  }

  park(i) { if (this.sim.mothball(i)) this.parked.add(i); }

  step(dt) {
    const sim = this.sim;
    sim.tick(dt);
    this.manageT -= dt;
    if (this.manageT <= 0) { this.manageT = 2; this.manage(); }
    this.wait -= dt;
    if (this.wait <= 0) { this.wait = 3; this.shop(); }
  }

  /** Where the crew goes, and where the plants stand. */
  manage() {
    const sim = this.sim, s = sim.s;
    if (!s.sites.length) { if (sim.newSite(...S.start) >= 0) this.sites++; }
    // A plant in a hole's way: move it somewhere with room; with nowhere to go, the site is mothballed.
    s.sites.forEach((site, i) => {
      const b = sim.blocker(i);
      if (!b || b.by !== "washer" || !sim.crew(i).workers && !sim.crew(i).excavators) return;
      const at = sim.washerSpot(b.i);
      if (at && sim.moveWasher(b.i, at[0], at[1])) this.moves++;
      else if (!at && !site.off && sim.next(i).mode !== "widen") this.park(i);
    });
    // Parked sites whose way is clear again (land bought, a plant or the office moved) open again.
    for (const i of [...this.parked]) {
      if (!s.sites[i].off) { this.parked.delete(i); continue; }
      if (!sim.blocker(i) && sim.free("worker") > 0 && sim.assign("worker", i)) this.parked.delete(i);
    }
    // No room for a bigger plant: move it where there is, once the upgrade is nearly affordable.
    const up = sim.offers().find((o) => o.id === "plantRate");
    if (up && up.locked === "noRoom" && s.cash >= up.price * 0.6) {
      s.washers.forEach((w, i) => {
        if (!sim.washerProblem(i, w.x, w.z, s.plant.rate + 1)) return;
        const at = sim.washerSpot(i, s.plant.rate + 1);
        if (at && sim.moveWasher(i, at[0], at[1])) this.moves++;
      });
    }
    // Sites stuck at the office or the fence are mothballed: their crew goes elsewhere.
    s.sites.forEach((site, i) => {
      if (site.off || !sim.manned(i)) return;
      const b = sim.blocker(i);
      if (b && b.by !== "washer") this.park(i);
    });
    for (const kind of ["wheel", "big", "exc", "worker"]) {
      for (let n = 0; n < 30 && sim.free(kind) > 0; n++) {
        let i = sim.bestSite(kind);
        if (i < 0 && kind === "worker") { i = this.newSite(); }
        if (i < 0 || !sim.assign(kind, i)) break;
      }
    }
  }

  /** A new site: close to a plant (short hauls), but with room to grow before it reaches one. First within
   *  `NEAR` metres of a plant (the land is big), then anywhere on the land, more coarsely. */
  newSite() {
    const sim = this.sim, b = sim.fence, NEAR = 90;
    const near = sim.s.washers.map((_, i) => sim.rect(i)).map((r) => [Math.max(b.x0 + 4, r.x0 - NEAR), Math.min(b.x1 - 4, r.x1 + NEAR), Math.max(b.z0 + 4, r.z0 - NEAR), Math.min(b.z1 - 4, r.z1 + NEAR)]);
    const best = this.siteIn(near, 2) || this.siteIn([[b.x0 + 4, b.x1 - 4, b.z0 + 4, b.z1 - 4]], 6);
    if (!best) return -1;
    const i = sim.newSite(best[0], best[1]);
    if (i >= 0) this.sites++;
    return i;
  }

  /** The best spot for a new site in boxes [x0, x1, z0, z1], every `step` metres, or null. A spot whose site would
   *  be stuck at once (deep in an old pit, its cone wide from the start) is no good. */
  siteIn(boxes, step) {
    const sim = this.sim, b = sim.fence, seen = new Set(), spots = [];
    for (const [bx0, bx1, bz0, bz1] of boxes) for (let x = Math.ceil(bx0 / step) * step; x <= bx1; x += step) for (let z = Math.ceil(bz0 / step) * step; z <= bz1; z += step) {
      const k = x * 8192 + z;
      if (seen.has(k)) continue;
      seen.add(k);
      if (sim.siteProblem(x, z)) continue;
      let plant = Infinity;
      sim.s.washers.forEach((w, i) => { plant = Math.min(plant, rectDist(sim.rect(i), x, z)); });
      let holes = Infinity;
      for (const h of sim.shapes) holes = Math.min(holes, Math.hypot(x - h.x, z - h.z) - h.reach);
      // Room to dig: 9 m, or by a fence that can't move any more (all the land on that side bought), room to go deep.
      const L = limit(x, z, [], 0, 0, b, [], sim.s.office, sim.officeFloor());
      if (plant < 9 || holes < 5 || L.r < (L.by === "fence" && !this.canGrow(this.sideAt(x, z)) ? FENCE_ROOM : 9)) continue;
      spots.push([plant + Math.max(0, holes - 9) * 0.5, x, z]);
    }
    spots.sort((p, q) => p[0] - q[0]);
    for (const [, x, z] of spots.slice(0, 40)) if (!sim.startBlocker(x, z)) return [x, z];
    return null;
  }

  shop() {
    const sim = this.sim;
    for (let n = 0; n < 20; n++) {
      const r = sim.rates(), slow = r.slow;
      // Workers only help while there's somewhere to put them.
      const roomFor = sim.s.sites.some((site, i) => !site.off && room(sim.shapes[i]).workers > sim.crew(i).workers) || sim.active() < sim.maxSites();
      // Machines too: an excavator, mining shovel or bucket wheel only where one more fits.
      const fits = (kind, m) => sim.free(kind) === 0 && sim.s.sites.some((site, i) => !site.off && sim.fits(kind, i, m) > 0);
      // Past the first dozen, haulers only when hauling is close to holding the others up.
      const haulOk = sim.s.haulers.length < CONFIG.hauler.soft || r.haul < r.dig * 1.5 || slow === "haul";
      // Land on the side where sites are stuck at the fence.
      const side = this.landSide();
      const useful = (o) => o.group === "land" ? o.side === side : o.id === "hauler" ? haulOk : o.id === "worker" ? roomFor : o.id === "excavator" ? o.level === 0 || fits("exc") : o.mi != null ? fits("big", o.mi) : o.id === "wheel" ? fits("wheel") : true;
      const offers = sim.offers().filter((o) => o.price !== null && !o.locked && useful(o));
      if (!offers.length) return;
      // What fixes the slowest step counts as three times cheaper,
      // and so does the first excavator or truck: a player wants to see the new machine.
      const first = (o) => (o.id === "excavator" && o.level === 0) || (o.id === "fleet" && o.level === 0);
      const score = (o) => o.price / (o.group === slow || o.group === "land" ? 3 : 1) / (first(o) ? 4 : 1);
      offers.sort((a, b) => score(a) - score(b));
      const o = offers[0];
      if (!o.can || !sim.buy(o.id)) return;
      this.log.push({ t: sim.s.time, id: o.id, price: o.price });
      this.manage();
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
