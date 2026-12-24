#!/usr/bin/env node
// Lie Low end to end, in a headless phone-sized Chromium, through real taps: the lobby, choosing a hideout and a
// break-in, walking, a cab and a back yard, what the officers think, leaving and resuming (also after a reload),
// getting home, the result, watching it back, the daily, and every panel fitting on a small phone in both
// languages. Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/lie-low/e2e.mjs [--src]
import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "../../scripts/serve.mjs";
import { Game } from "../../games/lie-low/src/core.js";
import { autoplay } from "../../games/lie-low/src/bot.js";

const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../..");
const DIR = process.argv.includes("--src") ? ROOT : join(ROOT, "dist");
const OUT = join(ROOT, "test-results");
if (!existsSync(join(DIR, "games/lie-low/index.html"))) { console.error(`No Lie Low in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/lie-low/index.html`;
const browser = await chromium.launch();
const problems = [];
async function open(opts, save, lang = "en") {
  const page = await (await browser.newContext(opts)).newPage();
  page.setDefaultTimeout(8000);
  page.on("pageerror", (e) => problems.push("JS error: " + e.message));
  page.on("console", (m) => { if (m.type() === "error" || m.text().startsWith("i18n:")) problems.push("console: " + m.text()); });
  await page.goto(base);
  await page.evaluate(([s, l]) => { localStorage.clear(); localStorage.setItem("honest-arcade.lang", l); if (s) localStorage.setItem("lie-low.v2", JSON.stringify(s)); }, [save, lang]);
  await page.reload();
  await page.waitForFunction(() => window.LieLow && LieLow.state === "menu");
  return page;
}
const PHONE = { ...devices["Pixel 7"] };
const page = await open(PHONE);

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const tap = async (p, i) => { const [x, y] = await p.evaluate((i) => LieLow.point(i), i); await p.touchscreen.tap(x, y); };
const idle = (p) => p.waitForFunction(() => !LieLow.busy);
const get = (p) => p.evaluate(() => { const g = LieLow.game; return { status: g.status, night: g.night, turn: g.turn, at: g.at, home: g.home, officers: g.officers, cabs: g.cabs, yards: g.yards, log: g.log.length, walk: g.options("walk"), cab: g.options("cab"), yard: g.options("yard") }; });

// A game to load: on the way in night 3, with traces found and a cab and a yard left; and one that is won.
let busy, won;
for (let s = 1; !busy; s++) for (let k = 14; k < 26; k++) {
  const g = autoplay(new Game(s, "normal"), "sly", k);
  if (g.status === "run" && g.night === 3 && g.turn >= 3 && g.cabs && g.yards && g.options("walk").length > 1 && g.now.asks.filter((q) => q.yes).length >= 2) { busy = g; break; }
}
for (let s = 1; !won; s++) { const g = autoplay(new Game(s, "easy"), "sly"); if (g.status === "won") won = g; }

await check("the lobby: daily, three levels, play", async () => {
  ok(await page.locator(".lob-daily").count() === 1, "no daily");
  ok(await page.locator(".lob-tab").count() === 3, "no levels");
  await page.screenshot({ path: join(OUT, "lie-low-menu.png") });
  await page.click(".lob-tab:nth-child(2)");
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => LieLow.state === "play");
  ok(await page.evaluate(() => LieLow.game.level) === "normal", "the chosen level isn't played");
});

await check("choose a hideout and a break-in on the map; one close to home isn't allowed", async () => {
  await page.evaluate(() => LieLow.startNew("normal", 1));
  const [job, near] = await page.evaluate(() => { const g = LieLow.game, j = g.map.nights[0][0]; return [j, g.map.next[j][0]]; });
  await tap(page, near);
  await page.screenshot({ path: join(OUT, "lie-low-hide.png") });
  await page.click("#go");
  ok((await get(page)).home === near, "another hideout");
  await tap(page, job);
  ok(await page.isDisabled("#go"), "a break-in next door is offered");
  const far = await page.evaluate(() => LieLow.game.jobs()[0]);
  await tap(page, far);
  await page.screenshot({ path: join(OUT, "lie-low-job.png") });
  await page.click("#go");
  const g = await get(page);
  ok(g.status === "run" && g.at === far, JSON.stringify(g));
});

await check("walk with a tap and Go, or two taps; a street that isn't lit does nothing", async () => {
  const a = await get(page), dark = await page.evaluate(() => { const g = LieLow.game; return g.map.steps[g.at].findIndex((d) => d === 5); });
  await tap(page, dark);
  ok(await page.isDisabled("#go"), "a street far away is offered");
  await tap(page, a.walk[0]);
  await page.click("#go");
  await idle(page);
  const b = await get(page);
  ok(b.at === a.walk[0] && b.turn === 1, `at ${b.at}, move ${b.turn}`);
  const to = b.walk.find((s) => s !== b.home && s !== a.at);
  await tap(page, to); await tap(page, to);
  await idle(page);
  ok((await get(page)).log === b.log + 1, "two taps don't go");
});

await check("a cab, a back yard, and what they think", async () => {
  const p = await open(PHONE, { run: busy.toJSON(), tips: 3 });
  await p.click(".lob-play .lob-go");
  await p.screenshot({ path: join(OUT, "lie-low-play.png") });
  await p.click("#eye");
  ok(await p.getAttribute("#eye", "aria-pressed") === "true", "the eye doesn't open");
  await p.screenshot({ path: join(OUT, "lie-low-eye.png") });
  for (const way of ["yard", "cab"]) {
    const g = await get(p);
    if (g.status !== "run") break;
    await p.click(`[data-way=${way}]`);
    if (way === "yard") await p.screenshot({ path: join(OUT, "lie-low-yard.png") });
    await tap(p, g[way].find((s) => s !== g.home));
    await p.click("#go");
    await p.waitForTimeout(900);
    if (way === "yard") await p.screenshot({ path: join(OUT, "lie-low-officers.png") });
    await idle(p);
    const h = await get(p);
    ok(h[way + "s"] === g[way + "s"] - 1 || h.status === "lost", `${way} isn't used up`);
  }
  await p.close();
});

await check("leaving and coming back, also after a reload", async () => {
  const a = await get(page);
  await page.click(".gnav-back");
  await page.waitForFunction(() => LieLow.state === "menu");
  await page.reload();
  await page.click(".lob-play .lob-go");
  ok(JSON.stringify(await get(page)) === JSON.stringify(a), "not the same game");
});

await check("home for the fourth time: the result, once in the statistics, and watched back", async () => {
  const log = won.log.slice(0, -1), p = await open(PHONE, { run: { ...won.toJSON(), log }, tips: 3 });
  await p.click(".lob-play .lob-go");
  const last = won.log.at(-1);
  if (last.do !== "walk") await p.click(`[data-way=${last.do}]`);
  await tap(p, last.s);
  await p.click("#go");
  await p.waitForFunction(() => LieLow.state === "over");
  await p.screenshot({ path: join(OUT, "lie-low-won.png") });
  const played = () => p.evaluate(() => [LieLow.save.stats.easy.played, LieLow.save.stats.easy.won].join());
  ok(await played() === "1,1", "not counted: " + await played());
  await p.click("#resultWatch");
  await p.waitForFunction(() => LieLow.tape && LieLow.tape.n >= 1);
  ok((await p.textContent("#panel .news")).length > 10, "no story");
  await p.click("#tapePlay");
  const n = await p.evaluate(() => LieLow.tape.n);
  await p.waitForTimeout(3000);
  ok(await p.evaluate(() => LieLow.tape.n) === n, "pause doesn't pause");
  await p.evaluate((k) => { const r = document.getElementById("tapeAt"); r.value = k; r.dispatchEvent(new Event("input")); }, Math.floor(won.history.length / 2));
  await p.waitForTimeout(200);
  await p.screenshot({ path: join(OUT, "lie-low-replay.png") });
  await p.click("#tapeDone");
  ok(await p.isVisible("#result") && await played() === "1,1", "watching back counted as a game");
  await p.click("#resultMenu");
  await p.locator(".lob-play .lob-alt").click();
  await p.waitForFunction(() => LieLow.state === "replay");
  await p.close();
});

await check("the daily is the same town every time, and resumes", async () => {
  await page.click(".gnav-back");
  await page.click(".lob-daily .lob-go");
  const s = await page.evaluate(() => LieLow.game.seed);
  await page.click("#any"); await page.click("#go");
  await page.click(".gnav-back");
  await page.click(".lob-daily .lob-go");
  ok(await page.evaluate(() => LieLow.game.seed) === s && (await get(page)).status === "job", "a different daily");
});

await check("every panel fits on a small phone, in English and Dutch", async () => {
  await Promise.all(["en", "nl"].map(async (lang) => {
    const p = await open({ viewport: { width: 360, height: 640 }, hasTouch: true, isMobile: true }, { run: busy.toJSON(), last: won.toJSON(), tips: 3 }, lang);
    const fits = async (what) => {
      const o = await p.evaluate(() => { const P = document.getElementById("panel"), bad = [...document.querySelectorAll("#panel button, #hud *")].filter((b) => b.scrollWidth > b.clientWidth + 1 && b.clientWidth).map((b) => b.className + b.id); return [P.scrollHeight - P.clientHeight, document.documentElement.scrollWidth - innerWidth, bad.join()]; });
      await p.screenshot({ path: join(OUT, `lie-low-small-${what}-${lang}.png`) });
      ok(o[0] <= 1 && o[1] <= 0 && !o[2], `${what} (${lang}) sticks out: ${o}`);
    };
    await p.click(".lob-play .lob-go"); await fits("run");
    const g = await get(p);
    await tap(p, g.walk[0]); await fits("walk");
    for (const w of ["cab", "yard"]) { await p.click(`[data-way=${w}]`); await fits(w); await tap(p, g[w][0]); await fits(w + "-go"); }
    await p.evaluate(() => LieLow.startNew("normal", 1)); await fits("hide");
    await p.click("#any"); await fits("hide-go");
    await p.click("#go"); await fits("job");
    await tap(p, await p.evaluate(() => LieLow.game.jobs()[0])); await fits("job-go");
    await p.click("#go"); await fits("tip");
    // The morning after, and every move of a whole game watched back: the longest stories there are.
    await p.evaluate((s) => { localStorage.setItem("lie-low.v2", JSON.stringify(s)); }, { run: { ...won.toJSON(), log: won.log.slice(0, won.log.findIndex((a, i) => i > 1 && a.do === "job")) }, last: won.toJSON(), tips: 3 });
    await p.reload(); await p.click(".lob-play .lob-go"); await fits("morning");
    await p.evaluate((s) => { localStorage.setItem("lie-low.v2", JSON.stringify(s)); }, { last: won.toJSON(), tips: 3 });
    await p.reload(); await p.locator(".lob-play .lob-alt").click();
    const over = await p.evaluate(() => { const r = document.getElementById("tapeAt"), P = document.getElementById("panel"); let most = 0; for (let k = 0; k <= +r.max; k++) { r.value = k; r.dispatchEvent(new Event("input")); most = Math.max(most, P.scrollHeight - P.clientHeight); } return most; });
    ok(over <= 1, `watching back (${lang}) sticks out ${over}px`);
    await p.close();
  }));
});

if (problems.length) { failures++; console.log("✗ problems on the page:\n    " + [...new Set(problems)].join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nLie Low: all good");
process.exit(failures ? 1 : 0);
