#!/usr/bin/env node
// Idle Miner's card in the hub: a still from the game itself, with the Blender models. The autoplayer runs the
// company for a while: dig sites that have grown into each other with workers, excavators and the drill rig, haulers
// on the roads, and the wash plants.
// Rerun it when the look changes (docs/IDLE-MINER.md, "The hub's card").
//
//   npm run idle-miner:cover      writes games/idle-miner/cover.webp (1080 × 540)
//
// Opens its own server, so `npm run dev` needn't be running.
import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const COVER = join(ROOT, "games", "idle-miner", "cover.webp");

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 1080, height: 540 }, deviceScaleFactor: 1 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.addInitScript(() => localStorage.clear());
await page.goto(`http://127.0.0.1:${server.address().port}/games/idle-miner/index.html`);
await page.waitForFunction(() => window.IdleMiner && IdleMiner.view.models);
await page.evaluate(async () => {
  const { Bot } = await import("./src/bot.js");
  const sim = IdleMiner.sim, bot = new Bot(sim);
  IdleMiner.freeze();
  for (let t = 0; t < 110 * 60; t += 0.25) { bot.step(0.25); sim.events.length = 0; }
  IdleMiner.setState("play");
  document.querySelectorAll("#hud, #shopBtn, #hint, #labels, .gnav-bar, #toast, #steps, #zoomBtn, #order, #panel").forEach((el) => (el.style.display = "none"));
});
await page.waitForTimeout(2500);
// Frame the sites, between the merged pits and a plant.
await page.evaluate(() => {
  const v = IdleMiner.view, sim = IdleMiner.sim, h = sim.shapes;
  const x = h.reduce((a, s) => a + s.x, 0) / h.length, z = h.reduce((a, s) => a + s.z, 0) / h.length;
  // The same distance as before the zoom went out to all the land (55% of the way from close to 140 m).
  const near = Math.max(18, Math.min(42, v.distFor(38))), far = Math.max(44, Math.min(140, v.distFor(110)));
  v.zoomAt(v.zoomFor(near + (far - near) * 0.55), null); v.zoomK = v.zoom; v.camTarget.set(x - 4, -1, z); v.goTo = null;
});
await page.waitForTimeout(3000);
const png = await page.screenshot({ type: "png" });
const webp = await page.evaluate(async (b64) => {
  const img = new Image();
  img.src = "data:image/png;base64," + b64;
  await img.decode();
  const c = document.createElement("canvas");
  c.width = img.width; c.height = img.height;
  c.getContext("2d").drawImage(img, 0, 0);
  return c.toDataURL("image/webp", 0.8).split(",")[1];
}, png.toString("base64"));
await writeFile(COVER, Buffer.from(webp, "base64"));
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
console.log("wrote", COVER, Math.round(Buffer.from(webp, "base64").length / 1024), "KB");
