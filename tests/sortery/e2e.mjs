#!/usr/bin/env node
// Sortery end to end, in a headless phone-sized Chromium, through real taps:
//   the hub card's way in (games/sortery/index.html) opens the variant played last, Nuts & Bolts for a
//   new player; the variant switch in each lobby opens the other variant; a Water level won by tapping
//   the solver's moves, with its stars, drops and unlocked next level; undo pours back; a hint costs
//   drops and picks up a bottle; a vial is added; murky layers clear when they reach the top; back
//   from the lab leaves for the hub. Nuts & Bolts itself is covered by tests/smoke.mjs and by the
//   level fingerprints in rules.test.mjs.
// Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/sortery/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/sortery/water/index.html"))) { console.error(`No Sortery in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/`;
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const ctx = await browser.newContext({ ...devices["Pixel 7"] });
const page = await ctx.newPage();
page.setDefaultTimeout(10000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });
page.on("response", (r) => { if (r.status() >= 400) problems.push(`HTTP ${r.status()}: ${r.url()}`); });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const ev = (fn, arg) => page.evaluate(fn, arg);
const ready = () => page.waitForFunction(() => window.WaterGame && WaterGame.state() && !WaterGame.loading());
const drops = () => ev(() => Number(document.getElementById("dropCount").textContent)); // the balance on screen
async function tapBottle(i) {
  const [x, y] = await ev((i) => WaterGame.point(i), i);
  await page.touchscreen.tap(x, y);
  await page.waitForTimeout(40);
}
/** The solver's moves from the current position. Play them in order: solving again after every move
 *  can go back and forth. */
const solution = () => ev(() => {
  const M = WaterGame.state(), r = SortCore().solve(M.tubes, M.caps, M.counts, 200000, M.keys);
  return r.solved ? r.moves : null;
});
async function playMove(mv) {
  if (!mv) { const s = await solution(); mv = s && s[0]; }
  ok(mv, "the solver finds a way from here");
  const before = await ev(() => WaterGame.state().history.length);
  await tapBottle(mv.from);
  ok(await ev(() => WaterGame.selected()) === mv.from, `tapping bottle ${mv.from} picks it up`);
  await tapBottle(mv.to);
  ok(await ev(() => WaterGame.state().history.length) === before + 1, `tapping bottle ${mv.to} pours into it`);
  return mv;
}

await check("the hub's Sortery card opens Nuts & Bolts for a new player", async () => {
  await page.goto(base + "games/sortery/index.html");
  await page.waitForURL(/nuts-and-bolts\/index\.html/);
  await page.waitForSelector(".lob-choice");
  const on = await page.$eval('.lob-choice [aria-checked="true"]', (b) => b.textContent);
  ok(/Nuts & Bolts/.test(on), `the variant switch shows Nuts & Bolts as chosen, not "${on}"`);
});

await check("choosing Water in Nuts & Bolts' workshop opens Water's lab", async () => {
  await page.click('.lob-choice [role=radio]:has-text("Water")');
  await page.waitForURL(/water\/index\.html/);
  await ready();
  ok(await page.isVisible("#menu"), "the lab is open");
  await page.screenshot({ path: join(OUT, "sortery-water-lab.png") });
});

await check("a Water level is won by tapping, pays drops and unlocks the next level", async () => {
  await page.click(".lob-play .lob-go");
  await ready();
  ok(await page.isHidden("#menu"), "Play closes the lab");
  const start = await drops();
  const st = await ev(() => { const M = WaterGame.state(); return { level: M.level, diff: M.diff, par: M.par }; });
  ok(st.level === 1 && st.diff === "easy", "a new player starts on Easy level 1");
  const moves = await solution();
  ok(moves && moves.length <= st.par, "the solver's way fits within par");
  for (const mv of moves) await playMove(mv);
  ok(await ev(() => WaterGame.solved()), "the level is solved");
  await page.waitForSelector("#win:not([hidden])", { timeout: 6000 });
  await page.waitForTimeout(900); // the stars pop in
  await page.screenshot({ path: join(OUT, "sortery-water-win.png") });
  const stars = await page.$$eval("#winStars .on", (s) => s.length);
  ok(stars === 3, `3 stars for a solve within par without help, got ${stars}`);
  ok(await drops() === start + 24, `a 3-star Easy clear pays 24 drops (had ${start}, now ${await drops()})`);
  ok(await ev(() => JSON.parse(localStorage.getItem("sortery.water:progress")).easy) === 2, "level 2 is unlocked");
});

await check("next level, a pour, and undo pours it back", async () => {
  await page.click("#nextBtn");
  await page.waitForFunction(() => WaterGame.state() && WaterGame.state().level === 2 && !WaterGame.loading());
  const before = await ev(() => JSON.stringify(WaterGame.state().tubes));
  await playMove();
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(OUT, "sortery-water-pour.png") });
  await page.click("#undoBtn");
  ok(await ev(() => JSON.stringify(WaterGame.state().tubes)) === before, "undo puts every layer back");
  ok(await ev(() => WaterGame.state().history.length) === 0, "and the move count goes back to 0");
});

await check("a hint costs drops and picks up the bottle to pour from", async () => {
  await ev(() => WaterGame.finish());
  const start = await drops();
  await page.click("#hintBtn");
  await page.waitForFunction(() => WaterGame.state().hints === 1);
  ok(await drops() === start - 12, "a hint on Easy costs 12 drops");
  ok(await ev(() => WaterGame.selected()) >= 0, "a bottle is picked up");
});

await check("a vial is added, once per level", async () => {
  const n = await ev(() => WaterGame.state().tubes.length), start = await drops();
  await page.click("#spareBtn");
  ok(await ev(() => WaterGame.state().tubes.length) === n + 1, "one more bottle");
  ok(await ev((n) => WaterGame.state().caps[n], n) === 1, "that holds one layer");
  ok(await drops() === start - 50, "for 50 drops on Easy");
  ok(await page.isDisabled("#spareBtn"), "and no second one");
});

await check("murky layers stay hidden until they reach the top", async () => {
  await ev(() => {
    localStorage.setItem("sortery.water:progress", JSON.stringify({ easy: 5, medium: 1, hard: 1, expert: 1 }));
    localStorage.setItem("sortery.water:current", JSON.stringify({ mode: "level", diff: "easy", level: 5 }));
  });
  await page.reload();
  await ready();
  await page.keyboard.press("Escape");
  ok(await ev(() => WaterGame.state().type) === "murky", "Easy level 5 is murky");
  ok(await ev(() => WaterGame.state().hid.every((h, i) => h.every((x, k) => x === (k < WaterGame.state().tubes[i].length - 1)))), "only the top layers show");
  const mv = await playMove();
  ok(await ev((i) => { const M = WaterGame.state(), t = M.tubes[i]; return !t.length || !M.hid[i][t.length - 1]; }, mv.from), "the new top of the bottle poured from shows its colour");
  await page.waitForTimeout(900);
  await page.screenshot({ path: join(OUT, "sortery-water-murky.png") });
});

await check("back from the lab goes to the hub, and the hub's card then opens Water", async () => {
  await page.keyboard.press("m");
  await page.click(".gnav-back");
  await page.waitForURL((u) => u.pathname.endsWith("/index.html") && !u.pathname.includes("/games/"));
  await page.goto(base + "games/sortery/index.html");
  await page.waitForURL(/water\/index\.html/);
  await ready();
});

if (problems.length) { failures++; console.log("✗ no errors\n    " + [...new Set(problems)].join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} Sortery check(s) failed.` : "\nSortery OK.");
process.exit(failures ? 1 : 0);
