// Dev mode's scenarios: "show me the game as it looks after X of play", without playing X. Pure logic, no browser.
//
// A scenario is code, not a recorded save: it drives a route over the planet of the current seed and does what a
// player would have done on the way (seeing the land, finding what you pass, scanning now and then). Recorded saves
// break every time the save format or the world changes; a scenario is rebuilt from the seed every time, so it
// keeps working. When the game gets camps and buildings (M1 and later), each scenario adds them here too, so
// "after 1 hour" will then also mean "with the first camp and its dock".
import { World, MAPPED } from "./world.js";
import { CELL, SCAN, FIND_R } from "./config.js";

export const SCENARIOS = [
  { id: "fresh", name: "Wake up", note: "A fresh start next to the pod." },
  { id: "20min", name: "After 20 minutes", note: "The crash site and the vein ring explored, both starter veins found." },
  { id: "1h", name: "After 1 hour", note: "Out to the first cold vent (where the factory will start), the vein ring scanned. No camp yet: camps come in M1." },
];

/** Routes on a planet: points driven in order, past its fixed things. Scans happen every SCAN_EVERY wu of driving. */
function routes(world) {
  const at = (k) => world.starterAt(k), iron = at("iron"), copper = at("copper"), vent = at("vent");
  const loop = [[46, 52], [-200, -90], [-330, -130], [300, 260], [iron.x, iron.y], [1500, -100], [900, -1300], [copper.x, copper.y], [-1500, -300], [-1000, 1200], [0, 1300], [200, 400]];
  return {
    fresh: [],
    "20min": loop,
    "1h": [...loop, [iron.x, iron.y], [1700, -600], [vent.x - 60, vent.y + 40], [2900, -300], [2600, -1500], [vent.x + 50, vent.y + 70]],
  };
}
const SCAN_EVERY = 900;

/**
 * The part of a save a scenario fills in: where the hero stands, the map cells seen and the things found.
 * { x, y, face, seen: ["i,j", …], found: [[id, kind, x, y], …] }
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
  return { x: Math.round(x), y: Math.round(y), face: +face.toFixed(2), seen: [...seen], found: [...found.values()] };
}
