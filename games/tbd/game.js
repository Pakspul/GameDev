// TBD, milestone M0: look around. Walk a dark, cold planet, scan, read the map, and compare four art styles.
// The world is in src/world.js (no browser), the styles in src/styles.js, the drawing in src/render.js.
// This file: input (a floating stick, pinch, keys), the hero and camera, discovering things, the HUD, the map,
// the start screen, and saving (localStorage "tbd.v1"). See docs/games/tbd/DESIGN.md.
import { World, DEEP, MAPPED, zoneLevel, ZONE, T } from "./src/world.js";
import { Renderer, drawIcon, ICON } from "./src/render.js";
import { STYLES, STYLE_IDS } from "./src/styles.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const KEY = "tbd.v1";
const CELL = 64;           // wu per map cell
const SPEED = 125;         // wu per second at full stick
const SCAN_R = 650, SCAN_TIME = 1.4, SCAN_COOLDOWN = 4;

// ---- Saving --------------------------------------------------------------------------------------------------------
function fresh(style) {
  return { v: 1, seed: (Math.random() * 4294967296) >>> 0, x: 46, y: 52, face: -0.7, style: style || "frost", zoom: 1, started: false, seen: [], found: [] };
}
function load() {
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.v === 1 && STYLES[s.style]) return s; } catch (e) { /* no save yet */ }
  return fresh();
}
let save = load();
function writeSave() {
  save.x = Math.round(hero.x); save.y = Math.round(hero.y); save.face = +hero.face.toFixed(2); save.zoom = +cam.zoom.toFixed(2);
  save.seen = [...seen];
  save.found = [...found].map(([id, f]) => [id, f.kind, Math.round(f.x), Math.round(f.y)]);
  try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* storage full or blocked: play on */ }
}

// ---- World, hero, camera -------------------------------------------------------------------------------------------
let world = new World(save.seed);
const renderer = new Renderer($("cv"), world);
renderer.setStyle(save.style);
const hero = { x: save.x, y: save.y, face: save.face, walk: 0 };
const cam = { x: hero.x, y: hero.y, zoom: save.zoom || 1 };
let seen = new Set(save.seen);
let found = new Map(save.found.map(([id, kind, x, y]) => [id, { kind, x, y }]));
let state = "menu";
let time = 0, last = 0, raf = 0, dirty = false, saveTimer = 0, senseTimer = 0;
let scan = null, scanReady = 0;
let pings = [];
let inDeep = Math.hypot(hero.x, hero.y) > DEEP;

// ---- Input: a floating stick, pinch to zoom, keys --------------------------------------------------------------------
const pointers = new Map();
let stick = null, pinch = null;
const keys = new Set();
const cv = $("cv");
cv.addEventListener("pointerdown", (e) => {
  if (state !== "play") return;
  cv.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 1) stick = { id: e.pointerId, x0: e.clientX, y0: e.clientY, dx: 0, dy: 0 };
  else if (pointers.size === 2) {
    stick = null;
    const [a, b] = [...pointers.values()];
    pinch = { d0: Math.hypot(a.x - b.x, a.y - b.y) || 1, z0: cam.zoom };
  }
});
cv.addEventListener("pointermove", (e) => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  p.x = e.clientX; p.y = e.clientY;
  if (pinch && pointers.size >= 2) {
    const [a, b] = [...pointers.values()];
    setZoom(pinch.z0 * (Math.hypot(a.x - b.x, a.y - b.y) / pinch.d0));
  } else if (stick && stick.id === e.pointerId) {
    let dx = (p.x - stick.x0) / 52, dy = (p.y - stick.y0) / 52;
    const d = Math.hypot(dx, dy);
    if (d > 1) { stick.x0 = p.x - (dx / d) * 52; stick.y0 = p.y - (dy / d) * 52; dx /= d; dy /= d; } // the stick follows the thumb
    stick.dx = dx; stick.dy = dy;
  }
});
function release(e) {
  pointers.delete(e.pointerId);
  if (stick && stick.id === e.pointerId) stick = null;
  if (pointers.size < 2) pinch = null;
}
cv.addEventListener("pointerup", release);
cv.addEventListener("pointercancel", release);
cv.addEventListener("wheel", (e) => { e.preventDefault(); setZoom(cam.zoom * Math.exp(-e.deltaY * 0.0015)); }, { passive: false });
const KEYMAP = { ArrowUp: "u", KeyW: "u", ArrowDown: "d", KeyS: "d", ArrowLeft: "l", KeyA: "l", ArrowRight: "r", KeyD: "r" };
addEventListener("keydown", (e) => {
  if (KEYMAP[e.code] && state === "play") { keys.add(KEYMAP[e.code]); e.preventDefault(); }
  if (e.code === "KeyM" && state === "play") openMap();
  else if (e.code === "KeyM" && state === "map") closeMap();
  if (e.code === "Space" && state === "play") { doScan(); e.preventDefault(); }
});
addEventListener("keyup", (e) => { if (KEYMAP[e.code]) keys.delete(KEYMAP[e.code]); });
function setZoom(z) { cam.zoom = Math.max(0.6, Math.min(2.4, z)); dirty = true; }
function clearInput() { pointers.clear(); stick = null; pinch = null; keys.clear(); }

// ---- The frame loop ------------------------------------------------------------------------------------------------
function loop(now) {
  raf = requestAnimationFrame(loop);
  const dt = Math.min(0.05, last ? (now - last) / 1000 : 0);
  last = now;
  time += dt;
  if (state === "play") move(dt);
  // Camera: follows the hero with a little lead; on the start screen it circles the pod slowly.
  if (state === "menu") {
    const a = time * 0.06;
    cam.x += (hero.x + Math.cos(a) * 70 - cam.x) * Math.min(1, dt * 2);
    cam.y += (hero.y + Math.sin(a) * 50 + 40 - cam.y) * Math.min(1, dt * 2);
  } else {
    const v = input();
    cam.x += (hero.x + v.x * 50 - cam.x) * Math.min(1, dt * 5);
    cam.y += (hero.y + v.y * 50 - cam.y) * Math.min(1, dt * 5);
  }
  senseTimer -= dt;
  if (senseTimer <= 0 && state !== "menu") { senseTimer = 0.25; sense(); }
  if (scan) stepScan(dt);
  pings = pings.filter((p) => (p.a -= dt / 5) > 0);
  if (scanReady > 0) { scanReady -= dt; $("scanCd").textContent = scanReady > 0 ? Math.ceil(scanReady) : ""; $("scanBtn").classList.toggle("cool", scanReady > 0); }
  renderer.frame({ cam, hero, t: time, scan, pings, stick: state === "play" && stick, sleeping: !save.started, budget: state === "menu" ? 8 : 3 });
  saveTimer -= dt;
  if (dirty && saveTimer <= 0) { saveTimer = 4; dirty = false; writeSave(); }
}
function startLoop() { if (!raf) { last = 0; raf = requestAnimationFrame(loop); } }
function stopLoop() { cancelAnimationFrame(raf); raf = 0; }

function input() {
  let x = 0, y = 0;
  if (stick) { x = stick.dx; y = stick.dy; }
  if (keys.has("l")) x -= 1; if (keys.has("r")) x += 1; if (keys.has("u")) y -= 1; if (keys.has("d")) y += 1;
  const d = Math.hypot(x, y);
  if (d > 1) { x /= d; y /= d; }
  return { x, y, d: Math.min(1, d) };
}

function move(dt) {
  const v = input();
  if (v.d < 0.12) return;
  const sp = SPEED * v.d;
  let nx = hero.x + v.x * sp * dt, ny = hero.y + v.y * sp * dt;
  // Walk around solid things: push out of every circle we'd end up in.
  for (const s of world.solidsNear(nx, ny)) {
    const dx = nx - s.x, dy = ny - s.y, d = Math.hypot(dx, dy) || 0.01, min = s.r + 11;
    if (d < min) { nx = s.x + (dx / d) * min; ny = s.y + (dy / d) * min; }
  }
  hero.walk += Math.hypot(nx - hero.x, ny - hero.y);
  hero.x = nx; hero.y = ny;
  // Turn toward where we're going, the short way round.
  const want = Math.atan2(v.y, v.x);
  let da = ((want - hero.face + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
  hero.face += da * Math.min(1, dt * 10);
  dirty = true;
}

// ---- Discovering: the map fills in where you've been, things you pass are found --------------------------------------
function sense() {
  const r = 3;
  const ci = Math.floor(hero.x / CELL), cj = Math.floor(hero.y / CELL);
  for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (i * i + j * j <= r * r + 1) seen.add(ci + i + "," + (cj + j));
  for (const t of world.thingsNear(hero.x, hero.y, 150)) if (MAPPED.has(t.kind) && !found.has(t.id)) found.set(t.id, { kind: t.kind, x: t.x, y: t.y });
  // What you stand next to.
  let near = null, nd = 1e9;
  for (const t of world.thingsNear(hero.x, hero.y, 110)) {
    const d = Math.hypot(t.x - hero.x, t.y - hero.y) - (t.r || 0) - (t.kind === "ruin" ? 50 : t.kind === "camp" ? 30 : 0);
    if (d < 60 && d < nd) { nd = d; near = t; }
  }
  const info = $("info");
  if (near && state === "play") {
    $("infoName").textContent = _t("k." + near.kind);
    $("infoText").textContent = _t("n." + near.kind, { n: near.lvl });
    info.hidden = false;
  } else info.hidden = true;
  // Where you are.
  const d = Math.hypot(hero.x, hero.y), deep = d > DEEP;
  $("zoneName").textContent = deep ? _t("zone.deep") : _t("zone." + ZONE[world.sample(hero.x, hero.y).cls]);
  $("zoneLvl").textContent = _t("lvl", { n: zoneLevel(d) });
  $("zone").classList.toggle("deep", deep);
  if (deep && !inDeep) toast(_t("deep.enter"));
  inDeep = deep;
}

function doScan() {
  if (state !== "play" || scan || scanReady > 0) return;
  const targets = world.thingsNear(hero.x, hero.y, SCAN_R).filter((t) => MAPPED.has(t.kind) && !found.has(t.id))
    .map((t) => ({ t, d: Math.hypot(t.x - hero.x, t.y - hero.y) })).sort((a, b) => a.d - b.d);
  scan = { x: hero.x, y: hero.y, r: 0, a: 1, targets, n: 0 };
  scanReady = SCAN_COOLDOWN;
  Platform.haptic && Platform.haptic(15);
}
function stepScan(dt) {
  scan.r += (SCAN_R / SCAN_TIME) * dt;
  scan.a = Math.max(0, 1 - scan.r / SCAN_R);
  while (scan.targets.length && scan.targets[0].d <= scan.r) {
    const { t } = scan.targets.shift();
    found.set(t.id, { kind: t.kind, x: t.x, y: t.y });
    pings.push({ x: t.x, y: t.y, kind: t.kind, a: 1 });
    scan.n++;
  }
  if (scan.r >= SCAN_R) { toast(scan.n ? _t("scan.found", { n: scan.n }) : _t("scan.none")); scan = null; dirty = true; }
}

// ---- The map -------------------------------------------------------------------------------------------------------
const cellCls = new Map();
function mapColor(cls) {
  const st = renderer.st;
  if (st.mode === "line") return cls === T.ICE ? "#0c3a44" : cls === T.RIDGE ? "#103f30" : "#0a2a20";
  const c = st.ground[cls], f = 0.62;
  return `rgb(${c[0] * f | 0},${c[1] * f | 0},${c[2] * f | 0})`;
}
function openMap() {
  if (state !== "play") return;
  clearInput();
  state = "map";
  $("map").hidden = false;
  $("info").hidden = true;
  nav.setBack(closeMap, _t("close"));
  drawMap();
}
function closeMap() {
  $("map").hidden = true;
  state = "play";
  placeNav();
}
function drawMap() {
  const c = $("mapcv"), box = c.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
  c.width = Math.round(box.width * dpr); c.height = Math.round(box.height * dpr);
  const ctx = c.getContext("2d");
  ctx.fillStyle = renderer.st.mode === "line" ? "#020709" : "#070a12";
  ctx.fillRect(0, 0, c.width, c.height);
  // Fit what you've seen (and the pod, and you) into the box.
  let x0 = Math.min(0, hero.x), x1 = Math.max(0, hero.x), y0 = Math.min(0, hero.y), y1 = Math.max(0, hero.y);
  for (const k of seen) { const [i, j] = k.split(",").map(Number); x0 = Math.min(x0, i * CELL); x1 = Math.max(x1, (i + 1) * CELL); y0 = Math.min(y0, j * CELL); y1 = Math.max(y1, (j + 1) * CELL); }
  for (const f of found.values()) { x0 = Math.min(x0, f.x); x1 = Math.max(x1, f.x); y0 = Math.min(y0, f.y); y1 = Math.max(y1, f.y); }
  const pad = 60;
  const s = Math.min(0.4 * dpr, c.width / (x1 - x0 + pad * 2), c.height / (y1 - y0 + pad * 2));
  const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
  const X = (x) => (x - mx) * s + c.width / 2, Y = (y) => (y - my) * s + c.height / 2;
  for (const k of seen) {
    let cls = cellCls.get(k);
    const [i, j] = k.split(",").map(Number);
    if (cls === undefined) { cls = world.sample((i + 0.5) * CELL, (j + 0.5) * CELL).cls; cellCls.set(k, cls); }
    ctx.fillStyle = mapColor(cls);
    ctx.fillRect(Math.floor(X(i * CELL)), Math.floor(Y(j * CELL)), Math.ceil(CELL * s) + 1, Math.ceil(CELL * s) + 1);
  }
  // The edge of the Deep Dark, if it is in view.
  ctx.strokeStyle = "rgba(160,120,255,.45)"; ctx.setLineDash([6 * dpr, 6 * dpr]); ctx.lineWidth = 1.5 * dpr;
  ctx.beginPath(); ctx.arc(X(0), Y(0), DEEP * s, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
  const kinds = new Map();
  for (const f of found.values()) {
    kinds.set(f.kind, (kinds.get(f.kind) || 0) + 1);
    ctx.fillStyle = "rgba(5,8,16,.7)"; ctx.beginPath(); ctx.arc(X(f.x), Y(f.y), 9 * dpr, 0, Math.PI * 2); ctx.fill();
    drawIcon(ctx, f.kind, X(f.x), Y(f.y), 5.5 * dpr);
  }
  // You: a bright dot with the direction you face.
  ctx.save(); ctx.translate(X(hero.x), Y(hero.y)); ctx.rotate(hero.face);
  ctx.fillStyle = "#7fe8ff"; ctx.beginPath(); ctx.moveTo(10 * dpr, 0); ctx.lineTo(-6 * dpr, -6 * dpr); ctx.lineTo(-3 * dpr, 0); ctx.lineTo(-6 * dpr, 6 * dpr); ctx.closePath(); ctx.fill();
  ctx.restore();
  $("mapCount").textContent = _t("map.count", { n: found.size });
  $("legend").replaceChildren(...[...kinds].map(([k, n]) => {
    const el = document.createElement("span");
    el.innerHTML = `<i style="background:${ICON[k]}"></i>`;
    el.append(`${_t("k." + k)} ${n > 1 ? "×" + n : ""}`);
    return el;
  }));
}

// ---- Styles --------------------------------------------------------------------------------------------------------
const SWATCH = { frost: "linear-gradient(135deg,#dfe8f2,#7fa6c4 55%,#ffb35c)", atlas: "linear-gradient(135deg,#c9d1da 50%,#8fb9d8 50%)", pixel: "conic-gradient(#94a3b8 25%,#5d8db5 0 50%,#94a3b8 0 75%,#5d8db5 0)", signal: "repeating-radial-gradient(circle at 30% 70%,#020709 0 3px,#43f5b0 3px 4px)" };
function setStyle(id) {
  if (!STYLES[id]) return;
  save.style = id;
  renderer.setStyle(id);
  document.body.dataset.style = id;
  $("styleName").textContent = _t("style." + id);
  $("styleBtn").querySelector(".sw").style.background = SWATCH[id];
  for (const b of $("styles").children) b.setAttribute("aria-checked", String(b.dataset.style === id));
  if (state === "map") drawMap();
  writeSave();
}
$("styles").replaceChildren(...STYLE_IDS.map((id) => {
  const b = document.createElement("button");
  b.type = "button"; b.setAttribute("role", "radio"); b.dataset.style = id;
  b.innerHTML = `<span class="sw" style="background:${SWATCH[id]}"></span><span><strong>${_t("style." + id)}</strong><small>${_t("style." + id + ".d")}</small></span>`;
  b.addEventListener("click", () => setStyle(id));
  return b;
}));
$("styleBtn").addEventListener("click", () => setStyle(STYLE_IDS[(STYLE_IDS.indexOf(save.style) + 1) % STYLE_IDS.length]));

// ---- Screens -------------------------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  document.body.dataset.style = save.style;
  $("menu").hidden = s !== "menu";
  $("play").textContent = save.started ? _t("play.resume") : _t("play.new");
  if (s !== "play") $("info").hidden = true;
  placeNav();
}
$("play").addEventListener("click", () => {
  save.started = true;
  clearInput();
  setState("play");
  senseTimer = 0;
  writeSave();
});
function toMenu() { clearInput(); writeSave(); setState("menu"); }
$("scanBtn").addEventListener("click", doScan);
$("mapBtn").addEventListener("click", openMap);
$("mapClose").addEventListener("click", closeMap);

let toastTimer = 0;
function toast(text) {
  const el = $("toast");
  el.textContent = text; el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), 2400);
}

function newPlanet() {
  save = fresh(save.style);
  world = new World(save.seed);
  renderer.setWorld(world);
  Object.assign(hero, { x: save.x, y: save.y, face: save.face, walk: 0 });
  Object.assign(cam, { x: hero.x, y: hero.y });
  seen = new Set(); found = new Map(); cellCls.clear(); pings = []; scan = null; inDeep = false;
  writeSave();
  setState("menu");
  toast(_t("newPlanet.done"));
}

// ---- Back (top left) and the menu drawer (top right) ---------------------------------------------------------------
const nav = GameNav.create({
  title: () => "TBD",
  onOpen: clearInput,
  items: () => [
    { icon: "theme", label: _t("style"), value: save.style, options: STYLE_IDS.map((id) => ({ value: id, label: _t("style." + id) })), onChoose: setStyle },
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4, 5].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    { icon: "restart", label: _t("newPlanet"), onSelect: newPlanet },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else if (state === "play") { const row = $("hud").querySelector(".hud-row"); row.prepend(nav.back); row.append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}

function layout() { renderer.resize(innerWidth, innerHeight, Math.min(2, devicePixelRatio || 1)); if (state === "map") drawMap(); }
addEventListener("resize", layout);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { writeSave(); stopLoop(); clearInput(); } else startLoop();
});
addEventListener("pagehide", writeSave);

// For the tests (tests/tbd/e2e.mjs) and for poking around in the console.
window.TBD = {
  get state() { return state; }, get world() { return world; }, hero, cam, get found() { return found; }, get seen() { return seen; },
  get save() { return save; }, setStyle, doScan, openMap, closeMap, newPlanet, writeSave,
  teleport(x, y) { hero.x = cam.x = x; hero.y = cam.y = y; senseTimer = 0; },
};

layout();
setState("menu");
setStyle(save.style);
startLoop();
