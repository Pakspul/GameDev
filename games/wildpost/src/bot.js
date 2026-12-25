// The computer players. They play by the same rules and see what you could see: the map, the weather and the camp,
// never your hand or the order of anybody's cards.
//
// Everything is weighed in turns: how many turns from here to the lighthouse with this team (far()). A step is
// worth the turns it saves, an animal the turns it would save from now on, a parcel or a hut a fixed bit.
import { CONFIG as C, ANIMALS, BOTS, KINDS } from "./config.js";
import { total, pulls } from "./core.js";
import { spread } from "./map.js";
import { rng, hash32 } from "./rng.js";

/** What a team can do in a turn, on average: per kind, over meadows, and berries. */
function able(kinds) {
  const a = { w: 0, a: 0, r: 0, m: 0 }, n = C.hand / Math.max(kinds.length, C.hand);
  for (const k of kinds) {
    const { pull, draw } = ANIMALS[k];
    if (pull) { const v = Object.values(pull)[0]; a.m += v; if (pull.y) for (const t of KINDS) a[t] += v; else if (!pull.m) a[Object.keys(pull)[0]] += v; }
    if (draw) { const more = draw * 0.8; a.m += more; for (const t of KINDS) a[t] += more * 0.4; }
  }
  for (const t in a) a[t] = a[t] * n + 0.35;
  return a;
}
/** Turns from every spot to the lighthouse with these animals. */
function far(g, kinds) {
  const a = able(kinds);
  return spread(g.map.cells, g.map.finish, (c) => (c.k === "x" ? Infinity : "mhsf".includes(c.k) ? 1 / a.m : c.c / (a[c.k] * 0.75 + a.m * 0.1)));
}
const team = (p) => [...p.deck, ...p.hand, ...p.used, ...p.pile].map((c) => c.k);

/** The next move of whoever's turn it is. */
export function think(g) {
  const p = g.me, B = BOTS[g.o.level], R = rng(hash32("wildpost bot", g.seed, g.log.length)), slip = () => (R.float() - 0.5) * 2 * B.slip;
  const kinds = team(p), D = far(g, kinds), here = D[p.at], room = g.whole(p) > C.smallest;
  // spread() counts the spot you arrive on from the lighthouse's side, so D is the same for everyone standing there.

  // First what gives more to choose from.
  const clever = p.hand.find((c) => ANIMALS[c.k].draw);
  if (clever) return { do: "clever", card: clever.id };
  const whistle = p.boxes.indexOf("whistle");
  if (whistle >= 0 && (B.clever ? p.hand.length <= 3 || here < 1.5 : true)) return { do: "open", n: whistle };
  const leave = p.boxes.indexOf("leave");
  if (leave >= 0 && room) return { do: "open", n: leave };
  if (p.rests && room && p.hand.length) {
    // Send home whoever the team is best off without.
    let best = null;
    for (const c of p.hand) {
      const rest = kinds.slice(); rest.splice(rest.indexOf(c.k), 1);
      const gain = here - far(g, rest)[p.at];
      if (gain > (best ? best.gain : 0.02)) best = { gain, id: c.id };
    }
    if (best && here > 1) return { do: "rest", card: best.id };
  }

  // Who could join, and what each is worth.
  const wish = p.joined || here < 1.6 ? [] : g.camp.map((k, slot) => ({ slot, price: g.price(slot), gain: ANIMALS[k].fly ? Math.min(1.1, here * 0.2) : (here - far(g, [...kinds, k])[p.at]) * 0.85 + (ANIMALS[k].b - 1) * 0.06 * here * 0.5 }))
    .map((w) => ({ ...w, gain: w.gain * B.buys + slip() * 0.4 })).filter((w) => w.gain > 0.08);
  const buy = (berries) => wish.reduce((b, w) => (w.price <= berries && (!b || w.gain > b.gain) ? w : b), null);
  const now = buy(p.berries), jam = p.boxes.indexOf("jam");

  // Every way to split the hand: pull, forage or keep. The best total wins.
  const spots = (r) => { let v = 0; for (const i of r.path) { if (g.boxes.has(i)) v += 0.35; if (g.map.cells[i].k === "h" && room && !(p.huts || []).includes(i)) v += 0.3; } return v; };
  const n = Math.min(p.hand.length, 7), hand = p.hand.slice(0, n), pullers = hand.map((c) => pulls(c.k)), cache = new Map();
  const move = (bits) => {
    if (cache.has(bits)) return cache.get(bits);
    let best = { v: 0, path: null };
    for (const [i, r] of g.reach(p, g.strength(p, hand.filter((_, k) => bits >> k & 1)))) {
      const v = here - D[i] + spots(r) + (g.map.cells[i].k === "f" ? 3 : 0) + slip() * 0.5;
      if (v > best.v) best = { v, path: r.path };
    }
    cache.set(bits, best);
    return best;
  };
  let top = { v: -1, go: 0, eat: 0 };
  const extra = jam >= 0 ? 3 : 0;
  for (let go = 0; go < 1 << n; go++) {
    if (hand.some((_, k) => go >> k & 1 && !pullers[k])) continue;
    const m = move(go);
    if (go && !m.path) continue;
    let eat = 0, berries = p.berries + extra;
    // The rest forages, except the eagle: that one is worth waiting for.
    hand.forEach((c, k) => { if (!(go >> k & 1) && !ANIMALS[c.k].fly) { eat |= 1 << k; berries += g.berriesOf(c.k); } });
    const w = buy(berries), v = m.v + (w ? w.gain : 0) + Math.min(C.pouch, berries - (w ? w.price : 0)) * 0.03;
    if (v > top.v + 1e-9) top = { v, go, eat: w ? eat : 0, path: m.path, w };
  }
  const ids = (bits) => hand.filter((_, k) => bits >> k & 1).map((c) => c.id);
  if (top.go) return { do: "go", cards: ids(top.go), path: top.path };
  // Strength left over that still gets you further.
  if (total(p.pool) && move(0).path) return { do: "go", cards: [], path: move(0).path };
  const eagle = p.hand.find((c) => ANIMALS[c.k].fly);
  if (eagle) {
    const to = g.flights(p).reduce((b, i) => (b < 0 || D[i] < D[b] ? i : b), -1);
    if (to >= 0 && here - D[to] > (here < 2 ? 0.2 : 0.7)) return { do: "fly", card: eagle.id, to };
  }
  const rope = p.boxes.indexOf("rope");
  if (rope >= 0) {
    let gain = 0;
    for (const [i] of g.reach(p, { ...p.pool, y: p.pool.y + 2 })) gain = Math.max(gain, here - D[i]);
    if (gain > 0.45 || (here < 1 && gain > 0)) return { do: "open", n: rope };
  }
  if (now && !top.eat) return { do: "join", slot: now.slot };
  if (top.w && jam >= 0 && top.w.price > p.berries) return { do: "open", n: jam };
  if (top.eat) {
    // Only as many as it takes; what's over goes in the pouch.
    let need = top.w.price - p.berries;
    if (need <= 0) return { do: "join", slot: top.w.slot };
    const list = hand.filter((_, k) => top.eat >> k & 1).sort((a, b) => g.berriesOf(b.k) - g.berriesOf(a.k)), some = [];
    for (const c of list) if (need > 0) { some.push(c.id); need -= g.berriesOf(c.k); }
    return { do: "forage", cards: some };
  }
  return { do: "end", swap: p.hand.filter((c) => !ANIMALS[c.k].fly).map((c) => c.id) };
}

/** Play on by itself until it's over, or until this many moves. */
export function autoplay(g, moves = Infinity) {
  while (!g.over && g.log.length < moves) if (!g.act(think(g))) throw new Error("the autoplayer made a move that isn't allowed: " + JSON.stringify(think(g)));
  return g;
}
