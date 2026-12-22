#!/usr/bin/env node
// Goldseam's cover: games/goldseam/cover.webp, the still on the hub's card and at the top of the game's menu.
// The pots in it are the game's own: a headless Chromium builds them with the game's code (src/), writes their
// geometry and paintings to test-results/goldseam-cover/, and Blender (blender/goldseam/cover.py) sets them on the
// bench of the workshop and photographs them.
//
//   npm run goldseam:cover            # about three minutes; needs .blender-venv (see docs/GOLDSEAM.md)
//   ... goldseam-cover.mjs --preview  # quick and rough, into test-results/goldseam-cover/cover.png only
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), ".."), OUT = join(ROOT, "test-results/goldseam-cover");
mkdirSync(OUT, { recursive: true });

// Which pots, and which of their shards still lie on the bench.
const POTS = [
  { name: "hero", spec: { form: "ginger", paint: "tulips", pal: 0, clay: "buff", shards: 11, seed: 41, lost: 1, borrowed: 0 } },
  { name: "bowl", spec: { form: "chawan", paint: "enso", pal: 0, clay: "dark", shards: 9, seed: 7, lost: 0, borrowed: 0 } },
  { name: "open", spec: { form: "bowl", paint: "peach", pal: 0, clay: "white", shards: 8, seed: 12, lost: 0, borrowed: 0 }, out: 3 },
];

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(`http://127.0.0.1:${server.address().port}/games/goldseam/index.html`);
for (const p of POTS) {
  const r = await page.evaluate(async ({ spec, out }) => {
    const at = (m) => import(new URL("src/" + m, location.href));
    const [{ Game, FOOT }, mesh, { paintSheet, CLAYS }] = await Promise.all([at("core.js"), at("mesh.js"), at("paint.js")]);
    const g = new Game({ key: "cover", ...spec }), { V, F } = g, parts = [], round = (a) => Array.from(a, (x) => Math.round(x * 1e5) / 1e5);
    const loose = [];
    if (out) for (let i = g.count - 1; i >= 0 && loose.length < out; i--) if (F.cells[i].c[0] > -1.9 && F.cells[i].c[0] < 0.9) loose.push(i);
    const add = (geo, mats, place) => {
      const P = geo.attributes.position.array, N = geo.attributes.uv ? geo.attributes.uv.array : null, I = geo.index.array;
      for (const gr of geo.groups.length ? geo.groups : [{ start: 0, count: I.length, materialIndex: 0 }]) parts.push({ mat: mats[gr.materialIndex], place, p: round(P), uv: N && round(N), i: Array.from(I.slice(gr.start, gr.start + gr.count)) });
    };
    add(mesh.footGeometry(V, F), ["glaze", "clay"]);
    F.cells.forEach((c, i) => add(mesh.shardGeometry(V, F, i), g.kind[i] === "lost" ? ["gold", "gold"] : ["glaze", "clay"], loose.includes(i) ? { p: c.home.p, x: c.home.x, y: c.home.y, z: c.home.z } : null));
    F.edges.forEach((e, k) => { if (!loose.includes(e.a) && (e.b === FOOT || !loose.includes(e.b))) add(mesh.seamGeometry(V, F, k, false), ["gold"]); });
    const c = document.createElement("canvas"); c.width = 2048; c.height = 1536; paintSheet(c, V, spec.paint, spec.pal, spec.seed);
    return { parts, height: V.height, radius: V.radius, clay: CLAYS[spec.clay], sheet: c.toDataURL("image/png") };
  }, p);
  writeFileSync(join(OUT, p.name + ".png"), Buffer.from(r.sheet.split(",")[1], "base64"));
  delete r.sheet;
  writeFileSync(join(OUT, p.name + ".json"), JSON.stringify(r));
}
await browser.close(); server.close();
const b = spawnSync(join(ROOT, ".blender-venv/bin/python"), [join(ROOT, "blender/goldseam/cover.py"), ...process.argv.slice(2)], { stdio: "inherit" });
process.exit(b.status ?? 1);
