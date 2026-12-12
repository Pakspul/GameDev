// Dev mode's scenarios: "show me the game as it looks after X of play", without playing X. Pure logic, no browser.
//
// A scenario is code, not a recorded save: it drives a route over the planet of the current seed and does what a
// player would have done on the way (seeing the land, finding what you pass, scanning now and then, picking up the
// wreckage, building). Recorded saves break every time the save format or the world changes; a scenario is rebuilt
// from the seed every time, so it keeps working. As the game grows, each scenario grows with it.
import { World, MAPPED } from "./world.js";
import { CELL, SCAN, FIND_R, BUILD, SQ, BATTERY } from "./config.js";
import { Squares, canPlace, squareAt } from "./base.js";

export const SCENARIOS = [
  { id: "fresh", name: "Wake up", note: "A fresh start next to the pod, 15% battery." },
  { id: "20min", name: "After 20 minutes", note: "Wreckage picked up, a charging dock by the pod, a drill, crawlers fought, a powered miner on the first iron vein." },
  { id: "1h", name: "After 1 hour", note: "Also a miner on copper, the battery module, and out to the first cold vent (where the factory will start)." },
];

/** Routes on a planet: points driven in order, past its fixed things. Scans happen every SCAN_EVERY wu of driving. */
function routes(world) {
  const at = (k) => world.starterAt(k), iron = at("iron"), copper = at("copper"), vent = at("vent"), cell = at("cell"), nest = at("camp");
  const loop = [[46, 52], [-200, -90], [-330, -130], [cell.x, cell.y], [300, 260], [iron.x, iron.y], [2000, -200], [1200, -2000], [copper.x, copper.y],
    [-2200, -400], [-1500, 1800], [0, 2000], [nest.x - 150, nest.y - 150], [iron.x, iron.y], [200, 300]];
  return {
    fresh: [],
    "20min": loop,
    "1h": [...loop, [copper.x, copper.y], [iron.x, iron.y], [2600, -800], [vent.x - 60, vent.y + 40], [4300, -600], [3900, -2300], [vent.x + 50, vent.y + 70]],
  };
}
const SCAN_EVERY = 900;

/** The free spot for a building nearest to (x, y), within r squares, or null. */
export function spotNear(squares, buildings, type, x, y, r = 8) {
  const d = BUILD[type], [ci, cj] = squareAt(x, y);
  let best = null, bd = 1e9;
  for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i++) {
    if (!canPlace(squares, buildings, type, i, j).ok) continue;
    const dd = Math.hypot((i + d.w / 2) * SQ - x, (j + d.h / 2) * SQ - y);
    if (dd < bd) { bd = dd; best = [i, j]; }
  }
  return best;
}
/** Build a thing at the spot nearest to (x, y); returns it, or null if there was no room. */
function buildNear(squares, buildings, type, x, y) {
  const at = spotNear(squares, buildings, type, x, y);
  if (!at) return null;
  const p = canPlace(squares, buildings, type, at[0], at[1]);
  const b = { type, i: at[0], j: at[1], ore: type === "miner" ? p.ore : null, hopper: 0 };
  buildings.push(b);
  return b;
}

/**
 * The part of a save a scenario fills in: where the hero stands, the map cells seen, the things found, and the base.
 * { x, y, face, seen: ["i,j", …], found: [[id, kind, x, y], …], gone, built, pack, tools, bat, hull, collected }
 */
export function buildScenario(id, seed, world = new World(seed)) {
  const route = routes(world)[id];
  if (!route) throw new Error("No scenario " + id);
  const seen = new Set(), found = new Map();
  const look = (x, y) => {
    const r = 3, ci = Math.floor(x / CELL), cj = Math.floor(y / CELL);
    for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (i * i + j * j <= r * r + 1) seen.add(ci + i + "," + (cj + j));
  };
  const find = (x, y, r) => { for (const t of world.thingsNear(x, y, r)) if (MAPPED.has(t.kind) && !found.has(t.id)) found.set(t.id, [t.id, t.kind, Math.round(t.x), Math.round(t.y)]); };
  let x = 46, y = 52, face = -0.7, sinceScan = 0;
  for (const [tx, ty] of route) {
    const d = Math.hypot(tx - x, ty - y), n = Math.ceil(d / 40);
    if (d > 0) face = Math.atan2(ty - y, tx - x);
    for (let i = 1; i <= n; i++) {
      const px = x + ((tx - x) * i) / n, py = y + ((ty - y) * i) / n;
      look(px, py);
      if (i % 2 === 0) find(px, py, FIND_R);
      sinceScan += d / n;
      if (sinceScan >= SCAN_EVERY) { sinceScan = 0; find(px, py, SCAN.r); }
    }
    x = tx; y = ty;
  }
  if (route.length) find(x, y, SCAN.r);
  const part = { x: Math.round(x), y: Math.round(y), face: +face.toFixed(2), seen: [...seen], found: [...found.values()] };
  if (id === "fresh") return part;

  // The base, built as a player would have: the wreckage of the crash site picked up (the cell too), a dock by the
  // pod, the drill, a miner on the first iron vein with a solar panel next to it; an hour in, copper as well.
  const gone = world.starters.filter((t) => t.kind === "scrap" || t.kind === "cell").map((t) => t.id);
  const sq = new Squares(world), built = [];
  buildNear(sq, built, "dock", 170, 120);
  const iron = world.starterAt("iron"), copper = world.starterAt("copper");
  const m1 = buildNear(sq, built, "miner", iron.x, iron.y);
  if (m1) buildNear(sq, built, "solar", (m1.i + 0.5) * SQ, (m1.j + 2.5) * SQ);
  const tools = { drill: true };
  let pack = { scrap: 9, iron: 6, copper: 3, core: 2 };
  if (id === "1h") {
    const m2 = buildNear(sq, built, "miner", copper.x, copper.y);
    if (m2) buildNear(sq, built, "solar", (m2.i + 0.5) * SQ, (m2.j + 2.5) * SQ);
    tools.battery = true;
    pack = { scrap: 14, iron: 22, copper: 15, core: 3 };
  }
  for (const b of built) if (b.type === "miner") b.hopper = 8;
  const found2 = part.found.filter((f) => f[1] !== "cell");
  return { ...part, found: found2, gone, built, pack, tools, bat: id === "1h" ? 110 : 80, hull: 100, collected: id === "1h" ? 60 : 24 };
}
// The battery a scenario starts with is checked against this, so it can't be more than you could have.
export const MAX_BAT = 100 + BATTERY.module;
