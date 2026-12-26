#!/usr/bin/env node
// Wildpost's card in the hub: a still of the last stretch of a race, with everybody close to the lighthouse, drawn
// by the game's own renderer. Rerun it when the look changes (docs/WILDPOST.md).
//
//   npm run wildpost:cover      writes games/wildpost/cover.webp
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
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2, reducedMotion: "reduce" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/wildpost/index.html`);
await page.waitForFunction(() => window.Wildpost);
await page.evaluate(async () => {
  await document.fonts.load('700 12px "Zilla Slab"');
  const { Game } = await import("./src/core.js"), { think } = await import("./src/bot.js"), { Renderer } = await import("./src/render.js"), { place } = await import("./src/map.js");
  // The first race with three couriers near the lighthouse and nobody there yet, in weather that shows the lakes.
  let g;
  search: for (let s = 1; ; s++) {
    g = new Game(s, { tiles: 4, rivals: 3, level: "hard" });
    while (!g.over && !g.players.some((p) => p.there)) {
      const L = place(g.map.cells[g.map.finish[0]]), near = g.players.filter((p) => { const c = place(g.map.cells[p.at]), x = c[0] - L[0], y = c[1] - L[1]; return x > -4 && x < 3.5 && y > 1 && y < 5; });
      if (near.length >= 3 && ["clear", "sun"].includes(g.weather)) break search;
      g.act(think(g));
    }
  }
  const css = ' style="position:fixed;inset:0;width:100%;height:100%;display:block"></canvas>';
  document.body.innerHTML = '<canvas id="still"' + css + '<canvas id="ink"' + css;
  let R;
  const draw = () => R.draw({ game: g, pawns: g.players.map((p) => ({ i: p.i, p: R.P[p.at] })), crew: { who: 0, kinds: ["fox", "goat", "duckling", "hare"], do: "ready" }, time: 0, dt: 0, turn: -1 });
  R = new Renderer(document.getElementById("still"), document.getElementById("ink"), () => R.map && draw());
  R.setMap(g.map); R.layout();
  const [x, y] = R.P[g.map.finish[0]];
  if (!(await R.ready)) throw new Error("no 3D");
  R.cam = { x: x - 2.3, y: y + 1.25, s: 36 }; // the card's text goes on the left
  draw();
  await new Promise((ok) => setTimeout(ok, 400));
  draw();
});
const png = await page.screenshot();
const webp = await page.evaluate(async (url) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  const out = document.createElement("canvas");
  out.width = img.width; out.height = img.height;
  out.getContext("2d").drawImage(img, 0, 0);
  return out.toDataURL("image/webp", 0.8);
}, "data:image/png;base64," + png.toString("base64"));
await writeFile(join(ROOT, "games", "wildpost", "cover.webp"), Buffer.from(webp.split(",")[1], "base64"));
console.log("games/wildpost/cover.webp written");
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
