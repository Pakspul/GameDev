#!/usr/bin/env node
// Sortery's card in the hub: a still from Nuts & Bolts itself. A staged board, drawn by the real game in a
// headless browser: ten bolts in two rows, two of them already capped, and a move that finishes a third,
// so the pink nut spins down, the acorn drops on and the sparks fly, while the next orange nut is picked up.
// Rerun it when the art changes (docs/SORTERY.md, "The hub's card").
//
//   npm run sortery:cover                 candidates into test-results/sortery-cover/ (with sheet.html)
//   npm run sortery:cover -- --pick 12    the same run, and candidate 12 becomes games/sortery/cover.webp
//
// The same every time: the board is fixed, the page's clock is Playwright's (so every animation frame lands
// at the same moment) and Math.random is seeded for the sparks. Only the board and the taps are staged; what's
// on the screen is the game. Opens its own server, so `npm run dev` needn't be running.
import { createRequire } from "node:module";
import { mkdir, writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const opt = (f, d) => (args.includes(f) ? args[args.indexOf(f) + 1] : d);
const PICK = opt("--pick", null);
const OUT = join(ROOT, "test-results", "sortery-cover");
const COVER = join(ROOT, "games", "sortery", "cover.webp");

// Colours are Nuts & Bolts' COLORS: 0 heart, 1 bolt, 2 sun, 3 club, 4 diamond, 5 drop, 6 crown, 7 star.
// Bottom to top. Red and cyan are done; moving 7's top (pink) onto 3 finishes pink. The last bolt is the
// bought spare, with room for one nut (without it the game draws the empty pad where a spare would go).
const BOLTS = [
  [2, 5, 1, 1],
  [0, 0, 0, 0],
  [7, 3, 2],
  [6, 6, 6],
  [5, 2, 7, 1],
  [3, 5, 7],
  [4, 4, 4, 4],
  [3, 7, 6],
  [1, 5, 2, 3],
  [],
];
const SPARE = 1;
const SCENE = {
  css: { w: 540, h: 270 },   // the picture at 2× (the game's highest pixel ratio): 1080 × 540, like Ironwing's
  // The board on the right, so the card's title starts on the plain pegboard. The stage is about 1.2 : 1:
  // wide enough for two rows of five (narrower and the game makes three rows), narrow enough to fill its height.
  stage: { left: 0.4 },
  taps: [[7, 0], [3, 140], [0, 40]], // [bolt, ms after the previous tap]: the move, then the orange nut picked up
  shots: 40, gap: 20,                 // candidates, and ms between them, from the first tap
  quality: 0.82,                       // webp
};

const counts = {};
BOLTS.flat().forEach((c) => (counts[c] = (counts[c] || 0) + 1));
if (Object.values(counts).some((n) => n !== 4)) throw new Error("every colour needs four nuts: " + JSON.stringify(counts));
const caps = BOLTS.map((b, i) => (i >= BOLTS.length - SPARE ? 1 : 4));
const board = {
  mode: "level", diff: "medium", level: 7, type: "mixed", par: 18,
  caps, bolts: BOLTS, hid: BOLTS.map((b) => b.map(() => false)), keys: caps.map(() => -1), counts,
  history: [], spares: SPARE, hints: 0, won: false,
};
board.initial = { caps: caps.slice(), bolts: BOLTS.map((b) => b.slice()), hid: board.hid.map((b) => b.slice()), keys: board.keys.slice() };

await mkdir(OUT, { recursive: true });
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: SCENE.css.w, height: SCENE.css.h }, deviceScaleFactor: 2 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.clock.install({ time: new Date("2026-12-05T12:00:00") });
await page.addInitScript((b) => {
  localStorage.setItem("nutsbolts:progress", JSON.stringify({ [b.diff]: b.level }));
  localStorage.setItem("nutsbolts:current", JSON.stringify({ mode: "level", diff: b.diff, level: b.level }));
  localStorage.setItem("nutsbolts:state:level", JSON.stringify(b));
  let s = 7; // the sparks' seed
  Math.random = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
}, board);
await page.goto(`http://127.0.0.1:${server.address().port}/games/sortery/nuts-and-bolts/index.html`);
await page.addStyleTag({ content: `.topbar,.status,.toolbar,.overlay{display:none!important}#stage{position:fixed!important;inset:0 0 0 ${SCENE.stage.left * 100}%!important;margin:0!important}` });
await page.clock.runFor(1500);
const saved = () => page.evaluate(() => JSON.parse(localStorage.getItem("nutsbolts:state:level")));
if (JSON.stringify((await saved()).bolts) !== JSON.stringify(BOLTS)) throw new Error("the game didn't take the staged board");

// Where each bolt is on the screen: the game's layout() and camera, worked out again (games/sortery/nuts-and-bolts/
// game.js, "layout"). If that changes and a tap misses, the check after the taps says so.
const points = await page.evaluate((caps) => {
  const NUT = { depth: 0.3, bevel: 0.06 }, HN = NUT.depth + 2 * NUT.bevel, PITCH = HN + 0.012, BASE_TOP = 0.175, SX = 1.95, ROW_GAP = 0.3;
  const rowHeight = (cap) => cap * PITCH + 1.32, TILT = 11 * Math.PI / 180;
  const r = document.getElementById("stage").getBoundingClientRect(), aspect = r.width / r.height;
  const camera = new THREE.PerspectiveCamera(30, aspect, 0.1, 400), tanHalf = Math.tan(15 * Math.PI / 180), N = caps.length;
  let best = null;
  for (let cols = 1; cols <= N; cols++) {
    const rows = Math.ceil(N / cols), base = Math.floor(N / rows), extra = N % rows, counts = [];
    for (let k = 0; k < rows; k++) counts.push(base + (k < extra ? 1 : 0));
    let idx = 0, H = 0; const hs = [];
    for (let k = 0; k < rows; k++) { const rh = rowHeight(Math.max(...caps.slice(idx, idx + counts[k]))); hs.push(rh); H += rh; idx += counts[k]; }
    H += (rows - 1) * ROW_GAP;
    const dist = Math.max(H / 2 / tanHalf, Math.max(...counts) * SX / 2 / (tanHalf * aspect)) * 1.05 + 1.2;
    if (!best || dist < best.dist - 1e-6) best = { dist, counts, hs, H };
  }
  camera.position.set(0, Math.sin(TILT) * best.dist, Math.cos(TILT) * best.dist);
  camera.lookAt(0, 0, 0); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const out = []; let top = best.H / 2;
  best.counts.forEach((cnt, k) => {
    const baseY = top - best.hs[k] + 0.16;
    for (let j = 0; j < cnt; j++) {
      const v = new THREE.Vector3((j - (cnt - 1) / 2) * SX, baseY + 1, 0).project(camera); // a little above the base
      out.push({ x: r.left + (v.x + 1) / 2 * r.width, y: r.top + (1 - v.y) / 2 * r.height });
    }
    top -= best.hs[k] + ROW_GAP;
  });
  return out;
}, caps);
const tapAt = (i) => page.mouse.click(points[i].x, points[i].y);

const shots = [];
let t = 0, next = 0;
const plan = SCENE.taps.map(([bolt, ms]) => ({ bolt, at: (next += ms) }));
for (let i = 0; i < SCENE.shots; i++) {
  const at = i * SCENE.gap;
  for (const p of plan) if (p.at >= t && p.at <= at && !p.done) { await page.clock.runFor(p.at - t); t = p.at; await tapAt(p.bolt); p.done = true; }
  await page.clock.runFor(at - t + 1); t = at + 1;
  const png = await page.screenshot({ type: "png" });
  const url = await page.evaluate(async ({ b64, q }) => {
    const img = new Image(); img.src = "data:image/png;base64," + b64; await img.decode();
    const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
    c.getContext("2d").drawImage(img, 0, 0);
    return c.toDataURL("image/webp", q);
  }, { b64: png.toString("base64"), q: SCENE.quality });
  const name = String(i).padStart(2, "0") + ".webp";
  await writeFile(join(OUT, name), Buffer.from(url.split(",")[1], "base64"));
  shots.push(name);
  if (PICK !== null && Number(PICK) === i) {
    await writeFile(COVER, Buffer.from(url.split(",")[1], "base64"));
    console.log(`games/sortery/cover.webp ← candidate ${i}`);
  }
}
const after = await saved();
if (after.history.length !== 1 || after.bolts[SCENE.taps[1][0]].length !== 4) throw new Error("the staged move didn't happen: a tap missed its bolt");
await writeFile(join(OUT, "sheet.html"), `<!doctype html><title>Sortery cover</title><body style="margin:0;background:#241940;color:#fbf6ff;font:14px system-ui;display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:8px;padding:8px">`
  + shots.map((s, i) => `<figure style="margin:0"><img src="${s}" style="width:100%;display:block"><figcaption>${i}</figcaption></figure>`).join(""));
console.log(`${shots.length} candidates in ${OUT} (sheet.html)${PICK === null ? "; pick one with --pick <n>" : ""}`);
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
