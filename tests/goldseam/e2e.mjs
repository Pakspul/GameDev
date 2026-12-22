#!/usr/bin/env node
// Goldseam end to end, in a headless phone-sized Chromium, through real drags: the lobby, pot 1 mended with the
// finger, stars and the next pot saved, a slip, a shard that needs a quarter turn, the hint, gold for a lost shard,
// turning the pot, leaving and coming back (also after a reload), the daily, the shelf, and lying on its side.
// Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/goldseam/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/goldseam/index.html"))) { console.error(`No Goldseam in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/goldseam/index.html`;
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const problems = [];
let failures = 0;
function ok(v, msg) { if (!v) throw new Error(msg); }

/** A player with a phone and a save of their own. The parts below don't share anything, so they play at the same time. */
async function part(save, play) {
  // one pixel per pixel: the software renderer has enough to do
  const ctx = await browser.newContext({ ...devices["Pixel 7"], deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.setDefaultTimeout(30000);
  page.on("pageerror", (e) => problems.push("JS error: " + e.message));
  page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });
  async function check(name, fn) {
    const t = Date.now();
    try { await fn(); console.log(`✓ ${name} (${((Date.now() - t) / 1000).toFixed(1)} s)`); }
    catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); await page.screenshot({ path: join(OUT, `goldseam-e2e-fail-${failures}.png`) }).catch(() => {}); }
  }
  const ev = (fn, arg) => page.evaluate(fn, arg);
  const idle = () => page.waitForFunction(() => !Goldseam.busy);
  const toast = (re) => page.waitForFunction((r) => { const t = document.getElementById("toast"); return t.classList.contains("on") && new RegExp(r).test(t.textContent); }, re);

  /** Take an item off the cloth and let go over place `at` (the mouse holds a shard right under the pointer). */
  async function drag(item, at) {
    await idle();
    await ev((at) => Goldseam.face(at), at);
    const [x0, y0] = await ev((i) => Goldseam.itemPoint(i), item);
    await page.mouse.move(x0, y0);
    await page.mouse.down();
    await page.mouse.move(x0, y0 - 14);
    await page.mouse.move(x0, y0 - 40);
    ok(await ev((i) => Goldseam.bench.held && Goldseam.bench.held.it.id === i, item), `item ${item} isn't in the hand`);
    const [x1, y1] = await ev((a) => Goldseam.placePoint(a), at);
    await page.mouse.move((x0 + x1) / 2, (y0 + y1) / 2);
    await page.mouse.move(x1, y1);
    await page.mouse.up();
  }
  async function tap(item) { await idle(); const [x, y] = await ev((i) => Goldseam.itemPoint(i), item); await page.mouse.click(x, y); }
  /** Set the next shard with the finger (turning it first if it lies turned). */
  async function setNext() {
    const n = await ev(() => Goldseam.next());
    ok(n, "nothing to set");
    for (let k = 0; k < 4 && n.item < 1000 && (await ev((i) => Goldseam.game.turn[i], n.item)); k++) await tap(n.item);
    const left = await ev(() => Goldseam.game.left);
    await drag(n.item, n.at);
    ok(await ev(() => Goldseam.game.left) === left - 1, `shard ${n.item} didn't go in`);
  }
  const start = async (n) => { await ev((n) => Goldseam.start("level", n, true), n); await idle(); };

  await page.goto(base);
  await page.evaluate((s) => { localStorage.clear(); if (s) localStorage.setItem("goldseam.v1", JSON.stringify(s)); }, save);
  await page.reload();
  await page.waitForFunction(() => window.Goldseam && Goldseam.state === "menu");
  await play({ page, check, ev, idle, toast, drag, tap, setNext, start });
  await ctx.close();
}

const TIPS = { "tip.1": 1, "tip.turned": 1, "tip.borrowed": 1, "tip.lost": 1 };
const parts = [];

parts.push(() => part(null, async ({ page, check, ev, idle, toast, drag, tap, setNext, start }) => {
  await check("the lobby shows the cover, the daily, pot 1, an empty shelf and the pots", async () => {
    ok(await page.locator(".lob-play .lob-go").count() === 1, "no play button");
    ok(await page.locator(".lob-daily").count() === 1, "no daily");
    ok(await page.locator("#btnShelf").count() === 1, "no shelf");
    for (const f of ["cover.webp", "art/room.webp", "art/cloth.webp", "art/wheel.webp", "art/light.webp"]) ok(await ev((f) => new Promise((r) => { const i = new Image(); i.onload = () => r(i.width > 200); i.onerror = () => r(false); i.src = f; }), f), f + " didn't load");
    await page.screenshot({ path: join(OUT, "goldseam-e2e-menu.png") });
  });

  await check("pot 1 is mended by dragging its shards into place, for three stars", async () => {
    await page.click(".lob-play .lob-go");
    await page.waitForFunction(() => Goldseam.state === "play" && Goldseam.level === 1);
    await toast("Drag a shard|Sleep een scherf");
    for (let k = 0; k < 4; k++) await setNext();
    ok(await ev(() => Goldseam.save.stars[1] === 3 && Goldseam.save.level === 2), "not saved the moment it was done");
    await page.waitForFunction(() => Goldseam.state === "over");
    ok(await page.locator("#resultStars svg.on").count() === 3, "not three stars");
    ok((await page.textContent("#resultStory")).length > 20, "no story");
    await page.waitForTimeout(500);
    await page.screenshot({ path: join(OUT, "goldseam-e2e-result.png") });
    await page.click("#resultMain");
    await page.waitForFunction(() => Goldseam.state === "play" && Goldseam.level === 2);
  });

  await check("a shard in the wrong place comes back to the cloth and counts as a slip; one let go beside the pot doesn't", async () => {
    await start(6);
    const n = await ev(() => Goldseam.next()), other = await ev((i) => { const F = Goldseam.game.F; return Goldseam.game.tray.filter((x) => x !== i).sort((a, b) => Math.abs(F.cells[b].c[0] - F.cells[i].c[0]) - Math.abs(F.cells[a].c[0] - F.cells[i].c[0]))[0]; }, n.item);
    await drag(n.item, other);
    await toast("doesn't fit|past hij niet");
    await idle();
    ok(await ev(() => Goldseam.game.slips) === 1, "no slip counted");
    const [x, y] = await ev((i) => Goldseam.itemPoint(i), n.item);
    await page.mouse.move(x, y); await page.mouse.down(); await page.mouse.move(x, y - 50); await page.mouse.move(8, 120); await page.mouse.up();
    await idle();
    ok(await ev(() => Goldseam.game.slips === 1 && Goldseam.game.left === Goldseam.game.count), "letting go beside the pot did something");
    await setNext();
  });

  await check("dragging beside the pot turns it, and it comes to rest", async () => {
    await idle();
    const yaw = await ev(() => Goldseam.bench.yaw);
    await page.mouse.move(120, 300); await page.mouse.down(); await page.mouse.move(180, 300); await page.mouse.move(240, 305); await page.mouse.up();
    ok(await ev((y) => Math.abs(Goldseam.bench.yaw - y) > 0.3, yaw), "it didn't turn");
    await page.waitForFunction(() => !Goldseam.bench.busy());
  });
}));

parts.push(() => part({ level: 15, tips: TIPS }, async ({ page, check, ev, idle, toast, drag, tap, setNext, start }) => {
  await check("a turned shard is refused until a tap has put it right", async () => {
    await start(14);
    const i = await ev(() => { const g = Goldseam.game; return g.tray.find((x) => x < 1000 && g.turn[x] && g.holds(x)); });
    await drag(i, i);
    await toast("wrong way|verkeerd om");
    ok(await ev((i) => !Goldseam.game.placed[i] && Goldseam.game.slips === 1, i), "it went in turned");
    for (let k = 0; k < 4 && (await ev((i) => Goldseam.game.turn[i], i)); k++) await tap(i);
    await idle();
    await drag(i, i);
    ok(await ev((i) => Goldseam.game.placed[i], i), "it still didn't go in");
  });

  await check("the hint shows the next shard and its place, and costs a star", async () => {
    await idle();
    await page.click("#btnHint");
    await toast("hint costs|tip kost");
    ok(await ev(() => !!Goldseam.bench.hinted && Goldseam.game.hints === 1 && Goldseam.game.stars() === 2), "no hint, or it was free");
    await page.waitForTimeout(700);
    await page.screenshot({ path: join(OUT, "goldseam-e2e-hint.png") });
    await setNext();
  });

  await check("leaving and coming back carries on, also after a reload", async () => {
    await idle();
    const before = await ev(() => JSON.stringify(Goldseam.game.toJSON()));
    await page.click(".gnav-back");
    await page.waitForFunction(() => Goldseam.state === "menu");
    await page.reload();
    await page.waitForFunction(() => window.Goldseam && Goldseam.state === "menu");
    await page.click(".lob-play .lob-go");
    await page.waitForFunction(() => Goldseam.state === "play" && Goldseam.level === 14);
    ok(await ev(() => JSON.stringify(Goldseam.game.toJSON())) === before, "the pot changed");
  });
}));

parts.push(() => part({ level: 8, tips: TIPS }, async ({ page, check, ev, idle, toast, drag, tap, setNext, start }) => {
  await check("a plate with a lost shard: gold waits for its neighbours, then fills the gap", async () => {
    await start(7);
    const gap = await ev(() => Goldseam.game.kind.indexOf("lost"));
    await drag(1000, gap);
    await toast("runs off|loopt het goud");
    await ev(() => { const g = Goldseam.game; while (g.left > 3) { const n = g.next(); g.set(n.item, n.at); } Goldseam.save.lvRun = { n: 7, g: g.toJSON() }; Goldseam.start("level", 7); });
    while (await ev(() => Goldseam.game.left > 1)) await setNext();
    await idle();
    await page.screenshot({ path: join(OUT, "goldseam-e2e-plate.png") });
    await drag(1000, gap);
    await page.waitForFunction(() => Goldseam.state === "over");
    ok(await ev(() => Goldseam.save.stars[7] >= 2), "no stars");
  });
}));

parts.push(() => part({ level: 4, stars: { 1: 3, 2: 2, 3: 3 }, tips: TIPS }, async ({ page, check, ev, idle, toast, drag, tap, setNext, start }) => {
  await check("today's pot is kept as today's, and the streak starts", async () => {
    await page.click(".lob-daily button");
    await page.waitForFunction(() => Goldseam.state === "play" && Goldseam.kind === "daily");
    await setNext();
    await idle();
    await page.screenshot({ path: join(OUT, "goldseam-e2e-daily.png") });
    // the last shard by hand, the ones before it straight in the rules
    await ev(() => { const g = Goldseam.game; while (g.left > 1) { const n = g.next(); g.turn[n.at] = 0; g.set(n.item, n.at); } Goldseam.save.daily.run.g = g.toJSON(); Goldseam.start("daily"); });
    await setNext();
    await page.waitForFunction(() => Goldseam.state === "over");
    ok(await ev(() => Goldseam.save.daily.stars >= 1 && Goldseam.save.daily.streak === 1 && Object.keys(Goldseam.save.daily.mended).length === 1), "today not kept");
  });

  await check("the shelf shows the mended pots; one can be taken off and looked at", async () => {
    await page.click(".gnav-back");
    await page.waitForFunction(() => Goldseam.state === "menu");
    await page.click("#btnShelf");
    await page.waitForFunction(() => Goldseam.state === "shelf" && document.querySelectorAll(".potcell canvas").length === 4);
    await page.screenshot({ path: join(OUT, "goldseam-e2e-shelf.png") });
    await page.click(".potcell:last-child");
    await page.waitForFunction(() => Goldseam.state === "view");
    ok(/Plum|Pruimen/.test(await page.textContent("#resultTitle")), "not the pot that was tapped");
    await page.waitForTimeout(600);
    await page.screenshot({ path: join(OUT, "goldseam-e2e-look.png") });
    await page.click(".gnav-back");
    await page.waitForFunction(() => Goldseam.state === "shelf");
  });

  await check("on its side the cloth lies to the right, and dragging still works", async () => {
    await page.setViewportSize({ width: 860, height: 400 });
    await start(5);
    ok(await ev(() => { const t = Goldseam.bench.tray; return t.x > innerWidth / 2 && t.h > innerHeight * 0.8; }), "the cloth isn't on the right");
    await setNext();
    await page.screenshot({ path: join(OUT, "goldseam-e2e-side.png") });
  });
}));

await Promise.all([0, 1].map(async () => { let p; while ((p = parts.shift())) await p(); }));

if (problems.length) { failures++; console.log("✗ no JavaScript errors\n    " + problems.join("\n    ")); } else console.log("✓ no JavaScript errors");

await browser.close();
server.close();
if (failures) { console.log(`\n${failures} Goldseam check(s) failed`); process.exit(1); }
console.log("\nGoldseam: all end-to-end checks passed");
