#!/usr/bin/env node
// Lie Low's card in the hub: a still from an escape the autoplayer plays, at a moment with two hunters'
// cars close by, drawn by the game's own renderer. Rerun it when the look changes (docs/LIE-LOW.md).
//
//   npm run lie-low:cover      writes games/lie-low/cover.webp
import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const W = 540, H = 276;

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 600, height: 720 }, deviceScaleFactor: 2, reducedMotion: "reduce" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/lie-low/index.html`);
await page.waitForFunction(() => window.LieLow);
await page.evaluate(() => Promise.all([600, 800].map((w) => document.fonts.load(`${w} 12px "Barlow Semi Condensed"`))));
const clip = await page.evaluate(async ([W, H]) => {
  const { Game } = await import("./src/core.js"), { autoplay } = await import("./src/bot.js"), { Renderer } = await import("./src/render.js");
  // The first escape with a daytime moment in the middle of the map, two cars in sight and a few traces.
  let g;
  search: for (let s = 1; ; s++) {
    const all = autoplay(new Game(s, "hard")).toJSON();
    for (let k = 10; k < all.log.length; k++) {
      g = Game.load({ ...all, log: all.log.slice(0, k) });
      const me = g.map.towns[g.town];
      if (g.status === "play" && !g.friendIntel && g.slot % 4 < 2 && me.x > 60 && me.x < 80 && me.y > 40 && me.y < 80 && g.sees().length >= 2 && g.sees().every((t) => t.at !== g.town)) break search;
    }
  }
  document.body.innerHTML = '<main id="mapBox" style="position:fixed;inset:0"><canvas id="still" style="width:100%;height:100%;display:block"></canvas></main>';
  const R = new Renderer(document.getElementById("still"));
  R.setMap(g.map); R.layout(); R.play({ game: g, sel: -1, time: 0, anim: null, belief: null });
  const [x, y] = R.at(g.town);
  return { x: Math.max(0, Math.min(600 - W, x - W * 0.72)), y: y - H * 0.55, width: W, height: H };
}, [W, H]);
const png = await page.screenshot({ clip });
const webp = await page.evaluate(async (url) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  const out = document.createElement("canvas");
  out.width = img.width; out.height = img.height;
  out.getContext("2d").drawImage(img, 0, 0);
  return out.toDataURL("image/webp", 0.8);
}, "data:image/png;base64," + png.toString("base64"));
await writeFile(join(ROOT, "games", "lie-low", "cover.webp"), Buffer.from(webp.split(",")[1], "base64"));
console.log("games/lie-low/cover.webp written");
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
