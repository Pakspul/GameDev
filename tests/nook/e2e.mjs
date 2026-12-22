#!/usr/bin/env node
// Nook & Cranny end to end, in a headless phone-sized Chromium, with real fingers: the art loads, a drag looks
// around, a pinch and a double tap zoom, a wrong tap costs nothing, an item flies to the tray, the hint, leaving
// and going on after a reload, and the whole scene found by zooming in and tapping each item where it shows.
// Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/nook/e2e.mjs [--src]
import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "../../scripts/serve.mjs";

const { chromium, devices } = createRequire(import.meta.url)("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../..");
const DIR = process.argv.includes("--src") ? ROOT : join(ROOT, "dist"), OUT = join(ROOT, "test-results");
if (!existsSync(join(DIR, "games/nook/index.html"))) { console.error(`No Nook & Cranny in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await (await browser.newContext({ ...devices["Pixel 7"] })).newPage();
page.setDefaultTimeout(8000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });
page.on("response", (r) => { if (r.status() >= 400) problems.push(`HTTP ${r.status()}: ${r.url()}`); });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
const ok = (v, msg) => { if (!v) throw new Error(msg); };
const ev = (fn, arg) => page.evaluate(fn, arg);
const still = () => page.waitForFunction(() => !Nook.busy);
const cdp = await page.context().newCDPSession(page);
const touch = (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) });
/** Zoom to item n as a player would end up, and give its place on the page. */
const goTo = (n, s) => ev(([n, s]) => {
  const V = Nook.view, p = Nook.play.scene.seen(n);
  V.s = s || V.max * 0.8; V.cx = p.x; V.cy = p.y; V.clamp(); dispatchEvent(new Event("resize"));
  return V.toPage(p.x, p.y);
}, [n, s]);

await page.goto(`http://127.0.0.1:${server.address().port}/games/nook/index.html`);
await page.waitForFunction(() => window.Nook);

await check("the menu shows the scene, and all the art loads", async () => {
  ok(await ev(() => Nook.ready), "the art didn't load");
  ok(await page.isVisible("#menu .lob-play .lob-go"), "no play button");
  await page.screenshot({ path: join(OUT, "nook-e2e-menu.png") });
});
await check("play: the picture fills the space between the bar and the tray, with a card for every kind", async () => {
  await page.tap(".lob-play .lob-go");
  await still();
  const r = await ev(() => ({ s: Nook.state, cards: document.querySelectorAll("#tray button").length, kinds: Nook.play.scene.kinds.length, top: Nook.view.top, hud: document.getElementById("hud").getBoundingClientRect().bottom,
    end: Nook.view.top + Nook.view.h, dock: document.getElementById("dock").getBoundingClientRect().top, wide: document.getElementById("tray").scrollWidth <= innerWidth }));
  ok(r.s === "play" && r.cards === r.kinds, JSON.stringify(r));
  ok(Math.abs(r.top - r.hud) < 1.5 && Math.abs(r.end - r.dock) < 1.5, "the picture runs under the bar or the tray: " + JSON.stringify(r));
  ok(r.wide, "the tray doesn't fit");
  await page.screenshot({ path: join(OUT, "nook-e2e-play.png") });
});
await check("two fingers zoom in, one finger looks around, and neither counts as a tap", async () => {
  const a = await ev(() => Nook.view.s);
  await touch("touchStart", [[180, 400], [230, 400]]);
  for (let i = 1; i <= 8; i++) await touch("touchMove", [[180 - i * 9, 400], [230 + i * 9, 400]]);
  await touch("touchEnd", []);
  await still();
  const b = await ev(() => [Nook.view.s, Nook.view.cx]);
  ok(b[0] > a * 2, `pinch: ${a} → ${b[0]}`);
  await touch("touchStart", [[300, 400]]);
  for (let i = 1; i <= 8; i++) await touch("touchMove", [[300 - i * 20, 400]]);
  await touch("touchEnd", []);
  await still();
  ok(await ev((x) => Nook.view.cx > x + 0.8, b[1]), "the drag didn't move the picture");
  ok(await ev(() => Nook.play.found.size === 0), "something was found by dragging");
});
await check("a double tap zooms out and in again; a wrong tap costs nothing", async () => {
  // a spot without an item near it
  const spot = () => ev(() => { const V = Nook.view, S = Nook.play.scene; for (let y = V.top + 80; y < V.top + V.h - 80; y += 20) for (let x = 60; x < 330; x += 20) if (S.itemAt(...V.toScene(x, y), 0.8) < 0) return [x, y]; });
  let p = await spot();
  await page.touchscreen.tap(...p); await page.touchscreen.tap(...p); await still();
  ok(await ev(() => !Nook.view.zoomed), "didn't zoom out");
  p = await spot();
  await page.touchscreen.tap(...p); await page.touchscreen.tap(...p); await still();
  ok(await ev(() => Nook.view.zoomed), "didn't zoom in");
  ok(await ev(() => Nook.play.found.size === 0 && Nook.play.hints === 0 && Nook.play.stars === 3), "a wrong tap cost something");
});
await check("a tapped item flies to the tray, and its count goes down", async () => {
  const kind = await ev(() => Nook.play.scene.items[0].o), n = () => page.textContent(`#tray [data-kind="${kind}"] > b`);
  const before = +(await n());
  await page.waitForTimeout(350);
  await page.touchscreen.tap(...(await goTo(0)));
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "nook-e2e-found.png") });
  await still();
  ok(+(await n()) === before - 1, `the count is ${await n()}, was ${before}`);
  ok(await ev(() => Nook.play.found.has(0)), "not found");
});
await check("the hint rings an item of the chosen kind and takes a star", async () => {
  await page.tap('#tray [data-kind="cat"]');
  await page.tap("#btnHint");
  await page.waitForTimeout(900);
  const r = await ev(() => { const h = Nook.R.hint, V = Nook.view, [x, y] = V.toPage(h.x, h.y); return { kind: Nook.play.scene.items[h.n].o, x, y, in: x > 0 && x < V.w && y > V.top && y < V.top + V.h, stars: Nook.play.stars }; });
  await page.screenshot({ path: join(OUT, "nook-e2e-hint.png") });
  ok(r.kind === "cat" && r.in && r.stars === 2, JSON.stringify(r));
  await page.touchscreen.tap(r.x, r.y);
  await still();
  ok(await ev(() => Nook.play.found.size === 2 && !Nook.R.hint), "the cat in the ring wasn't found");
});
await check("back to the menu, a reload, and go on where you were", async () => {
  await page.click(".gnav-back");
  ok(await ev(() => Nook.state === "menu"), "back didn't go to the menu");
  await page.reload();
  await page.waitForFunction(() => window.Nook);
  await ev(() => Nook.ready);
  ok(/2/.test(await page.textContent(".lob-play p")), "the menu doesn't show the progress");
  await page.tap(".lob-play .lob-go");
  ok(await ev(() => Nook.state === "play" && Nook.play.found.size === 2 && Nook.play.hints === 1), "progress lost");
});
await check("everything can be found by zooming in and tapping it; then the stars", async () => {
  const todo = await ev(() => Nook.play.scene.items.map((t) => t.item).filter((n) => !Nook.play.found.has(n)));
  for (const n of todo) {
    await page.touchscreen.tap(...(await goTo(n)));
    ok(await ev((n) => Nook.play.found.has(n), n), `item ${n} (${await ev((n) => Nook.play.scene.items[n].o, n)}) wasn't found`);
  }
  await page.waitForFunction(() => Nook.state === "over");
  await page.waitForTimeout(800);
  ok((await page.locator("#resultStars .on").count()) === 2, "not two stars after one hint");
  await page.screenshot({ path: join(OUT, "nook-e2e-done.png") });
  await page.tap("#resultMain");
  ok(await ev(() => Nook.state === "menu" && Nook.save.scenes.canal.stars === 2), "stars not saved");
});
await check("no errors, nothing missing", async () => ok(!problems.length, problems.join("\n    ")));

await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nNook & Cranny: all good");
process.exit(failures ? 1 : 0);
