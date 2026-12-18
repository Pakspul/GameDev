// Idle Miner's rules without a browser: layers and prices, digging by hand (ladder, dig, bin), workers, the
// lift and its heap, machines, buying and what is locked, saving, time away, the same result whatever the time
// step, and the pace of the game as the autoplayer plays it (docs/IDLE-MINER.md, "Pace").
//
//   node --test tests/idle-miner/rules.test.mjs     (npm run test:idle-miner)
import { test } from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/idle-miner/src/config.js";
import { Sim, newState, layerAt, nextLayer, nice, plotOrigin } from "../../games/idle-miner/src/sim.js";
import { Bot } from "../../games/idle-miner/src/bot.js";

const P = CONFIG.plot;
function run(sim, seconds, dt = 0.1, bot = null) {
  for (let t = 0; t < seconds; t += dt) { if (bot) bot.step(dt); else sim.tick(dt); sim.events.length = 0; }
}
/** Walk the player to a world point, a frame at a time. */
function walkTo(sim, x, z, max = 30) {
  for (let t = 0; t < max; t += 1 / 60) {
    const pl = sim.s.player, dx = x - pl.x, dz = z - pl.z, d = Math.hypot(dx, dz);
    if (pl.leg) return true;            // stepped onto a ladder or the lift
    if (d < 0.05) return true;
    sim.steer(dx / d, dz / d, Math.min(1 / 60, d / sim.playerSpeed()));
    sim.tick(1 / 60);
  }
  return false;
}

test("layers, prices and depth", () => {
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
  assert.equal(nice(20), 20);
  assert.equal(nice(1234), 1000);
  assert.equal(nice(1260), 1500);
  assert.equal(nice(48), 48);
  const sim = new Sim();
  const p = sim.plot(0);
  assert.equal(sim.dig(p, P.loadsPerMeter), P.loadsPerMeter * CONFIG.layers[0].value, "a metre of topsoil");
  assert.equal(p.depth, 1);
});

test("by hand: ladder down, dig until the bag is full, ladder up, tip into the bin", () => {
  const sim = new Sim(), o = plotOrigin(0);
  assert.equal(sim.s.player.where, "top");
  assert.ok(walkTo(sim, o[0] - 6.5, o[1] + 5) && walkTo(sim, o[0] - 6.5, o[1] - 5.5), "round the pit");
  assert.ok(walkTo(sim, o[0] + P.ladderTop[0], o[1] + P.ladderTop[1]));
  assert.ok(sim.s.player.leg && sim.s.player.leg.kind === "down", "walking onto the ladder climbs down");
  run(sim, 3, 1 / 60);
  assert.equal(sim.s.player.where, "pit");
  assert.equal(sim.s.player.bag.n, 0);
  run(sim, 0.1, 1 / 60);
  sim.steer(0, 0, 0.3);
  run(sim, 10, 1 / 60);
  assert.equal(sim.s.player.bag.n, sim.playerBag(), "standing still fills the bag");
  assert.equal(sim.plot(0).dug, sim.playerBag(), "and the pit is that much deeper");
  const pl = sim.s.player;
  assert.ok(walkTo(sim, o[0] + P.ladderFoot[0], o[1] + P.ladderFoot[1]));
  run(sim, 3, 1 / 60);
  assert.equal(pl.where, "top");
  assert.equal(sim.s.cash, 0);
  assert.ok(walkTo(sim, o[0] + P.binFront[0], o[1] + P.binFront[1]));
  assert.equal(sim.s.cash, sim.playerBag() * CONFIG.layers[0].value, "the bin pays for the load");
  assert.equal(pl.bag.n, 0);
});

test("you can't walk into the pit or off your land", () => {
  const sim = new Sim();
  for (let i = 0; i < 600; i++) sim.steer(0, -1, 1 / 60);
  const pl = sim.s.player;
  assert.equal(pl.where, "top");
  assert.ok(pl.z > P.opening.z1, "stopped at the pit's south edge");
  for (let i = 0; i < 600; i++) sim.steer(1, 0, 1 / 60);
  assert.ok(pl.x <= P.size / 2, "stopped at the fence");
  for (let i = 0; i < 900; i++) sim.steer(0, -1, 1 / 60);
  assert.ok(pl.z >= -P.size / 2, "the next plot isn't yours yet");
});

test("workers dig and carry; the lift takes over the climbing; a full heap makes diggers wait", () => {
  const sim = new Sim();
  sim.s.cash = 1e6;
  assert.ok(sim.buy(0, "worker"));
  const w = sim.plot(0).workers[0];
  run(sim, 120);
  assert.ok(sim.s.cash > 1e6 - 20, "the worker has tipped loads into the bin");
  assert.ok(sim.plot(0).dug > 0);
  assert.equal(sim.offers(0).find((o) => o.id === "lift").locked, "needWorkers");
  assert.ok(sim.buy(0, "worker"));
  assert.ok(sim.buy(0, "lift"));
  run(sim, 300);
  assert.ok(["dig", "toLift", "toSpot"].includes(w.s), `with a lift a worker stays in the pit (${w.s})`);
  // Excavators fill the heap faster than a slow lift empties it: the heap never passes its limit.
  sim.plot(0).dug = P.loadsPerMeter * 20; sim.plot(0).depth = 20;
  assert.ok(sim.buy(0, "excavator") && sim.buy(0, "excavator"));
  let most = 0;
  for (let t = 0; t < 600; t += 0.1) { sim.tick(0.1); most = Math.max(most, sim.plot(0).heap.n); }
  assert.ok(most <= sim.heapCap(sim.plot(0)) + CONFIG.excavator.loads, `the heap stays near its limit (${most})`);
});

test("what's for sale, and what's locked", () => {
  const sim = new Sim();
  const ids = (k) => sim.offers(k).map((o) => o.id);
  assert.deepEqual(ids(0), ["worker", "tools", "lift", "excavator", "dynamite", "pTool", "pBag", "pBoots", "plot"]);
  const o = Object.fromEntries(sim.offers(0).map((x) => [x.id, x]));
  assert.equal(o.worker.price, CONFIG.worker.price);
  assert.equal(o.worker.can, false, "no money yet");
  assert.equal(o.excavator.locked, "needLift");
  assert.equal(o.dynamite.locked, "needLift");
  assert.equal(o.plot.price, CONFIG.plots[1].price);
  assert.equal(sim.buy(0, "worker"), false);
  sim.s.cash = 1e9;
  for (let i = 0; i < CONFIG.worker.max; i++) assert.ok(sim.buy(0, "worker"));
  assert.equal(sim.offers(0).find((x) => x.id === "worker").price, null, "a full crew");
  assert.ok(sim.buy(0, "lift"));
  assert.equal(sim.offers(0).find((x) => x.id === "excavator").locked, "needDepth");
  assert.ok(sim.buy(0, "plot"));
  assert.ok(sim.plot(1).owned);
  const w1 = sim.offers(1).find((x) => x.id === "worker");
  assert.equal(w1.price, nice(CONFIG.worker.price * CONFIG.plots[1].value), "a plot's prices scale with its ground");
  assert.ok(sim.buy(1, "worker"));
  run(sim, 200);
  assert.ok(sim.plot(1).earned > 0, "the new plot works too");
  assert.equal(sim.loadValue(1, 0), CONFIG.layers[0].value * CONFIG.plots[1].value);
});

test("the same result whatever the time step (so time away is fair)", () => {
  const make = () => {
    const sim = new Sim();
    sim.s.cash = 1e6;
    for (const id of ["worker", "worker", "worker", "lift", "tools"]) sim.buy(0, id);
    return sim;
  };
  const a = make(), b = make();
  run(a, 1800, 1 / 60);
  b.advance(1800);
  const ea = a.s.earned, eb = b.s.earned;
  assert.ok(ea > 0);
  assert.ok(Math.abs(ea - eb) / ea < 0.03, `1/60 s steps earn ${ea.toFixed(0)}, 1 s steps ${eb.toFixed(0)}`);
});

test("time away is capped, and a save picks up where it left off", () => {
  const sim = new Sim();
  sim.s.cash = 1e6;
  for (const id of ["worker", "worker", "lift"]) sim.buy(0, id);
  const r = sim.advance(48 * 3600);
  assert.equal(r.seconds, CONFIG.away.cap);
  assert.ok(r.cash > 0 && r.depth[0] > 0);
  const copy = Sim.load(JSON.parse(JSON.stringify(sim.toJSON())));
  run(sim, 300); run(copy, 300);
  assert.equal(copy.s.earned, sim.s.earned, "a loaded save runs exactly like the original");
  assert.equal(Sim.load({ v: 999 }).s.cash, 0, "an unknown save starts over");
  assert.equal(Sim.load(null).s.plots[0].owned, true);
  assert.deepEqual(Object.keys(newState().player).sort(), Object.keys(Sim.load({ v: 1, player: {} }).s.player).sort());
});

test("pace: the autoplayer's first two hours", () => {
  const sim = new Sim(), bot = new Bot(sim);
  run(sim, 2 * 3600, 0.1, bot);
  const at = (id, k) => { const t = bot.first(id, k); return t === null ? Infinity : t / 60; };
  // Something new about every few minutes early on (docs/IDLE-IDEAS.md): these bands hold the pace.
  const bands = [["worker", 0, 0, 2], ["lift", 0, 8, 25], ["excavator", 0, 20, 50], ["plot", 0, 60, 115]];
  for (const [id, k, lo, hi] of bands) {
    const m = at(id, k);
    assert.ok(m >= lo && m <= hi, `first ${id} at ${m.toFixed(1)} min, want ${lo}–${hi}`);
  }
  assert.ok(sim.plot(0).depth > 60 && sim.plot(0).depth < 400, `depth after 2 h: ${sim.plot(0).depth.toFixed(0)} m`);
});
