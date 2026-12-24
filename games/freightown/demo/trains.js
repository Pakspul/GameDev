// Freightown demo: trains that run by themselves. Track is cut into blocks; a train holds the blocks it stands on and asks
// for those ahead, so trains follow each other and wait for each other. One sets off only when nobody comes the other way
// on a single track and there's a free track where it goes: extra tracks at a station really let more trains through.
// Track that's one way (`one`) is only passed from a to b. Track with a `pref` (1: from a to b, -1: back) is one of two side by side: trains keep to theirs unless it's the only way.
export const WAGON = 2.62, LOCO = 2.9, WAGONS = 4, LOAD = 6;      // lengths in units, wagons a train, loads a wagon
export const TRAIN = 2 * LOCO + WAGONS * WAGON;
const BLOCK = 24;

export class Trains {
  constructor(net) { this.net = net; this.list = []; this.held = new Map(); this.flow = new Map(); this.id = 1; this.time = 0; this.memo = new Map(); }
  reset() { this.memo.clear(); }
  smooth(n, e, f) { if (e === f) return false; const a = this.net.leave(e, n), b = this.net.leave(f, n); return a[0] * b[0] + a[1] * b[1] < -0.75; }
  /** The way from an end (node) of a station, over track, to another station: { legs: [[edge, dir], …], track, len }. Prefers track nobody comes towards you on. */
  way(from, to, me = null) {
    const best = new Map(), open = [], push = (c, e, dir, prev) => { const k = e.id + (dir > 0 ? "+" : "-"), o = best.get(k); if (o && o.c <= c) return; const q = { c, e, dir, prev, k }; best.set(k, q); open.push(q); };
    const enter = (n, e, c, prev) => { for (const id of n.edges) { const f = this.net.edges.get(id); if (e && (f === e || !this.smooth(n, e, f))) continue; const dir = f.a === n.id ? 1 : -1; if ((f.one && dir < 0) || (f.own && f.own !== to.id)) continue; const w = me && this.flow.get(f.id), bad = w && [...w].some(([t, d]) => t !== me && d !== dir); push(c + f.curve.len * (bad ? 40 : f.pref && f.pref !== dir ? 1.7 : 1) + (f.own && this.taken(f, me) ? 400 : 0), f, dir, prev); } };
    const start = this.net.nodes.get(from.node); if (!start) return null; enter(start, this.net.edges.get(from.via), 0, null);
    while (open.length) {
      let i = 0; for (let k = 1; k < open.length; k++) if (open[k].c < open[i].c) i = k; const q = open.splice(i, 1)[0]; if (best.get(q.k) !== q) continue;
      if (q.e.own === to.id) { const legs = []; for (let p = q; p; p = p.prev) legs.push([p.e, p.dir]); return { legs: legs.reverse(), track: q.e, len: q.c }; }
      enter(this.net.nodes.get(q.dir > 0 ? q.e.b : q.e.a), q.e, q.c, q);
    }
    return null;
  }
  /** Units of track between two stations, or Infinity. */
  dist(a, b) { const k = a.id + ">" + b.id; let d = this.memo.get(k); if (d === undefined) { d = Infinity; for (const s of [a.in, a.out]) for (const via of a.tracks) { const w = this.way({ node: s, via: via.id }, b); if (w) d = Math.min(d, w.len); break; } this.memo.set(k, d); } return d; }
  taken(e, me) { return this.list.some((t) => t !== me && (t.track === e || t.dest === e)); }
  spots(st) { return st.tracks.filter((e) => !this.taken(e, null)); }

  /** A new train on a free track of a station. */
  add(st) { const e = this.spots(st)[0]; if (!e) return null; const l = e.curve.len, t = { id: this.id++, at: st.id, track: e, dest: null, to: null, trail: [[e, 1, 0]], head: l / 2 + TRAIN / 2, head0: l / 2 + TRAIN / 2, pax: !!st.pax, riders: [], v: 0, stop: 0, state: "stop", time: 0, cargo: Array.from({ length: WAGONS }, () => null), flip: false, keys: [] }; this.list.push(t); this.hold(t); return t; }
  remove(t) { this.list = this.list.filter((o) => o !== t); for (const k of t.keys) this.held.delete(k); for (const m of this.flow.values()) m.delete(t); }
  /** Where a place on the train's way is: d units along it. Fills o with x, z, h and the direction. */
  pos(t, d, o) { let q = t.trail[0]; for (const r of t.trail) { if (r[2] <= d) q = r; else break; } const [e, dir, at] = q, u = d - at, s = dir > 0 ? u : e.curve.len - u; e.curve.at(s, o); if (dir < 0) { o.tx = -o.tx; o.tz = -o.tz; } o.h = this.net.h(e, s); return o; }
  end(t) { const q = t.trail[t.trail.length - 1]; return q[2] + q[0].curve.len; }
  /** What a train asks for between two places on its way: pieces of track, and the switches between them. */
  keysFor(t, a, b) {
    const out = []; for (const [e, dir, at] of t.trail) { const l = e.curve.len; if (at + l < a || at > b) continue; const n = Math.max(1, Math.round(l / BLOCK)), w = l / n; for (let k = 0; k < n; k++) if (at + k * w <= b && at + (k + 1) * w >= a) out.push("e" + e.id + ":" + (dir > 0 ? k : n - 1 - k)); if (at + l >= a && at + l <= b) out.push("n" + (dir > 0 ? e.b : e.a)); if (at >= a) out.push("n" + (dir > 0 ? e.a : e.b)); }
    return out;
  }
  hold(t, ahead = 0) { for (const k of t.keys) if (this.held.get(k) === t) this.held.delete(k); t.keys = this.keysFor(t, t.head - TRAIN - 0.3, t.head + 0.3 + ahead); for (const k of t.keys) if (!this.held.has(k)) this.held.set(k, t); }
  /** Sends a train that stands at `st` to station `to`. False when it has to wait. */
  go(t, st, to) {
    let pick = null; for (const [node, back] of [[st.out, false], [st.in, true]]) { const w = this.way({ node, via: t.track.id }, to, t); if (w && (!pick || w.len < pick.w.len)) pick = { w, back }; }
    if (!pick || this.taken(pick.w.track, t)) return false;
    for (const [e, dir] of pick.w.legs) { if (e.own) continue; const m = this.flow.get(e.id); if (m) for (const [o, d] of m) if (o !== t && d !== dir) return false; }
    // Facing the other way: the engine at the other end takes over.
    const facing = t.trail[t.trail.length - 1][1] > 0; if (facing === pick.back) { const l = t.track.curve.len, s = t.head - t.trail[t.trail.length - 1][2]; t.trail = [[t.track, facing ? -1 : 1, 0]]; t.head = l - s + TRAIN; t.flip = !t.flip; } else { const q = t.trail[t.trail.length - 1]; t.head -= q[2]; t.trail = [[q[0], q[1], 0]]; } t.head0 = t.head;
    let at = t.track.curve.len; for (const [e, dir] of pick.w.legs) { t.trail.push([e, dir, at]); at += e.curve.len; if (!e.own) { if (!this.flow.has(e.id)) this.flow.set(e.id, new Map()); this.flow.get(e.id).set(t, dir); } }
    const l = pick.w.track.curve.len; t.stop = at - l + l / 2 + TRAIN / 2; t.dest = pick.w.track; t.to = to.id; t.from = st.id; t.state = "run"; t.v = 0; this.hold(t); return true;
  }
  /** Moves them. Gives back those that arrived. */
  step(dt) {
    this.time += dt; const here = [];
    for (const t of this.list) {
      t.head0 = t.head; if (t.state !== "run") { t.time += dt; continue; }
      const A = 1.5, look = t.v * t.v / (2 * A) + 1.5; let free = t.stop - t.head;
      // The furthest place it may go: up to the first block somebody else has.
      const to = Math.min(t.stop, t.head + look + 9); let far = to; for (const [e, dir, at] of t.trail) { const l = e.curve.len; if (at + l < t.head || at > to) continue; const n = Math.max(1, Math.round(l / BLOCK)), w = l / n; if (at >= t.head) { const o = this.held.get("n" + (dir > 0 ? e.a : e.b)); if (o && o !== t) { far = Math.min(far, at - 1.5); break; } } for (let k = 0; k < n; k++) { const s = at + k * w; if (s + w < t.head || s > to) continue; const o = this.held.get("e" + e.id + ":" + (dir > 0 ? k : n - 1 - k)); if (o && o !== t) { far = Math.min(far, s - 1.5); break; } } if (far < to) break; }
      if (far < to) free = Math.min(free, Math.max(0, far - t.head));
      this.o ||= {}; this.pos(t, t.head, this.o); let top = 14; const near = t.trail.find((q) => t.head < q[2] + q[0].curve.len); if (near && near[0].own) top = 5; if (this.end(t) - t.head < 30 && t.dest) top = Math.min(top, 7);
      const go = Math.min(top, Math.sqrt(2 * A * Math.max(0, free)) + 0.04); t.v = t.v < go ? Math.min(go, t.v + A * dt) : Math.max(go, t.v - A * 2.5 * dt); t.head = Math.min(t.stop, t.head + Math.min(t.v * dt, Math.max(0, free)));
      this.hold(t, Math.max(0, Math.min(far, to) - t.head - 0.6)); const tail = t.head - TRAIN; for (const [e, , at] of t.trail) if (at + e.curve.len < tail) { const m = this.flow.get(e.id); if (m) m.delete(t); }
      while (t.trail.length > 1 && t.trail[1][2] < tail - 4) t.trail.shift();
      t.wait = t.v < 0.1 ? (t.wait || 0) + dt : 0;
      if (t.stop - t.head < 0.05) { t.state = "stop"; t.time = 0; t.v = 0; t.track = t.dest; t.dest = null; t.at = t.to; t.to = null; for (const m of this.flow.values()) m.delete(t); this.hold(t); here.push(t); }
    }
    return here;
  }
}
