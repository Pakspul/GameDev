// Freightown: what drives. Every vehicle has a lane, keeps its distance to the one in front, and crosses a junction
// over a path of its own when no path that crosses it is in use. Ramps merge, level crossings close, and a road that's
// full is a road you wait for: nothing is counted that isn't driven.
import { Curve, turnOf } from "./net.js";

const LEN = { car: 0.95, truck: 1.65 }, GAP = 0.42, ACC = 4.5, BRK = 7;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

export class Traffic {
  constructor(net, rand) { this.era = 1; this.net = net; this.rand = rand; this.list = []; this.tracks = new Map(); this.ways = new Map(); this.costs = new Map(); this.id = 1; this.time = 0; this.crossings = []; this.live = new Set(); this.outs = []; this.trams = []; this.shut = new Map(); this.keep = new Map(); }
  /** Forget what was known of the roads: they changed, or something beside them. `era` tells the junctions, that keep their own list. */
  reset() { this.era++; this.trams = []; this.live.clear(); this.tracks.clear(); this.ways.clear(); this.costs.clear(); }

  // ---- Lanes, and the paths over a junction --------------------------------------------------------------------------
  /** A lane: edge e, dir 1 (a to b) or -1, counted from the outside. */
  lane(e, dir, i) {
    const k = e.id + (dir > 0 ? "+" : "-") + i; let t = this.tracks.get(k); if (t) return t;
    t = { k, e, dir, i, len: Math.max(0.3, e.curve.len - e.ta - e.tb), off: e.k.off[i], list: [], max: e.k.speed, stops: [] };
    for (const c of this.crossings) if (c.road === e) t.stops.push([(dir > 0 ? c.s - e.ta : e.curve.len - e.tb - c.s), c]); this.tracks.set(k, t); return t;
  }
  pose(t, u, o) {
    if (t.path) { t.path.at(u, o); o.h = t.h0 + (t.h1 - t.h0) * clamp(u / t.len, 0, 1); return o; }
    const e = t.e, s = t.dir > 0 ? e.ta + u : e.curve.len - e.tb - u; e.curve.at(s, o); if (t.dir < 0) { o.tx = -o.tx; o.tz = -o.tz; } o.x -= o.tz * t.off; o.z += o.tx * t.off; o.h = this.net.h(e, s); return o;
  }
  /** May traffic turn from one edge into the next at node n? */
  may(n, e, f) {
    if (e === f) return n.edges.length === 1 && !e.k.fast && !e.k.oneway; if (f.k.oneway && f.a !== n.id) return false; if (e.k.oneway && e.b !== n.id) return false;
    if (n.main && n.edges.length > 2) {
      const d = this.net.leave(e, n, 7), g = this.net.leave(f, n, 7); if (d[0] * g[0] + d[1] * g[1] > -0.35) return false;   // straight on, more or less
      if (e.kind === "ramp" && f.kind === "ramp") return false; const [r, go] = e.kind === "ramp" ? [d, g] : f.kind === "ramp" ? [g, [-d[0], -d[1]]] : []; if (r) return -go[1] * r[0] + go[0] * r[1] > 0;
    }
    return true;
  }
  /** The path from lane p over node n to lane q. */
  link(n, p, q) {
    const k = p.k + ">" + q.k; let t = this.tracks.get(k); if (t) return t;
    const a = this.pose(p, p.len, {}), b = this.pose(q, 0, {}), g = Math.abs(turnOf(Math.atan2(a.tz, a.tx), Math.atan2(b.tz, b.tx)));
    let path; if (p.e === q.e) { const w = p.e.k.asph + 0.35; path = new Curve([[a.x, a.z], [a.x + a.tx * w * 2.1 - a.tz * w, a.z + a.tz * w * 2.1 + a.tx * w], [b.x - b.tx * w * 2.1 - a.tz * -w, b.z - b.tz * w * 2.1 + a.tx * -w], [b.x, b.z]]); }
    else path = Curve.join([a.x, a.z], [a.tx, a.tz], [b.x, b.z], [b.tx, b.tz], g > 1 ? 0.52 : 0.4);
    t = { k, n, path, len: path.len, list: [], from: p, to: q, h0: a.h, h1: b.h, max: Math.min(p.max, q.max, g < 0.35 ? 99 : 5.6 - 2.1 * g + (path.len > 6 ? 1.4 : 0)), hits: null, held: 0 };
    t.max = Math.max(1.7, t.max); this.tracks.set(k, t); (n.links ||= []); if (n.linkVer !== this.era) { n.links = []; n.linkVer = this.era; } n.links.push(t); for (const o of n.links) o.hits = null; return t;
  }
  hits(t) {
    if (t.hits) return t.hits; t.hits = []; const o = {}, pts = []; for (let u = 0; u <= t.len; u += 0.45) { t.path.at(u, o); pts.push([o.x, o.z]); }
    for (const q of t.n.links) { if (q === t || q.from === t.from) continue; let near = false; for (const [x, z] of pts) { if (q.path.near(x, z).d < 0.52) { near = true; break; } } if (near) t.hits.push(q); }
    return t.hits;
  }

  // ---- Finding the way --------------------------------------------------------------------------------------------------------
  /** Seconds from a place to every directed edge (the start of it), as a map "id+" / "id-" → [time, the one before].
   *  `foot`: for people on the pavement, who may walk against a road that's one way. */
  spread(e, s, foot = false) {
    const key = e.id + (foot ? "f" : ":") + Math.round(s / 9); let r = this.costs.get(key); if (r && this.time - r.at < 15) return r.m;
    const m = new Map(), done = new Set(), heap = [], push = (c, k, e2, dir, from) => { const o = m.get(k); if (o && o[0] <= c) return; m.set(k, [c, from, e2, dir]); let i = heap.length; heap.push([c, k, e2, dir]); while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
    const pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return t; };
    push(-s / e.k.speed, e.id + "+", e, 1, null); if (!e.k.oneway || foot) push(-(e.curve.len - s) / e.k.speed, e.id + "-", e, -1, null);
    while (heap.length) {
      const [c, k, e2, dir] = pop(); if (done.has(k)) continue; done.add(k); const n = this.net.nodes.get(dir > 0 ? e2.b : e2.a), t = c + e2.curve.len / e2.k.speed * (1 + this.jam(e2, dir)) + (n.edges.length > 2 && !n.main ? 1.2 : 0);
      for (const id of n.edges) { const f = this.net.edges.get(id), d = f.a === n.id ? 1 : -1, q = id + (d > 0 ? "+" : "-"); if (f === e2 ? n.edges.length !== 1 || e2.k.fast || (e2.k.oneway && !foot) : foot && !e2.k.fast && !f.k.fast ? false : !this.may(n, e2, f)) continue; if (f === e2) { push(t + 2, id + (dir > 0 ? "-" : "+"), f, -dir, k); continue; } if (!done.has(q)) push(t, q, f, d, k); }
    }
    this.costs.set(key, { at: this.time, m }); return m;
  }
  /** How much slower than free: 0 on an empty road. */
  jam(e, dir) { let n = 0, slow = 0; for (let i = 0; i < e.k.off.length; i++) { const t = this.tracks.get(e.id + (dir > 0 ? "+" : "-") + i); if (t) for (const v of t.list) { if (v.tram) continue; n++; if (v.v < 1) slow++; } } return Math.min(5, (slow * 2.6 + n * 0.4) / (e.curve.len * e.k.off.length) * 3); }
  time2(e, s, f, t) { const m = this.spread(e, s), k = f.k.speed, a = m.get(f.id + "+"), b = m.get(f.id + "-"); let r = Infinity; if (a && !(e === f && a[1] === null && t < s)) r = a[0] + t / k; if (b && !(e === f && b[1] === null && t > s)) r = Math.min(r, b[0] + (f.curve.len - t) / k); return r; }
  route(e, s, f, t, foot = false) {
    const m = this.spread(e, s, foot), k = f.k.speed, a = m.get(f.id + "+"), b = m.get(f.id + "-"); let best = null, r = Infinity;
    if (a && !(e === f && a[1] === null && t < s)) { r = a[0] + t / k; best = f.id + "+"; } if (b && !(e === f && b[1] === null && t > s) && b[0] + (f.curve.len - t) / k < r) best = f.id + "-"; if (!best) return null;
    const out = []; for (let q = best, i = 0; q && i < 400; i++) { const o = m.get(q); out.push([o[2], o[3]]); q = o[1]; } return out.reverse();
  }

  // ---- Driving -------------------------------------------------------------------------------------------------------------------
  /** A vehicle sets off from a place beside the road (`door`: { e, s, x, z, a }) to another one. */
  start(kind, from, to, more = {}) {
    const route = this.route(from.e, from.s, to.e, to.s); if (!route || (more.shy && route.some(([e, dir]) => this.jam(e, dir) > 1.3))) return null;   // shy: rather stays at home than joins a queue
    const v = { id: this.id++, kind, len: LEN[kind], route, i: 0, from, to, s: 0, v: 0, t: null, link: null, state: from.gate ? "enter" : "out", k: 0, wait: 0, x: from.x, z: from.z, h: 0, a: from.a, ...more }; this.list.push(v); return v;
  }
  /** Which lane to take on leg i of a route: on the inside for a turn to the left, on the outside for one to the right. */
  want(v, i) {
    const [e, dir] = v.route[i], n = e.k.off.length; if (n === 1) return 0; const nx = v.route[i + 1]; if (!nx) return 0;
    const o = e.curve.at(dir > 0 ? e.curve.len : 0), p = nx[0].curve.at(nx[1] > 0 ? Math.min(7, nx[0].curve.len) : Math.max(0, nx[0].curve.len - 7)), w = turnOf(Math.atan2(o.tz * dir, o.tx * dir), Math.atan2(p.z - o.z, p.x - o.x));
    if (nx[0].kind === "ramp") return 0; if (w > 0.45) return 0; if (w < -0.45) return n - 1; if (n > 2) { let best = 0, top = 1e9; for (let k = 0; k < n; k++) { const i = (v.id + k) % n, l = this.lane(e, dir, i).list.length; if (l < top) { top = l; best = i; } } return best; } const a = this.lane(e, dir, 0).list.length, b = this.lane(e, dir, 1).list.length; return a > b ? 1 : a < b ? 0 : v.id % 2;
  }
  goal(v) { const [e, dir] = v.route[v.route.length - 1]; return dir > 0 ? v.to.s - e.ta : e.curve.len - e.tb - v.to.s; }
  /** Room to come onto a lane at u, between those that are there. */
  gapAt(t, u, len) { for (const o of t.list) { if (o.s > u - len - 0.5 && o.s - o.len < u + 0.4) return false; if (o.s <= u - len && u - len - o.s < o.v * 0.9) return false; } return true; }
  join(t, v, u) { v.t = t; v.s = u; let i = 0; while (i < t.list.length && t.list[i].s > u) i++; t.list.splice(i, 0, v); this.live.add(t); }
  quit(v) { if (v.t) { const l = v.t.list, i = l.indexOf(v); if (i >= 0) l.splice(i, 1); } if (v.link) v.link.held = Math.max(0, v.link.held - 1); v.link = null; v.t = null; }

  /** Metro trains in the lanes, as things to keep behind: [{ lane, s (the front), len, v }]. Anew every step. */
  setTrams(list) {
    for (const g of this.trams) { const i = g.lane.list.indexOf(g); if (i >= 0) g.lane.list.splice(i, 1); } this.trams = list; for (const g of list) { g.tram = true; const L = g.lane.list; let i = 0; while (i < L.length && L[i].s > g.s) i++; L.splice(i, 0, g); this.live.add(g.lane); }
  }

  step(dt) {
    this.time += dt; this.lights(dt); this.outs.length = 0; const P = this.o ||= {}; let gone = false; for (const v of this.list) { v.x0 = v.x; v.z0 = v.z; v.a0 = v.a; v.h0 = v.h; }     // where it was: the view draws what lies between
    for (const v of this.list) {
      if (v.state === "drive") continue;
      if (v.state === "enter" || v.state === "out") {                     // backing out of the yard, or coming in from outside the map
        const [e, dir] = v.route[0], t = this.lane(e, dir, v.state === "enter" ? v.id % e.k.off.length : 0), u = clamp(dir > 0 ? v.from.s - e.ta : e.curve.len - e.tb - v.from.s, 0.05, t.len - 0.05);
        if (v.state === "enter") { if (this.gapAt(t, u, v.len)) { this.join(t, v, u); v.v = t.max * 0.8; v.state = "drive"; } else if ((v.wait += dt) > 20) { v.state = "gone"; gone = true; } continue; }
        if (!v.arc) { this.pose(t, u, P); v.arc = this.yard(v.from, P); v.k = 0; }
        if (v.k > 0) this.outs.push([t, u, v.len]); if (v.k === 0 && (!this.gapAt(t, u, v.len + 0.6) || (this.trams.length && t.list.some((o) => o.tram && o.s <= u && u - o.s < 11)))) { if ((v.wait += dt) > 40) { v.state = "gone"; v.lost = true; gone = true; } continue; }
        v.k = Math.min(1, v.k + dt * 1.6 / v.arc.len * (0.35 + v.k)); v.arc.at(v.k * v.arc.len, P); v.x = P.x; v.z = P.z; v.a = Math.atan2(-P.tx, -P.tz); if (v.k >= 1) { this.join(t, v, u); v.v = 0; v.state = "drive"; v.wait = 0; v.arc = null; }
      } else if (v.state === "in") {
        v.k = Math.min(1, v.k + dt * 2.2 / v.arc.len * (1.15 - v.k)); v.arc.at(v.arc.len * (1 - v.k), P); v.x = P.x; v.z = P.z; v.a = Math.atan2(-P.tx, -P.tz); if (v.k >= 1) { v.state = "gone"; v.there = true; gone = true; }
      }
    }
    for (const t of [...this.live]) if (t.list.length) this.drive(t, dt, P); else this.live.delete(t);
    for (const v of this.list) if (v.state === "gone") gone = true;
    if (gone) { const out = this.list.filter((v) => v.state === "gone"); this.list = this.list.filter((v) => v.state !== "gone"); return out; } return [];
  }
  /** The way between a yard and the lane, from the yard's door (nose in, so it backs out). */
  yard(door, P) { return Curve.join([door.x, door.z], [-Math.sin(door.a), -Math.cos(door.a)], [P.x, P.z], [-P.tx, -P.tz], 0.4); }
  drive(t, dt, P) {
    const L = t.list; let ahead = null;
    for (let i = 0; i < L.length; i++) {
      const v = L[i]; if (v.tram || v.now === this.time) { ahead = v; continue; } v.now = this.time;
      // What's in front: the one ahead here, or on what comes next.
      let free = ahead ? ahead.s - ahead.len - GAP - v.s : 60, lead = ahead ? ahead.v : 99, top = t.max * (v.kind === "truck" ? 0.86 : 1) * (v.pace || 1);
      const last = !t.path && v.i === v.route.length - 1, end = t.len - v.s;
      if (last && !v.to.gate) { const g = this.goal(v) - v.s; if (g < 0.12) { this.pose(t, v.s, P); v.arc = this.yard(v.to, P); v.k = 0; v.state = "in"; this.quit(v); i--; continue; } if (g < free) { free = g; lead = 0.4; } }
      else if (last) { if (end < 0.3) { v.state = "gone"; v.there = true; this.quit(v); i--; continue; } }
      else {
        const next = t.path ? t.to : v.link || this.pickLink(v, t);
        if (!ahead) {
          const see = v.v * v.v / (2 * BRK) + 1.2;
          if (!t.path && !v.link && end < see + 0.8 && next) { if (this.open(v, next)) { v.link = next; next.held++; v.wait = 0; } }
          if (t.path || v.link) { const q = next.list[next.list.length - 1]; if (q) { const f = end + q.s - q.len - GAP; if (f < free) { free = f; lead = q.v; } } if (!t.path && end < 5) { const m = Math.sqrt(next.max * next.max + 2 * BRK * 0.6 * Math.max(0, end)); if (m < top) top = m; } }
          else if (end - 0.15 < free) { free = end - 0.15; lead = 0; }
        }
        if (t.path && next) { const m = Math.max(t.max, 0); if (m < top) top = m; }
      }
      for (const [u, c] of t.stops || []) { const g = u - 1.5 - v.s; if (g > -0.4 && (c.shut || (ahead && ahead.v < 0.6 && ahead.s - ahead.len < u + 1.4 + v.len)) && g < free) { free = Math.max(0, g); lead = 0; } }
      // Drive at what's safe: able to stop behind the one in front, however hard it brakes.
      const safe = free <= 0 ? 0 : Math.sqrt(lead * lead * 0.8 + 2 * BRK * 0.7 * free), go = Math.min(top, safe); v.v = v.v < go ? Math.min(go, v.v + ACC * dt * (v.kind === "truck" ? 0.6 : 1)) : Math.max(go, v.v - BRK * 2 * dt);
      v.s += Math.min(v.v * dt, Math.max(0, free)); if (v.v < 0.25) v.wait += dt; else v.wait = Math.max(0, v.wait - dt * 2);
      if (v.wait > 75) { v.state = "gone"; v.lost = true; this.towed = (this.towed || 0) + 1; this.quit(v); i--; continue; }     // hopelessly stuck: towed away
      if (v.s >= t.len - 0.02 && (t.path || v.link)) {
        const over = Math.max(0, v.s - t.len), to = t.path ? t.to : v.link; L.splice(i, 1); i--; if (t.path) { t.held = Math.max(0, t.held - 1); v.link = null; v.i++; } v.t = to; v.s = over; to.list.push(v); this.live.add(to); v.t = to; ahead = null; if (!t.path) v.link = to;
        this.pose(to, v.s, P); v.x = P.x; v.z = P.z; v.h = P.h; v.a = Math.atan2(P.tx, P.tz); continue;
      }
      this.pose(t, v.s, P); v.x = P.x; v.z = P.z; v.h = P.h; v.a = Math.atan2(P.tx, P.tz); ahead = v;
    }
  }
  pickLink(v, t) { if (v.pick && v.pick[0] === t) return v.pick[1]; const [e, dir] = v.route[v.i], [f, d2] = v.route[v.i + 1], n = this.net.nodes.get(dir > 0 ? e.b : e.a), l = this.link(n, t, this.lane(f, d2, this.want(v, v.i + 1))); v.pick = [t, l]; return l; }
  /** Junctions with an avenue have lights. Every arm gets its own green, so a turn to the left never waits for oncoming traffic. */
  lights(dt) {
    if (this.litVer !== this.net.ver) {
      this.litVer = this.net.ver; this.lit = []; for (const n of this.net.nodes.values()) {
        n.light = null; const A = n.arms; if (n.main || A.length < 3 || !A.some((r) => r.e.k.asph > 1) || A.some((r) => r.e.k.fast && r.e.kind !== "ramp")) continue; const of = new Map(); let k = 0;
        for (const r of A) of.set(r.e.id, k++);
        n.light = { of, n: k, now: 0, t: (n.id * 3) % 7, gap: 0 }; this.lit.push(n);
      }
    }
    for (const n of this.lit) { const L = n.light, m = this.shut.get(n.id); L.t += dt; if (L.gap > 0) { if ((L.gap -= dt) <= 0) L.t = 0; continue; } if (L.t < 2.5) continue; const wait = new Set(); for (const [id, g] of L.of) { const e = this.net.edges.get(id); if (!e) continue; for (let i = 0; i < e.k.off.length; i++) { const t = this.tracks.get(id + (e.b === n.id ? "+" : "-") + i), v = t && t.list[0]; if (v && t.len - v.s < 9 && !(m && v.pick && v.pick[0] === t && this.meets(v.pick[1], m))) wait.add(g); } } if (L.t > 7.5 || !wait.has(L.now)) for (let j = 1; j < L.n; j++) { const g = (L.now + j) % L.n; if (wait.has(g)) { L.now = g; L.gap = 0.8; break; } } }
  }
  /** Does this way over a junction meet the rails of metro line m? Who drives along beside a train needn't wait for it. */
  meets(l, m) {
    if (l.rails !== m.zones) {
      l.rails = m.zones; l.cuts = false; const o = {}, p = {}; for (const z of m.zones) if (z.id === l.n.id) for (let d = z.from - 1; d <= z.to + 1 && !l.cuts; d += 0.4) {
        m.track(d, p); for (let u = 0; u <= l.len; u += 0.3) { l.path.at(u, o); const a = Math.abs((o.x - p.x) * p.tz - (o.z - p.z) * p.tx), b = Math.abs((o.x - p.x) * p.tx + (o.z - p.z) * p.tz); if (b < 0.5 && a < p.off + 0.72) { l.cuts = true; break; } }
      }
    }
    return l.cuts;
  }
  /** Is the way over the junction free? Who has waited longest goes first. */
  open(v, l) {
    const m = this.shut.get(l.n.id); if (m && this.meets(l, m)) return false;   // a metro train is coming through
    const L = l.n.light; if (L && (L.gap > 0 || L.of.get(l.from.e.id) !== L.now)) return false;
    const q = l.to.list[l.to.list.length - 1]; if (q && q.s - q.len < v.len + 0.5 && q.v < 1.2) return false; if (l.held && l.to.len < 4) return false;
    const rails = this.keep.has(l.n.id); if (rails || (l.n.edges.length > 2 && !l.n.main)) {   // nobody drives onto a junction without room to drive off again, or one full street would lock the next. Where the metro crosses that goes for moving cars too
      let room = q ? q.s - q.len : l.to.len, n = 0; for (const o of l.n.links) if (o.to === l.to) n += o.held;
      if ((q || n) && (rails || (q && q.v < 2)) && room < (n + 1) * (v.len + 0.5)) return false;
    }
    for (const o of l.from.list.length ? l.n.links : []) if (o !== l && o.from === l.from && o.list.length && o.list[o.list.length - 1].s < o.list[o.list.length - 1].len + 0.3) return false;
    const h = this.hits(l); for (const o of h) if (o.held || o.list.length) return false;
    for (const o of h) { const w = o.from.list[0]; if (L && L.of.get(o.from.e.id) !== L.now) continue; if (w && w.wait > (L ? 7 : 4) && w.wait > v.wait + 1.5 && w.pick && w.pick[1] === o && o.from.len - w.s < 1.5) { const b = o.to.list[o.to.list.length - 1]; if (!b || b.s - b.len > w.len + 0.5) return false; } }
    return true;
  }
  /** After the roads changed: whoever still has a road under them goes on, by a new way. `doors` gives a place's door anew. */
  rehome(doors) {
    const keep = []; for (const v of this.list) { if (v.state === "in") { keep.push(v); continue; } const to = doors(v.to); if (!to) { v.lost = true; keep.gone = (keep.gone || []).concat(v); continue; } v.to = to; v.pick = null; v.link = null; v.arc = null;
      if (v.state !== "drive") { const f = doors(v.from), r = f && ((v.route.length > 1 && v.route[0][0] === f.e && this.rest(v.route, 0, to)) || this.route(f.e, f.s, to.e, to.s)); if (r) { v.from = f; v.route = r; v.i = 0; v.k = 0; keep.push(v); } else keep.gone = (keep.gone || []).concat(v); continue; }
      let best = null; for (const e of this.net.edges.values()) { const c = e.curve; if (v.x < c.x0 - 3 || v.x > c.x1 + 3 || v.z < c.z0 - 3 || v.z > c.z1 + 3) continue; const q = c.near(v.x, v.z); if (q.d < 2.2 && Math.abs(this.net.h(e, q.s) - v.h) < 1.2 && (!best || q.d < best.d)) best = { e, ...q }; }
      const r = best && this.go(best.e, best.s, v, to); if (r) keep.push(v); else { v.lost = true; keep.gone = (keep.gone || []).concat(v); } }
    const gone = keep.gone || []; this.list = [...keep]; return gone;
  }
  /** What's left of a route from its leg `i` on, when all of it is still there and still ends at `to`. */
  rest(route, i, to) { if (i < 0 || route[route.length - 1][0] !== to.e) return null; for (let k = i; k < route.length; k++) if (this.net.edges.get(route[k][0].id) !== route[k][0]) return null; return i ? route.slice(i) : route; }
  go(e, s, v, to) {
    const o = e.curve.at(s), dir = o.tx * Math.sin(v.a) + o.tz * Math.cos(v.a) >= 0 ? 1 : -1; let r = this.rest(v.route, v.route.findIndex((q, k) => k >= v.i && q[0] === e && q[1] === dir), to); if (!r || r.length === 1) r = this.route(e, s, to.e, to.s); if (!r) return false; v.route = r; v.i = 0; const d = r[0][1]; if (d !== dir) v.v = 0;
    const t = this.lane(e, d, Math.min(this.want(v, 0), e.k.off.length - 1)), u = clamp(d > 0 ? s - e.ta : e.curve.len - e.tb - s, 0, t.len - 0.05); if (r.length === 1 && !to.gate && this.goal(v) < u) return false; this.join(t, v, u); return true;
  }
}
