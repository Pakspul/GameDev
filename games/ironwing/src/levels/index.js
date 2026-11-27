// The campaign: sector 1 (the desert) for now. Each entry is a level file; `next` says what finishing it
// opens. After level 3 the route splits: Red Mesa (harder, pays more) or Old River (easier, pays less).
// Either one opens level 5.
import dustline from "./dustline.js";
import saltflats from "./saltflats.js";
import glasscanyon from "./glasscanyon.js";
import redmesa from "./redmesa.js";
import oldriver from "./oldriver.js";
import furnace from "./furnace.js";

export const LEVELS = { dustline, saltflats, glasscanyon, redmesa, oldriver, furnace };

/** Sector 1 in the order on screen, with the short label on the map. */
export const CAMPAIGN = [
  { id: "dustline", label: "1", next: ["saltflats"] },
  { id: "saltflats", label: "2", next: ["glasscanyon"] },
  { id: "glasscanyon", label: "3", next: ["redmesa", "oldriver"] },
  { id: "redmesa", label: "4A", next: ["furnace"] },
  { id: "oldriver", label: "4B", next: ["furnace"] },
  { id: "furnace", label: "5", next: [] },
];
export const FIRST = "dustline";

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
