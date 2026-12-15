// Dev mode's scenarios: "show me the game as it looks after X of play", without playing X. Pure logic, no browser.
//
// A scenario is code, not a recorded save: it drives a route over the planet of the current seed and does what a
// player would have done on the way (seeing the land, finding what you pass, scanning now and then, picking up the
// wreckage, building). Recorded saves break every time the save format or the world changes; a scenario is rebuilt
// from the seed every time, so it keeps working. As the game grows, each scenario grows with it.
import { World, MAPPED } from "./world.js";
import { CELL, SCAN, FIND_R, BUILD, SQ, BATTERY } from "./config.js";
import { Squares, canPlace, squareAt, centreOf, powerNet } from "./base.js";
import { Factory } from "./factory.js";

export const SCENARIOS = [
  { id: "fresh", name: "Wake up", note: "A fresh start next to the pod, 15% battery." },
  { id: "20min", name: "After 20 minutes", note: "Wreckage picked up, a charging dock by the pod, a drill, crawlers fought, a powered miner on the first iron vein." },
  { id: "1h", name: "After 1 hour", note: "Also a miner on copper, the battery module, and out to the first cold vent (where the factory will start)." },
  { id: "2h", name: "After 2 hours", note: "A second base at the vent with a thermal tap, portals in both bases, storage, the fabricator, and the first factory: miners, smelters, presses, an assembler, a research center and two drone hubs. Automation researched." },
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
    "2h": [...loop, [copper.x, copper.y], [iron.x, iron.y], [2600, -800], [vent.x - 60, vent.y + 40], [4300, -600], [3900, -2300],
      [vent.x + 900, vent.y + 200], [vent.x + 400, vent.y + 1100], [vent.x - 900, vent.y + 500], [vent.x - 200, vent.y + 260]],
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
function buildNear(squares, buildings, type, x, y, more = {}) {
  const at = spotNear(squares, buildings, type, x, y);
  if (!at) return null;
  const p = canPlace(squares, buildings, type, at[0], at[1]);
  const b = { type, i: at[0], j: at[1], ...(type === "miner" ? { ore: p.ore, hopper: 0 } : {}), ...more };
  buildings.push(b);
  return b;
}
/** One more drone hub next to every factory building no hub reaches yet. */
function cover(squares, buildings) {
  const f = new Factory({ research: { lvl: { automation: 1 } } }), wanted = new Set(["miner", "smelter", "press", "assembler", "lab", "storage"]);
  for (let tries = 0; tries < 6; tries++) {
    f.setup(buildings);
    const left = buildings.find((b) => wanted.has(b.type) && !f.hubOf.has(b) && far(b, buildings));
    if (!left) return;
    const c = centreOf(left);
    if (!buildNear(squares, buildings, "hub", c.x, c.y, { drones: 3 })) return;
  }
}
// Only the vent's factory: not the first base's miners by the pod.
const far = (b, buildings) => { const c = centreOf(b), d = centreOf(buildings.find((o) => o.type === "thermal")); return Math.hypot(c.x - d.x, c.y - d.y) < 1400; };

/** Pylons from every building without power towards the nearest building that gives power, until it has power. */
function wire(squares, buildings) {
  for (let tries = 0; tries < 12; tries++) {
    const net = powerNet(buildings);
    const dark = buildings.find((b) => BUILD[b.type].power < 0 && !(net.sat.get(b) > 0));
    if (!dark) return;
    const c = centreOf(dark), src = buildings.filter((b) => BUILD[b.type].power > 0)
      .map((b) => ({ b, d: Math.hypot(centreOf(b).x - c.x, centreOf(b).y - c.y) })).sort((a, b) => a.d - b.d)[0];
    if (!src) return;
    const o = centreOf(src.b), k = Math.min(1, (3 * SQ) / src.d);
    if (!buildNear(squares, buildings, "pylon", c.x + (o.x - c.x) * k, c.y + (o.y - c.y) * k)) return;
  }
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
  if (id !== "20min") {
    const m2 = buildNear(sq, built, "miner", copper.x, copper.y);
    if (m2) buildNear(sq, built, "solar", (m2.i + 0.5) * SQ, (m2.j + 2.5) * SQ);
    tools.battery = true;
    pack = { scrap: 14, iron: 22, copper: 15, core: 3 };
  }
  for (const b of built) if (b.type === "miner") b.hopper = 8;
  const taken = new Set(gone), found2 = part.found.filter((f) => !taken.has(f[0])); // picked up: off the map
  const out = { ...part, found: found2, gone, built, pack, tools, bat: id === "20min" ? 80 : 110, hull: 100, collected: id === "20min" ? 24 : 60 };
  if (id === "2h") Object.assign(out, factoryAtVent(world, sq, built));
  return out;
}

/**
 * Two hours in: a second base by the vent, linked to the first by portals, and the first factory around it. Ore from
 * the vent's own veins goes by drone to the smelters, bars to the presses, plates and wire to the assembler and the
 * research center, and the rest into storage. Automation is researched; battery capacity is under way.
 */
function factoryAtVent(world, sq, built) {
  const vent = world.starterAt("vent"), by = (id) => world.starters.find((t) => t.id === id);
  const iron = by("start:iron2"), copper = by("start:copper2");
  const home = built.find((b) => b.type === "dock"), hc = centreOf(home);
  // The first base grows: a portal and a storage unit by the dock.
  buildNear(sq, built, "solar", hc.x - 200, hc.y + 40);
  buildNear(sq, built, "portal", hc.x - 150, hc.y + 150, { name: "Crash site" });
  buildNear(sq, built, "storage", hc.x + 120, hc.y + 170, { inv: { scrap: 30, iron: 20, copper: 12 } });
  // The vent base: a dock beside the vent, the thermal tap on it, a portal, storage and the fabricator.
  const dock = buildNear(sq, built, "dock", vent.x - 60, vent.y + 300);
  const dc = centreOf(dock);
  buildNear(sq, built, "thermal", vent.x, vent.y);
  buildNear(sq, built, "portal", dc.x - 190, dc.y + 60, { name: "Vent" });
  buildNear(sq, built, "storage", dc.x + 60, dc.y + 190, { inv: { ironbar: 24, copperbar: 16, plate: 12, wire: 20 } });
  buildNear(sq, built, "fab", dc.x + 230, dc.y + 40);
  // Miners on the vent's veins, a smelter for each ore, presses, an assembler and the research center between them.
  for (const v of [iron, copper]) for (let k = 0; k < 2; k++) { const m = buildNear(sq, built, "miner", v.x, v.y); if (m) m.hopper = 6; }
  const mid = (a, b, t) => [a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t];
  buildNear(sq, built, "smelter", ...mid(iron, vent, 0.45), { recipe: "ironbar", inv: { iron: 4 }, out: { ironbar: 3 } });
  buildNear(sq, built, "smelter", ...mid(copper, vent, 0.45), { recipe: "copperbar", inv: { copper: 4 }, out: { copperbar: 2 } });
  buildNear(sq, built, "press", vent.x - 260, vent.y - 120, { recipe: "plate", inv: { ironbar: 2 } });
  buildNear(sq, built, "press", vent.x + 230, vent.y - 260, { recipe: "wire", inv: { copperbar: 2 } });
  buildNear(sq, built, "assembler", vent.x + 330, vent.y + 60, { recipe: "circuit", inv: { plate: 2, wire: 6 }, out: { circuit: 2 } });
  buildNear(sq, built, "lab", vent.x - 380, vent.y + 120, { inv: { circuit: 2, scrap: 4 } });
  buildNear(sq, built, "hub", ...mid(iron, vent, 0.6), { drones: 3 });
  buildNear(sq, built, "hub", ...mid(copper, vent, 0.6), { drones: 3 });
  cover(sq, built);
  wire(sq, built);
  const vc = centreOf(dock);
  return {
    x: Math.round(vc.x + 40), y: Math.round(vc.y + 110), home: dock.i + "," + dock.j,
    pack: { scrap: 20, iron: 30, copper: 24, core: 6, ironbar: 12, copperbar: 10, plate: 8, wire: 12, circuit: 3, frame: 1, drone: 1 },
    factory: { research: { cur: "battery", prog: { battery: 4 }, lvl: { automation: 1 } }, made: { ironbar: 86, copperbar: 54, plate: 40, wire: 60, circuit: 12 }, delivered: 240 },
    collected: 180,
  };
}
// The battery a scenario starts with is checked against this, so it can't be more than you could have.
export const MAX_BAT = 100 + BATTERY.module;
