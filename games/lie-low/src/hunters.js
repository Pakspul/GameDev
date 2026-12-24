// The hunters' heads: what they believe, and where they drive. They never cheat: these functions only get
// the clues that have reached the hunters, never the game, so a bluff works on them as it would on a person.
//
// They keep a chance for every town. Each slot that chance spreads over the roads (you may have moved),
// and each clue sharpens it. Clues arrive late, so the whole story is thought through again from the
// start every slot, with each clue at the moment it was about.
//
// A clue: { kind, town, t }. `t` is the slot after which you were in that town (−1: before the first slot).
//   card    your card was used there. Could be a trick: weighed against whether you can have been there.
//   camera  you boarded a train there; `stops` are the stations up to the one on your ticket.
//   friend  a watched friend had a visitor      tip   somebody thinks they saw you
//   fled    you got out of the back door there  empty a team searched the town and found nobody
import { CONFIG, partOf, NIGHT, PER_DAY } from "./config.js";
import { drive } from "./map.js";

const B = CONFIG.belief;
const norm = (b) => { let s = 0; for (const v of b) s += v; if (!(s > 0)) return b.fill(1 / b.length); for (let i = 0; i < b.length; i++) b[i] /= s; return b; };

/** Where they think you can be after slot t, from where you were before it. */
function spread(map, b, t) {
  const stay = partOf(t) === NIGHT ? B.stayNight : B.stay;
  const toCoast = t >= (CONFIG.days - 1) * PER_DAY - B.coastFrom;
  const out = new Array(b.length).fill(0);
  for (let i = 0; i < b.length; i++) {
    if (!b[i]) continue;
    const here = map.sea[i], next = map.next[i], w = (n) => (!toCoast ? 1 : map.sea[n] < here ? B.coast : here === 0 ? 0.3 : 1);
    let sum = 0;
    for (const n of next) sum += w(n);
    out[i] += b[i] * stay;
    for (const n of next) out[n] += b[i] * (1 - stay) * (w(n) / sum);
  }
  return out;
}

/** What they believe about where you are after slot `upto`, given the clues they have.
 *  Returns { b: chance per town, seen: [cards they saw through] }. */
export function believe(map, clues, upto) {
  let b = new Array(map.towns.length).fill(0);
  b[map.start] = 1; // everybody knows where you started
  const seen = [], open = [];
  const weigh = (town, k) => { b[town] *= k; norm(b); };
  const sure = (c) => {
    if (b[c.town] < 0.01) for (const o of open) seen.push(o); // so those cards can't have been you
    open.length = 0;
    b = b.map((v, i) => (i === c.town ? 1 : v / B.k.sure)); norm(b);
  };
  for (let t = -1; t <= upto; t++) {
    const now = clues.filter((c) => c.t === t), ride = clues.find((c) => c.kind === "camera" && c.t === t - 1);
    if (t >= 0) {
      if (ride) { // they saw you get on: you got off at one of the stops
        const stops = ride.stops, last = stops[stops.length - 1];
        const out = new Array(b.length).fill(0), away = spread(map, b.map((v, i) => (i === ride.town ? 0 : v)), t);
        for (const s of stops) out[s] += b[ride.town] * (stops.length === 1 ? 1 : s === last ? B.ticket : (1 - B.ticket) / (stops.length - 1));
        b = out.map((v, i) => v + away[i]);
      } else b = spread(map, b, t);
    }
    for (const c of now) if (c.kind === "fled") { sure(c); b = b.map((_, i) => (map.next[c.town].includes(i) ? 1 : 0.001)); norm(b); }
    for (const c of now) if (c.kind === "empty") { b[c.town] *= B.empty; norm(b); }
    for (const c of now) if (c.kind === "tip") weigh(c.town, B.k.tip);
    for (const c of now) if (c.kind === "card") {
      if (b[c.town] < B.seenThrough) { seen.push(c); continue; }
      weigh(c.town, B.k.card[Math.min(seen.length, B.k.card.length - 1)]);
      open.push(c);
    }
    for (const c of now) if (c.kind === "friend" || c.kind === "camera") sure(c);
  }
  return { b, seen };
}

/** Every team picks a town and drives: [{ target, path, lead, cold }]. Later teams leave the first one's target
 *  alone. With a lead (`lead`: sure enough of a town) a team commits: it drives on until it gets there, unless
 *  something new comes in (`fresh`). That makes them readable, and possible to fool. */
export function plan(map, b, teams, reach, fresh) {
  const w = b.slice();
  return teams.map((tm) => {
    if (tm.busy) return { target: tm.at, path: [tm.at], lead: false, cold: false };
    if (tm.order != null && !fresh) { w[tm.order] *= B.spread; return { target: tm.order, path: drive(map, tm.at, tm.order, reach), lead: true, cold: false }; }
    let best = tm.at, bv = -1;
    for (let i = 0; i < w.length; i++) {
      const slots = Math.max(1, Math.ceil(map.steps[tm.at][i] / reach));
      const v = w[i] * Math.pow(B.patience, slots - 1);
      if (v > bv + 1e-12) { bv = v; best = i; }
    }
    const cold = b[best] < B.cold;
    w[best] *= B.spread;
    return { target: best, cold, lead: !cold, path: drive(map, tm.at, best, cold ? 1 : reach) };
  });
}
