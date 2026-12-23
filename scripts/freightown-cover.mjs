#!/usr/bin/env node
// Freightown's card in the hub: a still from the game itself, with the Blender models, of a city the autoplayer built
// in 34 minutes: skyscrapers, towers, shops, the metro over the main street and trucks on the avenues.
// Rerun it when the look changes (docs/FREIGHTOWN.md, "The hub's card").
//
//   npm run freightown:cover      writes games/freightown/cover.webp (1080 × 540)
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
const COVER = join(ROOT, "games", "freightown", "cover.webp");

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 1080, height: 540 }, deviceScaleFactor: 1 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.addInitScript(() => localStorage.clear());
await page.goto(`http://127.0.0.1:${server.address().port}/games/freightown/index.html`);
await page.waitForFunction(() => window.Freightown && Freightown.ready);
await page.evaluate(async () => {
  const { Bot } = await import("./src/bot.js");
  Freightown.freeze(); new Bot(Freightown.city).run(34 * 60); Freightown.setState("play");
  document.querySelectorAll(".hud, #labels, .gnav-bar, #toast").forEach((el) => (el.style.display = "none"));
  // Frame a skyscraper, a little to the right: the card's text stands on the left.
  const l = [...Freightown.city.lots.values()].find((l) => l.lv === 3 && l.k), v = Freightown.view;
  v.dist = 112; v.az = 0.5; v.clock = 0.93; v.target.set((l.x - 47.5) * 4 - 16, 0, (l.y - 47.5) * 4 - 4);
});
await page.waitForTimeout(4000);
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
