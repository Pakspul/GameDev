#!/usr/bin/env node
// Jade Pavilion's card in the hub: a still from the game itself. A Dragon table, drawn by the real game in a headless
// browser on the right of the card and seen a little lower and from the side, as a golden pair lifts off the top of
// the stack in a shower of gold while the next tile is already picked up. Rerun it when the look of the table changes
// (docs/JADE-PAVILION.md, "The hub's card").
//
//   npm run jade:cover                 candidates into test-results/jade-cover/ (with sheet.html)
//   npm run jade:cover -- --pick 12    the same run, and candidate 12 becomes games/jade-pavilion/cover.webp
//   --diff garden --level 4 --yaw 0.3 --pitch 0.8 --zoom 0.9 --aim-x 0.5 --aim-y 0.2   to try another table or view
//
// The same every time: the table is the game's own generated level, the pair that goes is picked by a fixed rule,
// Math.random is seeded (the felt, the sparks) and the page's clock is Playwright's (paused, and stepped). The only
// staging: the two tiles that go are made the level's golden pair, and a third tile is picked up. The game keeps
// everything inside one closure, so the script serves game.js with one line added at its end that hands it what it
// needs; nothing else about the game changes. Opens its own server, so `npm run dev` needn't be running.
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
const OUT = join(ROOT, "test-results", "jade-cover");
const COVER = join(ROOT, "games", "jade-pavilion", "cover.webp");

const SCENE = {
  css: { w: 540, h: 270 },            // the picture at 2×: 1080 × 540, like the other cards
  diff: opt("--diff", "dragon"), level: Number(opt("--level", 6)), // tall stacks, about 124 tiles
  view: { yaw: Number(opt("--yaw", 0.42)), pitch: Number(opt("--pitch", 0.62)) }, // radians; the game starts at 0 and 1.08
  zoom: Number(opt("--zoom", 0.84)),  // of the fit (smaller is closer)
  // Where the pair is moved to (-1 to 1 across and up the picture): up and to the right, clear of the card's title
  // and blurb, which take the bottom left and, on a phone, the whole width under the title
  aim: { x: Number(opt("--aim-x", 0.42)), y: Number(opt("--aim-y", 0.24)) },
  hold: 300,                          // ms between picking up the first tile of the pair and its match
  shots: 48, gap: 16,                 // candidates, and ms between them, from the match
  quality: 0.74,                      // webp
};

await mkdir(OUT, { recursive: true });
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: SCENE.css.w, height: SCENE.css.h }, deviceScaleFactor: 2 });
const problems = [];
page.on("pageerror", (e) => problems.push(e.message));
page.on("console", (m) => { if (m.type() === "error") problems.push(m.text()); });
const src = await readFile(join(ROOT, "games", "jade-pavilion", "game.js"), "utf8");
const end = src.lastIndexOf("})();");
if (end < 0) throw new Error("games/jade-pavilion/game.js no longer ends its closure with })(); see the comment at the top of this script");
await page.route("**/games/jade-pavilion/game.js", (route) =>
  route.fulfill({ contentType: "text/javascript", body: src.slice(0, end) + "window.JadeCover = { G, cam, camera, match, bounds: () => bounds, settle() { for (const p of parts) scene.remove(p.pts); parts.length = 0; sparkT = 0.6; } };\n" + src.slice(end) }));
await page.clock.install({ time: new Date("2026-12-05T12:00:00") });
await page.addInitScript((S) => {
  localStorage.setItem("jade-pavilion-v1", JSON.stringify({ v: 1, settings: { highlight: true, sound: false, theme: "jade" } }));
  let s = 11; // the felt's grain and the sparks
  Math.random = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  // The game's own way back into a table (window.claude.hot, as after a reload in the editor): the level the game
  // would deal for this tier and number on a wide screen (games/jade-pavilion/game.js, "startLevel"), opened straight away.
  window.claude = { hot: { ready: (fn) => {
    const lv = generateLevel(S.diff, S.level, false, `${S.diff}-${S.level}`);
    fn({ game: { diffKey: S.diff, level: S.level, name: lv.name, spec: lv.tiles.map((p) => [p.x, p.y, p.z, p.face, 1, p.golden ? 1 : 0]) } });
  } } };
}, SCENE);
await page.goto(`http://127.0.0.1:${server.address().port}/games/jade-pavilion/index.html`);
await page.addStyleTag({ content: `.hud-top,.toolbar,#toast,#banner,#incense,#fx,.overlay,.gnav-bar,.gnav-drawer{display:none!important}` });
await page.clock.runFor(3500); // the fonts (the game waits for them, at most 2.6 s) and the face textures
await page.waitForFunction(() => window.JadeCover && window.JadeCover.G.loaded, null, { timeout: 30000 });
await page.clock.pauseAt(new Date("2026-12-05T12:01:00")); // from here on the clock only moves when the script says so

const staged = await page.evaluate((S) => {
  const { G, cam, camera } = window.JadeCover, W = innerWidth, H = innerHeight;
  // Until the clock was paused the page ran in real time, so how many sparkles the level's own golden pair has thrown
  // so far differs from run to run: those go, and the sparks start again from a fixed seed
  window.JadeCover.settle();
  let seed = 23;
  Math.random = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  // The view: the table turned and seen lower than the game's own. The game's own fit leaves room for its bars, which
  // take up all of a page this low, so the distance is fitted here: the whole table just inside the picture, then
  // brought in (zoom).
  cam.yaw = cam.tYaw = S.view.yaw; cam.pitch = cam.tPitch = S.view.pitch; cam.zoom = cam.tZoom = 1;
  const place = (r) => {
    camera.position.set(Math.sin(cam.yaw) * Math.cos(cam.pitch) * r, 0.4 + Math.sin(cam.pitch) * r, Math.cos(cam.yaw) * Math.cos(cam.pitch) * r);
    camera.lookAt(0, 0.4, 0); camera.updateMatrixWorld();
  };
  const b = window.JadeCover.bounds(), corners = [];
  [b.x0, b.x1].forEach((x) => [b.z0, b.z1].forEach((z) => [0, b.y1].forEach((y) => corners.push(new THREE.Vector3(x, y, z)))));
  let lo = 3, hi = 200;
  for (let k = 0; k < 40; k++) {
    const mid = (lo + hi) / 2; place(mid);
    if (corners.every((v) => { const q = v.clone().project(camera); return Math.abs(q.x) < 0.96 && Math.abs(q.y) < 0.92 && q.z < 1; })) hi = mid; else lo = mid;
  }
  cam.base = hi; cam.zoom = cam.tZoom = S.zoom; place(cam.base * cam.zoom);
  const scr = (t) => { const v = t.group.position.clone(); v.y += 0.4; return v.project(camera); };
  // The pair that goes: two free tiles with the same face, as high as they come, near the middle and front of the
  // table and not too far apart. They become the level's golden pair (the gold backs, the sparkle and the gold burst).
  const free = G.tiles.filter((t) => t.alive && t.free), byKey = {};
  free.forEach((t) => (byKey[t.key] = byKey[t.key] || []).push(t));
  let best = null;
  for (const list of Object.values(byKey)) for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
    const a = list[i], b = list[j], sa = scr(a), sb = scr(b);
    if ([sa, sb].some((s) => Math.abs(s.x) > 0.8 || Math.abs(s.y) > 0.75)) continue;
    const mx = (sa.x + sb.x) / 2, my = (sa.y + sb.y) / 2, apart = Math.hypot(sa.x - sb.x, sa.y - sb.y);
    const score = (a.z + b.z) * 2 - Math.abs(mx) * 3 - Math.abs(my) * 2 - Math.abs(apart - 0.35) * 2 - (a.key === "F" || a.key === "S" ? 1 : 0);
    if (!best || score > best.score + 1e-9) best = { a, b, mx, my, score };
  }
  if (!best) return null;
  // Then the whole table is moved (a view offset, so the light and the perspective stay as they are) to put the pair
  // where the card has room for it
  camera.setViewOffset(W, H, -(S.aim.x - best.mx) * W / 2, (S.aim.y - best.my) * H / 2, W, H);
  camera.updateMatrixWorld();
  // The tile backs share two materials, the plain one and the golden (metal) one; the level's own golden pair goes plain
  const backs = [...new Set(G.tiles.map((t) => t.pivot.children[0].material))];
  const goldMat = backs.find((m) => m.metalness > 0.5), backMat = backs.find((m) => m.metalness <= 0.5);
  if (!goldMat || !backMat) return null;
  G.tiles.forEach((t) => { const g = t === best.a || t === best.b; t.golden = g; t.pivot.children[0].material = g ? goldMat : backMat; });
  // The next tile picked up: a free one in front, away from the pair
  const sm = scr(best.a), sn = scr(best.b);
  const next = free.filter((t) => t !== best.a && t !== best.b && t.key !== best.a.key)
    .map((t) => ({ t, s: scr(t) }))
    .filter(({ s }) => Math.abs(s.x) < 0.75 && s.y > -0.7 && s.y < 0.6 && Math.min(Math.hypot(s.x - sm.x, s.y - sm.y), Math.hypot(s.x - sn.x, s.y - sn.y)) > 0.3)
    .sort((p, q) => q.t.z - p.t.z || p.s.y - q.s.y)[0];
  window.JadeCover.pair = [best.a.i, best.b.i]; window.JadeCover.next = next ? next.t.i : -1;
  return { pair: [best.a.key, best.a.z, best.b.z], next: next ? next.t.key : null };
}, SCENE);
if (!staged) throw new Error("no free pair in the picture: try another --level or view");
console.log("pair", staged.pair, "next", staged.next);

// The first tile of the pair picked up, as a player would, then the match; the next tile is picked up halfway
await page.evaluate(() => { const J = window.JadeCover; J.G.sel = J.G.tiles[J.pair[0]]; });
await page.clock.runFor(SCENE.hold);
const shots = [];
let t = 0;
await page.evaluate(() => { const J = window.JadeCover; J.match(J.G.tiles[J.pair[0]], J.G.tiles[J.pair[1]]); });
for (let n = 0; n < SCENE.shots; n++) {
  const at = n * SCENE.gap;
  await page.clock.runFor(at - t + 1); t = at + 1;
  if (n === 8) await page.evaluate(() => { const J = window.JadeCover; if (J.next >= 0) J.G.sel = J.G.tiles[J.next]; });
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
    console.log(`games/jade-pavilion/cover.webp ← candidate ${n}`);
  }
}
await writeFile(join(OUT, "sheet.html"), `<!doctype html><title>Jade Pavilion cover</title><body style="margin:0;background:#0c1612;color:#f1e7cf;font:14px system-ui;display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:8px;padding:8px">`
  + shots.map((s, i) => `<figure style="margin:0"><img src="${s}" style="width:100%;display:block"><figcaption>${i}</figcaption></figure>`).join(""));
console.log(`${shots.length} candidates in ${OUT} (sheet.html)${PICK === null ? "; pick one with --pick <n>" : ""}`);
await browser.close();
server.close();
if (problems.length) { console.error(problems.join("\n")); process.exit(1); }
