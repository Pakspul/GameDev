#!/usr/bin/env node
// Ironwing's card in the hub: a still from the game itself. A staged scene, flown by the real engine and drawn by
// the real renderer: Europe 13's army base (runway, parked jets, helipad), a zeppelin drifting over it firing
// broadsides, Little Birds and Darts, SAM missiles with their smoke, and the ship beside the zeppelin's nose with
// seekers, rockets, hunter pods and the swarm special. Rerun it when the art changes (docs/IRONWING.md, "The
// hub's card").
//
//   npm run ironwing:cover                 candidates, 0.1 s apart, into test-results/ironwing-cover/ (with sheet.html)
//   npm run ironwing:cover -- --pick 12    the same run, and candidate 12 becomes games/ironwing/cover.webp
//
// The same every time: the world's seed is fixed and the scene is stepped frame by frame, so --pick finds the
// candidate you saw. Only the staging (the zeppelin kept alive, the ship held in place, the missiles) is made up;
// what's on the screen is the game. Opens its own server, so `npm run dev` needn't be running.
import { createRequire } from "node:module";
import { mkdir, writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const opt = (f, d) => (args.includes(f) ? args[args.indexOf(f) + 1] : d);
const PICK = opt("--pick", null);
const OUT = join(ROOT, "test-results", "ironwing-cover");
const COVER = join(ROOT, "games", "ironwing", "cover.webp");

const SCENE = {
  level: "europe-13",           // the base comes in at 1240–1820 on the map
  freeze: 1600,                 // the first candidate: the zeppelin is just over the base
  shots: 48, gap: 5,            // candidates, and steps (1/60 s) between them
  box: { w: 360, h: 180 },      // field units: the whole width, 2 : 1 (the card is about 2.2 : 1)
  px: 1080,                     // the picture's width in pixels
  quality: 0.8,                 // webp
};

await mkdir(OUT, { recursive: true });
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
// 540 css px wide at 2× (the renderer's highest): the field drawn at 3 pixels a unit. Reduced motion: no shake.
const page = await browser.newPage({ viewport: { width: 540, height: 1100 }, deviceScaleFactor: 2, reducedMotion: "reduce" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/games/ironwing/index.html`);
await page.waitForFunction(() => window.Ironwing);

await page.evaluate(async (S) => {
  const { LEVELS, getLevel } = await import("./src/levels/index.js");
  const L = getLevel(S.level);
  // Only the base, with the zeppelin timed to drift over it and more aircraft than the level has.
  const script = L.script.filter((e) => e.at >= 1240 && e.at < 1820 && e.wave !== "zeppelin").concat([
    { at: 1470, wave: "zeppelin", path: "drift", x: 215 },
    { at: 1540, wave: "littlebird", path: "swoopL", n: 2, gap: 0.3 },
    { at: 1590, wave: "dart", path: "dive", x: 90, n: 3, gap: 0.4 },
    { at: 1620, wave: "littlebird", path: "swoopR", n: 2, gap: 0.3 },
    { at: 1665, wave: "littlebird", path: "swoopL", n: 2, gap: 0.3 },
    { at: 1690, wave: "dart", path: "dive", x: 120, n: 3, gap: 0.35 },
    { at: 1715, wave: "littlebird", path: "swoopR", n: 2, gap: 0.3 },
  ]).sort((a, b) => a.at - b.at);
  LEVELS.cover = { ...L, id: "cover", hp: 6, boss: null, script };
  Object.assign(Ironwing.save.ship, {
    front: { id: "seekers", lv: 1 }, second: { id: "rockets", lv: 1 }, podL: { id: "hunter", lv: 1 }, podR: { id: "hunter", lv: 1 }, special: { id: "swarm", lv: 1 },
  });
  const random = Math.random;
  Math.random = () => 0.5; // the world's seed (the rules never use Math.random)
  try { Ironwing.start("cover", { ship: "max", god: true, enemies: true, speed: 4 }); } finally { Math.random = random; }
  Ironwing.autopilot(true, 4);
  document.querySelectorAll("#hud, #special, #toast, #hold").forEach((el) => (el.style.visibility = "hidden"));

  // The staging, inside the world's step. `budget`: steps left to run (none once the scene is frozen).
  const w = Ironwing.world, step = w.step.bind(w);
  const zep = () => { for (let i = 0; i < w.enemies.n; i++) if (w.enemies.items[i].type === "zeppelin") return w.enemies.items[i]; return null; };
  w.budget = Infinity;
  w.step = (input) => {
    if (w.budget <= 0) return;
    if (w.scroll >= S.freeze && w.budget === Infinity) { w.budget = 0; return; }
    w.budget--;
    const z = zep(), t = w.t;
    if (z && z.y > 0 && w.t % 1.1 < 1 / 60) w.launch(40 + w.rand() * 40, z.y + 120, -1 - w.rand() * 0.3); // a SAM off the picture
    if (z && z.y > 75 && t % 2.4 < 1 / 60) { w.ship.charge = 1; input.special = true; }
    step(input);
    if (z) { z.hp = z.max; z.flash = 0; } // alive, and its hull not lit up by every hit
    if (z && z.y > 30) { w.ship.x = 300; w.ship.y = z.y + 48; w.ship.podL.y = w.ship.podR.y = w.ship.y + 6; }
    w.pickups.clear(); // no coins all over the picture
  };
}, SCENE);
await page.waitForFunction(() => Ironwing.world.budget === 0, null, { timeout: 120000 });

const frame = () => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
const shots = [];
for (let i = 0; i < SCENE.shots; i++) {
  if (i) {
    await page.evaluate((n) => { Ironwing.world.budget = n; }, SCENE.gap);
    await page.waitForFunction(() => Ironwing.world.budget === 0);
  }
  await frame();
  const url = await page.evaluate((S) => {
    const w = Ironwing.world, f = Ironwing.field, cv = document.getElementById("cv"), d = cv.width / innerWidth, P = f.s * d;
    let z = null;
    for (let i = 0; i < w.enemies.n; i++) if (w.enemies.items[i].type === "zeppelin") z = w.enemies.items[i];
    const top = Math.max(0, Math.min(640 - S.box.h, (z ? z.y : 100) - 92)); // its fins and health bar just inside
    const out = document.createElement("canvas");
    out.width = S.px; out.height = Math.round(S.px * S.box.h / S.box.w);
    out.getContext("2d").drawImage(cv, f.x * d, f.y * d + top * P, S.box.w * P, S.box.h * P, 0, 0, out.width, out.height);
    return out.toDataURL("image/webp", S.quality);
  }, SCENE);
  const name = String(i).padStart(2, "0") + ".webp";
  await writeFile(join(OUT, name), Buffer.from(url.split(",")[1], "base64"));
  shots.push(name);
  if (PICK !== null && Number(PICK) === i) {
    await writeFile(COVER, Buffer.from(url.split(",")[1], "base64"));
    console.log(`games/ironwing/cover.webp ← candidate ${i}`);
  }
}
await writeFile(join(OUT, "sheet.html"), `<!doctype html><title>Ironwing cover</title><body style="margin:0;background:#151a24;color:#eef2fa;font:14px system-ui;display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:8px;padding:8px">`
  + shots.map((s, i) => `<figure style="margin:0"><img src="${s}" style="width:100%;display:block"><figcaption>${i}</figcaption></figure>`).join(""));
console.log(`${shots.length} candidates in ${OUT} (sheet.html)${PICK === null ? "; pick one with --pick <n>" : ""}`);
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
