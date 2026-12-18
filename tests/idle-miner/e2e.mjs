#!/usr/bin/env node
// Idle Miner end to end, in a headless phone-sized Chromium, through a real thumb on the stick: the menu, the
// Blender models loading, walking to the stakes, digging a full bag, carrying it to the sluice box at the wash
// plant and getting paid once it's washed, hiring a miner in the shop, the three steps shown at the bottom, the
// zoom button, the game kept after a reload, and time away paid out.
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
const player = () => ev(() => { const p = IdleMiner.sim.s.player; return { x: p.x, z: p.z, bag: p.bag.n }; });

/** Hold a thumb on the screen and steer the player to world (x, z). */
async function walkTo(x, z, max = 25000) {
  const cx = 200, cy = 560;
  await page.mouse.move(cx, cy);
  await page.mouse.down();
  const t0 = Date.now();
  try {
    for (;;) {
      const p = await player();
      const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
      if (d < 0.3) return;
      if (Date.now() - t0 > max) throw new Error(`didn't reach ${x.toFixed(1)}, ${z.toFixed(1)} (at ${p.x.toFixed(1)}, ${p.z.toFixed(1)})`);
      const k = Math.min(1, d / 0.8) * 44;      // slow down close to the spot
      await page.mouse.move(cx + dx / d * Math.max(12, k), cy + dz / d * Math.max(12, k));
      await page.waitForTimeout(30);
    }
  } finally { await page.mouse.up(); }
}
const S = await (async () => { await page.goto(base); return ev(async () => (await import("./src/config.js")).CONFIG.site); })();

await check("the menu, and the Blender models load", async () => {
  await page.waitForFunction(() => IdleMiner.view.models && IdleMiner.view.models.miner && IdleMiner.view.models.excavator && IdleMiner.view.models.hauler_front);
  ok(await page.isVisible("#menu"), "no menu");
  await page.click(".lob-go");
  ok(await ev(() => IdleMiner.state) === "play", "Play doesn't start the game");
  ok(await page.isVisible(".lbl.arrow"), "no arrow over the stakes");
});

await check("walk to the stakes and stand still to dig a full bag", async () => {
  await walkTo(0.4, 0.6);
  await page.waitForFunction(() => IdleMiner.sim.s.player.bag.n >= IdleMiner.sim.playerBag(), null, { timeout: 15000 });
  ok(await page.isVisible(".lbl.bag.full"), "no FULL over your head");
  await page.screenshot({ path: join(OUT, "idle-miner-dig.png") });
});

await check("carry it to the sluice box: the plant washes it and pays", async () => {
  await walkTo(S.tipByHand[0], S.tipByHand[1]);
  await page.waitForFunction(() => IdleMiner.sim.s.player.bag.n === 0, null, { timeout: 4000 });
  await page.waitForFunction(() => IdleMiner.sim.s.cash > 0, null, { timeout: 15000 });
});

await check("hire a miner in the shop; the three steps show up", async () => {
  await ev(() => { IdleMiner.sim.s.cash += 100; });
  await page.click("#shopBtn");
  await page.click('.buy[data-id="worker"]');
  ok(await ev(() => IdleMiner.sim.s.workers.length) === 1, "no miner hired");
  await page.click("#shopClose");
  await page.waitForTimeout(1200);
  ok(await page.isVisible("#steps"), "no dig / haul / wash bar");
  await page.click("#st-wash");
  ok(await page.isVisible("#sec-wash"), "tapping a step doesn't open the shop there");
  await page.click("#shopClose");
  await page.waitForTimeout(400);
  await page.screenshot({ path: join(OUT, "idle-miner-play.png") });
});

await check("the zoom button shows the whole site", async () => {
  await page.click("#zoomBtn");
  await page.waitForTimeout(1500);
  ok(await ev(() => IdleMiner.view.zoomK) > 0.8, "didn't zoom out");
  await page.screenshot({ path: join(OUT, "idle-miner-site.png") });
  await page.click("#zoomBtn");
});

await check("the mine is kept after a reload, and time away pays", async () => {
  const before = await ev(() => { IdleMiner.writeSave(); return IdleMiner.sim.s.earned; });
  // Pretend the game was closed two hours ago.
  await ev(() => { IdleMiner.freeze(); const s = JSON.parse(localStorage.getItem("idle-miner.v2")); s.at -= 2 * 3600 * 1000; localStorage.setItem("idle-miner.v2", JSON.stringify(s)); });
  await page.reload();
  await page.waitForFunction(() => window.IdleMiner);
  ok(await ev(() => IdleMiner.sim.s.workers.length) === 1, "the miner is gone");
  ok(await page.isVisible("#away"), "no 'while you were away'");
  ok(await ev(() => IdleMiner.sim.s.earned) > before, "time away earned nothing");
  await page.click("#awayOk");
  ok(!(await page.isVisible("#away")), "the box doesn't close");
});

if (problems.length) { failures++; console.log("✗ no errors on the page\n    " + problems.join("\n    ")); }
await browser.close();
server.close();
if (failures) { console.log(`\n${failures} check(s) failed`); process.exit(1); }
console.log("\nIdle Miner e2e: all good");
