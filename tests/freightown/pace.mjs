// The autoplayer's pace on one map, held to bands: shared by pace-1.test.mjs and pace-2.test.mjs, which run at the same time.
import test from "node:test";
import assert from "node:assert/strict";
import { GOODS } from "../../games/freightown/src/config.js";
import { City } from "../../games/freightown/src/sim.js";
import { Bot } from "../../games/freightown/src/bot.js";

/** more(city, at) checks what this map is good for; at(m) plays on to minute m and gives the residents.
 *  later: goods this map doesn't get to in that time. */
export function pace(seed, more, later = []) {
  test(`the autoplayer's pace, map ${seed}: a village in 3 minutes, a real city in 25, and cargo that adds up`, () => {
    const c = new City(seed), b = new Bot(c), at = (m) => { b.run(m * 60 - c.s.time); return c.pop; };
    const p3 = at(3), p10 = at(10), p25 = at(25);
    assert.ok(p3 > 60 && p3 < 260, `3 min: ${p3}`); assert.ok(p10 > 300 && p10 < 1000, `10 min: ${p10}`); assert.ok(p25 > 900 && p25 < 5000, `25 min: ${p25}`); assert.ok(c.s.cash > 0);
    more(c, at);
    for (const g of GOODS) { const made = c.s.counts["made." + g] || 0, sold = c.s.counts["sold." + g] || 0; assert.ok(made > 0 || later.includes(g), g + " is made"); assert.ok(sold <= made, `${g}: never more sold (${sold}) than made (${made})`); }
    for (const l of c.lots.values()) for (const o of [l.out, l.inp, l.coming]) for (const g in o) assert.ok(o[g] > -1e-6, `${l.zone} has ${o[g]} ${g}`);
  });
}
