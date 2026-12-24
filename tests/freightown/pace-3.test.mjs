// Map 3, on to the late game: stone and sand from land that's bought, concrete, glass, and the first skyscraper.
import assert from "node:assert/strict";
import { pace } from "./pace.mjs";

pace(3, (c, at) => { const p = at(52); assert.ok(p > 2500, `52 min: ${p}`); for (const g of ["concrete", "glass"]) assert.ok(c.s.counts["made." + g] > 10, g + " is made"); assert.ok(c.s.counts.level4 >= 1 && c.sky >= 1, "a skyscraper"); assert.ok(c.bought >= 3); });
