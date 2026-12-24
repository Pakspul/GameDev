// Map 2, on to offices and a metro line that people take.
import assert from "node:assert/strict";
import { pace } from "./pace.mjs";

pace(2, (c, at) => { const p = at(40); assert.ok(p > 1800, `40 min: ${p}`); assert.ok(c.money.office > 0, "offices pay rent"); assert.ok(c.lines.length > 0 && c.s.counts.riders > 300 && c.money.metro > 0, `by metro: ${c.s.counts.riders}`); });
