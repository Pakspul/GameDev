#!/usr/bin/env node
// Idle Miner's card in the hub: a still from the game itself, with the Blender models. A staged mine some way
// in: miners at work, the lift running, two excavators and the dynamite crate, the pit at 70 m in copper.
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
await page.evaluate(() => {
  const sim = IdleMiner.sim, s = sim.s;
  IdleMiner.freeze();
  s.cash = 1e9;
  s.plots[0].dug = 20 * 70; s.plots[0].depth = 70;
  for (const id of ["worker", "worker", "worker", "worker", "worker", "lift", "tools", "liftLevel", "liftLevel", "liftLevel", "liftLevel", "excavator", "excavator", "dynamite"]) sim.buy(0, id);
  s.player.x = 1.6; s.player.z = -7.4; s.player.bag = { n: 3, value: 30 };
  IdleMiner.setState("play");
  document.querySelectorAll("#hud, #shopBtn, #hint, #labels, .gnav-bar, #toast").forEach((el) => (el.style.display = "none"));
  // Run the site a while so everybody is somewhere along their way.
  for (let i = 0; i < 1300; i++) { sim.tick(0.1); sim.events.length = 0; }
});
await page.waitForTimeout(2500);
// Frame the pit from a little further back than in play, so the whole site fits the card.
await page.evaluate(() => { const v = IdleMiner.view; v.pinned = true; v.dist = 19; v.camTarget.set(0.4, -0.8, -2.8); });
await page.waitForTimeout(400);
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
