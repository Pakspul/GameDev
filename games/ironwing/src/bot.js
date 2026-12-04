// A simple autopilot: looks a moment ahead at every enemy bullet and enemy, picks the safest spot near the
// ship that is also under something worth shooting, and fires the special when it's crowded. It plays like a
// careful beginner, not a perfect machine (it steers clear of SAM missiles too): it moves no faster than a thumb (`speed`) and sees a bullet only
// `react` seconds after it was fired. The tests use it to
// show that the first level can be finished with the starting ship; the e2e test drives the page with it.
import { W, H } from "./config.js";

const OFFS = [];
for (const dx of [-64, -40, -20, 0, 20, 40, 64]) for (const dy of [-36, 0, 36]) OFFS.push([dx, dy]);
const TIMES = [0.08, 0.18, 0.3, 0.45];

export function botInput(w, input, { speed = 280, react = 0.22 } = {}) {
  const s = w.ship;
  input.tx = null; input.dx = 0; input.dy = 0;
  if (!s.alive || w.status === "flyin") return input;
  // Where to be: under the closest air enemy (or the boss's open part), low on the screen.
  let px = W / 2, py = 540, best = 1e9;
  w.targets((e) => {
    if (e.y > s.y - 40) return;
    const d = (s.y - e.y) + Math.abs(e.x - s.x) * 0.6;
    if (d < best) { best = d; px = e.x; }
  });
  let bestScore = 1e18, bx = s.x, by = s.y;
  for (const [dx, dy] of OFFS) {
    const cx = Math.max(14, Math.min(W - 14, s.x + dx)), cy = Math.max(300, Math.min(H - 30, s.y + dy));
    let danger = 0;
    const len = Math.hypot(cx - s.x, cy - s.y);
    for (const tau of TIMES) {
      const k = len ? Math.min(1, (speed * tau) / len) : 1;
      const sx = s.x + (cx - s.x) * k, sy = s.y + (cy - s.y) * k;
      const B = w.bullets;
      for (let i = 0; i < B.n; i++) {
        const b = B.items[i];
        if (b.t < react) continue; // not seen yet
        const bx2 = b.x + b.vx * tau, by2 = b.y + b.vy * tau;
        const d = Math.hypot(bx2 - sx, by2 - sy) - b.r - s.hit;
        if (d < 16) danger += (16 - d) ** 2 / (tau + 0.15);
      }
      const E = w.enemies;
      for (let i = 0; i < E.n; i++) {
        const e = E.items[i];
        if (!e.alive || e.ground) continue;
        if (e.def.missile) { // a missile: where it will be, with room to spare (it turns after you)
          const d = Math.hypot(e.x + e.vx * tau - sx, e.y + e.vy * tau - sy) - e.r - 16;
          if (d < 30) danger += (30 - d) ** 2 * 3;
          continue;
        }
        const ey = e.long ? Math.max(e.y - e.long, Math.min(e.y + e.long, sy)) : e.y; // a long one: its nearest point
        const ex = e.x + (e.x - (e.px ?? e.x)), d = Math.hypot(ex - sx, ey - sy) - e.r - 14;
        if (d < 20) danger += (20 - d) ** 2 * 2;
      }
    }
    const score = danger * 50 + Math.abs(cx - px) * 0.8 + Math.abs(cy - py) * 0.3;
    if (score < bestScore) { bestScore = score; bx = cx; by = cy; }
  }
  // Move like a thumb would: no faster than `speed`.
  const dx = bx - s.x, dy = by - s.y, d = Math.hypot(dx, dy), m = speed / 60;
  input.tx = d > m ? s.x + (dx / d) * m : bx;
  input.ty = d > m ? s.y + (dy / d) * m : by;
  // The special when it's crowded, or at the boss.
  let near = 0;
  const B = w.bullets;
  for (let i = 0; i < B.n; i++) if (Math.abs(B.items[i].x - s.x) < 70 && Math.abs(B.items[i].y - s.y) < 90) near++;
  if (s.charge >= 1 && (near >= 6 || (w.boss && !w.boss.dead && w.boss.t > 3.5))) input.special = true;
  return input;
}

/** Play a whole level with the bot; returns the world when it's over (or after `limit` seconds). */
export function autoplay(world, { limit = 600, speed, react } = {}) {
  const input = { tx: null, ty: null, dx: 0, dy: 0, special: false };
  const steps = limit * 60;
  world.hurts = 0;
  for (let i = 0; i < steps && !world.over; i++) {
    world.step(botInput(world, input, { speed, react }));
    for (const e of world.events) if (e.type === "hurt") world.hurts++;
    world.events.length = 0;
  }
  return world;
}
