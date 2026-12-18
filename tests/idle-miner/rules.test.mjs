// Idle Miner's rules without a browser: layers and depth, the shape of a hole as it grows, holes merging, what
// stops a hole (a wash plant, moved out of the way), the crew on a site, haulers and the plants, buying and what
// is locked, saving, time away, the same result whatever the time step, routes round the holes, and the pace of
// the game as the autoplayer plays it (docs/IDLE-MINER.md, "Pace").
//
//   node --test tests/idle-miner/rules.test.mjs     (npm run test:idle-miner)
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/idle-miner/src/config.js";
import { Sim, newState, layerAt, nextLayer, nice, depthOf, tonnesAt } from "../../games/idle-miner/src/sim.js";
import { holeShape, heightAt, world, shownDepth, route, obstacles, room, crewSpots, plantRect, rectDist } from "../../games/idle-miner/src/site.js";
import { Bot } from "../../games/idle-miner/src/bot.js";

const S = CONFIG.site;
function run(sim, seconds, dt = 0.1, bot = null) {
  for (let t = 0; t < seconds; t += dt) { if (bot) bot.step(dt); else sim.tick(dt); sim.events.length = 0; }
}
const rich = () => { const sim = new Sim(); sim.s.cash = 1e12; return sim; };
/** A site dug to m metres (real depth). */
const deepen = (sim, i, m) => { sim.s.sites[i].t = tonnesAt(m); sim.refresh(); };
/** Put every free worker and excavator on a site with room. */
const staff = (sim) => { for (const k of ["worker", "exc"]) sim.s.sites.forEach((_, i) => { while (sim.assign(k, i)); }); };
/** Run with the crew kept up to strength as the sites grow. */
function work(sim, seconds) { for (let t = 0; t < seconds; t += 10) { staff(sim); run(sim, 10); } }
/** Enough haulers and washing that digging isn't held up. */
const fleet = (sim) => { for (const id of ["fleet", "fleet", "hauler", "hauler", "hauler", "plantRate", "plantRate", "plantRate"]) sim.buy(id); };
/** Move the first plant out of the way, to the far corner. */
const clearPlant = (sim) => { sim.s.washers[0].x = -30; sim.s.washers[0].z = -26; sim.refresh(); };

test("layers, depth and prices", () => {
  assert.equal(layerAt(0).id, "topsoil");
  assert.equal(layerAt(5).id, "clay");
  assert.equal(layerAt(4.99).id, "topsoil");
  assert.equal(layerAt(10000).id, CONFIG.layers.at(-1).id);
  assert.equal(nextLayer(0).id, "clay");
  assert.equal(nextLayer(10000), null);
  for (let i = 1; i < CONFIG.layers.length; i++) {
    const a = CONFIG.layers[i - 1], b = CONFIG.layers[i];
    assert.ok(b.from > a.from && b.value > a.value && b.hard >= a.hard, `${b.id} is deeper, worth more and at least as hard`);
    assert.ok(b.value / b.hard > a.value / a.hard, `${b.id} pays more per second of digging than ${a.id}`);
  }
  assert.ok(Math.abs(depthOf(tonnesAt(42)) - 42) < 1e-9);
  assert.equal(nice(20), 20);
  assert.equal(nice(1234), 1000);
  assert.equal(nice(1260), 1500);
});

test("a hole starts as stakes in a field, then deepens and widens without jumps", () => {
  const site = { x: 0, z: 0, t: 0, seed: 1 };
  const flat = holeShape(site);
  assert.equal(flat.D, 0);
  assert.equal(heightAt(world([site]), 0, 0), 0, "a field at first");
  let last = flat;
  for (let m = 0.1; m < 800; m *= 1.15) {
    site.t = tonnesAt(m);
    const sh = holeShape(site), w = world([site]);
    assert.ok(sh.D > last.D && sh.R > last.R && sh.D <= CONFIG.hole.maxShown, `deeper and wider at ${m.toFixed(1)} m`);
    assert.ok(Math.abs(heightAt(w, 0, 0) + sh.D) < 1e-9, "the floor is at -D");
    assert.equal(heightAt(w, sh.reach + 0.1, 0), 0, "grass outside the rim");
    // Benches: walking out from the floor the ground only rises.
    let y = -sh.D;
    for (let r = 0; r < sh.reach; r += 0.1) { const h = heightAt(w, r, 0); assert.ok(h >= y - 1e-9, `rises toward the rim at ${r.toFixed(1)}`); y = h; }
    last = sh;
  }
  assert.ok(last.R * 2 < 26, `never wider than 26 m across (${(last.R * 2).toFixed(1)})`);
  // Room for the crew grows with the hole, and the spots are on the floor and apart.
  const sh = holeShape({ x: 3, z: -2, t: tonnesAt(60), seed: 2 }), r = room(sh), w = world([{ x: 3, z: -2, t: tonnesAt(60), seed: 2 }]);
  assert.ok(r.workers > room(holeShape({ x: 0, z: 0, t: 0 })).workers && r.excavators === 3);
  const sp = crewSpots(sh, r.workers, r.excavators), all = [...sp.workers, ...sp.excavators];
  for (const p of all) assert.ok(Math.abs(heightAt(w, p[0], p[1]) + sh.D) < 0.05, "on the floor");
  for (let i = 0; i < sp.excavators.length; i++) for (let j = i + 1; j < sp.excavators.length; j++)
    assert.ok(Math.hypot(sp.excavators[i][0] - sp.excavators[j][0], sp.excavators[i][1] - sp.excavators[j][1]) > 2.5, "excavators apart");
});

test("a worker digs a hole where you say, and a wheelbarrow takes the dirt to the plant, which pays", () => {
  const sim = new Sim();
  assert.equal(sim.s.workers.length, CONFIG.worker.start);
  assert.equal(sim.s.haulers.length, CONFIG.hauler.start);
  const i = sim.newSite(...S.start);
  assert.equal(i, 0);
  assert.equal(sim.status(0), "new", "staked out, no crew yet");
  assert.ok(sim.assign("worker", 0));
  assert.equal(sim.assign("worker", 0), false, "no free worker left");
  run(sim, 60);
  assert.equal(sim.status(0), "dig");
  assert.ok(sim.shapes[0].D > 0.3, "a hole appears");
  run(sim, 120);
  assert.ok(sim.s.earned > 0, "the plant washed what the wheelbarrow brought");
  // Every dollar is a tonne's value times the recovery: nothing is made up.
  const w = sim.s.washers[0], heap = sim.s.sites[0].heap, h = sim.s.haulers[0];
  const value = sim.s.earned / sim.recovery() + w.feed.v + heap.v + h.load.v;
  assert.ok(Math.abs(value - sim.s.dug * CONFIG.layers[0].value) < 1e-6, "dug = washed + waiting");
  // Taking the worker off stops the digging.
  assert.ok(sim.unassign("worker", 0));
  const dug = sim.s.dug;
  run(sim, 60);
  assert.equal(sim.s.dug, dug, "nobody digs");
  assert.equal(sim.status(0), "new");
});

test("a hole stops at a wash plant; move the plant and it digs on", () => {
  const sim = rich();
  const w = sim.s.washers[0], r = sim.rect(0);
  // A site close to the plant, with a full crew.
  const i = sim.newSite(r.x0 - 4.5, (r.z0 + r.z1) / 2);
  assert.ok(i >= 0);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  let t = 0;
  while (!sim.blocker(i) && t < 3600) { run(sim, 10); t += 10; }
  const b = sim.blocker(i);
  assert.ok(b && b.by === "washer" && b.i === 0, "it runs into the plant");
  assert.equal(sim.status(i), "blocked");
  assert.ok(rectDist(sim.rect(0), sim.shapes[i].x, sim.shapes[i].z) - sim.shapes[i].reach < S.gap + 0.3, "its rim reached the plant");
  const t0 = sim.s.sites[i].t;
  run(sim, 120);
  assert.equal(sim.s.sites[i].t, t0, "and doesn't dig on");
  // The plant can't go in a hole, or on the fence.
  assert.equal(sim.washerProblem(0, sim.shapes[i].x, sim.shapes[i].z), "hole");
  assert.equal(sim.washerProblem(0, S.bounds.x1, 0), "fence");
  assert.equal(sim.moveWasher(0, sim.shapes[i].x, sim.shapes[i].z), false);
  // Move it somewhere open: it stops washing for a moment, then the site digs on.
  const at = sim.washerSpot(0);
  assert.ok(at, "there's a free spot");
  assert.ok(sim.moveWasher(0, at[0], at[1]));
  assert.ok(w.move > 0, "being moved");
  assert.equal(sim.blocker(i), null);
  run(sim, 60);
  assert.ok(sim.s.sites[i].t > t0, "digging again");
  assert.equal(w.move, 0, "and the plant washes again");
});

test("holes that touch merge, slowly, into one pit", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const a = sim.newSite(-6, 0), b = sim.newSite(8, 0);
  for (let n = 0; n < 12; n++) sim.buy("worker");
  const mid = () => heightAt(sim.w, 1, 0);
  // The ridge: the highest point on the line between the two centres.
  const ridge = () => { let top = -Infinity; for (let x = -5; x <= 7; x += 0.1) top = Math.max(top, heightAt(sim.w, x, 0)); return top; };
  assert.equal(mid(), 0, "grass between them");
  let t = 0;
  while (!sim.s.links.length && t < 7200) { work(sim, 10); t += 10; }
  assert.equal(sim.s.links.length, 1, "they touch");
  const l = sim.s.links[0], h0 = ridge();
  assert.ok(sim.linkM(l) < 0.1, "just touching");
  work(sim, 300);
  const m1 = sim.linkM(l), h1 = ridge();
  assert.ok(m1 > 0 && m1 < 1, `merging slowly (${m1.toFixed(2)} after 5 minutes)`);
  assert.ok(h1 < h0 - 0.5, `the ridge between them is dug down (${h0.toFixed(2)} → ${h1.toFixed(2)})`);
  for (let k = 0; k < 120 && sim.linkM(l) < 1; k++) work(sim, 30);
  assert.equal(sim.linkM(l), 1, "one pit");
  const D = Math.min(sim.shapes[a].D, sim.shapes[b].D);
  assert.ok(mid() < -D * 0.8, `the floor runs through (${mid().toFixed(2)} at the middle, holes ${D.toFixed(2)} deep)`);
  // Haulers drive round the merged pit, not through it.
  const pts = route([-20, 0.5], [22, -0.5], obstacles(sim.w));
  for (let k = 1; k < pts.length; k++) {
    const p = pts[k - 1], q = pts[k];
    for (let u = 0; u <= 1; u += 0.02) assert.ok(heightAt(sim.w, p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) > -0.05, "the route stays on the surface");
  }
});

test("haulers share the heaps, buffers hold, and excavators do the heavy work", () => {
  const sim = rich();
  clearPlant(sim);
  const a = sim.newSite(-6, 6), b = sim.newSite(10, 10);
  for (let n = 0; n < 8; n++) sim.buy("worker");
  for (let n = 0; n < 4; n++) sim.buy("hauler");
  while (sim.assign("worker", a) | sim.assign("worker", b));
  sim.buy("fleet"); sim.buy("plantRate"); sim.buy("plantRate");
  deepen(sim, a, 20);
  const before = sim.rates().dig;
  assert.ok(sim.buy("excavator") && sim.buy("excavator"));
  run(sim, 60);
  assert.ok(sim.crew(a).digE + sim.crew(b).digE === 2, "the excavators arrived");
  assert.ok(sim.rates().dig > before * 2, "and dig more than all the workers");
  let most = 0, mostFeed = 0;
  for (let t = 0; t < 900; t += 0.1) {
    sim.tick(0.1);
    for (const s of sim.s.sites) most = Math.max(most, s.heap.t);
    mostFeed = Math.max(mostFeed, sim.s.washers[0].feed.t);
    sim.events.length = 0;
  }
  assert.ok(most <= sim.heapCap() + 1e-6, `heaps stay within their limit (${most.toFixed(1)})`);
  assert.ok(mostFeed <= sim.feedCap() + sim.payload() + 1e-6, `the stockpile too (${mostFeed.toFixed(1)})`);
  const served = new Set(sim.s.haulers.map((h) => h.site));
  assert.ok(served.has(a) || served.has(b));
  const r = sim.rates();
  assert.ok(r.dig > 0 && r.haul > 0 && r.wash > 0 && ["dig", "haul", "wash"].includes(r.slow));
});

test("what's for sale, and what's locked", () => {
  const sim = new Sim();
  const ids = () => sim.offers().map((o) => o.id);
  assert.deepEqual(ids(), ["worker", "tools", "excavator", "blasting", "hauler", "fleet", "plantRate", "recovery", "washer"]);
  const o = Object.fromEntries(sim.offers().map((x) => [x.id, x]));
  assert.equal(o.worker.price, CONFIG.worker.price);
  assert.equal(o.worker.can, false, "no money yet");
  assert.equal(o.excavator.locked, "needTrucks");
  assert.equal(o.blasting.locked, "needExcavator");
  assert.equal(o.washer.locked, "needPlant");
  sim.s.cash = 1e12;
  assert.ok(sim.buy("worker"));
  assert.equal(sim.free("worker"), 2, "no site yet: they wait in the yard");
  const i = sim.newSite(-10, 6);
  sim.focus = i;
  assert.ok(sim.buy("worker"));
  assert.equal(sim.crew(i).workers, 1, "a new hire goes to the site you're looking at");
  assert.ok(sim.buy("fleet"));
  assert.ok(ids().includes("road"), "trucks bring better roads");
  assert.equal(sim.offers().find((x) => x.id === "excavator").locked, "needDepth");
  deepen(sim, i, 4);
  assert.ok(sim.buy("excavator"));
  assert.ok(sim.crew(i).excavators === 1, "and goes to work");
  assert.equal(sim.assign("exc", i), false, "a site that deep has room for one");
  assert.ok(sim.buy("excavator"));
  assert.equal(sim.free("exc"), 1, "the second waits in the yard");
  deepen(sim, i, 40);
  assert.ok(sim.assign("exc", i), "a deeper site has room for more");
  assert.equal(sim.offers().find((x) => x.id === "blasting").locked, null);
  assert.ok(sim.buy("blasting"));
  assert.ok(sim.hard(i) < sim.layer(i).hard, "blasting makes the rock easier to dig");
  assert.ok(sim.buy("fleet"));
  assert.equal(sim.payload(), CONFIG.hauler.tiers[2].t, "every hauler gets the new model");
  // A bigger plant needs room: next to a hole there is none until it's moved.
  clearPlant(sim);
  const w = sim.s.washers[0], big = plantRect(w, sim.s.plant.rate + 1, 0);
  sim.newSite(big.x1 + 2.5, (big.z0 + big.z1) / 2);
  deepen(sim, sim.s.sites.length - 1, 3);
  assert.equal(sim.offers().find((x) => x.id === "plantRate").locked, "noRoom");
  sim.s.sites.pop(); sim.refresh();
  assert.ok(sim.buy("plantRate") && sim.buy("plantRate") && sim.buy("plantRate"));
  assert.ok(sim.buy("washer"), "a second plant");
  assert.equal(sim.s.washers.length, 2);
  assert.equal(sim.washerProblem(1, sim.s.washers[1].x, sim.s.washers[1].z), null, "on a free spot");
});

test("a new site can't start on a plant, the office, the fence or in a hole", () => {
  const sim = new Sim(), w = sim.s.washers[0];
  assert.equal(sim.siteProblem(w.x, w.z), "washer");
  assert.equal(sim.siteProblem(S.office[0], S.office[1]), "office");
  assert.equal(sim.siteProblem(S.bounds.x0 + 0.5, 0), "fence");
  sim.newSite(0, 0);
  assert.equal(sim.siteProblem(0.5, 0.5), "hole");
  assert.equal(sim.pick(0.5, 0.5).kind, "site");
  assert.equal(sim.pick(w.x, w.z).kind, "washer");
  assert.equal(sim.pick(-15, 10).kind, "ground");
  for (let k = 1; k < S.maxSites; k++) assert.ok(sim.newSite(-75 + (k % 8) * 20, -58 + Math.floor(k / 8) * 9 + (k >= 16 ? 60 : 0)) >= 0, `site ${k}`);
  assert.equal(sim.siteProblem(-10, 12), "max");
});

test("the same result whatever the time step (so time away is fair)", () => {
  const make = () => {
    const sim = rich();
    const i = sim.newSite(-8, 6);
    for (const id of ["worker", "worker", "worker", "hauler", "hauler", "plantRate", "tools", "fleet"]) sim.buy(id);
    while (sim.assign("worker", i));
    deepen(sim, i, 8);
    sim.buy("excavator");
    sim.s.cash = 0;
    return sim;
  };
  const a = make(), b = make();
  run(a, 1800, 1 / 60);
  b.advance(1800);
  const ea = a.s.earned, eb = b.s.earned;
  assert.ok(ea > 0);
  assert.ok(Math.abs(ea - eb) / ea < 0.05, `1/60 s steps earn ${ea.toFixed(0)}, 1 s steps ${eb.toFixed(0)}`);
});

test("time away is capped, and a save picks up where it left off", () => {
  const sim = rich();
  const i = sim.newSite(-8, 6);
  for (const id of ["worker", "worker", "hauler"]) sim.buy(id);
  while (sim.assign("worker", i));
  const r = sim.advance(48 * 3600);
  assert.equal(r.seconds, CONFIG.away.cap);
  assert.ok(r.cash > 0 && r.depth > 0);
  const copy = Sim.load(JSON.parse(JSON.stringify(sim.toJSON())));
  run(sim, 300); run(copy, 300);
  assert.equal(copy.s.earned, sim.s.earned, "a loaded save runs exactly like the original");
  assert.equal(Sim.load({ v: 2, cash: 5 }).s.cash, 0, "a save from the second concept starts over");
  assert.deepEqual(Object.keys(newState().plant).sort(), Object.keys(Sim.load({ v: 3, plant: {} }).s.plant).sort());
});

test("pace: the autoplayer's first two hours", () => {
  const sim = new Sim(), bot = new Bot(sim);
  run(sim, 2 * 3600, 0.1, bot);
  const at = (id, n) => { const t = bot.first(id, n); return t === null ? Infinity : t / 60; };
  // Something new about every few minutes early on (docs/IDLE-IDEAS.md): these bands hold the pace.
  const bands = [["worker", 1, 0, 3], ["hauler", 1, 1, 8], ["plantRate", 1, 8, 25], ["fleet", 1, 12, 35], ["excavator", 1, 15, 45], ["washer", 1, 45, 110]];
  for (const [id, n, lo, hi] of bands) {
    const m = at(id, n);
    assert.ok(m >= lo && m <= hi, `${id} #${n} at ${m.toFixed(1)} min, want ${lo}–${hi}`);
  }
  // Never a long wait for the next thing to buy.
  const g1 = bot.longestGap(0, 3600) / 60, g2 = bot.longestGap(3600, 7200) / 60;
  assert.ok(g1 <= 7, `longest wait in the first hour: ${g1.toFixed(1)} min`);
  assert.ok(g2 <= 10, `longest wait in the second hour: ${g2.toFixed(1)} min`);
  // The manager's part: more than one site, a plant moved out of the way, holes merged.
  assert.ok(bot.sites >= 3, `${bot.sites} sites`);
  assert.ok(bot.moves >= 1, `${bot.moves} plant moves`);
  assert.ok(sim.s.links.some((l) => sim.linkM(l) >= 1), "at least two holes merged");
  assert.ok(sim.depth > 30 && sim.depth < 120, `deepest after 2 h: ${sim.depth.toFixed(0)} m`);
});
