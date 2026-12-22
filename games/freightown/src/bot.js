// Freightown's autoplayer: a careful mayor that builds a whole city with the same build calls you have. The tests hold
// its pace to bands (so a changed number can't quietly break the game), the hub's card is a picture of its city, and
// ?dev uses it to jump ahead. It isn't clever: an industrial road by the depot, a grid of streets for the town,
// bridges and rail once they pay.
import { CONFIG as C, DIRS, TERRAIN as T } from "./config.js";

const N = C.size, idx = (x, y) => y * N + x, inside = (x, y) => x >= 0 && y >= 0 && x < N && y < N;

export class Bot {
  constructor(city) {
    this.c = city; this.t = 0; this.log = [];
    const [gx, gy] = city.gate; this.gx = gx; this.gy = gy;
    // The town's streets, in the order they come: along the main street first, then block by block.
    this.streets = [[[gx, gy], [gx + 12, gy]]];
    const X = [gx + 6, gx + 12, gx + 18, gx + 24];
    for (let k = 1; k <= 3; k++) for (const s of [-1, 1]) {
      const y = gy + s * 3 * k;
      this.streets.push([[X[0], gy + s * 3 * (k - 1)], [X[0], y]], [[X[0], y], [X[1], y]], [[X[1], y], [X[1], gy + s * 3 * (k - 1)]]);
    }
    for (const w of [1, 2]) {
      this.streets.push([[X[w], gy], [X[w + 1], gy]]);
      for (let k = 1; k <= 3; k++) for (const s of [-1, 1]) { const y = gy + s * 3 * k; this.streets.push([[X[w], y], [X[w + 1], y]], [[X[w + 1], y], [X[w + 1], gy + s * 3 * (k - 1)]]); }
    }
  }
  step(dt) { this.c.step(dt); this.t -= dt; if (this.t <= 0) { this.t = 1.5; for (let k = 0; k < 4 && this.think(); k++); } }
  run(seconds, dt = 0.1) { for (let t = 0; t < seconds; t += dt) { this.step(dt); this.c.events.length = 0; } return this; }

  do(tool, a, b = a, first = 0) { const p = this.c.plan(tool, a, b, first); return p.items.length && p.count && this.c.s.cash - p.cost >= 0 ? this.c.build(p) : null; }
  lots(z, f = () => true) { return [...this.c.lots.values()].filter((l) => l.zone === z && f(l)); }

  /** A road (or rail) from a set of tiles to a spot next to a goal: the cheapest way, bridges and all. */
  way(tool, from, goal, near = 1) {
    const c = this.c, rail = tool === "rail", dist = new Float32Array(N * N).fill(Infinity), prev = new Int32Array(N * N).fill(-1), q = [];
    for (const i of from) { dist[i] = 0; q.push(i); }
    let end = -1;
    while (q.length) {
      let b = 0; for (let k = 1; k < q.length; k++) if (dist[q[k]] < dist[q[b]]) b = k;
      const i = q.splice(b, 1)[0], x = i % N, y = (i / N) | 0;
      if (Math.max(Math.abs(x - goal[0]), Math.abs(y - goal[1])) <= near && (!rail || !c.road[i])) { end = i; break; }
      const pd = prev[i] >= 0 ? i - prev[i] : 0;
      for (const [dx, dy] of DIRS) {
        const X = x + dx, Y = y + dy; if (!inside(X, Y)) continue;
        const j = idx(X, Y), step = j - i; if (c.lotAt[j]) continue;
        if (rail && c.road[i] && step !== pd) continue;          // straight over a road
        let w = c.terrain[j] === T.water ? (rail ? 3 : 4) : c.terrain[j] === T.grass ? 1 : 1.4;
        if (!rail && c.road[j]) w = 0.15;
        if (rail && c.road[j]) { if (c.mask[j] !== (dx ? 5 : 10)) continue; w = 2; }
        if (rail && c.rail[j]) { if (c.cross[j]) continue; w = 0.3; }
        if (!rail && c.rail[j]) continue;
        if (pd && step !== pd) w += 0.5;
        if (dist[i] + w < dist[j]) { dist[j] = dist[i] + w; prev[j] = i; q.push(j); }
      }
    }
    if (end < 0) return null;
    const p = []; for (let i = end; i >= 0; i = prev[i]) p.push([i % N, (i / N) | 0]);
    return p.reverse();
  }
  cost(tool, path) { const u = tool === "rail" ? C.rail.cost : 20; return path.reduce((s, [x, y]) => s + ((tool === "rail" ? this.c.rail : this.c.road)[idx(x, y)] ? 0 : u * (this.c.terrain[idx(x, y)] === T.water ? C.bridge : 1)), 0); }
  lay(tool, path) {
    for (let k = 0; k < path.length - 1;) {                      // straight piece by straight piece
      let e = k + 1; while (e + 1 < path.length && path[e + 1][0] - path[e][0] === path[k + 1][0] - path[k][0] && path[e + 1][1] - path[e][1] === path[k + 1][1] - path[k][1]) e++;
      if (!this.do(tool, path[k], path[e])) return false; k = e;
    }
    return true;
  }
  roads() { const o = []; for (let i = 0; i < N * N; i++) if (this.c.reach[i] && !this.c.cross[i]) o.push(i); return o; }
  /** The best free spot at a road for a lot, by score(x, y) (higher is better; null: not here). */
  spot(tool, score, s = C.tools[tool].size) {
    let best = null, top = -Infinity;
    const seen = new Set();
    for (const i of this.roads()) {
      const x = i % N, y = (i / N) | 0;
      for (let k = 0; k < s; k++) for (const [X, Y] of [[x - k, y - s], [x - k, y + 1], [x - s, y - k], [x + 1, y - k]]) {
        const key = Y * 64 + X; if (seen.has(key) || X < 0 || Y < 0) continue; seen.add(key);
        const v = score(X, Y); if (v === null || v <= top) continue;
        const at = s === 1 || s === 2 && tool !== "station" ? [X, Y] : [X + (s >> 1), Y + (s >> 1)], p = this.c.plan(tool, at, s === 2 && tool !== "station" ? [X + 1, Y + 1] : at);
        if (p.count === 1 && p.items.length === 1) { top = v; best = { p, v }; }
      }
    }
    return best;
  }
  put(tool, score) { const b = this.spot(tool, score); if (!b || b.p.cost > this.c.s.cash) return false; return this.c.build(b.p); }

  /** One more raw lot of this ground; drives a road into the patch when there's no room along one. */
  raw(type) {
    const c = this.c, near = (x, y) => -Math.hypot(x - this.gx - 3, y - this.gy) * 0.2;
    const fit = (x, y) => { const g = c.groundUnder(x, y); return g && g.type === type && g.tiles === 4 ? near(x, y) : null; };
    if (this.put("raw", fit)) return true;
    if (this.spot("raw", fit)) return false;                      // there's room, no money yet
    // The middle of the patch that's nearest by road.
    let goal = null, top = Infinity;
    for (let y = 2; y < N - 3; y++) for (let x = 2; x < N - 3; x++) {
      let n = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) if (inside(x + i, y + j) && c.terrain[idx(x + i, y + j)] === T[type] && !c.lotAt[idx(x + i, y + j)] && !c.road[idx(x + i, y + j)]) n++;
      const d = Math.hypot(x - this.gx - 3, y - this.gy) - n * 0.8; if (n > 15 && d < top) { top = d; goal = [x, y]; }
    }
    if (!goal) return false;
    const p = this.way("street", this.roads(), goal, 0); if (!p) return false;
    if (this.cost("street", p) > c.s.cash - 700) return false;
    return this.lay("street", p);
  }
  factory(recipe) {
    if (!this.c.unlocked(recipe)) return false;
    const homes = this.lots("home"), src = this.lots("raw", (l) => C.recipes[recipe].in[C.ground[l.ground].good]);
    const op = this.put("ind", (x, y) => {
      if (x > this.gx + 4 && x < this.gx + 26) return null;      // the town's own land
      let v = 0; for (const l of src) v -= Math.hypot(l.x - x, l.y - y) / Math.max(1, src.length);
      v -= Math.hypot(x - this.gx, y - this.gy) * 0.5; for (const h of homes) { const d = Math.hypot(h.x - x, h.y - y); if (d < 6) v -= 2; }
      return v;
    });
    if (op) for (const id of op.lots) this.c.lots.get(id).recipe = recipe;
    return !!op;
  }
  street() { while (this.streets.length) { const [a, b] = this.streets[0]; const p = this.c.plan("street", a, b); if (!p.count) { this.streets.shift(); continue; } if (p.cost > this.c.s.cash - 300) return false; this.c.build(p); this.streets.shift(); return true; } return false; }
  inTown(x, y) { return x > this.gx + 4 && x < this.gx + 26 && Math.abs(y - this.gy) < 12; }

  think() {
    const c = this.c, cash = c.s.cash, made = (r) => this.lots("ind", (l) => l.recipe === r).length, land = (g) => this.lots("raw", (l) => l.ground === g).length;
    const spareHands = c.workers > c.jobs * 0.9 || c.jobs < 30;
    if (!this.started) { this.started = true; const [a, b] = this.streets.shift(); this.do("street", a, b); this.do("street", [this.gx + 2, this.gy], [this.gx + 2, this.gy - 6]); this.do("street", [this.gx + 2, this.gy], [this.gx + 2, this.gy + 6]); return true; }
    if (land("forest") < 2) return this.raw("forest");
    if (this.lots("home").length < 6) return this.homes();
    // People first: homes and shops where they're asked for.
    if (c.demand.home > 0.05 && this.lots("home", (l) => !l.k).length < 3 && cash > 250 && this.homes()) return true;
    if (c.demand.shop > 0.15 && c.pop > 24 && this.lots("shop", (l) => !l.k).length < 1 && cash > 400 && this.shop()) return true;
    if (this.lots("park").length < c.pop / 45 && c.unlocked("park") && cash > 1500 && this.park()) return true;
    if (cash < 1500 || !spareHands) return false;
    if (land("fertile") < 2) return this.raw("fertile");
    if (made("planks") < 1) return this.factory("planks");
    if (made("food") < 1) return this.factory("food");
    if (c.unlocked("ore") && land("ore") < 2) return cash > 6000 && this.raw("ore");
    if (c.unlocked("ore") && made("steel") < 1) return this.factory("steel");
    if (c.unlocked("furniture") && made("furniture") < 1) return this.factory("furniture");
    if (c.unlocked("rail") && !this.railDone && cash > 14000) return this.railway();
    if (c.unlocked("oil") && land("oil") < 2) return cash > 9000 && this.raw("oil");
    if (c.unlocked("plastic") && made("plastic") < 1) return this.factory("plastic");
    if (c.unlocked("electronics") && made("electronics") < 1) return this.factory("electronics");
    if (c.unlocked("airport") && !this.lots("airport").length) return cash > 34000 && this.put("airport", (x, y) => (this.inTown(x, y) ? null : -Math.hypot(x - this.gx, y - this.gy)));
    if (c.unlocked("avenue") && cash > 7000 && this.widen()) return true;
    if (cash < 6000 || c.workers < c.jobs) return false;
    // More of everything, the chain with the least first.
    const g = [["forest", "planks"], ["fertile", "food"], ["ore", "steel"], ["oil", "plastic"]].filter(([a]) => c.unlocked(a) && !this.empty?.[a]).sort((a, b) => land(a[0]) - land(b[0]))[0];
    if (g) { if (land(g[0]) >= (made(g[1]) + 1) * 2) return this.factory(g[1]); if (this.raw(g[0])) return true; (this.empty = this.empty || {})[g[0]] = cash > 12000; }
    if (c.unlocked("electronics") && made("electronics") < made("plastic")) return this.factory("electronics");
    if (c.unlocked("furniture") && made("furniture") < made("planks")) return this.factory("furniture");
    return false;
  }
  homes() { const c = this.c; return !!this.put("home", (x, y) => (this.inTown(x, y) && Math.abs(y - this.gy) > 1 ? -Math.hypot(x - this.gx - 9, y - this.gy) - c.pollution[idx(x, y)] * 0.6 + c.green[idx(x, y)] * 0.1 : null)) || this.street(); }
  shop() { return !!this.put("shop", (x, y) => (this.inTown(x, y) && Math.abs(y - this.gy) === 1 ? -Math.abs(x - this.gx - 9) : null)) || !!this.put("shop", (x, y) => (this.inTown(x, y) ? -Math.hypot(x - this.gx - 9, y - this.gy) : null)); }
  park() { const c = this.c; return !!this.put("park", (x, y) => (this.inTown(x, y) && c.green[idx(x, y)] < 6 ? -Math.hypot(x - this.gx - 9, y - this.gy) : null)); }
  /** The busiest streets become avenues. */
  widen() {
    const c = this.c; let best = -1, top = 0.45;
    for (let i = 0; i < N * N; i++) if (c.road[i] === 1 && c.jam[i] > top) { top = c.jam[i]; best = i; }
    if (best < 0) return false;
    const x = best % N, y = (best / N) | 0, m = c.mask[best], ns = (m & 5) === 5 || !(m & 10); let a = [x, y], b = [x, y];
    const go = (p, dx, dy) => { for (let k = 0; k < 6; k++) { const X = p[0] + dx, Y = p[1] + dy; if (!inside(X, Y) || !c.road[idx(X, Y)]) break; p = [X, Y]; } return p; };
    if (ns) { a = go(a, 0, -1); b = go(b, 0, 1); } else { a = go(a, -1, 0); b = go(b, 1, 0); }
    return !!this.do("avenue", a, b);
  }
  /** Does a station here have a side to lay rail on? */
  open(x, y) { let n = 0; for (let k = 0; k < 2; k++) for (const [X, Y] of [[x + k, y - 1], [x + k, y + 2], [x - 1, y + k], [x + 2, y + k]]) if (this.c.free(X, Y)) n++; return n >= 4; }
  /** A station by the iron and steel, one near the depot's side, and the line out of the map. */
  railway() {
    const c = this.c, ore = this.lots("raw", (l) => l.ground === "ore")[0]; if (!ore) return false;
    const a = this.put("station", (x, y) => (this.open(x, y) ? -Math.hypot(x - ore.x, y - ore.y) : null)); if (!a) return false;
    const b = this.put("station", (x, y) => (this.inTown(x, y) || Math.abs(y - this.gy) > 9 || !this.open(x, y) ? null : -Math.hypot(x - this.gx - 2, y - this.gy)));
    this.railDone = true;
    const at = (op) => { const l = c.lots.get(op.lots[0]), o = []; for (let k = 0; k < 2; k++) for (const [x, y] of [[l.x + k, l.y - 1], [l.x + k, l.y + 2], [l.x - 1, l.y + k], [l.x + 2, l.y + k]]) if (inside(x, y) && !c.road[idx(x, y)] && !c.lotAt[idx(x, y)]) o.push(idx(x, y)); return o; };
    const gate = this.way("rail", at(a), c.railGate, 0); if (gate) this.lay("rail", gate);
    if (b) { const p = this.way("rail", at(b), c.railGate, 0); if (p) this.lay("rail", p); }
    return true;
  }
}
