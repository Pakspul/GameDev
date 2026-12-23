#!/usr/bin/env node
// How hard is a Nook & Cranny scene? For every item to find: how much of it shows, how big it is, and how much it
// stands out: the colour distance (Lab) from its own pixels to the nearest colour just around it. A duck on grey
// stone scores 30 or more, one among yellow tulips under 10. Also a sheet with a cut-out of each, to judge by eye.
//
//   npm run nook:seek                     the canal: prints the table; writes test-results/nook-seek-canal.png
//   npm run nook:seek -- harbour mill 3   these places; a number is a later round (hidden again)
//   npm run nook:seek -- all --short      every place, only the averages
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 500, height: 500 }, deviceScaleFactor: 1 });
await page.goto(`http://127.0.0.1:${server.address().port}/games/nook/index.html`);
await page.waitForFunction(() => window.Nook);
await page.evaluate(() => Nook.ready);
const args = process.argv.slice(2), seed = +args.find((a) => /^\d+$/.test(a)) || 0, all = await page.evaluate(() => Nook.SCENES.map((s) => s.id));
const ids = args.includes("all") ? all : args.filter((a) => all.includes(a));
mkdirSync(join(ROOT, "test-results"), { recursive: true });
for (const id of ids.length ? ids : ["canal"]) {
const { rows, png } = await page.evaluate(async ([id, seed]) => {
  const [{ Scene }, { roundOf }, { View }] = await Promise.all(["scene", "hide", "view"].map((m) => import(`./src/${m}.js`)));
  const def = Nook.SCENES.find((s) => s.id === id);
  await Nook.R.prepare(def); Nook.R.live = false; Nook.choose(id);
  await new Promise((r) => setTimeout(r, 900));
  const S = new Scene(def, roundOf(def, seed)).openAll(), V = new View(def.w, def.h), cv = document.getElementById("cv"), N = 240, U = 80, MASK = S.mapW / S.w;
  const lin = (c) => ((c /= 255) <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4), f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const lab = (r, g, b) => { r = lin(r); g = lin(g); b = lin(b); const x = f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505), y = f(0.2126 * r + 0.7152 * g + 0.0722 * b), z = f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089); return [116 * y - 16, 500 * (x - y), 200 * (y - z)]; };
  const cols = 8, sheet = document.createElement("canvas"), o = sheet.getContext("2d");
  sheet.width = cols * (N + 6); sheet.height = Math.ceil(S.items.length / cols) * (N + 6);
  const c = document.createElement("canvas"); c.width = c.height = 500; const g = c.getContext("2d", { willReadFrequently: true });
  const rows = [];
  for (const t of S.items) {
    const p = S.seen(t.item);
    V.resize(0, 0, 500, 500, 1, 160); V.max = 200; V.s = U; V.cx = p.x; V.cy = p.y; V.clamp();
    Nook.R.draw(S, V, 0);
    g.drawImage(cv, 0, 0);
    const [px, py] = V.toPage(p.x, p.y), d = g.getImageData(0, 0, 500, 500).data, own = [], near = [];
    for (let y = -70; y <= 70; y += 3) for (let x = -70; x <= 70; x += 3) {
      const X = Math.round(px + x), Y = Math.round(py + y);
      if (X < 0 || Y < 0 || X > 499 || Y > 499) continue;
      const [sx, sy] = V.toScene(X, Y), v = S.map[Math.floor(sy * MASK) * S.mapW + Math.floor(sx * MASK)], i = (Y * 500 + X) * 4;
      (v === t.i + 1 ? own : near).push(lab(d[i], d[i + 1], d[i + 2]));
    }
    // the nearest tenth, not the one nearest pixel: a single yellow speck doesn't hide a duck
    const out = own.map((a) => { const q = near.map((b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])).sort((a, b) => a - b); return q[Math.floor(q.length * 0.04)]; });
    const [, , w, h] = S.box(t), n = rows.length;
    rows.push({ o: t.o, x: t.x, y: t.y, shows: p.part, size: Math.max(w, h), out: out.reduce((a, b) => a + b, 0) / out.length });
    o.drawImage(c, Math.max(0, Math.min(500 - N, px - N / 2)), Math.max(0, Math.min(500 - N, py - N / 2)), N, N, (n % cols) * (N + 6), Math.floor(n / cols) * (N + 6), N, N);
    o.font = "bold 18px sans-serif"; o.fillStyle = "#fff"; o.strokeStyle = "#000"; o.lineWidth = 4;
    for (const m of ["strokeText", "fillText"]) o[m](`${n} ${t.o} ${rows[n].out.toFixed(0)}`, (n % cols) * (N + 6) + 6, Math.floor(n / cols) * (N + 6) + 20);
  }
  return { rows, png: sheet.toDataURL("image/png").split(",")[1] };
}, [id, seed]);
if (!args.includes("--short")) for (const [i, r] of rows.entries()) console.log(`${String(i).padStart(3)} ${r.o.padEnd(13)} ${`${r.x.toFixed(2)}, ${r.y.toFixed(2)}`.padEnd(13)} shows ${String(Math.round(r.shows * 100)).padStart(3)}%   size ${r.size.toFixed(2)}   stands out ${r.out.toFixed(0)}`);
const mean = (k) => rows.reduce((n, r) => n + r[k], 0) / rows.length;
console.log(`${id}: ${rows.length} items: ${Math.round(mean("shows") * 100)}% shows, size ${mean("size").toFixed(2)}, stands out ${mean("out").toFixed(1)}`);
await writeFile(join(ROOT, "test-results", `nook-seek-${id}.png`), Buffer.from(png, "base64"));
}
await browser.close();
server.close();
