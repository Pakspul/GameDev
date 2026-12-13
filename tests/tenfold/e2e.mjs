#!/usr/bin/env node
// Tenfold end to end, in a headless phone-sized Chromium, through real taps where it matters: the lobby,
// tapping one column then another, Deal, a merge reaching a target, Undo and Clear with their prices,
// leaving and resuming a run (also after a reload), Honeycomb by dragging and by tapping, a run ending,
// the daily paying its stars, hold, hint, orders, levels, sprint, past days, and that none of those touch
// the run in progress. Serves dist/ (run `npm run build` first; `npm test` does it), or the source
// with --src.
//
//   node tests/tenfold/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/tenfold/index.html"))) { console.error(`No Tenfold in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/tenfold/index.html`;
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
const tf = (fn, arg) => page.evaluate(fn, arg);
const idle = () => page.waitForFunction(() => !Tenfold.busy);
async function tapStack(i) { const [x, y] = await tf((i) => Tenfold.stackPoint(i), i); await page.mouse.click(x, y); }
/** Put stacks on the board directly (a known position to test from), and show it. */
const setBoard = (stacks, extra = {}) => tf(([stacks, extra]) => {
  const g = Tenfold.game;
  g.stacks = g.stacks.map((_, i) => (stacks[i] || []).slice());
  g.ice = [];
  Object.assign(g, extra);
  g.prev = null;
  Tenfold.renderer.sync();
  Tenfold.renderer.draw(performance.now() / 1000, {});
}, [stacks, extra]);

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForTimeout(400);

await check("the lobby shows the daily, two variants and Play", async () => {
  ok(await page.locator(".lob-daily").isVisible(), "daily card");
  ok((await page.locator(".lob-choice button").count()) === 2, "two variants");
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Play");
});

await check("Play starts a Chips run with seven open columns", async () => {
  await page.locator(".lob-play .lob-go").click();
  ok((await tf(() => Tenfold.state)) === "play", "playing");
  ok((await tf(() => Tenfold.game.variant)) === "chips", "chips");
  ok((await tf(() => Tenfold.game.open.filter(Boolean).length)) === 7, "seven open");
  await page.waitForTimeout(300);
});

await check("tap a column, then another: the top chips move", async () => {
  await setBoard({ 4: [1, 2, 2], 5: [2], 6: [3] });
  await tapStack(4);
  ok((await tf(() => Tenfold.sel)) === 4, "picked up");
  await tapStack(5);
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[5])) === "[2,2,2]", "moved onto the 2");
  ok(JSON.stringify(await tf(() => Tenfold.renderer.d.stacks[5])) === "[2,2,2]", "and drawn there");
});

await check("onto a different number: that column is picked up instead", async () => {
  await tapStack(4);
  await tapStack(6);
  ok((await tf(() => Tenfold.sel)) === 6, "the 3s are picked up");
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[6])) === "[3]", "nothing moved");
  await tapStack(6);
  ok((await tf(() => Tenfold.sel)) === -1, "a second tap puts it down");
});

await check("Deal puts chips on the board", async () => {
  const before = await tf(() => Tenfold.game.count());
  await page.locator("#dealBtn").click();
  await idle();
  ok((await tf(() => Tenfold.game.count())) > before, "more chips");
});

await check("ten of a kind merge, reach a target and open a column", async () => {
  await setBoard({ 4: [5, 5, 5, 5, 5, 5, 5, 5, 5], 5: [5] }, { high: 5 });
  await tapStack(5); await tapStack(4);
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[4])) === "[6]", "merged into a 6");
  ok((await tf(() => Tenfold.game.high)) === 6, "6 is the highest");
  ok(await tf(() => Tenfold.game.open[7]), "the column for 6 opened");
  ok(await tf(() => Tenfold.renderer.d.open[7]), "and it's drawn open");
  ok((await page.locator("#road .now .tok").textContent()) === "6", "the road starts at 6");
});

await check("Undo costs sparks and takes back the last move", async () => {
  await tf(() => { Tenfold.sparks = 500; });
  await setBoard({ 4: [1, 1], 5: [1] });
  await tapStack(4); await tapStack(5);
  await idle();
  const cost = Number((await page.locator("#undoCost").textContent()).trim());
  await page.locator("#undoBtn").click();
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[5])) === "[1]", "back as it was");
  ok((await tf(() => Tenfold.sparks)) === 500 - cost, `paid ${cost}`);
  ok(await page.locator("#undoBtn").isDisabled(), "one step only");
});

await check("Clear takes the top run off the stack you tap", async () => {
  await setBoard({ 4: [1, 3, 3, 3] });
  await page.locator("#clearBtn").click();
  ok(await tf(() => Tenfold.clearArmed), "armed");
  await tapStack(4);
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[4])) === "[1]", "the 3s are gone");
});

await check("leaving keeps the run: Resume in the lobby, also after a reload", async () => {
  const state = await tf(() => JSON.stringify(Tenfold.game.stacks));
  await page.locator("#hud .gnav-btn").first().click();
  ok((await tf(() => Tenfold.state)) === "menu", "in the menu");
  ok(await page.getByRole("button", { name: /Resume/ }).first().isVisible(), "Resume shown");
  await page.reload();
  await page.waitForTimeout(400);
  await page.locator(".lob-play .lob-go").click();
  ok((await tf(() => JSON.stringify(Tenfold.game.stacks))) === state, "the same board");
});

await check("Honeycomb: drag a stack onto a free cell", async () => {
  await page.locator("#hud .gnav-btn").first().click();
  await page.locator(".lob-choice button").nth(1).click();
  await page.locator(".lob-play .lob-go").click();
  ok((await tf(() => Tenfold.game.variant)) === "hive", "honeycomb");
  await page.waitForTimeout(500);
  const free = await tf(() => Tenfold.game.freeCells()[0]);
  const stack = await tf(() => Tenfold.game.tray[0].slice());
  const [tx, ty] = await tf(() => Tenfold.trayPoint(0));
  const [cx, cy] = await tf((i) => Tenfold.stackPoint(i), free);
  const lift = await tf(() => Tenfold.renderer.hex.size * 0.9); // the dragged stack floats above the finger
  await page.mouse.move(tx, ty); await page.mouse.down();
  await page.mouse.move((tx + cx) / 2, (ty + cy) / 2 + lift, { steps: 4 });
  await page.mouse.move(cx, cy + lift, { steps: 4 });
  await page.mouse.up();
  await idle();
  ok((await tf(() => Tenfold.game.tray[0])) === null, "the stack left the tray");
  const placed = await tf((i) => Tenfold.game.stacks[i].length, free);
  ok(placed > 0 || (await tf(() => Tenfold.game.count())) > 0, "it landed on the board");
  void stack;
});

await check("Honeycomb: tap a stack, then a cell; touching tops gather and merge", async () => {
  await setBoard({}, { high: 4 });
  await tf(() => { const g = Tenfold.game; const c = 18, n = g.neighbours[c][0]; g.stacks[n] = Array(9).fill(2); g.tray = [[2], [1], [1]]; Tenfold.renderer.sync(); window.__c = c; });
  const [tx, ty] = await tf(() => Tenfold.trayPoint(0));
  await page.mouse.click(tx, ty);
  ok((await tf(() => Tenfold.selTray)) === 0, "picked");
  const [cx, cy] = await tf(() => Tenfold.stackPoint(window.__c));
  await page.mouse.click(cx, cy);
  await idle();
  ok((await tf(() => Tenfold.game.count())) === 1, "ten 2s became one 3");
  ok(await tf(() => Tenfold.game.stacks.some((s) => s.length === 1 && s[0] === 3)), "the 3 is on the board");
});

await check("a run ends when there's no room: the result screen, and New run", async () => {
  await tf(() => { const g = Tenfold.game; const last = g.freeCells()[0]; g.stacks = g.stacks.map((_, i) => (!g.open[i] || i === last ? [] : [10 + (i % 2)])); g.tray = [[1], null, null]; Tenfold.renderer.sync(); window.__last = last; });
  const [tx, ty] = await tf(() => Tenfold.trayPoint(0));
  await page.mouse.click(tx, ty);
  const [cx, cy] = await tf(() => Tenfold.stackPoint(window.__last));
  await page.mouse.click(cx, cy);
  await page.waitForFunction(() => Tenfold.state === "over");
  ok(await page.locator("#result").isVisible(), "result shown");
  ok((await tf(() => Tenfold.save.runs.hive)) === null, "the finished run is no longer kept");
  await page.locator("#resultMain").click();
  ok((await tf(() => Tenfold.state)) === "play" && (await tf(() => Tenfold.game.status)) === "play", "a new run");
});

await check("the daily: reaching the goal gives three stars and pays", async () => {
  await page.locator("#hud .gnav-btn").first().click();
  await page.locator(".lob-choice button").nth(0).click();
  await page.locator(".lob-daily .lob-go").click();
  ok((await tf(() => Tenfold.kind)) === "daily", "daily");
  const goal = await tf(() => Tenfold.game.goal);
  const before = await tf(() => Tenfold.sparks);
  await setBoard({ 4: Array(9).fill(goal - 1), 5: [goal - 1] }, { high: goal - 1 });
  await tapStack(5); await tapStack(4);
  await page.waitForFunction(() => Tenfold.state === "over");
  ok((await page.locator("#resultStars svg.on").count()) === 3, "three stars");
  ok((await tf(() => Tenfold.sparks)) > before, "sparks paid");
  ok((await tf(() => Tenfold.save.daily.chips.stars)) === 3, "saved");
});

const toMenu = () => tf(() => Tenfold.toMenu());
const tab = (name) => page.getByRole("tab", { name, exact: true }).click();

await check("hold: park the top chips, then put them down elsewhere", async () => {
  await toMenu();
  await tf(() => Tenfold.start("run", "chips", true));
  await setBoard({ 4: [1, 2, 2], 5: [3] });
  await tapStack(4);
  await page.locator("#holdBtn").click();
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.held)) === "[2,2]", "parked");
  await page.locator("#holdBtn").click();
  await tapStack(6);
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[6])) === "[2,2]", "put down");
  ok((await tf(() => Tenfold.game.held.length)) === 0, "pocket empty");
});

await check("hint: costs sparks and shows a move, once", async () => {
  await tf(() => { Tenfold.sparks = 500; });
  await setBoard({ 4: [1, 1, 1], 5: [1, 1, 1, 1] });
  await page.locator("#hintBtn").click();
  const paid = 500 - (await tf(() => Tenfold.sparks));
  ok(paid > 0, "paid");
  ok(Array.isArray(await tf(() => Tenfold.hinted)), "a move is shown");
  await page.locator("#hintBtn").click();
  ok((await tf(() => Tenfold.sparks)) === 500 - paid, "not charged twice for the same hint");
});

await check("an order: hand it in for sparks", async () => {
  await setBoard({ 4: [1, 2, 2, 2, 2, 2] }, { order: { v: 2, n: 5 } });
  await tf(() => { Tenfold.sparks = 100; });
  await page.locator("#orderBtn").click();
  await idle();
  ok(JSON.stringify(await tf(() => Tenfold.game.stacks[4])) === "[1]", "the chips are gone");
  ok((await tf(() => Tenfold.sparks)) > 100, "paid");
});

await check("prices start over at a new highest number", async () => {
  await tf(() => { Tenfold.sparks = 900; });
  await setBoard({ 4: [1, 1], 5: [1] }, { high: 4 });
  await tapStack(4); await tapStack(5); await idle();
  const first = Number((await page.locator("#undoCost").textContent()).trim());
  await page.locator("#undoBtn").click(); await idle();
  ok(Number((await page.locator("#undoCost").textContent()).trim()) === 2 * first, "dearer the second time");
  await setBoard({ 4: Array(9).fill(4), 5: [4] }, { high: 4 });
  await tapStack(5); await tapStack(4); await idle();
  ok(!(await tf(() => Tenfold.used.undo)), "counted from the start again");
});

let run = "";
await check("New run asks first", async () => {
  run = await tf(() => JSON.stringify(Tenfold.game.stacks));
  await toMenu();
  await tab("Run");
  await page.getByRole("button", { name: "New run" }).click();
  ok(await page.locator("#confirm").isVisible(), "asked");
  await page.locator("#confirmNo").click();
  ok((await tf(() => Tenfold.state)) === "menu", "nothing happened");
});

await check("a level: clear it, earn stars and sparks, the next one opens", async () => {
  await tab("Levels");
  await page.locator(".lob-play .lob-go").click();
  ok((await tf(() => Tenfold.kind)) === "level" && (await tf(() => Tenfold.ref)) === 1, "level 1");
  const goal = await tf(() => Tenfold.game.goal);
  const before = await tf(() => Tenfold.sparks);
  await setBoard({ 4: Array(9).fill(goal - 1), 5: [goal - 1] }, { high: goal - 1 });
  await tapStack(5); await tapStack(4);
  await page.waitForFunction(() => Tenfold.state === "over");
  ok((await page.locator("#resultStars svg.on").count()) === 3, "three stars");
  ok((await tf(() => Tenfold.sparks)) >= before + 20, "paid like an Easy level");
  await page.locator("#resultMain").click();
  ok((await tf(() => Tenfold.ref)) === 2, "on to level 2");
  await toMenu();
  ok((await page.locator(".lob-lvl .lob-stars").count()) === 1, "level 1 shows its stars");
});

await check("a sprint: deals run out, Finish pays by score", async () => {
  await tab("Sprint");
  await page.locator(".lob-play .lob-go").click();
  ok(await page.locator("#undoBtn").isHidden(), "no help in a sprint");
  await tf(() => { Tenfold.game.left = 0; Tenfold.game.score = 700; Tenfold.holdTap(); Tenfold.holdTap(); });
  const before = await tf(() => Tenfold.sparks);
  await page.locator("#dealBtn").click();
  await page.waitForFunction(() => Tenfold.state === "over");
  ok((await tf(() => Tenfold.sparks)) >= before + 20, "paid");
  await page.locator("#resultAlt").click();
});

await check("a past day pays once", async () => {
  await tab("Past days");
  await page.locator(".lob-lvl").first().click();
  ok((await tf(() => Tenfold.kind)) === "past", "a past day");
  const goal = await tf(() => Tenfold.game.goal);
  const before = await tf(() => Tenfold.sparks);
  await setBoard({ 4: Array(9).fill(goal - 1), 5: [goal - 1] }, { high: goal - 1 });
  await tapStack(5); await tapStack(4);
  await page.waitForFunction(() => Tenfold.state === "over");
  ok((await tf(() => Tenfold.sparks)) >= before + 60, "paid like a Hard level");
  const date = await tf(() => Tenfold.ref);
  ok((await tf((d) => Tenfold.save.daily.chips.history[d], date)) === 3, "remembered");
  await page.locator("#resultMain").click();
});

await check("none of that touched the run", async () => {
  await tab("Run");
  await page.locator(".lob-play .lob-go").click();
  ok((await tf(() => JSON.stringify(Tenfold.game.stacks))) === run, "the same board");
});

await check("a mission pays when it is done", async () => {
  await tf(() => { Tenfold.save.missions = { open: [{ k: 0, have: 9 }], next: 1 }; Tenfold.sparks = 100; });
  await setBoard({ 4: Array(9).fill(2), 5: [2] });
  await tapStack(5); await tapStack(4); await idle();
  ok((await tf(() => Tenfold.sparks)) > 100, "paid");
  ok((await tf(() => Tenfold.save.missions.open.length)) === 3, "replaced");
});

await check("what's drawn always matched the game (no catch-up needed)", async () => {
  ok(!(await tf(() => Tenfold.renderer.resyncs)), "renderer had to resync");
});

await page.screenshot({ path: join(OUT, "tenfold-e2e.png") });
if (problems.length) { failures++; console.log("✗ no errors on the page\n    " + problems.join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nall passed");
process.exit(failures ? 1 : 0);
