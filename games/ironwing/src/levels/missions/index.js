// Hand-made missions: special levels at a set depth of a region, with a set piece and a story line (the army
// base raid, the dam, the submarine). A mission takes the place of that depth's generated level: it keeps the
// generated level's id ("europe-7"), so saving and progress don't change, and the region's threat at that depth
// sets its hit points, fire, damage and pay, like any generated level (index.js getLevel → missionLevel).
//
// A mission file looks like a hand-made level file without hp, pay, fire and dmg:
//   export default { name: "harbour", region: "europe", n: 7, length, seed, boss, map: { features }, script }
// Its texts are "mission.<name>" (the title) and "mission.<name>.what" (one line for the lobby), in strings.js.
// Register it in MISSIONS below. The depth must not be a gate level (index.js gateOf) unless it has a boss.
import dam from "./dam.js";

import submarine from "./submarine.js";
import harbour from "./harbour.js";

export const MISSIONS = [
  harbour, // Europe 7
  submarine, // North Pole 5
  dam,      // the Mountains 10: the dam, gate to the North Pole
];

/** The mission at depth n of a region, or null. */
export const missionAt = (region, n) => MISSIONS.find((m) => m.region === region && m.n === n) || null;
