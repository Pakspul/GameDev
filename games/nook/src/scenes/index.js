// The scenes, in the order they open. A scene may have `edits`: lines from the editor on the phone (?editor, "Copy"),
// pasted in its file as they are; they are applied here (applyEdits in src/hide.js).
import { CANAL } from "./canal.js";
import { HARBOUR } from "./harbour.js";
import { NIGHT } from "./night.js";
import { MILL } from "./mill.js";
import { LIGHTS } from "./lights.js";
import { WINTER } from "./winter.js";
import { applyEdits } from "../hide.js";
export const SCENES = [CANAL, HARBOUR, NIGHT, MILL, LIGHTS, WINTER].map((s) => (s.edits ? { ...s, things: applyEdits(s.things, s.edits) } : s));
export const sceneOf = (id) => SCENES.find((s) => s.id === id);
