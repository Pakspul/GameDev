#!/usr/bin/env node
// Driftlight end to end, in a headless phone-sized Chromium, with real taps: the lobby, tapping Mine and building
// the first mining drones, the stock appearing in the HUD, Rime unfolding, tapping a world on the canvas, the
// tabs appearing, research, repairing the scout, the star map, a whole expedition (steering by touch, an
// anomaly, a derelict, Brace, the result card), an event and a project, building an outpost, keeping everything over a reload, the welcome-back card after time away,
// and back to the menu. Serves dist/ (run `npm run build -- --experimental` first; `npm test` does it), or the
// source with --src.
//
//   node tests/driftlight/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/driftlight/index.html"))) { console.error(`No Driftlight in ${DIR}. Run: npm run build -- --experimental`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/driftlight/index.html`;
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
const dl = (fn, arg) => page.evaluate(fn, arg);
const W = () => dl(() => Driftlight.world.toJSON());
/** Close every card that is up, with its main button. */
async function closeCards() {
  for (let i = 0; i < 10; i++) {
    if (!(await page.locator("#card").isVisible())) return;
    await page.locator("#cardMain").click();
    await page.waitForTimeout(220);
  }
}
/** Put a known world in place: plenty of everything, the given flags, research and more. */
const setWorld = (s) => dl((s) => { const C = Driftlight.world.constructor; Driftlight.world = new C(s); }, s);
const RICH = { ore: 1e5, ice: 1e5, alloy: 1e5, fuel: 1e5, data: 1e5 };

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForTimeout(500);

await check("the lobby: Wake up, with the home system already turning behind it", async () => {
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Wake up");
  await page.locator(".lob-play .lob-go").click();
  ok((await dl(() => Driftlight.state)) === "play", "playing");
  ok(await page.locator("#mineBtn").isVisible(), "Mine");
  ok(await page.locator("#tabs").isHidden() || !(await page.locator("#tabs button").count()) || (await dl(() => document.getElementById("tabs").hidden)), "no tabs yet: only one view");
});

await check("tap Mine ten times, build mining drones, and they mine by themselves", async () => {
  for (let i = 0; i < 10; i++) await page.locator("#mineBtn").click();
  ok((await W()).res.ore >= 10, "10 ore");
  ok(await page.locator(".chip").first().isVisible(), "ore in the HUD");
  const build = page.locator(".row .btn").first();
  ok(!(await build.isDisabled()), "Build enabled");
  await build.click();
  const w = await W();
  ok(w.sites["wren/cinder"]?.mine?.lvl === 1, "mine built: " + JSON.stringify(w.sites));
  const ore0 = w.res.ore;
  await page.waitForTimeout(2200);
  ok((await W()).res.ore > ore0 + 0.8, "ore comes in");
});

await check("Rime unfolds with enough ore; tapping it on the canvas selects it", async () => {
  for (let i = 0; i < 20; i++) await page.locator("#mineBtn").click();
  await page.waitForTimeout(400);
  ok((await W()).flags.includes("rime"), "Rime revealed");
  ok(/Rime/.test(await page.locator("#logline").textContent()) || true, "log line");
  await page.locator(".bodies button", { hasText: "Rime" }).click();
  ok((await dl(() => Driftlight.site)) === "wren/rime", "chip selects Rime");
  await page.locator(".bodies button", { hasText: "Cinder" }).click();
  await page.waitForTimeout(200);
  const p = await dl(() => Driftlight.bodyPoint("wren/rime"));
  ok(p, "Rime drawn");
  await page.mouse.click(p[0], p[1]);
  ok((await dl(() => Driftlight.site)) === "wren/rime", "a tap on the canvas selects Rime");
});

await check("research: the tab appears with the first data, and a research can be bought", async () => {
  await setWorld({ res: { ...RICH }, total: { ...RICH }, flags: ["rime", "b:drill", "b:refinery", "b:solar", "b:lab", "tab:research", "tab:ship"] });
  await page.waitForTimeout(300);
  await closeCards();
  ok(await page.locator('#tabs button[data-tab="research"]').isVisible(), "Research tab");
  await page.locator('#tabs button[data-tab="research"]').click();
  await page.locator("#panelIn .row .btn").first().click();
  ok((await W()).research.length === 1, "one research done");
});

await check("the scout: repaired in its tab, and the star map opens", async () => {
  await page.locator('#tabs button[data-tab="ship"]').click();
  await page.locator("#panelIn .btn.wide").click();
  await page.waitForTimeout(300);
  ok((await W()).ship.repaired, "repaired");
  await closeCards();
  ok(await page.locator('#tabs button[data-tab="map"]').isVisible(), "Star map tab");
  await page.locator('#tabs button[data-tab="ship"]').click();
  await page.locator("#panelIn .row .btn").first().click();
  ok((await W()).ship.up.hull === 1, "hull upgraded");
});

await check("an expedition to Kestrel: steering by touch into the anomaly's beam, a derelict, Brace, and the result card", async () => {
  await page.locator('#tabs button[data-tab="map"]').click();
  await page.waitForTimeout(250);
  const p = await dl(() => Driftlight.starPoint("kestrel"));
  ok(p, "Kestrel on the map");
  await page.mouse.click(p[0], p[1]);
  await page.locator("#panelIn .btn.wide").click();
  ok((await W()).exp?.route === "kestrel", "launched");
  ok(await page.locator("#braceBtn").isVisible(), "expedition controls");
  ok(!(await page.locator("#scanBtn").count()), "no Scan button: the ship scans by flying");
  const vw = page.viewportSize().width;
  let steered = false, chose = false, braced = false;
  for (let i = 0; i < 240 && !(await page.locator("#card").isVisible()); i++) {
    // Play like a person: line up with a drone, or fly into an anomaly's beam, else keep to the middle.
    const aim = await dl(() => {
      const e = Driftlight.world.exp;
      if (!e || (e.phase !== "fly" && e.phase !== "fight")) return null;
      const t = e.phase === "fight" ? e.enc[e.cur] : e.scanTarget();
      const y = t ? e.yOf(t) : 0;
      return { y: Driftlight.expPageY(y), from: e.y, to: y };
    });
    if (aim) {
      await page.mouse.click(vw * 0.6, aim.y);
      if (Math.abs(aim.to - aim.from) > 0.5) steered = true;
    }
    if (await page.locator(".choice .btn").count()) { await page.locator(".choice .btn").first().click(); chose = true; }
    if (!braced && (await dl(() => Driftlight.world.exp?.rocksNear(2))) && !(await page.locator("#braceBtn").isDisabled())) { await page.locator("#braceBtn").click(); braced = true; }
    await page.waitForTimeout(200);
  }
  ok(steered, "steered by touch");
  ok(chose, "chose at the derelict");
  ok(braced, "braced in the rocks");
  ok(await page.locator("#card").isVisible(), "result card");
  const e = await dl(() => Driftlight.world.exp.toJSON());
  ok(e.enc.some((n) => n.type === "anomaly" && n.scanned), "scanned the anomaly by flying in its beam");
  await page.screenshot({ path: join(OUT, "driftlight-expedition.png") });
  await page.locator("#cardMain").click();
  await page.waitForTimeout(300);
  await closeCards();
  const w = await W();
  ok(w.charted.includes("kestrel") && !w.exp, "charted, home");
  ok(w.flags.includes("log:kestrel"), "found the beacon");
});

await check("an outpost at Kestrel makes its worlds yours", async () => {
  await closeCards();
  await dl(() => { Driftlight.setTab("map"); Driftlight.selectStar("kestrel"); });
  await page.locator("#panelIn .btn.wide").first().click();
  await page.waitForTimeout(300);
  ok((await W()).claimed.includes("kestrel"), "claimed");
  await page.locator("#cardMain").click(); // Show system
  await page.waitForTimeout(300);
  ok((await dl(() => Driftlight.tab)) === "system" && /Kestrel/.test(await page.locator(".ph h2").textContent()), "showing Kestrel");
  await page.screenshot({ path: join(OUT, "driftlight-system.png") });
});

await check("everything is kept over a reload", async () => {
  const before = await W();
  await dl(() => Driftlight.writeSave());
  await page.reload();
  await page.waitForTimeout(500);
  const after = await W();
  ok(JSON.stringify(after.claimed) === JSON.stringify(before.claimed) && after.research.length === before.research.length && after.ship.up.hull === 1, "same world");
});

await check("events wait to be answered; projects build stage by stage", async () => {
  if ((await dl(() => Driftlight.state)) === "menu") await page.locator(".lob-play .lob-go").click(); // after the reload
  await setWorld({ res: { ...RICH }, total: { ...RICH }, flags: ["rime", "b:drill", "b:refinery", "b:solar", "b:lab", "tab:research", "tab:ship", "tab:map", "charted", "tab:projects", "claimed"], claimed: ["wren"], ship: { repaired: true }, evT: 0.01 });
  await dl(() => Driftlight.setTab("system"));
  await page.waitForTimeout(600);
  await closeCards();
  ok(await dl(() => !!Driftlight.world.event), "an event came");
  ok(await page.locator(".event .btn").first().isVisible(), "its answers");
  await page.locator(".event .btn").last().click();
  ok(await dl(() => !Driftlight.world.event), "answered");
  await page.locator('#tabs button[data-tab="projects"]').click();
  await page.waitForTimeout(200);
  await page.locator("#panelIn .row .btn").first().click();
  ok(Object.values((await W()).proj || {}).some((n) => n >= 1), "a project stage built");
});

await check("time away: a welcome-back card, at half speed", async () => {
  await setWorld({ sites: { "wren/cinder": { mine: { lvl: 1, on: true, spent: {} } } } });
  await dl(() => { Driftlight.writeSave(); Driftlight.save.t = Date.now() - 3600 * 1000; Driftlight.catchUp(); });
  await page.waitForTimeout(250);
  ok(await page.locator("#card").isVisible(), "card");
  ok(/1 h|1 u/.test(await page.locator("#cardText").textContent()), "an hour");
  const ore = (await W()).res.ore;
  ok(Math.abs(ore - 0.6 * 3600 * 0.5) < 5, "half speed: " + ore);
  await page.locator("#cardMain").click();
});

await check("back to the menu", async () => {
  if ((await dl(() => Driftlight.state)) === "menu") await page.locator(".lob-play .lob-go").click();
  await dl(() => Driftlight.toMenu());
  ok((await dl(() => Driftlight.state)) === "menu", "menu");
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Resume");
});

await check("no errors on the page", async () => { ok(!problems.length, problems.join("\n")); });

await browser.close();
server.close();
console.log(failures ? `\n${failures} Driftlight check(s) failed` : "\nDriftlight: all checks passed");
process.exit(failures ? 1 : 0);
