#!/usr/bin/env node
// Freightown end to end, in a headless phone-sized Chromium, with real taps and drags: the menu, the Blender models
// loading, laying a street, zoning homes and raw materials, a plan you can't pay for, undo, two fingers on the map
// with a tool in hand, a truck taking cargo to the depot, a building's panel and what a factory makes, clearing, the
// cargo sheet, the layers, speed and pause, a city from the autoplayer with trains, and the city kept after a reload.
// Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/freightown/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/freightown/index.html"))) { console.error(`No Freightown in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const url = `http://127.0.0.1:${server.address().port}/games/freightown/index.html`;
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const ctx = await browser.newContext({ ...devices["Pixel 7"], deviceScaleFactor: 1 });
const page = await ctx.newPage(); page.setDefaultTimeout(8000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });

let failures = 0;
async function check(name, fn) { try { await fn(); console.log("✓ " + name); } catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); await page.screenshot({ path: join(OUT, `freightown-${failures}.png`) }).catch(() => {}); } }
const ok = (v, msg) => { if (!v) throw new Error(msg); }, ev = (fn, arg) => page.evaluate(fn, arg);
const at = async (x, y, h = 0) => { const s = await ev(([x, y, h]) => Freightown.screen(x, y, h), [x, y, h]); ok(s && s[0] > 0 && s[1] > 0, `(${x}, ${y}) isn't on the screen`); return s; };
/** Drag from the middle of one tile to another. */
async function drag(a, b, drop = true) { const p = await at(...a), q = await at(...b); await page.mouse.move(...p); await page.mouse.down(); for (let k = 1; k <= 14; k++) await page.mouse.move(p[0] + (q[0] - p[0]) * k / 14, p[1] + (q[1] - p[1]) * k / 14); if (drop) await page.mouse.up(); }
const pick = async (group, tool) => { if (await page.isVisible("#handDone")) await page.click("#handDone"); await page.click(`#bar [data-g=${group}]`); if (tool) await page.click(`#tray [data-t=${tool}]`); };
const look = (x, y, dist) => ev(([x, y, d]) => { const v = Freightown.view; v.goal = null; v.target.set((x - 23.5) * 4, 0, (y - 23.5) * 4); v.dist = d; v.place(); }, [x, y, dist]);
const forward = (s) => ev((s) => { const c = Freightown.city; for (let t = 0; t < s; t += 0.1) { c.step(0.1); c.events.length = 0; } }, s);
const lots = (z) => ev((z) => [...Freightown.city.lots.values()].filter((l) => l.zone === z).map((l) => ({ x: l.x, y: l.y, s: l.s, k: l.k })), z);

await page.goto(url);
const [gx, gy] = await ev(() => Freightown.city.gate);
await check("the menu, and the models load", async () => { await page.waitForFunction(() => Freightown.ready); ok(await page.isVisible("#menu h1"), "no menu"); await page.click(".lob-go"); ok(await ev(() => Freightown.state === "play"), "not playing"); });
await check("a street follows the finger, costs what it says, and gets its goal", async () => {
  await look(gx + 6, gy, 110); const before = await ev(() => Freightown.city.s.cash);
  await pick("road", "street"); await drag([gx + 3, gy], [gx + 9, gy], false); ok(/\$120/.test(await page.textContent("#handCost")), "cost: " + await page.textContent("#handCost")); await page.mouse.up();
  ok(await ev(([x, y]) => !!Freightown.city.road[y * 48 + x], [gx + 9, gy]), "no road"); const now = await ev(() => Freightown.city.s.cash); ok(Math.abs(before - 120 + 500 - now) < 30 || Math.abs(before - 120 - now) < 30, `cash ${before} → ${now}`);
});
await check("undo takes the last piece away again", async () => { await drag([gx + 6, gy], [gx + 6, gy + 3]); ok(await ev(([x, y]) => !!Freightown.city.road[y * 48 + x], [gx + 6, gy + 3]), "no side street"); await page.click("#undo"); ok(!await ev(([x, y]) => !!Freightown.city.road[y * 48 + x], [gx + 6, gy + 3]), "still there"); });
await check("two fingers move and zoom the map with a tool in hand, and build nothing", async () => {
  const roads = () => ev(() => Freightown.city.road.reduce((a, b) => a + (b ? 1 : 0), 0)), n = await roads(), d = await ev(() => Freightown.view.dist), cdp = await ctx.newCDPSession(page);
  const t = (type, a, b) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: a ? [{ x: a[0], y: a[1], id: 1 }, ...(b ? [{ x: b[0], y: b[1], id: 2 }] : [])] : [] });
  await t("touchStart", [150, 400]); await t("touchStart", [150, 400], [250, 500]); for (let k = 1; k <= 6; k++) await t("touchMove", [150 - k * 8, 400 - k * 8], [250 + k * 8, 500 + k * 8]); await t("touchEnd");
  ok(await ev(() => Freightown.view.dist) < d * 0.8, "didn't zoom"); ok(await roads() === n, "a road was built"); ok(await ev(() => Freightown.tool) === "street", "the tool is gone");
});
await check("homes along the street, and people move in", async () => { await look(gx + 6, gy, 110); await pick("zone", "home"); await drag([gx + 4, gy + 1], [gx + 7, gy + 1]); ok((await lots("home")).length === 4, "homes: " + (await lots("home")).length); await page.click("#handDone"); await forward(60); ok(await ev(() => Freightown.city.pop) > 3, "nobody came"); });
await check("a tool that's locked says when it opens; without money nothing is built", async () => {
  await page.click("#bar [data-g=rail]"); ok(/230/.test(await page.textContent("#tray [data-t=rail]")), "no number"); await page.click("#tray [data-t=rail]", { force: true }); ok(!await ev(() => Freightown.tool), "picked a locked tool");
  await ev(() => { Freightown.keep = Freightown.city.s.cash; Freightown.city.s.cash = 50; }); await pick("zone", "ind"); const p = await at(gx + 8, gy + 3); await page.mouse.click(...p); ok(!(await lots("ind")).length, "built without money"); ok(await page.isVisible("#toast.bad"), "no message"); await ev(() => { Freightown.city.s.cash = Freightown.keep + 20000; });
});
await check("raw materials: a truck takes them to the depot, and it pays", async () => {
  const f = await ev(([gx, gy]) => { const c = Freightown.city; let best = null, d = 1e9; for (let y = 3; y < 44; y++) for (let x = 3; x < 44; x++) { const g = c.groundUnder(x, y); if (!g || g.tiles < 4 || !c.free(x, y) || !c.free(x + 1, y + 1) || !c.free(x + 1, y) || !c.free(x, y + 1)) continue; const e = Math.hypot(x - gx - 6, y - gy); if (e < d) { d = e; best = [x, y]; } } return best; }, [gx, gy]);
  // Bring the street there with the same call the finger makes, and zone it with a tap.
  await ev(([fx, fy, gx, gy]) => { const c = Freightown.city, x = Math.max(gx + 9, fx - 1); c.build(c.plan("street", [gx + 9, gy], [x, gy])); c.build(c.plan("street", [x, gy], [x, fy], 1)); if (x > fx + 2 || x < fx - 1) c.build(c.plan("street", [x, fy], [fx + (x > fx ? 2 : -1), fy])); }, [...f, gx, gy]);
  await look(f[0], f[1], 70); await pick("zone", "raw"); await page.mouse.click(...await at(f[0] + 1, f[1] + 1)); const r = await lots("raw"); ok(r.length === 1, "not zoned");
  await page.click("#handDone"); await forward(150); ok(await ev(() => (Freightown.city.s.counts.export || 0) > 0), "nothing was exported: " + JSON.stringify(await ev(() => Freightown.city.s.counts)));
});
await check("tapping a building shows its panel; a factory can make something else", async () => {
  await look(gx + 6, gy, 90); await pick("zone", "ind"); await page.mouse.click(...await at(gx + 6, gy - 1)); const [f] = await lots("ind"); ok(f, "no factory"); await page.click("#handDone"); await forward(15);
  await page.mouse.click(...await at(f.x + 0.5, f.y + 0.5, 2)); ok(await page.isVisible("#panel h2"), "no panel"); await page.click('#panel [data-r="food"]'); ok(/Food/.test(await page.textContent("#panel h2")), await page.textContent("#panel h2"));
  const before = await ev(() => Freightown.city.s.cash); await page.click('#panel [data-a="clear"]'); ok(!(await lots("ind")).length && await ev(() => Freightown.city.s.cash) > before + 1100, "not cleared, or no money back"); ok(!await page.isVisible("#panel"), "the panel stayed");
});
await check("clearing with a drag", async () => { await look(gx + 6, gy, 110); await pick("clear"); await drag([gx + 4, gy + 1], [gx + 7, gy + 1]); ok(!(await lots("home")).length, "homes left: " + (await lots("home")).length); await page.click("#handDone"); });
await check("a grown city: the cargo sheet, export off, the layers, trains", async () => {
  await ev(async () => { const { Bot } = await import("./src/bot.js"); Freightown.newCity(1); new Bot(Freightown.city).run(60 * 16); }); await page.waitForTimeout(800);
  ok(await ev(() => Freightown.city.trains.length) > 0, "no trains"); await page.click("#bar [data-g=cargo]"); ok(await page.locator("#cargo .flow").count() === 10, "goods: " + await page.locator("#cargo .flow").count());
  await page.click('#cargo [data-g="planks"]'); ok(await ev(() => Freightown.city.s.noExport.planks), "still exported"); await page.click("#cargoClose");
  for (const l of ["traffic", "happy", "ground", null]) { await page.click("#layers"); ok(await ev(() => Freightown.view.lay) === l, "layer " + l); await page.waitForTimeout(120); }
  await page.screenshot({ path: join(OUT, "freightown-city.png") });
});
await check("speed and pause", async () => { const t = () => ev(() => Freightown.city.s.time); await page.click("#speed"); await page.click("#speed"); const a = await t(); await page.waitForTimeout(400); ok(await t() === a, "time goes on in pause"); await page.click("#speed"); await page.waitForTimeout(400); ok(await t() > a, "it stays paused"); });
await check("the city is there after a reload", async () => { await page.click(".gnav-bar button"); const pop = await ev(() => Freightown.city.pop), n = await ev(() => Freightown.city.lots.size); await page.reload(); await page.waitForFunction(() => window.Freightown && Freightown.ready); ok(await ev(() => Freightown.city.lots.size) === n, "other lots"); ok(Math.abs(await ev(() => Freightown.city.pop) - pop) < 5, "other people"); await page.click(".lob-go"); await page.waitForTimeout(600); });
await check("no errors on the page", async () => ok(!problems.length, problems.join("\n    ")));
await browser.close(); server.close();
console.log(failures ? `\n${failures} failed` : "\nall good"); process.exit(failures ? 1 : 0);
