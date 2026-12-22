// Map 1, on to the big city: metro over and under, skyscrapers, and every goal done within the hour.
import assert from "node:assert/strict";
import { pace } from "./pace.mjs";

pace(1, (c, at) => {
  at(52); assert.equal(c.goalAt(), null, "every goal can be done"); assert.ok(c.sky >= 4, `skyscrapers: ${c.sky}`);
  assert.ok(c.lines.length >= 2 && c.lines.some((l) => l.down) && c.lines.some((l) => !l.down), "a line over the ground and one under it"); assert.ok(c.money.metro > 0 && c.money.office > 0);
});
