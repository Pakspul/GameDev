// TBD's base: the build grid, buildings, power, the pack, crafting and the goals of the first 20 minutes.
// Pure logic, no browser, so Node tests can run it (tests/tbd/base.test.mjs).
//
// The build grid is square, SQ wu per square, fixed to the world (square i, j covers x in [i·SQ, (i+1)·SQ)).
// Every square has a kind, worked out from the planet:
//   free     anything but a miner can go here
//   ore      a vein runs through it: miners only (iron or copper, by the vein)
//   vent     a cold vent: kept for geothermal later, nothing yet
//   ice      a frozen lake: nothing can be built on it (unless a vein runs through: then it's ore)
//   blocked  under something solid (the pod, a wreck, a nest…)
// Buildings take w × h squares. Power is a simple network: a machine takes power from the nearest source with
// power to spare, within POWER_R squares (edge to edge). See docs/games/tbd/FIRST-20-MINUTES.md.
import { SQ, BUILD, CRAFT, PACK, POWER_R } from "./config.js";
import { T, VEINS, distTo } from "./world.js";

export const ITEMS = ["scrap", "cell", "iron", "copper", "core"];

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

/**
 * Can a building of this type go at (i, j)? Returns { ok, why, ore } where why is "ore" (miners only), "noore"
 * (a miner needs a vein), "ice", "vent", "blocked", "taken", "max", "mixed" (a miner over two kinds of ore).
 */
export function canPlace(squares, buildings, type, i, j) {
  const d = BUILD[type];
  if (d.max && buildings.filter((b) => b.type === type).length >= d.max) return { ok: false, why: "max" };
  const taken = new Set();
  for (const b of buildings) for (const [a, c] of footprint(b.type, b.i, b.j)) taken.add(a + "," + c);
  let ore = null;
  for (const [a, c] of footprint(type, i, j)) {
    if (taken.has(a + "," + c)) return { ok: false, why: "taken" };
    const s = squares.at(a, c);
    if (s.kind === "ice" || s.kind === "vent" || s.kind === "blocked") return { ok: false, why: s.kind };
    if (d.on === "ore") {
      if (s.kind !== "ore") return { ok: false, why: "noore" };
      if (ore && ore !== s.ore) return { ok: false, why: "mixed" };
      ore = s.ore;
    } else if (s.kind === "ore") return { ok: false, why: "ore" };
  }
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
 * Who powers whom: every machine that needs power takes it from the nearest source with power to spare, within
 * POWER_R squares. Returns { links: [[source, machine], …], powered: Set of machines, spare: Map source → spare }.
 */
export function powerNet(buildings) {
  const spare = new Map(), links = [], powered = new Set();
  for (const b of buildings) if (BUILD[b.type].power > 0) spare.set(b, BUILD[b.type].power);
  for (const m of buildings) {
    const need = -BUILD[m.type].power;
    if (!(need > 0)) continue;
    let best = null, bd = 1e9;
    for (const [s, left] of spare) {
      if (left < need) continue;
      const g = gap(s, m);
      if (g <= POWER_R && g < bd) { bd = g; best = s; }
    }
    if (best) { spare.set(best, spare.get(best) - need); links.push([best, m]); powered.add(m); }
  }
  return { links, powered, spare };
}

// ---- The pack ------------------------------------------------------------------------------------------------------

/** How many of an item still fit in the pack. */
export const room = (pack, item, cap = PACK) => Math.max(0, (cap[item] || 0) - (pack[item] || 0));
/** Does the pack hold everything a cost asks for? */
export const canPay = (pack, cost) => Object.entries(cost).every(([k, n]) => (pack[k] || 0) >= n);
/** Take a cost out of the pack (only call after canPay). */
export function pay(pack, cost) { for (const [k, n] of Object.entries(cost)) pack[k] = (pack[k] || 0) - n; }
/** What a cost still needs: [[item, have, need], …] for every item, in the order of the cost. */
export const needs = (pack, cost) => Object.entries(cost).map(([k, n]) => [k, Math.min(n, pack[k] || 0), n]);

// ---- Goals: the pull of the first 20 minutes -----------------------------------------------------------------------

/**
 * The goals in order. The first one not done is shown, with what is still missing. g: { pack, tools, buildings,
 * powered (count of powered miners), collected (ore taken from miners), found (Set of kinds found) }.
 * cost: what the goal is about (shown as chips: have / need); hint: a key in strings.js for where to look.
 */
export const GOALS = [
  { id: "dock", cost: BUILD.dock.cost, done: (g) => g.buildings.some((b) => b.type === "dock"), hint: (g) => ((g.pack.cell || 0) ? null : "cell") },
  { id: "drill", cost: CRAFT.drill.cost, done: (g) => !!g.tools.drill },
  { id: "ore", cost: { iron: 8, copper: 4 }, done: (g) => g.buildings.some((b) => b.type === "miner") || ((g.pack.iron || 0) >= 8 && (g.pack.copper || 0) >= 4) || g.collected > 0, hint: () => "veins" },
  { id: "core", cost: { core: 1 }, done: (g) => g.buildings.some((b) => b.type === "miner") || (g.pack.core || 0) >= 1, hint: () => "nest" },
  { id: "miner", cost: BUILD.miner.cost, done: (g) => g.buildings.some((b) => b.type === "miner") },
  { id: "power", cost: BUILD.solar.cost, done: (g) => g.powered > 0 },
  { id: "haul", cost: { ore: 20 }, done: (g) => g.collected >= 20 },
  { id: "battery", cost: CRAFT.battery.cost, done: (g) => !!g.tools.battery },
  { id: "vent", cost: null, done: (g) => g.found.has("vent"), hint: () => "vent" },
];
/** The first goal not done yet, or null when they all are. */
export const currentGoal = (g) => GOALS.find((x) => !x.done(g)) || null;
