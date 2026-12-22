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
await check("a pinch let go one finger at a time, and past the closest zoom: no jump, no slide", async () => {
  const at = () => ev(() => [Nook.view.s, Nook.view.cx, Nook.view.cy, Nook.view.max]);
  await touch("touchStart", [[180, 400], [230, 400]]);
  for (let i = 1; i <= 10; i++) await touch("touchMove", [[180 - i * 17, 400], [230 + i * 17, 400]]);
  await ev(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  const a = await at();
  ok(a[0] > a[3], "it doesn't give way past the closest zoom");
  await touch("touchEnd", [[10, 400]]);
  for (let i = 1; i <= 3; i++) await touch("touchMove", [[10 + i * 5, 400]]);
  await touch("touchEnd", []);
  await still();
  const b = await at();
  ok(Math.abs(b[0] - b[3]) < 1e-6, `settled at ${b[0]}, the closest is ${b[3]}`);
  ok(Math.hypot(b[1] - a[1], b[2] - a[2]) < 0.6, `slid away: ${a} → ${b}`);
});
await check("zooming changes the sharpness gradually, it never jumps", async () => {
  const worst = await ev(() => {
    const V = Nook.view, cv = document.getElementById("cv"), c = document.createElement("canvas"), N = 300, g = c.getContext("2d", { willReadFrequently: true });
    const was = [V.s, V.cx, V.cy]; c.width = c.height = N;
    let last = 0, worst = 0;
    for (let s = V.min * 1.02; s < V.max; s *= 1.015) {
      V.s = s; V.cx = 9.6; V.cy = 18; V.clamp(); Nook.R.draw(Nook.play.scene, V, 0);
      g.drawImage(cv, (cv.width - N) / 2, (cv.height - N) / 2, N, N, 0, 0, N, N);
      const d = g.getImageData(0, 0, N, N).data; let e = 0;
      for (let i = N * 4 + 5; i < d.length - N * 4 - 4; i += 4) e += Math.abs(4 * d[i] - d[i - 4] - d[i + 4] - d[i - N * 4] - d[i + N * 4]);
      if (last) worst = Math.max(worst, Math.abs(e / last - 1));
      last = e;
    }
    [V.s, V.cx, V.cy] = was;
    return worst;
  });
  ok(worst < 0.2, `a jump of ${Math.round(worst * 100)}% in one step`);
});
await check("the tray fits on narrow phones", async () => {
  const size = page.viewportSize();
  for (const width of [320, 360]) {
    await page.setViewportSize({ width, height: 640 });
    const r = await ev(() => { const q = [...document.querySelectorAll("#tray button")].map((b) => b.getBoundingClientRect()); return [q[0].left, q.at(-1).right, innerWidth]; });
    ok(r[0] >= 0 && r[1] <= r[2], `at ${width}: ${r}`);
  }
  await page.setViewportSize(size);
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
  const kind = await ev(() => Nook.play.scene.items[0].kind), n = () => page.textContent(`#tray [data-kind="${kind}"] > b`);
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
  const r = await ev(() => { const h = Nook.R.hint, V = Nook.view, [x, y] = V.toPage(h.x, h.y); return { kind: Nook.play.scene.items[h.n].kind, x, y, in: x > 0 && x < V.w && y > V.top && y < V.top + V.h, stars: Nook.play.stars }; });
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
await check("what reaches the screen is the picture, without holes, on other sizes of phone too", async () => {
  for (const [width, height, deviceScaleFactor] of [[360, 740, 3], [360, 740, 2], [390, 844, 3], [320, 640, 2], [800, 1200, 2]]) {
    const c = await browser.newContext({ viewport: { width, height }, deviceScaleFactor, isMobile: true, hasTouch: true }), p = await c.newPage();
    await p.goto(`http://127.0.0.1:${server.address().port}/games/nook/index.html`);
    await p.waitForFunction(() => window.Nook);
    await p.evaluate(() => Nook.ready);
    await p.tap(".lob-play .lob-go");
    await p.waitForTimeout(400);
    // every line of the screen between the bar and the tray must have picture in it, not one flat colour
    const flat = await p.evaluate(async (png) => {
      const i = new Image(); i.src = "data:image/png;base64," + png; await i.decode();
      const q = document.createElement("canvas"); q.width = i.width; q.height = i.height;
      const g = q.getContext("2d"); g.drawImage(i, 0, 0);
      const k = i.height / innerHeight, a = Math.ceil(Nook.view.top * k) + 2, b = Math.floor((Nook.view.top + Nook.view.h) * k) - 2, out = [];
      for (let y = a; y < b; y++) {
        const d = g.getImageData(0, y, i.width, 1).data, n = {};
        for (let x = 0; x < d.length; x += 4) { const c = d[x] + "," + d[x + 1] + "," + d[x + 2]; n[c] = (n[c] || 0) + 1; }
        if (Math.max(...Object.values(n)) > i.width * 0.9) out.push(y);
      }
      return out.length ? `lines ${out[0]} to ${out.at(-1)}` : "";
    }, (await p.screenshot()).toString("base64"));
    await c.close();
    ok(!flat, `${width} × ${height} at ${deviceScaleFactor}: no picture on ${flat}`);
  }
});
await check("no errors, nothing missing", async () => ok(!problems.length, problems.join("\n    ")));

await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nNook & Cranny: all good");
process.exit(failures ? 1 : 0);
