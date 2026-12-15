// TBD's base: the build grid, buildings, bases, the power grid, the pack, crafting and the goals.
// Pure logic, no browser, so Node tests can run it (tests/tbd/base.test.mjs).
//
// The build grid is square, SQ wu per square, fixed to the world (square i, j covers x in [i·SQ, (i+1)·SQ)).
// Every square has a kind, worked out from the planet:
//   free     anything but a miner or a thermal tap can go here
//   ore      a vein runs through it: miners only (iron or copper, by the vein)
//   vent     a cold vent: a thermal tap only
//   ice      a frozen lake: nothing can be built on it (unless a vein runs through: then it's ore)
//   blocked  under something solid (the pod, a wreck, a nest…)
// Buildings take w × h squares. A charging dock is the main building of a base: base buildings (storage, portal,
// fabricator) only go within BASE.r squares of a dock, and docks keep BASE.apart squares from each other.
// Power is a grid: buildings within POWER_R squares of each other (edge to edge) are connected, a pylon reaches
// further; every connected group shares its power, and when it needs more than it has, everything in it runs slower.
// See docs/games/tbd/FIRST-20-MINUTES.md and docs/games/tbd/BASES-AND-FACTORY.md.
import { SQ, BUILD, PACK, PACK_DEFAULT, POWER_R, BASE, CRAFT, RECIPES } from "./config.js";
import { T, VEINS, distTo } from "./world.js";

/** Every item, in the order the pack and storage list them. */
export const ITEMS = ["scrap", "cell", "iron", "copper", "core", "ironbar", "copperbar", "plate", "wire", "circuit", "frame", "drone"];

// ---- Squares -------------------------------------------------------------------------------------------------------

/** The square a world point is in. */
export const squareAt = (x, y) => [Math.floor(x / SQ), Math.floor(y / SQ)];
/** The centre of a square, or of a w × h footprint whose top left square is (i, j). */
export const squareCentre = (i, j, w = 1, h = 1) => ({ x: (i + w / 2) * SQ, y: (j + h / 2) * SQ });

/** What can go on squares, worked out once per square and kept. */
export class Squares {
  constructor(world) { this.world = world; this.cache = new Map(); }

  /** { kind: "free" | "ore" | "vent" | "ice" | "blocked", ore: "iron" | "copper" | null, vein: id | null } */
  at(i, j) {
    const key = i + "," + j;
    let s = this.cache.get(key);
    if (s) return s;
    const w = this.world, cx = (i + 0.5) * SQ, cy = (j + 0.5) * SQ;
    s = { kind: "free", ore: null, vein: null };
    // A vein runs through the square when its seam passes close to the centre (it then crosses the square).
    let best = SQ * 0.56; // about half a square: the seam crosses the square
    for (const t of w.thingsNear(cx, cy, SQ)) {
      if (VEINS.has(t.kind)) {
        const d = distTo(t, cx, cy);
        if (d < best) { best = d; s = { kind: "ore", ore: t.kind, vein: t.id }; }
      }
    }
    if (s.kind !== "ore") {
      for (const t of w.thingsNear(cx, cy, SQ * 1.2)) {
        if (VEINS.has(t.kind) || t.kind === "scrap" || t.kind === "cell") continue;
        const d = Math.hypot(t.x - cx, t.y - cy);
        if (t.kind === "vent" && d < SQ * 0.75) { s = { kind: "vent", ore: null, vein: null }; break; }
        const r = t.kind === "camp" ? 70 : t.kind === "ruin" ? 64 : t.kind === "cave" ? 40 : (t.r || 0);
        if (r && d < r + SQ * 0.45) { s = { kind: "blocked", ore: null, vein: null }; break; }
      }
    }
    if (s.kind === "free") {
      // A frozen lake: count the centre and the four corners, mostly ice means no building. (A vein wins over ice.)
      let ice = 0;
      for (const [x, y] of [[cx, cy], [cx - SQ * 0.4, cy - SQ * 0.4], [cx + SQ * 0.4, cy - SQ * 0.4], [cx - SQ * 0.4, cy + SQ * 0.4], [cx + SQ * 0.4, cy + SQ * 0.4]])
        if (w.sample(x, y).cls === T.ICE) ice++;
      if (ice >= 3) s = { kind: "ice", ore: null, vein: null };
    }
    this.cache.set(key, s);
    if (this.cache.size > 20000) this.cache.delete(this.cache.keys().next().value);
    return s;
  }
}

/** The squares a building of this type covers with its top left square at (i, j). */
export function footprint(type, i, j) {
  const d = BUILD[type], out = [];
  for (let b = 0; b < d.h; b++) for (let a = 0; a < d.w; a++) out.push([i + a, j + b]);
  return out;
}
/** The centre of a building, in wu. */
export const centreOf = (b) => ({ x: (b.i + BUILD[b.type].w / 2) * SQ, y: (b.j + BUILD[b.type].h / 2) * SQ });

/** What a building costs now: the first dock uses the pod's solar cell, every dock after it is built from ore. */
export function costOf(type, buildings) {
  const d = BUILD[type];
  return type === "dock" && d.costMore && buildings.some((b) => b.type === "dock") ? d.costMore : d.cost;
}

/** The dock whose base (BASE.r squares around it) holds the point (x, y), the nearest one if more do; or null. */
export function baseAt(buildings, x, y, margin = 0) {
  let best = null, bd = BASE.r * SQ + margin;
  for (const b of buildings) {
    if (b.type !== "dock") continue;
    const c = centreOf(b), d = Math.hypot(c.x - x, c.y - y);
    if (d <= bd) { bd = d; best = b; }
  }
  return best;
}

/**
 * Can a building of this type go at (i, j)? Returns { ok, why, ore } where why is "ore" (miners only), "noore"
 * (a miner needs a vein), "novent" (a thermal tap needs a vent), "ice", "vent", "blocked", "taken", "mixed" (a miner
 * over two kinds of ore), "nobase" (a base building outside every base), "nearbase" (a dock too close to another).
 */
export function canPlace(squares, buildings, type, i, j) {
  const d = BUILD[type];
  const taken = new Set();
  for (const b of buildings) for (const [a, c] of footprint(b.type, b.i, b.j)) taken.add(a + "," + c);
  let ore = null;
  for (const [a, c] of footprint(type, i, j)) {
    if (taken.has(a + "," + c)) return { ok: false, why: "taken" };
    const s = squares.at(a, c);
    if (d.on === "vent") { if (s.kind !== "vent") return { ok: false, why: s.kind === "free" ? "novent" : s.kind === "ore" ? "ore" : s.kind }; continue; }
    if (s.kind === "ice" || s.kind === "vent" || s.kind === "blocked") return { ok: false, why: s.kind };
    if (d.on === "ore") {
      if (s.kind !== "ore") return { ok: false, why: "noore" };
      if (ore && ore !== s.ore) return { ok: false, why: "mixed" };
      ore = s.ore;
    } else if (s.kind === "ore") return { ok: false, why: "ore" };
  }
  const c = { x: (i + d.w / 2) * SQ, y: (j + d.h / 2) * SQ };
  if (type === "dock") {
    for (const b of buildings) if (b.type === "dock") { const o = centreOf(b); if (Math.hypot(o.x - c.x, o.y - c.y) < BASE.apart * SQ) return { ok: false, why: "nearbase" }; }
  } else if (d.cat === "base" && !baseAt(buildings, c.x, c.y)) return { ok: false, why: "nobase" };
  return { ok: true, why: null, ore };
}

/** Squares between two buildings' footprints, edge to edge (0: touching). */
export function gap(a, b) {
  const A = BUILD[a.type], B = BUILD[b.type];
  const dx = Math.max(0, b.i - (a.i + A.w), a.i - (b.i + B.w));
  const dy = Math.max(0, b.j - (a.j + A.h), a.j - (b.j + B.h));
  return Math.max(dx, dy);
}

/**
 * The power grid. Two buildings are connected when they are within POWER_R squares of each other (edge to edge),
 * or within a pylon's reach when one of them is a pylon. Every connected group is a grid: it sums what its sources
 * give and what its machines need. A grid with enough power runs at full speed; short of power, every machine in it
 * runs at supply / demand. Returns { links: [[a, b], …] (a tree per grid, to draw), sat: Map building → 0..1,
 * powered: Set of machines with any power, grids: [{ supply, demand, sat, members }], gridOf: Map building → grid }.
 */
export function powerNet(buildings) {
  const n = buildings.length, comp = new Array(n).fill(-1), links = [], grids = [], gridOf = new Map(), sat = new Map(), powered = new Set();
  const reach = (a, b) => Math.max(POWER_R, BUILD[a.type].reach || 0, BUILD[b.type].reach || 0);
  const live = (b) => BUILD[b.type].power !== 0 || b.type === "pylon"; // storage has no power at all
  for (let s = 0; s < n; s++) {
    if (comp[s] >= 0 || !live(buildings[s])) continue;
    const g = { supply: 0, demand: 0, sat: 1, members: [] }, queue = [s];
    comp[s] = grids.length;
    while (queue.length) {
      const k = queue.shift(), a = buildings[k];
      g.members.push(a);
      for (let m = 0; m < n; m++) {
        if (comp[m] >= 0 || !live(buildings[m])) continue;
        const b = buildings[m];
        if (gap(a, b) <= reach(a, b)) { comp[m] = grids.length; queue.push(m); links.push([a, b]); }
      }
    }
    for (const b of g.members) { const p = BUILD[b.type].power; if (p > 0) g.supply += p; else g.demand -= p; gridOf.set(b, g); }
    g.sat = g.demand ? Math.min(1, g.supply / g.demand) : 1;
    for (const b of g.members) if (BUILD[b.type].power < 0) { sat.set(b, g.sat); if (g.sat > 0) powered.add(b); }
    grids.push(g);
  }
  return { links, sat, powered, grids, gridOf };
}

// ---- The pack and storage -----------------------------------------------------------------------------------------

/** How many of an item the pack holds at most. */
export const packCap = (item) => PACK[item] ?? PACK_DEFAULT;
/** How many of an item still fit in the pack. */
export const room = (pack, item) => Math.max(0, packCap(item) - (pack[item] || 0));
/** Does the pack hold everything a cost asks for? */
export const canPay = (pack, cost) => Object.entries(cost).every(([k, n]) => (pack[k] || 0) >= n);
/** Take a cost out of the pack (only call after canPay). */
export function pay(pack, cost) { for (const [k, n] of Object.entries(cost)) pack[k] = (pack[k] || 0) - n; }
/** What a cost still needs: [[item, have, need], …] for every item, in the order of the cost. */
export const needs = (pack, cost) => Object.entries(cost).map(([k, n]) => [k, Math.min(n, pack[k] || 0), n]);

/** How many items a storage holds in all. */
export const stored = (b) => Object.values(b.inv || {}).reduce((a, n) => a + n, 0);
/** What the pack and these storages hold together: { item: n }. */
export function funds(pack, stores) {
  const out = { ...pack };
  for (const s of stores) for (const [k, n] of Object.entries(s.inv || {})) out[k] = (out[k] || 0) + n;
  return out;
}
/** Pay a cost from the pack first, then from these storages. Returns false (and takes nothing) when it can't. */
export function payFrom(pack, stores, cost) {
  if (!canPay(funds(pack, stores), cost)) return false;
  for (const [k, n] of Object.entries(cost)) {
    let left = n;
    const p = Math.min(left, pack[k] || 0);
    pack[k] = (pack[k] || 0) - p; left -= p;
    for (const s of stores) {
      if (!left) break;
      const q = Math.min(left, (s.inv && s.inv[k]) || 0);
      if (q) { s.inv[k] -= q; left -= q; if (!s.inv[k]) delete s.inv[k]; }
    }
  }
  return true;
}

// ---- Goals: the pull of the first hours ---------------------------------------------------------------------------

const has = (g, type, n = 1) => g.buildings.filter((b) => b.type === type).length >= n;
const made = (g, item) => (g.made && g.made[item]) || 0;
const lvl = (g, id) => (g.research && g.research[id]) || 0;
const near = (b, p, r) => { const c = centreOf(b); return Math.hypot(c.x - p.x, c.y - p.y) <= r; };

/**
 * The goals in order. The first one not done is shown, with what is still missing. g: { pack, tools, buildings,
 * powered (count of powered miners), collected (ore taken from miners), found (Set of kinds found), made ({ item: n }
 * made by machines), delivered (items moved by drones), research ({ id: level }), vent ({ x, y }: the first vent) }.
 * cost: what the goal is about (shown as chips: have / need), or chips(g): the chips; hint: a key in strings.js.
 * The first nine are the first 20 minutes (FIRST-20-MINUTES.md); the rest the first factory (BASES-AND-FACTORY.md).
 */
export const GOALS = [
  { id: "dock", cost: BUILD.dock.cost, done: (g) => has(g, "dock"), hint: (g) => ((g.pack.cell || 0) ? null : "cell") },
  { id: "drill", cost: CRAFT.drill.cost, done: (g) => !!g.tools.drill },
  { id: "ore", cost: { iron: 8, copper: 4 }, done: (g) => has(g, "miner") || ((g.pack.iron || 0) >= 8 && (g.pack.copper || 0) >= 4) || g.collected > 0, hint: () => "veins" },
  { id: "core", cost: { core: 1 }, done: (g) => has(g, "miner") || (g.pack.core || 0) >= 1, hint: () => "nest" },
  { id: "miner", cost: BUILD.miner.cost, done: (g) => has(g, "miner") },
  { id: "power", cost: BUILD.solar.cost, done: (g) => g.powered > 0 },
  { id: "haul", chips: (g) => [["ore", Math.min(20, g.collected), 20]], done: (g) => g.collected >= 20 },
  { id: "battery", cost: CRAFT.battery.cost, done: (g) => !!g.tools.battery },
  { id: "vent", cost: null, done: (g) => g.found.has("vent"), hint: () => "vent" },
  // The first factory: a second base by the vent, its power, portals home, smelting, drones, research.
  { id: "base2", cost: BUILD.dock.costMore, done: (g) => g.buildings.some((b) => b.type === "dock" && g.vent && near(b, g.vent, 900)), hint: () => "vent" },
  { id: "thermal", cost: BUILD.thermal.cost, done: (g) => has(g, "thermal"), hint: () => "vent" },
  { id: "portal", chips: (g) => [["portal", Math.min(2, g.buildings.filter((b) => b.type === "portal").length), 2]], done: (g) => has(g, "portal", 2) },
  { id: "smelt", chips: (g) => [["ironbar", Math.min(10, made(g, "ironbar")), 10]], done: (g) => made(g, "ironbar") >= 10 || has(g, "hub") },
  { id: "hub", cost: BUILD.hub.cost, done: (g) => (g.delivered || 0) > 0 },
  { id: "storage", cost: BUILD.storage.cost, done: (g) => has(g, "storage") },
  { id: "press", chips: (g) => [["plate", Math.min(10, made(g, "plate")), 10], ["wire", Math.min(10, made(g, "wire")), 10]], done: (g) => made(g, "plate") >= 10 && made(g, "wire") >= 10 },
  { id: "research", chips: (g) => [["lab", Math.min(1, g.buildings.filter((b) => b.type === "lab").length), 1]], done: (g) => lvl(g, "automation") > 0 },
  { id: "circuit", chips: (g) => [["circuit", Math.min(5, made(g, "circuit")), 5]], done: (g) => made(g, "circuit") >= 5 },
  { id: "endless", cost: null, done: (g) => lvl(g, "battery") + lvl(g, "weapons") + lvl(g, "drones") > 0 },
];
/** The first goal not done yet, or null when they all are. */
export const currentGoal = (g) => GOALS.find((x) => !x.done(g)) || null;
/** The chips of a goal: [[item, have, need], …]. */
export const goalChips = (goal, g) => (goal.chips ? goal.chips(g) : goal.cost ? needs(g.funds || g.pack, goal.cost) : []);
/** Recipes a building can run, in order. */
export const recipesOf = (type) => BUILD[type].recipes || [];
export { RECIPES };
