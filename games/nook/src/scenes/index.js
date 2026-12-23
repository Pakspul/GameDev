// Every puzzle: seven places with three each. The first of a place has the place's own name as its id ("canal"), the
// others a number after it ("canal-2"). In the order they come up: a first look everywhere, then the second puzzles,
// then the third. A scene may have `edits`: lines from the editor on the phone (?editor, "Copy"), pasted in its file as
// they are; they are applied here (applyEdits in src/hide.js).
import { CANAL } from "./canal.js";
import { HARBOUR } from "./harbour.js";
import { NIGHT } from "./night.js";
import { MILL } from "./mill.js";
import { LIGHTS } from "./lights.js";
import { WINTER } from "./winter.js";
import { MILLNIGHT } from "./millnight.js";
import { PUZZLES } from "./puzzles.js";
import { applyEdits } from "../hide.js";
/** The places, in the order they open. */
const PLACES = [CANAL, HARBOUR, NIGHT, MILL, LIGHTS, WINTER, MILLNIGHT].map((s) => ({ ...s, place: s.id, no: 1 }));
export const SCENES = [...PLACES, ...PUZZLES].map((s) => (s.edits ? { ...s, things: applyEdits(s.things, s.edits) } : s));
export const sceneOf = (id) => SCENES.find((s) => s.id === id);
/** The puzzles of one place, the first one first. */
export const puzzlesOf = (place) => SCENES.filter((s) => s.place === place);
