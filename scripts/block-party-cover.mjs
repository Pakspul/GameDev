#!/usr/bin/env node
// Block Party's card in the hub: a still from the game itself. A staged board, drawn by the real renderer on
// the game's own party lights: jelly blocks in every colour, gems set in the board, a full row bursting with
// its gem flying off and a combo popping up, and the next piece held over the board with the line it would
// clear lit up. Rerun it when the look changes (docs/BLOCK-PARTY.md, "The hub's card").
//
//   npm run block-party:cover      writes games/block-party/cover.webp
//
// The same every time: the one frame is drawn at a fixed moment. Opens its own server, so `npm run dev`
// needn't be running.
import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const COVER = join(ROOT, "games", "block-party", "cover.webp");

// The board after the clear, row by row: 1–7 a block's colour, a–d a gem (ruby, sapphire, emerald, topaz)
// set in a block, "." empty.
const BOARD = [
  "55..33a7",
  "5...33.7",
  "........",
  "66.4..77",
  "6..44.b7",
  "2..c..17",
  "22.1..11",
  "1111.d11",
];
const CLEARED = { row: 2, cells: "1234b671", combo: 3, points: 240 }; // the row bursting, as it was
const HELD = { s: 13, c: 6, r: 6, c0: 4 };   // the piece in hand (shape 13: a small corner) and where it would land
const BOX = { w: 1080, h: 540 };
const BOARD_AT = { size: 520, right: 46, top: 10 }; // the board's size and place in the picture, css px
const QUALITY = 0.82;

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: BOX.w, height: BOX.h }, deviceScaleFactor: 2, reducedMotion: "reduce" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/block-party/index.html`);
await page.waitForFunction(() => window.BlockParty);
await page.evaluate(() => document.fonts.ready);

await page.evaluate(async ({ BOARD, CLEARED, HELD, BOARD_AT }) => {
  const { Board } = await import("./src/core.js");
  const { CONFIG } = await import("./src/config.js");
  const N = CONFIG.size, gem = (ch) => "abcd".indexOf(ch) + 1;
  const g = new Board({ mode: "classic", seed: 1 });
  BOARD.forEach((row, r) => [...row].forEach((ch, c) => {
    const i = r * N + c;
    if (ch === ".") return;
    g.gems[i] = gem(ch);
    g.cells[i] = g.gems[i] ? 1 : +ch;
  }));
  g.tray = [{ s: HELD.s, c: HELD.c, g: [] }, null, null];
  g.status = "play";

  // Only the canvas, on the body's own party lights.
  document.querySelectorAll("body > *:not(#cv)").forEach((el) => (el.style.display = "none"));
  const R = BlockParty.renderer;
  R.resize();
  const bs = BOARD_AT.size, pad = Math.round(bs * 0.022);
  Object.assign(R, { bs, pad, cell: (bs - 2 * pad) / N, bx: R.W - bs - BOARD_AT.right, by: BOARD_AT.top });
  R.tray = { x: R.bx, y: R.by + bs + 10, w: bs, h: bs * 0.34 };
  R.sprites.clear();
  R.setGame(g);

  const t0 = 20, row = CLEARED.row;
  const cells = [...CLEARED.cells].map((ch, c) => ({ i: row * N + c, c: gem(ch) ? 1 : +ch, g: gem(ch) }));
  // From the piece that filled it outward, as the game orders them.
  cells.sort((a, b) => Math.abs((a.i % N) - 4) - Math.abs((b.i % N) - 4));
  R.gemTarget = () => [R.bx + R.bs * 0.62, -40];
  R.onEvents([{ type: "clear", cells, at: [row, 4], points: CLEARED.points, combo: CLEARED.combo, lines: 1 }], t0);
  const [fx, fy] = R.fingerFor(g.tray[0], HELD.r, HELD.c0);
  R.drag = { t: 0, x: fx + R.cell * 0.3, y: fy - R.cell * 0.3, t0: 0 }; // in hand, not quite down yet
  R.draw(t0 + 0.2);
  // Nothing after this frame (the game's own loop would otherwise paint over it).
  R.draw = () => {};
}, { BOARD, CLEARED, HELD, BOARD_AT });

await page.waitForTimeout(100);
const png = await page.screenshot({ clip: { x: 0, y: 0, width: BOX.w, height: BOX.h } });
const webp = await page.evaluate(async ({ url, q, w }) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  const out = document.createElement("canvas");
  out.width = w; out.height = Math.round((w * img.height) / img.width);
  out.getContext("2d").drawImage(img, 0, 0, out.width, out.height);
  return out.toDataURL("image/webp", q);
}, { url: "data:image/png;base64," + png.toString("base64"), q: QUALITY, w: BOX.w });
await writeFile(COVER, Buffer.from(webp.split(",")[1], "base64"));
console.log("games/block-party/cover.webp written");
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
