#!/usr/bin/env node
// Outbound's card in the hub: a still from the game itself. A 3D shape level (Shapes mode, the arch), drawn by the real game
// in a headless browser on the right of the card, turned a little from its starting view, while a handful of free
// arrows slide out along their lanes. Rerun it when the look of the 3D board changes (docs/OUTBOUND.md, "The hub's card").
//
//   npm run outbound:cover                 candidates into test-results/outbound-cover/ (with sheet.html)
//   npm run outbound:cover -- --pick 12    the same run, and candidate 12 becomes games/outbound/cover.webp
//   --tier s-insane --level 12 --yaw 0.2 --pitch 0 --zoom 1   to try another level or view
//
// The same every time: the level is fixed, the arrows that go are picked by a fixed rule and the page's clock is
// Playwright's (paused, and stepped). The game keeps everything inside one closure, so the script serves game.js
// with one line added at its end that hands it the Game object; nothing else about the game changes.
// Opens its own server, so `npm run dev` needn't be running.
import { createRequire } from "node:module";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const opt = (f, d) => (args.includes(f) ? args[args.indexOf(f) + 1] : d);
const PICK = opt("--pick", null);
const OUT = join(ROOT, "test-results", "outbound-cover");
const COVER = join(ROOT, "games", "outbound", "cover.webp");

const SCENE = {
  css: { w: 540, h: 270 },          // the picture at 2×: 1080 × 540, like the other cards
  tier: opt("--tier", "s-hard"), level: Number(opt("--level", 10)), // the arch, 11 × 11 × 5: big arrows, a shape you know
  stage: { left: 0.4 },              // the shape in the right part, so the card's title starts on the plain board colour
  turn: { yaw: Number(opt("--yaw", 0.16)), pitch: Number(opt("--pitch", -0.04)) }, // radians, on top of the game's starting view
  zoom: Number(opt("--zoom", 1.1)),   // of the game's fit
  outs: 4, outGap: 45,               // free arrows that slide out, and ms between them
  shots: 30, gap: 16,                // candidates, and ms between them, from the first arrow
  quality: 0.86,                     // webp
};

await mkdir(OUT, { recursive: true });
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: SCENE.css.w, height: SCENE.css.h }, deviceScaleFactor: 2, colorScheme: "light" });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
const src = await readFile(join(ROOT, "games", "outbound", "game.js"), "utf8");
const end = src.lastIndexOf("})();");
if (end < 0) throw new Error("games/outbound/game.js no longer ends its closure with })(); see the comment at the top of this script");
await page.route("**/games/outbound/game.js", (route) =>
  route.fulfill({ contentType: "text/javascript", body: src.slice(0, end) + "window.OutboundCover = { Game };\n" + src.slice(end) }));
await page.clock.install({ time: new Date("2026-12-05T12:00:00") });
// The game's own way back into a level (window.claude.hot, as after a reload in the editor) opens it straight away
await page.addInitScript((S) => { window.claude = { hot: { ready: (fn) => fn({ game: { tier: S.tier, level: S.level } }) } }; }, SCENE);
await page.goto(`http://127.0.0.1:${server.address().port}/games/outbound/index.html`);
await page.addStyleTag({ content: `.gbar,.status,.gfoot,.toast,.loading,#overlay,.gnav-bar,.gnav-drawer{display:none!important}
  .boardwrap{position:fixed!important;inset:0 0 0 ${SCENE.stage.left * 100}%!important;margin:0!important}` });
await page.waitForFunction(() => window.OutboundCover && window.OutboundCover.Game.board3 && window.OutboundCover.Game.board3.lv, null, { timeout: 30000 });
await page.clock.pauseAt(new Date("2026-12-05T12:01:00"));

const outs = await page.evaluate((S) => {
  const b = window.OutboundCover.Game.board3, T3 = window.THREE;
  b.resize(true);
  b.zoom = S.zoom; b.turn = null;
  b.group.quaternion.copy(b.home)
    .premultiply(new T3.Quaternion().setFromAxisAngle(new T3.Vector3(1, 0, 0), S.turn.pitch))
    .premultiply(new T3.Quaternion().setFromAxisAngle(new T3.Vector3(0, 1, 0), S.turn.yaw));
  b.updateCam(); b.group.updateMatrixWorld(true);
  // The arrows to send out: free ones that show, mostly on faces turned to the camera, not too close together. A shape
  // level starts with few free arrows, so free arrows on the hidden faces are cleared first, without a show, the way a
  // player would, until enough are free on the front (or nothing more can go at the back).
  const facing = (id) => { const p = b.paths[id]; let f = 0; for (const n of p.N) f += n.clone().applyQuaternion(b.group.quaternion).z > 0.25 ? 1 : 0; return f / p.N.length; };
  const where = (id) => { const p = b.paths[id]; return b.body.localToWorld(p.P[Math.floor(p.P.length / 2)].clone()).project(b.cam); };
  let out = [], cleared = 0;
  for (;;) {
    const free = [];
    for (let id = 0; id < b.alive.length; id++) if (b.alive[id] && b.isFree(id)) free.push(id);
    out = [];
    for (const id of free.filter((id) => facing(id) > 0.6).sort((x, y) => facing(y) - facing(x) || x - y)) {
      const s = where(id);
      if (out.length >= S.outs || Math.abs(s.x) > 0.85 || Math.abs(s.y) > 0.85 || out.some((o) => Math.hypot(o.s.x - s.x, o.s.y - s.y) < 0.2)) continue;
      out.push({ id, s });
    }
    const back = free.filter((id) => facing(id) === 0);
    if (out.length >= S.outs || !back.length) break;
    b.dropSilently(back[0]); cleared++;
  }
  b.draw();
  return out.map((o) => o.id);
}, SCENE);
if (outs.length < 2) throw new Error(`only ${outs.length} free arrows to send out`);

const shots = [];
let t = 0;
const plan = outs.map((id, k) => ({ id, at: k * SCENE.outGap }));
for (let n = 0; n < SCENE.shots; n++) {
  const at = n * SCENE.gap;
  for (const p of plan) if (!p.done && p.at <= at) {
    await page.clock.runFor(p.at - t); t = p.at;
    await page.evaluate((id) => window.OutboundCover.Game.board3.remove(id), p.id); p.done = true;
  }
  await page.clock.runFor(at - t + 1); t = at + 1;
  const png = await page.screenshot({ type: "png" });
  const url = await page.evaluate(async ({ b64, q }) => {
    const img = new Image(); img.src = "data:image/png;base64," + b64; await img.decode();
    const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
    c.getContext("2d").drawImage(img, 0, 0);
    return c.toDataURL("image/webp", q);
  }, { b64: png.toString("base64"), q: SCENE.quality });
  const name = String(n).padStart(2, "0") + ".webp";
  await writeFile(join(OUT, name), Buffer.from(url.split(",")[1], "base64"));
  shots.push(name);
  if (PICK !== null && Number(PICK) === n) {
    await writeFile(COVER, Buffer.from(url.split(",")[1], "base64"));
    console.log(`games/outbound/cover.webp ← candidate ${n}`);
  }
}
await writeFile(join(OUT, "sheet.html"), `<!doctype html><title>Outbound cover</title><body style="margin:0;background:#dfe8e4;color:#1f2c34;font:14px system-ui;display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:8px;padding:8px">`
  + shots.map((s, i) => `<figure style="margin:0"><img src="${s}" style="width:100%;display:block"><figcaption>${i}</figcaption></figure>`).join(""));
console.log(`${shots.length} candidates in ${OUT} (sheet.html)${PICK === null ? "; pick one with --pick <n>" : ""}`);
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
