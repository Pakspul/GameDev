#!/usr/bin/env node
// Scrap Circuit end to end, in a headless phone-sized Chromium held in landscape: the lobby, the race list,
// a race with real touches (steer with the two zones, brake with both, a mine, the gun), the pause drawer,
// a race to the result, the garage (an upgrade bought), saving across a reload, the ranking, practice, and
// the "turn your phone" screen in portrait.
// Serves dist/ (run `npm run build -- --experimental` first; `npm test` does it), or the source with --src.
//
//   node tests/scrap-circuit/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/scrap-circuit/index.html"))) { console.error(`No Scrap Circuit in ${DIR}. Run: npm run build -- --experimental`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/scrap-circuit/index.html`;
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const ctx = await browser.newContext({ ...devices["Pixel 7 landscape"] });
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
const ev = (fn, arg) => page.evaluate(fn, arg);
const me = () => ev(() => { const p = ScrapCircuit.race.player; return { h: p.h, speed: Math.hypot(p.vx, p.vy), t: ScrapCircuit.race.t, ammo: p.stock.ammo, mines: p.stock.mines }; });
const cdp = await ctx.newCDPSession(page);
const touch = (type, points) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: points.map((p, k) => ({ x: p.x, y: p.y, id: p.id ?? k + 1 })) });
const { width: W, height: H } = page.viewportSize();
const unwrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

await page.goto(base);
await page.waitForTimeout(1500);

await check("the lobby offers to start the season, with practice tracks beside it", async () => {
  ok((await ev(() => ScrapCircuit.state)) === "menu", "on the lobby");
  ok(await page.locator(".lob-play .lob-go").isVisible(), "a Play button");
  ok((await page.locator("#practiceList .chip").count()) >= 6, "six practice tracks");
});

await check("Play shows three races: easy, medium and hard", async () => {
  await page.locator(".lob-play .lob-go").click();
  await page.waitForTimeout(300);
  ok((await ev(() => ScrapCircuit.state)) === "choose", "on the race list");
  ok((await page.locator(".offer").count()) === 3, "three offers");
  ok(await page.locator(".offer.tier-easy .go").isVisible(), "the easy race's button is in view");
  await page.screenshot({ path: join(OUT, "scrap-circuit-choose.png") });
});

await check("a race starts with the lights, then the car drives itself forward", async () => {
  await page.locator(".offer.tier-easy .go").click();
  await page.waitForTimeout(300);
  ok((await ev(() => ScrapCircuit.state)) === "race", "racing");
  ok(await page.locator("#lights").isVisible(), "the start lights");
  await page.waitForTimeout(3600);
  const a = await me();
  ok(a.t > 0.2 && a.speed > 4, `rolling (${a.speed.toFixed(1)} m/s)`);
});

await check("holding the right half steers right, the left half steers left", async () => {
  const hold = async (x) => {
    // A clean start each time: rolling down the middle of the road, well clear of the other cars.
    await ev(() => {
      const r = ScrapCircuit.race, p = r.player, q = r.track.at(Math.max(...r.cars.map((c) => c.dist)) + 40);
      Object.assign(p, { x: q.x, y: q.y, h: q.heading, vx: Math.cos(q.heading) * 16, vy: Math.sin(q.heading) * 16, w: 0, steer: 0 });
    });
    const a = await me();
    await touch("touchStart", [{ x, y: H * 0.45 }]);
    await page.waitForTimeout(450);
    await touch("touchEnd", []);
    const b = await me();
    return unwrap(b.h - a.h);
  };
  const right = await hold(W * 0.7);
  await page.waitForTimeout(500);
  const left = await hold(W * 0.2);
  ok(right > 0.15, `turned right (${right.toFixed(2)} rad)`);
  ok(left < -0.15, `turned left (${left.toFixed(2)} rad)`);
});

await check("holding both halves brakes", async () => {
  // The steering checks may have left the car against a wall: put it back in the middle of the road, rolling.
  await ev(() => {
    const r = ScrapCircuit.race, p = r.player, q = r.track.at(p.s + 6);
    Object.assign(p, { x: q.x, y: q.y, h: q.heading, vx: Math.cos(q.heading) * 18, vy: Math.sin(q.heading) * 18, w: 0 });
  });
  await page.waitForTimeout(150);
  const a = await me();
  await touch("touchStart", [{ x: W * 0.2, y: H * 0.45, id: 1 }, { x: W * 0.7, y: H * 0.45, id: 2 }]);
  await page.waitForTimeout(500);
  const b = await me();
  await touch("touchEnd", []);
  ok(b.speed < a.speed - 3, `slowed from ${a.speed.toFixed(1)} to ${b.speed.toFixed(1)} m/s`);
});

await check("the mine button drops a mine; the fire button fires", async () => {
  const a = await me();
  await page.locator("#btnMine").tap();
  await page.waitForTimeout(200);
  const b = await me();
  ok(b.mines === a.mines - 1, `mines ${a.mines} → ${b.mines}`);
  const box = await page.locator("#btnFire").boundingBox();
  await touch("touchStart", [{ x: box.x + box.width / 2, y: box.y + box.height / 2 }]);
  await page.waitForTimeout(500);
  await touch("touchEnd", []);
  const c = await me();
  ok(c.ammo < b.ammo - 1, `rounds ${b.ammo} → ${c.ammo}`);
  await page.screenshot({ path: join(OUT, "scrap-circuit-race.png") });
});

await check("the menu drawer pauses the race, Escape goes on", async () => {
  await page.locator(".gnav-menu").click();
  await page.waitForTimeout(300);
  ok((await ev(() => ScrapCircuit.state)) === "pause", "paused");
  const t = (await me()).t;
  await page.waitForTimeout(400);
  ok((await me()).t === t, "time stands still");
  await page.keyboard.press("Escape");
  await page.waitForTimeout(300);
  ok((await ev(() => ScrapCircuit.state)) === "race", "racing again");
});

let cashAfterRace = 0;
await check("the race runs to the result: places, money and points", async () => {
  const cash = await ev(() => ScrapCircuit.save.cash);
  await ev(() => { const r = ScrapCircuit.race; r.autopilot = true; while (!r.over) { r.step(); } r.events.length = 0; });
  await page.waitForFunction(() => ScrapCircuit.state === "results", null, { timeout: 8000 });
  ok((await page.locator(".res-table li").count()) === 4, "four places");
  ok(await page.locator(".earn .total").isVisible(), "the money");
  cashAfterRace = await ev(() => ScrapCircuit.save.cash);
  const me = await ev(() => ScrapCircuit.race.final.find((r) => r.player));
  ok(me.wrecked || cashAfterRace > cash || me.place === 4, `paid out (${cash} → ${cashAfterRace}, place ${me.place})`);
  ok((await ev(() => ScrapCircuit.save.season.day)) === 2, "on to race day 2");
  await page.screenshot({ path: join(OUT, "scrap-circuit-results.png") });
});

await check("the garage repairs and sells an upgrade, and the money is right", async () => {
  await page.locator("#resMain").click();
  await page.waitForTimeout(300);
  ok((await ev(() => ScrapCircuit.state)) === "garage", "in the garage");
  await ev(() => { ScrapCircuit.save.cash += 2000; ScrapCircuit.showGarage(); });
  const before = await ev(() => ({ cash: ScrapCircuit.save.cash, engine: ScrapCircuit.save.car.up.engine, hp: ScrapCircuit.save.car.hp }));
  if (before.hp < 1) { await page.locator(".fix .repair").click(); ok((await ev(() => ScrapCircuit.save.car.hp)) === 1, "repaired"); }
  const mid = await ev(() => ScrapCircuit.save.cash);
  await page.locator(".rows .row").first().locator(".buy").click();
  const after = await ev(() => ({ cash: ScrapCircuit.save.cash, engine: ScrapCircuit.save.car.up.engine }));
  ok(after.engine === before.engine + 1, "engine one level up");
  ok(after.cash < mid, `paid (${mid} → ${after.cash})`);
  await page.screenshot({ path: join(OUT, "scrap-circuit-garage.png") });
});

await check("everything is saved: after a reload the car, the cash and the race day are back", async () => {
  const want = await ev(() => ({ cash: ScrapCircuit.save.cash, engine: ScrapCircuit.save.car.up.engine, day: ScrapCircuit.save.season.day }));
  await page.reload();
  await page.waitForTimeout(1200);
  const got = await ev(() => ({ cash: ScrapCircuit.save.cash, engine: ScrapCircuit.save.car.up.engine, day: ScrapCircuit.save.season.day }));
  ok(JSON.stringify(got) === JSON.stringify(want), `${JSON.stringify(got)} vs ${JSON.stringify(want)}`);
  ok(/Next race/.test(await page.locator(".lob-play").textContent()), "the lobby says Next race");
});

await check("the ranking lists you and fifteen rivals", async () => {
  await ev(() => ScrapCircuit.showRanking("menu"));
  await page.waitForTimeout(200);
  ok((await page.locator("#rankList li").count()) === 16, "sixteen");
  ok((await page.locator("#rankList li.me").count()) === 1, "you, marked");
  await page.locator("#rkBack").click();
  ok((await ev(() => ScrapCircuit.state)) === "menu", "back to the lobby");
});

await check("practice races any track and costs nothing", async () => {
  const cash = await ev(() => ScrapCircuit.save.cash);
  await page.locator("#practiceList .chip").nth(3).click();
  await page.waitForTimeout(400);
  ok((await ev(() => ScrapCircuit.mode)) === "practice" && (await ev(() => ScrapCircuit.race.track.id)) === "neonmile", "practice on Neon Mile");
  await page.waitForTimeout(1500);
  await page.screenshot({ path: join(OUT, "scrap-circuit-night.png") });
  await page.locator(".gnav-menu").click();
  await page.waitForTimeout(200);
  await page.locator(".gnav-item", { hasText: "Leave the race" }).click();
  await page.waitForTimeout(300);
  ok((await ev(() => ScrapCircuit.state)) === "menu", "back to the lobby");
  ok((await ev(() => ScrapCircuit.save.cash)) === cash, "no money changed hands");
});

await check("in portrait a phone is asked to turn sideways while racing", async () => {
  await ev(() => ScrapCircuit.practice("rustyard"));
  await page.waitForTimeout(300);
  await ev(() => document.fullscreenElement && document.exitFullscreen());
  await page.waitForTimeout(300);
  await page.setViewportSize({ width: H, height: W });
  await page.waitForTimeout(400);
  ok(await page.locator("#turn").isVisible(), "the turn screen shows");
  await page.setViewportSize({ width: W, height: H });
  await page.waitForTimeout(300);
  ok(!(await page.locator("#turn").isVisible()), "and goes away in landscape");
});

for (const p of problems) { failures++; console.log("✗ " + p); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} Scrap Circuit check(s) failed.` : "\nScrap Circuit OK");
process.exit(failures ? 1 : 0);
