// Map 2, where the river splits the town: the metro still gets there, minutes after the stations are ordered.
import assert from "node:assert/strict";
import { pace } from "./pace.mjs";

pace(2, (c, at) => { at(32); assert.ok(c.lines.length > 0, "a metro line"); assert.ok(c.s.counts.riders > 100, `riders: ${c.s.counts.riders}`); }, ["cars"]);   // cars come after half an hour here
