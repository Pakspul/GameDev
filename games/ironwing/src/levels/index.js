// The campaign: worlds → regions → levels (docs/IRONWING.md, "Worlds and regions"). Only Earth's Sahara
// has levels for now. Each campaign entry is a level file; `next` says what finishing it opens. After level 3
// the route splits: Red Mesa (harder, pays more) or Old River (easier, pays less). Either one opens level 5.
//
// A region is `ready` when its ground can be drawn (ground.js has a maker for it): only then can it be flown,
// in the campaign or from the level selector.
import dustline from "./dustline.js";
import saltflats from "./saltflats.js";
import glasscanyon from "./glasscanyon.js";
import redmesa from "./redmesa.js";
import oldriver from "./oldriver.js";
import furnace from "./furnace.js";
import { GROUND, groundLevel as makeGround } from "./ground.js";

export const LEVELS = { dustline, saltflats, glasscanyon, redmesa, oldriver, furnace };

/** The Sahara in the order on screen, with the short label on the map. */
export const CAMPAIGN = [
  { id: "dustline", label: "1", next: ["saltflats"] },
  { id: "saltflats", label: "2", next: ["glasscanyon"] },
  { id: "glasscanyon", label: "3", next: ["redmesa", "oldriver"] },
  { id: "redmesa", label: "4A", next: ["furnace"] },
  { id: "oldriver", label: "4B", next: ["furnace"] },
  { id: "furnace", label: "5", next: [] },
];
export const FIRST = "dustline";

/** Every world with its regions, in order. A region's `levels` are campaign entries. */
export const WORLDS = [
  { id: "earth", regions: ["sahara", "europe", "mountains", "northpole"] },
  { id: "space", regions: ["orbit", "moon", "asteroids"] },
  { id: "unknown", regions: [] },
].map((w) => ({
  id: w.id,
  regions: w.regions.map((id) => ({ id, world: w.id, ready: !!GROUND[id], levels: CAMPAIGN.filter((c) => LEVELS[c.id].region === id) })),
}));
/** Every region by id. */
export const REGIONS = Object.fromEntries(WORLDS.flatMap((w) => w.regions.map((r) => [r.id, r])));

/** A region's ground-only level ("ground-<region>"), or null if it can't be drawn yet. */
export const groundLevel = (id) => (REGIONS[id] ? makeGround(REGIONS[id]) : null);

/** Which levels can be played, given the finished ones ({ id: result }). */
export function openLevels(done) {
  const open = new Set([FIRST]);
  for (const c of CAMPAIGN) if (done[c.id]) c.next.forEach((n) => open.add(n));
  return open;
}
/** The level to play next: the first open one not finished yet, else the last open one. */
export function nextLevel(done) {
  const open = openLevels(done);
  const todo = CAMPAIGN.find((c) => open.has(c.id) && !done[c.id]);
  return todo ? todo.id : [...open].pop();
}
