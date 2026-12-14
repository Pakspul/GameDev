#!/usr/bin/env node
// Bubbleworks' card in the hub: a still from the game itself. A staged honeycomb, drawn by the real renderer
// in its own starry sky: clusters in every colour, an alien to rescue, a power bubble, ice and a stone, a group
// bursting with bubbles dropping out under it, and the aim line on its way up. Rerun it when the look
// changes (docs/BUBBLEWORKS.md, "The hub's card").
//
//   npm run bubbleworks:cover      writes games/bubbleworks/cover.webp
//
// The same every time: Math.random is seeded and the frames are stepped by hand. Opens its own server, so
// `npm run dev` needn't be running.
import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const COVER = join(ROOT, "games", "bubbleworks", "cover.webp");

// The board, row by row (full rows hold 11, shifted rows 10): 0 red, 1 orange, 2 yellow, 3 green, 4 blue,
// 5 purple, "." empty.
const ROWS = [
  "44005522133",
  "4005521133",
  "34405221443",
  "3341120445",
  "23110005455",
  "2211.03555",
  ".22...33...",
];
// Specials on top of that: an alien (crit), a power, ice, a stone.
const SPECIAL = [[2, 4, { crit: true }], [1, 7, { p: "bomb" }], [3, 6, { k: "i" }], [4, 3, { k: "s" }], [0, 9, { crit: true }]];
// What just popped (its cells are empty on the board) and what drops out under it.
const POPPED = [[5, 4, 4], [4, 4, 4], [6, 3, 4], [6, 4, 4], [6, 5, 4]];
const FALLING = [[6, 6, 3], [6, 7, 3], [5, 9, 5]];
const AIM = -0.42;          // the aim, radians from straight up (negative: to the left wall and back)
const SIZE = { w: 1080, h: 540 };
const FIELD = { s: 1.62, right: 34, top: 18 }; // the field's scale and where it sits in the picture, css px
const QUALITY = 0.82;

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: SIZE.w, height: SIZE.h }, deviceScaleFactor: 2, reducedMotion: "no-preference" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/bubbleworks/index.html`);
await page.waitForFunction(() => window.Bubbleworks);
await page.evaluate(() => document.fonts.ready);

await page.evaluate(async ({ ROWS, SPECIAL, POPPED, FALLING, AIM, FIELD }) => {
  const { Renderer } = await import("./src/render.js");
  const { Grid, trace } = await import("./src/grid.js");
  const { CONFIG } = await import("./src/config.js");
  let seed = 23;
  Math.random = () => ((seed = (seed * 48271) % 2147483647) / 2147483647); // sparks and falling bubbles

  const grid = new Grid(0);
  ROWS.forEach((row, r) => [...row].forEach((ch, c) => { if (ch !== ".") grid.set(r, c, { c: +ch, k: "n" }); }));
  for (const [r, c, extra] of SPECIAL) Object.assign(grid.get(r, c), extra);
  const game = {
    grid, offset: 0, mode: "levels", scroll: 0, status: "play", current: 3, next: 5,
    aim: (a) => trace(grid, CONFIG.width / 2, CONFIG.launchY, a, false),
    armedPower: () => null,
  };

  // A canvas of its own over the whole page; everything else out of sight.
  document.querySelectorAll("body > *").forEach((el) => (el.style.display = "none"));
  const cv = document.createElement("canvas");
  cv.style.cssText = "position:fixed;inset:0;display:block";
  document.body.append(cv);
  const R = new Renderer(cv);
  R.resize();
  R.s = FIELD.s;
  R.ox = R.w - CONFIG.width * FIELD.s - FIELD.right;
  R.oy = FIELD.top;
  R.setGame(game);

  const at = (r, c, b) => ({ x: grid.x(r, c), y: grid.y(r), b: b || { c: 0, k: "n" } });
  const t0 = 10;
  R.lastT = t0;
  R.onEvents([
    { type: "pop", list: POPPED.map(([r, c, col]) => at(r, c, { c: col, k: "n" })) },
    { type: "drop", list: FALLING.map(([r, c, col]) => at(r, c, { c: col, k: "n" })) },
    { type: "points", x: grid.x(5, 4), y: grid.y(5) - 6, points: 340 },
  ], t0, game);
  for (const [r, c] of [...POPPED, ...FALLING]) grid.set(r, c, null);
  R.shakeUntil = 0;
  // Step a few frames by hand so the sparks and the falling bubbles are on their way.
  for (let i = 1; i <= 4; i++) R.draw(game, { angle: AIM, full: false, danger: 0 }, t0 + i * 0.02);
}, { ROWS, SPECIAL, POPPED, FALLING, AIM, FIELD });

const png = await page.screenshot({ clip: { x: 0, y: 0, width: SIZE.w, height: SIZE.h } });
const webp = await page.evaluate(async ({ url, q, w }) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  const out = document.createElement("canvas");
  out.width = w; out.height = Math.round((w * img.height) / img.width);
  out.getContext("2d").drawImage(img, 0, 0, out.width, out.height);
  return out.toDataURL("image/webp", q);
}, { url: "data:image/png;base64," + png.toString("base64"), q: QUALITY, w: SIZE.w });
await writeFile(COVER, Buffer.from(webp.split(",")[1], "base64"));
console.log("games/bubbleworks/cover.webp written");
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
