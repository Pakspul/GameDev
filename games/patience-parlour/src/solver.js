// One solver for every variant: a depth-first search over the variant's own candidate moves, best first,
// with a set of positions already seen and a budget of positions. It knows every card, also the ones face
// down and in the stock, so "solved" means: this deal can be won. A person doesn't see the hidden cards, so
// it can still be lost; but never because it was lost from the start.
//
// A variant gives (see variants/*.js):
//   clone(s), apply(s, m)   copy a state; play a move on it
//   next(s)                 the moves worth trying, best first (fewer than the rules allow: pointless ones are left out)
//   safe(s)                 a move that never hurts (an ace to its foundation), played at once, or null
//   key(s)                  a string that is the same for positions that play the same
//   won(s)
//   h(s)?                   if given: how far from won a position looks. Then the search is best first over every
//                           open position (a heap) instead of depth first; FreeCell needs that.
//
// Used offline to pick the deals (scripts/patience-deals.mjs), in the tests, and in the game for hints, with
// a small budget. FROZEN for the deals: the deal list in deals.js holds which seeds this solver won.

/** Play every safe move. Returns them. */
export function settle(V, s) {
  const out = [];
  for (let m = V.safe(s); m; m = V.safe(s)) { V.apply(s, m); out.push(m); }
  return out;
}

/** Search from `s0`. Returns { ok, nodes, moves } with the whole winning line when ok (safe moves included). */
export function solve(V, s0, budget = 100000) {
  if (V.h) return bestFirst(V, s0, budget);
  const root = V.clone(s0);
  const first = settle(V, root);
  if (V.won(root)) return { ok: true, nodes: 0, moves: first };
  const seen = new Set([V.key(root)]);
  const stack = [{ s: root, ms: V.next(root), i: 0, via: null, autos: first }];
  let nodes = 0;
  while (stack.length) {
    const fr = stack[stack.length - 1];
    if (fr.i >= fr.ms.length) { stack.pop(); continue; }
    const m = fr.ms[fr.i++];
    const c = V.clone(fr.s);
    V.apply(c, m);
    const autos = settle(V, c);
    const k = V.key(c);
    if (seen.has(k)) continue;
    seen.add(k);
    if (V.won(c)) {
      const line = [];
      for (const f of stack) { if (f.via) line.push(f.via); line.push(...f.autos); }
      line.push(m, ...autos);
      return { ok: true, nodes, moves: line };
    }
    if (++nodes >= budget) return { ok: false, nodes, moves: null };
    stack.push({ s: c, ms: V.next(c), i: 0, via: m, autos });
  }
  return { ok: false, nodes, moves: null, exhausted: true };
}

/** Best first: always expand the open position that looks closest to won (V.h), ties to the shallower. */
function bestFirst(V, s0, budget) {
  const root = V.clone(s0);
  const first = settle(V, root);
  if (V.won(root)) return { ok: true, nodes: 0, moves: first };
  const seen = new Set([V.key(root)]);
  const heap = new Heap();
  heap.push({ s: root, up: null, via: null, autos: first, g: 0 }, V.h(root));
  let nodes = 0;
  while (heap.size) {
    const n = heap.pop();
    const s = n.s;
    n.s = null; // only the path is kept once a position is expanded
    for (const m of V.next(s)) {
      const c = V.clone(s);
      V.apply(c, m);
      const autos = settle(V, c);
      const k = V.key(c);
      if (seen.has(k)) continue;
      seen.add(k);
      const child = { s: c, up: n, via: m, autos, g: n.g + 1 };
      if (V.won(c)) {
        const parts = [];
        for (let x = child; x; x = x.up) parts.push(x.via ? [x.via, ...x.autos] : x.autos);
        return { ok: true, nodes, moves: parts.reverse().flat() };
      }
      if (++nodes >= budget) return { ok: false, nodes, moves: null };
      heap.push(child, V.h(c) + child.g * 0.02);
    }
  }
  return { ok: false, nodes, moves: null, exhausted: true };
}

/** A binary min-heap; ties come out first in, first out, so the search is the same on every device. */
class Heap {
  constructor() { this.a = []; this.n = 0; }
  get size() { return this.a.length; }
  less(i, j) { const x = this.a[i], y = this.a[j]; return x.p < y.p || (x.p === y.p && x.k < y.k); }
  swap(i, j) { const t = this.a[i]; this.a[i] = this.a[j]; this.a[j] = t; }
  push(v, p) {
    const a = this.a;
    a.push({ v, p, k: this.n++ });
    for (let i = a.length - 1; i > 0;) { const u = (i - 1) >> 1; if (!this.less(i, u)) break; this.swap(i, u); i = u; }
  }
  pop() {
    const a = this.a, top = a[0], last = a.pop();
    if (a.length) {
      a[0] = last;
      for (let i = 0; ;) {
        const l = 2 * i + 1, r = l + 1;
        let m = i;
        if (l < a.length && this.less(l, m)) m = l;
        if (r < a.length && this.less(r, m)) m = r;
        if (m === i) break;
        this.swap(i, m); i = m;
      }
    }
    return top.v;
  }
}
