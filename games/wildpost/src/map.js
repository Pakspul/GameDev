// The route: hex tiles of 19 spots laid in a winding line, filled from a seed. No browser.
//
// Spots use axial coordinates (q, r), pointy top; the route climbs towards negative r. A tile's centre is a step
// of (3,-5) and its rotations from the next. Two tiles only touch when they follow each other, so there's one way
// to go, but inside it there's always a choice: no single spot, when somebody stands on it, can shut the route.
import { LAND, KINDS } from "./config.js";
import { rng, hash32 } from "./rng.js";

export const DIRS = [[1, 0], [1, -1], [0, -1], [-1, 0], [-1, 1], [0, 1]];
const STEPS = [[3, -5], [5, -2], [2, 3], [-3, 5], [-5, 2], [-2, -3]]; // up, right up, right down, down, left down, left up
const id = (q, r) => q + "," + r;
export const dist = (a, b) => (Math.abs(a.q - b.q) + Math.abs(a.r - b.r) + Math.abs(a.q + a.r - b.q - b.r)) / 2;
/** Where a spot is on paper, with hexes of radius 1. */
export const place = (c) => [Math.sqrt(3) * (c.q + c.r / 2), 1.5 * c.r];
const along = (c, d) => { const [x, y] = place(c), [u, v] = place({ q: d[0], r: d[1] }); return x * u + y * v; };

const DISC = [];
for (let q = -2; q <= 2; q++) for (let r = -2; r <= 2; r++) if (Math.abs(q + r) <= 2) DISC.push({ q, r });

/** The centres of the tiles, and the direction from each to the next. */
function course(n, R) {
  const at = [[0, 0]], ways = [];
  const far = (c, skip) => at.every((o, i) => i === skip || dist({ q: c[0], r: c[1] }, { q: o[0], r: o[1] }) > 5);
  const go = () => {
    if (at.length === n) return true;
    const last = at[at.length - 1], prev = ways[ways.length - 1], xs = at.map((c) => place({ q: c[0], r: c[1] })[0]);
    const pick = [[0, 3], [1, 3], [5, 3], [2, 2.2], [4, 2.2]].map(([k, w]) => ({ k, s: R.float() * w * (k === prev ? 0.35 : 1) })).sort((a, b) => b.s - a.s);
    for (const { k } of pick) {
      const c = [last[0] + STEPS[k][0], last[1] + STEPS[k][1]], x = place({ q: c[0], r: c[1] })[0];
      if (!far(c, at.length - 1) || Math.max(x, ...xs) - Math.min(x, ...xs) > 21) continue; // no wider than four tiles: it's for a phone
      at.push(c); ways.push(k);
      if (go()) return true;
      at.pop(); ways.pop();
    }
    return false;
  };
  go();
  return { at, ways };
}

/** One tile's land: patches of one kind, some of it steep. t: how far along the route, 0 to 1. */
function fill(mix, t, R) {
  const bag = Object.entries(mix), sum = bag.reduce((s, [, w]) => s + w, 0);
  const draw = () => { let x = R.float() * sum; for (const [k, w] of bag) if ((x -= w) < 0) return k; return "m"; };
  const seeds = Array.from({ length: 6 + R.int(3) }, () => { const c = DISC[R.int(19)]; return { ...c, k: draw() }; });
  const cells = DISC.map((c) => {
    let best = null, d = 1e9;
    for (const s of seeds) { const e = dist(c, s) + R.float() * 0.9; if (e < d) { d = e; best = s; } }
    const x = R.float(), one = 0.55 - 0.3 * t, two = 0.35 + 0.05 * t;
    return { ...c, k: best.k, c: best.k === "m" ? 1 : x < one ? 1 : x < one + two ? 2 : 3 };
  });
  for (let n = 1 + R.int(3); n > 0; n--) { const c = cells[R.int(19)]; c.k = "x"; c.c = 0; }
  return cells;
}

/** Cheapest way from any of `from` to every spot. cost(cell): what a spot costs, Infinity if you can't. */
export function spread(cells, from, cost) {
  const d = new Array(cells.length).fill(Infinity), open = from.slice();
  for (const i of from) d[i] = 0;
  const done = new Uint8Array(cells.length);
  while (open.length) {
    let k = 0;
    for (let j = 1; j < open.length; j++) if (d[open[j]] < d[open[k]]) k = j;
    const i = open[k];
    open[k] = open[open.length - 1]; open.pop();
    if (done[i]) continue;
    done[i] = 1;
    for (const j of cells[i].next) { const e = d[i] + cost(cells[j]); if (e < d[j]) { d[j] = e; open.push(j); } }
  }
  return d;
}
function link(cells) {
  const at = new Map(cells.map((c, i) => [id(c.q, c.r), i]));
  for (const c of cells) c.next = DIRS.map(([q, r]) => at.get(id(c.q + q, c.r + r))).filter((i) => i !== undefined);
}
const top = (cells, d, n) => cells.map((c, i) => [along(c, d), i]).sort((a, b) => b[0] - a[0]).slice(0, n).map((x) => x[1]);
const back = ([q, r]) => [-q, -r];

/** How good a tile is: it should cost about what's right for its place, and more than one kind should get you across. */
function judge(cells, inn, out, t) {
  link(cells);
  const cross = (f) => { const d = spread(cells, top(cells, back(inn), 3), (c) => (c.k === "x" ? Infinity : f(c))); return Math.min(...top(cells, out, 3).map((i) => d[i])); };
  const plain = cross((c) => c.c);
  if (plain === Infinity) return 1e9;
  const each = KINDS.map((k) => cross((c) => (c.k === k || c.k === "m" ? c.c : c.c * 2.2))).sort((a, b) => a - b);
  return Math.abs(plain - (5.5 + 2.5 * t)) + (each[1] - each[0]) * 0.8;
}

export function makeMap(seed, n) {
  for (let turn = 0; ; turn++) {
    const map = attempt(hash32(`wildpost ${seed}`, String(turn)), n);
    if (map) return map;
  }
}
function attempt(seed, n) {
  const R = rng(seed), { at, ways } = course(n, R), cells = [], lands = [];
  if (at.length < n) return null;
  for (let i = 0; i < n; i++) {
    const inn = STEPS[ways[i - 1] ?? ways[0]], out = STEPS[ways[i] ?? ways[n - 2]], t = i / (n - 1);
    const names = Object.keys(LAND).filter((l) => l !== lands[i - 1]), land = names[R.int(names.length)];
    let best = null, score = 1e9;
    for (let k = 0; k < 24; k++) { const c = fill(LAND[land], t, R), s = judge(c, inn, out, t); if (s < score) { score = s; best = c; } }
    if (!best) return null;
    lands.push(land);
    if (i === 0) for (const k of top(best, back(out), 4)) best[k] = { ...best[k], k: "s", c: 1 };
    if (i === n - 1) for (const k of top(best, inn, 3)) best[k] = { ...best[k], k: "f", c: 1 };
    for (const c of best) cells.push({ q: c.q + at[i][0], r: c.r + at[i][1], k: c.k, c: c.c, tile: i });
  }
  link(cells);
  const start = [], finish = [];
  cells.forEach((c, i) => { if (c.k === "s") start.push(i); if (c.k === "f") finish.push(i); });
  // An easy first step for everybody: next to every start it costs 1, and there's a meadow, which any animal can cross.
  for (const s of start) {
    const by = cells[s].next.filter((i) => cells[i].k !== "s");
    for (const i of by) if (cells[i].c > 1) cells[i].c = 1;
    if (by.length && !by.some((i) => cells[i].k === "m")) { const c = cells[by[R.int(by.length)]]; c.k = "m"; c.c = 1; }
  }
  // Whoever stands wherever: there's a way round.
  const free = (skip) => { const d = spread(cells, finish, (c) => (c.k === "x" || c === skip ? Infinity : 1)); return start.every((s) => d[s] < Infinity); };
  if (!free(null) || !cells.every((c) => c.k === "x" || c.k === "s" || c.k === "f" || free(c))) return null;

  // A hut on every other tile, and a parcel on every tile but the first, just off the cheapest way.
  const ahead = spread(cells, finish, (c) => (c.k === "x" ? Infinity : c.c)), so = spread(cells, start, (c) => (c.k === "x" ? Infinity : c.c));
  const best = Math.min(...finish.map((f) => so[f])), detour = (i) => so[i] + ahead[i] - best;
  for (let i = 0; i < n; i++) {
    const here = cells.map((c, k) => k).filter((k) => cells[k].tile === i && !"xsf".includes(cells[k].k) && ahead[k] < Infinity);
    const pick = (list) => list[R.int(list.length)];
    if (i % 2 === 1) { const hut = pick(here.filter((k) => detour(k) <= 3)) ?? pick(here); if (hut !== undefined) { cells[hut].k = "h"; cells[hut].c = 1; } }
    if (i > 0) { const box = pick(here.filter((k) => cells[k].k !== "h" && detour(k) >= 1 && detour(k) <= 4)) ?? pick(here.filter((k) => cells[k].k !== "h")); if (box !== undefined) cells[box].box = ["jam", "whistle", "rope", "leave"][R.int(4)]; }
  }
  return { cells, start, finish, lands, tiles: at.map(([q, r]) => ({ q, r })) };
}
