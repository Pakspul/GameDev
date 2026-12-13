#!/usr/bin/env node
// Tenfold's card in the hub: a still from the game itself. A staged honeycomb, drawn by the real renderer on
// the game's own felt: full stacks in every colour, a merge bursting in the middle, a wild tile and a frozen
// stack. Rerun it when the look changes (docs/TENFOLD.md, "The hub's card").
//
//   npm run tenfold:cover      writes games/tenfold/cover.webp
//
// The same every time: Math.random is seeded and the one frame is drawn at a fixed moment. Opens its own
// server, so `npm run dev` needn't be running.
import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const COVER = join(ROOT, "games", "tenfold", "cover.webp");

// Stacks by honeycomb cell (axial q, r): runs of [number, pieces], bottom first.
const STACKS = [
  [-1, -2, [[2, 3], [5, 4]]], [0, -2, [[7, 5]]], [1, -2, [[1, 4], [3, 2]]], [2, -2, [[6, 8]]],
  [-2, -1, [[4, 7]]], [-1, -1, [[8, 3], [1, 3]]], [1, -1, [[5, 9]]], [2, -1, [[2, 6]]], [3, -2, [[9, 4]]],
  [-2, 0, [[1, 5]]], [-1, 0, [[3, 8]]], [0, 0, [[9, 1]]], [1, 0, [[6, 4], [4, 3]]], [2, 0, [[12, 3]]],
  [-3, 1, [[5, 3]]], [-2, 1, [[6, 2], [2, 7]]], [-1, 1, [[10, 4]]], [1, 1, [[3, 5]]], [2, 1, [[8, 6]]],
  [-2, 2, [[7, 4]]], [-1, 2, [[4, 2], [99, 1]]], [0, 2, [[1, 8]]], [1, 2, [[11, 3]]],
];
const BOX = { left: 440, above: 250, below: 260, right: 20 }; // the crop around the board's middle, css px
const QUALITY = 0.82;

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1300, height: 720 }, deviceScaleFactor: 1.25, reducedMotion: "reduce" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/tenfold/index.html`);
await page.waitForFunction(() => window.Tenfold);
await page.evaluate(() => document.fonts.ready);

const clip = await page.evaluate(async ({ STACKS, BOX }) => {
  const { Hive } = await import("./src/hive.js");
  let seed = 11;
  Math.random = () => ((seed = (seed * 48271) % 2147483647) / 2147483647); // the sparks of the burst
  const g = new Hive(7);
  const at = (q, r) => g.cells.findIndex((c) => c.q === q && c.r === r);
  g.stacks = g.cells.map(() => []);
  for (const [q, r, runs] of STACKS) g.stacks[at(q, r)] = runs.flatMap(([v, n]) => Array(n).fill(v));
  g.ice = [at(1, 1)];
  g.tray = [null, null, null];
  document.querySelectorAll("#menu, #hud, #tools, #toast, .gnav-bar").forEach((el) => (el.style.display = "none"));
  const R = Tenfold.renderer;
  R.top = 0; R.bottom = 0; R.game = g;
  R.resize();
  R.sync();
  const t = performance.now() / 1000;
  const mid = at(0, 0), [x, y] = R.piecePos(mid, 0);
  R.pops.clear();
  R.burst(x, y - 6, "#ffd23f", 28, t, true);
  R.fx.push({ kind: "pts", x, y: y - 6, text: "+180", t0: t, life: 1.1, chain: 3 });
  // Draw that one moment, and nothing after it (the loop behind the menu would otherwise paint over it).
  R.draw(t + 0.2, {});
  const still = R.cv.toDataURL();
  R.draw = () => {};
  const img = new Image();
  img.src = still;
  await img.decode();
  const ctx = R.cv.getContext("2d");
  ctx.clearRect(0, 0, R.w, R.h);
  ctx.drawImage(img, 0, 0, R.w, R.h);
  const cx = R.centres[mid][0], cy = R.centres[mid][1];
  return { x: cx - R.hex.size * 6.2 - BOX.left, y: cy - BOX.above, width: R.hex.size * 12.4 + BOX.left + BOX.right, height: BOX.above + BOX.below };
}, { STACKS, BOX });

await page.waitForTimeout(100);
const png = await page.screenshot({ clip });
const webp = await page.evaluate(async ({ url, q }) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  const out = document.createElement("canvas");
  out.width = 1080; out.height = Math.round((1080 * img.height) / img.width);
  out.getContext("2d").drawImage(img, 0, 0, out.width, out.height);
  return out.toDataURL("image/webp", q);
}, { url: "data:image/png;base64," + png.toString("base64"), q: QUALITY });
await writeFile(COVER, Buffer.from(webp.split(",")[1], "base64"));
console.log("games/tenfold/cover.webp written");
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
