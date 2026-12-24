// The autoplayer's pace on one map, held to bands: shared by pace-1, pace-2 and pace-3.test.mjs, which run at the same time.
import test from "node:test";
import assert from "node:assert/strict";
import { City } from "../../games/freightown/src/city.js";
import { GOODS } from "../../games/freightown/src/config.js";
import { Bot } from "../../games/freightown/src/bot.js";

/** more(city, at) checks what this map is good for; at(m) plays on to minute m and gives the residents. */
export function pace(seed, more = () => {}) {
  test(`the autoplayer's pace, map ${seed}: a village in 3 minutes, a real city in 25, and cargo that adds up`, () => {
    const c = City.start(seed), b = new Bot(c), at = (m) => { while (c.s.time < m * 60 - 0.1) { b.run(Math.min(60, m * 60 - c.s.time)); assert.ok(c.s.cash > 0, `broke at ${c.s.time} s`); } return c.pop; };
    const p3 = at(3), p10 = at(10), p25 = at(25);
    assert.ok(p3 > 60 && p3 < 260, `3 min: ${p3}`); assert.ok(p10 > 250 && p10 < 1000, `10 min: ${p10}`); assert.ok(p25 > 900 && p25 < 5000, `25 min: ${p25}`);
    assert.ok(c.s.goal >= 8, `goals: ${c.s.goal}`); assert.ok(c.s.counts.level2 > 10); more(c, at);
    for (const g of GOODS) { const made = c.s.counts["made." + g] || 0, sold = c.s.counts["sold." + g] || 0; assert.ok(sold <= made + 1e-6, `${g}: never more sold (${sold}) than made (${made})`); }
    for (const l of c.lots.values()) { assert.ok(l.out > -1e-6, `${l.kind} has ${l.out}`); for (const g in l.stock) assert.ok(l.stock[g] > -1e-6, `${l.kind} has ${l.stock[g]} ${g}`); } assert.ok((c.traffic.towed || 0) < 15, `towed: ${c.traffic.towed}`);
  });
}
