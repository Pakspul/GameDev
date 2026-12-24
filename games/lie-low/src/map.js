// The country: towns, roads, railway, harbours, cash machines and friends, all from a seed. No browser.
// Only + − × ÷ and sqrt, so every device makes the same country.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

const HEAD = ["Ooster", "Wester", "Noorder", "Zuider", "Eiken", "Berken", "Reiger", "Kievits", "Molen", "Zand", "Vossen", "Hazel", "Linden", "Wilgen", "Ganzen", "Klaver", "Ravens", "Bever", "Steen", "Heide", "Otter", "Elzen", "Veld", "Roer", "Uilen", "Winter"];
const TAIL = ["veen", "dam", "hoek", "wijk", "loo", "drecht", "beek", "horst", "burg", "kerk", "meer", "dijk", "brug", "voort"];
// Real places these parts would make: the country is made up, so its towns are too.
const REAL = new Set(["Beverwijk", "Zandvoort", "Oosterbeek", "Westerbeek", "Oosterwijk", "Steenwijk", "Steendam", "Molenbeek", "Molenhoek", "Zanddijk", "Roermond", "Westerhaven", "Oosterhoek"]);
const PORT = ["haven", "mond", "zijl", "sluis"];

const d2 = (a, b) => (a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y);

/** All shortest distances over a neighbour list, in steps. */
function allSteps(next) {
  return next.map((_, from) => {
    const d = new Array(next.length).fill(Infinity), q = [from];
    d[from] = 0;
    for (let i = 0; i < q.length; i++) for (const n of next[q[i]]) if (d[n] === Infinity) { d[n] = d[q[i]] + 1; q.push(n); }
    return d;
  });
}

function tryMap(seed) {
  const M = CONFIG.map, R = rng(hash32("lie-low map", seed));
  const ctl = Array.from({ length: 7 }, () => 7 + R.float() * 15);
  const coast = (y) => {
    const p = Math.max(0, Math.min(5.9999, (y / M.h) * 6)), i = Math.floor(p), f = p - i, s = f * f * (3 - 2 * f);
    return ctl[i] + (ctl[i + 1] - ctl[i]) * s;
  };
  const towns = [];
  for (const part of [0.14, 0.5, 0.86]) { const y = M.h * (part + (R.float() - 0.5) * 0.1); towns.push({ x: coast(y) + 2.5, y, harbour: true }); }
  for (let k = 0; k < 4000 && towns.length < M.towns; k++) {
    const y = 7 + R.float() * (M.h - 15), x = coast(y) + 9 + R.float() * (92 - coast(y) - 9), p = { x, y, harbour: false };
    if (towns.every((t) => d2(t, p) >= M.minDist * M.minDist)) towns.push(p);
  }
  if (towns.length < M.towns) return null;
  const n = towns.length;

  // Roads: the relative neighbourhood graph (always connected, never crosses) plus some Gabriel edges for loops.
  const roads = [], next = towns.map(() => []);
  for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) {
    const d = d2(towns[a], towns[b]);
    let rel = true, gab = true;
    for (let c = 0; c < n; c++) if (c !== a && c !== b) {
      const da = d2(towns[a], towns[c]), db = d2(towns[b], towns[c]);
      if (da < d && db < d) rel = false;
      if (da + db < d) gab = false;
    }
    if (rel || (gab && d < M.maxRoad * M.maxRoad && R.float() < M.extraRoads)) { roads.push([a, b]); next[a].push(b); next[b].push(a); }
  }
  const steps = allSteps(next);

  // Stations: towns spread far apart, then the shortest tree between them and two shortcuts.
  const inland = towns.map((_, i) => i).filter((i) => !towns[i].harbour);
  const st = [R.pick(inland)];
  while (st.length < M.stations) {
    let best = -1, bd = -1;
    for (const i of inland) if (!st.includes(i)) { const d = Math.min(...st.map((j) => d2(towns[i], towns[j]))); if (d > bd) { bd = d; best = i; } }
    st.push(best);
  }
  const rails = [], line = towns.map(() => []);
  const lay = (a, b) => { rails.push([a, b]); line[a].push(b); line[b].push(a); };
  const inTree = [st[0]];
  while (inTree.length < st.length) {
    let e = null, bd = Infinity;
    for (const a of inTree) for (const b of st) if (!inTree.includes(b) && d2(towns[a], towns[b]) < bd) { bd = d2(towns[a], towns[b]); e = [a, b]; }
    lay(e[0], e[1]); inTree.push(e[1]);
  }
  for (let k = 0; k < 2; k++) {
    const far = allSteps(line); let e = null, bs = 0;
    for (const a of st) for (const b of st) if (a < b && far[a][b] > 2) { const s = far[a][b] / Math.sqrt(d2(towns[a], towns[b])); if (s > bs) { bs = s; e = [a, b]; } }
    if (e) lay(e[0], e[1]);
  }

  const shuffled = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = R.int(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  // You start in a station town in the east, far from every harbour; the hunters in another one.
  const toSea = (i) => Math.min(steps[i][0], steps[i][1], steps[i][2]);
  const start = st.slice().sort((a, b) => toSea(b) - toSea(a) || a - b)[0];
  const hq = st.slice().sort((a, b) => Math.abs(steps[start][a] - 4) - Math.abs(steps[start][b] - 4) || a - b).find((i) => i !== start);
  const machine = towns.map((t, i) => t.harbour || st.includes(i));
  for (const i of shuffled(towns.map((_, i) => i).filter((i) => !machine[i]))) if (machine.filter(Boolean).length < M.machines) machine[i] = true;
  const friend = towns.map(() => false);
  for (const i of shuffled(inland.filter((i) => i !== start && steps[start][i] > 1))) if (friend.filter(Boolean).length < M.friends && next[i].every((j) => !friend[j])) friend[i] = true;

  const heads = shuffled(HEAD), tails = shuffled(TAIL), ports = shuffled(PORT);
  towns.forEach((t, i) => {
    t.id = i;
    t.name = heads[i % heads.length] + (t.harbour ? ports[i % ports.length] : tails[i % tails.length]);
    if (REAL.has(t.name)) t.name = heads[i % heads.length] + (t.harbour ? "kade" : "rade");
    t.station = st.includes(i); t.machine = machine[i]; t.friend = friend[i];
  });
  if (steps[start].some((d) => d === Infinity) || toSea(start) < 3 || friend.filter(Boolean).length < 4) return null;
  return { seed, w: M.w, h: M.h, coast: ctl, coastAt: coast, towns, roads, rails, next, line, steps, sea: towns.map((_, i) => toSea(i)), harbours: [0, 1, 2], start, hq };
}

/** The country of a seed. Seeds that give a poor one (too few towns, start next to the sea) move on by themselves. */
export function makeMap(seed) {
  for (let k = 0; ; k++) { const m = tryMap(hash32(seed, k)); if (m) return m; }
}

/** The stations a train passes from a to b, both ends included, or null when there is no line. */
export function railPath(map, a, b) {
  if (!map.line[a].length || !map.line[b].length) return null;
  const from = new Array(map.towns.length).fill(-1), q = [a];
  from[a] = a;
  for (let i = 0; i < q.length && from[b] < 0; i++) for (const n of map.line[q[i]]) if (from[n] < 0) { from[n] = q[i]; q.push(n); }
  if (from[b] < 0) return null;
  const p = [b];
  while (p[0] !== a) p.unshift(from[p[0]]);
  return p;
}

/** Drive from a towards b, at most `reach` roads: every town on the way, both ends included. */
export function drive(map, a, b, reach) {
  const p = [a];
  while (p[p.length - 1] !== b && p.length <= reach) {
    const at = p[p.length - 1];
    p.push(map.next[at].find((n) => map.steps[n][b] < map.steps[at][b]));
  }
  return p;
}
