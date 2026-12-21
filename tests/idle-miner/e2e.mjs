#!/usr/bin/env node
// Idle Miner end to end, in a headless phone-sized Chromium, with real taps and drags: the menu, the Blender
// models loading, tapping the ground and digging there, the wheelbarrow and the sluice box paying, hiring a worker
// in the shop for the site you picked, the three steps at the bottom, a site stuck at the wash plant and moving the
// plant out of the way, dragging to look around, the zoom button, the game kept after a reload, time away, a plant
// moved down onto the floor of an old pit, moving the office, a mining shovel and a bucket wheel at work, and a
// site removed from its panel (its pit stays, and a new site starts on its floor), the list of sites (fly to one,
// step with ‹ ›, remove the mothballed ones, then all), a deep pit (the camera goes down to its floor, the label
// stands on it, the outlines of all sites on and off), a removed site going while you're away, and time away on a
// big deep mine (worked out behind a bar, the game closed halfway).
// Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/idle-miner/e2e.mjs [--src]
import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "../../scripts/serve.mjs";

const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../..");
const DIR = process.argv.includes("--src") ? ROOT : join(ROOT, "dist");
const OUT = join(ROOT, "test-results");
if (!existsSync(join(DIR, "games/idle-miner/index.html"))) { console.error(`No Idle Miner in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/idle-miner/index.html`;
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const ctx = await browser.newContext({ ...devices["Pixel 7"] });
const page = await ctx.newPage();
page.setDefaultTimeout(15000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const ev = (fn, arg) => page.evaluate(fn, arg);
/** Tap the ground at world (x, z) (y: the height to aim at). */
async function tapWorld(x, z, y = 0) {
  const at = await ev(([x, z, y]) => IdleMiner.screen(x, z, y), [x, z, y]);
  ok(at, `(${x}, ${z}) isn't on the screen`);
  await page.mouse.click(at[0], at[1]);
  await page.waitForTimeout(250);
}
/** Look at (x, z) and wait for the camera to get there. */
async function look(x, z) {
  await ev(([x, z]) => IdleMiner.view.lookAt(x, z), [x, z]);
  await page.waitForTimeout(1500);
}
/** Run the site faster than real time (the game is frozen so it doesn't save). */
const fastForward = (seconds) => ev((s) => { const sim = IdleMiner.sim; for (let t = 0; t < s; t += 0.25) { sim.tick(0.25); sim.events.length = 0; } }, seconds);

await page.goto(base);
const S = await ev(async () => (await import("./src/config.js")).CONFIG.site);

await check("the menu, and the Blender models load", async () => {
  await page.waitForFunction(() => IdleMiner.view.models && IdleMiner.view.models.miner && IdleMiner.view.models.excavator && IdleMiner.view.models.hauler_front);
  ok(await page.isVisible("#menu"), "no menu");
  await page.click(".lob-go");
  ok(await ev(() => IdleMiner.state) === "play", "Play doesn't start the game");
  ok(await page.isVisible(".lbl.arrow"), "no arrow where to dig");
  ok(/Tap the ground/.test(await page.textContent("#hint")), "no hint to tap the ground");
});

await check("tap the ground and dig there: the worker walks over and a hole appears", async () => {
  await tapWorld(S.start[0], S.start[1]);
  ok(await page.isVisible("#panel"), "no panel for open ground");
  await page.click('[data-a="dig"]');
  ok(await ev(() => IdleMiner.sim.s.sites.length) === 1, "no dig site");
  ok(await ev(() => IdleMiner.sim.crew(0).workers) === 1, "the free worker isn't sent there");
  ok(await ev(() => IdleMiner.sel && IdleMiner.sel.kind === "site"), "the new site isn't picked");
  await page.waitForFunction(() => IdleMiner.sim.crew(0).digW === 1, null, { timeout: 25000 });
  await page.waitForFunction(() => IdleMiner.sim.ground.height(IdleMiner.sim.shapes[0].x, IdleMiner.sim.shapes[0].z) < -0.2, null, { timeout: 25000 });
  await page.screenshot({ path: join(OUT, "idle-miner-dig.png") });
});

await check("the wheelbarrow takes the dirt to the sluice box, and the plant pays", async () => {
  await page.waitForFunction(() => IdleMiner.sim.s.earned > 0, null, { timeout: 40000 });
});

await check("hire a worker in the panel: it goes to the site you picked; the three steps show", async () => {
  await ev(() => { IdleMiner.sim.s.cash += 100; });
  await page.waitForTimeout(400);
  await page.click('[data-a="worker$"]');
  ok(await ev(() => IdleMiner.sim.s.workers.length) === 2, "no worker hired");
  ok(await ev(() => IdleMiner.sim.crew(0).workers) === 2, "not sent to the picked site");
  await page.click('[data-a="close"]');
  ok(!(await page.isVisible("#panel")), "the panel doesn't close");
  ok(await page.isVisible("#steps"), "no dig / haul / wash bar");
  await page.click("#st-wash");
  ok(await page.isVisible("#sec-wash"), "tapping a step doesn't open the shop there");
  await page.click('.buy[data-id="worker"]');
  ok(await ev(() => IdleMiner.sim.s.workers.length) === 3, "the shop doesn't hire");
  await page.click("#shopClose");
  await page.waitForTimeout(300);
});

await check("a site stuck at the wash plant says so; move the plant and it digs on", async () => {
  await ev(() => IdleMiner.freeze());
  await ev(() => { const sim = IdleMiner.sim; for (let t = 0; t < 7200 && !sim.blocker(0); t += 0.25) { sim.tick(0.25); sim.events.length = 0; } });
  await page.waitForTimeout(600);
  ok(await ev(() => { const b = IdleMiner.sim.blocker(0); return b && b.by === "washer"; }), "the site never reached the plant");
  ok(/move/.test(await page.textContent("#hint")), "the hint doesn't say to move the plant");
  ok(await page.isVisible(".lbl.site.blocked"), "the site's label doesn't show it's stuck");
  const w = await ev(() => { const w = IdleMiner.sim.s.washers[0]; return [w.x, w.z]; });
  await look(w[0], w[1]);
  await tapWorld(w[0], w[1]);
  ok(await ev(() => IdleMiner.sel && IdleMiner.sel.kind === "washer"), "tapping the plant doesn't pick it");
  await page.click('[data-a="move"]');
  ok(await ev(() => !!IdleMiner.mover), "no moving");
  // A spot in the hole doesn't do; open ground does.
  const sh = await ev(() => { const h = IdleMiner.sim.shapes[0]; return [h.x, h.z, IdleMiner.sim.ground.height(h.x, h.z)]; });
  await look((sh[0] + w[0]) / 2, (sh[1] + w[1]) / 2);
  await tapWorld(sh[0], sh[1], sh[2]);
  ok(await page.isDisabled('[data-a="place"]'), "a plant can be put in the hole");
  const spot = await ev(() => IdleMiner.sim.washerSpot(0));
  await look(spot[0], spot[1]);
  await tapWorld(spot[0], spot[1]);
  await page.screenshot({ path: join(OUT, "idle-miner-move.png") });
  await page.click('[data-a="place"]');
  ok(await ev(() => !IdleMiner.mover), "still moving");
  ok(await ev(() => IdleMiner.sim.blocker(0) === null), "the site is still stuck");
  const t0 = await ev(() => IdleMiner.sim.s.sites[0].t);
  await fastForward(30);
  ok(await ev((t0) => IdleMiner.sim.s.sites[0].t > t0, t0), "the site doesn't dig on");
});

await check("drag to look around; the zoom button steps out to all the land and back", async () => {
  const before = await ev(() => IdleMiner.view.camTarget.x);
  await page.mouse.move(300, 450);
  await page.mouse.down();
  for (let i = 1; i <= 10; i++) { await page.mouse.move(300 - i * 15, 450); await page.waitForTimeout(16); }
  await page.mouse.up();
  ok(await ev((b) => IdleMiner.view.camTarget.x > b + 2, before), "dragging doesn't move the view");
  ok(await ev(() => !IdleMiner.sel || IdleMiner.sel.kind === "washer"), "a drag picked something");
  await page.click("#zoomBtn");
  await page.waitForTimeout(1200);
  const mid = await ev(() => IdleMiner.view.zoomK);
  ok(mid > 0.1 && mid < 0.9, "the first step isn't the area round you: " + mid);
  await ev(() => { const h = IdleMiner.sim.shapes[0]; IdleMiner.view.lookAt(h.x + 6, h.z - 4); IdleMiner.choose(null); });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: join(OUT, "idle-miner-site.png") });
  await page.click("#zoomBtn");
  await page.waitForTimeout(1500);
  ok(await ev(() => IdleMiner.view.zoomK) > 0.98, "didn't zoom out to all the land");
  ok(await page.evaluate(() => document.getElementById("zoomBtn").classList.contains("far")), "the button doesn't offer to zoom in");
  // All the land in view: every corner of the fence is on the screen.
  ok(await ev(() => { const b = IdleMiner.sim.fence; return [[b.x0, b.z0], [b.x1, b.z0], [b.x0, b.z1], [b.x1, b.z1]].every(([x, z]) => { const p = IdleMiner.screen(x, z); return p && p[0] >= 0 && p[0] <= innerWidth && p[1] >= 0 && p[1] <= innerHeight; }); }), "not all the land is in view");
  ok(await ev(() => IdleMiner.view.terrain.stats.levels.slice(1).some((n) => n > 0)), "far out the ground isn't drawn with less detail");
  await page.screenshot({ path: join(OUT, "idle-miner-all.png") });
  await page.click("#zoomBtn");
  await page.waitForTimeout(1500);
  ok(await ev(() => IdleMiner.view.zoomK) < 0.02, "the button doesn't zoom back in");
  ok(await ev(() => IdleMiner.view.terrain.stats.levels.slice(1).every((n) => n === 0)), "close up the ground isn't drawn in full detail");
});

await check("pinch and the wheel zoom toward the fingers", async () => {
  // The wheel: the ground under the pointer stays under it.
  const at = [120, 300];
  const before = await ev(([x, y]) => IdleMiner.view.groundAt(x, y), at);
  // (The phone browser here takes no mouse wheel, so the event is sent as a page would get it.)
  await ev(([x, y]) => dispatchEvent(new WheelEvent("wheel", { deltaY: 250, clientX: x, clientY: y })), at);
  await page.waitForTimeout(1500);
  ok(await ev(() => IdleMiner.view.zoomK) > 0.2, "the wheel doesn't zoom out");
  const after = await ev(([x, y]) => IdleMiner.view.groundAt(x, y), at);
  ok(before && after && Math.hypot(after[0] - before[0], after[1] - before[1]) < 1.5, `the ground under the pointer moved: ${before} → ${after}`);
  // A pinch through touch events: fingers apart zooms in.
  const cdp = await ctx.newCDPSession(page);
  const touch = (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) });
  const z0 = await ev(() => IdleMiner.view.zoom);
  await touch("touchStart", [[180, 400], [220, 400]]);
  for (let k = 1; k <= 8; k++) { await touch("touchMove", [[180 - k * 10, 400], [220 + k * 10, 400]]); await page.waitForTimeout(16); }
  await touch("touchEnd", []);
  ok(await ev((z0) => IdleMiner.view.zoom < z0 - 0.1, z0), "spreading two fingers doesn't zoom in");
  await ev(() => { IdleMiner.view.zoomAt(0, null); });
  await page.waitForTimeout(1200);
});

await check("a site's target depth and mothballing: the label goes, tapping the pit opens it again", async () => {
  const h = await ev(() => { const h = IdleMiner.sim.shapes[0]; return [h.x, h.z, IdleMiner.sim.ground.height(h.x, h.z)]; });
  await look(h[0], h[1]);
  await tapWorld(h[0], h[1], h[2]);
  ok(await ev(() => IdleMiner.sel && IdleMiner.sel.kind === "site" && IdleMiner.sel.i === 0), "tapping the pit doesn't pick the site");
  await page.click('[data-a="goal-"]');
  ok(await ev(() => IdleMiner.sim.s.sites[0].goal) !== null, "no target set");
  await page.click('[data-a="mothball"]');
  ok(await ev(() => IdleMiner.sim.s.sites[0].off), "not mothballed");
  ok(await ev(() => IdleMiner.sim.crew(0).workers) === 0, "the crew didn't go home");
  await page.waitForTimeout(400);
  ok(!(await page.isVisible(".lbl.site")), "a mothballed site still has a label");
  await tapWorld(h[0], h[1], h[2]);
  ok(await ev(() => IdleMiner.sel && IdleMiner.sel.kind === "site"), "tapping a mothballed pit doesn't open it");
  await page.click('[data-a="worker+"]');
  ok(await ev(() => !IdleMiner.sim.s.sites[0].off && IdleMiner.sim.crew(0).workers === 1), "a worker doesn't open it again");
  await page.click('[data-a="close"]');
});

await check("the mine is kept after a reload, and time away pays", async () => {
  // Saving was frozen for the fast-forward: let it save once more, then pretend the game was closed two hours ago.
  const before = await ev(() => { const s = JSON.parse(JSON.stringify(IdleMiner.sim.toJSON())); localStorage.setItem("idle-miner.v4", JSON.stringify({ site: s, at: Date.now() - 2 * 3600 * 1000, sound: true, haptics: true, tips: { cash: true, hire: true }, zoom: 0 })); return s.earned; });
  await page.reload();
  await page.waitForFunction(() => window.IdleMiner);
  await page.waitForSelector("#awayOk");
  ok(await ev(() => IdleMiner.sim.s.workers.length) === 3, "the workers are gone");
  ok(await ev(() => IdleMiner.sim.s.sites.length) === 1, "the site is gone");
  ok(await page.isVisible("#away"), "no 'while you were away'");
  ok(await ev(() => IdleMiner.sim.s.earned) > before, "time away earned nothing");
  await page.click("#awayOk");
  ok(!(await page.isVisible("#away")), "the box doesn't close");
});

await check("a plant goes down onto the flat floor of an old pit, and stands there", async () => {
  if (await ev(() => IdleMiner.state) !== "play") await page.click(".lob-go");
  await ev(() => IdleMiner.freeze());
  // An old pit, 50 m deep with a wide floor, mothballed.
  const pit = await ev(() => {
    const sim = IdleMiner.sim, i = sim.newSite(40, -20);
    sim.s.sites[i].rf = 16; sim.digTo(i, 50); sim.mothball(i);
    return [40, -20, sim.ground.height(40, -20)];
  });
  await ev(() => IdleMiner.choose({ kind: "washer", i: 0 }));
  await page.click('[data-a="move"]');
  await look(pit[0], pit[1]);
  // On its wall: no.
  await tapWorld(pit[0], pit[1] - 19, await ev(() => IdleMiner.sim.ground.height(40, -39)));
  ok(await page.isDisabled('[data-a="place"]'), "a plant can be put on a pit's wall");
  ok(/level ground/.test(await page.textContent("#panel")), "it doesn't say the ground has to be level: " + await page.textContent("#panel"));
  await page.screenshot({ path: join(OUT, "idle-miner-pit-wall.png") });
  // On the floor: yes.
  await tapWorld(pit[0] + 4, pit[1], pit[2]);
  ok(!(await page.isDisabled('[data-a="place"]')), "a plant can't be put on an old pit's floor: " + await page.textContent("#panel"));
  await page.screenshot({ path: join(OUT, "idle-miner-pit-move.png") });
  await page.click('[data-a="place"]');
  ok(await ev(() => !IdleMiner.mover && IdleMiner.sim.floor(0) > 49), "it isn't on the floor");
  await page.waitForFunction(() => IdleMiner.sim.s.washers[0].move === 0, null, { timeout: 15000 });
  await page.waitForTimeout(300);
  ok(await ev(() => { const w = IdleMiner.sim.s.washers[0]; return Math.abs(IdleMiner.view.plants[0].g.position.y - IdleMiner.sim.ground.height(w.x, w.z)) < 0.01; }), "it isn't drawn on the floor");
  await page.screenshot({ path: join(OUT, "idle-miner-pit-plant.png") });
});

await check("tap the office and move it: the whole compound goes", async () => {
  const o = await ev(() => IdleMiner.sim.s.office);
  await look(o[0], o[1]);
  await tapWorld(o[0], o[1]);
  ok(await ev(() => IdleMiner.sel && IdleMiner.sel.kind === "office"), "tapping the office doesn't pick it");
  await page.click('[data-a="move"]');
  ok(await ev(() => IdleMiner.mover && IdleMiner.mover.kind === "office"), "no moving the office");
  const to = [-30, 30];
  await look(to[0], to[1]);
  await tapWorld(to[0], to[1]);
  ok(!(await page.isDisabled('[data-a="place"]')), "the office can't go on open grass: " + await page.textContent("#panel"));
  await page.screenshot({ path: join(OUT, "idle-miner-office-move.png") });
  await page.click('[data-a="place"]');
  ok(await ev(() => { const o = IdleMiner.sim.s.office; return !IdleMiner.mover && Math.hypot(o[0] + 30, o[1] - 30) < 1; }), "the office didn't move");
  await page.waitForTimeout(1500);
  ok(await ev(() => { const c = IdleMiner.view.extras.children[0].position, o = IdleMiner.sim.s.office; return Math.abs(c.x - o[0]) < 0.01 && Math.abs(c.z - o[1]) < 0.01; }), "the office isn't drawn at its new spot");
  await page.screenshot({ path: join(OUT, "idle-miner-office.png") });
});

await check("the big machines: a mining shovel and a bucket wheel, bought from a site's panel, drive there and dig", async () => {
  if (await ev(() => IdleMiner.state) !== "play") await page.click(".lob-go");
  await ev(() => IdleMiner.freeze());
  ok(await ev(() => ["backhoe", "shovel", "eshovel", "bucketwheel"].every((n) => IdleMiner.view.models[n])), "the big machines' models aren't loaded");
  const i = await ev(() => {
    const sim = IdleMiner.sim;
    sim.s.cash = 1e12;
    const i = sim.newSite(-50, -35);
    sim.digTo(i, 4);
    for (const id of ["fleet", "fleet", "fleet", "excavator", "excTier", "excTier", "excTier"]) sim.buy(id);
    sim.digTo(i, 45);
    for (let k = 0; k < 4; k++) sim.buy("pumps");
    IdleMiner.choose({ kind: "site", i });
    return i;
  });
  await look(-50, -35);
  ok(/Mining shovels/.test(await page.textContent("#panel")) && /Bucket wheel/.test(await page.textContent("#panel")), "no rows for the big machines: " + await page.textContent("#panel"));
  await page.click('[data-a="big$"]');
  await page.click('[data-a="wheel$"]');
  ok(await ev(() => IdleMiner.sim.s.big.length === 1 && IdleMiner.sim.s.wheels.length === 1), "the panel's buttons don't buy them");
  await fastForward(240);
  ok(await ev((i) => { const c = IdleMiner.sim.crew(i); return c.digB.length === 1 && c.digWh === 1; }, i), "they didn't get to work");
  await page.waitForTimeout(1200);
  ok(/bucket wheel widens/.test(await page.textContent("#panel")), "the panel doesn't say the wheel widens: " + await page.textContent("#panel"));
  ok(await ev(() => IdleMiner.view.big.length === 1 && IdleMiner.view.wheels.length === 1 && IdleMiner.view.wheels[0].root.position.y < -5), "they aren't drawn in the pit");
  await page.screenshot({ path: join(OUT, "idle-miner-big.png") });
  await ev(() => IdleMiner.choose(null));
});

await check("remove a site from its panel: the pit stays, and a new site on its floor starts down there", async () => {
  const p = await ev(() => {
    const sim = IdleMiner.sim, i = sim.newSite(-60, 25);
    sim.s.sites[i].rf = 12; sim.digTo(i, 30); sim.mothball(i);
    return { i, n: sim.s.sites.length, h: sim.ground.height(-60, 25) };
  });
  await look(-60, 25);
  await tapWorld(-60, 25, p.h);
  ok(await ev((i) => IdleMiner.sel && IdleMiner.sel.kind === "site" && IdleMiner.sel.i === i, p.i), "tapping the pit doesn't pick the site");
  await page.click('[data-a="remove"]');
  ok(/The pit stays/.test(await page.textContent("#panel")), "removing doesn't ask first: " + await page.textContent("#panel"));
  await page.screenshot({ path: join(OUT, "idle-miner-remove-ask.png") });
  await page.click('[data-a="removeYes"]');
  ok(await ev((n) => IdleMiner.sim.s.sites.length === n - 1 && IdleMiner.sim.s.pits.length >= 1, p.n), "the site isn't removed, or its pit isn't kept");
  ok(await ev((h) => Math.abs(IdleMiner.sim.ground.height(-60, 25) - h) < 1e-6, p.h), "the pit changed");
  ok(await ev(() => !IdleMiner.sel), "the panel of a removed site stays open");
  await page.waitForTimeout(400);
  await tapWorld(-60, 25, p.h);
  ok(await ev(() => IdleMiner.sel && IdleMiner.sel.kind === "ground"), "its floor isn't open ground");
  ok(/floor of an old pit/.test(await page.textContent("#panel")), "the panel doesn't say it's a pit's floor: " + await page.textContent("#panel"));
  await page.click('[data-a="dig"]');
  ok(await ev(() => { const sim = IdleMiner.sim, k = sim.s.sites.length - 1, h = sim.shapes[k]; return Math.abs(h.x + 60) < 1 && Math.abs(h.d - 30) < 0.3 && h.rf < 12; }), "the new site doesn't start on the old floor with a floor of its own");
  await page.waitForTimeout(600);
  await page.screenshot({ path: join(OUT, "idle-miner-remove-new.png") });
  await ev(() => IdleMiner.choose(null));
});

await check("the list of sites: every site in it, tap one to fly there, step with ‹ ›, and remove the mothballed ones", async () => {
  // Two far-off sites: one mothballed, one stuck waiting for a crew.
  const p = await ev(() => {
    const sim = IdleMiner.sim, a = sim.newSite(70, -40), b = sim.newSite(-75, -45);
    sim.digTo(a, 6); sim.mothball(a);
    return { a: sim.s.sites[a].n, b: sim.s.sites[b].n, n: sim.s.sites.filter((x) => !x.drop).length };
  });
  await ev(() => IdleMiner.view.zoomAt(1, null));
  await page.waitForTimeout(600);
  ok(await page.isVisible("#sitesBtn"), "no Sites button");
  ok((await page.textContent("#sitesN")).trim() === String(p.n), "the button doesn't count the sites: " + await page.textContent("#sitesN"));
  await page.click("#sitesBtn");
  await page.waitForTimeout(400);
  ok(await ev(() => document.querySelectorAll("#sitesList .srow").length) === p.n, "not every site is in the list");
  const text = await page.textContent("#sitesList");
  ok(/Mothballed/.test(text) && /Need you/.test(text) && /no crew/.test(text), "the list isn't grouped: " + text);
  await page.screenshot({ path: join(OUT, "idle-miner-sites.png") });
  // Tap the mothballed one: the sheet closes, the camera flies there and zooms in, and its panel opens.
  const i = await ev((n) => IdleMiner.sim.s.sites.findIndex((x) => x.n === n), p.a);
  await page.click(`.srow[data-i="${i}"]`);
  await page.waitForTimeout(1800);
  ok(await ev((i) => IdleMiner.sel && IdleMiner.sel.kind === "site" && IdleMiner.sel.i === i, i), "tapping a row doesn't pick that site");
  ok(await ev(() => document.getElementById("sites").hidden), "the list stays open");
  ok(await ev(() => IdleMiner.view.zoom < 0.6), "it doesn't zoom in");
  ok(await ev((i) => { const h = IdleMiner.sim.shapes[i], at = IdleMiner.screen(h.x, h.z); return at && at[0] > 0 && at[0] < innerWidth && at[1] > 0 && at[1] < document.getElementById("panel").getBoundingClientRect().top; }, i), "the site isn't on screen above the panel");
  await page.screenshot({ path: join(OUT, "idle-miner-sites-go.png") });
  // › steps to the next site by number.
  await page.click('#panel [data-a="next"]');
  await page.waitForTimeout(300);
  ok(await ev((i) => { const sim = IdleMiner.sim, list = sim.s.sites.map((x, k) => [x.n, k]).filter(([, k]) => !sim.s.sites[k].drop).sort((a, b) => a[0] - b[0]).map(([, k]) => k); return IdleMiner.sel.i === list[(list.indexOf(i) + 1) % list.length]; }, i), "› doesn't go to the next site");
  await page.click('#panel [data-a="prev"]');
  await page.waitForTimeout(300);
  ok(await ev((i) => IdleMiner.sel.i === i, i), "‹ doesn't go back");
  await ev(() => IdleMiner.choose(null));
  // Remove the mothballed ones from the list's foot: it asks first.
  await page.click("#sitesBtn");
  await page.waitForTimeout(400);
  const off = await ev(() => IdleMiner.sim.s.sites.filter((x) => x.off && !x.drop).length);
  await page.click('#sitesFoot [data-s="off"]');
  ok(/pits stay/.test(await page.textContent("#sitesFoot")), "it doesn't ask first: " + await page.textContent("#sitesFoot"));
  await page.click('#sitesFoot [data-s="yes"]');
  await page.waitForTimeout(300);
  ok(await ev(() => !IdleMiner.sim.s.sites.some((x) => x.off && !x.drop)), "mothballed sites are left");
  ok(await ev((n) => IdleMiner.sim.s.sites.some((x) => x.n === n && !x.drop), p.b), "a site that wasn't mothballed went too");
  ok(/removed/.test(await page.textContent("#toast")), "no toast: " + await page.textContent("#toast"));
  ok(await ev((k) => document.querySelectorAll("#sitesList .srow").length === k, p.n - off), "the list isn't updated");
  await page.click("#sitesClose");
  await page.waitForTimeout(300);
  await ev(() => IdleMiner.view.zoomAt(0, null));
});

await check("buy land in the shop: the fence moves out, the ground grows, and the pits keep their shape", async () => {
  const before = await ev(() => {
    const sim = IdleMiner.sim, k = sim.deepest(), h = sim.shapes[k];
    sim.s.cash = 1e12;
    return { x1: sim.fence.x1, tiles: IdleMiner.view.terrain.stats.tiles, k, x: h.x, z: h.z };
  });
  await page.click("#shopBtn");
  await page.waitForTimeout(500);
  ok(/\d+ × \d+ m more land \(1 of \d+ on this side\)/.test(await page.textContent("#shopList")), "the shop doesn't say how much land: " + await page.textContent("#shopList"));
  await page.click('.buy[data-id="land_e"]');
  ok(await ev((x1) => IdleMiner.sim.fence.x1 > x1, before.x1), "buying land doesn't move the fence");
  await page.click("#shopClose");
  await page.waitForTimeout(1500);
  ok(await ev((t) => IdleMiner.view.terrain.stats.tiles >= t, before.tiles), "the ground lost tiles");
  ok(await ev((b) => Math.abs(IdleMiner.view.terrain.heightAt(b.x, b.z) - IdleMiner.sim.ground.height(b.x, b.z)) < 0.05, before), "the pit's shape is lost when the ground grows");
  // The new strip is on screen when zoomed out to all the land.
  await ev(() => IdleMiner.view.zoomAt(1, null));
  await page.waitForTimeout(1500);
  ok(await ev(() => { const b = IdleMiner.sim.fence, p = IdleMiner.screen(b.x1, (b.z0 + b.z1) / 2); return p && p[0] <= innerWidth; }), "the new land isn't in view: " + JSON.stringify(await ev(() => { const b = IdleMiner.sim.fence, v = IdleMiner.view; return { b, p: IdleMiner.screen(b.x1, (b.z0 + b.z1) / 2), w: innerWidth, z: v.zoom, d: v.dist, t: v.camTarget }; })));
  await page.screenshot({ path: join(OUT, "idle-miner-land.png") });
  await ev(() => IdleMiner.view.zoomAt(0, null));
});

await check("a deep pit: close up the camera goes down to its floor, the label stands on the floor, and the outlines switch on and off", async () => {
  // A site 300 m deep (60 m down on screen) on grass away from the rest.
  const p = await ev(() => {
    const sim = IdleMiner.sim, f = sim.fence;
    for (let x = f.x1 - 30; x > f.x0 + 30; x -= 15) for (let z = f.z0 + 30; z < f.z1 - 30; z += 15) {
      if (sim.siteProblem(x, z) || sim.ground.depth(x, z) > 0) continue;
      const i = sim.newSite(x, z);
      sim.digTo(i, 300);
      const sh = sim.shapes[i];
      return { i, x: sh.x, z: sh.z, floor: IdleMiner.view.y(sim, sh.x, sh.z) };
    }
    return null;
  });
  ok(p, "no room for a site");
  ok(p.floor < -40, "the pit isn't deep on screen: " + p.floor);
  await ev((p) => { IdleMiner.choose(null); IdleMiner.view.zoomAt(0, null); IdleMiner.view.lookAt(p.x, p.z); }, p);
  await page.waitForTimeout(2500);
  const cam = await ev(() => ({ y: IdleMiner.view.camTarget.y, far: IdleMiner.view.camera.far, cy: IdleMiner.view.camera.position.y }));
  ok(cam.y < p.floor + 15, "close up the camera stays above the pit: " + JSON.stringify(cam));
  ok(cam.cy - p.floor < cam.far * 0.5, "the floor is near the fog: " + JSON.stringify(cam));
  // The label stands on the floor's middle, not over the pit at the grass.
  const lbl = await ev((p) => {
    const at = IdleMiner.screen(p.x, p.z, p.floor + 1.4);
    const els = [...document.querySelectorAll("#labels .lbl.site")].filter((e) => e.style.display !== "none");
    const best = els.map((e) => { const r = e.getBoundingClientRect(); return Math.hypot(r.left + r.width / 2 - at[0], r.bottom - at[1]); }).sort((a, b) => a - b)[0];
    return best;
  }, p);
  ok(lbl != null && lbl < 12, "the site's label isn't on its floor: " + lbl);
  await page.screenshot({ path: join(OUT, "idle-miner-deep.png") });
  // The outlines: off at first, on with the button (and kept in the save), off again.
  ok(await page.isVisible("#outlineBtn"), "no outlines button");
  ok(await ev(() => !IdleMiner.view.outlineG || !IdleMiner.view.outlineG.visible), "outlines show before they're switched on");
  await ev(() => IdleMiner.view.zoomAt(1, null));
  await page.click("#outlineBtn");
  await page.waitForTimeout(800);
  const on = await ev(() => { const G = IdleMiner.view.outlineG; return { vis: G && G.visible, n: G ? G.children.filter((m) => m.visible).length : 0, sites: IdleMiner.sim.s.sites.filter((x) => !x.drop).length, pressed: document.getElementById("outlineBtn").getAttribute("aria-pressed"), saved: JSON.parse(localStorage.getItem("idle-miner.v4")).outlines }; });
  ok(on.vis && on.n === on.sites && on.n > 0, "not every site has an outline: " + JSON.stringify(on));
  ok(on.pressed === "true", "the button doesn't show it's on");
  await page.screenshot({ path: join(OUT, "idle-miner-outlines.png") });
  await page.click("#outlineBtn");
  await page.waitForTimeout(300);
  ok(await ev(() => !IdleMiner.view.outlineG.visible), "the outlines don't switch off");
  await ev(() => IdleMiner.view.zoomAt(0, null));
});

await check("remove all sites from the list: every crew goes home, the pits stay, and the button goes", async () => {
  const before = await ev(() => ({ pits: IdleMiner.sim.s.pits.length, h: IdleMiner.sim.ground.height(-60, 25) }));
  await page.click("#sitesBtn");
  await page.waitForTimeout(400);
  await page.click('#sitesFoot [data-s="all"]');
  ok(/Every crew goes back/.test(await page.textContent("#sitesFoot")), "it doesn't ask first");
  await page.click('#sitesFoot [data-s="yes"]');
  await page.waitForTimeout(300);
  ok(await ev(() => IdleMiner.sim.s.sites.every((x) => x.drop && x.off)), "a site is left");
  ok(await ev(() => IdleMiner.sim.s.workers.every((u) => u.site < 0)), "a worker is still on a site");
  ok(await ev((b) => IdleMiner.sim.s.pits.length > b.pits && Math.abs(IdleMiner.sim.ground.height(-60, 25) - b.h) < 1e-6, before), "the pits aren't kept");
  // Those with dirt on their heaps go once it's hauled (here one truck and a small plant would take hours: empty
  // the heaps as if it had); then the button goes, with no toast for each.
  await ev(() => IdleMiner.sim.s.sites.forEach((x) => { x.heap.t = 0; }));
  await fastForward(3);
  await page.waitForTimeout(600);
  ok(await ev(() => IdleMiner.sim.s.sites.length === 0), "sites waiting for the haulers never went: " + JSON.stringify(await ev(() => { const s = IdleMiner.sim.s; return { sites: s.sites.map((x) => [x.n, x.heap.t, x.off, x.drop]), haulers: s.haulers.map((h) => [h.s, h.site, h.load.t]), feed: s.washers.map((w) => [w.feed.t, w.move]) }; })));
  ok(await ev(() => document.getElementById("sites").hidden), "the empty list stays open");
  ok(await page.isHidden("#sitesBtn"), "the Sites button stays with no sites");
});

await check("a removed site that goes while you're away (its heap hauled) doesn't stop the game loading", async () => {
  await ev(() => {
    IdleMiner.freeze();
    const sim = IdleMiner.sim, i = sim.newSite(-30, 10);
    while (sim.assign("worker", i));
    for (let t = 0; t < 60; t += 0.25) { sim.tick(0.25); sim.events.length = 0; }
    sim.remove(i);
    // Saved an hour ago (the game is frozen, so it doesn't save over this).
    const s = JSON.parse(localStorage.getItem("idle-miner.v4"));
    s.site = sim.toJSON(); s.at = Date.now() - 3600e3;
    localStorage.setItem("idle-miner.v4", JSON.stringify(s));
  });
  ok(await ev(() => IdleMiner.sim.s.sites.length === 1 && IdleMiner.sim.s.sites[0].heap.t > 0), "the removed site isn't waiting for the haulers");
  await page.reload();
  await page.waitForTimeout(1500);
  ok(await ev(() => !!window.IdleMiner && IdleMiner.sim.s.sites.length === 0), "the game didn't load, or the site didn't go while away");
});

await check("time away on a big mine is worked out behind a bar, and closing the game halfway loses nothing", async () => {
  await ev(() => {
    // Five deep sites with room to go on for hours, everything bought; saved ten hours ago.
    IdleMiner.freeze();
    const sim = IdleMiner.sim, s = sim.s;
    s.cash = 1e30;
    for (let k = 0; k < 6; k++) for (const d of "news") sim.buy("land_" + d);
    Object.assign(s, { fleet: 6, tools: 3, excTier: 5, blast: 4, pumps: 7, road: 4 });
    Object.assign(s.plant, { rate: 8, rec: 6 });
    Object.assign(s.washers[0], { x: -150, z: -80 });
    for (const [x, z] of [[-160, -140], [-40, -150], [80, -150], [180, -60], [-150, 60]]) sim.digTo(sim.newSite(x, z), 500);
    for (const [id, n] of [["excavator", 20], ["eshovel", 10], ["wheel", 3], ["worker", 60], ["hauler", 90]]) for (let k = 0; k < n; k++) sim.buy(id);
    s.cash = 0;
    localStorage.setItem("idle-miner.v4", JSON.stringify({ site: s, at: Date.now() - 10 * 3600e3, sound: false, haptics: false, tips: {}, zoom: 0 }));
  });
  // About as slow as a phone, so there's time to look.
  const cdp = await ctx.newCDPSession(page);
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 6 });
  await page.reload();
  await page.waitForSelector("#awayBar");
  ok(await ev(() => document.getElementById("awayBar").hidden || document.getElementById("awayOk").hidden), "you can collect before it's worked out");
  await page.waitForFunction(() => document.getElementById("awayBar").value > 0.1);
  await page.screenshot({ path: join(OUT, "idle-miner-away-busy.png") });
  // Closed now: what's saved is the mine as far as it got, and the time it still has to work out.
  const time = await ev(() => IdleMiner.sim.s.time);
  await page.reload();
  await page.waitForSelector("#awayBar");
  const left = await ev(() => { const s = JSON.parse(localStorage.getItem("idle-miner.v4")); return { time: s.site.time, hours: (Date.now() - s.at) / 3600e3 }; });
  ok(left.time >= time && left.hours > 0 && left.hours < 9.1, `saved at ${left.time} s with ${left.hours.toFixed(2)} h to go`);
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 1 });
  await page.waitForSelector("#awayOk", { timeout: 60000 });
  ok(!(await page.isVisible("#awayBar")), "the bar is still there");
  const now = await ev(() => IdleMiner.sim.s.time);
  ok(now >= left.time + left.hours * 3600 - 60, `${((now - left.time) / 3600).toFixed(2)} h worked out of the ${left.hours.toFixed(2)} h left`);
  await page.click("#awayOk");
  ok(!(await page.isVisible("#away")), "the box doesn't close");
  await page.waitForFunction(() => IdleMiner.view.painted);
});

if (problems.length) { failures++; console.log("✗ no errors on the page\n    " + problems.join("\n    ")); }
await browser.close();
server.close();
if (failures) { console.log(`\n${failures} check(s) failed`); process.exit(1); }
console.log("\nIdle Miner e2e: all good");
