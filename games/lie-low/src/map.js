// The town: corners, streets, spots along them, a river with bridges and blocks of houses, all from a seed. No
// browser. You are always on a spot, officers always stand on a corner. A street between two corners has one
// spot, a long one two. Only + − × ÷, so every device makes the same town.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

const HEAD = ["Bakker", "Linden", "Molen", "Haring", "Zilver", "Klokken", "Vossen", "Korte Klaver", "Lange Klaver", "Smids", "Raven", "Kaarsen", "Touw", "Zout", "Appel", "Duiven", "Kuipers", "Water", "Oude Water", "Nieuwe Water", "Peper", "Leer", "Wollen", "Sterren", "Manen", "Hazen", "Beuken", "Uilen", "Anker", "Pauwen", "Tinnen", "Ketel", "Zwanen", "Rozen"];
const TAIL = ["straat", "steeg", "laan", "gang"];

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
  const M = CONFIG.map, R = rng(hash32("lie-low town", seed)), { cols, rows } = M;
  const shuffled = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = R.int(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const J = (c, r) => r * cols + c, wave = () => (R.float() - 0.5) * 2;

  // Corners on a bent grid; the river runs between two rows, which stand a little further apart. Some columns and
  // rows are wide: the streets across them are long, with two spots.
  const river = 3 + R.int(rows - 7), bend = Array.from({ length: cols }, () => wave() * 2.4), lean = Array.from({ length: rows }, () => wave() * 2);
  const wideC = new Set(shuffled([...Array(cols - 1).keys()]).slice(0, M.wide)), wideR = new Set(shuffled([...Array(rows - 1).keys()].filter((r) => r !== river)).slice(0, M.wide));
  const lines = (n, wide, size, more) => {
    const w = Array.from({ length: n - 1 }, (_, i) => (wide.has(i) ? M.long : 1)), one = (size - 16 - more) / w.reduce((a, b) => a + b), at = [8];
    w.forEach((v, i) => at.push(at[i] + v * one + (more && i === river ? more : 0)));
    return at;
  };
  const X = lines(cols, wideC, M.w, 0), Y = lines(rows, wideR, M.h, 4);
  const corners = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++)
    corners.push({ x: X[c] + lean[r] + wave() * M.jitter * 0.8, y: Y[r] + bend[c] + wave() * M.jitter * (r === river || r === river + 1 ? 0.4 : 0.8) });

  // Which lines of the grid are streets. A cell is a block of houses; blocks grow together when the street between them goes.
  const edge = new Map(), key = (a, b) => a + "-" + b;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    if (c + 1 < cols) edge.set(key(J(c, r), J(c + 1, r)), { a: J(c, r), b: J(c + 1, r), cells: [[c, r - 1], [c, r]], n: wideC.has(c) ? 2 : 1 });
    if (r + 1 < rows) edge.set(key(J(c, r), J(c, r + 1)), { a: J(c, r), b: J(c, r + 1), cells: [[c - 1, r], [c, r]], bridge: r === river, n: wideR.has(r) ? 2 : 1 });
  }
  const deg = corners.map(() => 0);
  let count = 0;
  for (const e of edge.values()) { deg[e.a]++; deg[e.b]++; count += e.n; }
  const drop = (k) => { const e = edge.get(k); deg[e.a]--; deg[e.b]--; count -= e.n; edge.delete(k); };
  // A first and a last bridge stay near the banks' ends, so nobody has to walk the whole river.
  const over = shuffled([...Array(cols).keys()]);
  let left = cols;
  for (const c of over) if (left > M.bridges && !(c > 0 && !edge.has(key(J(c - 1, river), J(c - 1, river + 1)))) && !(c + 1 < cols && !edge.has(key(J(c + 1, river), J(c + 1, river + 1))))) { drop(key(J(c, river), J(c, river + 1))); left--; }
  // The bottom right corner is always countryside: the zoom button is there.
  const gone = new Set();
  for (const [c, r] of [[cols - 1, rows - 1], ...shuffled([[0, 0], [cols - 1, 0], [0, rows - 1]]).slice(0, M.corners - 1)]) {
    gone.add(J(c, r));
    for (const [k, e] of [...edge]) if (e.a === J(c, r) || e.b === J(c, r)) drop(k);
  }
  const block = new Map(), size = new Map(), id = (c, r) => c + "," + r;
  const inTown = ([c, r]) => c >= 0 && c < cols - 1 && r >= 0 && r < rows - 1 && r !== river;
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < cols - 1; c++) if (inTown([c, r])) { block.set(id(c, r), id(c, r)); size.set(id(c, r), 1); }
  for (const k of shuffled([...edge.keys()])) {
    if (count <= M.spots) break;
    const e = edge.get(k);
    if (e.bridge || count - e.n < M.spots || !e.cells.every(inTown) || deg[e.a] < 3 || deg[e.b] < 3) continue;
    const [p, q] = e.cells.map((x) => block.get(id(...x)));
    if (p === q || size.get(p) + size.get(q) > 2) continue;
    drop(k);
    for (const [cell, b] of block) if (b === q) block.set(cell, p);
    size.set(p, 2);
  }
  if (count !== M.spots) return null;

  // A street runs on in a straight line until it stops, or is long enough; its spots are house numbers.
  const heads = shuffled(HEAD);
  let named = 0;
  const runs = [], run = (list) => { let name = null, len = 0, nr = 0; for (const k of list) {
    const e = edge.get(k);
    if (!e || e.bridge) { name = null; if (e) e.street = { name: heads[named++ % heads.length] + "brug", edges: [e] }; continue; }
    if (!name || len >= M.run) { const i = named++; name = { name: heads[i % heads.length] + TAIL[(i + Math.floor(i / heads.length)) % TAIL.length], edges: [] }; runs.push(name); len = 0; nr = 1 + R.int(6); }
    e.street = name; name.edges.push(e); len++;
    e.nrs = Array.from({ length: e.n }, () => { const v = nr; nr += 2 + R.int(6); return v; });
  } };
  for (let r = 0; r < rows; r++) run(Array.from({ length: cols - 1 }, (_, c) => key(J(c, r), J(c + 1, r))));
  for (let c = 0; c < cols; c++) run(Array.from({ length: rows - 1 }, (_, r) => key(J(c, r), J(c, r + 1))));

  // Number what is left.
  const nr = new Map(), crossings = [];
  corners.forEach((p, i) => { if (!gone.has(i) && deg[i]) { nr.set(i, crossings.length); crossings.push({ x: p.x, y: p.y, spots: [] }); } });
  const spots = [], streets = [], blockNr = new Map(), blocks = [], roads = crossings.map(() => []);
  for (const e of edge.values()) {
    const a = nr.get(e.a), b = nr.get(e.b), A = crossings[a], B = crossings[b], first = spots.length;
    e.id = streets.length;
    streets.push({ a, b, bridge: !!e.bridge }); roads[a].push(b); roads[b].push(a);
    const near = [];
    for (const c of e.cells) if (inTown(c)) {
      const k = block.get(id(...c));
      if (!blockNr.has(k)) { blockNr.set(k, blocks.length); blocks.push({ spots: [], cells: [] }); }
      if (!near.includes(blockNr.get(k))) near.push(blockNr.get(k));
    }
    for (let j = 0; j < e.n; j++) {
      const u = e.n === 1 ? 0.5 : j ? 0.69 : 0.31, i = spots.length;
      // `ends`: the corners you reach without passing another spot. `mate`: the other spot of a long street.
      spots.push({ id: i, x: A.x + (B.x - A.x) * u, y: A.y + (B.y - A.y) * u, ends: e.n === 1 ? [a, b] : [j ? b : a], mate: e.n === 1 ? -1 : first + 1 - j, bridge: !!e.bridge, name: e.bridge ? e.street.name : e.street.name + " " + e.nrs[j], blocks: near });
      for (const k of near) blocks[k].spots.push(i);
      for (const c of spots[i].ends) crossings[c].spots.push(i);
    }
  }
  for (const [cell, k] of block) if (blockNr.has(k)) {
    const [c, r] = cell.split(",").map(Number);
    blocks[blockNr.get(k)].cells.push([J(c, r), J(c + 1, r), J(c + 1, r + 1), J(c, r + 1)].map((j) => [corners[j].x, corners[j].y]));
  }
  const water = [corners.slice(J(0, river), J(0, river) + cols), corners.slice(J(0, river + 1), J(0, river + 1) + cols)].map((a) => a.map((p) => [p.x, p.y]));
  /** Where the street names stand on the map: along the middle of each street. */
  const names = runs.map((s) => ({ name: s.name, street: s.edges[s.edges.length >> 1].id }));

  const next = spots.map((s) => [...new Set([...s.ends.flatMap((c) => crossings[c].spots), ...(s.mate < 0 ? [] : [s.mate])])].filter((i) => i !== s.id));
  const steps = allSteps(next), walk = allSteps(roads);
  if (steps[0].some((d) => d === Infinity) || walk[0].some((d) => d === Infinity)) return null;
  // A cab takes you two spots on, a back yard to any other spot round the same block.
  const cab = spots.map((s) => spots.filter((o) => steps[s.id][o.id] === 2).map((o) => o.id));
  const yard = spots.map((s) => [...new Set(s.blocks.flatMap((b) => blocks[b].spots))].filter((i) => i !== s.id));
  /** Corners between a corner and a spot: 0 when nothing lies between them. */
  const to = crossings.map((_, i) => spots.map((s) => Math.min(...s.ends.map((c) => walk[i][c]))));

  // Break-ins: every night a few spots far apart, never the same one twice, never on a bridge.
  const nights = [], used = new Set();
  for (let n = 0; n < CONFIG.nights; n++) {
    const pick = [];
    for (const i of shuffled(spots.filter((s) => !s.bridge && !used.has(s.id)).map((s) => s.id)))
      if (pick.length < CONFIG.targets && pick.every((j) => steps[i][j] >= CONFIG.apart)) pick.push(i);
    if (pick.length < CONFIG.targets) return null;
    for (const i of pick) used.add(i);
    nights.push(pick);
  }
  return { seed, w: M.w, h: M.h, corners: crossings, spots, streets, blocks, water, names, roads, next, cab, yard, steps, walk, to, nights };
}

/** The town of a seed. Seeds that give a poor one move on by themselves. */
export function makeMap(seed) {
  for (let k = 0; k < 500; k++) { const m = tryMap(hash32(seed, k)); if (m) return m; }
  throw new Error("no town for seed " + seed);
}

/** Walk from corner a towards corner b, at most `reach` streets: every corner on the way, both ends included. */
export function route(map, a, b, reach) {
  const p = [a];
  while (p[p.length - 1] !== b && p.length <= reach) { const at = p[p.length - 1]; p.push(map.roads[at].find((n) => map.walk[n][b] < map.walk[at][b])); }
  return p;
}

/** Break-ins you do in a night: two in the night of the double one. */
export const jobsIn = (night) => (night === CONFIG.double ? 2 : 1);
/** Tonight's break-ins for somebody who lives in `home`: not close by, and if too few are left,
 *  the farthest ones. The officers know this rule. */
export function jobsFor(map, night, home) { const all = map.nights[night - 1], far = all.filter((s) => map.steps[s][home] >= CONFIG.minJob); return far.length >= jobsIn(night) ? far : all.slice().sort((a, b) => map.steps[b][home] - map.steps[a][home] || a - b).slice(0, jobsIn(night)); }
