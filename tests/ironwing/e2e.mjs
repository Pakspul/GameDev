#!/usr/bin/env node
// Ironwing end to end, in a headless phone-sized Chromium in portrait, through real touches where it matters:
// the lobby, Fly, dragging the ship (relative: it moves as far as the finger), lifting the finger to pause and
// touching to fly on, the special button, the pause drawer, a whole level flown by the autopilot to its boss and
// the result, the hangar (buy, sell, the energy budget), launching the next level, and saving across a reload.
// Serves dist/ (run `npm run build -- --experimental` first; `npm test` does it), or the source with --src.
//
//   node tests/ironwing/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/ironwing/index.html"))) { console.error(`No Ironwing in ${DIR}. Run: npm run build -- --experimental`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/ironwing/index.html`;
const browser = await chromium.launch();
const ctx = await browser.newContext({ ...devices["Pixel 7"] });
const page = await ctx.newPage();
page.setDefaultTimeout(10000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const iw = (fn, arg) => page.evaluate(fn, arg);
const cdp = await ctx.newCDPSession(page);
const touch = (type, x, y) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y, id: 1 }] });

await page.goto(base);
await page.waitForTimeout(400);

await check("the lobby shows the difficulty, the next level with Fly, and the sector map with level 1 open", async () => {
  ok((await page.locator(".lob-tab").count()) === 3, "three difficulties");
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Fly");
  ok((await page.locator(".lob-lvl").count()) === 6, "six levels on the map");
  ok((await page.locator(".lob-lvl.locked").count()) === 5, "only level 1 open");
  ok(await page.locator(".lob-wallet").isVisible(), "the credits chip");
});

await check("Fly starts level 1: the HUD and the special button show", async () => {
  await page.locator(".lob-play .lob-go").click();
  ok((await iw(() => Ironwing.state)) === "play", "flying");
  ok((await iw(() => Ironwing.level)) === "dustline", "level 1");
  ok(await page.locator("#hud").isVisible(), "HUD");
  ok(await page.locator("#special").isVisible(), "special button");
  await page.waitForFunction(() => Ironwing.world.status === "play");
});

await check("dragging moves the ship by the finger's distance, wherever the finger is", async () => {
  const s0 = await iw(() => ({ x: Ironwing.world.ship.x, y: Ironwing.world.ship.y }));
  const f = await iw(() => Ironwing.field);
  // Start far from the ship (top left of the field) and move 60 px right, 40 px up.
  const x0 = f.x + 60, y0 = f.y + 200;
  await touch("touchStart", x0, y0);
  for (let i = 1; i <= 6; i++) { await touch("touchMove", x0 + i * 10, y0 - i * 6.67); await page.waitForTimeout(16); }
  await page.waitForTimeout(150);
  const s1 = await iw(() => ({ x: Ironwing.world.ship.x, y: Ironwing.world.ship.y }));
  const dx = (s1.x - s0.x) * f.s, dy = (s1.y - s0.y) * f.s;
  ok(Math.abs(dx - 60) < 6 && Math.abs(dy + 40) < 6, `ship moved ${dx.toFixed(0)}, ${dy.toFixed(0)} px for a 60, -40 drag`);
});

await check("lifting the finger pauses; touching again flies on", async () => {
  await touch("touchEnd");
  await page.waitForTimeout(80);
  ok((await iw(() => Ironwing.state)) === "hold", "paused on lift");
  ok(await page.locator("#hold").isVisible(), "touch to fly on");
  const t = await iw(() => Ironwing.world.t);
  await page.waitForTimeout(300);
  ok((await iw(() => Ironwing.world.t)) === t, "nothing moves while paused");
  const f = await iw(() => Ironwing.field);
  await touch("touchStart", f.x + 100, f.y + 300);
  await page.waitForTimeout(100);
  ok((await iw(() => Ironwing.state)) === "play", "flying again");
});

await check("the special button fires the special when it's charged", async () => {
  await iw(() => { Ironwing.world.ship.charge = 1; });
  await page.waitForTimeout(100);
  ok(await page.locator("#special.ready").isVisible(), "ready");
  await page.locator("#special").dispatchEvent("pointerdown");
  await page.waitForTimeout(100);
  ok((await iw(() => Ironwing.world.ship.charge)) < 0.1, "used");
  await touch("touchEnd");
  await page.waitForTimeout(50);
});

await check("the menu drawer pauses the level and Resume goes on", async () => {
  if ((await iw(() => Ironwing.state)) === "hold") { const f = await iw(() => Ironwing.field); await touch("touchStart", f.x + 100, f.y + 300); await touch("touchEnd"); }
  await iw(() => { Ironwing.save.liftPause = false; });
  await page.locator("#hud .gnav-btn").last().click();
  ok((await iw(() => Ironwing.state)) === "pause", "paused");
  await page.locator(".gnav-drawer button", { hasText: /Resume/ }).first().click();
  await page.waitForTimeout(100);
  ok((await iw(() => Ironwing.state)) === "play", "flying again");
});

await check("the autopilot flies level 1 to the boss and wins; the credits are banked", async () => {
  const before = await iw(() => Ironwing.save.credits);
  await iw(() => Ironwing.autopilot(true, 8));
  await page.waitForFunction(() => Ironwing.world && Ironwing.world.boss && Ironwing.world.boss.t > 2, null, { timeout: 90000 });
  await page.screenshot({ path: join(OUT, "ironwing-boss.png") });
  await page.waitForFunction(() => Ironwing.state === "over", null, { timeout: 90000 });
  await iw(() => Ironwing.autopilot(false, 1));
  ok(await page.locator("#result").isVisible(), "the result");
  const res = await iw(() => ({ won: Ironwing.world.status === "won", done: Ironwing.save.done.dustline, credits: Ironwing.save.credits }));
  ok(res.won, "won");
  ok(res.done && res.done.stars >= 1, "level 1 is done with a star or more");
  ok(res.credits > before + 300, `credits ${before} → ${res.credits}`);
  await page.screenshot({ path: join(OUT, "ironwing-result.png") });
});

await check("the hangar: buy a gun, see the energy budget change, sell it back for every credit", async () => {
  await page.locator("#resultMain").click();
  ok((await iw(() => Ironwing.state)) === "hangar", "in the hangar");
  const credits = await iw(() => Ironwing.save.credits);
  const use0 = await page.locator(".hg-budget p b").textContent();
  await page.locator(".hg-part", { hasText: /Fan cannon/ }).locator("button").click();
  ok((await iw(() => Ironwing.save.ship.front.id)) === "fan", "fan fitted");
  ok((await iw(() => Ironwing.save.credits)) === credits - 350, "paid 350");
  ok((await page.locator(".hg-budget p b").textContent()) !== use0, "the energy budget changed");
  await page.locator(".hg-acts .sell").click();
  ok((await iw(() => Ironwing.save.ship.front.id)) === "needle", "back to the needle gun");
  ok((await iw(() => Ironwing.save.credits)) === credits, "every credit back");
  await page.locator(".hg-part", { hasText: /Fan cannon/ }).locator("button").click();
  await page.screenshot({ path: join(OUT, "ironwing-hangar.png") });
});

await check("Launch flies the next level with the new ship", async () => {
  await page.locator(".hg-foot .launch").click();
  ok((await iw(() => Ironwing.state)) === "play", "flying");
  ok((await iw(() => Ironwing.level)) === "saltflats", "level 2");
  ok((await iw(() => Ironwing.world.stats.front.id)) === "fan", "with the fan cannon");
});

await check("progress, credits and the ship survive a reload", async () => {
  const s = await iw(() => JSON.stringify({ c: Ironwing.save.credits, f: Ironwing.save.ship.front, d: Object.keys(Ironwing.save.done) }));
  await page.reload();
  await page.waitForTimeout(400);
  const t = await iw(() => JSON.stringify({ c: Ironwing.save.credits, f: Ironwing.save.ship.front, d: Object.keys(Ironwing.save.done) }));
  ok(s === t, `${s} vs ${t}`);
  ok((await page.locator(".lob-lvl.locked").count()) === 4, "level 2 is open on the map");
});

await check("no errors", async () => { ok(problems.length === 0, problems.join("\n    ")); });

await browser.close();
server.close();
if (failures) { console.log(`\n${failures} check(s) failed`); process.exit(1); }
console.log("\nIronwing e2e: all checks passed");
