#!/usr/bin/env node
// Nook & Cranny's card in the hub and the picture in its menu: a still from the scene itself, without the things to
// find (that would give them away). Rerun it when the art or the scene changes (docs/HIDDEN-OBJECTS.md).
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
  Nook.start(true);
  const V = Nook.view, S = Nook.play.scene, cv = document.getElementById("cv");
  S.remove(S.items.map((t) => t.item));
  V.resize(0, 0, 1080, 540, 1, 160);
  V.s = 80; V.cx = 8.1; V.cy = 16.4; V.clamp();
  Nook.R.draw(S, V, 0);
  return cv.toDataURL("image/webp", 0.8).split(",")[1];
});
await writeFile(join(ROOT, "games", "nook", "cover.webp"), Buffer.from(b64, "base64"));
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
