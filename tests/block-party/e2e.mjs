#!/usr/bin/env node
// Block Party end to end, in a headless phone-sized Chromium, through real drags where it matters: the
// lobby, dragging a piece onto the board, a drop that doesn't fit going back, clearing a line, Undo, Swap
// and Bomb with their prices, leaving and resuming (also after a reload), getting stuck and ending, a gem
// level won with stars and coins and the next level opened, and the daily. Serves dist/ (run
// `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/block-party/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/block-party/index.html"))) { console.error(`No Block Party in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/block-party/index.html`;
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
const bp = (fn, arg) => page.evaluate(fn, arg);
const idle = () => page.waitForFunction(() => !BlockParty.busy, null, { timeout: 8000 });
/** Drag tray piece k so it lands with its top-left on (r, c), as a finger would. */
async function drag(k, r, c) {
  const [x0, y0] = await bp((k) => BlockParty.trayPoint(k), k);
  const [x1, y1] = await bp(([k, r, c]) => BlockParty.fingerFor(k, r, c), [k, r, c]);
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  for (let s = 1; s <= 8; s++) await page.mouse.move(x0 + ((x1 - x0) * s) / 8, y0 + ((y1 - y0) * s) / 8);
  await page.waitForTimeout(60);
  await page.mouse.up();
}
/** Put a known position on the board (cells filled with colour 3, gems by cell index) and a tray of shapes. */
const setBoard = (filled, tray, gems = {}) => bp(([filled, tray, gems]) => {
  const g = BlockParty.game;
  g.cells.fill(0); g.gems.fill(0);
  for (const i of filled) g.cells[i] = 3;
  for (const i in gems) g.gems[i] = gems[i];
  g.tray = tray.map((s) => (s == null ? null : { s, c: 2, g: [] }));
  g.status = "play"; g.prev = null;
  BlockParty.refresh();
}, [filled, tray, gems]);
const row = (r, except = []) => [...Array(8).keys()].filter((c) => !except.includes(c)).map((c) => r * 8 + c);
const ONE = 0, SQUARE = 9; // src/shapes.js

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForTimeout(400);

await check("the lobby shows the daily, two modes and Play", async () => {
  ok(await page.locator(".lob-daily").isVisible(), "daily card");
  ok((await page.locator(".lob-choice button").count()) === 2, "two modes");
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Play");
});

await check("Play starts a classic game with three pieces", async () => {
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => BlockParty.state === "play" && BlockParty.kind === "classic");
  ok(await bp(() => BlockParty.game.tray.every(Boolean)), "three pieces");
  ok(await page.locator("#tools").isVisible(), "tools");
});

await check("dragging a piece onto the board places it", async () => {
  await setBoard([], [SQUARE, ONE, ONE]);
  await drag(0, 3, 3);
  await idle();
  ok(await bp(() => BlockParty.game.cells[27] && BlockParty.game.cells[36] && BlockParty.game.tray[0] === null), "square at (3,3)");
  ok((await page.textContent("#hudScore")).trim() === "4", "score 4");
});

await check("a drop where it doesn't fit goes back to the tray", async () => {
  await drag(1, 3, 3);
  await idle();
  ok(await bp(() => BlockParty.game.tray[1] !== null && BlockParty.game.placed === 1), "still in the tray");
});

await check("completing a row clears it and scores", async () => {
  await setBoard([...row(5, [7]), 0], [ONE, ONE, ONE]);
  await drag(0, 5, 7);
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "block-party-clear.png") });
  await idle();
  ok(await bp(() => [40, 41, 42, 43, 44, 45, 46, 47].every((i) => !BlockParty.game.cells[i])), "row 5 empty");
  ok(await bp(() => BlockParty.game.score) >= 81, "points for the clear");
});

await check("Undo takes the piece back, for its price", async () => {
  const before = await bp(() => [BlockParty.coins, BlockParty.game.score]);
  await page.click("#undoBtn");
  await idle();
  const after = await bp(() => [BlockParty.coins, BlockParty.game.score, BlockParty.game.cells[47]]);
  ok(after[0] < before[0], "coins spent");
  ok(after[1] < before[1] && after[2] === 0, "the row is back as it was");
});

await check("Swap gives new pieces, for its price", async () => {
  await bp(() => { BlockParty.coins = 500; });
  const before = await bp(() => JSON.stringify(BlockParty.game.tray));
  await page.click("#swapBtn");
  await idle();
  ok(await bp(() => BlockParty.coins) < 500, "coins spent");
  ok(await bp((b) => JSON.stringify(BlockParty.game.tray) !== b, before), "a new tray");
});

await check("Bomb: tap it, tap a block, and the 3×3 around it goes", async () => {
  await setBoard([18, 19, 20, 26, 27, 28, 34, 35, 36, 63], [ONE, ONE, ONE]);
  const coins = await bp(() => BlockParty.coins);
  await page.click("#bombBtn");
  ok(await bp(() => BlockParty.bombArmed), "armed");
  const [x, y] = await bp(() => BlockParty.cellCenter(3, 3));
  await page.mouse.click(x, y);
  await idle();
  ok(await bp(() => BlockParty.game.filled()) === 1, "only the far block is left");
  ok(await bp(() => BlockParty.coins) < coins, "coins spent");
});

await check("leaving and coming back keeps the game, also after a reload", async () => {
  const score = await bp(() => BlockParty.game.score);
  await page.click(".gnav-back");
  await page.waitForFunction(() => BlockParty.state === "menu");
  ok((await page.textContent(".lob-play")).includes(String(score)), "the menu offers the game");
  await page.reload();
  await page.waitForTimeout(400);
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => BlockParty.state === "play");
  ok(await bp(() => BlockParty.game.score) === score, "same score");
  ok(await bp(() => BlockParty.game.filled()) === 1, "same board");
});

await check("stuck: no piece fits, the stuck card shows, End finishes the game", async () => {
  const all = [...Array(64).keys()].filter((i) => i !== 0 && i !== 63 && i !== 27);
  await setBoard(all, [SQUARE, null, null]);
  await bp(() => { BlockParty.game.check(); BlockParty.refresh(); });
  await page.waitForFunction(() => !document.getElementById("stuck").hidden);
  await page.screenshot({ path: join(OUT, "block-party-stuck.png") });
  await page.click("#endBtn");
  await page.waitForFunction(() => BlockParty.state === "over", null, { timeout: 5000 });
  ok(await page.locator("#result").isVisible(), "result");
  ok(await bp(() => BlockParty.save.run === null && BlockParty.save.best > 0), "run settled, best kept");
});

await check("a gem level: collect the gems, win with stars and coins, and the next level opens", async () => {
  await page.click("#resultAlt");
  await page.waitForFunction(() => BlockParty.state === "menu");
  await page.click('.lob-choice [role=radio]:nth-child(2)');
  ok(await page.locator(".lob-levels").isVisible(), "level grid");
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => BlockParty.state === "play" && BlockParty.kind === "level" && BlockParty.level === 1);
  ok((await page.locator(".goal").count()) >= 1, "gem goals in the HUD");
  await page.screenshot({ path: join(OUT, "block-party-level.png") });
  const coins = await bp(() => BlockParty.coins);
  // One gem left to find, in a row with one gap.
  await bp(() => {
    const g = BlockParty.game, type = g.goal.findIndex((x, k) => k && x);
    g.got = g.goal.map((x, k) => (k === type ? x - 1 : x));
    g.placed = 0;
  });
  const type = await bp(() => BlockParty.game.goal.findIndex((x, k) => k && x));
  await setBoard(row(4, [0]), [ONE, ONE, ONE], { 36: type });
  await drag(0, 4, 0);
  await page.waitForFunction(() => BlockParty.state === "over", null, { timeout: 6000 });
  ok((await page.locator("#resultStars svg.on").count()) === 3, "three stars");
  ok(await bp(() => BlockParty.coins) > coins, "coins paid");
  ok(await bp(() => BlockParty.save.level === 2 && BlockParty.save.stars[1] === 3), "level 2 open, stars saved");
  await page.screenshot({ path: join(OUT, "block-party-won.png") });
});

await check("the daily pays its stars", async () => {
  await bp(() => BlockParty.toMenu());
  await page.click(".lob-daily .lob-go");
  await page.waitForFunction(() => BlockParty.state === "play" && BlockParty.kind === "daily");
  const coins = await bp(() => BlockParty.coins);
  await bp(() => { const g = BlockParty.game; g.got = g.goal.slice(); g.status = "won"; BlockParty.finish(); });
  ok(await bp(() => BlockParty.coins) > coins, "paid");
  ok(await bp(() => BlockParty.save.daily.stars === 3), "stars kept");
  await bp(() => BlockParty.toMenu());
  ok(await page.locator(".lob-daily.done").isVisible(), "the daily card shows it's done");
});

if (problems.length) { failures++; console.log("✗ no errors in the page\n    " + problems.join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nAll Block Party end-to-end checks passed");
process.exit(failures ? 1 : 0);
