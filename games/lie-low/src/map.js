// The town: corners, streets, a river with bridges and blocks of houses, all from a seed. No browser.
// You are always in a street, officers always stand on a corner. Only + − × ÷ and sqrt, so every device
// makes the same town.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

const HEAD = ["Bakker", "Linden", "Molen", "Haring", "Zilver", "Klokken", "Vossen", "Korte Klaver", "Lange Klaver", "Smids", "Raven", "Kaarsen", "Touw", "Zout", "Appel", "Duiven", "Kuipers", "Water", "Oude Water", "Nieuwe Water", "Peper", "Leer", "Wollen", "Sterren", "Manen", "Hazen", "Beuken", "Uilen", "Anker", "Pauwen", "Tinnen", "Ketel", "Zwanen", "Rozen"];
const TAIL = ["straat", "steeg", "laan", "gang"]; // all of them "de", for the Dutch texts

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

  // Corners on a bent grid; the river runs between two rows, which stand a little further apart.
  const river = 2 + R.int(rows - 5), bend = Array.from({ length: cols }, () => wave() * 2.4), lean = Array.from({ length: rows }, () => wave() * 2);
  const gap = 4, dx = (M.w - 16) / (cols - 1), dy = (M.h - 16 - gap) / (rows - 1);
  const corners = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++)
    corners.push({ x: 8 + c * dx + lean[r] + wave() * M.jitter * 0.8, y: 8 + r * dy + (r > river ? gap : 0) + bend[c] + wave() * M.jitter * (r === river || r === river + 1 ? 0.4 : 0.8) });

  // Which lines of the grid are streets. A cell is a block of houses; blocks grow together when the street between them goes.
  const edge = new Map(), key = (a, b) => a + "-" + b;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    if (c + 1 < cols) edge.set(key(J(c, r), J(c + 1, r)), { a: J(c, r), b: J(c + 1, r), cells: [[c, r - 1], [c, r]] });
    if (r + 1 < rows) edge.set(key(J(c, r), J(c, r + 1)), { a: J(c, r), b: J(c, r + 1), cells: [[c - 1, r], [c, r]], bridge: r === river });
  }
  const deg = corners.map(() => 0);
  for (const e of edge.values()) { deg[e.a]++; deg[e.b]++; }
  const drop = (k) => { const e = edge.get(k); deg[e.a]--; deg[e.b]--; edge.delete(k); };
  // A first and a last bridge stay near the banks' ends, so nobody has to walk the whole river.
  const over = shuffled([...Array(cols).keys()]);
  let left = cols;
  for (const c of over) if (left > M.bridges && !(c > 0 && !edge.has(key(J(c - 1, river), J(c - 1, river + 1)))) && !(c + 1 < cols && !edge.has(key(J(c + 1, river), J(c + 1, river + 1))))) { drop(key(J(c, river), J(c, river + 1))); left--; }
  const gone = new Set();
  for (const [c, r] of shuffled([[0, 0], [cols - 1, 0], [0, rows - 1], [cols - 1, rows - 1]]).slice(0, M.corners)) {
    gone.add(J(c, r));
    for (const [k, e] of [...edge]) if (e.a === J(c, r) || e.b === J(c, r)) drop(k);
  }
  const block = new Map(), size = new Map(), id = (c, r) => c + "," + r;
  const inTown = ([c, r]) => c >= 0 && c < cols - 1 && r >= 0 && r < rows - 1 && r !== river;
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < cols - 1; c++) if (inTown([c, r])) { block.set(id(c, r), id(c, r)); size.set(id(c, r), 1); }
  for (const k of shuffled([...edge.keys()])) {
    if (edge.size <= M.streets) break;
    const e = edge.get(k);
    if (e.bridge || !e.cells.every(inTown) || deg[e.a] < 3 || deg[e.b] < 3) continue;
    const [p, q] = e.cells.map((x) => block.get(id(...x)));
    if (p === q || size.get(p) + size.get(q) > 2) continue;
    drop(k);
    for (const [cell, b] of block) if (b === q) block.set(cell, p);
    size.set(p, 2);
  }

  // Number what is left.
  const nr = new Map();
  const spots = [];
  corners.forEach((p, i) => { if (!gone.has(i) && deg[i]) { nr.set(i, spots.length); spots.push({ x: p.x, y: p.y, streets: [] }); } });
  const heads = shuffled(HEAD), streets = [], blockNr = new Map(), blocks = [];
  for (const e of edge.values()) {
    const a = nr.get(e.a), b = nr.get(e.b), i = streets.length, A = spots[a], B = spots[b];
    const h = heads[i % heads.length], t = e.bridge ? "brugstraat" : TAIL[(i + Math.floor(i / heads.length)) % TAIL.length];
    const s = { id: i, a, b, x: (A.x + B.x) / 2, y: (A.y + B.y) / 2, bridge: !!e.bridge, name: h + t, blocks: [] };
    for (const c of e.cells) if (inTown(c)) {
      const k = block.get(id(...c));
      if (!blockNr.has(k)) { blockNr.set(k, blocks.length); blocks.push({ streets: [], cells: [] }); }
      const n = blockNr.get(k);
      if (!s.blocks.includes(n)) { s.blocks.push(n); blocks[n].streets.push(i); }
    }
    streets.push(s); A.streets.push(i); B.streets.push(i);
  }
  for (const [cell, k] of block) if (blockNr.has(k)) {
    const [c, r] = cell.split(",").map(Number);
    blocks[blockNr.get(k)].cells.push([J(c, r), J(c + 1, r), J(c + 1, r + 1), J(c, r + 1)].map((j) => [corners[j].x, corners[j].y]));
  }
  const water = [corners.slice(J(0, river), J(0, river) + cols), corners.slice(J(0, river + 1), J(0, river + 1) + cols)].map((a) => a.map((p) => [p.x, p.y]));

  const roads = spots.map((p, i) => p.streets.map((s) => (streets[s].a === i ? streets[s].b : streets[s].a)));
  const next = streets.map((s) => [...new Set([...spots[s.a].streets, ...spots[s.b].streets])].filter((i) => i !== s.id));
  const steps = allSteps(next), walk = allSteps(roads);
  if (streets.length !== M.streets || steps[0].some((d) => d === Infinity) || walk[0].some((d) => d === Infinity)) return null;
  // A cab takes you two streets on, a back yard to any other street round the same block.
  const cab = streets.map((s) => streets.filter((o) => steps[s.id][o.id] === 2).map((o) => o.id));
  const yard = streets.map((s) => [...new Set(s.blocks.flatMap((b) => blocks[b].streets))].filter((i) => i !== s.id));
  /** Corners between a corner and a street: 0 when the corner is one of its ends. */
  const to = spots.map((_, i) => streets.map((s) => Math.min(walk[i][s.a], walk[i][s.b])));

  // Break-ins: every night three streets far apart, never the same one twice, never on a bridge.
  const nights = [], used = new Set();
  for (let n = 0; n < CONFIG.nights; n++) {
    const pick = [];
    for (const i of shuffled(streets.filter((s) => !s.bridge && !used.has(s.id)).map((s) => s.id)))
      if (pick.length < CONFIG.targets && pick.every((j) => steps[i][j] >= CONFIG.apart)) pick.push(i);
    if (pick.length < CONFIG.targets) return null;
    for (const i of pick) used.add(i);
    nights.push(pick);
  }
  return { seed, w: M.w, h: M.h, corners: spots, streets, blocks, water, roads, next, cab, yard, steps, walk, to, nights };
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

/** Tonight's break-ins for somebody who lives in `home`: not close by, unless all of them are. The officers know this rule. */
export function jobsFor(map, jobs, home) { const far = jobs.filter((s) => map.steps[s][home] >= CONFIG.minJob); return far.length ? far : jobs; }
