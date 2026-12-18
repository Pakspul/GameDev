// Skyloop's rules in Node, no browser: merging, moving and swapping, who flies, laps paying, buying and its
// prices, crates, turbo, airfields, scrapping, the time away, saving, merge chains, balloons, flight orders,
// seasons with stars, perks and weather, and the balance (the autoplayer must
// reach the first airfield and the last plane within set times, so a change to the numbers can't quietly
// make the game drag on or fly by).
//
//   npm run test:skyloop
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CONFIG, fieldMult } from "../../games/skyloop/src/config.js";
import { Sky, short } from "../../games/skyloop/src/core.js";
import { autoplay, seasons } from "../../games/skyloop/src/bot.js";
import { PLANES } from "../../games/skyloop/src/planes.js";

/** A sky with the given stands (12 numbers, padded with zeros), no crate or balloon coming soon and no orders
 *  (pass `orders: undefined` to get them). */
function sky(pads, extra = {}) {
  const p = pads.concat(Array(12).fill(0)).slice(0, 12);
  const s = new Sky({ pads: p, best: Math.max(1, ...p.map(Math.abs)), crateIn: 1e9, balloonIn: 1e9, orders: [], ...extra });
  if (!("orders" in extra)) s.orders = [];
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
  const s = sky([7, 3, -2, 0, 5], { coins: 1234, field: 1, charge: 4, turboLeft: 3, orders: undefined });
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
  assert.ok(min(10) >= 4 && min(10) <= 25, `tier 10 at ${min(10)} min`);
  assert.ok(reached[CONFIG.tiers] != null, "the last plane is reached");
  assert.ok(min(CONFIG.tiers) >= 4 * 60 && min(CONFIG.tiers) <= 10 * 60, `the last plane at ${min(CONFIG.tiers) / 60} h`);
  // Every step takes longer than the one before, roughly: the last ones take far longer than the first ones.
  assert.ok(reached[30] - reached[29] > 5 * (reached[10] - reached[9]));
});

// ---- Merge chains, balloons, orders -------------------------------------------------------------------------

test("quick merges build a chain: from the third on each pays bonus laps, capped; a pause breaks it", () => {
  const s = sky([2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]);
  const c = CONFIG.chain;
  const merge = (a, b) => { s.events.length = 0; s.drop(a, b); return s.events.find((e) => e.type === "chain"); };
  assert.equal(merge(0, 1), undefined);
  assert.equal(merge(2, 3), undefined);
  const third = merge(4, 5);
  assert.equal(third.n, 3);
  assert.equal(third.coins, Math.round(s.lapValue(3) * c.laps));
  merge(6, 7); merge(8, 9);
  const sixth = merge(10, 11);
  assert.equal(sixth.n, 6);
  assert.equal(sixth.coins, Math.round(s.lapValue(3) * c.laps * Math.min(c.cap, 6 - c.from + 1)));
  s.tick(c.gap + 0.1);
  assert.equal(merge(1, 3), undefined, "after a pause the chain starts over");
  assert.equal(s.chain, 1);
});

test("the ground crew doesn't build chains", () => {
  const s = sky([2, 2, 2, 2, 2, 2]);
  for (let i = 0; i < 3; i++) s.crewJob();
  assert.ok(!s.events.some((e) => e.type === "chain"));
});

test("balloons drift by now and then; a tap pays what's in them; untapped they drift off", () => {
  const s = sky([5, 5], { balloonIn: 1 });
  s.tick(1.1);
  assert.ok(s.balloon, "a balloon is up");
  assert.ok(s.events.some((e) => e.type === "balloon"));
  s.balloon.kind = "coins";
  const before = s.coins;
  const e = s.pop();
  assert.equal(e.kind, "coins");
  assert.equal(s.coins - before, e.coins);
  assert.equal(e.coins, Math.round(Math.max(s.income() * CONFIG.balloon.coinSecs, CONFIG.balloon.floor)));
  assert.equal(s.balloon, null);
  assert.equal(s.pop(), null);

  const t = sky([9, 5], { balloonIn: 0.1 });
  t.tick(0.2);
  t.balloon.kind = "crate";
  const c = t.pop();
  assert.equal(t.pads[c.pad], -(9 - CONFIG.balloon.crateBack), "a crate lands");
  const u = sky([5], { balloonIn: 0.1 });
  u.tick(0.2);
  u.balloon.kind = "turbo";
  u.pop();
  assert.ok(u.turboReady, "turbo filled");
  const v = sky([5], { balloonIn: 0.1 });
  v.tick(0.2);
  v.tick(CONFIG.balloon.life + 0.5);
  assert.equal(v.balloon, null);
  assert.ok(v.events.some((e) => e.type === "balloonGone"));
});

test("no balloons and no orders before tier 3", () => {
  const s = new Sky();
  s.tick(CONFIG.balloon.first + 5);
  assert.equal(s.balloon, null);
  assert.equal(s.orders.length, 0);
  s.drop(0, 1); s.pads[2] = 2; s.drop(2, 1);
  assert.equal(s.best, 3);
  assert.equal(s.orders.length, CONFIG.orders.count, "orders come with tier 3");
});

test("flight orders: three different ones, counted as you play, paid and replaced when done", () => {
  const s = sky([6, 6, 4, 4], { orders: undefined, coins: 0 });
  assert.equal(s.orders.length, CONFIG.orders.count);
  assert.equal(new Set(s.orders.map((o) => o.k)).size, CONFIG.orders.count, "no two of a kind");
  s.orders = [{ k: "merge", n: 0, need: 2, crate: false }, { k: "crates", n: 0, need: 3, crate: false }, { k: "buy", n: 0, need: 10, crate: false }];
  s.drop(2, 3);
  assert.equal(s.orders[0].n, 1);
  const before = s.coins;
  s.drop(0, 1);
  const done = s.events.find((e) => e.type === "order");
  assert.ok(done && done.order.k === "merge");
  assert.equal(s.ordersDone, 1);
  assert.ok(done.coins >= CONFIG.orders.floor);
  assert.ok(s.coins - before >= done.coins);
  assert.notEqual(s.orders[0].k, "merge", "the next one is something else");
  assert.equal(s.orders.length, CONFIG.orders.count);

  const t = sky([8], { orders: undefined });
  t.orders = [{ k: "make", tier: 8, n: 0, need: 1, crate: true }];
  t.pads[1] = 7; t.pads[2] = 7;
  t.drop(1, 2);
  const crate = t.events.find((e) => e.type === "order");
  assert.equal(crate.tier, 8 - CONFIG.orders.crateBack);
  assert.equal(t.pads[crate.pad], -crate.tier, "a crate order drops a crate");
});

test("a lucky merge skips a tier", () => {
  const s = sky([4, 4], { perks: { lucky: 5 }, weather: "lucky" });
  s.rnd.chance = () => true;
  s.drop(0, 1);
  assert.equal(s.pads[1], 6);
  assert.ok(s.events.some((e) => e.type === "merge" && e.lucky));
  const top = sky([CONFIG.tiers - 1, CONFIG.tiers - 1], { perks: { lucky: 5 } });
  top.rnd.chance = () => true;
  top.drop(0, 1);
  assert.equal(top.pads[1], CONFIG.tiers, "never past the last plane");
});

test("the ground crew opens crates first, then merges the best pair, on its own clock", () => {
  const s = sky([3, 3, 5, 5, -2], { perks: { crew: 1 } });
  s.crewIn = 0.1;
  s.tick(0.2);
  assert.equal(s.pads[4], 2, "opened the crate");
  s.tick(CONFIG.perk.crew[1]);
  assert.ok(s.pads.includes(6), "merged the fives");
  assert.equal(sky([1]).crewEvery, 0, "no crew without the perk");
});

// ---- Seasons, stars, perks, weather --------------------------------------------------------------------------

test("the Flight School opens with the first plane of the unlock tier, and stays open", () => {
  const u = CONFIG.season.unlock;
  const s = sky([u - 1, u - 1]);
  assert.equal(s.seasonOpen, false);
  assert.equal(s.newSeason(), 0, "no new season before");
  s.drop(0, 1);
  assert.ok(s.seasonOpen);
  assert.ok(s.events.some((e) => e.type === "school"));
  s.newSeason();
  assert.ok(s.seasonOpen, "open in the next season too");
});

test("planes from tier 16 up are worth stars; a new season banks them and resets the season, keeping the rest", () => {
  const from = CONFIG.season.from;
  assert.equal(sky([1]).starsFor(from - 1), 0);
  assert.equal(sky([1]).starsFor(from), 1);
  assert.equal(sky([1]).starsFor(30), 30 - from + 1);
  const s = sky([30, 30, 29, 16, 15, -20], { coins: 1e15, field: 6, stars: 3, perks: { tailwind: 1 }, fastest: 999 });
  const want = 15 + 15 + 14 + 1;
  assert.equal(s.starsPending, want);
  assert.equal(s.newSeason(), want);
  assert.equal(s.stars, 3 + want);
  assert.equal(s.starsEver, want);
  assert.equal(s.season, 2);
  assert.ok(s.weather && CONFIG.weather[s.weather], "a season has weather");
  assert.deepEqual(s.pads, [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
  assert.equal(s.best, 1);
  assert.equal(s.seen, 30, "the hangar remembers");
  assert.equal(s.field, 0);
  assert.equal(s.coins, 50);
  assert.equal(s.clock, 0);
  assert.deepEqual(s.perks, { tailwind: 1 });
  assert.equal(s.fastest, 999);
  assert.ok(s.events.some((e) => e.type === "season" && e.stars === want));
  const w = s.weather;
  s.pads[0] = 25; s.newSeason();
  assert.notEqual(s.weather, w, "never the same weather twice in a row");
});

test("perks cost more each level, need stars, stop at their max, and do what they say", () => {
  const s = sky([5, 5], { stars: 1e6, field: 2, seen: 30 });
  const p = CONFIG.perks.find((x) => x.id === "tailwind");
  assert.equal(s.perkCost("tailwind"), p.cost);
  const price = s.price(3), slots = s.slots, turbo = s.turboSecs, crates = s.crateEvery, night = s.offlineRate;
  assert.ok(s.buyPerk("tailwind"));
  assert.equal(s.perkCost("tailwind"), Math.round(p.cost * p.grow));
  assert.equal(s.lapValue(5), Math.round(Math.pow(CONFIG.value.growth, 4) * fieldMult(2) * (1 + CONFIG.perk.tailwind)));
  s.buyPerk("haggle");
  assert.equal(s.price(3), Math.ceil(price * CONFIG.perk.haggle));
  s.buyPerk("wingman");
  assert.equal(s.slots, slots + 1);
  s.buyPerk("turbo");
  assert.equal(s.turboSecs, turbo + CONFIG.perk.turboSecs);
  s.buyPerk("crates");
  assert.equal(s.crateEvery, crates - CONFIG.perk.crateSecs);
  s.buyPerk("night");
  assert.ok(Math.abs(s.offlineRate - night - CONFIG.perk.night) < 1e-9);
  for (let i = 0; i < 20; i++) s.buyPerk("wingman");
  assert.equal(s.lv("wingman"), 2);
  assert.equal(s.perkCost("wingman"), Infinity);
  assert.equal(s.buyPerk("wingman"), false);
  const poor = sky([5], { stars: 1, seen: 30 });
  assert.equal(poor.buyPerk("tailwind"), false);
  const closed = sky([5], { stars: 1e6 });
  assert.equal(closed.buyPerk("tailwind"), false, "not before the school opens");
});

test("Head start: a season starts with better planes, at the right airfield, with coins to buy one more", () => {
  const s = sky([30], { seen: 30, perks: { headstart: 3 } });
  s.newSeason();
  const h = 1 + 3 * CONFIG.perk.headstart;
  assert.deepEqual(s.pads.slice(0, 3), [h, h, 0]);
  assert.equal(s.best, h);
  assert.equal(s.field, CONFIG.airfields.findIndex((f) => f.goal > h));
  assert.ok(s.coins >= s.price(s.buyTier()));
  assert.equal(s.orders.length, CONFIG.orders.count);
});

test("Head start bought at the very start of a season counts for that season", () => {
  const s = sky([30], { seen: 30, stars: 1000 });
  s.newSeason();
  s.buyPerk("headstart");
  assert.equal(s.best, 1 + CONFIG.perk.headstart);
  assert.deepEqual(s.pads.slice(0, 2), [s.best, s.best]);
  s.drop(0, 1);
  const best = s.best;
  s.buyPerk("headstart");
  assert.equal(s.best, best, "not once the season is under way");
});

test("weather changes the numbers for a season", () => {
  const base = sky([5, 5]);
  const w = (weather) => sky([5, 5], { weather });
  assert.equal(w("tailwind").lapValue(5), Math.round(Math.pow(CONFIG.value.growth, 4) * CONFIG.weather.tailwind.pay));
  assert.ok(w("bargain").price(3) < base.price(3));
  assert.equal(w("gusty").turboSecs, base.turboSecs * 2);
  assert.equal(w("bounty").crateEvery, base.crateEvery / 2);
  assert.ok(w("lucky").luck > 0);
});

test("the fastest season to the last plane is kept", () => {
  const s = sky([29, 29], { clock: 5000 });
  s.drop(0, 1);
  assert.equal(s.fastest, 5000);
  assert.ok(s.events.some((e) => e.type === "best" && e.record));
  const t = sky([29, 29], { clock: 9000, fastest: 5000 });
  t.drop(0, 1);
  assert.equal(t.fastest, 5000);
});

test("an old save (before seasons) loads: the hangar remembers its best plane, no stars, season 1", () => {
  const s = new Sky({ coins: 1e20, pads: [30, 30, 30, 30, 30, 30, 30, 30, 30, 29, 28, 27], best: 30, bought: { 27: 40 }, field: 6, charge: 3, turboLeft: 0, crateIn: 4, earned: 1e21, merges: 900, seed: 77 });
  assert.equal(s.season, 1);
  assert.equal(s.seen, 30);
  assert.equal(s.stars, 0);
  assert.ok(s.seasonOpen);
  assert.equal(s.starsPending, 9 * 15 + 14 + 13 + 12);
  assert.equal(s.orders.length, CONFIG.orders.count);
});

test("seasons and perks save and load the same", () => {
  const s = sky([20, 18, 3], { stars: 12, starsEver: 40, season: 3, perks: { tailwind: 2, crew: 1 }, weather: "gusty", fastest: 7000, clock: 99, ordersDone: 5, seen: 30, orders: undefined });
  const t = new Sky(JSON.parse(JSON.stringify(s.toJSON())));
  assert.deepEqual(t.toJSON(), s.toJSON());
});

test("balance: each season goes faster with perks, but never in a flash", () => {
  const s = new Sky({ coins: 50 });
  const runs = seasons(s, 4, 2, 1800);
  const h = runs.map((r) => r.reached[CONFIG.tiers] / 3600);
  assert.ok(runs[0].stars >= 40, `season 1 gave ${runs[0].stars} stars`);
  assert.ok(h[1] < h[0] * 0.8, `season 2 (${h[1].toFixed(2)} h) is clearly faster than season 1 (${h[0].toFixed(2)} h)`);
  for (const x of h) assert.ok(x >= 0.5, `a season of ${x.toFixed(2)} h`);
});
