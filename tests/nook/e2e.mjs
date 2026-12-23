#!/usr/bin/env node
// Nook & Cranny end to end, in a headless phone-sized Chromium, with real fingers: the art loads, a drag looks
// around, a pinch and a double tap zoom, a wrong tap costs nothing, an item flies to the tray, the hint, opening
// things, wishes, leaving and going on after a reload, and the whole scene found by zooming in and tapping each item
// where it shows; then the map, the other scenes, hidden again, today's round and the editor.
// Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
// It runs in five parts at the same time, each with a browser of its own; one alone: --part play|again|sizes|puzzles1|puzzles2.
//
//   node tests/nook/e2e.mjs [--src] [--part play]
import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import { spawn } from "node:child_process";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "../../scripts/serve.mjs";

const { chromium, devices } = createRequire(import.meta.url)("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../..");
const DIR = process.argv.includes("--src") ? ROOT : join(ROOT, "dist"), OUT = join(ROOT, "test-results");
if (!existsSync(join(DIR, "games/nook/index.html"))) { console.error(`No Nook & Cranny in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });
const PART = process.argv.includes("--part") ? process.argv[process.argv.indexOf("--part") + 1] : "";
if (!PART) {
  const codes = await Promise.all(["play", "again", "sizes", "puzzles1", "puzzles2"].map((part) => new Promise((done) => {
    let out = ""; const p = spawn(process.execPath, [fileURLToPath(import.meta.url), ...process.argv.slice(2), "--part", part]);
    p.stdout.on("data", (d) => (out += d)); p.stderr.on("data", (d) => (out += d)); p.on("close", (code) => { console.log(out.trimEnd()); done(code); });
  })));
  console.log(codes.some(Boolean) ? "\nNook & Cranny: something failed" : "\nNook & Cranny: all good");
  process.exit(codes.some(Boolean) ? 1 : 0);
}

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
const said = () => page.textContent("#toast");
/** Zoom to a place where thing i shows and no item is near, and tap it there. */
async function tapThing(i) {
  const at = await ev((i) => {
    const V = Nook.view, S = Nook.play.scene, t = S.things[i], [bx, by, bw, bh] = S.box(t); let best = null;
    for (let y = by; y < by + bh; y += 0.1) for (let x = bx; x < bx + bw; x += 0.1) if (S.thingAt(x, y) === t && S.itemAt(x, y, 0.32) < 0) { const d = Math.hypot(x - bx - bw / 2, y - by - bh * 0.6); if (!best || d < best[0]) best = [d, x, y]; }
    if (!best) return null;
    V.s = V.max; V.cx = best[1]; V.cy = best[2]; V.clamp(); dispatchEvent(new Event("resize"));
    return V.toPage(best[1], best[2]);
  }, i);
  if (!at) throw new Error("nowhere to tap " + (await ev((i) => Nook.play.scene.things[i].o, i)));
  await page.waitForTimeout(330);                    // not a double tap with the one before
  await page.touchscreen.tap(...at);
}
/** Find everything that is left, opening what's shut and using the keys, as a player would. */
async function playOut() {
  for (let round = 0; round < 6 && !(await ev(() => Nook.play.done)); round++) {
    await page.waitForTimeout(350);                  // what was just opened: a tap right after it is a double tap
    for (const n of await ev(() => Nook.play.scene.items.map((t) => t.item).filter((n) => !Nook.play.found.has(n)))) {
      if (await ev((n) => Nook.play.found.has(n) || !!Nook.play.scene.hiddenBy(n), n)) continue;
      await page.touchscreen.tap(...(await goTo(n)));
      ok(await ev((n) => Nook.play.found.has(n), n), `item ${n} (${await ev((n) => Nook.play.scene.items[n].o, n)}) wasn't found`);
    }
    for (const i of await ev(() => [...new Set(Nook.play.scene.items.filter((t) => !Nook.play.found.has(t.item)).map((t) => Nook.play.scene.hiddenBy(t.item)).filter(Boolean).map((t) => t.i))])) {
      if (await ev((i) => { const t = Nook.play.scene.things[i]; return t.open || (t.opens.lock && Nook.play.keys < 1); }, i)) continue;
      await tapThing(i);
      ok(await ev((i) => Nook.play.scene.things[i].open, i), `${await ev((i) => Nook.play.scene.things[i].o, i)} didn't open`);
    }
  }
  ok(await ev(() => Nook.play.done), "not everything was found");
}
const cdp = await page.context().newCDPSession(page);
const touch = (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) });
/** Two quick taps, sent together: a slow machine must not make them two separate ones. */
const twice = (p) => Promise.all([["touchStart", [p]], ["touchEnd", []], ["touchStart", [p]], ["touchEnd", []]].map(([t, q]) => touch(t, q)));
/** Zoom to item n as a player would end up, and give its place on the page. */
const goTo = (n, s) => ev(([n, s]) => {
  const V = Nook.view, p = Nook.play.scene.seen(n);
  V.s = s || V.max * 0.8; V.cx = p.x; V.cy = p.y; V.clamp(); dispatchEvent(new Event("resize"));
  return V.toPage(p.x, p.y);
}, [n, s]);

const HOME = `http://127.0.0.1:${server.address().port}/games/nook/index.html`;
/** Open the game, with a save if one is given; living: whether the picture moves by itself (that's slow without a graphics chip). */
async function open(query = "", save = {}, living = false) {
  await page.goto(HOME);
  await ev((s) => localStorage.setItem("nook.v1", JSON.stringify({ ...JSON.parse(localStorage.getItem("nook.v1") || "{}"), ...s })), { ...save, living });
  await page.goto(HOME + query); await page.waitForFunction(() => window.Nook); await ev(() => Nook.ready);
}
if (PART === "play") {
await open("", {}, true);
await check("the menu is the map, with a pin for every place and only the first one open; all the art loads", async () => {
  ok(await ev(() => Nook.ready), "the art didn't load");
  ok(await page.isVisible("#btnPlay"), "no play button");
  const pins = await ev(() => [...document.querySelectorAll("#pins button")].map((b) => b.className));
  ok(pins.length === 7 && pins.filter((c) => /locked/.test(c)).length === 6, pins.join("|"));
  await page.tap('[data-place="harbour"]'); await still();
  ok(await page.isDisabled("#btnPlay"), "a locked place can be played");
  await page.tap('[data-place="canal"]'); await still();
  const three = await ev(() => [...document.querySelectorAll("#lobby .puzzles button")].map((b) => b.className));
  ok(three.join() === "on,locked,locked", "the puzzles: " + three);
  await page.tap('[data-puzzle="canal-2"]'); await still(); ok(await page.isDisabled("#btnPlay"), "a locked puzzle can be played"); await page.tap('[data-puzzle="canal"]'); await still();
  ok((await page.locator("#btnToday").count()) === 0, "today's round before the first find");
  await page.screenshot({ path: join(OUT, "nook-e2e-menu.png") });
});
await check("play: the picture fills the space between the bar and the tray, with a card for every kind", async () => {
  await page.tap("#btnPlay");
  await still();
  const r = await ev(() => ({ s: Nook.state, cards: document.querySelectorAll("#tray button").length, kinds: Nook.play.scene.kinds.length, top: Nook.view.top, hud: document.getElementById("hud").getBoundingClientRect().bottom,
    end: Nook.view.top + Nook.view.h, dock: document.getElementById("dock").getBoundingClientRect().top, wide: document.getElementById("tray").scrollWidth <= innerWidth }));
  ok(r.s === "play" && r.cards === r.kinds + 1, JSON.stringify(r));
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
      V.s = s; V.cx = 9.6; V.cy = 18; Nook.R.live = false; V.clamp(); Nook.R.draw(Nook.play.scene, V, 0);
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
  const spot = () => ev(() => { const V = Nook.view, S = Nook.play.scene; for (let y = V.top + 80; y < V.top + V.h - 80; y += 20) for (let x = 60; x < 330; x += 20) if (S.itemAt(...V.toScene(x, y), 0.8) < 0 && !S.thingAt(...V.toScene(x, y))) return [x, y]; });
  let p = await spot();
  await twice(p); await still();
  ok(await ev(() => !Nook.view.zoomed), "didn't zoom out");
  p = await spot();
  await twice(p); await still();
  ok(await ev(() => Nook.view.zoomed), "didn't zoom in");
  ok(await ev(() => Nook.play.found.size === 0 && Nook.play.hints === 0 && Nook.play.stars === 3), "a wrong tap cost something");
});
await ev(() => { Nook.save.living = false; });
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
await check("a box opens and shuts, a lock rattles, and someone who misses something says so", async () => {
  const id = (k) => ev((k) => Nook.play.scene.things.find((t) => t.id === k).i, k), open = (i) => ev((i) => Nook.play.scene.things[i].open, i);
  const barrel = await id("barrel1"), chest = await id("chest1");
  await tapThing(barrel); ok(await open(barrel), "the barrel didn't open");
  await page.waitForTimeout(400); await page.screenshot({ path: join(OUT, "nook-e2e-open.png") });
  await tapThing(barrel); ok(!(await open(barrel)), "the barrel didn't shut");
  await tapThing(chest); ok(!(await open(chest)) && /Locked/.test(await said()), "the lock: " + (await said()));
  await tapThing(await ev(() => Nook.play.scene.people[0].i)); ok(/missing|lost|off|left|without/.test(await said()), "the wish: " + (await said()));
  await tapThing(await ev(() => Nook.play.scene.things.find((t) => t.o === "gull").i));
  ok(await ev(() => Nook.play.found.size === 2 && Nook.play.hints === 1), "that cost something");
});
await check("the card with what's lost brings you to who lost it, and finding it makes them happy", async () => {
  await page.tap('#tray [data-kind="lost"]'); await still();
  const r = await ev(() => { const S = Nook.play.scene, V = Nook.view, near = S.people.map((t) => Math.hypot(t.x - V.cx, t.y - V.cy)); return [Math.min(...near), S.items.find((t) => t.lost && !S.hiddenBy(t.item)).item]; });
  ok(r[0] < 5, "nobody in the middle: " + r[0]);
  await page.touchscreen.tap(...(await goTo(r[1])));
  await page.waitForTimeout(1300);
  await page.screenshot({ path: join(OUT, "nook-e2e-thanks.png") });
  await still();
  ok(await ev((n) => { const S = Nook.play.scene, t = S.items[n]; return S.people.find((p) => p.wants === t.o).helped; }, r[1]), "not helped");
});
await check("back to the menu, a reload, and go on where you were", async () => {
  await page.click(".gnav-back");
  ok(await ev(() => Nook.state === "menu"), "back didn't go to the menu");
  await page.reload();
  await page.waitForFunction(() => window.Nook);
  await ev(() => Nook.ready);
  ok(/^3 of/.test(await page.textContent(".place-top p")), "the menu doesn't show the progress");
  await page.tap("#btnPlay");
  ok(await ev(() => Nook.state === "play" && Nook.play.found.size === 3 && Nook.play.hints === 1), "progress lost");
});
await check("everything can be found by zooming in and tapping it; then the stars", async () => {
  await playOut();
  await page.waitForFunction(() => Nook.state === "over");
  await page.waitForTimeout(800);
  ok((await page.locator("#resultStars .on").count()) === 2, "not two stars after one hint");
  await page.screenshot({ path: join(OUT, "nook-e2e-done.png") });
  ok(await page.isVisible("#resultNext"), "the next puzzle isn't offered");
  await page.tap("#resultMain");
  ok(await ev(() => Nook.state === "menu" && Nook.save.scenes.canal.stars === 2), "stars not saved");
});
await check("the next place is open, the place that's done has its colours, and Nook and Cranny are kept", async () => {
  await still(); await page.waitForTimeout(300);
  await page.screenshot({ path: join(OUT, "nook-e2e-map.png") });
  const r = await ev(() => ({ locked: document.querySelectorAll("#pins .locked").length, spot: Nook.R.spots[0][3], pair: Nook.save.scenes.canal.pair, place: Nook.place, off: document.querySelectorAll("#lobby .pair .off").length }));
  ok(r.locked === 5 && r.spot === 1 && r.pair.nook && r.pair.cranny && r.place === "harbour", JSON.stringify(r));
});
}
if (PART === "again") {
await open("", { scenes: { canal: { stars: 2, rounds: 1, best: 45 } }, tips: { start: 1 } });
await check("a finished puzzle opens the next: its pin goes there, it plays, and it's kept apart from the first", async () => {
  await page.tap('[data-place="canal"]'); await still();
  ok(await ev(() => Nook.place === "canal-2" && document.querySelectorAll("#lobby .puzzles .locked").length === 1), "not at the second: " + (await ev(() => Nook.place)));
  await page.tap("#btnPlay"); await still();
  const n = await ev(() => Nook.play.scene.items.find((t) => !Nook.play.scene.hiddenBy(t.item)).item);
  await page.touchscreen.tap(...(await goTo(n))); await still(); await page.click(".gnav-back"); await still();
  ok(await ev(() => Nook.place === "canal-2" && Nook.save.scenes["canal-2"].best === 1 && Nook.save.scenes.canal.stars === 2 && /^1.45/.test(document.querySelector('[data-puzzle="canal-2"] .foot').textContent)), "not kept: " + (await page.textContent("#lobby")));
  ok(/3\/9|2\/9/.test(await page.textContent('[data-place="canal"]')), "the pin: " + (await page.textContent('[data-place="canal"]')));
});
await check("finishing the second goes straight on to the third", async () => {
  await page.tap("#btnPlay"); await still();
  await ev(() => { const P = Nook.play, last = P.scene.items.find((t) => !P.found.has(t.item) && !P.scene.hiddenBy(t.item) && !t.secret).item; for (const t of P.scene.items) if (t.item !== last) P.take(t.item); window.last = last; });
  await page.touchscreen.tap(...(await goTo(await ev(() => window.last)))); await page.waitForFunction(() => Nook.state === "over"); await page.waitForTimeout(300);
  await page.tap("#resultNext"); await still();
  ok(await ev(() => Nook.state === "play" && Nook.play.scene.id === "canal-3" && Nook.play.found.size === 0), "not at the third");
  await page.click(".gnav-back"); await still();
});
await check("hidden again: the same place, everything somewhere else", async () => {
  await page.tap('[data-puzzle="canal"]'); await still();
  const where = () => ev(() => Nook.play.scene.items.map((t) => t.o + t.x.toFixed(2)));
  await page.tap("#btnPlay"); await still(); const a = new Set(await where());
  await ev(() => { for (const t of Nook.play.scene.items) Nook.play.take(t.item); }); await page.click(".gnav-back");
  ok(/Hide again/.test(await page.textContent("#btnPlay")), await page.textContent("#btnPlay"));
  await page.tap("#btnPlay"); await still();
  const b = await where();
  ok(b.filter((k) => a.has(k)).length < b.length / 2 && (await ev(() => Nook.play.found.size)) === 0, "still in the same places");
  await page.click(".gnav-back");
});
await check("today's round: twelve things, found, and done for today", async () => {
  await page.tap("#btnToday"); await still();
  ok(await ev(() => Nook.play.total === 12 && !Nook.play.scene.people.length), "not a round of twelve");
  await playOut();
  await page.waitForFunction(() => Nook.state === "over"); await page.waitForTimeout(700);
  await page.tap("#resultMain");
  ok(/Done/.test(await page.textContent("#btnToday")) && (await ev(() => Nook.save.scenes.canal.stars === 3)), "not kept");
});
}
if (PART.startsWith("puzzles")) {
await check("every other puzzle opens and draws, without a hitch", async () => {
  await open("?dev", {}, true);
  for (const id of (await ev(() => Nook.SCENES.map((s) => s.id).slice(1))).filter((_, i) => i % 2 === +PART.at(-1) - 1)) {
    await ev((id) => { Nook.choose(id); }, id); await still(); await page.tap("#btnPlay"); await still(); await page.waitForTimeout(500);
    ok(await ev((id) => Nook.play.scene.id === id && Nook.loaded, id), id + " didn't start");
    await page.screenshot({ path: join(OUT, `nook-e2e-${id}.png`) });
    await page.click(".gnav-back");
  }
});
}
if (PART === "sizes") {
await check("the editor: drag a thing, take it back, add one, and the lines to paste; then try it", async () => {
  await open("?editor&scene=canal"); await page.waitForFunction(() => window.Nook?.editor && Nook.loaded && !Nook.busy);
  const at = await ev(() => { const V = Nook.view, E = Nook.editor, S = E.scene, t = S.things.find((q) => q.o === "barrel" && S.thingAt(q.x, q.y - 0.4) === q); V.s = 50; V.cx = t.x; V.cy = t.y; V.clamp(); dispatchEvent(new Event("resize")); return [...V.toPage(t.x, t.y - 0.4), t.i]; });
  await touch("touchStart", [[at[0], at[1]]]); for (let i = 1; i <= 6; i++) await touch("touchMove", [[at[0] + i * 6, at[1] + i * 3]]); await touch("touchEnd", []);
  await page.waitForTimeout(200); await page.screenshot({ path: join(OUT, "nook-e2e-editor.png") });
  const text = await ev(() => Nook.editor.text());
  ok(/^barrel [\d.]+ [\d.]+ > [\d.]+ [\d.]+/m.test(text), "the lines: " + text);
  await page.click('#editor [data-do="add"]'); await page.click("#editor .ed-list button >> nth=3");
  ok(/^\+ /m.test(await ev(() => Nook.editor.text())), "nothing added");
  await page.click('#editor [data-do="undo"]'); await page.click('#editor [data-do="undo"]');
  ok(!(await ev(() => Nook.editor.text())), "undo left something: " + (await ev(() => Nook.editor.text())));
  await page.click('#editor [data-do="try"]'); await still();
  ok(await ev(() => Nook.state === "play" && !Nook.editor), "try didn't start");
});
await check("what reaches the screen is the picture, without holes, on other sizes of phone too", async () => {
  for (const [width, height, deviceScaleFactor] of [[360, 740, 3], [360, 740, 2], [390, 844, 3], [320, 640, 2], [800, 1200, 2]]) {
    const c = await browser.newContext({ viewport: { width, height }, deviceScaleFactor, isMobile: true, hasTouch: true }), p = await c.newPage();
    await p.goto(`http://127.0.0.1:${server.address().port}/games/nook/index.html`);
    await p.waitForFunction(() => window.Nook);
    await p.evaluate(() => Nook.ready);
    await p.tap("#btnPlay");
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
}
await check(PART + ": no errors, nothing missing", async () => ok(!problems.length, problems.join("\n    ")));

await browser.close();
server.close();
process.exit(failures ? 1 : 0);
