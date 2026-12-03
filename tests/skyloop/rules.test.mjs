// Skyloop's rules in Node, no browser: merging, moving and swapping, who flies, laps paying, buying and its
// prices, crates, turbo, airfields, scrapping, the time away, saving, and the balance (the autoplayer must
// reach the first airfield and the last plane within set times, so a change to the numbers can't quietly
// make the game drag on or fly by).
//
//   npm run test:skyloop
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CONFIG, fieldMult } from "../../games/skyloop/src/config.js";
import { Sky, short } from "../../games/skyloop/src/core.js";
import { autoplay } from "../../games/skyloop/src/bot.js";
import { PLANES } from "../../games/skyloop/src/planes.js";

/** A sky with the given stands (12 numbers, padded with zeros) and no crate coming soon. */
function sky(pads, extra = {}) {
  const p = pads.concat(Array(12).fill(0)).slice(0, 12);
  const s = new Sky({ pads: p, best: Math.max(1, ...p.map(Math.abs)), crateIn: 1e9, ...extra });
  s.events.length = 0;
  return s;
}

test("a new game: two tier-1 planes, both in the air", () => {
  const s = new Sky();
  assert.deepEqual(s.pads.filter((t) => t), [1, 1]);
  assert.equal(s.fly.size, 2);
  assert.equal(s.slots, CONFIG.airfields[0].slots);
});

test("two planes of one tier merge into the next; the turbo charges", () => {
  const s = sky([3, 3, 5]);
  assert.equal(s.dropKind(0, 1), "merge");
  assert.equal(s.drop(0, 1), "merge");
  assert.deepEqual(s.pads.slice(0, 3), [0, 4, 5]);
  assert.equal(s.charge, 1);
  assert.equal(s.merges, 1);
  assert.ok(s.events.some((e) => e.type === "merge" && e.pad === 1 && e.tier === 4));
});

test("a new best plane pays a lap of itself, fills the turbo and is announced", () => {
  const s = sky([4, 4]);
  const before = s.coins;
  s.drop(0, 1);
  assert.equal(s.best, 5);
  assert.equal(s.coins - before, s.lapValue(5) * CONFIG.bestLaps);
  assert.equal(s.charge, CONFIG.turbo.need);
  assert.ok(s.events.some((e) => e.type === "best" && e.tier === 5));
});

test("move onto a free stand, swap with another tier, never onto a crate, never past the last tier", () => {
  const s = sky([2, 0, 5, -3, CONFIG.tiers, CONFIG.tiers]);
  assert.equal(s.drop(0, 1), "move");
  assert.deepEqual(s.pads.slice(0, 3), [0, 2, 5]);
  assert.equal(s.drop(1, 2), "swap");
  assert.deepEqual(s.pads.slice(0, 3), [0, 5, 2]);
  assert.equal(s.dropKind(1, 3), null, "a crate is not a target");
  assert.equal(s.dropKind(3, 1), null, "a crate can't be dragged");
  assert.equal(s.dropKind(4, 5), "swap", "two of the last plane don't merge");
  assert.equal(s.dropKind(1, 1), null);
});

test("the best planes fly, as many as the airfield allows; ties keep the ones already flying", () => {
  const s = sky([1, 2, 3, 4, 5, 6]);
  assert.deepEqual([...s.fly.keys()].sort(), [2, 3, 4, 5]);
  s.pads[0] = 3; // a second tier 3 shows up: the one already flying stays up
  s.syncFly();
  assert.ok(s.fly.has(2) && !s.fly.has(0));
  s.drop(5, 11); // moving a flying plane keeps it where it was on the loop
  assert.ok(s.fly.has(11) && !s.fly.has(5));
});

test("planes spread out round the loop", () => {
  const s = sky([5, 5, 5, 5]);
  const ph = [...s.fly.values()].sort((a, b) => a - b);
  for (let i = 1; i < ph.length; i++) assert.ok(ph[i] - ph[i - 1] > 0.15, `phases ${ph}`);
});

test("each lap pays the plane's value, at the airfield's multiplier", () => {
  const s = sky([3]);
  s.fly.set(0, 0);
  s.tick(CONFIG.lap * 2 + 0.01);
  assert.equal(s.coins, 2 * s.lapValue(3));
  assert.equal(s.lapValue(3), Math.round(Math.pow(CONFIG.value.growth, 2)));
  const far = sky([3], { field: 3 });
  assert.equal(far.lapValue(3), Math.round(Math.pow(CONFIG.value.growth, 2) * fieldMult(3)));
  assert.ok(Math.abs(s.income() - s.lapValue(3) / CONFIG.lap) < 1e-9);
});

test("turbo: only when charged, faster laps, runs out", () => {
  const s = sky([2]);
  assert.equal(s.turbo(), false);
  s.charge = CONFIG.turbo.need;
  assert.equal(s.turbo(), true);
  assert.equal(s.charge, 0);
  s.fly.set(0, 0);
  s.tick(CONFIG.lap / CONFIG.turbo.speed + 0.01);
  assert.equal(s.coins, s.lapValue(2), "a lap in a turbo's time");
  s.tick(CONFIG.turbo.secs);
  assert.equal(s.turboLeft, 0);
  assert.ok(s.events.some((e) => e.type === "turbo" && e.on === false));
});

test("buying: the shop sells up to best − shopBack, prices climb per plane bought, needs coins and a stand", () => {
  const s = sky([8], { coins: 1e9 });
  assert.equal(s.shopTop, 8 - CONFIG.shopBack);
  assert.equal(s.buyTier(), s.shopTop);
  const p0 = s.price(5);
  assert.equal(p0, Math.ceil(CONFIG.price.base * Math.pow(CONFIG.price.growth, 4)));
  assert.equal(s.buy(5), 1);
  assert.equal(s.coins, 1e9 - p0);
  assert.equal(s.price(5), Math.ceil(CONFIG.price.base * Math.pow(CONFIG.price.growth, 4) * CONFIG.price.perBuy));
  assert.equal(s.buy(6), -1, "above the shop's top");
  const poor = sky([8], { coins: 0 });
  assert.equal(poor.buy(), -1);
  const full = sky(Array(12).fill(1), { coins: 1e9 });
  assert.equal(full.buy(), -1);
  assert.equal(sky([1]).shopTop, 1, "always at least tier 1");
});

test("gift crates land on free stands, at most two, and open into a plane", () => {
  const s = sky([9, 9, 9, 9, 9, 9, 9, 9, 9], { crateIn: 1 });
  s.tick(1.1);
  const crates = () => s.pads.filter((t) => t < 0);
  assert.equal(crates().length, 1);
  assert.equal(crates()[0], -(9 - CONFIG.crate.back));
  s.tick(CONFIG.crate.every * 3);
  assert.equal(crates().length, CONFIG.crate.max);
  const at = s.pads.findIndex((t) => t < 0);
  assert.equal(s.open(at), true);
  assert.equal(s.pads[at], 9 - CONFIG.crate.back);
  assert.equal(s.open(at), false);
});

test("reaching an airfield's goal moves on: more planes in the air, more per lap, nothing reset", () => {
  const g = CONFIG.airfields[0].goal;
  const s = sky([g - 1, g - 1, 2, 2, 2, 2, 2]);
  s.drop(0, 1);
  assert.equal(s.field, 1);
  assert.equal(s.slots, CONFIG.airfields[1].slots);
  assert.equal(s.fly.size, CONFIG.airfields[1].slots);
  assert.equal(s.pads[1], g);
  assert.ok(s.events.some((e) => e.type === "airfield" && e.field === 1));
});

test("scrapping pays part of the tier's first price", () => {
  const s = sky([6, 2]);
  const v = s.sellValue(0);
  assert.equal(v, Math.floor(CONFIG.price.base * Math.pow(CONFIG.price.growth, 5) * CONFIG.sellBack));
  assert.equal(s.sell(0), v);
  assert.equal(s.pads[0], 0);
  assert.equal(s.sell(0), 0);
});

test("time away pays the offline rate, capped, and nothing below the minimum", () => {
  const s = sky([5, 5]);
  const rate = s.income();
  assert.equal(s.away(CONFIG.offline.min - 1), 0);
  assert.equal(s.away(3600), Math.floor(rate * CONFIG.offline.rate * 3600));
  const c = s.coins;
  assert.equal(s.away(CONFIG.offline.max * 10), Math.floor(rate * CONFIG.offline.rate * CONFIG.offline.max));
  assert.ok(s.coins > c);
});

test("a game saves and loads the same", () => {
  const s = sky([7, 3, -2, 0, 5], { coins: 1234, field: 1, charge: 4, turboLeft: 3 });
  s.bought = { 2: 3 };
  const t = new Sky(JSON.parse(JSON.stringify(s.toJSON())));
  assert.deepEqual(t.toJSON(), s.toJSON());
  assert.deepEqual([...t.fly.keys()].sort(), [...s.fly.keys()].sort());
});

test("big numbers stay short", () => {
  assert.equal(short(999), "999");
  assert.equal(short(1234), "1.23K");
  assert.equal(short(45_600_000), "45.6M");
  assert.equal(short(7.89e9), "7.89B");
  assert.equal(short(1e12), "1.00T");
  assert.equal(short(2.5e15), "2.50aa");
});

test("every tier has a plane and a name in both languages", () => {
  const dict = {};
  globalThis.I18n = { add: (d) => Object.assign(dict, d), apply() {} };
  new Function(readFileSync(new URL("../../games/skyloop/strings.js", import.meta.url), "utf8"))();
  delete globalThis.I18n;
  for (let t = 1; t <= CONFIG.tiers; t++) {
    const p = PLANES[t];
    assert.ok(p && p.c && (p.body || p.special), `plane ${t}`);
    for (const e of p.engines || []) assert.ok(["prop", "jet", "rotor"].includes(e.kind) && e.r > 0, `plane ${t} engine`);
    for (const lang of ["en", "nl"]) assert.ok(dict[lang]["p." + t], `${lang} name of ${t}`);
  }
  for (const f of CONFIG.airfields) for (const lang of ["en", "nl"]) assert.ok(dict[lang]["field." + f.id]);
});

test("balance: the autoplayer reaches the first airfield in minutes and the last plane in hours", () => {
  const s = new Sky();
  const { reached } = autoplay(s, 20 * 3600, 2);
  const min = (t) => reached[t] / 60;
  assert.ok(min(CONFIG.airfields[0].goal) >= 1.5 && min(CONFIG.airfields[0].goal) <= 8, `first airfield at ${min(CONFIG.airfields[0].goal)} min`);
  assert.ok(min(10) >= 6 && min(10) <= 25, `tier 10 at ${min(10)} min`);
  assert.ok(reached[CONFIG.tiers] != null, "the last plane is reached");
  assert.ok(min(CONFIG.tiers) >= 4 * 60 && min(CONFIG.tiers) <= 10 * 60, `the last plane at ${min(CONFIG.tiers) / 60} h`);
  // Every step takes longer than the one before, roughly: the last ones take far longer than the first ones.
  assert.ok(reached[30] - reached[29] > 5 * (reached[10] - reached[9]));
});
