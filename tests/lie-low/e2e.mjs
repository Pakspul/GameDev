#!/usr/bin/env node
// Lie Low end to end, in a headless phone-sized Chromium, through real taps: the lobby, cycling to a town
// on the map, the cash machine, a false trail, a train you leave early, leaving and resuming (also after
// a reload), being cornered and getting out, the result, watching the hunt back, the daily, and every
// panel fitting on a small phone in both languages. Serves dist/ (run `npm run build` first; `npm test`
// does it), or the source with --src.
//
//   node tests/lie-low/e2e.mjs [--src]
import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "../../scripts/serve.mjs";
import { Game } from "../../games/lie-low/src/core.js";
import { autoplay, moves } from "../../games/lie-low/src/bot.js";
import { railPath } from "../../games/lie-low/src/map.js";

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
  await page.evaluate(([s, l]) => { localStorage.clear(); localStorage.setItem("honest-arcade.lang", l); if (s) localStorage.setItem("lie-low.v1", JSON.stringify(s)); }, [save, lang]);
  await page.reload();
  await page.waitForFunction(() => window.LieLow && LieLow.state === "menu");
  return page;
}
const page = await open({ ...devices["Pixel 7"] });

let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const tapTown = async (p, i) => { const [x, y] = await p.evaluate((i) => LieLow.point(i), i); await p.touchscreen.tap(x, y); };
const idle = (p) => p.waitForFunction(() => !LieLow.busy);
const get = (p) => p.evaluate(() => { const g = LieLow.game; return { town: g.town, slot: g.slot, cash: g.cash, energy: g.energy, status: g.status, state: LieLow.state, log: g.log.length, start: g.map.start, next: g.map.next, traces: g.traces.filter((t) => !t.hidden).map((t) => [t.kind, t.town, !!t.fake]) }; });

// A seed where the start has a line to a station two stops on, and a cornered escape to load.
let seed = 1, line;
for (; ; seed++) { const g = new Game(seed); const t = g.map.towns.find((t) => t.station && railPath(g.map, g.town, t.id)?.length === 3 && g.cash >= 20); if (t) { line = railPath(g.map, g.town, t.id); break; } }
let stuck;
for (let s = 1; !stuck; s++) {
  const g = new Game(s);
  for (let k = 0; k < 40 && g.status === "play"; k++) { const mv = moves(g); g.act(mv[(k * 5) % mv.length]); }
  if (g.status === "cornered" && g.slot < 25 && g.exits().back.ok) stuck = g;
}

await check("the lobby: daily, three levels, play", async () => {
  ok(await page.locator(".lob-daily").count() === 1, "no daily");
  ok(await page.locator(".lob-tab").count() === 3, "no levels");
  await page.click(".lob-tab:nth-child(1)");
  await page.click(".lob-play .lob-go");
  await page.waitForFunction(() => LieLow.state === "play");
  ok(await page.evaluate(() => LieLow.game.level) === "easy", "the chosen level isn't played");
});

await check("tap a town and cycle there; too far says so", async () => {
  await page.evaluate((s) => LieLow.startNew("normal", s), seed);
  const g = await get(page), far = await page.evaluate(() => LieLow.game.map.steps[LieLow.game.town].findIndex((d) => d === 4));
  await tapTown(page, far);
  ok(await page.isDisabled("[data-do=bike]"), "cycling four roads is offered");
  await tapTown(page, g.next[g.town][0]);
  await page.click("[data-do=bike]");
  await idle(page);
  const h = await get(page);
  ok(h.town === g.next[g.town][0] && h.slot === 1, `at ${h.town}, slot ${h.slot}`);
});

await check("cash and a false trail take no time, and leave traces", async () => {
  await page.evaluate((s) => LieLow.startNew("normal", s), seed);
  const a = await get(page);
  await page.click("[data-do=cash]");
  const to = await page.evaluate(() => LieLow.game.map.towns.find((t) => !LieLow.game.why({ do: "fake", to: t.id })).id);
  await tapTown(page, to);
  await page.click("[data-do=fake]");
  const b = await get(page);
  ok(b.slot === 0 && b.cash === a.cash + 50, `slot ${b.slot}, €${b.cash}`);
  ok(JSON.stringify(b.traces) === JSON.stringify([["card", a.town, false], ["card", to, true]]), "traces: " + JSON.stringify(b.traces));
});

await check("a train ticket, getting off early", async () => {
  await tapTown(page, line[2]);
  await page.click("[data-do=train]");
  ok(await page.locator(".act[data-do=train]").count() === 2, "should offer both stops");
  await page.screenshot({ path: join(OUT, "lie-low-ticket.png") });
  await page.locator(".act[data-do=train]").nth(1).click();
  await idle(page);
  ok((await get(page)).town === line[1], "didn't get off early");
});

await check("leaving and coming back, also after a reload", async () => {
  const a = await get(page);
  await page.click(".gnav-back");
  await page.waitForFunction(() => LieLow.state === "menu");
  await page.reload();
  await page.click(".lob-play .lob-go");
  ok(JSON.stringify(await get(page)) === JSON.stringify(a), "not the same escape");
});

await check("cornered: three ways out, and the back door brings you to the next town", async () => {
  const p = await open({ ...devices["Pixel 7"] }, { run: stuck.toJSON(), tips: 3 });
  await p.click(".lob-play .lob-go");
  ok(await p.locator(".act.danger").count() === 3, "no three ways out");
  await p.screenshot({ path: join(OUT, "lie-low-cornered.png") });
  const before = await get(p);
  await p.click("[data-do=back]");
  const after = await get(p);
  ok(after.status !== "cornered" && before.next[before.town].includes(after.town), "still there");
  await p.close();
});

await check("the end, once in the statistics, and the hunt watched back", async () => {
  const g = autoplay(new Game(4), "careful"), log = g.log.slice(), last = log.pop();
  const p = await open({ ...devices["Pixel 7"] }, { run: { ...g.toJSON(), log }, tips: 3 });
  await p.click(".lob-play .lob-go");
  await p.evaluate((m) => (m.exit ? LieLow.getOut(m.exit) : LieLow.act(m)), last);
  await p.waitForFunction(() => LieLow.state === "over");
  const played = () => p.evaluate(() => LieLow.save.stats.normal.played);
  ok(await played() === 1, "not counted");
  await p.click("#resultWatch");
  await p.waitForFunction(() => LieLow.tape && LieLow.tape.n >= 2);
  ok((await p.textContent("#panel .news")).length > 10, "no story");
  await p.click("#tapePlay");
  const n = await p.evaluate(() => LieLow.tape.n);
  await p.waitForTimeout(1800);
  ok(await p.evaluate(() => LieLow.tape.n) === n, "pause doesn't pause");
  await p.evaluate((k) => { const r = document.getElementById("tapeAt"); r.value = k; r.dispatchEvent(new Event("input")); }, Math.floor(g.history.length / 2));
  await p.screenshot({ path: join(OUT, "lie-low-replay.png") });
  await p.click("#tapeDone");
  ok(await p.isVisible("#result") && await played() === 1, "the replay counted as a game");
  await p.click("#resultMenu");
  ok(await p.locator(".lob-play .lob-alt").count() === 1, "the last hunt can't be watched from the menu");
  await p.close();
});

await check("the daily is the same country every time, and resumes", async () => {
  await page.click(".gnav-back");
  await page.click(".lob-daily .lob-go");
  const s = await page.evaluate(() => LieLow.game.seed);
  await page.click("[data-do=lie]");
  await idle(page);
  await page.click(".gnav-back");
  await page.click(".lob-daily .lob-go");
  ok(await page.evaluate(() => LieLow.game.seed) === s && (await get(page)).slot === 1, "a different daily");
});

await check("every panel fits on a small phone, in English and Dutch", async () => {
  for (const lang of ["en", "nl"]) {
    const p = await open({ viewport: { width: 360, height: 640 }, hasTouch: true, isMobile: true }, { run: stuck.toJSON(), tips: 0 }, lang);
    const fits = async (what) => {
      const o = await p.evaluate(() => { const P = document.getElementById("panel"), bad = [...document.querySelectorAll("#panel button, #hud *")].some((b) => b.scrollWidth > b.clientWidth + 1 && b.clientWidth); return [P.scrollHeight - P.clientHeight, document.documentElement.scrollWidth - innerWidth, bad]; });
      await p.screenshot({ path: join(OUT, `lie-low-small-${what}-${lang}.png`) });
      ok(o[0] <= 1 && o[1] <= 0 && !o[2], `${what} (${lang}) sticks out: ${o}`);
    };
    await p.click(".lob-play .lob-go"); await fits("cornered");
    await p.evaluate((s) => LieLow.startNew("normal", s), seed); await fits("start");
    await tapTown(p, line[2]); await fits("town");
    await p.click("[data-do=train]"); await fits("ticket");
    await p.close();
  }
});

if (problems.length) { failures++; console.log("✗ problems on the page:\n    " + [...new Set(problems)].join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nLie Low: all good");
process.exit(failures ? 1 : 0);
