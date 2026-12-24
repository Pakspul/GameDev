// Freightown's autoplayer: a careful mayor that builds a whole city with the same calls your finger makes, and pays for it.
// The tests hold its pace to bands (so a changed number can't quietly break the game) and ?dev uses it to jump ahead. It
// isn't clever: a grid of streets for the town, a street into every patch of ground it needs, a factory for whatever is
// short, a railway to the line from the west, then land, offices, a metro over the main street and one under it.
import { CONFIG as C, LEVELS } from "./config.js";
import { LOTS } from "./town.js";
import { HIGH } from "./net.js";
import { DIGS } from "./city.js";

const X0 = -280, XS = 22, ALL = Object.keys(C.recipes);
const RAW = Object.fromEntries(Object.entries(C.ground).map(([type, g]) => [g.good, { type, kind: g.kind }]));

export class Bot {
  constructor(city) { this.c = city; this.t = 0; this.R = city.ground.road; this.side = Math.sign(this.R - city.ground.rail); this.spines = new Set(); this.log = []; this.wait = {}; this.rand = () => city.rand(); this.note = (...a) => this.log.push([Math.round(city.s.time), ...a]); }
  step(dt) { this.c.step(dt); this.t -= dt; if (this.t <= 0) { this.t = 1.5; for (let k = 0; k < 4 && this.think(); k++); } }
  run(seconds, dt = 0.05) { for (let t = 0; t < seconds; t += dt) { this.step(dt); this.c.events.length = 0; } return this; }

  // ---- Building ----------------------------------------------------------------------------------------------------------
  get spare() { return this.c.s.cash - 300 - this.c.pop * 1.5; }
  way(kind, a, b, o = {}, more = {}) { const c = this.c, p = c.plan(kind, [a, b], o); if (!p.ok || c.planPrice(p, more) > this.spare) return null; const r = c.buy(() => c.lay(p, more), c.planPrice(p, more)); return Array.isArray(r) ? r : null; }
  put(kind, x, z, more) { const c = this.c; if (C.build[kind].cost > this.spare || !c.unlocked(kind)) return null; const s = c.spot(kind, x, z); if (!s || !s.ok || this.inWay(s)) return null; const l = c.buy(() => c.put(kind, s, more), C.build[kind].cost); return l && l.id ? l : null; }
  /** Would it stand where a street of the grid comes one day? */
  inWay(s) { if (s.x < X0 - 6) return false; const f = (v, w) => Math.abs(v / XS - Math.round(v / XS)) * XS < w / 2 + 1.3; return f(s.x - X0, s.w) || f(s.z - this.R, s.w); }
  /** Tries places along the streets that `where(x, z)` likes. */
  along(kind, where, tries = 50, more) {
    const c = this.c, E = [...c.roads.edges.values()].filter((e) => e.k.front && e.curve.len > 6), o = {}; if (!E.length) return null;
    for (let k = 0; k < tries; k++) { const e = E[Math.floor(this.rand() * E.length)], m = this.rand() < 0.5 ? 1 : -1; e.curve.at(this.rand() * e.curve.len, o); const x = o.x - o.tz * m * 4, z = o.z + o.tx * m * 4; if (Math.abs(c.roads.h(e, e.curve.len / 2)) > 0.1 || !where(x, z, e)) continue; const l = this.put(kind, x, z, more); if (l) return l; } return null;
  }
  town(x, z) { return x > X0 - 6 && x < -190 && Math.abs(z - this.R) < 64; }
  works(x) { return x < X0 - 10 || x > -186; }
  quiet(x, z) { const c = this.c; return !c.soil(x, z) && c.look(c.smoke, x, z) < 7; }

  /** The next street of the town's grid: the nearest to the middle that hangs on to what's there. */
  street() {
    const c = this.c, V = (k) => this.R + k * XS, done = this.laid ||= new Set(); let best = null, top = 1e9;
    for (let i = 0; i < 24; i++) for (let k = -12; k <= 12; k++) for (const [di, dk] of [[1, 0], [0, 1]]) {
      const key = i + "," + k + (di ? "h" : "v"); if (done.has(key)) continue; const a = [X0 + i * XS, V(k)], b = [X0 + (i + di) * XS, V(k + dk)], mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2; if (!c.owned(...a) || !c.owned(...b)) continue;
      const d = Math.hypot(mx + 236, (mz - this.R) * 1.1); if (d >= top || c.soil(mx, mz) || c.soil(...a) || c.soil(...b) || Math.abs(mz - c.ground.rail) < 16) continue; const p = c.roads.snap(...a, 1), q = c.roads.snap(...b, 1); if (p.node && q.node && c.roads.nodes.get(p.node.id).edges.some((e) => q.node.edges.includes(e))) { done.add(key); continue; } if (!p.node && !p.edge && !q.node && !q.edge) continue; top = d; best = { a, b, key };
    }
    if (!best) return false; done.add(best.key); return !!this.way("street", best.a, best.b, { r: 1.5 });
  }
  /** A street into a patch of ground, from wherever that's shortest. */
  spine(s) {
    const c = this.c, from = []; for (const e of c.roads.edges.values()) if (e.k.front) for (let u = 0; u <= 1; u += 0.25) { const o = e.curve.at(e.curve.len * u); from.push([o.x, o.z, Math.hypot(o.x - s.x, o.z - s.z)]); } from.sort((a, b) => a[2] - b[2]);
    for (const [x, z, d] of from.slice(0, 60)) { if (d < 14) return true; const k = (d + s.r * 0.55) / d, b = [x + (s.x - x) * k, z + (s.z - z) * k]; for (const q of [b, [s.x, s.z]]) if (c.owned(...q) && this.way("street", [x, z], q)) return true; } return false;
  }
  /** Makes more of what comes out of the ground: a yard on a patch, with land around it. */
  dig(good) {
    const c = this.c, { type, kind } = RAW[good]; if (!c.unlocked(kind)) return false; const mine = c.ground.spots.filter((s) => s.type === type), have = mine.filter((s) => c.owned(s.x, s.z)).sort((a, b) => Math.hypot(a.x + 236, a.z - this.R) - Math.hypot(b.x + 236, b.z - this.R));
    for (const s of have) {
      if (!this.spines.has(s)) { if (this.spare < C.build[kind].cost + 700) return false; if (!this.spine(s)) continue; this.spines.add(s); }
      const near = (x, z) => Math.hypot(x - s.x, z - s.z) < s.r * 1.1, l = this.along(kind, near, 160); if (!l) continue; if (LOTS[kind].area && !this.fields(l, s) && (l.land || 0) < 1.5) { c.buy(() => c.clear(l.x, l.z)); continue; } this.note("dig", good); return true;
    }
    return this.land(mine.filter((s) => !have.includes(s)));
  }
  fields(l, s = this.c.ground.spots.filter((q) => LOTS[l.kind].makes === C.ground[q.type].good).sort((a, b) => Math.hypot(a.x - l.x, a.z - l.z) - Math.hypot(b.x - l.x, b.z - l.z))[0]) {
    const c = this.c, type = LOTS[l.kind].area, W = 13; let best = []; for (let i = -6; i <= 6; i++) for (let j = -6; j <= 6; j++) { const x = l.x + i * 6.6, z = l.z + j * 6.6; if (Math.hypot(x - s.x, z - s.z) < s.r) best.push([Math.hypot(x - l.x, z - l.z), x, z]); } best.sort((a, b) => a[0] - b[0]);
    for (const [, x, z] of best) { if ((l.land || 0) >= C.raw.rate) break; const r = c.areaSpot(type, [x - W / 2, z - W / 2], [x + W / 2, z + W / 2]); if (r.ok && r.good > 0.6 && c.areaPrice(r) < this.spare) c.buy(() => c.putArea(r), c.areaPrice(r)); } return (l.land || 0) >= 3;
  }
  /** Buys the square next to ours that comes nearest to one of these patches. */
  land(list) {
    const c = this.c; if (!list.length || c.landPrice() > this.spare * 0.7) return false; let best = -1, top = 1e9; for (let k = 0; k < c.land.length; k++) if (c.forSale(k)) { const [x, z] = c.middle(k); for (const s of list) { const d = Math.hypot(x - s.x, z - s.z) + Math.max(0, x + 100) * 0.6; if (d < top) { top = d; best = k; } } } if (best < 0) return false; this.note("land", best); return c.buyLand(best);
  }

  // ---- Railway and metro --------------------------------------------------------------------------------------------------------------------
  /** A station with its tracks to the line from the west. */
  rail() {
    const c = this.c, z0 = c.ground.rail, m = this.side, end = [...c.rails.nodes.values()].filter((n) => n.x > -400 && n.edges.length === 1).sort((a, b) => a.x - b.x)[0]; if (this.spare < 6500 || !end) return false;
    // Its own street, a bit nearer the town than the line; the tracks lie behind it.
    for (const x of [-258, -236, -214, -192]) {
      const z = z0 + m * 17; let a = null; for (let q = 22; q < 90 && !a; q += 4) { const n = c.roads.snap(x, z0 + m * q, 3); if (n.node || n.edge) a = n; } if (!a) continue;
      if (!this.way("street", [a.x, a.z], [a.x, z])) continue; let s = null; for (const w of [52, -52]) if (!s && this.way("street", [a.x, z], [a.x + w, z])) { s = c.stationSpot(a.x + w / 2, z - m * 4, 2); if (s && !s.ok) s = null; }
      if (!s) continue; const st = c.buy(() => c.putStation(s), C.build.station.cost); if (!st || !st.id) return false; const ins = [st.in, st.out].map((i) => c.rails.nodes.get(i)).sort((p, q) => p.x - q.x); let ok = null;
      for (const q of ins) { const mid = [end.x + 26, end.z]; if (!ok) ok = this.way("rail", [end.x, end.z], [q.x, q.z]) || (this.way("rail", [end.x, end.z], mid) && this.way("rail", mid, [q.x, q.z])); } if (ok) { this.note("rail"); this.station = st; return true; } c.buy(() => c.clear(st.rect.x, st.rect.z)); return false;
    } return false;
  }
  /** A line right along a street of the grid: over it, or deep below. */
  line(kind, k) {
    const c = this.c, z = this.R + k * XS, x0 = X0 + 4, x1 = -160, B = C.build[kind === "subway" ? "substop" : "stop"].cost * 4, h = kind === "subway" ? -3 * HIGH : 0; if (this.spare < C.ways[kind].cost * (x1 - x0) + B) return false;
    if (!this.way(kind, [x0, z], [x1, z], kind === "subway" ? { ends: [h, h] } : {})) return false; let n = 0; for (let x = x0 + 10; x < x1; x += 34) { const s = c.stopSpot(x, z, kind === "subway" ? -3 : null); if (s && s.ok && (c.buy(() => c.putStop(s), c.stopPrice(s)) || {}).id) n++; } this.note(kind, n); return n > 1;
  }

  // ---- What next? ----------------------------------------------------------------------------------------------------------------------------------
  /** Loads a minute of a good that can be made, and that can be used. */
  can(g) { let n = 0; for (const l of this.c.lots.values()) { if (l.make === g) n += 60 / C.recipes[g].time; else if (LOTS[l.kind].makes === g) n += this.c.rate(l); } return n; }
  use(g) { const c = this.c; let n = 0; for (const l of c.lots.values()) if (l.make) n += (C.recipes[l.make].in[g] || 0) * 60 / C.recipes[l.make].time; const p = c.pop, b = { planks: 2 + p / 180, steel: p > 90 ? 1 + p / 160 : 0, concrete: p > 700 ? p / 250 : 0, glass: p > 1100 ? p / 320 : 0, furniture: c.unlocked("office") ? p / 300 : 0, electronics: c.unlocked("office") ? p / 500 : 0 }; if (C.wants[g]) n += c.wantOf(g) * (g === "food" ? 1.7 : 1.2); if (this.station && (g === "planks" || g === "steel")) n += 8; return n + (b[g] || 0); }
  every(k, s) { const t = this.c.s.time; if ((this.wait[k] || 0) > t) return false; this.wait[k] = t + s; return true; }
  think() {
    const c = this.c, L = [...c.lots.values()], pop = c.pop, n = (f) => L.filter(f).length;
    if (!this.main) { this.main = true; const e = [-354, this.R]; return !!this.way("street", e, [X0, this.R]) && !!this.way("street", [X0, this.R], [X0 + 3 * XS, this.R]) && !!this.way("street", [X0 + 3 * XS, this.R], [-130, this.R]); }
    if (this.every("bad", 6)) for (const l of L) if (LOTS[l.kind].area && (l.land || 0) < 3) this.fields(l);
    const empty = (fam) => n((l) => !l.go && LEVELS[l.kind]?.[0] === fam), T = (x, z) => this.town(x, z) || (pop > 250 && this.quiet(x, z)), H = (x, z) => T(x, z) && this.quiet(x, z);
    // First something to work at, then homes: the raw side of a chain before the factory.
    for (const g of ["planks", "food", "steel", "furniture", "plastic", "electronics", "concrete", "glass", "cars"]) {
      if (!c.unlocked(g) || !Object.keys(C.recipes[g].in).every((i) => c.unlocked(i))) continue; for (const i in C.recipes[g].in) if (RAW[i] && pop > 60 && this.can(i) < this.use(i) * 0.8 && this.every("dig" + i, 8) && this.dig(i)) return true; const first = !L.some((l) => l.make === g); if (g !== "planks" && first && pop < 14 && g !== "food") continue; if (!first && this.can(g) >= this.use(g)) { continue; } if (c.staff < 0.7 && !first) continue;
      for (const i in C.recipes[g].in) if (RAW[i] && this.can(i) < this.use(i) + (first ? 4 : 0) && this.every("dig" + i, 5) && this.dig(i)) return true;
      if (Object.keys(C.recipes[g].in).some((i) => RAW[i] && (first ? !this.can(i) : this.can(i) < this.use(i)))) continue;                 // no use without something to work
      if (this.spare > C.build.factory.cost + 300 && this.every("fab", 4)) { const f = this.along("factory", (x) => this.works(x), 90, { make: g }); if (f) { this.note("make", g); return true; } }
    }
    if (this.demand("home") && empty("home") < 3 + pop / 45) { if (this.along("home", H, 40)) return true; if (this.every("street", 3) && this.street()) return true; if (this.every("room", 40)) this.land(c.ground.spots.filter((s) => !c.owned(s.x, s.z))); }
    if (this.demand("shop") && empty("shop") < 1 + pop / 400 && this.along("shop", T)) return true; if (c.unlocked("office") && c.demand.work > 0.02 && empty("office") < 2 + pop / 500 && this.along("office", T)) return true;
    if (c.unlocked("park") && n((l) => l.kind === "park") < pop / 55 && this.every("park", 5)) { const homes = L.filter((l) => l.why && l.why.parks < 9); if (homes.length) { const h = homes[Math.floor(this.rand() * homes.length)]; if (this.along("park", (x, z) => Math.hypot(x - h.x, z - h.z) < 20, 200)) return true; } }
    for (const k of ["school", "clinic"]) if (c.unlocked(k) && this.spare > C.build[k].cost * 1.3 && this.every(k, 12)) { const homes = L.filter((l) => l.why && !l[k]); if (homes.length > 25) { const h = homes[Math.floor(this.rand() * homes.length)]; if (this.along(k, (x, z) => Math.hypot(x - h.x, z - h.z) < 30, 200)) return true; } }
    if (c.unlocked("rail") && !this.station && this.every("rail", 15) && this.rail()) return true; if (c.unlocked("airport") && !c.hasAirport && this.every("air", 10) && this.along("airport", (x, z) => !this.town(x, z), 300)) return true;
    if (c.unlocked("metro") && !this.over && this.every("metro", 15) && this.line("metro", 0)) { this.over = true; return true; } if (c.unlocked("subway") && !this.under && this.every("subway", 15)) for (const k of [1, -1, 2, -2]) if (this.line("subway", k)) { this.under = true; return true; }
    if (this.every("dream", 9)) for (const g of ALL) if (c.unlocked(g) && !L.some((l) => l.make === g)) for (const i in C.recipes[g].in) if (RAW[i] && !this.can(i) && this.dig(i)) return true; return false;
  }
  demand(k) { return this.c.demand[k] > 0; }
}
