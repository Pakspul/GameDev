// The rules of Wildpost, without a browser. A game is a seed, its settings and a list of moves; playing the list
// again gives the same game, which is how it's saved and how a move is taken back.
//
// Every move goes through act(); it returns what happened, for the screen to show. Moves:
//   { do: "go", cards, path }     pull along a path; the cards' strength you don't use stays until your turn ends
//   { do: "fly", card, to }       the eagle carries you
//   { do: "forage", cards }       berries instead of strength
//   { do: "clever", card }        magpie, owl: draw (and a rest)
//   { do: "join", slot }          let an animal join, once per turn; it goes to your resting pile
//   { do: "rest", card }          send an animal home for good, for one rest
//   { do: "open", n }             use the nth parcel you carry
//   { do: "end", swap }           end your turn; swap: the cards you'd rather put away than keep
import { CONFIG as C, ANIMALS, START, PARCELS, WEATHER } from "./config.js";
import { makeMap, spread, dist } from "./map.js";
import { rng, hash32 } from "./rng.js";

const POOL = ["m", "w", "a", "r", "y"];
export const empty = () => ({ m: 0, w: 0, a: 0, r: 0, y: 0 });
export const total = (p) => p.m + p.w + p.a + p.r + p.y;
export const pulls = (kind) => !!ANIMALS[kind].pull;

export class Game {
  /** o: { tiles, rivals, level } */
  constructor(seed, o) {
    this.seed = seed >>> 0;
    this.o = { tiles: o.tiles, rivals: o.rivals, level: o.level };
    this.map = makeMap(this.seed, o.tiles);
    this.reset();
  }
  reset() {
    const n = this.o.rivals + 1;
    this.R = rng(hash32("wildpost game", this.seed));
    this.log = [];
    this.shown = false;
    this.trod = new Uint8Array(this.map.cells.length);
    this.boxes = new Map(this.map.cells.flatMap((c, i) => (c.box ? [[i, c.box]] : [])));
    // The camp: every animal shuffled into one line. What nobody wants walks on, and comes round again later.
    this.herd = this.shuffle(Object.entries(ANIMALS).flatMap(([k, a]) => Array(a.n || 0).fill(k)));
    this.camp = this.herd.splice(0, C.camp);
    this.round = 1;
    this.weather = "clear";
    this.next = this.forecast();
    this.winner = -1;
    this.first = this.R.int(n);
    this.turn = this.first;
    let card = 0;
    this.players = Array.from({ length: n }, (_, i) => {
      const deck = this.shuffle(START.map((k) => ({ id: card++, k })));
      return { i, at: this.map.start[(i - this.first + n) % n], deck, hand: [], used: [], pile: [], pool: empty(), berries: 0, rests: 0, boxes: [], opened: 0, joined: false, there: 0 };
    });
    this.cards = card;
    for (const p of this.players) this.draw(p, C.hand);
    this.ahead = spread(this.map.cells, this.map.finish, (c) => (c.k === "x" ? Infinity : c.c)); // how far from the lighthouse
  }
  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = this.R.int(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  forecast() { const w = {}; for (const k in WEATHER) if (k !== this.weather || k === "clear") w[k] = WEATHER[k].n; return this.R.weighted(w); }

  get me() { return this.players[this.turn]; }
  get over() { return this.winner >= 0; }
  whole(p) { return p.deck.length + p.hand.length + p.used.length + p.pile.length; }
  draw(p, n) {
    const got = [];
    while (got.length < n) {
      if (!p.deck.length) { if (!p.pile.length) break; p.deck = this.shuffle(p.pile); p.pile = []; }
      const c = p.deck.pop(); p.hand.push(c); got.push(c);
    }
    return got;
  }

  /** What a spot costs now, and which strength it takes ("m": any). */
  cost(i, weather = this.weather) {
    const c = this.map.cells[i];
    if (c.k === "x") return null;
    if ("mhsf".includes(c.k) || (weather === "frost" && c.k === "a")) return { k: "m", c: 1 };
    return { k: c.k, c: Math.max(1, c.c - this.trod[i]) + (WEATHER[weather].more === c.k ? 1 : 0) };
  }
  taken(i) { return this.players.some((p) => p.at === i && !p.there); }

  /** Everywhere you can get with this strength: Map(spot -> { path, pool }), keeping the most strength over. */
  reach(p, pool, only = null) {
    const best = new Map(), seen = new Set(), queue = [{ at: p.at, pool, path: [] }];
    for (let h = 0; h < queue.length; h++) {
      const s = queue[h];
      for (const j of this.map.cells[s.at].next) {
        if (only ? only[s.path.length] !== j : j === p.at || this.taken(j)) continue;
        if (only && this.taken(j)) continue;
        const need = this.cost(j);
        if (!need) continue;
        for (const q of pay(s.pool, need)) {
          const key = `${j}|${only ? s.path.length : 0}|${q.m},${q.w},${q.a},${q.r},${q.y}`;
          if (seen.has(key)) continue;
          seen.add(key);
          const path = [...s.path, j], old = best.get(j), left = total(q);
          if (!old || left > total(old.pool) || (left === total(old.pool) && worth(q) > worth(old.pool))) best.set(j, { path, pool: q });
          if (this.map.cells[j].k !== "f") queue.push({ at: j, pool: q, path });
        }
      }
    }
    return best;
  }
  /** Your strength when these cards help too. */
  strength(p, cards) { const q = { ...p.pool }; for (const c of cards) for (const k in ANIMALS[c.k].pull) q[k] += ANIMALS[c.k].pull[k]; return q; }
  /** For every spot you can reach with these cards: the fewest that get you there. Map(spot -> { cards, path }) */
  plans(p, cards = p.hand) {
    const able = cards.filter((c) => pulls(c.k)), out = new Map(), done = new Set(), n = Math.min(able.length, 9);
    for (let bits = 0; bits < 1 << n; bits++) {
      const set = able.filter((_, i) => bits >> i & 1), kinds = set.map((c) => c.k).sort().join();
      if (done.has(kinds)) continue;
      done.add(kinds);
      const price = set.reduce((s, c) => { const a = ANIMALS[c.k]; return s + 1 + Object.values(a.pull)[0] * (a.pull.y ? 0.9 : 0.6) + a.b * 0.15; }, 0);
      for (const [i, r] of this.reach(p, this.strength(p, set))) {
        const score = price - total(r.pool) * 0.3;
        if (!out.has(i) || score < out.get(i).score - 1e-9) out.set(i, { cards: set.map((c) => c.id), path: r.path, score });
      }
    }
    return out;
  }
  /** Where the eagle can put you down. */
  flights(p) {
    const here = this.map.cells[p.at];
    return this.map.cells.flatMap((c, i) => (i !== p.at && c.k !== "x" && !this.taken(i) && dist(c, here) <= ANIMALS.eagle.fly ? [i] : []));
  }
  /** What an animal in the camp costs: the one about to leave is a berry cheaper. */
  price(slot) { return Math.max(1, ANIMALS[this.camp[slot]].cost - (slot === 0 ? 1 : 0)); }

  /** Do a move. Returns { by, ...move, ...what happened }, or null when it isn't allowed. */
  act(m) {
    if (this.over || !m) return null;
    const p = this.me, held = (ids) => { const cs = ids.map((id) => p.hand.find((c) => c.id === id)); return cs.every(Boolean) && new Set(ids).size === ids.length ? cs : null; };
    const use = (cs) => { p.hand = p.hand.filter((c) => !cs.includes(c)); p.used.push(...cs); };
    const ev = { ...m, by: p.i, from: p.at };
    if (m.do === "go") {
      const cs = held(m.cards);
      if (!cs || !cs.every((c) => pulls(c.k)) || !m.path.length) return null;
      const to = this.reach(p, this.strength(p, cs), m.path).get(m.path[m.path.length - 1]);
      if (!to || to.path.length !== m.path.length) return null;
      use(cs); p.pool = to.pool;
      ev.kinds = cs.map((c) => c.k);
      ev.found = m.path.flatMap((i) => this.step(p, i));
    } else if (m.do === "fly") {
      const cs = held([m.card]);
      if (!cs || !ANIMALS[cs[0].k].fly || !this.flights(p).includes(m.to)) return null;
      if (this.whole(p) > C.smallest) p.hand = p.hand.filter((c) => c !== cs[0]); else use(cs);
      ev.found = this.step(p, m.to);
    } else if (m.do === "forage") {
      const cs = held(m.cards);
      if (!cs || !cs.length) return null;
      use(cs);
      ev.kinds = cs.map((c) => c.k);
      ev.berries = cs.reduce((s, c) => s + this.berriesOf(c.k), 0);
      p.berries += ev.berries;
    } else if (m.do === "clever") {
      const cs = held([m.card]);
      if (!cs || !ANIMALS[cs[0].k].draw) return null;
      use(cs);
      const a = ANIMALS[cs[0].k];
      ev.kind = cs[0].k; ev.drew = this.draw(p, a.draw).length; p.rests += a.rest || 0;
    } else if (m.do === "join") {
      const k = this.camp[m.slot];
      if (!k || p.joined || p.berries < this.price(m.slot)) return null;
      ev.kind = k;
      p.berries -= this.price(m.slot); p.joined = true;
      p.pile.push({ id: this.cards++, k });
      this.camp.splice(m.slot, 1); // the next one turns up when your turn is over
    } else if (m.do === "rest") {
      const cs = held([m.card]);
      if (!cs || !p.rests || this.whole(p) <= C.smallest) return null;
      p.rests--; p.hand = p.hand.filter((c) => c !== cs[0]);
      ev.kind = cs[0].k;
    } else if (m.do === "open") {
      const box = p.boxes[m.n], what = PARCELS[box];
      if (!what) return null;
      p.boxes.splice(m.n, 1);
      ev.box = box;
      p.berries += what.b || 0; p.pool.y += what.y || 0; p.rests += what.rest || 0;
      if (what.draw) ev.drew = this.draw(p, what.draw).length;
    } else if (m.do === "end") {
      const cs = held(m.swap || []);
      if (!cs) return null;
      this.finishTurn(p, cs, ev);
    } else return null;
    this.log.push(m);
    this.shown = !!ev.drew;
    if (p.there === this.round && m.do !== "end" && !this.over) { const end = { do: "end", swap: [] }; this.finishTurn(p, [], ev); this.log.push(end); ev.ended = true; }
    return ev;
  }
  berriesOf(k) { return ANIMALS[k].b + (this.weather === "sun" ? 1 : 0); }
  /** Set foot on a spot: a trail for whoever comes after, a hut, a parcel, or the lighthouse. */
  step(p, i) {
    const c = this.map.cells[i], found = [];
    p.at = i; this.trod[i] = 1;
    if (c.k === "h" && !(p.huts ??= []).includes(i)) { p.huts.push(i); p.rests++; found.push("hut"); }
    if (this.boxes.has(i)) { p.boxes.push(this.boxes.get(i)); p.opened++; found.push(this.boxes.get(i)); this.boxes.delete(i); }
    if (c.k === "f") { p.there = this.round; found.push("there"); }
    return found;
  }
  finishTurn(p, swap, ev) {
    p.pile.push(...p.used, ...swap); p.used = [];
    p.hand = p.hand.filter((c) => !swap.includes(c));
    p.pool = empty(); p.berries = Math.min(p.berries, C.pouch); p.joined = false;
    ev.drew = this.draw(p, C.hand - p.hand.length).length;
    while (this.camp.length < C.camp && this.herd.length) this.camp.push(this.herd.shift());
    this.turn = (this.turn + 1) % this.players.length;
    if (this.turn !== this.first) return;
    // Everybody has had as many turns: is somebody there? Then it's over.
    if (this.players.some((q) => q.there) || this.round >= C.rounds) { this.winner = this.ranking()[0].i; ev.over = true; return; }
    this.round++;
    ev.round = this.round;
    ev.left = this.camp.shift(); this.herd.push(ev.left); this.camp.push(this.herd.shift());
    if ((this.round - 1) % C.weatherEvery === 0) { this.weather = this.next; this.next = this.forecast(); ev.weather = this.weather; }
  }
  /** First to last: there or closest, then the most parcels found, then who had to go later in the round. */
  ranking() {
    const late = (p) => (p.i - this.first + this.players.length) % this.players.length;
    const far = (p) => (p.there ? 0 : this.ahead[p.at]);
    return this.players.slice().sort((a, b) => far(a) - far(b) || b.opened - a.opened || late(b) - late(a));
  }

  toJSON() { return { v: 1, seed: this.seed, o: this.o, log: this.log }; }
  static load(s) {
    try {
      if (!s || s.v !== 1) return null;
      const g = new Game(s.seed, s.o);
      return g.replay(s.log) ? g : null;
    } catch (e) { return null; }
  }
  /** Start over and do these moves again. An "end" the rules added themselves (at the lighthouse) is skipped. */
  replay(log) {
    this.reset();
    for (let i = 0; i < log.length; i++) { const e = this.act(log[i]); if (!e) return false; if (e.ended) i++; }
    return true;
  }
  /** Can the last move be taken back? Not once it showed you something new: a card drawn. */
  get canUndo() { const m = this.log[this.log.length - 1]; return !this.over && !!m && m.do !== "end" && !this.shown; }
  undo() { if (!this.canUndo) return false; return this.replay(this.log.slice(0, -1)); }
}
/** Which strength is handier to have over: any kind before one kind before meadows only. */
const worth = (q) => q.y * 3 + q.w + q.a + q.r - q.m;

/** Every way to pay for a spot: its own kind first, then any-kind; a meadow takes whatever you like. */
function pay(p, need) {
  if (need.k === "m") {
    if (p.m) return [{ ...p, m: p.m - 1 }];
    return POOL.filter((k) => p[k] > 0).map((k) => ({ ...p, [k]: p[k] - 1 }));
  }
  const own = Math.min(p[need.k], need.c), rest = need.c - own;
  return rest > p.y ? [] : [{ ...p, [need.k]: p[need.k] - own, y: p.y - rest }];
}
