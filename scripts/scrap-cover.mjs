#!/usr/bin/env node
// Scrap Circuit's card in the hub: a still from the game itself. A practice race on Rustyard, driven by the real sim
// and drawn by the real renderer in a headless browser, from lower than in play so the cars are bigger: the pack
// racing right with their guns going, and the car just behind yours going up in a fireball. Rerun it when the look
// of the cars, the tracks or the effects changes (docs/SCRAP-CIRCUIT.md, "The hub's card").
//
//   npm run scrap:cover                 candidates, 1/15 s apart, into test-results/scrap-cover/ (with sheet.html)
//   npm run scrap:cover -- --pick 10    the same run, and candidate 10 becomes games/scrap-circuit/cover.webp
//   --track foundry --seed 9 --from 3.5 --wreck 4 --height 24 --shift 0.25   another track, race or view
//
// The same every time: the race has a fixed seed, Math.random is seeded (the sparks, the smoke) and the page's
// clock is Playwright's, paused: the script steps the race itself, two sim steps (1/120 s) a frame. The staging:
// every driver, yours too, drives as a bully (shoots and rams more) and the rivals start battered; at --wreck
// seconds the car just behind yours is wrecked; the camera sits right over the cars near yours (no look-ahead, lag
// or shake), and the picture is shifted right and down so they sit right of the card's title and below its play
// button. Opens its own server, so `npm run dev` needn't be running.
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
const OUT = join(ROOT, "test-results", "scrap-cover");
const COVER = join(ROOT, "games", "scrap-circuit", "cover.webp");

const SCENE = {
  css: { w: 540, h: 270 },              // the picture at 2×: 1080 × 540, like the other cards
  track: opt("--track", "rustyard"),
  seed: Number(opt("--seed", 7)),       // the race's seed
  car: opt("--car", "mule"),            // your car's class (the rivals in practice drive Mules and a Tin Can)
  from: Number(opt("--from", 4.5)),     // seconds of racing before the first candidate (after the lights)
  height: Number(opt("--height", 22)),  // the camera's height in metres (in play 32, and higher at speed)
  shift: Number(opt("--shift", 0.3)),   // the picture moved right by this part of its width…
  down: Number(opt("--down", 0.06)),    // …and down by this part of its height, clear of the card's play button
  worn: Number(opt("--worn", 0.3)),     // the rivals start with this share of their hp
  wreck: Number(opt("--wreck", 5)),     // at this many seconds of racing the car just behind yours is wrecked (0: none)
  ahead: args.includes("--ahead"),      // …or the one just in front
  near: Number(opt("--near", 16)),      // the camera keeps the cars this close to yours in the middle
  shots: 48, gap: Number(opt("--gap", 4)), // candidates, and frames (1/60 s) between them
  quality: 0.8,                         // webp
};

await mkdir(OUT, { recursive: true });
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: SCENE.css.w, height: SCENE.css.h }, deviceScaleFactor: 2 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push(m.text()); });
await page.clock.install({ time: new Date("2026-12-10T12:00:00") });
await page.addInitScript(() => {
  localStorage.setItem("scrap-circuit.v1", JSON.stringify({ v: 1, settings: { sound: false, haptics: false, full: false, fps: 60 } }));
  let s = 5;
  Math.random = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
});
await page.goto(`http://127.0.0.1:${server.address().port}/games/scrap-circuit/index.html`);
await page.clock.runFor(1500);
await page.waitForFunction(() => window.ScrapCircuit, null, { timeout: 30000 });
await page.clock.pauseAt(new Date("2026-12-10T12:01:00")); // from here on nothing moves unless the script says so
// Only the 3D view: no HUD, buttons, minimap or menus.
await page.addStyleTag({ content: `body>*:not(#cv){display:none!important}` });

await page.evaluate(async (S) => {
  const { CONFIG } = await import("./src/config.js");
  const { IDLE } = await import("./src/sim/race.js");
  const SC = window.ScrapCircuit, view = SC.view;
  await SC.carsLoaded;          // the cars made in Blender
  CONFIG.camera.height = S.height;
  SC.save.car.cls = S.car;
  SC.startRace({ track: S.track, laps: 4, tier: "medium", seed: S.seed }, "practice");
  const race = SC.race;
  race.autopilot = true;
  for (const c of race.cars) {
    c.ai.style = "bully";
    if (!c.player) c.hp = Math.max(1, Math.round(c.hpMax * S.worn)); // battered: they smoke, and a wreck comes sooner
  }
  // The middle of the pack around your car (the cars within S.near metres of it), for the camera.
  const pack = () => {
    const p = race.player, near = race.cars.filter((c) => Math.hypot(c.x - p.x, c.y - p.y) < S.near), m = { x: 0, y: 0 };
    for (const c of near) { m.x += c.x / near.length; m.y += c.y / near.length; }
    return m;
  };
  // The camera right over the pack, without the look-ahead, the lag or the shake of play (they'd differ per frame).
  const fc = view.camera;
  fc.update = (dt, m) => { fc.x = m.x; fc.y = m.y; fc.ax = fc.ay = fc.lift = 0; fc.shakeT = 0; fc.place(dt); };
  // Moving the picture: the camera keeps looking where it did, the frame is shifted.
  const cam = view.camera.cam, W = innerWidth, H = innerHeight;
  cam.setViewOffset(W, H, -S.shift * W, -S.down * H, W, H);
  const render = view.render.bind(view);
  window.Cover = {
    /** n frames of 1/60 s: two sim steps each, the effects and the camera moved on, drawn only if asked. */
    run(n, draw = false) {
      view.render = () => {};
      for (let i = 0; i < n; i++) {
        const ev = [];
        for (let k = 0; k < 2; k++) {
          // The wreck: the rival just behind your car (or, with --ahead, just in front), finished off.
          if (S.wreck > 0 && race.t >= S.wreck && !race.cars.some((c) => c.wrecked)) {
            const p = race.player, gap = (c) => (S.ahead ? c.dist - p.dist : p.dist - c.dist);
            const them = race.cars.filter((c) => c !== p && gap(c) > 0).sort((a, b) => gap(a) - gap(b));
            if (them.length) them[0].hurt(1e6, null, race.t);
          }
          race.step(IDLE); ev.push(...race.events); race.events.length = 0;
        }
        view.frame(1 / 60, race, ev, pack());
      }
      view.render = render;
      if (draw) view.render();
    },
  };
  window.Cover.run(Math.round((CONFIG.race.countdown + S.from) * 60));
}, SCENE);

const shots = [];
for (let i = 0; i < SCENE.shots; i++) {
  // Drawn and read in one go: the WebGL canvas keeps its picture only until the page shows it.
  const url = await page.evaluate(([n, q]) => { window.Cover.run(n, true); return document.getElementById("cv").toDataURL("image/webp", q); }, [i ? SCENE.gap : 0, SCENE.quality]);
  const name = String(i).padStart(2, "0") + ".webp";
  await writeFile(join(OUT, name), Buffer.from(url.split(",")[1], "base64"));
  shots.push(name);
  if (PICK !== null && Number(PICK) === i) {
    await writeFile(COVER, Buffer.from(url.split(",")[1], "base64"));
    console.log(`games/scrap-circuit/cover.webp ← candidate ${i}`);
  }
}
await writeFile(join(OUT, "sheet.html"), `<!doctype html><title>Scrap Circuit cover</title><body style="margin:0;background:#16181b;color:#f1ede4;font:14px system-ui;display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:8px;padding:8px">`
  + shots.map((s, i) => `<figure style="margin:0"><img src="${s}" style="width:100%;display:block"><figcaption>${i}</figcaption></figure>`).join(""));
console.log(`${shots.length} candidates in ${OUT} (sheet.html)${PICK === null ? "; pick one with --pick <n>" : ""}`);
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
