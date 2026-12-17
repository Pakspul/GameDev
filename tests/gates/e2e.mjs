#!/usr/bin/env node
// Gates end to end, in a headless phone-sized Chromium, through real drags: the lobby, the Blender art
// loading, level 1 cleared by dragging blocks to their gates (the solver picks the moves, the finger makes
// them), stars saved and the next level opened, a block that can't move, undo and the hint, leaving and
// resuming (also after a reload), and the daily. Serves dist/ (run `npm run build` first; `npm test` does
// it), or the source with --src.
//
//   node tests/gates/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/gates/index.html"))) { console.error(`No Gates in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/gates/index.html`;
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
const idle = () => page.waitForFunction(() => !Gates.busy, null, { timeout: 8000 });

/** Drag piece i along its way to (x, y), cell by cell, holding it where the finger first took it. */
async function dragTo(i, x, y) {
  const route = await ev(([i, x, y]) => Gates.path(i, x, y), [i, x, y]);
  ok(route, `no way for piece ${i} to ${x},${y}`);
  const cell = await ev((i) => { const p = Gates.game.spec.pieces[i]; return [Gates.game.px[i] + p.cells[0][0], Gates.game.py[i] + p.cells[0][1]]; }, i);
  const dx = cell[0] - route[0][0], dy = cell[1] - route[0][1];
  const pt = (q) => ev(([a, b]) => Gates.cellPoint(a, b), [q[0] + dx, q[1] + dy]);
  const p0 = await pt(route[0]);
  await page.mouse.move(p0[0], p0[1]);
  await page.mouse.down();
  let prev = p0;
  for (const q of route.slice(1)) {
    const p = await pt(q);
    for (let s = 1; s <= 3; s++) await page.mouse.move(prev[0] + ((p[0] - prev[0]) * s) / 3, prev[1] + ((p[1] - prev[1]) * s) / 3);
    prev = p;
  }
  await page.waitForTimeout(30);
  await page.mouse.up();
}
/** Play the solver's next move with the finger. */
async function playNext() {
  const m = await ev(() => Gates.nextMove());
  ok(m, "the solver has no move");
  await dragTo(...m);
  await page.waitForTimeout(60);
}

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForFunction(() => window.Gates && Gates.state === "menu");

await check("the lobby shows the cover, the daily, level 1 and the level grid", async () => {
  ok(await page.isVisible("#menu"), "menu not shown");
  ok(await page.locator(".lob-play .lob-go").count() === 1, "no play button");
  ok(await page.locator(".lob-daily").count() === 1, "no daily");
  const hero = await ev(() => getComputedStyle(document.querySelector(".hero")).backgroundImage);
  ok(/cover\.webp/.test(hero), "no cover picture in the menu: " + hero);
  await page.screenshot({ path: join(OUT, "gates-e2e-menu.png") });
});

await check("the Blender art loads", async () => {
  const ok2 = await ev(() => new Promise((res) => { const im = new Image(); im.onload = () => res(im.width > 500); im.onerror = () => res(false); im.src = "art/atlas.webp"; }));
  ok(ok2, "atlas.webp didn't load");
});

await check("level 1 is cleared by dragging blocks to their gates, in par, with three stars", async () => {
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => Gates.state === "play" && Gates.level === 1);
  ok(await page.isVisible("#hud") && await page.isVisible("#tools"), "no HUD or tools");
  const par = await ev(() => Gates.game.level.par);
  for (let k = 0; k < par && (await ev(() => Gates.game.status)) === "play"; k++) await playNext();
  await page.waitForFunction(() => Gates.state === "over", null, { timeout: 8000 });
  ok(await ev(() => Gates.game.moves) === par, "not in par");
  ok(await page.locator("#resultStars svg.on").count() === 3, "not three stars");
  ok(await ev(() => Gates.save.stars[1] === 3 && Gates.save.level === 2), "stars or next level not saved");
  await page.click("#resultMain");
  await page.waitForFunction(() => Gates.state === "play" && Gates.level === 2);
});

await check("a block slid somewhere else is one move; undo puts it back and keeps the count", async () => {
  await ev(() => Gates.start("level", 7, true));
  await idle();
  const g0 = await ev(() => ({ px: Gates.game.px.slice(), py: Gates.game.py.slice() }));
  // find a block that can slide somewhere that is not its gate
  const m = await ev(() => {
    const g = Gates.game;
    for (let i = 0; i < g.count; i++) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const p = Gates.path(i, g.px[i] + dx, g.py[i] + dy);
      if (p) return [i, g.px[i] + dx, g.py[i] + dy];
    }
    return null;
  });
  ok(m, "nothing can move on level 7");
  await dragTo(...m);
  await idle();
  const moved = await ev(() => ({ moves: Gates.game.moves, x: Gates.game.px, y: Gates.game.py, gone: Gates.game.gone.filter(Boolean).length }));
  ok(moved.moves === 1, "not one move: " + JSON.stringify(moved));
  ok((await page.textContent("#hudMoves")).trim() === "1", "HUD doesn't show the move");
  await page.click("#btnUndo");
  await idle();
  const back = await ev(() => ({ px: Gates.game.px, py: Gates.game.py, moves: Gates.game.moves }));
  ok(JSON.stringify([back.px, back.py]) === JSON.stringify([g0.px, g0.py]), "undo didn't put it back");
  ok(back.moves === 1, "undo took the move off the count");
});

await check("the hint lights the next block, and a dragged-in move clears the board in the end", async () => {
  await page.click("#btnHint");
  await page.waitForFunction(() => document.getElementById("toast").classList.contains("on"));
  await page.screenshot({ path: join(OUT, "gates-e2e-hint.png") });
  for (let k = 0; k < 30 && (await ev(() => Gates.game.status)) === "play"; k++) await playNext();
  await page.waitForFunction(() => Gates.state === "over", null, { timeout: 8000 });
  ok(await page.locator("#resultStars svg.on").count() >= 2, "too few stars for one extra move");
});

await check("an iced block won't move until enough others have left", async () => {
  // find a level with ice
  const n = await ev(() => { for (let n = 26; n < 60; n++) { Gates.start("level", n, true); if (Gates.game.spec.pieces.some((p) => p.ice)) return n; } return 0; });
  ok(n, "no level with ice");
  await idle();
  const i = await ev(() => Gates.game.spec.pieces.findIndex((p) => p.ice));
  const before = await ev((i) => [Gates.game.px[i], Gates.game.py[i]], i);
  const pt = await ev(([i]) => { const g = Gates.game, p = g.spec.pieces[i]; return Gates.cellPoint(g.px[i] + p.cells[0][0], g.py[i] + p.cells[0][1]); }, [i]);
  await page.mouse.move(pt[0], pt[1]); await page.mouse.down();
  await page.mouse.move(pt[0] + 120, pt[1]); await page.mouse.move(pt[0], pt[1] + 120);
  await page.mouse.up();
  await page.waitForFunction(() => document.getElementById("toast").classList.contains("on"));
  ok(/Frozen|Bevroren/.test(await page.textContent("#toast")), "no ice message");
  ok(JSON.stringify(await ev((i) => [Gates.game.px[i], Gates.game.py[i]], i)) === JSON.stringify(before), "the iced block moved");
  ok(await ev(() => Gates.game.moves) === 0, "a frozen touch counted as a move");
  await page.screenshot({ path: join(OUT, "gates-e2e-ice.png") });
});

await check("leaving and coming back carries on, also after a reload", async () => {
  await playNext();
  const before = await ev(() => JSON.stringify(Gates.game.toJSON()));
  await page.click(".gnav-back");
  await page.waitForFunction(() => Gates.state === "menu");
  await page.reload();
  await page.waitForFunction(() => window.Gates && Gates.state === "menu");
  const lvl = await ev(() => Gates.save.lvRun && Gates.save.lvRun.n);
  ok(lvl, "no level kept");
  await ev((n) => Gates.start("level", n), lvl);
  await page.waitForFunction(() => Gates.state === "play");
  ok(await ev(() => JSON.stringify(Gates.game.toJSON())) === before, "the game changed");
});

await check("the daily plays to the end and keeps today's stars", async () => {
  await page.click(".gnav-back");
  await page.waitForFunction(() => Gates.state === "menu");
  await page.click(".lob-daily button");
  await page.waitForFunction(() => Gates.state === "play" && Gates.kind === "daily");
  await idle();
  await page.screenshot({ path: join(OUT, "gates-e2e-daily.png") });
  for (let k = 0; k < 40 && (await ev(() => Gates.game.status)) === "play"; k++) await playNext();
  await page.waitForFunction(() => Gates.state === "over", null, { timeout: 8000 });
  ok(await ev(() => Gates.save.daily.stars === 3), "daily stars not kept");
});

await check("no JavaScript errors", async () => { ok(!problems.length, problems.join("\n")); });

await browser.close();
server.close();
if (failures) { console.log(`\n${failures} Gates check(s) failed`); process.exit(1); }
console.log("\nGates: all end-to-end checks passed");
