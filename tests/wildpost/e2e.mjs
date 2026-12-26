#!/usr/bin/env node
// Wildpost end to end, in a headless phone-sized Chromium, through real taps: the lobby and its choices, watching the
// others, walking by tapping a spot, choosing animals, foraging, the camp, taking back, a rest and a parcel, dragging
// and zooming, leaving and resuming (also after a reload), the daily, the result, and everything fitting on a small
// phone in both languages. Serves dist/ (run `npm run build` first; `npm test` does it), or the source with --src.
//
//   node tests/wildpost/e2e.mjs [--src]
import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "../../scripts/serve.mjs";
import { Game } from "../../games/wildpost/src/core.js";
import { think } from "../../games/wildpost/src/bot.js";

const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../..");
const DIR = process.argv.includes("--src") ? ROOT : join(ROOT, "dist");
const OUT = join(ROOT, "test-results");
if (!existsSync(join(DIR, "games/wildpost/index.html"))) { console.error(`No Wildpost in ${DIR}. Run: npm run build`); process.exit(1); }
mkdirSync(OUT, { recursive: true });

const server = await startServer({ dir: DIR, port: 0, host: "127.0.0.1" });
const base = `http://127.0.0.1:${server.address().port}/games/wildpost/index.html`;
const browser = await chromium.launch();
const problems = [];
async function open(opts, save, lang = "en") {
  const page = await (await browser.newContext(opts)).newPage();
  page.setDefaultTimeout(8000);
  page.on("pageerror", (e) => problems.push("JS error: " + e.message));
  page.on("console", (m) => { if (m.type() === "error" || m.text().startsWith("i18n:")) problems.push("console: " + m.text()); });
  await page.goto(base);
  await page.evaluate(([s, l]) => { localStorage.clear(); localStorage.setItem("honest-arcade.lang", l); if (s) localStorage.setItem("wildpost.v1", JSON.stringify(s)); }, [save, lang]);
  await page.reload();
  await page.waitForFunction(() => window.Wildpost && Wildpost.state === "menu");
  ok(await page.evaluate(() => Wildpost.ready), "no 3D");
  return page;
}
let failures = 0;
async function check(name, fn) {
  try { await fn(); console.log("✓ " + name); }
  catch (e) { failures++; console.log("✗ " + name + "\n    " + (e && e.message)); }
}
function ok(v, msg) { if (!v) throw new Error(msg); }
const PHONE = { ...devices["Pixel 7"] };
const get = (p) => p.evaluate(() => { const g = Wildpost.game, me = g.players[0]; return { seed: g.seed, turn: g.turn, round: g.round, at: me.at, hand: me.hand.map((c) => c.id), berries: me.berries, rests: me.rests, boxes: me.boxes.length, log: g.log.length, o: g.o, plans: Wildpost.plans() }; });
const yours = (p) => p.waitForFunction(() => Wildpost.state === "play" && !Wildpost.busy && !Wildpost.gliding && Wildpost.game.turn === 0, null, { timeout: 30000 });
const tap = async (p, i) => { const [x, y] = await p.evaluate((i) => Wildpost.point(i), i); await p.touchscreen.tap(x, y); };
/** Leave a race in the middle, on your own turn, when it fits. */
function save(fit, o = { tiles: 5, rivals: 3, level: "normal" }) {
  for (let s = 1; s < 500; s++) { const g = new Game(s, o); while (!g.over) { if (g.turn === 0 && fit(g, g.players[0])) return JSON.parse(JSON.stringify(g.toJSON())); g.act(think(g)); } }
  throw new Error("no such race");
}
const rich = save((g, p) => p.rests && p.boxes.length && p.hand.length >= 5 && g.plans(p).size > 3);
const buyer = save((g, p) => !p.joined && p.hand.length && g.camp.some((k, i) => g.price(i) <= p.berries));
const last = save((g, p) => g.turn === (g.first + 3) % 4 && [...g.plans(p).keys()].some((i) => g.map.cells[i].k === "f"));

const jobs = [];
const page = await open(PHONE);
jobs.push((async () => {
  await check("the lobby: length, players, level, and a race with those", async () => {
    await page.screenshot({ path: join(OUT, "wildpost-menu.png") });
    ok(await page.locator(".lob-daily").count() === 1 && await page.locator(".lob-tab").count() === 3, "something's missing");
    for (let k = 0; k < 9; k++) if (await page.isEnabled("[data-by='-1']")) await page.click("[data-by='-1']");
    ok(await page.textContent("#tiles") === "3", "the shortest isn't 3");
    await page.click("[data-by='1']");
    await page.click(".set .lob-choice button:nth-child(3)");
    await page.click(".lob-tab:nth-child(2)");
    await page.locator(".lob-play .lob-go").last().click();
    const g = await get(page);
    ok(g.o.tiles === 4 && g.o.rivals === 3 && g.o.level === "normal", JSON.stringify(g.o));
    await yours(page);
  });
  await check("tap a lit spot, then Go: you walk; tap it twice does the same; take it back", async () => {
    await page.evaluate(() => { let s = 1; Wildpost.startNew(s); while (Wildpost.game.turn !== 0) Wildpost.startNew(++s); });
    await yours(page);
    const a = await get(page);
    ok(a.plans.length > 0, "nowhere to go on the first turn");
    const near = await page.evaluate(() => { const g = Wildpost.game, n = g.map.cells[g.players[0].at].next; return Wildpost.plans().filter((i) => n.includes(i)); });
    await tap(page, near[0]);
    ok(await page.evaluate(() => !!Wildpost.target), "no target");
    await page.screenshot({ path: join(OUT, "wildpost-go.png") });
    await page.click("#main"); await yours(page);
    const b = await get(page);
    ok(b.at === near[0] && b.log === a.log + 1, "not there");
    await page.click("#undo");
    ok((await get(page)).at === a.at, "not taken back");
    await yours(page);
    await tap(page, near[0]); await tap(page, near[0]); await yours(page);
    ok((await get(page)).at === near[0], "two taps don't go");
    const far = await page.evaluate(() => Wildpost.game.map.cells.findIndex((c) => c.k === "x"));
    await tap(page, far).catch(() => {});
    ok((await get(page)).log === b.log, "a peak made a move");
  });
  await check("tap animals and forage; end your turn and watch the others", async () => {
    const a = await get(page);
    await page.click("#hand .stamp");
    ok(await page.getAttribute("#hand .stamp", "aria-pressed") === "true", "not chosen");
    await page.screenshot({ path: join(OUT, "wildpost-chosen.png") });
    await page.click("#main"); await yours(page);
    const b = await get(page);
    ok(b.berries > a.berries && b.hand.length === a.hand.length - 1, "no berries");
    await page.click("#main");
    await page.waitForFunction(() => Wildpost.busy && Wildpost.game.turn !== 0);
    await page.waitForTimeout(700);
    await page.screenshot({ path: join(OUT, "wildpost-others.png") });
    const t = Date.now();
    await page.click("#main"); await yours(page);
    ok(Date.now() - t < 4000, "skipping takes long");
    const c = await get(page);
    ok(c.round === b.round + 1 && c.hand.length === 5, JSON.stringify(c));
    await page.screenshot({ path: join(OUT, "wildpost-play.png") });
  });
  await check("drag, pinch by button, and the whole route", async () => {
    const a = await get(page), at = () => page.evaluate(() => Wildpost.point(Wildpost.game.players[0].at));
    await page.click("#zoom"); await page.waitForFunction(() => !Wildpost.gliding);
    const box = await page.locator("#cv").boundingBox();
    for (const i of await page.evaluate(() => [Wildpost.game.map.start[0], Wildpost.game.map.finish[0]])) { const [x, y] = await page.evaluate((i) => Wildpost.point(i), i); ok(x > box.x && x < box.x + box.width && y > box.y && y < box.y + box.height, "not the whole route"); }
    await page.screenshot({ path: join(OUT, "wildpost-whole.png") });
    await page.click("#zoom"); await page.waitForFunction(() => !Wildpost.gliding);
    const p = await at(), cdp = await page.context().newCDPSession(page), touch = (type, ...pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) }), mx = box.x + box.width / 2, my = box.y + box.height / 2;
    await touch("touchStart", [mx, my]);
    for (let k = 1; k <= 5; k++) await touch("touchMove", [mx, my + k * 16]);
    await touch("touchEnd");
    const q = await at();
    ok(q[1] - p[1] > 30, `dragging doesn't move the map: ${p} ${q}`);
    ok((await get(page)).log === a.log && !(await page.evaluate(() => Wildpost.target)), "dragging did something");
  });
  await check("leaving and coming back, also after a reload", async () => {
    const a = await get(page);
    await page.click(".gnav-back");
    await page.waitForFunction(() => Wildpost.state === "menu");
    await page.reload();
    await page.locator(".lob-play .lob-go").first().click();
    await yours(page);
    ok(JSON.stringify(await get(page)) === JSON.stringify(a), "not the same race");
    await page.click(".gnav-back");
  });
  await check("the daily is the same route every time, and resumes", async () => {
    await page.click(".lob-daily .lob-go"); await yours(page);
    const s = (await get(page)).seed;
    await page.click("#hand .stamp"); await page.click("#main"); await yours(page);
    const a = await get(page);
    await page.click(".gnav-back"); await page.click(".lob-daily .lob-go"); await yours(page);
    const b = await get(page);
    ok(b.seed === s && b.log === a.log, "another race");
  });
})());

jobs.push(check("without 3D the map is flat, and you can still play", async () => {
  const p = await (await browser.newContext(PHONE)).newPage();
  await p.route("**/wild.glb", (r) => r.abort());
  await p.goto(base);
  await p.waitForFunction(() => window.Wildpost);
  ok(await p.evaluate(() => Wildpost.ready) === false, "there is 3D");
  await p.evaluate((g) => Wildpost.show(g), rich); await yours(p);
  const to = (await get(p)).plans[0];
  await tap(p, to); await tap(p, to); await yours(p);
  ok((await get(p)).at === to, "can't walk");
}));
jobs.push(check("the camp: ask an animal to join, once a turn", async () => {
  const p = await open(PHONE, { run: buyer });
  await p.locator(".lob-play .lob-go").first().click(); await yours(p);
  const a = await get(p), slot = await p.evaluate(() => { const g = Wildpost.game; return g.camp.findIndex((k, i) => g.price(i) <= g.players[0].berries); });
  await p.click("#toCamp");
  ok(await p.isDisabled("#campAsk"), "asking nobody");
  await p.click(`.offer:nth-child(${slot + 1}) .stamp`);
  await p.screenshot({ path: join(OUT, "wildpost-camp.png") });
  await p.click("#campAsk"); await yours(p);
  ok((await get(p)).berries < a.berries && await p.evaluate(() => Wildpost.game.players[0].joined), "nobody joined");
  await p.click("#toCamp"); await p.click(".offer .stamp");
  ok(await p.isDisabled("#campAsk"), "a second one");
  await p.click("#campClose");
}));
jobs.push(check("a rest sends an animal home; a parcel is used", async () => {
  const p = await open(PHONE, { run: rich });
  await p.locator(".lob-play .lob-go").first().click(); await yours(p);
  const a = await get(p);
  await p.click("#hand .stamp"); await p.click("#home"); await yours(p);
  const b = await get(p);
  ok(b.rests === a.rests - 1 && b.hand.length === a.hand.length - 1, "still there");
  await p.click("#tray button");
  await p.screenshot({ path: join(OUT, "wildpost-parcel.png") });
  await p.click("#main"); await yours(p);
  ok((await get(p)).boxes === a.boxes - 1, "the parcel is still shut");
}));
jobs.push(check("at the lighthouse: the result, counted once, and the same route again", async () => {
  const p = await open(PHONE, { run: last });
  await p.locator(".lob-play .lob-go").first().click(); await yours(p);
  const to = await p.evaluate(() => Wildpost.plans().find((i) => Wildpost.game.map.cells[i].k === "f"));
  await p.click("#zoom"); await p.waitForFunction(() => !Wildpost.gliding);
  await tap(p, to); await p.click("#main");
  await p.waitForFunction(() => Wildpost.state === "over", null, { timeout: 20000 });
  await p.waitForTimeout(300);
  await p.screenshot({ path: join(OUT, "wildpost-result.png") });
  ok(await p.locator("#resultList li").count() === 4, "not everybody");
  ok(await p.evaluate(() => Wildpost.save.stats.normal.played === 1 && Wildpost.save.run === null), "not counted once");
  await p.click("#resultSame");
  ok((await get(p)).seed === last.seed, "another route");
}));
for (const lang of ["en", "nl"]) jobs.push(check(`everything fits on a small phone (${lang})`, async () => {
  const p = await open({ viewport: { width: 360, height: 640 }, hasTouch: true, isMobile: true }, { run: rich }, lang);
  const fits = async (what) => {
    const bad = await p.evaluate(() => {
      const out = [], P = document.getElementById("panel").getBoundingClientRect();
      if (P.bottom > innerHeight + 1) out.push("panel");
      for (const e of document.querySelectorAll("#hud *, #say, #acts button, #offer b, #offer span, #campAsk, .card *")) if (e.clientWidth && !e.closest("svg, .stamps") && !(e.closest(".card") && e.children.length) && !e.matches(".lob-tabs") && (e.scrollWidth > e.clientWidth + 1 || (e.id === "say" && e.scrollHeight > e.clientHeight + 1))) out.push((e.id || e.className) + ": " + e.textContent.slice(0, 90));
      return out;
    });
    await p.screenshot({ path: join(OUT, `wildpost-small-${what}-${lang}.png`) });
    ok(!bad.length, `${what} sticks out: ${bad.join(" | ")}`);
    ok(await p.evaluate(() => document.getElementById("mapBox").clientHeight) > 240, "too little map");
  };
  await fits("menu").catch((e) => { if (!/little/.test(e.message)) throw e; });
  await p.locator(".lob-play .lob-go").first().click(); await yours(p); await fits("play");
  await p.click("#sky"); await fits("sky");
  // Every kind of weather, now and next: the longest text there is.
  for (const now of ["frost", "sun", "rain", "wind", "fog", "clear"]) { await p.evaluate((w) => { Wildpost.game.weather = w; Wildpost.game.next = w === "frost" ? "sun" : "frost"; }, now); await p.click("#sky"); await fits("sky-" + now); }
  await p.click("#hand .stamp"); await fits("chosen");
  await p.click("#hand .stamp");
  const to = (await get(p)).plans[0];
  await tap(p, to); await fits("go");
  await p.click("#toCamp"); await p.click(".offer .stamp"); await fits("camp"); await p.click("#campClose");
}));
await Promise.all(jobs);

if (problems.length) { failures++; console.log("✗ problems on the page:\n    " + [...new Set(problems)].join("\n    ")); }
await browser.close();
server.close();
console.log(failures ? `\n${failures} failed` : "\nWildpost: all good");
process.exit(failures ? 1 : 0);
