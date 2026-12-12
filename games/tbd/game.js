// TBD, milestone M1: the first 20 minutes. Wake up next to your pod with an almost empty battery, gather scrap, find
// the solar cell the pod lost, build a charging dock, craft a hand drill, mine ore, fight crawlers for their cores,
// and build the first miner with power on the square build grid.
// The world is in src/world.js (no browser), every number in src/config.js, the base (grid, buildings, power, goals)
// in src/base.js, the crawlers in src/mobs.js, the styles in src/styles.js, the drawing in src/render.js and
// src/drawBase.js, dev mode in src/dev.js (with its scenarios in src/scenarios.js).
// This file: input (a floating stick, pinch, taps, keys), the hero and camera, battery and hull, gathering, the
// zapper, discovering things, the HUD and the goal card, the build panel and build mode, the map, the start screen,
// and saving (localStorage "tbd.v1"). See docs/games/tbd/DESIGN.md and docs/games/tbd/FIRST-20-MINUTES.md.
import { World, DEEP, MAPPED, VEINS, zoneLevel, ZONE, distTo, darkness } from "./src/world.js";
import { Renderer, drawIcon, drawRings, ICON } from "./src/render.js";
import { STYLES, STYLE_IDS } from "./src/styles.js";
import {
  CELL, SPEED, SCAN, FIND_R, BATTERY, HULL, CAMP_R, SHUTDOWN, PACK, GATHER, ZAP, SQ, BUILD_R, BUILD, CRAFT, COLLECT_R,
} from "./src/config.js";
import { Squares, canPlace, footprint, powerNet, squareAt, room, canPay, pay, needs, currentGoal, ITEMS } from "./src/base.js";
import { Mobs } from "./src/mobs.js";
import { centre } from "./src/drawBase.js";
import { Dev } from "./src/dev.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const KEY = "tbd.v1";
const SAVE_V = 3; // 3: the first 20 minutes (battery, pack, buildings), bigger rings (2026-12-12); older saves start over

// ---- Saving --------------------------------------------------------------------------------------------------------
function fresh(style) {
  return {
    v: SAVE_V, seed: (Math.random() * 4294967296) >>> 0, x: 46, y: 52, face: -0.7, style: style || "dead", zoom: 1, started: false,
    seen: [], found: [], bat: BATTERY.start, hull: HULL.max, pack: {}, tools: {}, built: [], gone: [], collected: 0,
  };
}
function load() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (s && s.v === SAVE_V) { if (!STYLES[s.style]) s.style = "dead"; return s; }
  } catch (e) { /* no save yet */ }
  return fresh();
}
let save = load();
function writeSave() {
  save.x = Math.round(hero.x); save.y = Math.round(hero.y); save.face = +hero.face.toFixed(2); save.zoom = +cam.zoom.toFixed(2);
  save.seen = [...seen];
  save.found = [...found].map(([id, f]) => [id, f.kind, Math.round(f.x), Math.round(f.y)]);
  save.bat = +save.bat.toFixed(2); save.hull = +save.hull.toFixed(1);
  save.built = buildings.map((b) => ({ type: b.type, i: b.i, j: b.j, ore: b.ore || null, hopper: +(b.hopper || 0).toFixed(2) }));
  save.gone = [...world.gone];
  try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* storage full or blocked: play on */ }
}

// ---- World, hero, camera, base -------------------------------------------------------------------------------------
let world, squares, buildings = [], net = { links: [], powered: new Set(), spare: new Map() };
const renderer = new Renderer($("cv"), null);
const hero = { x: save.x, y: save.y, face: save.face, walk: 0, down: 0 };
const cam = { x: hero.x, y: hero.y, zoom: save.zoom || 1 };
let seen = new Set(save.seen);
let found = new Map(save.found.map(([id, kind, x, y]) => [id, { kind, x, y }]));
let mobs = new Mobs();
let state = "menu";
let time = 0, last = 0, raf = 0, dirty = false, saveTimer = 0, senseTimer = 0;
let scan = null, scanReady = 0;
let pings = [], zaps = [], zapCd = 0;
let work = null, act = null;   // what the hero is gathering, and what it could gather here
let placing = null;            // build mode: { type, i, j, ok, why, ore }
let inDeep = false, lowWarned = false, hurtT = 0;

/** Build the world of the current save: the planet, what was taken from it, and what was built on it. */
function setupWorld() {
  world = new World(save.seed);
  for (const id of save.gone || []) world.gone.add(id);
  squares = new Squares(world);
  buildings = (save.built || []).map((b) => ({ ...b }));
  world.buildOn(buildings.flatMap((b) => footprint(b.type, b.i, b.j)));
  renderer.setWorld(world);
  repower();
  mobs = new Mobs();
  cellCls.clear();
}
function repower() { net = powerNet(buildings); }
const cap = () => 100 + (save.tools.battery ? BATTERY.module : 0);
const dock = () => buildings.find((b) => b.type === "dock");
const nearPod = () => Math.hypot(hero.x, hero.y) < CAMP_R;
const nearDock = () => { const d = dock(); if (!d) return false; const c = centre(d); return Math.hypot(hero.x - c.x, hero.y - c.y) < CAMP_R + 40; };
const atCamp = () => nearPod() || nearDock();

// ---- Input: a floating stick, pinch to zoom, taps (build mode), keys -------------------------------------------------
const pointers = new Map();
let stick = null, pinch = null, tap = null;
const keys = new Set();
const cv = $("cv");
const playing = () => state === "play" || state === "build";
cv.addEventListener("pointerdown", (e) => {
  if (!playing()) return;
  cv.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 1) { stick = { id: e.pointerId, x0: e.clientX, y0: e.clientY, dx: 0, dy: 0 }; tap = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now() }; }
  else if (pointers.size === 2) {
    stick = null; tap = null;
    const [a, b] = [...pointers.values()];
    pinch = { d0: Math.hypot(a.x - b.x, a.y - b.y) || 1, z0: cam.zoom };
  }
});
cv.addEventListener("pointermove", (e) => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  p.x = e.clientX; p.y = e.clientY;
  if (tap && tap.id === e.pointerId && Math.hypot(p.x - tap.x, p.y - tap.y) > 10) tap = null;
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
  if (tap && tap.id === e.pointerId && e.type === "pointerup" && performance.now() - tap.t < 400) onTap(e.clientX, e.clientY);
  tap = null;
  pointers.delete(e.pointerId);
  if (stick && stick.id === e.pointerId) stick = null;
  if (pointers.size < 2) pinch = null;
}
cv.addEventListener("pointerup", release);
cv.addEventListener("pointercancel", release);
cv.addEventListener("wheel", (e) => { e.preventDefault(); setZoom(cam.zoom * Math.exp(-e.deltaY * 0.0015)); }, { passive: false });
const KEYMAP = { ArrowUp: "u", KeyW: "u", ArrowDown: "d", KeyS: "d", ArrowLeft: "l", KeyA: "l", ArrowRight: "r", KeyD: "r" };
addEventListener("keydown", (e) => {
  if (KEYMAP[e.code] && playing()) { keys.add(KEYMAP[e.code]); e.preventDefault(); }
  if (e.code === "KeyM" && state === "play") openMap();
  else if (e.code === "KeyM" && state === "map") closeMap();
  if (e.code === "Space" && state === "play") { doScan(); e.preventDefault(); }
  if (e.code === "KeyE" && state === "play") doAct();
  if (e.code === "KeyB" && state === "play") openBuild();
  if (e.code === "Enter" && state === "build") place();
  if (e.code === "Escape" && state === "build") cancelBuild();
});
addEventListener("keyup", (e) => { if (KEYMAP[e.code]) keys.delete(KEYMAP[e.code]); });
function setZoom(z) { cam.zoom = Math.max(0.45, Math.min(2.4, z)); dirty = true; }
function clearInput() { pointers.clear(); stick = null; pinch = null; tap = null; keys.clear(); }
/** A tap on the ground: in build mode it moves the ghost to that square. */
function onTap(px, py) {
  if (state !== "build") return;
  const wx = cam.x + (px - innerWidth / 2) / cam.zoom, wy = cam.y + (py - innerHeight / 2) / cam.zoom;
  const d = BUILD[placing.type], [i, j] = squareAt(wx - ((d.w - 1) * SQ) / 2, wy - ((d.h - 1) * SQ) / 2);
  setGhost(i, j);
}

// ---- The frame loop ------------------------------------------------------------------------------------------------
function loop(now) {
  raf = requestAnimationFrame(loop);
  const dt = Math.min(0.05, last ? (now - last) / 1000 : 0);
  last = now;
  time += dt;
  if (playing() && !hero.down) move(dt);
  if (state !== "menu") step(dt);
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
  zaps = zaps.filter((z) => (z.a -= dt * 6) > 0);
  if (scanReady > 0) { scanReady -= dt; $("scanCd").textContent = scanReady > 0 ? Math.ceil(scanReady) : ""; $("scanBtn").classList.toggle("cool", scanReady > 0); }
  renderer.frame({
    cam, hero, t: time, scan, pings, stick: playing() && stick, sleeping: !save.started || hero.down > 0, budget: state === "menu" ? 8 : 3,
    lights: dev.opt.lights, rings: dev.opt.rings, base: { buildings, links: net.links, powered: net.powered }, mobs: mobs.simulated, zaps,
    work: work && { x: work.px, y: work.py, kind: work.t.kind }, low: state !== "menu" && save.bat / cap() < 0.08,
    build: state === "build" && placing && { ...placing, squares, buildings, hero },
  });
  if (state !== "menu") hud();
  if (dev.on) dev.tick();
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
  if (work) stopWork();
  const sp = SPEED * v.d * (dev.opt.fast ? 5 : 1);
  let nx = hero.x + v.x * sp * dt, ny = hero.y + v.y * sp * dt;
  // Drive around solid things (the pod, wrecks, nests…): push out of every circle we'd end up in. Scenery is never solid.
  for (const s of world.solidsNear(nx, ny)) {
    const dx = nx - s.x, dy = ny - s.y, d = Math.hypot(dx, dy) || 0.01, min = s.r + 11;
    if (d < min) { nx = s.x + (dx / d) * min; ny = s.y + (dy / d) * min; }
  }
  // Buildings are solid too (square, so push out of the box).
  for (const b of buildings) {
    const d = BUILD[b.type], x0 = b.i * SQ - 10, y0 = b.j * SQ - 10, x1 = (b.i + d.w) * SQ + 10, y1 = (b.j + d.h) * SQ + 10;
    if (b.type === "dock" || nx < x0 || nx > x1 || ny < y0 || ny > y1) continue; // you drive onto the dock's pad
    const opts = [[x0 - nx, 0], [x1 - nx, 0], [0, y0 - ny], [0, y1 - ny]].sort((a, c) => Math.abs(a[0] + a[1]) - Math.abs(c[0] + c[1]));
    nx += opts[0][0]; ny += opts[0][1];
  }
  hero.walk += Math.hypot(nx - hero.x, ny - hero.y);
  hero.x = nx; hero.y = ny;
  // Turn toward where we're going, the short way round.
  const want = Math.atan2(v.y, v.x);
  let da = ((want - hero.face + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
  hero.face += da * Math.min(1, dt * 10);
  // Driving costs charge, more in the dark.
  drain(BATTERY.drive * v.d * (1 + BATTERY.dark * darkness(Math.hypot(hero.x, hero.y))) * dt);
  dirty = true;
}

/** Use charge. Dev mode's "lights on" doesn't change this; its battery button fills it. */
function drain(n) { save.bat = Math.max(0, save.bat - n); }

// ---- The simulation: battery, hull, gathering, the zapper, crawlers, miners ------------------------------------------
function step(dt) {
  if (hero.down > 0) {
    hero.down -= dt;
    if (hero.down <= 0) reboot();
    stepMachines(dt);
    return;
  }
  if (!playing()) { stepMachines(dt); return; }
  drain(BATTERY.idle * dt);
  // Charging: the pod only to half, the dock fully; the dock repairs the hull too.
  if (nearDock()) {
    save.bat = Math.min(cap(), save.bat + BATTERY.dock.rate * dt);
    save.hull = Math.min(HULL.max, save.hull + HULL.dockRepair * dt);
  } else if (nearPod() && save.bat < BATTERY.pod.max) save.bat = Math.min(BATTERY.pod.max, save.bat + BATTERY.pod.rate * dt);
  // Gathering.
  if (work) stepWork(dt);
  // The zapper fires by itself at the nearest crawler in range.
  zapCd -= dt;
  if (zapCd <= 0) {
    const c = mobs.nearest(hero.x, hero.y, ZAP.r);
    if (c) {
      zapCd = ZAP.cooldown;
      drain(BATTERY.zap);
      zaps.push({ x1: hero.x, y1: hero.y, x2: c.x, y2: c.y, a: 1 });
      if (mobs.hit(c, ZAP.dmg, time)) {
        if (room(save.pack, "core") > 0) { save.pack.core = (save.pack.core || 0) + 1; toast(_t("got", { n: 1, item: _t("i.core") })); }
        else toast(_t("pack.full", { item: _t("i.core") }));
        Platform.haptic && Platform.haptic(20);
      }
    }
  }
  for (const e of mobs.update(dt, world, hero, time)) if (e.type === "bite") {
    save.hull = Math.max(0, save.hull - e.dmg);
    hurtT = 0.35;
    Platform.haptic && Platform.haptic(30);
  }
  if (hurtT > 0) hurtT -= dt;
  $("hurt").style.opacity = hurtT > 0 ? (hurtT / 0.35) * 0.8 : 0;
  stepMachines(dt);
  // Miners near you: what is in their hopper goes into your pack.
  for (const b of buildings) {
    if (b.type !== "miner" || (b.hopper || 0) < 1) continue;
    const c = centre(b);
    if (Math.hypot(hero.x - c.x, hero.y - c.y) > COLLECT_R) continue;
    const n = Math.min(Math.floor(b.hopper), room(save.pack, b.ore));
    if (n <= 0) { if (!b.fullSaid) { b.fullSaid = true; toast(_t("pack.full", { item: _t("i." + b.ore) })); } continue; }
    b.hopper -= n; b.fullSaid = false;
    save.pack[b.ore] = (save.pack[b.ore] || 0) + n;
    save.collected = (save.collected || 0) + n;
    toast(_t("got", { n, item: _t("i." + b.ore) }));
  }
  // Warnings, then a shutdown.
  const pct = save.bat / cap();
  if (pct < 0.1 && !lowWarned && !atCamp()) { lowWarned = true; toast(_t("bat.low")); }
  if (pct > 0.2) lowWarned = false;
  if (save.bat <= 0) shutdown("bat");
  else if (save.hull <= 0) shutdown("hull");
}
/** Machines run while you play (also with the map open), never offline. */
function stepMachines(dt) {
  for (const b of buildings) if (b.type === "miner" && net.powered.has(b)) b.hopper = Math.min(BUILD.miner.hopper, (b.hopper || 0) + (BUILD.miner.rate / 60) * dt);
}

function shutdown(why) {
  stopWork();
  if (state === "build") cancelBuild();
  hero.down = SHUTDOWN;
  $("down").hidden = false;
  $("downWhy").textContent = _t("down." + why);
  $("downWhere").textContent = dock() ? _t("down.dock") : _t("down.pod");
  Platform.haptic && Platform.haptic(60);
}
function reboot() {
  hero.down = 0;
  const d = dock();
  if (d) { const c = centre(d); hero.x = c.x + 8; hero.y = c.y + 4; save.bat = Math.min(cap(), BATTERY.reboot.dock); }
  else { hero.x = 46; hero.y = 52; save.bat = BATTERY.reboot.pod; }
  save.hull = HULL.max;
  cam.x = hero.x; cam.y = hero.y;
  $("down").hidden = true;
  toast(_t("rebooted"));
  senseTimer = 0; dirty = true;
  writeSave();
}

// ---- Gathering: pick up scrap and the cell, mine veins with the drill ------------------------------------------------
/** The nearest point of a vein's seam to (x, y). */
function onSeam(t, x, y) {
  let best = 1e9, bx = t.x, by = t.y;
  for (const L of t.lines) for (let i = 1; i < L.length; i++) {
    const [ax, ay] = L[i - 1], [cx, cy] = L[i], dx = cx - ax, dy = cy - ay;
    const k = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
    const px = ax + dx * k, py = ay + dy * k, d = Math.hypot(x - px, y - py);
    if (d < best) { best = d; bx = px; by = py; }
  }
  return { x: bx, y: by };
}
/** What the hero could gather where it stands: { t, verb: "pickup" | "mine" } or null. */
function findAct() {
  let best = null, bd = GATHER.r;
  for (const t of world.thingsNear(hero.x, hero.y, GATHER.r + 20)) {
    const d = distTo(t, hero.x, hero.y);
    if (d > bd) continue;
    if (t.kind === "scrap" || t.kind === "cell") { best = { t, verb: "pickup" }; bd = d; }
    else if (VEINS.has(t.kind) && save.tools.drill) { best = { t, verb: "mine" }; bd = d; }
  }
  return best;
}
function doAct() {
  if (state !== "play" || hero.down) return;
  if (work) { stopWork(); return; }
  if (!act) return;
  const t = act.t, item = t.kind === "scrap" ? "scrap" : t.kind === "cell" ? "cell" : t.kind;
  if (room(save.pack, item) <= 0) { toast(_t("pack.full", { item: _t("i." + item) })); return; }
  const p = t.lines ? onSeam(t, hero.x, hero.y) : { x: t.x, y: t.y };
  work = { t, item, prog: 0, px: p.x, py: p.y };
  hero.face = Math.atan2(p.y - hero.y, p.x - hero.x);
  syncAct();
}
function stopWork() { if (work) { work = null; syncAct(); } }
function stepWork(dt) {
  const w = work, t = w.t;
  drain(BATTERY.gather * dt);
  w.prog += dt;
  const need = t.kind === "scrap" ? GATHER.scrap : t.kind === "cell" ? GATHER.cell : GATHER.ore;
  if (w.prog < need) return;
  w.prog = 0;
  if (t.kind === "scrap" || t.kind === "cell") {
    const n = Math.min(t.n || 1, room(save.pack, w.item));
    save.pack[w.item] = (save.pack[w.item] || 0) + n;
    world.take(t);
    toast(t.kind === "cell" ? _t("got.cell") : _t("got", { n, item: _t("i.scrap") }));
    Platform.haptic && Platform.haptic(12);
    work = null; act = null;
    if (t.kind === "cell") { found.delete(t.id); pings = pings.filter((p) => p.x !== t.x || p.y !== t.y); }
    senseTimer = 0; syncAct(); dirty = true;
    return;
  }
  // A vein: one ore at a time, until the pack is full or you drive off.
  save.pack[w.item] = (save.pack[w.item] || 0) + 1;
  pop(w.px, w.py, "+1");
  if (room(save.pack, w.item) <= 0) { toast(_t("pack.full", { item: _t("i." + w.item) })); stopWork(); }
  dirty = true;
}
/** A little "+1" floating up from where you mine. */
function pop(x, y, text) {
  const el = document.createElement("div");
  el.className = "pop"; el.textContent = text;
  el.style.left = ((x - cam.x) * cam.zoom + innerWidth / 2) + "px"; el.style.top = ((y - cam.y) * cam.zoom + innerHeight / 2 - 10) + "px";
  document.body.append(el);
  setTimeout(() => el.remove(), 800);
}
function syncAct() {
  const b = $("actBtn");
  if (state !== "play" || hero.down || (!act && !work)) { b.hidden = true; return; }
  b.hidden = false;
  b.classList.toggle("busy", !!work);
  if (work) $("actLabel").textContent = work.t.lines ? _t("act.mining") : _t("act.picking");
  else if (act.verb === "mine") $("actLabel").textContent = _t("act.mine", { item: _t("i." + act.t.kind) });
  else $("actLabel").textContent = act.t.kind === "cell" ? _t("act.pickcell") : _t("act.pickup", { n: act.t.n || 1 });
}

// ---- Discovering: the map fills in where you've been, things you pass are found --------------------------------------
function sense() {
  const r = 3;
  const ci = Math.floor(hero.x / CELL), cj = Math.floor(hero.y / CELL);
  for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (i * i + j * j <= r * r + 1) seen.add(ci + i + "," + (cj + j));
  for (const t of world.thingsNear(hero.x, hero.y, FIND_R)) if (MAPPED.has(t.kind) && !found.has(t.id)) found.set(t.id, { kind: t.kind, x: t.x, y: t.y });
  if (!work) { act = state === "play" && !hero.down ? findAct() : null; syncAct(); }
  // What you stand next to (anywhere along a vein), or a building.
  let near = null, nd = 1e9;
  for (const t of world.thingsNear(hero.x, hero.y, 110)) {
    const d = distTo(t, hero.x, hero.y) - (t.kind === "ruin" ? 50 : t.kind === "camp" ? 30 : 0);
    if (d < 60 && d < nd) { nd = d; near = t; }
  }
  let nb = null;
  for (const b of buildings) {
    const c = centre(b), d = Math.hypot(hero.x - c.x, hero.y - c.y) - (BUILD[b.type].w * SQ) / 2;
    if (d < 40 && d < nd) { nd = d; nb = b; }
  }
  const info = $("info");
  if ((near || nb) && state === "play") {
    if (nb) { $("infoName").textContent = _t("b." + nb.type); $("infoText").textContent = buildingInfo(nb); }
    else {
      $("infoName").textContent = _t("k." + near.kind);
      const key = VEINS.has(near.kind) && save.tools.drill ? "n.vein.drill" : near.kind === "scrap" ? "n.scrap.n" : "n." + near.kind;
      $("infoText").textContent = _t(key, { n: near.lvl, k: near.n || 1, item: _t("i." + near.kind) });
    }
    info.hidden = false;
  } else info.hidden = true;
  // Where you are.
  const d = Math.hypot(hero.x, hero.y), deep = d > DEEP;
  $("zoneName").textContent = deep ? _t("zone.deep") : _t("zone." + ZONE[world.sample(hero.x, hero.y).cls]);
  $("zoneLvl").textContent = _t("lvl", { n: zoneLevel(d) });
  $("zone").classList.toggle("deep", deep);
  if (deep && !inDeep) toast(_t("deep.enter"));
  inDeep = deep;
  showGoal();
}
function buildingInfo(b) {
  if (b.type === "dock") return _t("bi.dock");
  if (b.type === "solar") { const s = net.spare.get(b) || 0; return _t("bi.solar", { n: BUILD.solar.power - s, m: BUILD.solar.power }); }
  if (b.type === "miner") return net.powered.has(b) ? _t("bi.miner", { item: _t("i." + b.ore), rate: BUILD.miner.rate, n: Math.floor(b.hopper || 0), m: BUILD.miner.hopper }) : _t("bi.miner.off");
  return "";
}

function doScan() {
  if (state !== "play" || scan || scanReady > 0 || hero.down) return;
  const targets = world.thingsNear(hero.x, hero.y, SCAN.r).filter((t) => MAPPED.has(t.kind) && !found.has(t.id))
    .map((t) => ({ t, d: Math.max(0, distTo(t, hero.x, hero.y)) })).sort((a, b) => a.d - b.d);
  scan = { x: hero.x, y: hero.y, r: 0, a: 1, targets, n: 0 };
  scanReady = SCAN.cooldown;
  drain(BATTERY.scan);
  Platform.haptic && Platform.haptic(15);
}
function stepScan(dt) {
  scan.r += (SCAN.r / SCAN.time) * dt;
  scan.a = Math.max(0, 1 - scan.r / SCAN.r);
  while (scan.targets.length && scan.targets[0].d <= scan.r) {
    const { t } = scan.targets.shift();
    found.set(t.id, { kind: t.kind, x: t.x, y: t.y });
    pings.push({ x: t.x, y: t.y, kind: t.kind, a: 1 });
    scan.n++;
  }
  if (scan.r >= SCAN.r) { toast(scan.n ? _t("scan.found", { n: scan.n }) : _t("scan.none")); scan = null; dirty = true; }
}

// ---- The HUD: battery, hull, pack, and the goal card --------------------------------------------------------------
const shown = {};
function setText(id, v) { if (shown[id] !== v) { shown[id] = v; $(id).textContent = v; } }
function hud() {
  const pct = Math.max(0, Math.min(1, save.bat / cap()));
  $("batBar").style.width = (pct * 100).toFixed(1) + "%";
  setText("batPct", Math.ceil(pct * 100) + "%");
  const charging = !hero.down && (nearDock() || (nearPod() && save.bat < BATTERY.pod.max));
  $("bat").classList.toggle("charging", charging);
  $("bat").classList.toggle("low", pct < 0.15);
  $("hullBar").style.width = ((save.hull / HULL.max) * 100).toFixed(1) + "%";
  $("hullM").classList.toggle("low", save.hull < 35);
  const pack = ITEMS.filter((k) => save.pack[k] > 0).map((k) => `${_t("i." + k)} ${save.pack[k]}`).join(" · ");
  setText("packText", pack || _t("pack.empty"));
}

const DIRS = ["e", "se", "s", "sw", "w", "nw", "n", "ne"];
const dirTo = (x, y) => _t("dir." + DIRS[(Math.round(Math.atan2(y - hero.y, x - hero.x) / (Math.PI / 4)) + 8) % 8]);
function goalState() {
  const kinds = new Set([...found.values()].map((f) => f.kind));
  return {
    pack: save.pack, tools: save.tools, buildings, found: kinds, collected: save.collected || 0,
    powered: buildings.filter((b) => b.type === "miner" && net.powered.has(b)).length,
  };
}
function showGoal() {
  const g = goalState(), goal = currentGoal(g), el = $("goal");
  if (!goal) { el.hidden = true; return; }
  el.hidden = false;
  setText("goalName", _t("goal." + goal.id));
  const chips = goal.cost ? (goal.id === "haul" ? [["ore", Math.min(20, g.collected), 20]] : needs(save.pack, goal.cost)) : [];
  const html = chips.map(([k, have, need]) => `<span class="chip${have >= need ? " ok" : ""}">${_t("i." + k)} ${have}/${need}</span>`).join("");
  if (shown.goalChips !== html) { shown.goalChips = html; $("goalChips").innerHTML = html; }
  setText("goalHint", goalHint(goal, g));
}
function goalHint(goal, g) {
  const h = goal.hint && goal.hint(g);
  if (h === "cell") return found.has("start:cell:360,-470") || [...found.values()].some((f) => f.kind === "cell") ? _t("hint.cell.found", { dir: dirTo(360, -470) }) : _t("hint.cell");
  if (h === "veins") {
    const want = (save.pack.iron || 0) < 8 ? "iron" : "copper";
    let best = null, bd = 1e9;
    for (const f of found.values()) if (f.kind === want) { const d = Math.hypot(f.x - hero.x, f.y - hero.y); if (d < bd) { bd = d; best = f; } }
    if (!best) return _t("hint.veins");
    return bd < 120 ? _t("hint.veins.here", { item: _t("i." + want) }) : _t("hint.veins.dir", { item: _t("i." + want), dir: dirTo(best.x, best.y) });
  }
  if (h === "nest") { const n = world.starterAt("camp"); return _t("hint.nest", { dir: dirTo(n.x, n.y) }); }
  if (h === "vent") { const v = world.starterAt("vent"); return _t("hint.vent", { dir: dirTo(v.x, v.y) }); }
  return _t("hint." + goal.id);
}

// ---- Building: the build panel, build mode, placing ----------------------------------------------------------------
function openBuild() {
  if (state !== "play" || hero.down) return;
  clearInput(); stopWork();
  renderBuild();
  $("build").hidden = false;
  state = "panel";
  nav.setBack(closeBuild, _t("close"));
}
function closeBuild() { $("build").hidden = true; if (state === "panel") { state = "play"; placeNav(); } }
const chipsFor = (cost) => needs(save.pack, cost).map(([k, have, need]) => `<span class="chip${have >= need ? " ok" : ""}">${_t("i." + k)} ${have}/${need}</span>`).join("");
function renderBuild() {
  const camp = atCamp(), rows = [];
  rows.push(`<h3>${_t("craft")}</h3><p class="sub">${camp ? _t("craft.here") : _t("craft.away")}</p>`);
  for (const id of Object.keys(CRAFT)) {
    const have = !!save.tools[id], c = CRAFT[id].cost, ok = camp && !have && canPay(save.pack, c);
    rows.push(`<div class="bp${have ? " done" : ""}"><div><strong>${_t("c." + id)}</strong><small>${_t("c." + id + ".d")}</small><div class="chips">${have ? `<span class="chip ok">${_t("have")}</span>` : chipsFor(c)}</div></div>
      <button type="button" class="pill btn" data-craft="${id}" ${ok ? "" : "disabled"}>${_t("make")}</button></div>`);
  }
  rows.push(`<h3>${_t("buildings")}</h3><p class="sub">${_t("build.sub")}</p>`);
  for (const id of Object.keys(BUILD)) {
    const d = BUILD[id], n = buildings.filter((b) => b.type === id).length, full = d.max && n >= d.max, ok = !full && canPay(save.pack, d.cost);
    rows.push(`<div class="bp${full ? " done" : ""}"><div><strong>${_t("b." + id)}</strong><small>${_t("b." + id + ".d")}</small><div class="chips">${full ? `<span class="chip ok">${_t("built")}</span>` : chipsFor(d.cost)}</div></div>
      <button type="button" class="pill btn" data-build="${id}" ${ok ? "" : "disabled"}>${_t("place")}</button></div>`);
  }
  $("buildList").innerHTML = rows.join("");
}
$("build").addEventListener("click", (e) => {
  const c = e.target.closest("[data-craft]"), b = e.target.closest("[data-build]");
  if (c && !c.disabled) craft(c.dataset.craft);
  else if (b && !b.disabled) { closeBuild(); startBuild(b.dataset.build); }
  else if (e.target.closest("[data-a=close]") || e.target === $("build")) closeBuild();
});
function craft(id) {
  const c = CRAFT[id].cost;
  if (save.tools[id] || !atCamp() || !canPay(save.pack, c)) return false;
  pay(save.pack, c);
  save.tools[id] = true;
  toast(_t("made", { what: _t("c." + id) }));
  Platform.haptic && Platform.haptic(20);
  renderBuild(); dirty = true; senseTimer = 0;
  return true;
}

function startBuild(type) {
  if (!playing() || hero.down) return;
  placing = { type, i: 0, j: 0, ok: false, why: null, ore: null };
  // Start on the best square near the hero: for a miner the nearest vein square, otherwise a little ahead.
  const [hi, hj] = squareAt(hero.x, hero.y), R = Math.floor(BUILD_R / SQ);
  let best = null, bd = 1e9;
  const ax = hero.x + Math.cos(hero.face) * 110, ay = hero.y + Math.sin(hero.face) * 110;
  for (let j = hj - R; j <= hj + R; j++) for (let i = hi - R; i <= hi + R; i++) {
    const p = canPlace(squares, buildings, type, i, j);
    if (!p.ok) continue;
    const c = { x: (i + BUILD[type].w / 2) * SQ, y: (j + BUILD[type].h / 2) * SQ };
    if (Math.hypot(c.x - hero.x, c.y - hero.y) > BUILD_R) continue;
    const d = Math.hypot(c.x - ax, c.y - ay) + (Math.hypot(c.x - hero.x, c.y - hero.y) < 45 ? 200 : 0);
    if (d < bd) { bd = d; best = [i, j]; }
  }
  state = "build";
  document.body.className = "state-build";
  $("buildName").textContent = _t("b." + type);
  setGhost(...(best || squareAt(ax, ay)));
  $("info").hidden = true; syncAct();
  nav.setBack(cancelBuild, _t("cancel"));
}
function setGhost(i, j) {
  const p = canPlace(squares, buildings, placing.type, i, j), d = BUILD[placing.type];
  const c = { x: (i + d.w / 2) * SQ, y: (j + d.h / 2) * SQ };
  let { ok, why } = p;
  if (ok && Math.hypot(c.x - hero.x, c.y - hero.y) > BUILD_R) { ok = false; why = "far"; }
  if (ok && !canPay(save.pack, d.cost)) { ok = false; why = "cost"; }
  Object.assign(placing, { i, j, ok, why, ore: p.ore || squares.at(i, j).ore });
  $("buildHint").textContent = ok ? (placing.type === "miner" ? _t("why.okMiner", { item: _t("i." + placing.ore) }) : _t("why.ok")) : _t("why." + why);
  $("placeBtn").disabled = !ok;
}
function place() {
  if (state !== "build" || !placing) return false;
  setGhost(placing.i, placing.j); // the hero may have driven off since
  if (!placing.ok) return false;
  const d = BUILD[placing.type];
  pay(save.pack, d.cost);
  const b = { type: placing.type, i: placing.i, j: placing.j, ore: placing.type === "miner" ? placing.ore : null, hopper: 0 };
  buildings.push(b);
  renderer.repaint(world.buildOn(footprint(b.type, b.i, b.j)));
  repower();
  toast(_t("built.toast", { what: _t("b." + b.type) }) + (b.type === "dock" ? " " + _t("built.dock") : b.type === "miner" && !net.powered.has(b) ? " " + _t("built.nopower") : ""));
  Platform.haptic && Platform.haptic(25);
  endBuild();
  writeSave();
  return true;
}
function cancelBuild() { endBuild(); }
function endBuild() { placing = null; if (state === "build") setState("play"); senseTimer = 0; }
$("placeBtn").addEventListener("click", place);
$("cancelBtn").addEventListener("click", cancelBuild);

// ---- The map -------------------------------------------------------------------------------------------------------
const cellCls = new Map();
function mapColor(cls) {
  const c = renderer.st.ground[cls], f = 0.62;
  return `rgb(${c[0] * f | 0},${c[1] * f | 0},${c[2] * f | 0})`;
}
function openMap() {
  if (state !== "play") return;
  clearInput(); stopWork();
  state = "map";
  $("map").hidden = false;
  $("info").hidden = true; syncAct();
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
  ctx.fillStyle = "#070a12";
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
  // The edge of the Deep Dark, if it is in view (dev mode: every ring).
  if (dev.opt.rings) drawRings(ctx, X(0), Y(0), s, dpr);
  else {
    ctx.strokeStyle = "rgba(160,120,255,.45)"; ctx.setLineDash([6 * dpr, 6 * dpr]); ctx.lineWidth = 1.5 * dpr;
    ctx.beginPath(); ctx.arc(X(0), Y(0), DEEP * s, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
  }
  // Veins as the seams they are, under the icons.
  ctx.lineCap = "round"; ctx.lineJoin = "round";
  for (const [id, f] of found) {
    if (f.kind !== "iron" && f.kind !== "copper") continue;
    const t = world.thingsNear(f.x, f.y, 1).find((t) => t.id === id);
    if (!t || !t.lines) continue;
    ctx.strokeStyle = ICON[f.kind]; ctx.lineWidth = Math.max(2 * dpr, 8 * s);
    for (const L of t.lines) { ctx.beginPath(); L.forEach(([x, y], i) => (i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)))); ctx.stroke(); }
  }
  // What you built: small squares, the dock with its icon.
  for (const b of buildings) {
    const d = BUILD[b.type], sz = Math.max(3 * dpr, d.w * SQ * s);
    const cc = centre(b);
    ctx.fillStyle = b.type === "miner" ? (net.powered.has(b) ? "#6dff9a" : "#ff5a5a") : "#7fe8ff";
    ctx.fillRect(X(cc.x) - sz / 2, Y(cc.y) - sz / 2, sz, sz);
  }
  const kinds = new Map();
  const d = dock();
  if (d) { const cc = centre(d); kinds.set("dock", 1); ctx.fillStyle = "rgba(5,8,16,.7)"; ctx.beginPath(); ctx.arc(X(cc.x), Y(cc.y), 9 * dpr, 0, Math.PI * 2); ctx.fill(); drawIcon(ctx, "dock", X(cc.x), Y(cc.y), 5.5 * dpr); }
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
    el.append(`${_t(k === "dock" ? "b.dock" : "k." + k)} ${n > 1 ? "×" + n : ""}`);
    return el;
  }));
}

// ---- Styles --------------------------------------------------------------------------------------------------------
const SWATCH = { frost: "linear-gradient(135deg,#dfe8f2,#7fa6c4 55%,#ffb35c)", dead: "linear-gradient(135deg,#8a8988,#262b31 60%,#ffaa50)" };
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
  syncAct();
  placeNav();
}
$("play").addEventListener("click", () => {
  const first = !save.started;
  save.started = true;
  clearInput();
  setState("play");
  senseTimer = 0;
  writeSave();
  if (first) setTimeout(() => toast(_t("wake")), 600);
});
function toMenu() { clearInput(); stopWork(); writeSave(); setState("menu"); }
$("scanBtn").addEventListener("click", doScan);
$("mapBtn").addEventListener("click", openMap);
$("mapClose").addEventListener("click", closeMap);
$("buildBtn").addEventListener("click", openBuild);
$("actBtn").addEventListener("click", doAct);
$("goal").addEventListener("click", openBuild);

let toastTimer = 0;
function toast(text) {
  const el = $("toast");
  el.textContent = text; el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), 2400);
}

/** Start from a save (a new planet, or a dev scenario). */
function useSave(s) {
  save = { ...fresh(s.style), ...s };
  setupWorld();
  Object.assign(hero, { x: save.x, y: save.y, face: save.face, walk: 0, down: 0 });
  Object.assign(cam, { x: hero.x, y: hero.y });
  seen = new Set(save.seen);
  found = new Map(save.found.map(([id, kind, x, y]) => [id, { kind, x, y }]));
  pings = []; zaps = []; scan = null; work = null; act = null; placing = null;
  inDeep = Math.hypot(hero.x, hero.y) > DEEP; senseTimer = 0;
  $("down").hidden = true;
  writeSave();
}
function newPlanet() {
  useSave(fresh(save.style));
  setState("menu");
  toast(_t("newPlanet.done"));
}

// ---- Back (top left) and the menu drawer (top right) ---------------------------------------------------------------
const nav = GameNav.create({
  title: () => "TBD",
  onOpen() { clearInput(); stopWork(); },
  items: () => [
    { icon: "theme", label: _t("style"), value: save.style, options: STYLE_IDS.map((id) => ({ value: id, label: _t("style." + id) })), onChoose: setStyle },
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4, 5, 6, 7].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    { icon: "restart", label: _t("newPlanet"), onSelect: newPlanet },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else if (state === "play" || state === "build") {
    const row = $("hud").querySelector(".hud-row"); row.prepend(nav.back); row.append(nav.menu);
    if (state === "play") nav.setBack(toMenu, _t("backToMenu"));
    else nav.setBack(cancelBuild, _t("cancel"));
  }
}

function layout() { renderer.resize(innerWidth, innerHeight, Math.min(2, devicePixelRatio || 1)); if (state === "map") drawMap(); }
addEventListener("resize", layout);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { writeSave(); stopLoop(); clearInput(); stopWork(); } else startLoop();
});
addEventListener("pagehide", writeSave);

// For the tests (tests/tbd/e2e.mjs) and for poking around in the console.
window.TBD = {
  get state() { return state; }, get world() { return world; }, hero, cam, get found() { return found; }, get seen() { return seen; },
  get save() { return save; }, get buildings() { return buildings; }, get net() { return net; }, get squares() { return squares; },
  get mobs() { return mobs; }, get act() { return act; }, get work() { return work; }, get placing() { return placing; },
  setStyle, doScan, doAct, openMap, closeMap, openBuild, closeBuild, startBuild, setGhost, place, craft, newPlanet, writeSave, dev: null,
  teleport(x, y) { hero.x = cam.x = x; hero.y = cam.y = y; stopWork(); senseTimer = 0; dirty = true; },
  give(items) { for (const [k, n] of Object.entries(items)) save.pack[k] = Math.min(PACK[k], (save.pack[k] || 0) + n); senseTimer = 0; },
};

// Dev mode (?dev in the address, or tap the logo on the start screen five times): src/dev.js.
const dev = new Dev({
  get world() { return world; }, hero, get save() { return save; }, get seen() { return seen; }, toast,
  teleport: window.TBD.teleport,
  scenario(part) { useSave({ ...fresh(save.style), seed: save.seed, started: true, ...part }); if (state === "menu") $("play").click(); else setState("play"); },
  redrawMap() { if (state === "map") drawMap(); },
  persist() { writeSave(); },
  fill() { save.bat = cap(); save.hull = HULL.max; },
  give() { window.TBD.give({ scrap: 30, iron: 30, copper: 30, core: 5 }); },
});
window.TBD.dev = dev;
$("menu").querySelector(".logo").addEventListener("click", () => dev.tap());

setupWorld();
renderer.setStyle(save.style);
layout();
setState("menu");
setStyle(save.style);
startLoop();
