#!/usr/bin/env node
// Skyloop end to end, in a headless phone-sized Chromium, with real taps and drags: the lobby, dragging one
// plane onto another (merge), Buy, a full apron, scrapping by dragging onto Buy, opening a crate, Turbo, the
// hangar, a new airfield's card, keeping the game over a reload, the welcome-back card after time away,
// tapping a balloon, the flight orders, the Flight School (a new season, buying a perk), and back to the menu. Serves dist/ (run `npm run build -- --experimental` first; `npm test` does it), or the
// source with --src.
//
//   node tests/skyloop/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/skyloop/index.html"))) { console.error(`No Skyloop in ${DIR}. Run: npm run build -- --experimental`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/skyloop/index.html`;
const browser = await chromium.launch();
const ctx = await browser.newContext({ ...devices["Pixel 7"] });
const page = await ctx.newPage();
page.setDefaultTimeout(8000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const sl = (fn, arg) => page.evaluate(fn, arg);
/** Put a known apron in place (12 stands; no crate for a long while unless asked). */
const setSky = (s) => sl((s) => { const S = Skyloop.sky.constructor; Skyloop.sky = new S({ crateIn: 1e9, balloonIn: 1e9, ...s }); }, s);
const pads = () => sl(() => Skyloop.sky.pads.slice());
async function dragPad(a, to) {
  const [x0, y0] = await sl((i) => Skyloop.padPoint(i), a);
  const [x1, y1] = Array.isArray(to) ? to : await sl((i) => Skyloop.padPoint(i), to);
  await page.mouse.move(x0, y0); await page.mouse.down();
  for (let k = 1; k <= 8; k++) await page.mouse.move(x0 + ((x1 - x0) * k) / 8, y0 + ((y1 - y0) * k) / 8);
  await page.mouse.up();
}
const pad12 = (a) => a.concat(Array(12).fill(0)).slice(0, 12);

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForTimeout(500);

await check("the lobby shows the airfield and Take off, with planes already flying behind it", async () => {
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Take off");
  ok((await sl(() => Skyloop.sky.fly.size)) === 2, "two planes in the air");
  await page.locator(".lob-play .lob-go").click();
  ok((await sl(() => Skyloop.state)) === "play", "playing");
  ok(await page.locator("#buyBtn").isVisible(), "Buy");
});

await check("dragging a plane onto the same plane merges them", async () => {
  await setSky({ pads: pad12([1, 1]), coins: 0 });
  await dragPad(0, 1);
  const p = await pads();
  ok(p[0] === 0 && p[1] === 2, "stands " + p.join(","));
  ok((await sl(() => Skyloop.sky.best)) === 2, "best 2");
});

await check("dragging onto a free stand moves, onto another tier swaps", async () => {
  await setSky({ pads: pad12([3, 0, 5]) });
  await dragPad(0, 1);
  let p = await pads();
  ok(p[0] === 0 && p[1] === 3, "moved " + p.join(","));
  await dragPad(1, 2);
  p = await pads();
  ok(p[1] === 5 && p[2] === 3, "swapped " + p.join(","));
});

await check("Buy puts the shop's best plane on a free stand and takes its price", async () => {
  await setSky({ pads: pad12([6]), best: 6, coins: 1e6 });
  const price = await sl(() => Skyloop.sky.price(Skyloop.sky.buyTier()));
  await page.locator("#buyBtn").click();
  const p = await pads();
  ok(p[1] === 6 - 3, "bought tier " + p[1]);
  ok((await sl(() => Skyloop.sky.coins)) === 1e6 - price, "paid");
});

await check("a full apron says so instead of buying", async () => {
  await setSky({ pads: Array(12).fill(1).map((_, i) => (i % 6) + 1), coins: 1e9 });
  await page.locator("#buyBtn").click();
  await page.waitForTimeout(100);
  ok(await page.locator("#toast.on").isVisible(), "toast");
  ok((await pads()).every((t) => t > 0), "nothing bought");
});

await check("dragging a plane onto Buy scraps it for coins", async () => {
  await setSky({ pads: pad12([4, 2]), coins: 0 });
  const value = await sl(() => Skyloop.sky.sellValue(0));
  await dragPad(0, await sl(() => Skyloop.buyPoint()));
  ok((await pads())[0] === 0, "gone");
  ok((await sl(() => Skyloop.sky.coins)) === value, "paid " + value);
});

await check("a gift crate lands and a tap opens it", async () => {
  await setSky({ pads: pad12([8, 8]), crateIn: 0.3 });
  await page.waitForFunction(() => Skyloop.sky.pads.some((t) => t < 0));
  const at = (await pads()).findIndex((t) => t < 0);
  const [x, y] = await sl((i) => Skyloop.padPoint(i), at);
  await page.mouse.click(x, y);
  ok((await pads())[at] > 0, "opened");
});

await check("Turbo: charged by merges, then laps go faster for a while", async () => {
  await setSky({ pads: pad12([3, 3]), best: 9, charge: 9 });
  await dragPad(0, 1);
  ok((await sl(() => Skyloop.sky.turboReady)), "ready after the tenth merge");
  await page.locator("#turboBtn").click();
  ok((await sl(() => Skyloop.sky.turboLeft)) > 0, "on");
  ok((await page.locator("#turboBtn.on").count()) === 1, "shown");
});

await check("the hangar lists every plane and sells the ones the shop has", async () => {
  await setSky({ pads: pad12([7]), best: 7, coins: 1e6 });
  await page.locator("#shopBtn").click();
  ok(await page.locator("#shop").isVisible(), "open");
  ok((await page.locator("#shopList li").count()) === 30, "30 planes");
  ok((await page.locator("#shopList li button").count()) === 4, "tiers 1–4 for sale");
  await page.locator("#shopList li button").first().click();
  ok((await pads()).includes(1), "bought a tier 1");
  await page.locator("#shopClose").click();
  ok(await page.locator("#shop").isHidden(), "closed");
});

await check("making the goal plane moves to the next airfield, with a card", async () => {
  await setSky({ pads: pad12([5, 5]), best: 5 });
  await dragPad(0, 1);
  await page.waitForSelector("#card:not([hidden])");
  ok((await sl(() => Skyloop.sky.field)) === 1, "field 1");
  ok((await sl(() => Skyloop.sky.slots)) === 5, "five in the air");
  await page.screenshot({ path: join(OUT, "skyloop-airfield.png") });
  await page.locator("#cardMain").click();
  await page.waitForFunction(() => document.getElementById("card").hidden);
});

await check("the game is kept over a reload; time away pays half, with a card", async () => {
  await setSky({ pads: pad12([10, 9, 8]), best: 10, field: 2, coins: 500 });
  const rate = await sl(() => Skyloop.sky.income());
  // Leaving the page saves it (pagehide), with the time of leaving: so the new page moves that time an hour back
  // before the game reads it.
  await page.addInitScript(() => {
    if (sessionStorage.getItem("aged")) return;
    sessionStorage.setItem("aged", "1");
    const s = JSON.parse(localStorage.getItem("skyloop.v1"));
    s.t = Date.now() - 3600 * 1000;
    localStorage.setItem("skyloop.v1", JSON.stringify(s));
  });
  await page.reload();
  await page.waitForSelector("#card:not([hidden])");
  const s = await sl(() => ({ pads: Skyloop.sky.pads.slice(0, 3), coins: Skyloop.sky.coins }));
  ok(s.pads.join() === "10,9,8", "stands " + s.pads);
  const want = 500 + Math.floor(rate * 0.5 * 3600);
  ok(Math.abs(s.coins - want) <= rate * 2, `coins ${s.coins} ≈ ${want}`);
  await page.locator("#cardMain").click();
});

await check("a balloon drifts by and a tap pops it", async () => {
  await page.locator(".lob-play .lob-go").click();
  await setSky({ pads: pad12([8, 8]), best: 8, coins: 0, balloonIn: 0.2 });
  await page.waitForFunction(() => Skyloop.sky.balloon && Skyloop.sky.balloon.t > 1.5);
  await sl(() => { Skyloop.sky.balloon.kind = "coins"; });
  const [x, y] = await sl(() => Skyloop.balloonPoint());
  await page.mouse.click(x, y);
  ok((await sl(() => Skyloop.sky.balloon)) === null, "popped");
  ok((await sl(() => Skyloop.sky.coins)) > 0, "paid");
});

await check("flight orders show under the airfield, fill up, and pay when done", async () => {
  await setSky({ pads: pad12([8, 8, 4, 4]), best: 9, field: 1, coins: 0 });
  await sl(() => { Skyloop.sky.orders = [{ k: "merge", n: 0, need: 2, crate: false }, { k: "buy", n: 0, need: 10, crate: false }, { k: "crates", n: 0, need: 3, crate: false }]; Skyloop.updateHud(); });
  ok((await page.locator("#orders .order").count()) === 3, "three orders");
  await dragPad(2, 3);
  await page.waitForTimeout(250);
  ok((await page.locator("#orders .order").first().locator("b").textContent()) === "1/2", "counted");
  await dragPad(0, 1);
  ok((await sl(() => Skyloop.sky.ordersDone)) === 1, "done");
  ok((await sl(() => Skyloop.sky.orders[0].k)) !== "merge", "replaced");
  ok((await sl(() => Skyloop.sky.coins)) > 0, "paid");
});

await check("the Flight School: a full apron of Starliners becomes stars in a new season, stars buy perks", async () => {
  await setSky({ pads: Array(12).fill(30), best: 30, field: 6, coins: 1e20 });
  await page.waitForTimeout(250);
  ok((await page.locator("#fieldGoal").textContent()).includes("180"), "the field bar offers the stars");
  await page.locator("#field").click();
  ok(await page.locator("#schoolBox").isVisible(), "school tab open");
  await page.screenshot({ path: join(OUT, "skyloop-school.png") });
  await page.locator("#seasonGo").click();
  await page.waitForSelector("#card:not([hidden])");
  await page.locator("#cardMain").click();
  await page.waitForFunction(() => Skyloop.sky.season === 2);
  const s = await sl(() => ({ stars: Skyloop.sky.stars, pads: Skyloop.sky.pads.slice(0, 3), coins: Skyloop.sky.coins, w: Skyloop.sky.weather }));
  ok(s.stars === 180 && s.pads.join() === "1,1,0" && s.coins === 50 && s.w, JSON.stringify(s));
  await page.waitForSelector("#card:not([hidden])");
  await page.locator("#cardMain").click(); // the season card opens the school
  await page.waitForSelector("#schoolBox:not([hidden])");
  await page.locator("[data-perk=tailwind]").click();
  ok((await sl(() => Skyloop.sky.lv("tailwind"))) === 1, "bought Tailwind");
  ok((await sl(() => Skyloop.sky.stars)) < 180, "paid in stars");
  await page.locator("[data-tab=planes]").click();
  ok((await page.locator("#shopList li:not(.locked)").count()) === 30, "the hangar still knows every plane");
  await page.locator("#shopClose").click();
  await page.locator("#hud .gnav-btn").first().click();
});

await check("back goes to the menu, which shows the best plane", async () => {
  await page.locator(".lob-play .lob-go").click();
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(OUT, "skyloop-play.png") });
  await page.locator("#hud .gnav-btn").first().click();
  ok((await sl(() => Skyloop.state)) === "menu", "menu");
  ok(await page.locator(".lob-play").isVisible(), "lobby");
});

if (problems.length) { failures++; console.log("✗ no errors on the page\n    " + problems.join("\n    ")); }
await browser.close();
server.close();
if (failures) { console.log(`\n${failures} Skyloop check(s) failed`); process.exit(1); }
console.log("\nSkyloop: all checks passed");
