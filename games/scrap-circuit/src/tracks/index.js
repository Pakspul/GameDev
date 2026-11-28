// Every track, in the order they are unlocked for practice. A season's races pick from all of them.
import { buildTrack } from "./build.js";
import rustyard from "./rustyard.js";
import harbour from "./harbour.js";
import dustdevil from "./dustdevil.js";
import neonmile from "./neonmile.js";
import foundry from "./foundry.js";
import icebreak from "./icebreak.js";

export const TRACK_DEFS = [rustyard, harbour, dustdevil, neonmile, foundry, icebreak];
export const TRACK_IDS = TRACK_DEFS.map((d) => d.id);
const built = {};
/** The built track (meshes aside), made once and kept. */
export function track(id) {
  if (!built[id]) built[id] = buildTrack(TRACK_DEFS.find((d) => d.id === id) || TRACK_DEFS[0]);
  return built[id];
}
