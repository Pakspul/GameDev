#!/usr/bin/env node
// Lasso end to end, in a headless phone-sized Chromium, through real drags: the lobby, a line through a
// pair clearing it, a line that isn't a move doing nothing, closing a loop round a firefly and catching it,
// leaving and resuming (also after a reload), a level won with stars and the next level opened, running
// out of moves, and the daily. Serves dist/ (run `npm run build` first; `npm test` does it), or the
// source with --src.
//
//   node tests/lasso/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/lasso/index.html"))) { console.error(`No Lasso in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/lasso/index.html`;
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
const idle = () => page.waitForFunction(() => !Lasso.busy, null, { timeout: 8000 });
const C = 7, at = (r, c) => r * C + c;
/** Drag a finger through dots (indices) in order, as a person would. */
async function line(dots) {
  const pts = [];
  for (const i of dots) pts.push(await ev((i) => Lasso.dotPoint(i), i));
  await page.mouse.move(pts[0][0], pts[0][1]);
  await page.mouse.down();
  for (let k = 1; k < pts.length; k++) for (let s = 1; s <= 4; s++)
    await page.mouse.move(pts[k - 1][0] + ((pts[k][0] - pts[k - 1][0]) * s) / 4, pts[k - 1][1] + ((pts[k][1] - pts[k - 1][1]) * s) / 4);
  await page.waitForTimeout(40);
  await page.mouse.up();
}
// A board where no two neighbours are alike, except the dots set to 4; fireflies at [r, c] gaps.
const PLAIN = ["1231231", "2312312", "3123123", "1231231", "2312312", "3123123", "1231231"];
const stage = (fours, flies = [], extra = {}) => ev(([fours, flies, extra, PLAIN]) => {
  const g = Lasso.game;
  PLAIN.forEach((s, r) => [...s].forEach((ch, c) => { g.cells[r * 7 + c] = +ch; }));
  for (const [r, c] of fours) g.cells[r * 7 + c] = 4;
  g.flies.fill(0);
  for (const [r, c] of flies) g.flies[r * 6 + c] = 1;
  Object.assign(g, extra);
  Lasso.refresh();
}, [fours, flies, extra, PLAIN]);

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForFunction(() => window.Lasso && Lasso.state === "menu");

await check("the lobby shows the daily, level 1 and the level grid", async () => {
  ok(await page.isVisible("#menu"), "menu not shown");
  ok(await page.locator(".lob-play .lob-go").count() === 1, "no play button");
  ok(await page.locator(".lob-daily").count() === 1, "no daily");
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => Lasso.state === "play" && Lasso.level === 1);
  ok(await page.isVisible("#hud"), "no HUD");
});

await check("a line through a pair clears it; a line that isn't a move does nothing", async () => {
  await stage([[6, 0], [6, 1]], [], { goal: [0, 0, 0, 0, 99, 0], limit: 30 });
  await line([at(6, 0), at(6, 1)]);
  await idle();
  const g = await ev(() => ({ moves: Lasso.game.moves, got: Lasso.game.got[4] }));
  ok(g.moves === 1 && g.got === 2, "pair not cleared: " + JSON.stringify(g));
  ok((await page.textContent("#hudMoves")).trim() === "29", "moves left not shown");
  await stage([[6, 0]], []);
  await line([at(6, 0), at(6, 1)]);
  await idle();
  ok(await ev(() => Lasso.game.moves) === 1, "a line through two colours counted as a move");
});

await check("closing a loop round a firefly catches it and lassoes the dot inside", async () => {
  const ring = [[1, 1], [1, 2], [1, 3], [2, 3], [3, 3], [3, 2], [3, 1], [2, 1]];
  await stage(ring, [[1, 1], [5, 5]], { goalFlies: 3, caught: 0, moves: 0, got: [0, 0, 0, 0, 0, 0] });
  const inside = await ev(() => Lasso.game.cells[2 * 7 + 2]);
  await line([...ring.map(([r, c]) => at(r, c)), at(1, 1)]);
  await page.waitForFunction(() => Lasso.game.caught === 1);
  await idle();
  const g = await ev(() => ({ got: Lasso.game.got, moves: Lasso.game.moves }));
  ok(g.moves === 1 && g.got[4] === 8 && g.got[inside] === 1, "loop result: " + JSON.stringify(g));
  ok((await page.textContent('.goal[data-t="flies"] .left')).trim() === "2", "firefly counter not updated");
  await page.screenshot({ path: join(OUT, "lasso-e2e-loop.png") });
});

await check("leaving and coming back carries on, also after a reload", async () => {
  const before = await ev(() => JSON.stringify(Lasso.game.toJSON()));
  await page.click(".gnav-back");
  await page.waitForFunction(() => Lasso.state === "menu");
  ok(/Resume|Verder/.test(await page.textContent(".lob-play .lob-go")), "no resume in the lobby");
  await page.reload();
  await page.waitForFunction(() => window.Lasso && Lasso.state === "menu");
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => Lasso.state === "play");
  ok(await ev(() => JSON.stringify(Lasso.game.toJSON())) === before, "the game changed");
});

await check("collecting the last dots wins the level with stars, and opens the next", async () => {
  await stage([[6, 0], [6, 1], [6, 2]], [], { goal: [0, 0, 0, 0, 3, 0], goalFlies: 0, moves: 0, got: [0, 0, 0, 0, 0, 0], caught: 0 });
  await line([at(6, 0), at(6, 1), at(6, 2)]);
  await page.waitForFunction(() => Lasso.state === "over", null, { timeout: 8000 });
  ok(await page.locator("#resultStars svg.on").count() === 3, "not three stars");
  ok(await ev(() => Lasso.save.stars[1] === 3 && Lasso.save.level === 2), "stars or next level not saved");
  await page.click("#resultMain");
  await page.waitForFunction(() => Lasso.state === "play" && Lasso.level === 2);
});

await check("running out of moves loses, and Try again starts over", async () => {
  await stage([[6, 0], [6, 1]], [], { goal: [0, 0, 0, 0, 50, 0], limit: 1, moves: 0 });
  await line([at(6, 0), at(6, 1)]);
  await page.waitForFunction(() => Lasso.state === "over", null, { timeout: 8000 });
  ok(/Out of moves|Geen zetten/.test(await page.textContent("#resultTitle")), "no lost screen");
  await page.click("#resultMain");
  await page.waitForFunction(() => Lasso.state === "play" && Lasso.game.moves === 0);
});

await check("the daily plays and keeps today's stars", async () => {
  await page.click(".gnav-back");
  await page.waitForFunction(() => Lasso.state === "menu");
  await page.click(".lob-daily button");
  await page.waitForFunction(() => Lasso.state === "play" && Lasso.kind === "daily");
  await stage([[6, 0], [6, 1]], [], { goal: [0, 0, 0, 0, 2, 0], goalFlies: 0, moves: 0, got: [0, 0, 0, 0, 0, 0], caught: 0 });
  await line([at(6, 0), at(6, 1)]);
  await page.waitForFunction(() => Lasso.state === "over", null, { timeout: 8000 });
  ok(await ev(() => Lasso.save.daily.stars === 3 && Lasso.save.daily.streak === 1), "daily not saved");
  await page.screenshot({ path: join(OUT, "lasso-e2e-daily.png") });
});

await check("no errors on the page", async () => { ok(!problems.length, problems.join("; ")); });

await browser.close();
server.close();
console.log(failures ? `\n${failures} check(s) failed.` : "\nLasso e2e OK");
process.exit(failures ? 1 : 0);
