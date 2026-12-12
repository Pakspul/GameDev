#!/usr/bin/env node
// Patience Parlour end to end, in a headless phone-sized Chromium, through real taps and drags: the lobby,
// a Klondike deal (draw, a drag that fits and one that doesn't, a tap sending an ace home, undo, a hint),
// leaving and resuming after a reload, the stuck card, Finish and a win with its result and stats, every
// other game starting and taking a move (Spider's deal, a Pyramid pair, a TriPeaks card), a Pyramid lost,
// the daily, and the table colour. Serves dist/ (run `npm run build` first; `npm test` does it), or the
// source with --src.
//
//   node tests/patience-parlour/e2e.mjs [--src]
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
if (!existsSync(join(DIR, "games/patience-parlour/index.html"))) { console.error(`No Patience Parlour in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/patience-parlour/index.html`;
const browser = await chromium.launch();
const ctx = await browser.newContext({ ...devices["Pixel 7"] });
const page = await ctx.newPage();
page.setDefaultTimeout(8000);
const problems = [];
page.on("pageerror", (e) => problems.push("JS error: " + e.message + " " + (e.stack || "").split("\n")[1]));
page.on("console", (m) => { if (m.type() === "error") problems.push("console.error: " + m.text()); });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const pp = (fn, arg) => page.evaluate(fn, arg);
const idle = () => page.waitForFunction(() => !Patience.busy, null, { timeout: 8000 });
const C = (r, su) => su * 13 + r - 1; // src/cards.js card(): C(7, 0) is the seven of spades
const SP = 0, HE = 1, DI = 2, CL = 3;
async function tapCard(pile, i = 0) {
  const [x, y] = await pp(([p, i]) => Patience.point(p, i), [pile, i]);
  await page.mouse.click(x, y);
}
async function dragCard(pile, i, to, j = 0) {
  const [x0, y0] = await pp(([p, i]) => Patience.point(p, i), [pile, i]);
  const [x1, y1] = await pp(([p, j]) => Patience.point(p, j), [to, j]);
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  for (let s = 1; s <= 10; s++) await page.mouse.move(x0 + ((x1 - x0) * s) / 10, y0 + ((y1 - y0) * s) / 10);
  await page.waitForTimeout(50);
  await page.mouse.up();
}
/** Pyramid and TriPeaks: put cards in places ("p21", or "w" for the waste's top), swapping them with wherever they were. */
const put = (where) => pp((where) => {
  const s = Patience.table.s;
  const lists = [s.p, s.s, s.w];
  for (const [place, c] of Object.entries(where)) {
    const [arr, i] = place === "w" ? [s.w, s.w.length - 1] : [s.p, +place.slice(1)];
    for (const L of lists) { const j = L.indexOf(c); if (j >= 0) { L[j] = arr[i]; break; } }
    arr[i] = c;
  }
  Patience.refresh();
}, where);
/** Put a known Klondike position on the table. */
const setKlondike = (t, d, extra = {}) => pp(([t, d, extra]) => {
  const s = Patience.table.s;
  s.t = t; s.d = d; s.s = extra.s || []; s.w = extra.w || []; s.f = extra.f || [0, 0, 0, 0];
  Patience.refresh();
}, [t, d, extra]);

await page.goto(base);
await page.evaluate(() => localStorage.clear());
await page.reload();
await page.waitForTimeout(500);

await check("the lobby shows the daily, five games, Klondike's rules and Play", async () => {
  ok(await page.locator(".lob-daily").isVisible(), "daily card");
  ok((await page.locator(".lob-tabs .lob-tab").count()) === 5, "five games");
  ok((await page.locator(".lob-choice button").count()) === 2, "draw 1 or 3");
  ok(await page.locator(".lob-play .lob-go").isVisible(), "Play");
  await page.screenshot({ path: join(OUT, "patience-lobby.png") });
});

await check("Play deals Klondike: 28 cards in seven columns, 24 in the stock", async () => {
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => Patience.state === "play" && Patience.table && Patience.table.v === "klondike");
  ok(await pp(() => Patience.table.s.t.flat().length === 28 && Patience.table.s.s.length === 24), "the deal");
  ok(await page.locator("#tools").isVisible(), "tools");
  await idle();
  await page.screenshot({ path: join(OUT, "patience-klondike.png") });
});

await check("tapping the stock draws a card", async () => {
  await tapCard("s");
  await idle();
  ok(await pp(() => Patience.table.s.w.length === 1 && Patience.table.moves === 1), "one card on the waste");
  ok((await page.textContent("#hudMoves")).includes("1"), "the HUD counts it");
});

await check("dragging a card onto one a colour apart and one higher moves it; a wrong drop goes back", async () => {
  await setKlondike([[C(8, HE)], [C(7, SP)], [C(7, DI)], [], [], [], []], [0, 0, 0, 0, 0, 0, 0]);
  await dragCard("t2", 0, "t0", 0);
  await idle();
  ok(await pp(() => Patience.table.s.t[2].length === 1), "red on red stays");
  await dragCard("t1", 0, "t0", 0);
  await idle();
  ok(await pp(() => JSON.stringify(Patience.table.s.t[0]) === JSON.stringify([20, 6])), "7♠ on 8♥");
});

await check("tapping an ace sends it home; Undo takes it back", async () => {
  await setKlondike([[C(1, CL)], [], [], [], [], [], []], [0, 0, 0, 0, 0, 0, 0]);
  await tapCard("t0", 0);
  await idle();
  ok(await pp(() => Patience.table.s.f[3] === 1), "on its foundation");
  await page.click("#undoBtn");
  await idle();
  ok(await pp(() => Patience.table.s.f[3] === 0 && Patience.table.s.t[0].length === 1), "back in its column");
});

await check("Hint shows a move", async () => {
  await pp(() => Patience.start("deal", { fresh: true }));
  await idle();
  await page.click("#hintBtn");
  ok(await pp(() => !!Patience.renderer.hint), "a hint is shown");
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(OUT, "patience-hint.png") });
});

await check("leaving and coming back keeps the deal, also after a reload", async () => {
  await tapCard("s");
  await tapCard("s");
  await idle();
  const [n, moves, waste] = await pp(() => [Patience.table.n, Patience.table.moves, JSON.stringify(Patience.table.s.w)]);
  await page.click(".gnav-back");
  await page.waitForFunction(() => Patience.state === "menu");
  ok((await page.textContent(".lob-play")).includes(String(n)), "the menu offers the deal");
  await page.reload();
  await page.waitForTimeout(500);
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => Patience.state === "play");
  ok(await pp(([n, m, w]) => Patience.table.n === n && Patience.table.moves === m && JSON.stringify(Patience.table.s.w) === w, [n, moves, waste]), "same deal, moves and waste");
});

await check("no useful move left: the stuck card offers a new deal", async () => {
  await setKlondike([[C(5, HE)], [C(5, DI)], [], [], [], [], []], [0, 0, 0, 0, 0, 0, 0], { s: [], w: [C(9, HE)] });
  await idle();
  await page.waitForFunction(() => !document.getElementById("stuck").hidden);
  await page.screenshot({ path: join(OUT, "patience-stuck.png") });
});

await check("Finish sends every card home and wins: the result and the stats", async () => {
  const t = [[C(13, SP), C(12, HE)], [C(13, HE), C(12, SP)], [C(13, DI)], [C(13, CL), C(12, DI)], [C(12, CL)], [], []];
  await setKlondike(t, [0, 0, 0, 0, 0, 0, 0], { f: [11, 11, 11, 11] });
  await idle();
  ok(await page.locator("#finishBtn").isVisible(), "Finish offered");
  await page.click("#finishBtn");
  await page.waitForFunction(() => Patience.table.won, null, { timeout: 6000 });
  await page.waitForTimeout(900);
  await page.screenshot({ path: join(OUT, "patience-won.png") });
  await page.waitForFunction(() => Patience.state === "over", null, { timeout: 6000 });
  ok((await page.textContent("#resultTitle")).length > 0, "a result");
  ok(await pp(() => Patience.save.stats["klondike-1"].won === 1), "a win counted");
  ok(await pp(() => !Patience.save.runs["klondike-1"]), "no deal left in progress");
});

for (const [v, take] of [
  ["freecell", async () => {
    const t0 = await pp(() => Patience.table.moves);
    const m = await pp(() => { const V = Patience.table.V; return JSON.stringify(V.next(Patience.table.s)[0]); });
    const mv = JSON.parse(m);
    await tapCard(mv.f, mv.i != null ? mv.i : 0);
    await idle();
    ok(await pp((t0) => Patience.table.moves > t0, t0), "a card moved by a tap");
  }],
  ["spider", async () => {
    await tapCard("s", 49);
    await idle();
    ok(await pp(() => Patience.table.s.s.length === 40 && Patience.table.s.t.every((c) => c.length >= 6)), "ten new cards dealt");
  }],
  ["pyramid", async () => {
    await put({ p21: C(6, SP), p22: C(7, HE) });
    await tapCard("p21");
    await tapCard("p22");
    await idle();
    ok(await pp(() => Patience.table.s.p[21] < 0 && Patience.table.s.p[22] < 0), "the pair is gone");
  }],
  ["tripeaks", async () => {
    await put({ w: C(7, SP), p18: C(8, HE) });
    await tapCard("p18");
    await idle();
    ok(await pp(() => Patience.table.s.p[18] < 0 && Patience.table.s.chain === 1), "played onto the waste");
  }],
]) {
  await check(`${v} starts and takes a move`, async () => {
    await pp((v) => { Patience.toMenu(); Patience.save.variant = v; Patience.start("deal", { fresh: true }); }, v);
    await page.waitForFunction((v) => Patience.state === "play" && Patience.table.v === v, v);
    await idle();
    await take();
    await page.screenshot({ path: join(OUT, `patience-${v}.png`) });
  });
}

await check("a Pyramid with nothing left to play ends with Try again", async () => {
  await pp(() => { Patience.toMenu(); Patience.save.variant = "pyramid"; Patience.start("deal", { fresh: true }); });
  await idle();
  // A king and a 2 left, the stock done and a 5 on the waste: once the king goes, nothing fits.
  await pp(([k, two, five]) => { const s = Patience.table.s; s.p = Array(28).fill(-1); s.p[27] = k; s.p[26] = two; s.s = []; s.w = [five]; s.pass = 2; Patience.refresh(); }, [C(13, CL), C(2, HE), C(5, SP)]);
  await tapCard("p27");
  await page.waitForFunction(() => Patience.state === "over", null, { timeout: 5000 });
  ok((await page.textContent("#resultMain")).length > 0, "Try again");
  await page.screenshot({ path: join(OUT, "patience-pyramid-over.png") });
});

await check("the daily: won, marked done in the lobby", async () => {
  await pp(() => { Patience.toMenu(); Patience.save.variant = "klondike"; });
  await page.click(".lob-daily .lob-go");
  await page.waitForFunction(() => Patience.state === "play" && Patience.kind === "daily");
  await idle();
  const t = [[C(13, SP)], [C(13, HE)], [C(13, DI)], [C(13, CL)], [], [], []];
  await setKlondike(t, [0, 0, 0, 0, 0, 0, 0], { f: [12, 12, 12, 12] });
  await tapCard("t0", 0); await idle();
  await tapCard("t1", 0); await idle();
  await tapCard("t2", 0); await idle();
  await tapCard("t3", 0);
  await page.waitForFunction(() => Patience.state === "over", null, { timeout: 7000 });
  ok(await pp(() => Patience.save.daily.won.klondike === true && Patience.save.daily.streak === 1), "daily won, streak 1");
  await page.click("#resultMain");
  await page.waitForFunction(() => Patience.state === "menu");
  ok(await page.locator(".lob-daily.done").isVisible(), "the daily card shows it's done");
});

await check("the table colour from the drawer is kept", async () => {
  await page.click(".gnav-menu");
  await page.waitForTimeout(300);
  await page.locator(".gnav-seg button", { hasText: /^Blue$/ }).first().click();
  ok(await pp(() => Patience.save.felt === "blue"), "felt blue");
});

if (problems.length) { failures++; console.log("✗ no errors in the page\n    " + problems.join("\n    ")); }
await browser.close();
server.close();
if (failures) { console.log(`\n${failures} failed`); process.exit(1); }
console.log("\nPatience Parlour: all end-to-end checks passed");
