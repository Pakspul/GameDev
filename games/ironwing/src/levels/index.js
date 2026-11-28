// The campaign: worlds → regions → levels (docs/IRONWING.md, "Worlds and regions" and "Endless regions").
//
// Every region is a ladder of levels without an end, numbered from 1. The Sahara's first five depths are made
// by hand (labels 1, 2, 3, 4A/4B, 5: after level 3 the route splits into Red Mesa, harder and better paid, or
// Old River, easier; either opens The Furnace). Everything else comes from the generator (generate.js), with
// ids like "sahara-6" or "europe-1".
//
// A region opens when you beat its gate boss in the region before it (The Furnace for Europe, level
// THREAT.gate for the others); open regions stay open. A region is `ready` when its ground can be drawn
// (ground.js has a maker for it): only then can it be flown. Threat per level: config.js THREAT.
import dustline from "./dustline.js";
import saltflats from "./saltflats.js";
import glasscanyon from "./glasscanyon.js";
import redmesa from "./redmesa.js";
import oldriver from "./oldriver.js";
import furnace from "./furnace.js";
import { THREAT, PARTS } from "../config.js";
import { GROUND, groundLevel as makeGround } from "./ground.js";
import { generateLevel, missionLevel, genId, isBossLevel } from "./generate.js";
import { missionAt } from "./missions/index.js";
import { expandBases } from "./bases.js";
export { missionAt };

/** The hand-made levels, with their army base lines (bases.js) expanded. */
export const LEVELS = Object.fromEntries(Object.entries({ dustline, saltflats, glasscanyon, redmesa, oldriver, furnace }).map(([k, L]) => [k, expandBases(L)]));

/** The Sahara's hand-made levels in the order on screen, with their depth and the short label on the map. */
export const CAMPAIGN = [
  { id: "dustline", label: "1", n: 1, next: ["saltflats"] },
  { id: "saltflats", label: "2", n: 2, next: ["glasscanyon"] },
  { id: "glasscanyon", label: "3", n: 3, next: ["redmesa", "oldriver"] },
  { id: "redmesa", label: "4A", n: 4, next: ["furnace"] },
  { id: "oldriver", label: "4B", n: 4, next: ["furnace"] },
  { id: "furnace", label: "5", n: 5, next: [] },
];
export const FIRST = "dustline";
/** The deepest hand-made level of the Sahara; generated Sahara levels start after it. */
export const HAND_DEPTH = 5;

/** Every world with its regions, in order. A region's `levels` are its hand-made campaign entries. */
export const WORLDS = [
  { id: "earth", regions: ["sahara", "europe", "mountains", "northpole"] },
  { id: "space", regions: ["orbit", "moon", "asteroids"] },
  { id: "unknown", regions: [] },
].map((w) => ({
  id: w.id,
  regions: w.regions.map((id) => ({ id, world: w.id, ready: !!GROUND[id], levels: CAMPAIGN.filter((c) => LEVELS[c.id].region === id) })),
}));
/** Every region by id, and all of them in the order they open. */
export const REGIONS = Object.fromEntries(WORLDS.flatMap((w) => w.regions.map((r) => [r.id, r])));
export const ORDER = WORLDS.flatMap((w) => w.regions.map((r) => r.id));
/** The region before `id` (whose gate boss opens it), or null for the Sahara. */
export const prevRegion = (id) => ORDER[ORDER.indexOf(id) - 1] || null;
/** The number of the level whose boss opens the next region. */
export const gateOf = (id) => (id === "sahara" ? HAND_DEPTH : THREAT.gate);
/** The first generated level number of a region (the Sahara's come after the hand-made ones). */
export const firstGen = (id) => (id === "sahara" ? HAND_DEPTH + 1 : 1);

/** A region's ground-only level ("ground-<region>"), or null if it can't be drawn yet. */
export const groundLevel = (id) => (REGIONS[id] ? makeGround(REGIONS[id]) : null);

// ---- Threat ---------------------------------------------------------------------------------------------------
const startCache = new Map();
/** The threat of level 1 of a region: gateStep × the threat of the gate boss in the region before. */
export function regionStart(id) {
  if (id === "sahara") return LEVELS.dustline.hp;
  if (!startCache.has(id)) { const p = prevRegion(id); startCache.set(id, threatAt(p, gateOf(p)) * THREAT.gateStep); }
  return startCache.get(id);
}
/** The threat of level n in a region. The Sahara's hand-made levels: their hp (Red Mesa's for depth 4). */
export function threatAt(id, n) {
  if (id === "sahara") {
    if (n <= HAND_DEPTH) return LEVELS[CAMPAIGN.find((c) => c.n === n).id].hp;
    return LEVELS.furnace.hp * Math.pow(THREAT.growth, n - HAND_DEPTH);
  }
  return regionStart(id) * Math.pow(THREAT.growth, n - 1);
}
/** The threat of a level by id (a hand-made level: its own hp). */
export const threatOf = (id) => (LEVELS[id] ? LEVELS[id].hp : parseId(id) ? threatAt(parseId(id).region, parseId(id).n) : 1);

// ---- Level ids ----------------------------------------------------------------------------------------------
/** { region, n, hand } for any level id (hand-made or generated), or null. */
export function parseId(id) {
  if (typeof id !== "string") return null;
  const c = CAMPAIGN.find((e) => e.id === id);
  if (c) return { region: "sahara", n: c.n, hand: true };
  const m = /^([a-z]+)-(\d+)$/.exec(id);
  if (!m || !REGIONS[m[1]]) return null;
  const n = +m[2];
  if (n < firstGen(m[1]) || n > 100000) return null;
  return { region: m[1], n, hand: false };
}
/** The id of level n in a region. Depth 4 of the Sahara is a choice: Red Mesa stands for both. */
export function idAt(region, n) {
  if (region === "sahara" && n <= HAND_DEPTH) return CAMPAIGN.find((c) => c.n === n).id;
  return genId(region, n);
}
const genCache = new Map();
/** The level data for any id: a hand-made file, or a generated level (made once, then kept). */
export function getLevel(id) {
  if (LEVELS[id]) return LEVELS[id];
  if (genCache.has(id)) return genCache.get(id);
  const p = parseId(id);
  const m = p && !p.hand && REGIONS[p.region].ready ? missionAt(p.region, p.n) : null;
  const L = m ? missionLevel(m, REGIONS[p.region], p.n, threatAt(p.region, p.n))
    : p && REGIONS[p.region].ready ? generateLevel(REGIONS[p.region], p.n, threatAt(p.region, p.n)) : null;
  if (L) { if (genCache.size > 64) genCache.clear(); genCache.set(id, L); }
  return L;
}
export { isBossLevel };

// ---- Progress (done: { id: result }) ------------------------------------------------------------------------
/** The Sahara's hand-made levels that can be played. */
export function openLevels(done) {
  const open = new Set([FIRST]);
  for (const c of CAMPAIGN) if (done[c.id]) c.next.forEach((n) => open.add(n));
  return open;
}
/** The deepest level number finished in a region (0: none). */
export function deepest(done, region) {
  let d = 0;
  for (const id in done) { const p = parseId(id); if (p && p.region === region && p.n > d) d = p.n; }
  return d;
}
/** Is a region open: the first one, or its gate boss in the region before is beaten. */
export function regionOpen(done, region) {
  if (!REGIONS[region]) return false;
  const p = prevRegion(region);
  return !p || !!done[idAt(p, gateOf(p))];
}
/** The deepest level reached so far that can be started (one past the deepest finished). */
function reach(done, region) { return Math.max(deepest(done, region), firstGen(region) - 1) + 1; }
/** Can level `id` be flown in the campaign: its region open and ready, and the level reached. */
export function playable(done, id) {
  const p = parseId(id);
  if (!p || !REGIONS[p.region].ready || !regionOpen(done, p.region)) return false;
  if (p.hand) return openLevels(done).has(id);
  if (p.region === "sahara" && !done.furnace) return false;
  return p.n <= reach(done, p.region);
}
/** The Sahara's hand-made level to play next: the first open one not finished yet, else the last open one. */
export function nextLevel(done) {
  const open = openLevels(done);
  const todo = CAMPAIGN.find((c) => open.has(c.id) && !done[c.id]);
  return todo ? todo.id : [...open].pop();
}
/** The next level to play in a region: the Sahara's hand-made ones first, then one past the deepest. */
export function nextIn(done, region) {
  if (region === "sahara" && !done.furnace) return nextLevel(done);
  return genId(region, reach(done, region));
}
/** The level after `id` in its region (the result screen's "next level"). */
export function after(done, id) {
  const p = parseId(id);
  if (!p) return null;
  if (p.hand) return id === "furnace" ? genId("sahara", HAND_DEPTH + 1) : nextLevel(done);
  return genId(p.region, p.n + 1);
}
/** The region that beating level `id` opens (its gate boss), or null. */
export function opens(id) {
  const p = parseId(id);
  if (!p || p.n !== gateOf(p.region)) return null;
  return ORDER[ORDER.indexOf(p.region) + 1] || null;
}
/** Where a region can be started from: level 1, and the level after every boss you have beaten there. */
export function checkpoints(done, region) {
  const out = [1];
  for (const id in done) {
    const p = parseId(id);
    if (p && p.region === region && (isBossLevel(p.n) || (region === "sahara" && p.n === HAND_DEPTH)) && !out.includes(p.n + 1)) out.push(p.n + 1);
  }
  return out.sort((a, b) => a - b);
}

/** A saved `done` checked: only levels that exist (hand-made, or generated ids of a known region), each with
 *  stars 0–3 and a share destroyed. Old saves (hand-made ids only) pass as they are. */
export function cleanDone(raw) {
  const out = {};
  if (!raw || typeof raw !== "object") return out;
  for (const id of Object.keys(raw)) {
    const v = raw[id];
    if (!parseId(id) || !v || typeof v !== "object") continue;
    out[id] = { stars: Math.max(0, Math.min(3, v.stars | 0)), pct: Math.max(0, Math.min(100, +v.pct || 0)), diff: v.diff };
  }
  return out;
}

// ---- Blueprints -------------------------------------------------------------------------------------------------
/** Does level `id` end with a boss (a generated boss level, a mission with one, or a hand-made level)? */
export function hasBoss(id) {
  if (LEVELS[id]) return !!LEVELS[id].boss;
  const p = parseId(id);
  if (!p) return false;
  const m = missionAt(p.region, p.n);
  return m ? !!m.boss : isBossLevel(p.n);
}
/** The blueprints that the finished levels in `done` have earned: in every region, one for each boss level beaten
 *  there, the region's blueprint parts (config.js `bp`) in the order PARTS lists them. Old saves get theirs
 *  from the levels they had already beaten. */
export function earnedBlueprints(done) {
  const beaten = {};
  for (const id in done) { const p = parseId(id); if (p && hasBoss(id)) beaten[p.region] = (beaten[p.region] || 0) + 1; }
  const out = [];
  for (const region in beaten) out.push(...Object.keys(PARTS).filter((id) => PARTS[id].bp === region).slice(0, beaten[region]));
  return out;
}
