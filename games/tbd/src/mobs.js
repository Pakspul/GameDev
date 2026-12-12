// TBD's crawlers: the one kind of mob in the first 20 minutes. Pure logic, no browser.
//
// Crawlers live in nests (kind "camp" in the world). Only nests near the hero are simulated; the rest keep their
// wandering pattern from world.js (crawlers()). Near a nest, crawlers wander as they always do. When the hero comes
// within CRAWLER.aggro of the nest they chase, on a leash: they never go further than CRAWLER.leash from the nest, so
// you can always back off. They bite when close. The hero's zapper (game.js) hits them; a dead crawler drops a core
// and comes back after CRAWLER.respawn seconds. No pathfinding: the ground is open and the leash keeps them home.
import { CRAWLER } from "./config.js";
import { crawlers as wander } from "./world.js";

const ACTIVE = 1500;  // nests within this distance of the hero are simulated
const FORGET = 2600;  // and forgotten again past this one

export class Mobs {
  constructor() { this.nests = new Map(); }

  /**
   * One step. hero: { x, y, down } (down: shut down, ignored). Returns events: { type: "bite", dmg, x, y }.
   */
  update(dt, world, hero, time) {
    const events = [];
    for (const n of world.thingsNear(hero.x, hero.y, ACTIVE)) if (n.kind === "camp" && !this.nests.has(n.id)) this.nests.set(n.id, this.spawn(n, time));
    for (const [id, s] of this.nests) {
      const n = s.nest, hd = Math.hypot(hero.x - n.x, hero.y - n.y);
      if (hd > FORGET) { this.nests.delete(id); continue; }
      const idle = wander(n, time, 1e9, 1e9);
      const angry = !hero.down && hd < CRAWLER.aggro;
      for (const c of s.list) {
        if (c.dead) {
          if (time >= c.back) Object.assign(c, { dead: false, hp: c.max, x: n.x, y: n.y });
          continue;
        }
        c.cd = Math.max(0, c.cd - dt);
        const tx = angry ? hero.x : idle[c.i].x, ty = angry ? hero.y : idle[c.i].y;
        const dx = tx - c.x, dy = ty - c.y, d = Math.hypot(dx, dy) || 1;
        const sp = angry ? CRAWLER.speed : Math.min(CRAWLER.speed, d * 3);
        const step = Math.min(d - (angry ? CRAWLER.reach * 0.6 : 0), sp * dt);
        if (step > 0) { c.x += (dx / d) * step; c.y += (dy / d) * step; c.face = Math.atan2(dy, dx); }
        // The leash.
        const lx = c.x - n.x, ly = c.y - n.y, ld = Math.hypot(lx, ly);
        if (ld > CRAWLER.leash) { c.x = n.x + (lx / ld) * CRAWLER.leash; c.y = n.y + (ly / ld) * CRAWLER.leash; }
        if (angry) {
          if (Math.hypot(hero.x - c.x, hero.y - c.y) < CRAWLER.reach + 11 && c.cd <= 0) {
            c.cd = CRAWLER.biteCooldown;
            c.bit = time;
            events.push({ type: "bite", dmg: CRAWLER.bite(n.lvl), x: c.x, y: c.y });
          }
        } else c.hp = Math.min(c.max, c.hp + c.max * 0.1 * dt); // back home, they heal
      }
    }
    return events;
  }

  spawn(n, time) {
    const max = CRAWLER.hp(n.lvl);
    return { nest: n, list: wander(n, time, 1e9, 1e9).map((p) => ({ i: p.i, x: p.x, y: p.y, face: p.face, hp: max, max, cd: 0, dead: false, back: 0, bit: -9, hit: -9 })) };
  }

  /** The nearest living crawler within r of (x, y), or null. */
  nearest(x, y, r) {
    let best = null, bd = r;
    for (const s of this.nests.values()) for (const c of s.list) {
      if (c.dead) continue;
      const d = Math.hypot(c.x - x, c.y - y);
      if (d < bd) { bd = d; best = c; }
    }
    return best;
  }

  /** Damage a crawler. Returns true when it dies (it comes back after CRAWLER.respawn seconds). */
  hit(c, dmg, time) {
    c.hp -= dmg; c.hit = time;
    if (c.hp > 0) return false;
    c.dead = true; c.back = time + CRAWLER.respawn;
    return true;
  }

  /** Every nest that is simulated, with its crawlers (for drawing). */
  get simulated() { return this.nests; }
}
