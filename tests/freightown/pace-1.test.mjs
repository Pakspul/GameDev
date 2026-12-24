// Map 1, on to land that's bought and the railway: cargo by train counts, and towers go up.
import assert from "node:assert/strict";
import { pace } from "./pace.mjs";

pace(1, (c, at) => { const p = at(35); assert.ok(p > 1500, `35 min: ${p}`); assert.ok(c.s.counts.rail >= 24, `by train: ${c.s.counts.rail}`); assert.ok(c.bought >= 1, "land bought"); assert.ok(c.s.counts.level3 > 0, "a tower"); for (const g of ["planks", "food", "steel", "furniture", "plastic", "electronics"]) assert.ok(c.s.counts["made." + g] > 0, g + " is made"); });
