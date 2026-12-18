// Idle Miner's rules without a browser: layers and depth, the pit's shape, digging by hand (down the ramp, dig,
// up to the plant), walking, miners, trucks and excavators, the plant, buying and what is locked, saving, time
// away, the same result whatever the time step, and the pace of the game as the autoplayer plays it
// (docs/IDLE-MINER.md, "Pace").
//
//   node --test tests/idle-miner/rules.test.mjs     (npm run test:idle-miner)
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/idle-miner/src/config.js";
import { Sim, newState, layerAt, nextLayer, nice, depthOf, tonnesAt } from "../../games/idle-miner/src/sim.js";
import { pitShape, height, walkPath, truckPaths, minerSpot, excavatorSpot, shownDepth, rimDist } from "../../games/idle-miner/src/site.js";
import { Bot } from "../../games/idle-miner/src/bot.js";

const S = CONFIG.site;
function run(sim, seconds, dt = 0.1, bot = null) {
  for (let t = 0; t < seconds; t += dt) { if (bot) bot.step(dt); else sim.tick(dt); sim.events.length = 0; }
}
/** Walk the player along a route of points, a frame at a time. */
function follow(sim, pts, max = 60) {
  let k = 0;
  for (let t = 0; t < max && k < pts.length; t += 1 / 60) {
    const pl = sim.s.player, [x, z] = pts[k], dx = x - pl.x, dz = z - pl.z, d = Math.hypot(dx, dz);
    if (d < 0.08) { k++; continue; }
    sim.steer(dx / d, dz / d, Math.min(1 / 60, d / sim.playerSpeed()));
    sim.tick(1 / 60);
  }
  return k >= pts.length;
}
const rich = () => { const sim = new Sim(); sim.s.cash = 1e12; return sim; };
const deepen = (sim, m) => { sim.s.dug = tonnesAt(m); sim.shape = pitShape(m); };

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
  const sim = new Sim();
  assert.equal(sim.dig(1), CONFIG.layers[0].value, "a tonne of topsoil");
  assert.ok(sim.depth > 0);
});

test("the pit starts flat, then deepens and widens without jumps", () => {
  const flat = pitShape(0);
  assert.equal(flat.D, 0);
  assert.equal(height(flat, 0, 0), 0, "a field at first");
  let last = pitShape(0);
  for (let m = 0.1; m < 800; m *= 1.15) {
    const sh = pitShape(m);
    assert.ok(sh.D > last.D && sh.ox >= last.ox && sh.D <= S.maxShown, `deeper and wider at ${m.toFixed(1)} m`);
    assert.ok(Math.abs(height(sh, 0, sh.fz - 0.6) + sh.D) < 1e-9, "the floor is at -D");
    assert.ok(height(sh, sh.ox + 0.5, 0) === 0, "grass outside the rim");
    last = sh;
  }
  // The ramp runs from the rim to the floor, gently enough to walk up.
  const sh = pitShape(120);
  assert.ok(Math.abs(height(sh, sh.A[0], sh.A[1])) < 0.05, "the ramp starts at ground level");
  assert.ok(Math.abs(height(sh, sh.B[0], sh.B[1]) + sh.D) < 0.05, "and ends on the floor");
  for (let i = 1; i <= 50; i++) {
    const a = i / 50, b = (i - 1) / 50;
    const pa = [sh.A[0] + (sh.B[0] - sh.A[0]) * a, sh.A[1] + (sh.B[1] - sh.A[1]) * a], pb = [sh.A[0] + (sh.B[0] - sh.A[0]) * b, sh.A[1] + (sh.B[1] - sh.A[1]) * b];
    const slope = Math.abs(height(sh, ...pa) - height(sh, ...pb)) / Math.hypot(pa[0] - pb[0], pa[1] - pb[1]);
    assert.ok(slope < CONFIG.player.maxSlope, `ramp slope ${slope.toFixed(2)}`);
  }
  // Spots for miners and excavators are on the floor, and apart.
  const spots = [...Array(CONFIG.worker.max)].map((_, i) => minerSpot(sh, i)).concat([0, 1, 2].map((i) => excavatorSpot(sh, i)));
  for (const p of spots) assert.ok(Math.abs(height(sh, p[0], p[1]) + sh.D) < 0.02, "on the floor");
  for (let i = 0; i < spots.length; i++) for (let j = i + 1; j < spots.length; j++)
    assert.ok(Math.hypot(spots[i][0] - spots[j][0], spots[i][1] - spots[j][1]) > 0.9, `spots ${i} and ${j} apart`);
  // The plant, the office and the road stay clear of the biggest pit.
  const big = pitShape(1e6);
  for (const p of [S.tipByHand, S.tip, S.turn, S.pile, S.hopper, S.office, S.workshop, S.fuel, S.roadJoin])
    assert.ok(rimDist(big, p[0], p[1]) < -1.5, `${p} is outside the pit`);
});

test("by hand: dig on the staked patch, carry the bag to the plant, and it is washed into money", () => {
  const sim = new Sim();
  assert.ok(follow(sim, walkPath(sim.shape, [sim.s.player.x, sim.s.player.z], [0.5, 0.5], false, true).pts));
  for (let t = 0; t < 10; t += 1 / 60) { sim.steer(0, 0, 1 / 60); sim.tick(1 / 60); }
  assert.equal(sim.s.player.bag.n, sim.playerBag(), "standing still fills the bag");
  assert.ok(sim.depth > 0 && sim.shape.D > 0.3, "a hole appears");
  assert.ok(sim.inPit(), "and you're standing in it");
  // Walking straight out up the wall doesn't work: the ramp does.
  const pl = sim.s.player, x0 = pl.x;
  for (let i = 0; i < 200; i++) sim.steer(1, 0, 1 / 60);
  assert.ok(sim.inPit(), "you can't climb the wall");
  assert.ok(follow(sim, walkPath(sim.shape, [pl.x, pl.z], S.tipByHand, true, false).pts), `walked up the ramp to the plant (from ${x0.toFixed(1)})`);
  assert.equal(pl.bag.n, 0, "tipped into the hopper");
  assert.ok(sim.s.feed.t > 0);
  run(sim, 30);
  assert.equal(sim.s.feed.t, 0, "the plant washes it");
  const want = sim.playerBag() * CONFIG.load * CONFIG.layers[0].value * CONFIG.plant.recovery[0];
  assert.ok(Math.abs(sim.s.cash - want) < 1e-6, `paid ${sim.s.cash} for the recovered value ${want}`);
});

test("you can't walk off the site", () => {
  const sim = new Sim(), pl = sim.s.player;
  for (let i = 0; i < 3000; i++) sim.steer(1, 0, 1 / 60);
  assert.ok(pl.x < S.bounds.x1, "stopped at the fence");
  for (let i = 0; i < 3000; i++) sim.steer(0, 1, 1 / 60);
  assert.ok(pl.z < S.bounds.z1);
});

test("miners carry to the plant; with a truck they tip on the muck pile and the truck hauls", () => {
  const sim = rich();
  assert.ok(sim.buy("worker"));
  run(sim, 240);
  assert.ok(sim.s.earned > 0, "the miner's loads were washed");
  assert.equal(sim.offers().find((o) => o.id === "truck").locked, "needWorkers");
  assert.ok(sim.buy("worker"));
  assert.equal(sim.offers().find((o) => o.id === "truck").locked, sim.depth < CONFIG.truck.needsDepth ? "needDepth" : null);
  deepen(sim, 6);
  assert.ok(sim.buy("truck"));
  run(sim, 400);
  const w = sim.s.workers[0];
  assert.ok(["dig", "toMuck", "toSpot", "waitMuck"].includes(w.s), `with a truck a miner stays in the pit (${w.s})`);
  const tr = sim.s.trucks[0];
  assert.ok(tr.s, "the truck is on its way");
  const earned = sim.s.earned;
  run(sim, 300);
  assert.ok(sim.s.earned > earned, "and the plant keeps washing what it brings");
});

test("excavators fill the muck pile; trucks queue for the loading spot and the tip; buffers hold", () => {
  const sim = rich();
  for (const id of ["worker", "worker"]) sim.buy(id);
  deepen(sim, 50);
  for (const id of ["truck", "truck", "truck", "excavator", "excavator", "excavator", "plantRate", "plantRate"]) assert.ok(sim.buy(id), id);
  let most = 0, mostFeed = 0, both = 0;
  for (let t = 0; t < 900; t += 0.1) {
    sim.tick(0.1);
    most = Math.max(most, sim.s.muck.t); mostFeed = Math.max(mostFeed, sim.s.feed.t);
    const loading = sim.s.trucks.filter((x) => x.s === "load" || x.s === "loadWait").length;
    if (loading > 1) both++;
    sim.events.length = 0;
  }
  assert.equal(both, 0, "one truck at a time on the loading spot");
  assert.ok(most <= sim.muckCap() + CONFIG.worker.bag * CONFIG.load + 1e-6, `the muck pile stays within its limit (${most.toFixed(1)})`);
  assert.ok(mostFeed <= sim.feedCap() + sim.payload() + 1e-6, `the stockpile too (${mostFeed.toFixed(1)})`);
  const r = sim.rates();
  assert.ok(r.dig > 0 && r.haul > 0 && r.wash > 0 && ["dig", "haul", "wash"].includes(r.slow));
});

test("what's for sale, and what's locked", () => {
  const sim = new Sim();
  const ids = () => sim.offers().map((o) => o.id);
  assert.deepEqual(ids(), ["worker", "tools", "excavator", "blasting", "truck", "plantRate", "recovery", "pTool", "pBag", "pBoots"]);
  const o = Object.fromEntries(sim.offers().map((x) => [x.id, x]));
  assert.equal(o.worker.price, CONFIG.worker.price);
  assert.equal(o.worker.can, false, "no money yet");
  assert.equal(o.excavator.locked, "needTruck");
  assert.equal(o.truck.locked, "needWorkers");
  assert.equal(o.blasting.locked, "needExcavator");
  assert.equal(sim.buy("worker"), false);
  sim.s.cash = 1e12;
  for (let i = 0; i < CONFIG.worker.max; i++) assert.ok(sim.buy("worker"));
  assert.equal(sim.offers().find((x) => x.id === "worker").price, null, "a full crew");
  deepen(sim, 4);
  assert.ok(sim.buy("truck"));
  assert.ok(ids().includes("fleet") && ids().includes("road"), "trucks bring the fleet and road upgrades");
  assert.ok(sim.buy("excavator"));
  assert.equal(sim.offers().find((x) => x.id === "excavator").locked, "needDepth", "the second excavator needs a bigger pit");
  assert.equal(sim.offers().find((x) => x.id === "blasting").locked, "needDepth");
  deepen(sim, 40);
  assert.ok(sim.buy("excavator") && sim.buy("excavator") && sim.buy("blasting"));
  const hard = sim.layer().hard;
  assert.ok(sim.hard() < hard, "blasting makes the rock easier to dig");
  assert.ok(sim.buy("fleet"));
  assert.equal(sim.payload(), CONFIG.truck.tiers[1].t, "every truck gets the new model");
});

test("the same result whatever the time step (so time away is fair)", () => {
  const make = () => {
    const sim = rich();
    for (const id of ["worker", "worker", "worker", "plantRate", "tools"]) sim.buy(id);
    deepen(sim, 8);
    for (const id of ["truck", "truck", "excavator", "plantRate"]) sim.buy(id);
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
  for (const id of ["worker", "worker"]) sim.buy(id);
  deepen(sim, 5);
  sim.buy("truck"); sim.buy("excavator");
  const r = sim.advance(48 * 3600);
  assert.equal(r.seconds, CONFIG.away.cap);
  assert.ok(r.cash > 0 && r.depth > 0);
  const copy = Sim.load(JSON.parse(JSON.stringify(sim.toJSON())));
  run(sim, 300); run(copy, 300);
  assert.equal(copy.s.earned, sim.s.earned, "a loaded save runs exactly like the original");
  assert.equal(Sim.load({ v: 1, cash: 5 }).s.cash, 0, "a save from the first concept starts over");
  assert.deepEqual(Object.keys(newState().player).sort(), Object.keys(Sim.load({ v: 2, player: {} }).s.player).sort());
});

test("truck paths and walking paths stay out of the pit walls", () => {
  for (const m of [3, 20, 120, 600]) {
    const sh = pitShape(m), P = truckPaths(sh);
    for (const leg of [P.down, P.up, P.out]) {
      for (let i = 1; i < leg.pts.length; i++) {
        const a = leg.pts[i - 1], b = leg.pts[i], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25);
        for (let k = 1; k <= n; k++) {
          const p = [a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n], q = [a[0] + (b[0] - a[0]) * (k - 1) / n, a[1] + (b[1] - a[1]) * (k - 1) / n];
          const s = Math.abs(height(sh, ...p) - height(sh, ...q)) / Math.hypot(p[0] - q[0], p[1] - q[1]);
          assert.ok(s < 0.9, `truck path slope ${s.toFixed(2)} at ${m} m, near ${p.map((v) => v.toFixed(1))}`);
        }
      }
    }
    assert.ok(shownDepth(m) > 0);
  }
});

test("pace: the autoplayer's first two hours", () => {
  const sim = new Sim(), bot = new Bot(sim);
  run(sim, 2 * 3600, 0.1, bot);
  const at = (id, n) => { const t = bot.first(id, n); return t === null ? Infinity : t / 60; };
  // Something new about every few minutes early on (docs/IDLE-IDEAS.md): these bands hold the pace.
  const bands = [["worker", 1, 0, 3], ["truck", 1, 5, 25], ["excavator", 1, 10, 35], ["fleet", 1, 35, 90], ["plantRate", 3, 25, 60]];
  for (const [id, n, lo, hi] of bands) {
    const m = at(id, n);
    assert.ok(m >= lo && m <= hi, `${id} #${n} at ${m.toFixed(1)} min, want ${lo}–${hi}`);
  }
  // Never a long wait for the next thing to buy.
  const g1 = bot.longestGap(0, 3600) / 60, g2 = bot.longestGap(3600, 7200) / 60;
  assert.ok(g1 <= 7, `longest wait in the first hour: ${g1.toFixed(1)} min`);
  assert.ok(g2 <= 14, `longest wait in the second hour: ${g2.toFixed(1)} min`);
  assert.ok(sim.depth > 40 && sim.depth < 120, `depth after 2 h: ${sim.depth.toFixed(0)} m`);
});
