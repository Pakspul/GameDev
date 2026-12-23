#!/usr/bin/env node
// Nook & Cranny's card in the hub: the same corner of the canal by day, by night and in winter, side by side, without
// the things to find (that would give them away). Rerun it when the art or the scene changes (docs/HIDDEN-OBJECTS.md).
//
//   npm run nook:cover      writes games/nook/cover.webp (1080 × 540)
import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 540 }, deviceScaleFactor: 1 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/nook/index.html`);
await page.waitForFunction(() => window.Nook);
if (!(await page.evaluate(() => Nook.ready))) problems.push("the art didn't load");
const b64 = await page.evaluate(async () => {
  const [{ Scene }, { View }] = await Promise.all(["scene", "view"].map((m) => import(`./src/${m}.js`)));
  Nook.start(); await new Promise((r) => setTimeout(r, 600));           // the canvas takes the size of the page
  const W = 1080, H = 540, cv = document.getElementById("cv"), out = document.createElement("canvas"), g = out.getContext("2d");
  out.width = W; out.height = H; Nook.R.live = false; Nook.R.hint = null;
  const looks = ["canal", "night", "winter"], cut = [-200, 390, 735, 1300], lean = 70;
  for (const [i, id] of looks.entries()) {
    const def = Nook.SCENES.find((s) => s.id === id), S = new Scene(def, def.things.filter((t) => !t.find).map((t) => ({ ...t, wants: undefined }))), V = new View(def.w, def.h);
    await Nook.R.prepare(def);
    V.resize(0, 0, W, H, 1, 160); V.s = 68; V.cx = 9.3; V.cy = 15.6; V.clamp();
    Nook.R.draw(S, V, 0);
    g.save(); g.beginPath(); g.moveTo(cut[i] + lean, 0); g.lineTo(cut[i + 1] + lean, 0); g.lineTo(cut[i + 1] - lean, H); g.lineTo(cut[i] - lean, H); g.clip(); g.drawImage(cv, 0, 0, W, H); g.restore();
    if (i) { g.strokeStyle = "#fff6e4"; g.lineWidth = 9; g.beginPath(); g.moveTo(cut[i] + lean, -9); g.lineTo(cut[i] - lean, H + 9); g.stroke(); }
  }
  return out.toDataURL("image/webp", 0.82).split(",")[1];
});
await writeFile(join(ROOT, "games", "nook", "cover.webp"), Buffer.from(b64, "base64"));
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
