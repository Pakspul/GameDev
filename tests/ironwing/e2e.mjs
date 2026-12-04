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

await check("the lobby shows the difficulty, the regions (Europe locked), the next level with its threat and Fly, and the Sahara's endless map with level 1 open", async () => {
  ok((await page.locator("[aria-label='Difficulty'] .lob-tab").count()) === 3, "three difficulties");
  ok(await page.locator("#lobby [aria-label='Region'] .lob-tab", { hasText: "Sahara" }).isVisible(), "the Sahara");
  ok(await page.locator("#lobby [aria-label='Region'] .lob-tab", { hasText: "Europe" }).filter({ hasText: "Locked" }).isVisible(), "Europe, locked");
  const text = await page.locator(".lob-play p").textContent();
  ok(/Threat 1 · your ship 1/.test(text), `threat and power: ${text}`);
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Fly");
  const tiles = await page.locator(".lob-levels .lob-lvl").count();
  ok(tiles === 20, `a page of 20 levels: ${tiles}`);
  ok((await page.locator(".lob-levels .lob-lvl.locked").count()) === 19, "only level 1 open");
  ok((await page.locator(".lob-levels .lob-lvl").nth(6).textContent()).includes("6"), "after 1, 2, 3, 4A, 4B, 5 comes 6");
  await page.screenshot({ path: join(OUT, "ironwing-lobby.png") });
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
  ok(!(await page.locator(".lob-levels .lob-lvl").nth(1).getAttribute("class")).includes("locked"), "level 2 is open on the map");
});

await check("the level selector: Earth's regions, Space not built yet, the Sahara's levels and its ground", async () => {
  await page.locator(".gnav-menu").click();
  await page.locator(".gnav-drawer button", { hasText: "Level select" }).click();
  await page.waitForFunction(() => Ironwing.state === "select");
  ok(await page.locator("#select .lob-tab", { hasText: "Earth" }).isVisible(), "Earth");
  await page.locator("#select .lob-tab", { hasText: "Space" }).click();
  ok(await page.locator("#select .sel-empty").isVisible(), "Low orbit: not built yet");
  ok((await page.locator("#select .sel-ground").count()) === 0, "and it can't be flown");
  await page.locator("#select .lob-tab", { hasText: "Earth" }).click();
  await page.locator("#select .lob-tab", { hasText: "Sahara" }).click();
  ok((await page.locator("#select .lob-lvl").count()) === 6, "the Sahara's six levels");
  ok((await page.locator("#select .lob-lvl.locked").count()) === 0, "all open in the selector");
  await page.locator("#select .lob-tab", { hasText: "Off" }).click();
  await page.screenshot({ path: join(OUT, "ironwing-select.png") });
  await page.locator("#select .sel-ground").click();
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, flight: Ironwing.flight, n: Ironwing.world.level.script.length }));
  ok(f.state === "play" && f.level === "ground-sahara", `flying ${f.level}`);
  ok(f.flight && f.flight.enemies === false && f.n === 0, "with no enemies");
  ok(await page.locator("#speedChip").isVisible(), "the speed chip");
  await page.locator("#speedChip").dispatchEvent("pointerdown");
  ok((await iw(() => Ironwing.speed)) === 2, "the chip steps the speed to ×2");
  await page.waitForTimeout(1500);
  await page.screenshot({ path: join(OUT, "ironwing-ground.png") });
});

await check("a test flight saves nothing: level 1 won by the autopilot, then back to the menu", async () => {
  const before = await iw(() => JSON.stringify({ c: Ironwing.save.credits, d: Ironwing.save.done }));
  await iw(() => Ironwing.start("dustline", { ship: "max", god: true, enemies: true, speed: 1 }));
  await iw(() => Ironwing.autopilot(true, 8));
  await page.waitForFunction(() => Ironwing.state === "over", null, { timeout: 90000 });
  await iw(() => Ironwing.autopilot(false, 1));
  ok((await iw(() => Ironwing.world.credits)) > 0, "credits were picked up");
  ok((await page.locator("#resultNote").textContent()).includes("nothing is saved"), "the result says so");
  await page.locator("#resultMenu").click();
  const after = await iw(() => JSON.stringify({ c: Ironwing.save.credits, d: Ironwing.save.done }));
  ok(before === after, `${before} vs ${after}`);
  ok((await iw(() => Ironwing.speed)) === 1, "the speed is back to normal");
});

await check("a link flies straight into a test flight", async () => {
  await page.goto(base + "?ground=sahara&ship=max&god=1&speed=4");
  await page.waitForTimeout(400);
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, flight: Ironwing.flight, god: Ironwing.world.god, second: Ironwing.world.stats.second && Ironwing.world.stats.second.lv }));
  ok(f.state === "play" && f.level === "ground-sahara", "flying the Sahara's ground");
  ok(f.god && f.flight.speed === 4 && f.second === 10, "can't be hit, ×4, the full ship");
});

await check("Europe's ground: a test flight over fields, woods and villages, with bullets that still stand out", async () => {
  await page.goto(base + "?ground=europe&god=1");
  await page.waitForTimeout(400);
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, region: Ironwing.world.level.region }));
  ok(f.state === "play" && f.level === "ground-europe" && f.region === "europe", `flying ${f.level}`);
  await page.waitForTimeout(2500);
  await iw(() => Ironwing.stress(160));
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "ironwing-europe.png") });
});

await check("SAM sites: a warning, a launch with dust, a missile with smoke, and a crater that stays", async () => {
  await page.goto(base);
  await page.waitForTimeout(300);
  // Glass Canyon as a test flight, guns off so the first site lives long enough to fire; ×4 to get there.
  await iw(() => { Ironwing.start("glasscanyon", { ship: "own", god: true, enemies: true, speed: 1 }); Ironwing.world.mounts.length = 0; Ironwing.autopilot(false, 4); });
  const live = (type, test) => `(() => { const w = Ironwing.world; return w.enemies.items.slice(0, w.enemies.n).some((e) => e.alive && e.type === "${type}" && ${test}); })()`;
  await page.waitForFunction(live("sam", "e.warn"), null, { timeout: 60000 });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.waitForTimeout(150);
  await page.screenshot({ path: join(OUT, "ironwing-sam-warn.png") });
  await page.waitForFunction(live("missile", "Ironwing.world.smoke.n > 14"), null, { timeout: 10000 });
  await page.waitForTimeout(200);
  await page.screenshot({ path: join(OUT, "ironwing-sam.png") });
  ok((await iw(() => Ironwing.world.smoke.n)) > 0, "smoke in the air");
  // Destroy what's on the ground: craters and wrecks stay where they were.
  const n = await iw(() => { const w = Ironwing.world; let n = 0; for (let i = w.enemies.n - 1; i >= 0; i--) { const e = w.enemies.items[i]; if (e.alive && e.ground) { w.damage(e, 1e4); n++; } } return n; });
  ok(n >= 1 && (await iw(() => Ironwing.world.decals.length)) >= n, "a decal for every ground enemy destroyed");
  await page.waitForTimeout(1200);
  await page.screenshot({ path: join(OUT, "ironwing-crater.png") });
  await iw(() => Ironwing.toMenu());
});

await check("the selector flies any generated level by its number", async () => {
  await iw(() => Ironwing.showSelect());
  await page.locator("#select .lob-tab", { hasText: "Earth" }).click();
  await page.locator("#select .lob-tab", { hasText: "Sahara" }).click();
  await page.locator("#select .sel-step", { hasText: "+10" }).click();
  ok((await page.locator("#select .sel-n").textContent()).includes("16"), "Sahara 16");
  await page.locator("#select .sel-fly").click();
  const f = await iw(() => ({ level: Ironwing.level, gen: Ironwing.world.level.gen, threat: Ironwing.world.level.threat, boss: Ironwing.world.level.boss, flight: !!Ironwing.flight }));
  ok(f.level === "sahara-16" && f.gen && f.flight, `flying ${f.level}`);
  ok(f.threat > 4 && f.threat < 6, `threat ${f.threat}`);
  await page.waitForFunction(() => Ironwing.world.status === "play");
  await page.waitForTimeout(1200);
  await page.screenshot({ path: join(OUT, "ironwing-generated.png") });
});

await check("beating The Furnace opens Europe and the endless Sahara; the hangar shows power and levels past 10", async () => {
  await iw(() => { const d = Ironwing.save.done; for (const id of ["dustline", "saltflats", "glasscanyon", "oldriver", "furnace"]) d[id] = { stars: 2, pct: 80, diff: "normal" }; Ironwing.save.credits = 50000; Ironwing.toMenu(); });
  ok(!(await page.locator("#lobby [aria-label='Region'] .lob-tab", { hasText: "Europe" }).textContent()).includes("Locked"), "Europe open");
  const title = await page.locator(".lob-play h2").textContent();
  ok(/Sahara 6/.test(title), `next: ${title}`);
  await page.locator(".lob-play .lob-go").click();
  ok((await iw(() => Ironwing.level)) === "sahara-6" && !(await iw(() => Ironwing.flight)), "a generated level in the campaign");
  await iw(() => Ironwing.showHangar());
  ok(/Power 1/.test(await page.locator(".hg-power").textContent()), "power in the hangar");
  await iw(() => { Ironwing.save.ship.front.lv = 12; Ironwing.showHangar(); });
  ok((await page.locator(".hg-slot").first().locator(".pips em").textContent()) === "12", "level 12 shows as a number");
  await page.screenshot({ path: join(OUT, "ironwing-hangar-power.png") });
});

await check("an army base: its pads, runway and fence, the radar's links to its SAM sites, aircraft taking off, and what stays when it's destroyed", async () => {
  await page.goto(base);
  await page.waitForTimeout(300);
  // The Furnace as a test flight, guns off so the base stands for the picture; ×8 until the base is on the screen.
  await iw(() => { Ironwing.start("furnace", { ship: "max", god: true, enemies: true, speed: 1 }); Ironwing.world.mounts.length = 0; Ironwing.autopilot(false, 8); });
  const on = (test) => `(() => { const w = Ironwing.world; return w.enemies.items.slice(0, w.enemies.n).some((e) => e.alive && ${test}); })()`;
  await page.waitForFunction(on('e.type === "radar" && e.y > 250'), null, { timeout: 60000 });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.waitForTimeout(250);
  const seen = await iw(() => { const w = Ironwing.world, E = w.enemies.items.slice(0, w.enemies.n).filter((e) => e.alive); return { types: [...new Set(E.map((e) => e.type))], linked: E.some((e) => e.def.launcher && w.radarOf(e.bid)), secrets: w.secretTotal }; });
  for (const t of ["radar", "hangar", "fueltank"]) ok(seen.types.includes(t), `${t} on the screen`);
  ok(seen.linked, "the radar guides a SAM site");
  ok(seen.secrets >= 2, "secrets on the base");
  await page.screenshot({ path: join(OUT, "ironwing-base.png") });
  // Shoot up everything on the ground: wrecks, craters and the fuel tanks' blast.
  const n = await iw(() => { const w = Ironwing.world; let n = 0; for (let i = w.enemies.n - 1; i >= 0; i--) { const e = w.enemies.items[i]; if (e.alive && e.ground) { w.damage(e, 1e5); n++; } } return n; });
  ok(n >= 5, `${n} things destroyed`);
  ok((await iw(() => Ironwing.world.secretsFound)) >= 2, "secrets found");
  await page.waitForTimeout(1300);
  await page.screenshot({ path: join(OUT, "ironwing-base-after.png") });
  await iw(() => Ironwing.toMenu());
});

await check("the North Pole's ground: ice, leads of open water and falling snow, with bullets that still stand out", async () => {
  await page.goto(base + "?ground=northpole&god=1");
  await page.waitForTimeout(400);
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, region: Ironwing.world.level.region }));
  ok(f.state === "play" && f.level === "ground-northpole" && f.region === "northpole", `flying ${f.level}`);
  await page.waitForTimeout(2500);
  await iw(() => Ironwing.stress(160));
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "ironwing-northpole.png") });
});

await check("Under the Ice: icebreakers on the leads, then the submarine breaks up through the ice", async () => {
  await iw(() => { Ironwing.start("northpole-5", { ship: "max", god: true, enemies: true, speed: 1 }); Ironwing.autopilot(true, 8); });
  ok((await iw(() => Ironwing.world.level.mission)) === "submarine", "the mission");
  await page.waitForFunction(() => Ironwing.world.enemies.items.slice(0, Ironwing.world.enemies.n).some((e) => e.alive && e.type === "icebreaker" && e.y > 120), null, { timeout: 60000 });
  await iw(() => Ironwing.autopilot(true, 1));
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(OUT, "ironwing-icebreaker.png") });
  await iw(() => Ironwing.autopilot(true, 8));
  await page.waitForFunction(() => Ironwing.world.boss && Ironwing.world.boss.under && Ironwing.world.boss.t > 1, null, { timeout: 120000 });
  await iw(() => Ironwing.autopilot(true, 1));
  await page.screenshot({ path: join(OUT, "ironwing-submarine-under.png") });
  await page.waitForFunction(() => Ironwing.world.boss && !Ironwing.world.boss.under && Ironwing.world.boss.t > 4.2, null, { timeout: 20000 });
  ok((await iw(() => Ironwing.world.decals.some((d) => d.kind === "icehole"))), "a hole in the ice");
  await page.screenshot({ path: join(OUT, "ironwing-submarine.png") });
  await iw(() => { Ironwing.autopilot(false, 1); Ironwing.toMenu(); });
});

await check("Europe's blueprint parts show locked in the hangar, with where to find them", async () => {
  await iw(() => { Ironwing.save.bp = []; Ironwing.showHangar(); });
  const locked = page.locator(".hg-part.locked", { hasText: "Twin cannon" });
  ok(await locked.isVisible(), "the twin cannon, locked");
  ok(/Blueprint: bosses in Europe/.test(await locked.textContent()), "says where its blueprint is");
  const credits = await iw(() => Ironwing.save.credits);
  await locked.locator("button").dispatchEvent("click");
  ok((await iw(() => Ironwing.save.ship.front.id)) !== "twin" && (await iw(() => Ironwing.save.credits)) === credits, "it can't be bought");
  await page.screenshot({ path: join(OUT, "ironwing-hangar-bp.png") });
  await iw(() => { Ironwing.save.bp = ["twin"]; Ironwing.showHangar(); });
  ok((await page.locator(".hg-part.locked", { hasText: "Twin cannon" }).count()) === 0, "with its blueprint it's for sale");
  await iw(() => { Ironwing.save.bp = []; Ironwing.toMenu(); });
});

await check("Europe 7 is the Harbour Raid mission: gunboats on the sea and an armoured train on the rails", async () => {
  await iw(() => { Ironwing.start("europe-7", { ship: "max", god: true, enemies: true, speed: 1 }); Ironwing.world.mounts.length = 0; Ironwing.autopilot(false, 4); });
  ok((await iw(() => Ironwing.world.level.mission)) === "harbour", "the mission, not a generated level");
  const live = (test) => `(() => { const w = Ironwing.world; return w.enemies.items.slice(0, w.enemies.n).some((e) => e.alive && ${test}); })()`;
  await page.waitForFunction(live("e.type === 'gunboat' && e.y > 160 && e.y < 380"), null, { timeout: 60000 });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.waitForTimeout(150);
  await page.screenshot({ path: join(OUT, "ironwing-mission-europe.png") });
  await iw(() => Ironwing.autopilot(false, 4));
  await page.waitForFunction(live("e.type === 'loco' && e.y > 240 && e.y < 420"), null, { timeout: 60000 });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.waitForTimeout(150);
  const t = await iw(() => Ironwing.world.enemies.items.slice(0, Ironwing.world.enemies.n).filter((e) => e.alive && e.def.rail).length);
  ok(t >= 3, `a train of ${t} on the screen`);
  await page.screenshot({ path: join(OUT, "ironwing-train.png") });
  await iw(() => Ironwing.toMenu());
});

await check("the Mountains' ground: valleys, ridges and snow, with bullets that still stand out", async () => {
  await page.goto(base + "?ground=mountains&god=1");
  await page.waitForTimeout(400);
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, region: Ironwing.world.level.region }));
  ok(f.state === "play" && f.level === "ground-mountains" && f.region === "mountains", `flying ${f.level}`);
  await page.waitForTimeout(2500);
  await iw(() => Ironwing.stress(160));
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "ironwing-mountains.png") });
});

await check("the dam mission: Mountains 10, and the dam coming into view with the ground", async () => {
  await page.goto(base + "?level=mountains-10&ship=max&god=1");
  await page.waitForTimeout(400);
  const f = await iw(() => ({ level: Ironwing.level, mission: Ironwing.world.level.mission, boss: Ironwing.world.level.boss }));
  ok(f.level === "mountains-10" && f.mission === "dam" && f.boss === "dam", JSON.stringify(f));
  // Skip to the end of the map: the dam rolls in with the ground and stops in place.
  await iw(() => { const w = Ironwing.world; w.scroll = w.level.length - 20; w.next = w.script.length; Ironwing.autopilot(false, 4); });
  await page.waitForFunction(() => Ironwing.world.boss && Ironwing.world.boss.landed, null, { timeout: 30000 });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.waitForTimeout(1500);
  await page.screenshot({ path: join(OUT, "ironwing-dam.png") });
  ok((await iw(() => Ironwing.world.boss.y)) === 128, "the dam is in place");
  await iw(() => Ironwing.toMenu());
});

await check("Intel: from the lobby, a chapter per region with its units as small pictures in three groups", async () => {
  await page.goto(base);
  await page.waitForTimeout(300);
  await page.locator(".lob-play button", { hasText: "Intel" }).click();
  ok((await iw(() => Ironwing.state)) === "intel", "Intel open");
  ok(await iw(() => Ironwing.save.seen.includes("dart")), "the campaign levels flown before recorded what they met");
  ok(await page.locator("#intel .lob-tab", { hasText: "North Pole" }).isVisible(), "a chapter per region");
  ok((await page.locator("#intel .intel-group").count()) === 3, "aircraft, vehicles, buildings");
  ok((await page.locator("#intel .intel-unit").count()) === 18, "the Sahara's 18 units");
  await page.locator("#intel .lob-tab", { hasText: "Europe" }).click();
  ok((await page.locator("#intel .intel-unit").count()) === 5, "Europe's 5");
  await page.screenshot({ path: join(OUT, "ironwing-intel-list.png") });
});

await check("Intel: a unit's page moves, shows real size on any ground, and back goes to the list, then the menu", async () => {
  await page.locator("#intel .intel-unit", { hasText: "Gunboat" }).click();
  ok((await iw(() => Ironwing.intel.page)) === "gunboat", "the gunboat's page");
  ok(await page.locator("#intel h2", { hasText: "Gunboat" }).isVisible(), "its name");
  ok(await page.locator("#intel .intel-stats").isVisible(), "its stats");
  // The picture moves: two frames a moment apart differ.
  const shot = () => page.locator("#intel .intel-cv").screenshot();
  const a = await shot(); await page.waitForTimeout(300); const b = await shot();
  ok(!a.equals(b), "the picture moves");
  await page.locator("#intel .lob-tab", { hasText: "Real size" }).click();
  await page.waitForTimeout(250);
  ok(await page.locator("#intel .lob-tab", { hasText: "Mountains" }).isVisible(), "a ground to pick");
  await page.screenshot({ path: join(OUT, "ironwing-intel-real.png") });
  await page.locator("#intel .intel-nav .next").click();
  ok((await iw(() => Ironwing.intel.page)) === "zeppelin", "next goes round to the start of the chapter (its aircraft first)");
  await page.locator(".gnav-back").click();
  ok((await iw(() => [Ironwing.state, Ironwing.intel.page])).join() === "intel,", "back: the list");
  await page.locator(".gnav-back").click();
  ok((await iw(() => Ironwing.state)) === "menu", "back again: the menu");
});

await check("Intel: Watch it fly flies only that unit over its region, can't be hit, saves nothing, and back returns to its page", async () => {
  const credits = await iw(() => Ironwing.save.credits);
  await iw(() => Ironwing.showIntel("loco"));
  await page.locator(".intel-watch").click();
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, flight: Ironwing.flight, region: Ironwing.world.level.region, god: Ironwing.world.god }));
  ok(f.state === "play" && f.level === "intel-loco" && f.region === "europe" && f.flight.intel === "loco", JSON.stringify(f));
  await iw(() => Ironwing.autopilot(true, 4));
  await page.waitForFunction(() => Ironwing.world && Ironwing.world.met.has("loco"), null, { timeout: 30000 });
  const types = await iw(() => [...Ironwing.world.met]);
  ok(types.every((t) => ["loco", "gunwagon", "armorwagon"].includes(t)), "only the train: " + types);
  await page.screenshot({ path: join(OUT, "ironwing-intel-watch.png") });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.locator(".gnav-back").click();
  ok((await iw(() => [Ironwing.state, Ironwing.intel.page])).join() === "intel,loco", "back on its page");
  ok((await iw(() => Ironwing.save.credits)) === credits, "no credits kept");
  ok(!(await iw(() => Ironwing.save.seen.includes("loco"))), "a demo doesn't count as met");
  await iw(() => Ironwing.toMenu());
});

await check("Europe's zeppelin: its Intel page, and Watch it fly: it drifts down firing broadsides out of both flanks", async () => {
  await iw(() => Ironwing.showIntel("zeppelin"));
  ok(await page.locator("#intel h2", { hasText: "Zeppelin" }).isVisible(), "its page");
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "ironwing-intel-zeppelin.png") });
  await page.locator(".intel-watch").click();
  ok((await iw(() => Ironwing.world.level.region)) === "europe", "over Europe");
  await iw(() => Ironwing.autopilot(false, 4)); // the ship stays put, off to one side of it
  await page.waitForFunction(() => { const w = Ironwing.world; return w.enemies.items.slice(0, w.enemies.n).some((e) => e.alive && e.type === "zeppelin" && e.y > 200 && e.y < 330); }, null, { timeout: 60000 });
  await iw(() => Ironwing.autopilot(false, 1));
  await page.waitForFunction(() => { const B = Ironwing.world.bullets; return B.items.slice(0, B.n).filter((b) => b.look === "l70").length >= 8; }, null, { timeout: 15000 });
  const sides = await iw(() => { const B = Ironwing.world.bullets; const z = Ironwing.world.enemies.items.find((e) => e.alive && e.type === "zeppelin"); return [...new Set(B.items.slice(0, B.n).filter((b) => b.look === "l70").map((b) => Math.sign(b.x - z.x)))]; });
  ok(sides.length === 2, "out of both flanks");
  await page.screenshot({ path: join(OUT, "ironwing-zeppelin.png") });
  await page.locator(".gnav-back").click();
  ok((await iw(() => [Ironwing.state, Ironwing.intel.page])).join() === "intel,zeppelin", "back on its page");
  await iw(() => Ironwing.toMenu());
});

await check("Intel's weapons: every gun, pod and special in four groups; a page with a live firing range that changes level on the spot", async () => {
  await iw(() => Ironwing.showIntel());
  if (await iw(() => Ironwing.intel.page)) await page.locator(".gnav-back").click(); // Intel opens where you left it
  await page.locator("#intel .lob-tab", { hasText: "Weapons" }).click();
  ok((await iw(() => Ironwing.intel.region)) === "weapons", "the weapons part");
  ok((await page.locator("#intel .intel-group").count()) === 4, "front, secondary, pods, specials");
  ok((await page.locator("#intel .arms-item").count()) === 15, "15 weapons");
  ok((await page.locator("#intel .arms-item", { hasText: "On your ship" }).count()) >= 1, "the weapons on your ship are marked");
  await page.locator("#intel .arms-item", { hasText: "Fan cannon" }).click();
  ok((await iw(() => Ironwing.intel.arm)) === "fan", "the fan's page");
  ok(await page.locator("#intel h2", { hasText: "Fan cannon" }).isVisible(), "its name");
  const shot = () => page.locator("#intel .arms-cv").screenshot();
  const a = await shot(); await page.waitForTimeout(300); const b = await shot();
  ok(!a.equals(b), "the range moves");
  const before = await iw(() => ({ w: Ironwing.range.world.t, lv: Ironwing.range.world.mounts.map((m) => m.slot + m.base).join() }));
  ok(before.lv === "front1", "only the fan, at level 1: " + before.lv);
  await page.locator("#intel button[aria-label='One level up']").click();
  await page.locator("#intel .sel-step", { hasText: "+10" }).click();
  const after = await iw(() => ({ w: Ironwing.range.world.t, lv: Ironwing.range.world.mounts.map((m) => m.slot + m.base).join() }));
  ok(after.lv === "front12" && after.w >= before.w, "level 12 in the same flight: " + JSON.stringify([before, after]));
  ok(await page.locator("#intel .arms-stats th", { hasText: "Lv 13" }).isVisible(), "the numbers now and next");
  ok((await page.locator("#intel .arms-chart i.on").count()) === 1, "the chart marks the level");
  // The chart picks a level: a tap near its left end is level 1 or 2.
  await page.locator("#intel .arms-chart").scrollIntoViewIfNeeded();
  const box = await page.locator("#intel .arms-chart").boundingBox();
  await page.mouse.click(box.x + 4, box.y + box.height / 2);
  ok((await iw(() => Ironwing.intel.lvs.fan)) <= 2, "a tap on the chart picks a level");
  await page.locator("#intel .arms-table tbody tr", { hasText: /^15/ }).first().click();
  ok((await iw(() => Ironwing.intel.lvs.fan)) === 15, "a row of the upgrade path picks its level");
  await page.waitForTimeout(2500);
  ok(/damage\/s/.test(await page.locator("#intel .arms-measured").textContent()), "it measures what lands");
  // Drag in the range: the ship follows the finger.
  await page.locator("#intel .arms-cv").scrollIntoViewIfNeeded();
  const cv = await page.locator("#intel .arms-cv").boundingBox();
  await page.mouse.move(cv.x + cv.width * 0.2, cv.y + cv.height * 0.6);
  await page.mouse.down();
  await page.mouse.move(cv.x + cv.width * 0.25, cv.y + cv.height * 0.6, { steps: 4 });
  await page.waitForTimeout(400);
  const sx = await iw(() => Ironwing.range.world.ship.x);
  await page.mouse.up();
  ok(sx < 120, "the ship flies to the finger: " + sx);
  await page.screenshot({ path: join(OUT, "ironwing-arms-page.png") });
  await page.locator("#intel .intel-nav .next").click();
  ok((await iw(() => Ironwing.intel.arm)) === "lance", "next weapon");
  await page.locator(".gnav-back").click();
  ok((await iw(() => [Ironwing.state, Ironwing.intel.arm, Ironwing.intel.region])).join() === "intel,,weapons", "back: the weapons list");
});

await check("Intel's weapons: Fly it flies only that weapon at that level, can't be hit, saves nothing, and back returns to its page", async () => {
  const credits = await iw(() => Ironwing.save.credits);
  await iw(() => Ironwing.showArms("seekers"));
  await page.locator(".intel-watch").click();
  const f = await iw(() => ({ state: Ironwing.state, level: Ironwing.level, flight: Ironwing.flight, god: Ironwing.world.god, mounts: Ironwing.world.mounts.map((m) => m.id + m.base) }));
  ok(f.state === "play" && f.level === "arms-seekers" && f.flight.arms.id === "seekers" && f.god && f.mounts.join() === "seekers1", JSON.stringify(f));
  await page.waitForTimeout(1500);
  await page.screenshot({ path: join(OUT, "ironwing-arms-fly.png") });
  await page.locator(".gnav-back").click();
  ok((await iw(() => [Ironwing.state, Ironwing.intel.arm])).join() === "intel,seekers", "back on its page");
  ok((await iw(() => Ironwing.save.credits)) === credits, "no credits kept");
});

await check("the hangar's Try it opens the weapon's page, and back goes to the hangar", async () => {
  await iw(() => Ironwing.showHangar());
  await page.locator(".hg-acts .try").click();
  const st = await iw(() => [Ironwing.state, Ironwing.intel.arm, Object.values(Ironwing.save.ship).filter(Boolean).map((p) => p.id)]);
  ok(st[0] === "intel" && st[2].includes(st[1]), "the page of the part in the open slot: " + JSON.stringify(st));
  await page.locator(".gnav-back").click();
  await page.locator(".gnav-back").click();
  ok((await iw(() => Ironwing.state)) === "hangar", "back to the hangar");
  await iw(() => Ironwing.toMenu());
});

await check("no errors", async () => { ok(problems.length === 0, problems.join("\n    ")); });

await browser.close();
server.close();
if (failures) { console.log(`\n${failures} check(s) failed`); process.exit(1); }
console.log("\nIronwing e2e: all checks passed");
