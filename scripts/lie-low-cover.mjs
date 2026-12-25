#!/usr/bin/env node
// Lie Low's card in the hub: a still from a game the autoplayer plays, at a moment with officers close by and
// traces found, drawn by the game's own renderer. Rerun it when the look changes (docs/LIE-LOW.md).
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
  // The first moment low in the middle of the town, with two officers close and two traces found.
  let g;
  search: for (let s = 1; ; s++) for (let k = 5; k < 30; k++) {
    g = autoplay(new Game(s, "hard"), "sly", k);
    if (g.status !== "run") continue;
    const me = g.map.spots[g.at], close = g.officers.filter((o) => g.map.to[o][g.at] <= 2).length;
    if (g.turn >= 4 && me.x > 80 && me.x < 125 && me.y > 60 && me.y < 145 && close >= 2 && g.now.asks.filter((q) => q.yes).length >= 2) break search;
  }
  document.body.innerHTML = '<main id="mapBox" style="position:fixed;inset:0"><canvas id="still" style="width:100%;height:100%;display:block"></canvas></main>';
  const R = new Renderer(document.getElementById("still"));
  R.setMap(g.map); R.layout();
  const me = g.map.spots[g.at];
  R.go(me.x, me.y, R.near * 0.62, true);
  const spots = g.options("walk"), recs = g.history.filter((r) => r.night === g.night);
  R.draw({ time: 0, sel: -1, home: -1, spots, ways: spots.map((s) => R.track("walk", g.at, s)), fakes: g.now.fakes, you: R.mid(g.at), officers: g.officers.map((c) => ({ p: R.corner(c) })), asks: g.now.asks.filter((q) => q.yes || q.t >= g.turn - 1),
    trail: recs.flatMap((r, i) => { const p = R.track(r.kind, r.from, r.to); return i ? p.slice(1) : p; }) });
  const [x, y] = R.mid(g.at);
  return { x: Math.max(0, Math.min(600 - W, x - W * 0.7)), y: Math.max(0, Math.min(720 - H, y - H * 0.5)), width: W, height: H };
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
