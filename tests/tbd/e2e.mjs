#!/usr/bin/env node
// TBD end to end, in a headless phone-sized Chromium: the start screen with its two styles, waking up, driving with
// the keys and with a drag (the floating stick), a scan that puts things on the map, the map, a vein, the style
// button, keeping everything over a reload, the Deep Dark, back to the start screen, and dev mode. Serves dist/ (run `npm run build`
// first; `npm test` does it), or the source with --src.
//
//   node tests/tbd/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/tbd/index.html"))) { console.error(`No TBD in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/tbd/index.html`;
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
const ev = (fn, arg) => page.evaluate(fn, arg);

await page.goto(base);
await page.waitForTimeout(1200);

await check("the start screen shows two styles, Frost chosen, and Wake up", async () => {
  ok(await page.locator("#menu").isVisible(), "no start screen");
  ok((await page.locator("#styles [role=radio]").count()) === 2, "not two styles");
  ok(!(await page.locator("#devBtn").isVisible()), "dev mode is on without asking");
  ok((await page.locator('#styles [data-style="frost"]').getAttribute("aria-checked")) === "true", "Frost is not chosen");
  ok(/Wake up/.test(await page.locator("#play").textContent()), "no Wake up button");
});

await check("choosing a style on the start screen switches it", async () => {
  await page.locator('#styles [data-style="dead"]').click();
  ok((await ev(() => TBD.save.style)) === "dead", "style not saved");
  ok((await page.locator('#styles [data-style="dead"]').getAttribute("aria-checked")) === "true", "Dead not shown as chosen");
  await page.waitForTimeout(600);
  await page.screenshot({ path: join(OUT, "tbd-menu-dead.png") });
});

await check("waking up shows the HUD with the zone and its level", async () => {
  await page.locator("#play").click();
  ok((await ev(() => TBD.state)) === "play", "not playing");
  await page.waitForTimeout(500);
  ok(await page.locator("#hud").isVisible(), "no HUD");
  ok(/Lv 1/.test(await page.locator("#zoneLvl").textContent()), "zone level is not 1 next to the pod");
  ok((await page.locator("#zoneName").textContent()).length > 2, "no zone name");
});

await check("the arrow keys walk the robot", async () => {
  const x0 = await ev(() => TBD.hero.x);
  await page.keyboard.down("ArrowRight"); await page.waitForTimeout(700); await page.keyboard.up("ArrowRight");
  const x1 = await ev(() => TBD.hero.x);
  ok(x1 - x0 > 40, `moved ${Math.round(x1 - x0)} wu`);
});

await check("dragging on the screen walks the robot (floating stick)", async () => {
  const y0 = await ev(() => TBD.hero.y);
  const c = await page.locator("#cv").boundingBox();
  const sx = c.x + c.width / 2, sy = c.y + c.height * 0.6;
  // Touch-style pointer drag: down, move up 60 px, hold, up.
  await page.mouse.move(sx, sy); await page.mouse.down(); await page.mouse.move(sx, sy - 60, { steps: 5 });
  await page.waitForTimeout(700);
  await page.mouse.up();
  const y1 = await ev(() => TBD.hero.y);
  ok(y0 - y1 > 40, `moved ${Math.round(y0 - y1)} wu up`);
});

await check("walking around a solid thing: the robot can't drive through the pod", async () => {
  await ev(() => TBD.teleport(-80, 0));
  await page.keyboard.down("ArrowRight"); await page.waitForTimeout(1200); await page.keyboard.up("ArrowRight");
  const d = await ev(() => Math.hypot(TBD.hero.x, TBD.hero.y));
  ok(d >= 32, `inside the pod (${d.toFixed(1)} wu from its centre)`);
});

await check("scanning puts new things on the map, then the button cools down", async () => {
  await ev(() => TBD.teleport(0, 120));
  const n0 = await ev(() => TBD.found.size);
  await page.locator("#scanBtn").click();
  await page.waitForTimeout(1900);
  const n1 = await ev(() => TBD.found.size);
  ok(n1 > n0, `found ${n0} → ${n1}`);
  ok(await page.locator("#scanBtn.cool").count(), "scan didn't cool down");
  ok(/on the map|Nothing new/.test(await page.locator("#toast").textContent()), "no scan result");
  await page.screenshot({ path: join(OUT, "tbd-scan.png") });
});

await check("a vein is a seam: standing next to its end, far from its centre, names it", async () => {
  const end = await ev(() => {
    const v = TBD.world.thingsNear(0, 0, 2000).find((t) => t.kind === "iron" && t.lines);
    const L = v.lines[0], [x, y] = L[2];
    TBD.teleport(x + 15, y + 15);
    return { far: Math.hypot(x - v.x, y - v.y) };
  });
  ok(end.far > 80, "the end is close to the centre: " + end.far);
  await page.waitForTimeout(500);
  ok(/vein/i.test(await page.locator("#infoName").textContent()), "not a vein: " + (await page.locator("#infoName").textContent()));
  await page.screenshot({ path: join(OUT, "tbd-vein.png") });
});

await check("the map shows what was found, and closes again", async () => {
  await page.locator("#mapBtn").click();
  ok(await page.locator("#map").isVisible(), "no map");
  ok(/things found/.test(await page.locator("#mapCount").textContent()), "no count");
  ok((await page.locator("#legend span").count()) > 0, "empty legend");
  await page.screenshot({ path: join(OUT, "tbd-map.png") });
  await page.locator("#mapClose").click();
  ok(!(await page.locator("#map").isVisible()), "map still open");
  ok((await ev(() => TBD.state)) === "play", "not back in play");
});

await check("standing next to a place shows its name and what it is", async () => {
  await ev(() => TBD.teleport(2350 - 40, -950 + 40));
  await page.waitForTimeout(500);
  ok(await page.locator("#info").isVisible(), "no info");
  ok(/vent/i.test(await page.locator("#infoName").textContent()), "not the vent: " + (await page.locator("#infoName").textContent()));
});

await check("the style button switches between both styles", async () => {
  const seen = new Set();
  await ev(() => TBD.teleport(700, 300));
  for (let i = 0; i < 2; i++) {
    await page.locator("#styleBtn").click();
    await page.waitForTimeout(400);
    const s = await ev(() => TBD.save.style);
    seen.add(s);
    await page.screenshot({ path: join(OUT, `tbd-${s}.png`) });
  }
  ok(seen.size === 2, "saw " + [...seen].join(", "));
});

await check("the Deep Dark: a name of its own and a higher level", async () => {
  await ev(() => TBD.teleport(7600, 0));
  await page.waitForTimeout(600);
  ok(/Deep Dark/.test(await page.locator("#zoneName").textContent()), "not in the Deep Dark");
  const lvl = +(await page.locator("#zoneLvl").textContent()).replace(/\D/g, "");
  ok(lvl > 10, "level " + lvl);
  await ev(() => TBD.teleport(200, 150));
});

await check("everything is kept over a reload", async () => {
  await page.locator("#styleBtn").click();
  const before = await ev(() => { TBD.writeSave(); return { style: TBD.save.style, x: Math.round(TBD.hero.x), found: TBD.found.size, seed: TBD.save.seed }; });
  await page.reload();
  await page.waitForTimeout(800);
  const after = await ev(() => ({ style: TBD.save.style, x: Math.round(TBD.hero.x), found: TBD.found.size, seed: TBD.save.seed }));
  ok(JSON.stringify(before) === JSON.stringify(after), JSON.stringify(before) + " ≠ " + JSON.stringify(after));
  ok(/Carry on/.test(await page.locator("#play").textContent()), "no Carry on");
  await page.locator("#play").click();
});

await check("back (top left) goes to the start screen", async () => {
  await page.locator("#hud .gnav-back").click();
  ok((await ev(() => TBD.state)) === "menu", "not on the start screen");
  ok(await page.locator("#menu").isVisible(), "start screen hidden");
});

await check("New planet in the menu: another seed, back at the pod", async () => {
  const seed = await ev(() => TBD.save.seed);
  await ev(() => TBD.newPlanet());
  const s = await ev(() => ({ seed: TBD.save.seed, d: Math.hypot(TBD.hero.x, TBD.hero.y), found: TBD.found.size }));
  ok(s.seed !== seed && s.d < 100 && s.found === 0, JSON.stringify(s));
});

await check("dev mode: ?dev shows DEV, a scenario jumps to an hour in, the rings and the lights", async () => {
  await page.goto(base + "?dev");
  await page.waitForTimeout(800);
  await page.locator("#play").click();
  await page.waitForTimeout(300);
  ok(await page.locator("#devBtn").isVisible(), "no DEV button");
  await page.locator("#devBtn").click();
  ok(await page.locator("#dev").isVisible(), "no dev panel");
  await page.screenshot({ path: join(OUT, "tbd-dev.png") });
  await page.locator("#devScen button", { hasText: "After 1 hour" }).click();
  const s = await ev(() => ({ d: Math.hypot(TBD.hero.x, TBD.hero.y), found: TBD.found.size, seen: TBD.seen.size, state: TBD.state }));
  ok(s.d > 2000 && s.found > 5 && s.seen > 500 && s.state === "play", JSON.stringify(s));
  await page.locator("#devBtn").click();
  await page.locator("#devOpt button", { hasText: "Rings" }).click();
  await page.locator("#devOpt button", { hasText: "Lights on" }).click();
  await page.locator("#dev [data-a=close]").click();
  ok((await ev(() => TBD.dev.opt.rings && TBD.dev.opt.lights)), "toggles not on");
  await page.waitForTimeout(500);
  await page.screenshot({ path: join(OUT, "tbd-dev-1h.png") });
  await page.locator("#mapBtn").click();
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(OUT, "tbd-dev-map.png") });
  await page.locator("#mapClose").click();
  await page.goto(base + "?dev=0");
  await page.waitForTimeout(500);
  ok(!(await ev(() => TBD.dev.on)), "dev mode still on");
});

if (problems.length) { failures++; console.log("✗ no errors\n    " + [...new Set(problems)].join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} check(s) failed.` : "\nTBD: all checks passed — screenshots in test-results/");
process.exit(failures ? 1 : 0);
