// Freightown's autoplayer: a careful mayor that builds a whole city with the same build calls you have. The tests hold
// its pace to bands (so a changed number can't quietly break the game), the hub's card is a picture of its city, and
// ?dev uses it to jump ahead. It isn't clever: an industrial road by the depot, a grid of streets for the town,
// bridges and rail once they pay, land with stone and sand, then offices, a metro over the main street and one under it.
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
    // Later: further north and south, and over the river.
    this.more = [];
    for (let k = 4; k <= 6; k++) for (const s of [-1, 1]) { const y = gy + s * 3 * k, y0 = gy + s * 3 * (k - 1); for (let w = 0; w < 4; w++) this.more.push([[X[w], y0], [X[w], y]], ...(w < 3 ? [[[X[w], y], [X[w + 1], y]]] : [])); }
    for (const w of [4, 5, 6]) { const x0 = gx + 6 * w, x = x0 + 6; this.more.push([[x0, gy], [x, gy]]); for (let k = 1; k <= 4; k++) for (const s of [-1, 1]) this.more.push([[x0, gy + s * 3 * k], [x, gy + s * 3 * k]], [[x, gy + s * 3 * k], [x, gy + s * 3 * (k - 1)]]); }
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
        const X = x + dx, Y = y + dy; if (!c.owned(X, Y)) continue;
        const j = idx(X, Y), step = j - i; if (c.lotAt[j]) continue;
        if (rail && c.road[i] && step !== pd) continue;          // straight over a road
        let w = c.terrain[j] === T.water ? (rail ? 3 : 4) : c.terrain[j] === T.grass ? 1 : 1.4;
        if (!rail && c.road[j]) w = 0.15; else if (Math.abs(Y - this.gy) < 12 && X > this.gx + 4 && X < this.gx + 26) w += rail ? 1 : 5;   // not through the town's blocks
        if (rail && c.road[j]) { if (c.mask[j] !== (dx ? 5 : 10)) continue; w = 2; }
        if (rail && c.rail[j]) { if (c.cross[j]) continue; w = 0.3; }
        if (!rail && c.rail[i] && step !== pd) continue;          // and straight over rail
        if (!rail && c.rail[j] && !c.road[j]) { if ((c.rail[j] & 15) !== (dx ? 5 : 10)) continue; w = 2; }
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
        const key = Y * N + X; if (seen.has(key) || X < 0 || Y < 0) continue; seen.add(key);
        const v = score(X, Y); if (v === null || v <= top) continue;
        const at = s === 1 || s === 2 && tool !== "station" ? [X, Y] : [X + (s >> 1), Y + (s >> 1)], p = this.c.plan(tool, at, s === 2 && tool !== "station" ? [X + 1, Y + 1] : at);
        if (p.count === 1 && p.items.length === 1 && (s !== 2 || tool === "station" || (p.items[0].x === X && p.items[0].y === Y))) { top = v; best = { p, v }; }
      }
    }
    return best;
  }
  put(tool, score) { const b = this.spot(tool, score); if (!b || b.p.cost > this.c.s.cash) return false; return this.c.build(b.p); }

  /** One more raw lot of this ground; drives a road into the patch when there's no room along one. */
  raw(type) {
    const c = this.c, near = (x, y) => -Math.hypot(x - this.gx - 3, y - this.gy) * 0.2;
    const fit = (x, y) => { const g = c.groundUnder(x, y); return g && g.type === type && g.tiles === 4 && c.owned(x, y) && c.owned(x + 1, y + 1) ? near(x, y) : null; };
    if (this.put("raw", fit)) return true;
    if (this.spot("raw", fit)) return false;                      // there's room, no money yet
    // The middle of the patch that's nearest by road.
    let goal = null, top = Infinity;
    for (let y = 2; y < N - 3; y++) for (let x = 2; x < N - 3; x++) {
      if (!c.owned(x, y)) continue;
      let n = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) if (c.owned(x + i, y + j) && c.terrain[idx(x + i, y + j)] === T[type] && !c.lotAt[idx(x + i, y + j)] && !c.road[idx(x + i, y + j)]) n++;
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
      if (x > this.gx + 4 && x < this.gx + 26 && Math.abs(y - this.gy) < 20) return null;      // the town's own land
      let v = 0; for (const l of src) v -= Math.hypot(l.x - x, l.y - y) / Math.max(1, src.length);
      v -= Math.hypot(x - this.gx, y - this.gy) * 0.5; for (const h of homes) { const d = Math.hypot(h.x - x, h.y - y); if (d < 6) v -= 2; }
      return v;
    });
    if (op) for (const id of op.lots) this.c.lots.get(id).recipe = recipe;
    return !!op;
  }
  street() { while (this.streets.length) { const [a, b] = this.streets[0]; const p = this.c.plan("street", a, b); if (!p.count) { this.streets.shift(); continue; } if (p.cost > this.c.s.cash - 300) return false; this.c.build(p); this.streets.shift(); return true; } return false; }
  inTown(x, y) { return y !== this.gy && x > this.gx + 4 && x < this.gx + (this.big ? 49 : 26) && Math.abs(y - this.gy) < (this.big ? 21 : 12); }
  /** Where nothing big may stand: the town's blocks and the main street through them. */
  away(x, y, s = 2) { return x + s <= this.gx + 5 || x >= this.gx + 26 || y >= this.gy + 12 || y + s <= this.gy - 11; }
  /** Four lots grow into one tower only when all four are the same kind: how much a lot here would spoil. */
  mixed(x, y, zone) {
    const c = (((x - this.gx) % 6) + 6) % 6, r = (((y - this.gy) % 3) + 3) % 3; if (!c || !r) return 6; if (c === 5) return 2;
    const x0 = x - (c - 1) % 2, y0 = y - (r - 1); let k = 0; for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const l = this.c.lot(x0 + i, y0 + j); if (l && l.zone !== zone) k = 9; } return k;
  }
  /** Buys land until there's a field of this ground on it. True when there is. */
  buyFor(type) {
    const c = this.c, P = C.parcel; let have = 0; for (let i = 0; i < N * N; i++) if (c.terrain[i] === T[type] && c.owned(i % N, (i / N) | 0) && !c.lotAt[i] && !c.road[i]) have++;
    if (have > 14) return true;
    let best = null, top = -Infinity; for (let y = 0; y < N; y += P) for (let x = 0; x < N; x += P) { const p = c.parcel(x, y); if (p.owned || !p.open) continue; const v = Math.min(60, p.ground[type] || 0) - Math.hypot(x + P / 2 - this.gx, y + P / 2 - this.gy) * 0.3; if (v > top) { top = v; best = p; } }
    if (best && c.s.cash > best.price + 6000) c.buyLand(best.k);
    return false;
  }
  /** A line over the main street, and once tunnels are open one across under the town that crosses it. */
  metro() {
    const c = this.c, { gx, gy } = this, stop = (x, y) => { for (const d of [0, 1, -1, 2, -2]) { const q = c.lot(x + d, y); if (q && q.zone === "mstop") return [x + d, y]; if (c.stopFits(x + d, y) && c.road[idx(x + d, y)] && this.do("mstop", [x + d, y])) return [x + d, y]; } return null; };
    if (!this.line1) {
      if (!c.road[idx(gx + 21, gy)]) return false;
      const ok = []; for (let d = 7; d < 25; d++) if (c.road[idx(gx + d, gy)] && (c.stopFits(gx + d, gy) || c.lot(gx + d, gy)?.zone === "mstop")) ok.push(d);
      const near = (d) => ok.reduce((b, o) => (Math.abs(o - d) < Math.abs(b - d) ? o : b), 99), s = [...new Set([9, 15, 21].map(near))].filter((d) => d < 99); if (s.length < 2 || s[s.length - 1] - s[0] < 6) return false;
      const at = s.map((d) => stop(gx + d, gy)).filter(Boolean); if (at.length < 2) return false;
      this.do("metro", at[0], at[at.length - 1]); this.line1 = at; return true;
    }
    if (!this.line2 && c.unlocked("subway") && c.s.cash > 40000) { const m = this.line1[1] || this.line1[0], s = [-9, 9].map((d) => { for (const e of [d, d - 3 * Math.sign(d)]) if (c.stopFits(m[0], gy + e) && c.reach[idx(m[0], gy + e)] && this.do("mstop", [m[0], gy + e])) return [m[0], gy + e]; return null; }).filter(Boolean); if (!s.length) return false; for (const q of s) this.do("subway", q, m, 1); this.line2 = s; return true; }
    if (!this.line3 && this.big && c.s.cash > 60000 && c.road[idx(gx + 33, gy)]) { const a = this.line1[this.line1.length - 1], s = [27, 33, 39].map((d) => stop(gx + d, gy)).filter(Boolean); if (s.length) this.do("metro", a, s[s.length - 1]); this.line3 = s; return true; }
    return false;
  }

  think() {
    const c = this.c, cash = c.s.cash, made = (r) => this.lots("ind", (l) => l.recipe === r).length, land = (g) => this.lots("raw", (l) => l.ground === g).length;
    const spareHands = c.workers > c.jobs * 0.9 || c.jobs < 30;
    if (!this.started) { this.started = true; const [a, b] = this.streets.shift(); this.do("street", a, b); this.do("street", [this.gx + 2, this.gy], [this.gx + 2, this.gy - 6]); this.do("street", [this.gx + 2, this.gy], [this.gx + 2, this.gy + 6]); return true; }
    if (land("forest") < 2) return this.raw("forest");
    if (this.lots("home").length < 6) return this.homes();
    // People first: homes and shops where they're asked for.
    if (c.demand.home > 0.05 && this.lots("home", (l) => !l.k).length < 3 && cash > 250 && this.homes()) return true;
    if (c.demand.shop > 0.15 && c.pop > 24 && this.lots("shop", (l) => !l.k).length < 1 && cash > 400 && this.shop()) return true;
    if (this.lots("park").length < Math.min(c.pop, 900) / 45 + Math.max(0, c.pop - 900) / 120 && c.unlocked("park") && cash > 1500 && this.park()) return true;
    if (cash < 1500 || !spareHands) return false;
    if (land("fertile") < 2) return this.raw("fertile");
    if (made("planks") < 1) return this.factory("planks");
    if (made("food") < 1) return this.factory("food");
    if (c.unlocked("ore") && land("ore") < 2) return cash > 6000 && this.raw("ore");
    if (c.unlocked("ore") && made("steel") < 1) return this.factory("steel");
    if (c.unlocked("furniture") && made("furniture") < 1) return this.factory("furniture");
    for (const z of ["school", "clinic"]) if (c.unlocked(z) && cash > C.tools[z].cost + 5000 && this.lots(z).length < Math.ceil(c.pop / 900)) { const cover = c[z]; if (this.put(z, (x, y) => (this.inTown(x, y) && y !== this.gy && y + 1 !== this.gy && !cover[idx(x, y)] ? -Math.hypot(x - this.gx - 15, y - this.gy) - this.mixed(x, y, z) : null))) return true; }
    if (c.unlocked("rail") && !this.railDone && cash > 14000) return this.railway();
    if (c.unlocked("oil") && land("oil") < 2) return cash > 9000 && this.raw("oil");
    if (c.unlocked("plastic") && made("plastic") < 1) return this.factory("plastic");
    if (c.unlocked("electronics") && made("electronics") < 1) return this.factory("electronics");
    if (c.unlocked("airport") && !this.lots("airport").length) return cash > 34000 && this.put("airport", (x, y) => (this.away(x, y, 4) ? -Math.hypot(x - this.gx, y - this.gy) : null));
    if (c.unlocked("avenue") && cash > 7000 && this.widen()) return true;
    // The big city: stone and sand from new land, offices, schools, a metro.
    if (c.pop > 700 && !this.big && !this.streets.length) { this.big = true; this.streets = this.more; }
    if (c.unlocked("stone") && cash > 9000) { if (land("stone") < 2) { if (this.buyFor("stone")) return this.raw("stone"); } else if (made("concrete") < 1) return this.factory("concrete"); }
    if (c.unlocked("office") && c.demand.work > 0.12 && cash > 3000 && this.lots("office", (l) => !l.k || l.built < 1).length < 3 && this.office()) return true;
    if (c.unlocked("mstop") && made("concrete") && cash > 30000 && this.metro()) return true;
    if (c.unlocked("sand") && cash > 12000 && made("concrete")) { if (land("sand") < 2) { if (this.buyFor("sand")) return this.raw("sand"); } else if (made("glass") < 1) return this.factory("glass"); }
    if (c.unlocked("cars") && made("glass") && made("cars") < 1 && cash > 9000) return this.factory("cars");
    if (cash < 6000 || c.workers < c.jobs * 0.97) return false;
    // What the shops and offices are short of comes first.
    const more = (ground, recipe) => { if (land(ground) >= (made(recipe) + 1) * 2) return this.factory(recipe); return this.raw(ground) || (cash > 25000 && !this.buyFor(ground)); }, spare = (g) => c.perMin(c.stat[g].out) > 4;
    if (c.supply.food < 0.75 && more("fertile", "food")) return true;
    if (made("furniture") && c.supply.furniture < 0.7) { if (!spare("planks") && more("forest", "planks")) return true; if (!spare("steel") && more("ore", "steel")) return true; if (spare("planks") && spare("steel") && this.factory("furniture")) return true; }
    if (made("electronics") && c.supply.electronics < 0.5) { if (!spare("plastic") && more("oil", "plastic")) return true; if (!spare("steel") && more("ore", "steel")) return true; if (spare("plastic") && spare("steel") && this.factory("electronics")) return true; }
    // More of everything, the chain with the least first.
    const g = [["forest", "planks"], ["fertile", "food"], ["ore", "steel"], ["oil", "plastic"], ...(made("concrete") ? [["stone", "concrete"]] : []), ...(made("glass") ? [["sand", "glass"]] : [])].filter(([a]) => c.unlocked(a) && !this.empty?.[a]).sort((a, b) => land(a[0]) - land(b[0]))[0];
    if (g) { if (land(g[0]) >= (made(g[1]) + 1) * 2) return this.factory(g[1]); if (this.raw(g[0])) return true; if (cash > 40000 && !this.buyFor(g[0])) return false; (this.empty = this.empty || {})[g[0]] = cash > 12000; }
    if (made("cars") && made("cars") < made("glass") - 1) return this.factory("cars");
    if (c.unlocked("electronics") && made("electronics") < made("plastic")) return this.factory("electronics");
    if (c.unlocked("furniture") && made("furniture") < made("planks")) return this.factory("furniture");
    return false;
  }
  homes() { const c = this.c; return !!this.put("home", (x, y) => (this.inTown(x, y) && Math.abs(y - this.gy) > 2 ? -Math.hypot(x - this.gx - 9, y - this.gy) - c.pollution[idx(x, y)] * 0.6 + c.green[idx(x, y)] * 0.1 - this.mixed(x, y, "home") : null)) || this.street(); }
  shop() { return !!this.put("shop", (x, y) => (this.inTown(x, y) && Math.abs(y - this.gy) < 3 ? -Math.abs(x - this.gx - 9) - this.mixed(x, y, "shop") : null)) || !!this.put("shop", (x, y) => (this.inTown(x, y) ? -Math.hypot(x - this.gx - 9, y - this.gy) - this.mixed(x, y, "shop") : null)); }
  office() { return !!this.put("office", (x, y) => (this.inTown(x, y) && Math.abs(y - this.gy) > 2 ? -Math.hypot(x - this.gx - 16, y - this.gy) * 0.6 - this.mixed(x, y, "office") : null)); }
  park() { const c = this.c; return !!this.put("park", (x, y) => (this.inTown(x, y) && c.green[idx(x, y)] < 6 ? -Math.hypot(x - this.gx - 9, y - this.gy) - this.mixed(x, y, "park") + ((((x - this.gx) % 6) + 6) % 6 === 5 ? 5 : 0) : null)); }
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
    const a = this.put("station", (x, y) => (this.away(x, y) && this.open(x, y) ? -Math.hypot(x - ore.x, y - ore.y) : null)); if (!a) return false;
    const b = this.put("station", (x, y) => (!this.away(x, y) || Math.abs(y - this.gy) > 9 || !this.open(x, y) ? null : -Math.hypot(x - this.gx - 2, y - this.gy)));
    this.railDone = true;
    const at = (op) => { const l = c.lots.get(op.lots[0]), o = []; for (let k = 0; k < 2; k++) for (const [x, y] of [[l.x + k, l.y - 1], [l.x + k, l.y + 2], [l.x - 1, l.y + k], [l.x + 2, l.y + k]]) if (inside(x, y) && !c.road[idx(x, y)] && !c.lotAt[idx(x, y)]) o.push(idx(x, y)); return o; };
    const gate = this.way("rail", at(a), c.railEnd, 0); if (gate) this.lay("rail", gate);
    if (b) { const p = this.way("rail", at(b), c.railEnd, 0); if (p) this.lay("rail", p); }
    return true;
  }
}
