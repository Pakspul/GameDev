// Idle Miner's rules without a browser: layers and depth, the ground and the cone of a site as it grows (wider in
// soft ground, steeper in rock), paying for what's really dug (old pits are free, slopes are dug level first, pits
// that meet are one), what stops a site (a wash plant, moved out of the way; the fence, pushed out by buying land),
// targets and widening, mothballing, groundwater and pumps, orders, the crew on a site, haulers and the plants,
// buying and what is locked, saving, time away, the same result whatever the time step, routes round the holes,
// and the pace of the game as the autoplayer plays it (docs/IDLE-MINER.md, "Pace").
//
//   node --test tests/idle-miner/rules.test.mjs     (npm run test:idle-miner)
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/idle-miner/src/config.js";
import { Sim, newState, layerAt, nextLayer, nice, GOALS } from "../../games/idle-miner/src/sim.js";
import { holeShape, shownDepth, heightOf, wallWidth, route, obstacles, room, crewSpots, plantRect, rectDist, fenceFor, officeRect } from "../../games/idle-miner/src/site.js";
import { Bot } from "../../games/idle-miner/src/bot.js";

const S = CONFIG.site;
function run(sim, seconds, dt = 0.1, bot = null) {
  for (let t = 0; t < seconds; t += dt) { if (bot) bot.step(dt); else sim.tick(dt); sim.events.length = 0; }
}
/** Run and keep the events. */
function runEvents(sim, seconds, dt = 0.1) {
  const out = [];
  for (let t = 0; t < seconds; t += dt) { sim.tick(dt); out.push(...sim.events); sim.events.length = 0; }
  return out;
}
const rich = () => { const sim = new Sim(); sim.s.cash = 1e12; return sim; };
/** Put every free worker and excavator on a site with room. */
const staff = (sim) => { for (const k of ["worker", "exc"]) sim.s.sites.forEach((site, i) => { if (!site.off) while (sim.assign(k, i)); }); };
/** Run with the crew kept up to strength as the sites grow. */
function work(sim, seconds) { for (let t = 0; t < seconds; t += 10) { staff(sim); run(sim, 10); } }
/** Enough haulers and washing that digging isn't held up. */
const fleet = (sim) => { for (const id of ["fleet", "fleet", "hauler", "hauler", "hauler", "plantRate", "plantRate", "plantRate"]) sim.buy(id); };
/** Move the first plant out of the way, to the far corner. */
const clearPlant = (sim) => { sim.s.washers[0].x = -70; sim.s.washers[0].z = -55; };
const h = (sim, x, z) => sim.ground.height(x, z);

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
    assert.ok(b.slope >= a.slope, `${b.id} stands at least as steep as ${a.id}`);
  }
  assert.equal(nice(20), 20);
  assert.equal(nice(1234), 1000);
  assert.equal(nice(1260), 1500);
  // On screen, depth is nearly straight: 120 m looks much deeper than 50 m (it used to look the same).
  assert.ok(shownDepth(120) - shownDepth(50) > 12, `${shownDepth(50).toFixed(1)} m vs ${shownDepth(120).toFixed(1)} m on screen`);
  assert.ok(shownDepth(3) > 1, "a new hole shows");
  for (let d = 0; d < 800; d += 0.7) assert.ok(heightOf(d + 0.7) <= heightOf(d) + 1e-9, "deeper is never higher");
});

test("a site is a cone in the ground: deeper and wider, the walls as steep as the rock", () => {
  const sim = rich();
  clearPlant(sim);
  const i = sim.newSite(0, 0);
  assert.equal(sim.ground.depth(0, 0), 0, "a field at first");
  let last = sim.shapes[i];
  for (const m of [1, 3, 8, 20, 45, 90, 130]) {
    sim.digTo(i, m);
    const sh = sim.shapes[i];
    assert.ok(sh.d > last.d && sh.R > last.R, `deeper and wider at ${m} m`);
    assert.ok(Math.abs(sim.ground.depth(sh.x, sh.z) - m) < 1e-6, "the floor is at the depth");
    assert.equal(sim.ground.depth(sh.x + sh.reach + 1, sh.z), 0, "grass outside the rim");
    // Walking out from the floor the ground only rises.
    let y = -Infinity;
    for (let r = 0; r < sh.reach + 1; r += 0.25) { const g = -sim.ground.depth(sh.x + r, sh.z); assert.ok(g >= y - 1e-6, `rises toward the rim at ${r}`); y = g; }
    last = sh;
  }
  // A 130 m pit is far wider than the old 22 m holes, and the deeper part of its walls is steeper.
  assert.ok(last.R * 2 > 50, `${(last.R * 2).toFixed(0)} m across at 130 m`);
  assert.ok(wallWidth(5) / 5 > (wallWidth(60) - wallWidth(30)) / 30 * 1.5, "soft ground spreads out, rock stands steep");
  // Room grows with the floor, and the crew spreads over it: nobody in one ring.
  const r = room(last);
  assert.equal(r.workers, CONFIG.worker.perSite);
  assert.equal(r.excavators, 4, "four excavators from 100 m");
  assert.equal(r.big, 1, "and a mining shovel");
  assert.equal(r.wheel, 1, "and a bucket wheel");
  const sp = crewSpots(last, r.workers, r.excavators, r.big, r.wheel), all = [...sp.workers, ...sp.excavators, ...sp.big, ...sp.wheel];
  for (const p of all) assert.ok(Math.hypot(p[0] - last.x, p[1] - last.z) < last.rf, "on the floor");
  const radii = sp.workers.map((p) => Math.hypot(p[0] - last.x, p[1] - last.z));
  assert.ok(Math.max(...radii) - Math.min(...radii) > last.rf * 0.4, "spread out from the middle to the edge");
  for (let a = 0; a < all.length; a++) for (let b = a + 1; b < all.length; b++)
    assert.ok(Math.hypot(all[a][0] - all[b][0], all[a][1] - all[b][1]) > 0.6, "nobody on top of each other");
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
  run(sim, 120);
  assert.ok(sim.shapes[0].d > 0.2 && h(sim, ...S.start) < -0.05, "a hole appears");
  assert.ok(sim.s.earned > 0, "the plant washed what the wheelbarrow brought");
  // Every dollar is a tonne's value times the recovery: nothing is made up.
  const w = sim.s.washers[0], heap = sim.s.sites[0].heap, hl = sim.s.haulers[0];
  const value = sim.s.earned / sim.recovery() + w.feed.v + heap.v + hl.load.v;
  assert.ok(Math.abs(value - sim.s.dug * CONFIG.layers[0].value) < 1e-6, "dug = washed + waiting");
  // And the tonnes dug are what came out of the ground (plus what's dug toward the next step).
  let vol = 0;
  for (const d of sim.ground.g) vol += d;
  vol *= CONFIG.ground.cell ** 2 * CONFIG.ground.density;
  assert.ok(Math.abs(vol + sim.s.sites[0].acc - sim.s.dug) < 1e-3, `out of the ground ${vol.toFixed(3)} t, dug ${sim.s.dug.toFixed(3)} t`);
  // Taking the worker off stops the digging.
  assert.ok(sim.unassign("worker", 0));
  const dug = sim.s.dug;
  run(sim, 60);
  assert.equal(sim.s.dug, dug, "nobody digs");
  assert.equal(sim.status(0), "new");
});

test("old pits cost nothing to dig into again, slopes are dug level first, and pits that meet are one", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const a = sim.newSite(-20, 0);
  sim.digTo(a, 30);
  sim.mothball(a);
  // A new site on the slope of that pit starts on the ground as it is, a few metres down.
  const sh = sim.shapes[a], x = sh.x + sh.R * 0.55, ground = sim.ground.depth(x, 0);
  assert.ok(ground > 3, "on the slope");
  const b = sim.newSite(x, 0);
  assert.ok(b >= 0, "a new site can start on the slope of an old pit");
  assert.ok(sim.shapes[b].d > 1 && sim.shapes[b].d <= ground + 1e-6, `it starts ${sim.shapes[b].d.toFixed(1)} m down (the ground is ${ground.toFixed(1)} m)`);
  // Its first steps are cheap or free: most of the cone is already dug.
  const cost = sim.next(b).cost, fresh = rich(), f = fresh.newSite(-20, 0);
  fresh.digTo(f, sim.shapes[b].d);
  assert.ok(cost < fresh.next(f).cost, "cheaper than the same step in fresh ground");
  // Dig it: the uphill side is dug down, and it becomes one pit with the old one, round again as it goes down.
  for (const id of ["tools", "tools", "tools", "excavator", "excavator", "excavator", "excTier", "excTier"]) sim.buy(id);
  for (let n = 0; n < 8; n++) sim.buy("worker");
  while (sim.assign("worker", b));
  const uphill = sim.ground.depth(x + 3, 0);
  const ev = [];
  for (let t = 0; t < 1800 && sim.shapes[b].d < 30; t += 10) { staff(sim); ev.push(...runEvents(sim, 10)); }
  assert.ok(sim.ground.depth(x + 3, 0) > uphill + 1, "the high side is dug down");
  assert.ok(sim.shapes[b].d > ground + 2, "and the floor goes down");
  // Between the two centres the ground is deep all the way: one pit.
  for (let u = 0; u <= 1; u += 0.1) assert.ok(sim.ground.depth(-20 + (x + 20) * u, 0) > 8, `deep between them at ${u.toFixed(1)}`);
  assert.ok(sim.s.touched.length >= 1 || ev.some((e) => e.type === "merge"), "they've met");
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
  while (!sim.blocker(i) && t < 7200) { run(sim, 10); t += 10; }
  const b = sim.blocker(i);
  assert.ok(b && b.by === "washer" && b.i === 0, "it runs into the plant");
  assert.equal(sim.status(i), "blocked");
  assert.ok(rectDist(sim.rect(0), sim.shapes[i].x, sim.shapes[i].z) - sim.shapes[i].reach > S.gap - 0.1, "its rim stops short of the plant");
  const t0 = sim.s.sites[i].d;
  run(sim, 120);
  assert.equal(sim.s.sites[i].d, t0, "and doesn't dig on");
  // The plant can't go in a hole (its floor is too small, the ground isn't level), or on the fence.
  assert.equal(sim.washerProblem(0, sim.shapes[i].x, sim.shapes[i].z), "pit");
  assert.equal(sim.washerProblem(0, S.bounds.x1, 0), "fence");
  assert.equal(sim.moveWasher(0, sim.shapes[i].x, sim.shapes[i].z), false);
  // Move it somewhere open: it stops washing for a moment, then the site digs on.
  const at = sim.washerSpot(0);
  assert.ok(at, "there's a free spot");
  assert.ok(sim.moveWasher(0, at[0], at[1]));
  assert.ok(w.move > 0, "being moved");
  assert.equal(sim.blocker(i), null);
  run(sim, 120);
  assert.ok(sim.s.sites[i].d > t0, "digging again");
  assert.equal(w.move, 0, "and the plant washes again");
});

test("a plant can stand on the flat floor of an old pit; a hole stops at it only where it would dig under it", () => {
  const sim = rich();
  clearPlant(sim);
  // An old pit, 50 m deep with a wide floor.
  const i = sim.newSite(40, -20);
  sim.s.sites[i].rf = 16;
  sim.digTo(i, 50);
  assert.ok(sim.assign("worker", i));
  assert.equal(sim.washerProblem(0, 48, -20), "dig", "not while the site is still digging");
  sim.mothball(i);
  assert.equal(sim.washerProblem(0, 48, -20), null, "on the old floor");
  assert.equal(sim.washerProblem(0, 40 - 20, -20), "pit", "not on its wall");
  // Walking out from the wall onto the grass: first the slope, then too close to the rim, then fine.
  const seen = [];
  for (let x = 60; x < 80; x += 0.5) { const p = sim.washerProblem(0, x, -20); if (seen[seen.length - 1] !== p) seen.push(p); }
  assert.deepEqual(seen, ["pit", "rim", null]);
  assert.ok(sim.moveWasher(0, 48, -20));
  assert.ok(Math.abs(sim.floor(0) - 50) < 0.01, "it stands on the floor");
  // Opened again, the old site would dig under it.
  assert.ok(sim.assign("worker", i));
  assert.deepEqual(sim.blocker(i), { by: "washer", i: 0 });
  sim.mothball(i);
  // A site on the pit's slope, going deeper: on the grass the plant would stop it, but here its cone stays above
  // the floor the plant stands on.
  const j = sim.newSite(40 - 19, -20);
  assert.ok(j >= 0);
  sim.digTo(j, 80);
  const n = sim.next(j).sh;
  assert.ok(n.reach >= rectDist(sim.rect(0), n.x, n.z) - S.gap, "its rim reaches past the plant");
  assert.equal(sim.blocker(j), null, "but it doesn't dig under it");
  assert.ok(sim.digsUnder(holeShape(sim.s.sites[j], 300, 7), sim.rect(0), sim.floor(0)), "much deeper, it would");
  // The haulers drive down to it, and it pays.
  for (let k = 0; k < 4; k++) sim.buy("worker");
  while (sim.assign("worker", j));
  const ev = runEvents(sim, 600);
  assert.ok(ev.some((e) => e.type === "dump" && e.w === 0), "dirt is tipped at the plant");
  assert.ok(sim.s.earned > 0, "and washed");
  assert.equal(sim.washerProblem(0, 48, -20), null, "it still fits where it is");
});

test("the office moves, with its yard: a site it stopped digs on, crews wait at the new yard, and it can go in an old pit", () => {
  const sim = rich(), o = S.office;
  assert.deepEqual(sim.pick(o[0], o[1]), { kind: "office" });
  // A site that runs into the office.
  const i = sim.newSite(o[0] - S.officeR - S.clear - 3, o[1]);
  assert.ok(i >= 0);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  let t = 0;
  while (!sim.blocker(i) && t < 7200) { run(sim, 10); t += 10; }
  assert.equal(sim.blocker(i).by, "office", "it runs into the office");
  const d0 = sim.s.sites[i].d;
  // Not onto the plant, the fence or the hole; out on the grass is fine.
  const w = sim.s.washers[0];
  assert.equal(sim.officeProblem(w.x, w.z), "washer");
  assert.equal(sim.officeProblem(S.bounds.x1 - 3, 0), "fence");
  assert.equal(sim.officeProblem(sim.shapes[i].x, sim.shapes[i].z), "pit");
  const to = [60, 40];
  assert.equal(sim.officeProblem(...to), null);
  sim.unassign("worker", i);           // one free worker, to see it walk to the new yard
  assert.ok(sim.moveOffice(...to));
  assert.deepEqual(sim.s.office, to);
  assert.equal(sim.blocker(i), null, "the site is free again");
  assert.equal(sim.siteProblem(...to), "office");
  assert.equal(sim.siteProblem(o[0] + 6, o[1]), null, "the old spot is open ground");
  run(sim, 120);
  assert.ok(sim.s.sites[i].d > d0, "and digs on");
  const free = sim.s.workers.find((u) => u.site < 0), at = sim.at(free);
  assert.ok(rectDist(officeRect(to), at[0], at[1]) < 0.01, "free crews wait at the new yard");
  // Saved and loaded, it stays where it is.
  assert.deepEqual(Sim.load(JSON.parse(JSON.stringify(sim.toJSON()))).s.office, to);
  // On the flat floor of an old pit.
  const p = sim.newSite(-40, 0);
  sim.s.sites[p].rf = 22; sim.digTo(p, 50); sim.mothball(p);
  assert.equal(sim.officeProblem(-40, 0), null, "on an old floor");
  assert.equal(sim.officeProblem(-40, -20), "pit", "not on its wall");
  assert.ok(sim.moveOffice(-40, 0));
  assert.ok(Math.abs(sim.officeFloor() - 50) < 0.01);
  assert.ok(sim.assign("worker", p));
  assert.equal(sim.blocker(p).by, "office", "the old site, opened again, would dig under it");
});

test("a target depth: the site widens there, and when it can't any more its crew goes home and it's mothballed", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const i = sim.newSite(S.bounds.x1 - 16, 30);
  for (const id of ["tools", "tools", "tools"]) sim.buy(id);
  for (let n = 0; n < 10; n++) sim.buy("worker");
  sim.setGoal(i, 5);
  let ev = [];
  for (let t = 0; t < 1800 && sim.s.sites[i].d < 5; t += 10) { staff(sim); ev.push(...runEvents(sim, 10)); }
  assert.ok(Math.abs(sim.s.sites[i].d - 5) < 1e-9, "it stops going down at its target");
  assert.equal(sim.status(i), "widen");
  const rf = sim.shapes[i].rf;
  work(sim, 600);
  assert.equal(sim.s.sites[i].d, 5, "still at 5 m");
  assert.ok(sim.shapes[i].rf > rf + 0.5, `the floor widens (${rf.toFixed(1)} → ${sim.shapes[i].rf.toFixed(1)} m)`);
  // On until the fence stops it: then it's done.
  ev = [];
  for (let t = 0; t < 4 * 3600 && !sim.s.sites[i].off; t += 10) { ev.push(...runEvents(sim, 10)); }
  assert.ok(sim.s.sites[i].off, "mothballed when it can't widen any more");
  assert.ok(ev.some((e) => e.type === "done" && e.site === i), "and says so");
  assert.equal(sim.crew(i).workers, 0, "the crew went home");
  assert.equal(sim.status(i), "off");
  assert.ok(sim.shapes[i].R > 12 && sim.shapes[i].d === 5, "a wide, shallow pit");
  // No target: it goes down again.
  sim.setGoal(i, null);
  assert.equal(sim.next(i).mode, "deep");
  assert.deepEqual(GOALS.slice(0, 3), [5, 10, 15]);
});

test("mothballing: the crew goes home, the site doesn't count, a crew opens it again", () => {
  const sim = rich();
  const i = sim.newSite(-30, 20);
  for (let n = 0; n < 3; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  run(sim, 60);
  const d = sim.shapes[i].d;
  assert.ok(sim.mothball(i));
  assert.equal(sim.status(i), "off");
  assert.equal(sim.crew(i).workers, 0);
  assert.equal(sim.active(), 0, "it doesn't count as working");
  run(sim, 60);
  assert.equal(sim.shapes[i].d, d, "the pit stays as it is");
  assert.equal(sim.bestSite("worker"), -1, "new hires don't go there on their own");
  assert.equal(sim.pick(-30, 20).kind, "site", "tapping it still opens it");
  assert.ok(sim.assign("worker", i), "a crew opens it again");
  assert.equal(sim.s.sites[i].off, false);
});

/** The ground stamped afresh from the save (sites and pits): what a reload would show. */
const reloaded = (sim) => Array.from(Sim.load(JSON.parse(JSON.stringify(sim.toJSON()))).ground.g);

test("a mothballed site a bigger pit swallows is removed; one that sticks out stays, and the rest move up", () => {
  const sim = rich();
  clearPlant(sim);
  const a = sim.newSite(-30, 10);
  sim.digTo(a, 6);
  sim.mothball(a);
  const keep = sim.newSite(40, -45);
  sim.digTo(keep, 6);
  sim.mothball(keep);
  const big = sim.newSite(-24, 10), c = sim.newSite(-60, -40);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", c));
  const crew = sim.crew(c).workers;
  assert.ok(crew > 0);
  run(sim, 2);
  assert.equal(sim.s.sites.length, 4, "nothing swallowed yet");
  sim.digTo(big, 40);
  const ev = runEvents(sim, 2);
  assert.deepEqual(sim.s.sites.map((x) => x.n), [2, 3, 4], "site 1 went");
  assert.ok(ev.some((e) => e.type === "removed" && e.n === 1 && !e.pit), "with a toast");
  assert.equal(sim.crew(2).workers, crew, "the crew of the last site still works there (it's number 2 now)");
  assert.equal(sim.s.workers.filter((u) => u.site === 3).length, 0, "nobody points past the end");
  assert.equal(sim.s.pits.length, 0, "no pit to keep: the bigger one holds it");
  assert.deepEqual(reloaded(sim), Array.from(sim.ground.g), "the ground is the same after a reload");
  assert.equal(sim.status(0), "off", "the mothballed site that sticks out stays");
});

test("a new site in an old pit isn't removed, though it starts inside the pit", () => {
  const sim = rich();
  clearPlant(sim);
  const a = sim.newSite(-40, 15);
  sim.digTo(a, 30);
  sim.mothball(a);
  const sh = sim.shapes[a], b = sim.newSite(sh.x + sh.R * 0.6, 15);
  assert.ok(b >= 0);
  assert.ok(sim.shapes[b].d > 5, "it starts down in the old pit");
  run(sim, 3);
  assert.equal(sim.s.sites.length, 2, "both stay: the new one is waiting for a crew, the old one sticks out past it");
});

test("removing a site: its pit stays, and a new site on its floor digs deeper where the old one was stuck at the fence", () => {
  const sim = rich();
  clearPlant(sim);
  const i = sim.newSite(-50, 0), site = sim.s.sites[i];
  sim.digTo(i, 40);
  // Widened until it reaches the fence.
  while (!sim.blocker(i)) { site.rf += 0.5; sim.refresh(); sim.ground.stamp(sim.shapes[i]); sim.cache[i] = null; }
  assert.equal(sim.blocker(i).by, "fence");
  const rf = site.rf, ground = Array.from(sim.ground.g);
  assert.ok(sim.remove(i));
  assert.equal(sim.s.sites.length, 0, "with an empty heap it goes at once");
  assert.equal(sim.s.pits.length, 1, "its pit is kept");
  assert.deepEqual(Array.from(sim.ground.g), ground, "the ground doesn't change");
  assert.deepEqual(reloaded(sim), ground, "nor after a reload");
  assert.equal(sim.pick(-50, 0).kind, "ground", "tapping its floor is open ground now");
  assert.equal(sim.siteProblem(-50, 0), null, "where a new site can start");
  const j = sim.newSite(-50, 0);
  assert.ok(Math.abs(sim.shapes[j].d - 40) < 0.2, `it starts on the old floor (${sim.shapes[j].d.toFixed(1)} m)`);
  assert.ok(sim.shapes[j].rf < rf, "with a narrow floor of its own");
  assert.equal(sim.blocker(j), null, "so it isn't stuck at the fence");
  for (let n = 0; n < 6; n++) sim.buy("worker");
  for (const id of ["tools", "tools", "tools", "hauler", "hauler"]) sim.buy(id);
  while (sim.assign("worker", j));
  run(sim, 600);
  assert.ok(sim.shapes[j].d > 40.1, `and it digs deeper (${sim.shapes[j].d.toFixed(2)} m)`);
  // Haulers drive round the old pit as round any hole.
  assert.ok(obstacles(sim.holes()).length > obstacles(sim.shapes).length);
});

test("a removed site with dirt on its heap waits for the haulers; a pit that a deeper site swallows is forgotten", () => {
  const sim = rich();
  clearPlant(sim);
  const i = sim.newSite(-30, 10);
  for (let n = 0; n < 3; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  run(sim, 30);
  assert.ok(sim.s.sites[i].heap.t > 0, "dirt on the heap");
  sim.remove(i);
  assert.equal(sim.s.sites.length, 1, "it waits");
  assert.equal(sim.crew(i).workers, 0, "its crew went home");
  assert.equal(sim.pick(-30, 10).kind, "ground", "and you can't tap it any more");
  assert.equal(sim.active(), 0, "it doesn't count as working");
  for (let t = 0; t < 600 && sim.s.sites.length; t += 10) run(sim, 10);
  assert.equal(sim.s.sites.length, 0, "the haulers took the heap, and it went");
  assert.equal(sim.s.pits.length, 1);
  // A new site in the same spot digs deeper: once its cone holds the old pit, the pit isn't kept any more.
  const j = sim.newSite(-30, 10);
  sim.digTo(j, 30);
  run(sim, 2);
  assert.equal(sim.s.pits.length, 0, "swallowed");
  assert.deepEqual(reloaded(sim), Array.from(sim.ground.g));
});

test("removing all sites at once (or only the mothballed ones): crews go home, the pits stay, heaps are hauled first", () => {
  const sim = rich();
  clearPlant(sim);
  const a = sim.newSite(-50, 10), b = sim.newSite(-25, 30), c = sim.newSite(-60, 40);
  sim.digTo(a, 12); sim.digTo(b, 8); sim.digTo(c, 5);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", b));
  sim.mothball(a); sim.mothball(c);
  const ground = Array.from(sim.ground.g);
  // Only the mothballed ones: a and c go, b keeps digging.
  const off = sim.removeAll(true);
  assert.deepEqual(off.sort(), [1, 3]);
  assert.equal(sim.s.sites.length, 1);
  assert.equal(sim.s.sites[0].n, 2, "the working site stays");
  assert.ok(sim.crew(0).workers > 0, "with its crew");
  assert.equal(sim.s.pits.length, 2, "their pits are kept");
  assert.deepEqual(Array.from(sim.ground.g), ground, "the ground doesn't change");
  assert.deepEqual(sim.removeAll(true), [], "nothing mothballed is left");
  // Then all: the working site has dirt on its heap, so it waits for the haulers.
  run(sim, 20);
  assert.ok(sim.s.sites[0].heap.t > 0);
  const all = sim.removeAll();
  assert.deepEqual(all, [2]);
  assert.equal(sim.s.sites.length, 1, "it waits for the haulers");
  assert.equal(sim.crew(0).workers, 0, "its crew went home");
  assert.equal(sim.active(), 0);
  assert.equal(sim.pick(-25, 30).kind, "ground", "and you can't tap it any more");
  assert.deepEqual(sim.removeAll(), [], "a site already going isn't counted again");
  for (let t = 0; t < 600 && sim.s.sites.length; t += 10) run(sim, 10);
  assert.equal(sim.s.sites.length, 0, "then it goes");
  assert.equal(sim.s.pits.length, 3);
  assert.deepEqual(reloaded(sim), Array.from(sim.ground.g), "the ground is the same after a reload");
  assert.equal(sim.siteProblem(-50, 10), null, "a new site can start on an old floor");
  assert.equal(sim.heap(0), null, "with no sites there's no heap (the screen asks for one)");
});

test("two pits that hold each other: one goes, the other stays, and the ground is kept", () => {
  const sim = rich();
  clearPlant(sim);
  const a = sim.newSite(-30, 10);
  sim.digTo(a, 12);
  sim.s.sites[a].heap.t = 5;      // it waits for the haulers
  sim.mothball(a);
  // A removed pit in the same place, as deep: each holds the other.
  sim.s.pits.push({ x: -30, z: 10, d: 12, rf: sim.s.sites[a].rf, seed: sim.s.sites[a].seed });
  sim.refresh();
  const ground = Array.from(sim.ground.g);
  sim.sweepAll = true;
  sim.sweep();
  assert.equal(sim.s.pits.length, 1, "the pit isn't dropped for a site that's waiting to go");
  sim.s.sites.forEach((x) => { x.heap.t = 0; });
  sim.sweepAll = true;
  sim.sweep();
  assert.equal(sim.s.sites.length + sim.s.pits.length, 1, "once the heap is empty one of them goes, not both");
  assert.deepEqual(reloaded(sim), ground, "the pit is still there after a reload");
});

test("an old save with sites that bigger pits swallowed is tidied up when it loads", () => {
  const sim = rich();
  clearPlant(sim);
  for (const [x, z] of [[-30, 10], [-26, 16], [-34, 12]]) { const k = sim.newSite(x, z); sim.digTo(k, 4); sim.mothball(k); }
  const big = sim.newSite(-30, 22);
  sim.digTo(big, 50);
  const json = JSON.parse(JSON.stringify(sim.toJSON()));
  assert.equal(json.sites.length, 4);
  const copy = Sim.load(json);
  assert.equal(copy.swept, 3, "three sites lay inside the big pit");
  assert.deepEqual(copy.s.sites.map((x) => x.n), [4]);
  assert.deepEqual(Array.from(copy.ground.g), Array.from(sim.ground.g));
  assert.equal(Sim.load(JSON.parse(JSON.stringify({ ...json, pits: undefined }))).s.pits.length, 0, "a save without pits has none");
});

test("below the groundwater the pits flood unless the pumps keep up", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const i = sim.newSite(-30, 20);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  run(sim, 30);
  sim.digTo(i, CONFIG.water.table - 2);
  assert.equal(sim.water().inflow, 0, "dry above the table");
  const dryRate = sim.digRate(i) / sim.workerRate(i);
  sim.digTo(i, CONFIG.water.table + 30);
  const wa = sim.water();
  assert.ok(wa.inflow > 0 && wa.dry < 1, "water comes in and there are no pumps");
  assert.ok(sim.flood(i) > 0, "the pit floods");
  assert.ok(sim.digRate(i) / sim.workerRate(i) < dryRate * 0.5, "and digs slower");
  assert.equal(sim.offers().find((o) => o.id === "pumps").locked, null);
  while (sim.water().dry < 1 && sim.buy("pumps"));
  assert.equal(sim.water().dry, 1, "pumps keep up");
  assert.ok(Math.abs(sim.digRate(i) / sim.workerRate(i) - dryRate) < 1e-9, "full pace again");
  // A mothballed site lets no water in: nothing gets worse while it waits.
  const pumps = sim.s.pumps;
  sim.s.pumps = 0;
  sim.mothball(i);
  assert.equal(sim.water().inflow, 0);
  sim.s.pumps = pumps;
});

test("orders: a buyer pays more for a layer, counted as it's washed", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const deep = sim.newSite(-40, 20), shallow = sim.newSite(30, 30);
  sim.digTo(deep, 35);
  for (let n = 0; n < 10; n++) sim.buy("worker");
  sim.setGoal(shallow, 5);
  staff(sim);
  sim.s.orderT = 0;
  run(sim, 1);
  const o = sim.s.order;
  assert.ok(o, "an order comes once a plant is upgraded and a site has reached clay");
  assert.notEqual(o.layer, "stone", "not for the deepest layer reached");
  const L = CONFIG.layers.find((l) => l.id === o.layer), top = layerAt(35);
  assert.ok(o.mult >= CONFIG.orders.min && L.value * o.mult / L.hard > top.value / top.hard, "it pays better than digging deep, per second");
  // Point the shallow site at the order's layer and let it deliver.
  sim.setGoal(shallow, Math.max(L.from + 1, 1));
  const earned = sim.s.earned;
  let done = false;
  for (let t = 0; t < 4 * 3600 && !done; t += 10) { staff(sim); done = runEvents(sim, 10).some((e) => e.type === "orderDone"); }
  assert.ok(done, `the order is delivered (${o.done.toFixed(0)}/${o.need})`);
  assert.equal(sim.s.orders, 1);
  assert.equal(sim.s.order, null, "and the next comes after a pause");
  assert.ok(sim.s.earned > earned);
  sim.s.orderT = 0; run(sim, 1);
  assert.ok(sim.s.order);
  sim.skipOrder();
  assert.equal(sim.s.order, null, "an order can be turned down");
});

test("land: a site at the fence digs on once the plot next to it is bought", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const B = S.bounds;
  const i = sim.newSite(B.x1 - 8, 0);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  let t = 0;
  while (!sim.blocker(i) && t < 7200) { run(sim, 10); t += 10; }
  assert.equal(sim.blocker(i).by, "fence", "it reaches the fence");
  const max = sim.maxSites();
  assert.ok(sim.buy("land_e"));
  assert.equal(sim.fence.x1, B.x1 + CONFIG.land.plot.e, "the fence moves out");
  assert.deepEqual(sim.fence, fenceFor({ e: 1 }));
  assert.equal(sim.maxSites(), max + CONFIG.land.sites, "room for more sites");
  assert.equal(sim.blocker(i), null, "the site digs on");
  // A plot is priced by its area, and every plot bought makes the next square metre dearer.
  const offer = (id) => sim.offers().find((o) => o.id === id);
  const f = sim.fence, perM2 = CONFIG.land.price * CONFIG.land.grow;
  assert.ok(Math.abs(offer("land_e").price / (perM2 * CONFIG.land.plot.e * (f.z1 - f.z0)) - 1) < 0.12, "east: a strip as long as the east side (rounded)");
  assert.ok(offer("land_n").price > offer("land_e").price, "the north side is longer, so its strip costs more");
  const before = offer("land_e").price;
  for (let n = 1; n < CONFIG.land.max.e; n++) { sim.s.cash = 1e30; assert.ok(sim.buy("land_e"), `plot ${n + 1} on the east`); }
  assert.equal(offer("land_e").price, null, `${CONFIG.land.max.e} plots on the east at most`);
  assert.ok(offer("land_w").price > before, "each plot makes the next dearer");
  // All of it: about ten times the land there was (300 × 204 m).
  const all = fenceFor(CONFIG.land.max), area = (all.x1 - all.x0) * (all.z1 - all.z0);
  assert.ok(area > 9.5 * 300 * 204 && area < 11 * 300 * 204, `all the land: ${all.x1 - all.x0} × ${all.z1 - all.z0} m`);
});

test("the autoplayer buys land where its sites are stuck, and opens them again", () => {
  const sim = rich(), bot = new Bot(sim);
  clearPlant(sim);
  fleet(sim);
  const B = S.bounds, i = sim.newSite(B.x0 + 8, 0);
  for (let n = 0; n < 4; n++) sim.buy("worker");
  while (sim.assign("worker", i));
  for (let t = 0; t < 7200 && !sim.blocker(i); t += 10) run(sim, 10);
  assert.equal(sim.blocker(i).by, "fence");
  assert.equal(bot.side(i), "w", "stuck at the west fence");
  bot.park(i);
  assert.ok(sim.s.sites[i].off, "parked");
  assert.equal(bot.landSide(), "w", "wants land to the west");
  // The shop buys the cheapest useful thing first; land comes once it's the best deal.
  for (let n = 0; n < 50 && !sim.s.land.w; n++) { sim.s.cash = 1e12; bot.shop(); }
  assert.ok(sim.s.land.w >= 1, "bought land to the west");
  assert.equal(sim.s.land.e + sim.s.land.n + sim.s.land.s, 0, "and nowhere else");
  bot.manage();
  assert.ok(!sim.s.sites[i].off, "the site is open again");
});

test("haulers share the heaps, buffers hold, and excavators do the heavy work", () => {
  const sim = rich();
  clearPlant(sim);
  const a = sim.newSite(-6, 6), b = sim.newSite(25, 25);
  for (let n = 0; n < 8; n++) sim.buy("worker");
  for (let n = 0; n < 4; n++) sim.buy("hauler");
  while (sim.assign("worker", a) | sim.assign("worker", b));
  sim.buy("fleet"); sim.buy("plantRate"); sim.buy("plantRate");
  sim.digTo(a, 18);
  const before = sim.rates().dig;
  assert.ok(sim.buy("excavator") && sim.buy("excavator"));
  run(sim, 60);
  assert.ok(sim.crew(a).digE + sim.crew(b).digE === 2, "the excavators arrived");
  assert.ok(sim.rates().dig > before * 1.5, "and dig more than all the workers");
  let most = 0, mostFeed = 0;
  for (let t = 0; t < 900; t += 0.1) {
    sim.tick(0.1);
    sim.s.sites.forEach((s, i) => { most = Math.max(most, s.heap.t - sim.heapCap(i)); });
    mostFeed = Math.max(mostFeed, sim.s.washers[0].feed.t);
    sim.events.length = 0;
  }
  assert.ok(most <= 1e-6, `heaps stay within their limit (${most.toFixed(1)} t over)`);
  assert.ok(mostFeed <= sim.feedCap() + sim.payload() + 1e-6, `the stockpile too (${mostFeed.toFixed(1)})`);
  const served = new Set(sim.s.haulers.map((x) => x.site));
  assert.ok(served.has(a) || served.has(b));
  const r = sim.rates();
  assert.ok(r.dig > 0 && r.haul > 0 && r.wash > 0 && ["dig", "haul", "wash"].includes(r.slow));
  // Haulers drive round the pits, not through them.
  const pts = route([-40, 6.5], [40, 5.5], obstacles(sim.shapes), sim.fence);
  for (let k = 1; k < pts.length; k++) {
    const p = pts[k - 1], q = pts[k];
    for (let u = 0; u <= 1; u += 0.02) assert.ok(sim.ground.depth(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) < 0.05, "the route stays on the surface");
  }
});

test("a big mine needs big crews: more workers, excavators and haulers, the price growing slower past the old caps", () => {
  const sim = rich();
  const price = (id) => sim.offers().find((o) => o.id === id).price;
  const steps = (id, n) => { const out = []; for (let k = 0; k < n; k++) { out.push(price(id)); assert.ok(sim.buy(id), `${id} #${k + 1}`); } return out; };
  sim.buy("fleet"); sim.newSite(-10, 6); sim.digTo(0, 4);
  const w = steps("worker", 60), e = steps("excavator", 30), h = steps("hauler", 40);
  assert.ok(CONFIG.worker.max >= 80 && CONFIG.excavator.max >= 30 && CONFIG.hauler.max >= 40, "caps for a mine of 30 sites");
  // The same prices as before up to the old caps (24 workers, 9 excavators, 12 haulers), then slower.
  assert.equal(w[10], nice(CONFIG.worker.price * Math.pow(CONFIG.worker.grow, 10)));
  assert.equal(e[5], nice(CONFIG.excavator.price * Math.pow(CONFIG.excavator.grow, 5)));
  const per = (list, a, b) => Math.pow(list[b] / list[a], 1 / (b - a));   // prices are rounded: the growth over a span
  assert.ok(per(w, 30, 59) < 1.25 && per(e, 12, 29) < 1.3 && per(h, 15, 39) < 1.2, "gentler growth past the old caps");
  assert.ok(e[29] < 2e9, `the 30th excavator costs $${e[29].toExponential(1)}`);
  // A widened floor makes room for more machines.
  const sh = sim.shapes[0];
  assert.equal(room({ ...sh, d: 120, rf: 7 }).excavators, 4);
  assert.ok(room({ ...sh, d: 120, rf: 20 }).excavators > 6, "a wide floor holds more excavators");
  assert.ok(room({ ...sh, d: 120, rf: 20 }).big >= 3, "and more mining shovels");
});

test("mining shovels: three models, each from its own depth, with their own room on a site, digging far more", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const i = sim.newSite(-30, 20);
  const o = () => Object.fromEntries(sim.offers().map((x) => [x.id, x]));
  assert.equal(o().backhoe.locked, "needExcTier", "first the excavators must be big");
  assert.equal(o().wheel.locked, "needExcTier");
  sim.digTo(i, 4);
  for (let k = 0; k < 3; k++) { assert.ok(sim.buy("excavator") && sim.buy("excTier")); }
  assert.equal(o().backhoe.locked, "needDepth");
  sim.digTo(i, 45);
  assert.equal(o().backhoe.locked, null);
  assert.equal(o().shovel.locked, "needDepth", "the face shovel only from 60 m");
  for (let k = 0; k < 4; k++) sim.buy("pumps");
  staff(sim);
  run(sim, 120);
  assert.equal(sim.water().dry, 1, "pumped dry");
  const before = sim.digRate(i);
  assert.ok(sim.buy("backhoe"));
  assert.equal(sim.crew(i).big, 1, "it drives to the site");
  assert.equal(sim.assign("big", i), false, "one fits a floor that size");
  run(sim, 200);
  assert.equal(sim.crew(i).digB.length, 1, "and arrived");
  assert.ok(sim.digRate(i) > before + sim.excRate(i) * 3, "one digs more than several excavators");
  // A bigger model on a deeper site, the biggest free one goes first; − sends back the smallest.
  sim.digTo(i, 110);
  for (const id of ["shovel", "eshovel"]) { assert.equal(o()[id].locked, null); }
  assert.ok(CONFIG.big.models[2].bucket / CONFIG.big.models[2].cycle > CONFIG.big.models[1].bucket / CONFIG.big.models[1].cycle);
  assert.ok(sim.unassign("big", i));
  assert.ok(sim.buy("eshovel") && sim.buy("shovel"));
  sim.s.big.forEach((u) => { if (u.site >= 0) sim.unassign("big", u.site); });
  assert.ok(sim.assign("big", i));
  assert.equal(sim.s.big.find((u) => u.site === i).m, 2, "the biggest that may go this deep");
  // Mothballing sends them off the site too: they park on the rim.
  sim.mothball(i);
  run(sim, 300);
  assert.equal(sim.crew(i).big, 0);
  for (const u of sim.s.big) assert.ok(sim.ground.depth(...sim.at(u)) < 0.05, "parked on the grass");
});

test("the bucket wheel widens the site it's on while the crew digs down, and at a target widens with them", () => {
  const sim = rich();
  clearPlant(sim);
  fleet(sim);
  const i = sim.newSite(-20, 10);
  sim.digTo(i, 10);
  for (let k = 0; k < 2; k++) { assert.ok(sim.buy("excavator") && sim.buy("excTier")); }
  assert.equal(room(sim.shapes[i]).wheel, 0, "not on a shallow site");
  assert.equal(sim.offers().find((x) => x.id === "wheel").locked, "needDepth");
  sim.digTo(i, 20);
  staff(sim);
  assert.ok(sim.buy("wheel"));
  assert.equal(sim.crew(i).wheel, 1);
  assert.equal(sim.assign("wheel", i), false, "one a site");
  const d0 = sim.s.sites[i].d, rf0 = sim.s.sites[i].rf, room0 = room(sim.shapes[i]).workers;
  work(sim, 1200);
  const site = sim.s.sites[i];
  assert.ok(site.d > d0, "the crew still digs down");
  assert.ok(site.rf > rf0 + 2, `and the wheel widens the floor (${rf0.toFixed(1)} → ${site.rf.toFixed(1)} m)`);
  assert.ok(room(sim.shapes[i]).workers > room0, "which makes room for more crew");
  // A wheel on its own still widens; a wide floor's walls are the rock's, the ground deepest of the cones.
  const sim2 = rich();
  clearPlant(sim2);
  fleet(sim2);
  const j = sim2.newSite(-20, 10);
  sim2.digTo(j, 20);
  for (let q = 0; q < 2; q++) { assert.ok(sim2.buy("excavator") && sim2.buy("excTier")); }
  while (sim2.unassign("exc", j));
  sim2.buy("wheel");
  const r0 = sim2.s.sites[j].rf;
  run(sim2, 120);   // (by 3 minutes it has widened to the office)
  assert.equal(sim2.s.sites[j].d, 20, "it doesn't dig down");
  assert.ok(sim2.s.sites[j].rf > r0 + 1, "it widens");
  assert.ok(Math.abs(sim2.ground.depth(sim2.shapes[j].x + sim2.s.sites[j].rf - 0.3, sim2.shapes[j].z) - 20) < 1e-6, "the floor reaches out");
  assert.ok(sim2.rates().dig > 0, "and counts in the bar");
  // It stops at a wash plant, like any hole: then it waits.
  const sh = sim2.shapes[j];
  sim2.s.washers[0].x = sh.x + sh.reach + 3; sim2.s.washers[0].z = sh.z;
  sim2.dirty({ x0: -1e9, x1: 1e9, z0: -1e9, z1: 1e9 });
  const r1 = sim2.s.sites[j].rf;
  run(sim2, 900);
  assert.ok(sim2.wideBlocker(j), "the plant is in the way");
  assert.ok(sim2.s.sites[j].rf - r1 < 2, "so it stops widening");
  // At a target, the whole crew widens: the wheel adds to it.
  const sim3 = rich();
  clearPlant(sim3);
  fleet(sim3);
  const k = sim3.newSite(-20, 10);
  sim3.digTo(k, 20);
  for (let q = 0; q < 2; q++) { assert.ok(sim3.buy("excavator") && sim3.buy("excTier")); }
  sim3.setGoal(k, 20);
  staff(sim3);
  run(sim3, 120);
  const slow = sim3.digRate(k);
  sim3.buy("wheel");
  // (Its heap holds 90 s of the crew's digging, so before long it widens up to the office: take the best moment.)
  let fast = 0;
  for (let t = 0; t < 200; t += 10) { run(sim3, 10); fast = Math.max(fast, sim3.digRate(k) + sim3.wheelDig(k)); }
  assert.equal(sim3.next(k).mode, "widen");
  assert.ok(fast > slow * 3, "the wheel widens far faster than the excavators");
});

test("what's for sale, and what's locked", () => {
  const sim = new Sim();
  const ids = () => sim.offers().map((o) => o.id);
  assert.deepEqual(ids(), ["worker", "tools", "excavator", "backhoe", "shovel", "eshovel", "wheel", "blasting", "pumps", "hauler", "fleet", "plantRate", "recovery", "washer", "land_n", "land_e", "land_w", "land_s"]);
  const o = Object.fromEntries(sim.offers().map((x) => [x.id, x]));
  assert.equal(o.worker.price, CONFIG.worker.price);
  assert.equal(o.worker.can, false, "no money yet");
  assert.equal(o.excavator.locked, "needTrucks");
  assert.equal(o.blasting.locked, "needExcavator");
  assert.equal(o.pumps.locked, "needDepth");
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
  sim.digTo(i, 4);
  assert.ok(sim.buy("excavator"));
  assert.ok(sim.crew(i).excavators === 1, "and goes to work");
  assert.equal(sim.assign("exc", i), false, "a site that deep has room for one");
  assert.ok(sim.buy("excavator"));
  assert.equal(sim.free("exc"), 1, "the second waits in the yard");
  sim.digTo(i, 40);
  assert.ok(sim.assign("exc", i), "a deeper site has room for more");
  assert.equal(sim.offers().find((x) => x.id === "blasting").locked, null);
  assert.ok(sim.buy("blasting"));
  assert.ok(sim.hard(i) < sim.layer(i).hard, "blasting makes the rock easier to dig");
  assert.ok(sim.buy("fleet"));
  assert.equal(sim.payload(), CONFIG.hauler.tiers[2].t, "every hauler gets the new model");
  // A bigger plant needs room: next to a hole there is none until it's moved.
  const sim2 = rich();
  clearPlant(sim2);
  const big = plantRect(sim2.s.washers[0], 1, 0);
  const k = sim2.newSite(big.x1 + 3, (big.z0 + big.z1) / 2);
  sim2.digTo(k, 3);
  assert.equal(sim2.offers().find((x) => x.id === "plantRate").locked, "noRoom");
  const sim3 = rich();
  assert.ok(sim3.buy("plantRate") && sim3.buy("plantRate") && sim3.buy("plantRate"));
  assert.ok(sim3.buy("washer"), "a second plant");
  assert.equal(sim3.s.washers.length, 2);
  assert.equal(sim3.washerProblem(1, sim3.s.washers[1].x, sim3.s.washers[1].z), null, "on a free spot");
});

test("a new site can't start on a plant, the office, the fence or another site's floor", () => {
  const sim = new Sim(), w = sim.s.washers[0];
  assert.equal(sim.siteProblem(w.x, w.z), "washer");
  assert.equal(sim.siteProblem(S.office[0], S.office[1]), "office");
  assert.equal(sim.siteProblem(S.bounds.x0 + 0.5, 0), "fence");
  sim.newSite(-20, 0);
  assert.equal(sim.siteProblem(-19.5, 0.5), "hole");
  assert.equal(sim.pick(-19.5, 0.5).kind, "site");
  assert.equal(sim.pick(w.x, w.z).kind, "washer");
  assert.equal(sim.pick(-15, 30).kind, "ground");
  for (let k = 1; k < S.maxSites; k++) assert.ok(sim.newSite(-75 + (k % 8) * 20, -58 + Math.floor(k / 8) * 9 + (k >= 16 ? 60 : 0)) >= 0, `site ${k}`);
  assert.equal(sim.siteProblem(-10, 30), "max");
  sim.mothball(3);
  assert.equal(sim.siteProblem(-10, 30), null, "a mothballed site doesn't count");
});

test("the same result whatever the time step (so time away is fair)", () => {
  const make = () => {
    const sim = rich();
    const i = sim.newSite(-8, 6);
    for (const id of ["worker", "worker", "worker", "hauler", "hauler", "plantRate", "tools", "fleet"]) sim.buy(id);
    while (sim.assign("worker", i));
    sim.digTo(i, 8);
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
  assert.ok(Math.abs(a.depth - b.depth) < 0.5, `and dig as deep (${a.depth.toFixed(2)} m, ${b.depth.toFixed(2)} m)`);
});

test("time away is capped, and a save picks up where it left off, ground and all", () => {
  const sim = rich();
  clearPlant(sim);
  const i = sim.newSite(-8, 6), j = sim.newSite(4, 8);
  for (const id of ["worker", "worker", "worker", "hauler"]) sim.buy(id);
  staff(sim);
  sim.setGoal(j, 5);
  const r = sim.advance(48 * 3600);
  assert.equal(r.seconds, CONFIG.away.cap);
  assert.ok(r.cash > 0 && r.depth > 0);
  const json = JSON.parse(JSON.stringify(sim.toJSON()));
  assert.ok(JSON.stringify(json).length < 200000, "the save stays small: the ground isn't in it");
  const copy = Sim.load(json);
  assert.deepEqual(Array.from(copy.ground.g), Array.from(sim.ground.g), "the ground is the same after loading");
  run(sim, 300); run(copy, 300);
  assert.equal(copy.s.earned, sim.s.earned, "a loaded save runs exactly like the original");
  assert.equal(Sim.load({ v: 3, cash: 5 }).s.cash, 0, "a save from the third concept starts over");
  assert.deepEqual(Object.keys(newState().plant).sort(), Object.keys(Sim.load({ v: 4, plant: {} }).s.plant).sort());
  assert.ok(i >= 0);
});

/** A rich mine with deep pits that overlap, everything bought, and a crew on every site. */
function deepMine() {
  const sim = rich();
  sim.s.cash = 1e30;
  for (let k = 0; k < 3; k++) for (const d of "news") sim.buy("land_" + d);
  Object.assign(sim.s, { fleet: 6, tools: 3, excTier: 5, blast: 4, pumps: 7, road: 4 });
  Object.assign(sim.s.plant, { rate: 8, rec: 6 });
  Object.assign(sim.s.washers[0], { x: -150, z: -80 });
  for (const [x, z, d] of [[-60, 0, 500], [-10, -40, 300], [60, -60, 420], [90, 30, 60], [-40, 60, 15]]) sim.digTo(sim.newSite(x, z), d);
  for (const [id, n] of [["excavator", 12], ["backhoe", 2], ["eshovel", 3], ["wheel", 2], ["worker", 30], ["hauler", 30]]) for (let k = 0; k < n; k++) sim.buy(id);
  sim.s.sites.forEach((_, i) => { for (const k of ["wheel", "big", "exc", "worker"]) while (sim.assign(k, i)); });
  sim.s.cash = 0;       // what it earns would drown in 1e30
  return sim;
}
const near = (a, b, share, what) => assert.ok(Math.abs(a - b) <= share * Math.max(Math.abs(a), Math.abs(b)), `${what}: ${a} and ${b}`);

test("what's kept between ticks (prices, crews, haulers coming) is what counting again gives", () => {
  const sim = deepMine(), dug = sim.s.dug;
  for (let k = 0; k < 40; k++) {
    for (let t = 0; t < 10; t++) { sim.tick(1); sim.events.length = 0; }
    if (k === 15) sim.mothball(3);
    if (k === 20) sim.remove(3);
    assert.deepEqual(sim.s.sites.map((_, i) => sim.crew(i)), sim.countCrews(), "crews");
    if (sim.claims) assert.deepEqual(sim.claims, sim.countClaims(), "haulers coming");
    sim.s.sites.forEach((_, i) => {
      for (const n of [sim.next(i), sim.wide(i)]) {
        const real = sim.ground.cost(n.sh);
        // The lowest it says it could be is never more than it is: a site is never told to wait too long.
        if (n.known >= 0) assert.ok(n.known - n.cut <= real + 1e-6, `at least ${n.known - n.cut} t, really ${real} t`);
        near(n.cost, real, 1e-9, "the price of a step");
      }
    });
  }
  assert.ok(sim.s.dug > dug && sim.s.sites.length === 4, "it did dig, and a site went");
});

test("time away on a deep mine: rough digging comes to the same, the ground is whole after it, and slices change nothing", () => {
  const start = JSON.stringify(deepMine().toJSON()), load = () => Sim.load(JSON.parse(start));
  const exact = load(), away = load(), sliced = load(), T = 1800;
  for (let t = 0; t < T; t++) { exact.tick(1); exact.events.length = 0; }
  const r = away.advance(T);
  assert.equal(r.seconds, T);
  const was = JSON.parse(start).sites, deeper = was.map((site, i) => away.s.sites[i].d - site.d);
  assert.ok(r.cash > 0 && deeper.filter((d) => d > 5).length >= 2, `sites went deeper while away: ${deeper.map((d) => d.toFixed(1))}`);
  near(away.s.dug, exact.s.dug, 0.01, "tonnes");
  near(away.s.earned, exact.s.earned, 0.01, "dollars");
  exact.s.sites.forEach((site, i) => near(away.s.sites[i].d, site.d, 0.02, `depth of site ${i}`));
  // Every point of the ground is dug, not only the ones looked at on the way: the same as loading the save.
  assert.equal(away.ground.rough.size, 0);
  assert.deepEqual(away.ground.g, Sim.load(JSON.parse(JSON.stringify(away.toJSON()))).ground.g);
  // In slices of no time at all (a tick each), with more time added on the way.
  const job = sliced.away(T - 600);
  let n = 0;
  while (!job.run(0)) if (++n === 100) job.more(600);
  assert.ok(n > 1000, "many slices");
  assert.deepEqual(job.result(), r);
  assert.deepEqual(sliced.toJSON(), away.toJSON());
  job.more(1e9);
  assert.equal(job.total, CONFIG.away.cap, "still capped");
});

test("pace: the autoplayer's first two hours", () => {
  const sim = new Sim(), bot = new Bot(sim);
  run(sim, 2 * 3600, 0.1, bot);
  const at = (id, n) => { const t = bot.first(id, n); return t === null ? Infinity : t / 60; };
  // Something new about every few minutes early on (docs/IDLE-IDEAS.md): these bands hold the pace.
  const bands = [["worker", 1, 0, 3], ["hauler", 1, 1, 8], ["plantRate", 1, 8, 25], ["fleet", 1, 12, 35], ["excavator", 1, 15, 45], ["washer", 1, 45, 110], ["pumps", 1, 40, 120]];
  for (const [id, n, lo, hi] of bands) {
    const m = at(id, n);
    assert.ok(m >= lo && m <= hi, `${id} #${n} at ${m.toFixed(1)} min, want ${lo}–${hi}`);
  }
  // Never a long wait for the next thing to buy.
  const g1 = bot.longestGap(0, 3600) / 60, g2 = bot.longestGap(3600, 7200) / 60;
  assert.ok(g1 <= 7, `longest wait in the first hour: ${g1.toFixed(1)} min`);
  assert.ok(g2 <= 10, `longest wait in the second hour: ${g2.toFixed(1)} min`);
  // The manager's part: more than one site, a plant moved out of the way, pits that met.
  assert.ok(bot.sites >= 3, `${bot.sites} sites`);
  assert.ok(bot.moves >= 1, `${bot.moves} plant moves`);
  assert.ok(sim.s.touched.length >= 1, "at least two pits met");
  assert.ok(sim.depth > 30 && sim.depth < 120, `deepest after 2 h: ${sim.depth.toFixed(0)} m`);
});
