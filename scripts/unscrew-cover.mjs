#!/usr/bin/env node
// Unscrew's card in the hub: a still from the game itself, with the realism house as the star. The medieval house
// (games/unscrew/real/house.glb) in free play, drawn by the real game in a headless browser, big on the right of
// the card, while a few screws on the roof turn out. Rerun it when the house or the screws change
// (docs/UNSCREW-BLENDER.md, "The hub's card").
//
//   npm run unscrew:cover                 candidates into test-results/unscrew-cover/ (with sheet.html)
//   npm run unscrew:cover -- --pick 12    the same run, and candidate 12 becomes games/unscrew/cover.webp
//
// The same every time: the level is free play with a fixed salt, the page's clock is Playwright's (paused, and
// stepped frame by frame) and Math.random is seeded (it turns the screws). Only the view and the taps are staged;
// what's on the screen is the game. Opens its own server, so `npm run dev` needn't be running.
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
const OUT = join(ROOT, "test-results", "unscrew-cover");
const COVER = join(ROOT, "games", "unscrew", "cover.webp");

const SCENE = {
  css: { w: 540, h: 270 },        // the picture at 2×: 1080 × 540, like Ironwing's and Sortery's
  model: "house", diff: "normal", salt: "cover",
  stage: { left: 0.36 },           // the house in the right part, so the card's title starts on the plain backdrop
  view: { az: 0.62, pol: 1.08, zoom: 0.62, lift: 0.7 }, // the camera: its angles, how close (of the game's fit), and how far above the model's middle it looks
  taps: 4,                         // screws that turn out, each one a little after the one before
  tapGap: 90,                      // ms between taps
  shots: 36, gap: 16,              // candidates, and ms between them, from the first tap
  quality: 0.84,                   // webp
};

await mkdir(OUT, { recursive: true });
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: SCENE.css.w, height: SCENE.css.h }, deviceScaleFactor: 2 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.clock.install({ time: new Date("2026-12-05T12:00:00") });
await page.addInitScript(() => {
  localStorage.setItem("unscrew.v2", JSON.stringify({ tipBottom: true, sound: false }));
  let s = 11; // turns the screws as they're placed
  Math.random = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
});
await page.goto(`http://127.0.0.1:${server.address().port}/games/unscrew/index.html`);
await page.addStyleTag({ content: `#hud,#tools,#viewBtn,#flipBtn,#fx,#toast,#menu,#loading,#modal,.gnav-bar,.gnav-drawer{display:none!important}` });
// The house loads over the network: let real time run until it's in, then stop the clock and step it.
await page.waitForFunction(() => typeof REAL !== "undefined");
await page.evaluate(() => REAL.load("house"));
await page.clock.pauseAt(new Date("2026-12-05T12:01:00"));

await page.evaluate((S) => {
  // The model on the right: the game frames it in what availRect() says is free
  availRect = () => ({ l: innerWidth * S.stage.left, t: 0, r: innerWidth, b: innerHeight });
  G.mode = "real"; G.diff = S.diff; G.level = 1; G.replay = true; G.free = { name: S.model, salt: S.salt };
  startLevel();
}, SCENE);
await page.clock.runFor(200);
if (!(await page.evaluate((m) => !!(LS && CUR && CUR.name === m), SCENE.model))) throw new Error(`the ${SCENE.model} didn't start`);

// The view, and the screws to tap: free ones facing the camera and up, in different colours, highest first (the roof)
const taps = await page.evaluate((S) => {
  fitCamera(true);
  orbit.az = S.view.az; orbit.pol = S.view.pol; orbit.dist = orbit.fit * S.view.zoom; orbit.target.y += S.view.lift; orbit.tw = null; orbit.auto = false;
  applyOrbit(); persp.updateMatrixWorld();
  const dir = V().subVectors(persp.position, orbit.target).normalize(), seen = new Set(), out = [];
  const cand = LS.screws.map((s, i) => ({ s, i })).filter(({ s }) => s.state === "in" && !s.hidden && !s.blocker && s.n.dot(dir) > 0.55 && s.n.y > 0.4);
  cand.sort((a, b) => b.s.p.y - a.s.p.y);
  for (const c of cand) { if (out.length >= S.taps) break; if (seen.has(c.s.color)) continue; seen.add(c.s.color); out.push(c.i) }
  return out;
}, SCENE);
if (taps.length < SCENE.taps) throw new Error(`only ${taps.length} screws to tap`);
await page.clock.runFor(500);

const shots = [];
let t = 0;
const plan = taps.map((i, k) => ({ i, at: k * SCENE.tapGap }));
for (let n = 0; n < SCENE.shots; n++) {
  const at = n * SCENE.gap;
  for (const p of plan) if (!p.done && p.at <= at) { await page.clock.runFor(p.at - t); t = p.at; await page.evaluate((i) => tapScrew(LS.screws[i]), p.i); p.done = true; }
  await page.clock.runFor(at - t + 1); t = at + 1;
  const png = await page.screenshot({ type: "png" });
  const url = await page.evaluate(async ({ b64, q }) => {
    const img = new Image(); img.src = "data:image/png;base64," + b64; await img.decode();
    const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
    c.getContext("2d").drawImage(img, 0, 0);
    return c.toDataURL("image/webp", q);
  }, { b64: png.toString("base64"), q: SCENE.quality });
  const name = String(n).padStart(2, "0") + ".webp";
  await writeFile(join(OUT, name), Buffer.from(url.split(",")[1], "base64"));
  shots.push(name);
  if (PICK !== null && Number(PICK) === n) {
    await writeFile(COVER, Buffer.from(url.split(",")[1], "base64"));
    console.log(`games/unscrew/cover.webp ← candidate ${n}`);
  }
}
const out = await page.evaluate(() => LS.removed);
if (out !== taps.length) throw new Error(`${out} screws came out, not ${taps.length}: a tap didn't take`);
await writeFile(join(OUT, "sheet.html"), `<!doctype html><title>Unscrew cover</title><body style="margin:0;background:#c9d8e6;color:#17212e;font:14px system-ui;display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:8px;padding:8px">`
  + shots.map((s, i) => `<figure style="margin:0"><img src="${s}" style="width:100%;display:block"><figcaption>${i}</figcaption></figure>`).join(""));
console.log(`${shots.length} candidates in ${OUT} (sheet.html)${PICK === null ? "; pick one with --pick <n>" : ""}`);
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
