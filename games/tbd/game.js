// TBD, milestones M1 and M2: the first 20 minutes, then bases and the first factory. Wake up next to your pod with an
// almost empty battery, gather scrap, find the solar cell the pod lost, build a charging dock, craft a hand drill, mine
// ore, fight crawlers for their cores, build the first miner with power on the square build grid. Then: more bases,
// each around a charging dock, with storage, portals and a quantum fabricator; a thermal tap on a vent; smelters,
// presses, assemblers and research centers; drone hubs whose drones move items between them.
// The world is in src/world.js (no browser), every number in src/config.js, the base (grid, buildings, bases, power,
// goals) in src/base.js, the factory (machines, research, drones) in src/factory.js, the crawlers in src/mobs.js, the
// styles in src/styles.js, the drawing in src/render.js and src/drawBase.js, the map in src/map.js, dev mode in
// src/dev.js (with its scenarios in src/scenarios.js).
// This file: input (a floating stick, pinch, taps, keys), the hero and camera, battery and hull, gathering, the
// zapper and missiles, discovering things, the HUD and the goal card, the build panel and build mode, the building
// panels (storage, portals, machines, research…), the start screen, and saving (localStorage "tbd.v1").
// See docs/games/tbd/DESIGN.md, FIRST-20-MINUTES.md and BASES-AND-FACTORY.md.
import { World, DEEP, MAPPED, VEINS, zoneLevel, ZONE, distTo, darkness } from "./src/world.js";
import { Renderer } from "./src/render.js";
import { STYLES, STYLE_IDS } from "./src/styles.js";
import {
  CELL, SPEED, SCAN, FIND_R, BATTERY, HULL, CAMP_R, SHUTDOWN, GATHER, ZAP, SQ, BUILD_R, BUILD, BUILD_CATS, CRAFT, FAB,
  COLLECT_R, BASE, RECIPES, RESEARCH, KWH, MISSILE, PORTAL, BUFFER,
} from "./src/config.js";
import {
  Squares, canPlace, footprint, powerNet, squareAt, room, needs, currentGoal, goalChips, ITEMS, costOf, baseAt, funds,
  payFrom, centreOf, stored, packCap,
} from "./src/base.js";
import { Factory, techUnits, techOpen, bonus, isMachine } from "./src/factory.js";
import { ITEM_COLOR } from "./src/drawBase.js";
import { MapView } from "./src/map.js";
import { Mobs } from "./src/mobs.js";
import { Dev } from "./src/dev.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const KEY = "tbd.v1";
const SAVE_V = 4; // 4: bases, the factory, drones, research (2026-12-15); fewer veins, so older saves start over

// ---- Saving --------------------------------------------------------------------------------------------------------
function fresh(style) {
  return {
    v: SAVE_V, seed: (Math.random() * 4294967296) >>> 0, x: 46, y: 52, face: -0.7, style: style || "dead", zoom: 1, started: false,
    seen: [], found: [], bat: BATTERY.start, hull: HULL.max, pack: {}, tools: {}, built: [], gone: [], collected: 0,
    home: null, factory: {}, map: {},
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
const KEEP = ["ore", "recipe", "name", "drones", "busy", "paid"];
/** A building as it is saved: what drones carry to it counts as delivered. */
function serial(b, extra) {
  const o = { type: b.type, i: b.i, j: b.j };
  for (const k of KEEP) if (b[k] != null) o[k] = b[k];
  if (b.hopper) o.hopper = +b.hopper.toFixed(2);
  if (b.prog) o.prog = +b.prog.toFixed(3);
  for (const k of ["inv", "out"]) {
    const src = { ...(b[k] || {}) };
    if (k === "inv" && extra) for (const [item, n] of Object.entries(extra)) src[item] = (src[item] || 0) + n;
    const keep = Object.entries(src).filter(([, n]) => n > 1e-6).map(([item, n]) => [item, +n.toFixed(3)]);
    if (keep.length) o[k] = Object.fromEntries(keep);
  }
  return o;
}
function writeSave() {
  save.x = Math.round(hero.x); save.y = Math.round(hero.y); save.face = +hero.face.toFixed(2); save.zoom = +cam.zoom.toFixed(2);
  save.seen = [...seen];
  save.found = [...found].map(([id, f]) => [id, f.kind, Math.round(f.x), Math.round(f.y)]);
  save.bat = +save.bat.toFixed(2); save.hull = +save.hull.toFixed(1);
  const fly = factory.inFlight();
  save.built = buildings.map((b) => serial(b, fly.get(b)));
  save.factory = factory.toSave();
  save.gone = [...world.gone];
  try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* storage full or blocked: play on */ }
}

// ---- World, hero, camera, base -------------------------------------------------------------------------------------
let world, squares, buildings = [], net = powerNet([]), factory = new Factory(), areas = [];
const renderer = new Renderer($("cv"), null);
const hero = { x: save.x, y: save.y, face: save.face, walk: 0, down: 0 };
const cam = { x: hero.x, y: hero.y, zoom: save.zoom || 1 };
let seen = new Set(save.seen);
let found = new Map(save.found.map(([id, kind, x, y]) => [id, { kind, x, y }]));
let mobs = new Mobs();
let state = "menu";
let time = 0, last = 0, raf = 0, dirty = false, saveTimer = 0, senseTimer = 0, panelTimer = 0;
let scan = null, scanReady = 0;
let pings = [], zaps = [], zapCd = 0, missiles = [], booms = [], misCd = 0;
let work = null, act = null;   // what the hero is gathering (or the building it could open), and what it could do here
let placing = null;            // build mode: { type, i, j, ok, why, ore }
let sel = null;                // the building whose panel is open ("pack": the pack)
let inDeep = false, lowWarned = false, hurtT = 0;

/** Build the world of the current save: the planet, what was taken from it, and what was built on it. */
function setupWorld() {
  world = new World(save.seed);
  for (const id of save.gone || []) world.gone.add(id);
  squares = new Squares(world);
  buildings = (save.built || []).map((b) => JSON.parse(JSON.stringify(b)));
  factory = new Factory(save.factory || {});
  world.buildOn(buildings.flatMap((b) => footprint(b.type, b.i, b.j)));
  renderer.setWorld(world);
  changed();
  mobs = new Mobs();
}
/** After building or removing something: the power grid, the drone networks and the base areas again. */
function changed() {
  net = powerNet(buildings);
  factory.setup(buildings);
  areas = buildings.filter((b) => b.type === "dock").map((b) => ({ ...centreOf(b), r: BASE.r * SQ, c: "127,232,255" }));
}
const levels = () => factory.research.lvl;
const cap = () => (100 + (save.tools.battery ? BATTERY.module : 0)) * bonus(levels(), "battery");
const hullMax = () => HULL.max + (save.tools.plating ? HULL.plating : 0);
/** How far a scan reaches: further with the wide scanner. */
const scanR = () => SCAN.r * (save.tools.scanner ? SCAN.wide : 1);
const keyOf = (b) => b.i + "," + b.j;
const docks = () => buildings.filter((b) => b.type === "dock");
/** Where you reboot after a shutdown: the dock you charged at last, or the first one. */
const homeDock = () => docks().find((b) => keyOf(b) === save.home) || docks()[0] || null;
const nearPod = () => Math.hypot(hero.x, hero.y) < CAMP_R;
const dockNear = () => docks().find((d) => { const c = centreOf(d); return Math.hypot(hero.x - c.x, hero.y - c.y) < CAMP_R + 40; }) || null;
const atCamp = () => nearPod() || !!dockNear();
/** The storage of the base you are in: costs are paid from it when the pack is short. */
function localStores() {
  const d = baseAt(buildings, hero.x, hero.y, 160);
  if (!d) return [];
  return buildings.filter((b) => b.type === "storage" && baseAt(buildings, centreOf(b).x, centreOf(b).y) === d);
}
const have = () => funds(save.pack, localStores());
/** Energy as people write it: kWh, then MWh, GWh, TWh. */
function energy(kwh) {
  const u = ["kWh", "MWh", "GWh", "TWh", "PWh"];
  let i = 0;
  while (kwh >= 1000 && i < u.length - 1) { kwh /= 1000; i++; }
  return (kwh < 10 ? kwh.toFixed(1) : kwh < 100 ? kwh.toFixed(1) : Math.round(kwh)) + " " + u[i];
}
const kwhOf = (units) => (units / 100) * KWH;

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
  if (e.code === "Escape" && state === "bpanel") closePanel();
});
addEventListener("keyup", (e) => { if (KEYMAP[e.code]) keys.delete(KEYMAP[e.code]); });
function setZoom(z) { cam.zoom = Math.max(0.45, Math.min(2.4, z)); dirty = true; }
function clearInput() { pointers.clear(); stick = null; pinch = null; tap = null; keys.clear(); }
/** A tap on the ground: in build mode it moves the ghost to that square; while playing it opens a building close by. */
function onTap(px, py) {
  const wx = cam.x + (px - innerWidth / 2) / cam.zoom, wy = cam.y + (py - innerHeight / 2) / cam.zoom;
  if (state === "play") {
    const b = buildingAt(wx, wy);
    if (b && Math.hypot(centreOf(b).x - hero.x, centreOf(b).y - hero.y) < BUILD_R + 120) openPanel(b);
    return;
  }
  if (state !== "build") return;
  const d = BUILD[placing.type], [i, j] = squareAt(wx - ((d.w - 1) * SQ) / 2, wy - ((d.h - 1) * SQ) / 2);
  setGhost(i, j);
}
/** The building whose footprint holds a world point (with a little margin for a thumb). */
function buildingAt(x, y) {
  let best = null, bd = 14;
  for (const b of buildings) {
    const d = BUILD[b.type], x0 = b.i * SQ, y0 = b.j * SQ;
    const dist = Math.max(x0 - x, x - (x0 + d.w * SQ), y0 - y, y - (y0 + d.h * SQ), 0);
    if (dist < bd) { bd = dist; best = b; }
  }
  return best;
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
  booms = booms.filter((b) => (b.a -= dt * 2.5) > 0);
  if (sel && state === "bpanel" && (panelTimer -= dt) <= 0) { panelTimer = 0.5; renderPanel(); }
  if (scanReady > 0) { scanReady -= dt; $("scanCd").textContent = scanReady > 0 ? Math.ceil(scanReady) : ""; $("scanBtn").classList.toggle("cool", scanReady > 0); }
  renderer.frame({
    cam, hero, t: time, scan, pings, stick: playing() && stick, sleeping: !save.started || hero.down > 0, budget: state === "menu" ? 8 : 3,
    lights: dev.opt.lights, rings: dev.opt.rings, mobs: mobs.simulated, zaps, missiles, booms, drones: factory.drones,
    base: { buildings, links: net.links, sat: net.sat, areas, focus: focusAreas() },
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
    if (b.type === "dock" || b.type === "portal" || b.type === "hub" || nx < x0 || nx > x1 || ny < y0 || ny > y1) continue; // you drive onto pads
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
  // Charging: the pod only to half, a dock fully; a dock repairs the hull too, and is where you reboot next time.
  const dk = dockNear();
  if (dk) {
    save.bat = Math.min(cap(), save.bat + BATTERY.dock.rate * bonus(levels(), "battery") * dt);
    save.hull = Math.min(hullMax(), save.hull + HULL.dockRepair * dt);
    if (save.home !== keyOf(dk)) { save.home = keyOf(dk); dirty = true; }
  } else if (nearPod() && save.bat < BATTERY.pod.max) save.bat = Math.min(BATTERY.pod.max, save.bat + BATTERY.pod.rate * dt);
  // Gathering.
  if (work) stepWork(dt);
  // The zapper fires by itself at the nearest crawler in range; research makes it hit harder.
  zapCd -= dt;
  if (zapCd <= 0) {
    const c = mobs.nearest(hero.x, hero.y, ZAP.r);
    if (c) {
      zapCd = ZAP.cooldown;
      drain(BATTERY.zap);
      zaps.push({ x1: hero.x, y1: hero.y, x2: c.x, y2: c.y, a: 1 });
      if (mobs.hit(c, ZAP.dmg * bonus(levels(), "weapons"), time)) killed();
    }
  }
  // The missile rack: now and then a missile at the nearest crawler further out; it hits everything around it.
  if (save.tools.missiles) {
    misCd -= dt;
    if (misCd <= 0) {
      const c = mobs.nearest(hero.x, hero.y, MISSILE.r);
      if (c) { misCd = MISSILE.cooldown; drain(MISSILE.cost); missiles.push({ x: hero.x, y: hero.y, c, tx: c.x, ty: c.y, face: hero.face }); }
    }
  }
  for (const m of missiles) {
    if (!m.c.dead) { m.tx = m.c.x; m.ty = m.c.y; }
    const dx = m.tx - m.x, dy = m.ty - m.y, d = Math.hypot(dx, dy), stepL = MISSILE.speed * dt;
    m.face = Math.atan2(dy, dx);
    if (d > stepL) { m.x += (dx / d) * stepL; m.y += (dy / d) * stepL; continue; }
    m.done = true;
    booms.push({ x: m.tx, y: m.ty, r: MISSILE.splash, a: 1 });
    for (const s of mobs.simulated.values()) for (const c of s.list)
      if (!c.dead && Math.hypot(c.x - m.tx, c.y - m.ty) < MISSILE.splash && mobs.hit(c, MISSILE.dmg * bonus(levels(), "weapons"), time)) killed();
    Platform.haptic && Platform.haptic(15);
  }
  missiles = missiles.filter((m) => !m.done);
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
    const c = centreOf(b);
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
/** A crawler died: it drops a core. */
function killed() {
  if (room(save.pack, "core") > 0) { save.pack.core = (save.pack.core || 0) + 1; toast(_t("got", { n: 1, item: _t("i.core") })); }
  else toast(_t("pack.full", { item: _t("i.core") }));
  Platform.haptic && Platform.haptic(20);
}
/** Machines, research and drones run while you play (also with the map or a panel open), never offline. */
function stepMachines(dt) {
  for (const e of factory.step(dt, net)) if (e.type === "research") {
    toast(_t("research.done", { what: _t("r." + e.id), n: e.level }));
    Platform.haptic && Platform.haptic(25);
    dirty = true;
  }
}

function shutdown(why) {
  stopWork();
  if (state === "build") cancelBuild();
  if (state === "bpanel") closePanel();
  hero.down = SHUTDOWN;
  $("down").hidden = false;
  $("downWhy").textContent = _t("down." + why);
  $("downWhere").textContent = homeDock() ? _t("down.dock") : _t("down.pod");
  Platform.haptic && Platform.haptic(60);
}
function reboot() {
  hero.down = 0;
  const d = homeDock();
  if (d) { const c = centreOf(d); hero.x = c.x + 8; hero.y = c.y + 4; save.bat = Math.min(cap(), BATTERY.reboot.dock * bonus(levels(), "battery")); }
  else { hero.x = 46; hero.y = 52; save.bat = BATTERY.reboot.pod; }
  save.hull = hullMax();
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
  if (act.verb === "open") { openPanel(act.b); return; }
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
    found.delete(t.id); pings = pings.filter((p) => p.x !== t.x || p.y !== t.y); // picked up: off the map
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
  else if (act.verb === "open") $("actLabel").textContent = _t("act.open", { what: nameOf(act.b) });
  else if (act.verb === "mine") $("actLabel").textContent = _t("act.mine", { item: _t("i." + act.t.kind) });
  else $("actLabel").textContent = act.t.kind === "cell" ? _t("act.pickcell") : _t("act.pickup", { n: act.t.n || 1 });
}

// ---- Discovering: the map fills in where you've been, things you pass are found --------------------------------------
function sense() {
  const r = 3;
  const ci = Math.floor(hero.x / CELL), cj = Math.floor(hero.y / CELL);
  for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (i * i + j * j <= r * r + 1) seen.add(ci + i + "," + (cj + j));
  for (const t of world.thingsNear(hero.x, hero.y, FIND_R)) if (MAPPED.has(t.kind) && !found.has(t.id)) found.set(t.id, { kind: t.kind, x: t.x, y: t.y });
  // What you stand next to (anywhere along a vein), or a building.
  let near = null, nd = 1e9;
  for (const t of world.thingsNear(hero.x, hero.y, 110)) {
    const d = distTo(t, hero.x, hero.y) - (t.kind === "ruin" ? 50 : t.kind === "camp" ? 30 : 0);
    if (d < 60 && d < nd) { nd = d; near = t; }
  }
  let nb = null;
  for (const b of buildings) {
    const c = centreOf(b), d = Math.hypot(hero.x - c.x, hero.y - c.y) - (BUILD[b.type].w * SQ) / 2;
    if (d < 40 && d < nd) { nd = d; nb = b; }
  }
  if (!work) {
    act = state === "play" && !hero.down ? findAct() : null;
    if (!act && nb && state === "play" && !hero.down) act = { verb: "open", b: nb };
    syncAct();
  }
  const info = $("info");
  if ((near || nb) && state === "play") {
    if (nb) { $("infoName").textContent = nameOf(nb); $("infoText").textContent = buildingInfo(nb); }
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
const nameOf = (b) => (b.type === "portal" && b.name ? b.name : _t("b." + b.type));
const pct = (x) => Math.round(x * 100) + "%";
/** One line about a building, for the info card when you stand next to it. */
function buildingInfo(b) {
  const s = net.sat.has(b) ? net.sat.get(b) : 1, off = net.sat.has(b) && s <= 0;
  if (off) return _t("bi.off");
  const slow = s < 1 ? " " + _t("bi.slow", { p: pct(s) }) : "";
  if (b.type === "dock") return _t(homeDock() === b ? "bi.dock.home" : "bi.dock");
  if (b.type === "miner") return _t("bi.miner", { item: _t("i." + b.ore), rate: Math.round(BUILD.miner.rate * s), n: Math.floor(b.hopper || 0), m: BUILD.miner.hopper }) + slow;
  if (isMachine(b)) return _t("bi.machine", { what: _t("i." + b.recipe) }) + slow;
  if (b.type === "lab") return (factory.research.cur ? _t("bi.lab", { what: _t("r." + factory.research.cur) }) : _t("bi.lab.idle")) + slow;
  if (b.type === "storage") return _t("bi.storage", { n: stored(b), m: BUILD.storage.cap });
  if (b.type === "hub") return _t("bi.hub", { n: b.drones || 0 }) + slow;
  if (b.type === "portal") return _t("bi.portal");
  if (BUILD[b.type].power > 0) { const g = net.gridOf.get(b); return _t("bi.power", { s: g ? g.supply : 0, d: g ? g.demand : 0 }); }
  return _t("b." + b.type + ".d");
}

function doScan() {
  if (state !== "play" || scan || scanReady > 0 || hero.down) return;
  const R = scanR();
  const targets = world.thingsNear(hero.x, hero.y, R).filter((t) => MAPPED.has(t.kind) && !found.has(t.id))
    .map((t) => ({ t, d: Math.max(0, distTo(t, hero.x, hero.y)) })).filter((o) => o.d <= R).sort((a, b) => a.d - b.d);
  scan = { x: hero.x, y: hero.y, r: 0, a: 1, R, targets, n: 0 };
  scanReady = SCAN.cooldown;
  drain(BATTERY.scan);
  Platform.haptic && Platform.haptic(15);
}
function stepScan(dt) {
  scan.r += (scan.R / SCAN.time) * dt;
  scan.a = Math.max(0, 1 - scan.r / scan.R);
  while (scan.targets.length && scan.targets[0].d <= scan.r) {
    const { t } = scan.targets.shift();
    found.set(t.id, { kind: t.kind, x: t.x, y: t.y });
    pings.push({ x: t.x, y: t.y, kind: t.kind, a: 1 });
    scan.n++;
  }
  if (scan.r >= scan.R) { toast(scan.n ? _t("scan.found", { n: scan.n }) : _t("scan.none")); scan = null; dirty = true; }
}

// ---- The HUD: battery, hull, pack, and the goal card --------------------------------------------------------------
const shown = {};
function setText(id, v) { if (shown[id] !== v) { shown[id] = v; $(id).textContent = v; } }
function hud() {
  const p = Math.max(0, Math.min(1, save.bat / cap()));
  $("batBar").style.width = (p * 100).toFixed(1) + "%";
  setText("batPct", Math.ceil(p * 100) + "%");
  const charging = !hero.down && (!!dockNear() || (nearPod() && save.bat < BATTERY.pod.max));
  $("bat").classList.toggle("charging", charging);
  $("bat").classList.toggle("low", p < 0.15);
  $("hullBar").style.width = ((save.hull / hullMax()) * 100).toFixed(1) + "%";
  $("hullM").classList.toggle("low", save.hull < 35);
  // The pack: the first few things in it; tap it for all of it.
  const all = ITEMS.filter((k) => save.pack[k] > 0);
  const text = all.slice(0, 4).map((k) => `${_t("i." + k)} ${save.pack[k]}`).join(" · ") + (all.length > 4 ? ` +${all.length - 4}` : "");
  setText("packText", text || _t("pack.empty"));
}

const DIRS = ["e", "se", "s", "sw", "w", "nw", "n", "ne"];
const dirTo = (x, y, fx = hero.x, fy = hero.y) => _t("dir." + DIRS[(Math.round(Math.atan2(y - fy, x - fx) / (Math.PI / 4)) + 8) % 8]);
/** How far and which way: "1.2 km north-east". 1 m is 16 wu. */
function distText(d, x, y) {
  const m = d / 16;
  return (m < 1000 ? Math.round(m / 10) * 10 + " m" : (m / 1000).toFixed(1) + " km") + (d > 30 ? " " + dirTo(x, y) : "");
}
function goalState() {
  const kinds = new Set([...found.values()].map((f) => f.kind));
  return {
    pack: save.pack, funds: have(), tools: save.tools, buildings, found: kinds, collected: save.collected || 0,
    powered: buildings.filter((b) => b.type === "miner" && (net.sat.get(b) || 0) > 0).length,
    made: factory.made, delivered: factory.delivered, research: levels(), vent: world.starterAt("vent"),
  };
}
function showGoal() {
  const g = goalState(), goal = currentGoal(g), el = $("goal");
  if (!goal) { el.hidden = true; return; }
  el.hidden = false;
  setText("goalName", _t("goal." + goal.id));
  const html = goalChips(goal, g).map(([k, h, need]) => `<span class="chip${h >= need ? " ok" : ""}">${_t("i." + k)} ${h}/${need}</span>`).join("");
  if (shown.goalChips !== html) { shown.goalChips = html; $("goalChips").innerHTML = html; }
  setText("goalHint", goalHint(goal, g));
}
function goalHint(goal, g) {
  const h = goal.hint && goal.hint(g);
  if (h === "cell") return [...found.values()].some((f) => f.kind === "cell") ? _t("hint.cell.found", { dir: dirTo(360, -470) }) : _t("hint.cell");
  if (h === "veins") {
    const want = (save.pack.iron || 0) < 8 ? "iron" : "copper";
    let best = null, bd = 1e9;
    for (const f of found.values()) if (f.kind === want) { const d = Math.hypot(f.x - hero.x, f.y - hero.y); if (d < bd) { bd = d; best = f; } }
    if (!best) return _t("hint.veins");
    return bd < 120 ? _t("hint.veins.here", { item: _t("i." + want) }) : _t("hint.veins.dir", { item: _t("i." + want), dir: dirTo(best.x, best.y) });
  }
  if (h === "nest") { const n = world.starterAt("camp"); return _t("hint.nest", { dir: dirTo(n.x, n.y) }); }
  if (h === "vent") {
    const v = world.starterAt("vent"), d = Math.hypot(v.x - hero.x, v.y - hero.y);
    if (goal.id === "vent") return _t("hint.vent", { dir: dirTo(v.x, v.y) });
    return d < 500 ? _t("hint." + goal.id + ".here") : _t("hint." + goal.id, { dir: dirTo(v.x, v.y), far: distText(d, v.x, v.y) });
  }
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
const chipsFor = (cost, pack = have()) => needs(pack, cost).map(([k, h, need]) => `<span class="chip${h >= need ? " ok" : ""}">${_t("i." + k)} ${h}/${need}</span>`).join("");
const locked = (id) => BUILD[id].needs && !(levels()[BUILD[id].needs] > 0);
function renderBuild() {
  const camp = atCamp(), rows = [], pack = have(), stores = localStores();
  rows.push(`<h3>${_t("craft")}</h3><p class="sub">${camp ? _t("craft.here") : _t("craft.away")}</p>`);
  for (const id of Object.keys(CRAFT)) {
    const done = !!save.tools[id], c = CRAFT[id].cost, ok = camp && !done && needs(pack, c).every(([, h, n]) => h >= n);
    rows.push(`<div class="bp${done ? " done" : ""}"><div><strong>${_t("c." + id)}</strong><small>${_t("c." + id + ".d")}</small><div class="chips">${done ? `<span class="chip ok">${_t("have")}</span>` : chipsFor(c, pack)}</div></div>
      <button type="button" class="pill btn" data-craft="${id}" ${ok ? "" : "disabled"}>${_t("make")}</button></div>`);
  }
  rows.push(`<p class="sub">${stores.length ? _t("build.stores") : _t("build.sub")}</p>`);
  for (const [cat, ids] of BUILD_CATS) {
    rows.push(`<h3>${_t("cat." + cat)}</h3>`);
    if (cat === "base") rows.push(`<p class="sub">${_t("cat.base.d")}</p>`);
    for (const id of ids) {
      const lock = locked(id), c = costOf(id, buildings), ok = !lock && needs(pack, c).every(([, h, n]) => h >= n);
      const n = buildings.filter((b) => b.type === id).length;
      rows.push(`<div class="bp${lock ? " done" : ""}"><div><strong>${_t("b." + id)}${n ? ` <em>×${n}</em>` : ""}</strong><small>${_t("b." + id + ".d")}</small><div class="chips">${lock ? `<span class="chip">${_t("needs", { what: _t("r." + BUILD[id].needs) })}</span>` : chipsFor(c, pack)}</div></div>
        <button type="button" class="pill btn" data-build="${id}" ${ok ? "" : "disabled"}>${_t("place")}</button></div>`);
    }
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
  if (save.tools[id] || !atCamp() || !payFrom(save.pack, localStores(), c)) return false;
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
  const type = placing.type, p = canPlace(squares, buildings, type, i, j), d = BUILD[type];
  const c = { x: (i + d.w / 2) * SQ, y: (j + d.h / 2) * SQ };
  let { ok, why } = p;
  if (ok && Math.hypot(c.x - hero.x, c.y - hero.y) > BUILD_R) { ok = false; why = "far"; }
  if (ok && !needs(have(), costOf(type, buildings)).every(([, h, n]) => h >= n)) { ok = false; why = "cost"; }
  // The circles that matter for this building: the bases for base buildings and docks, the reach of drone hubs.
  const circles = [];
  if (d.cat === "base") for (const b of docks()) circles.push({ ...centreOf(b), r: (type === "dock" ? BASE.apart : BASE.r) * SQ, c: type === "dock" ? "255,120,120" : "127,232,255" });
  if (type === "hub") { for (const b of buildings) if (b.type === "hub") circles.push({ ...centreOf(b), r: factory.reach() * SQ, c: "255,192,74" }); circles.push({ ...c, r: factory.reach() * SQ, c: "255,220,140" }); }
  if (type === "dock") circles.push({ ...c, r: BASE.r * SQ, c: "127,232,255" });
  Object.assign(placing, { i, j, ok, why, ore: p.ore || squares.at(i, j).ore, areas: circles });
  $("buildHint").textContent = ok ? (type === "miner" ? _t("why.okMiner", { item: _t("i." + placing.ore) }) : _t("why.ok")) : _t("why." + why);
  $("placeBtn").disabled = !ok;
}
let portalNames = 0;
function place() {
  if (state !== "build" || !placing) return false;
  setGhost(placing.i, placing.j); // the hero may have driven off since
  if (!placing.ok) return false;
  const type = placing.type, cost = costOf(type, buildings);
  if (!payFrom(save.pack, localStores(), cost)) return false;
  const b = { type, i: placing.i, j: placing.j, paid: cost };
  if (type === "miner") { b.ore = placing.ore; b.hopper = 0; }
  if (type === "portal") b.name = portalName();
  if (type === "dock" && !homeDock()) save.home = keyOf(b);
  buildings.push(b);
  renderer.repaint(world.buildOn(footprint(b.type, b.i, b.j)));
  changed();
  const s = net.sat.has(b) ? net.sat.get(b) : 1;
  toast(_t("built.toast", { what: nameOf(b) }) + (type === "dock" ? " " + _t("built.dock") : s <= 0 ? " " + _t("built.nopower") : ""));
  Platform.haptic && Platform.haptic(25);
  endBuild();
  writeSave();
  return true;
}
/** A new portal's name: Portal A, B, C… (rename it in its panel). */
function portalName() {
  const used = new Set(buildings.filter((b) => b.type === "portal").map((b) => b.name));
  for (let k = 0; k < 26; k++) { const n = _t("portal.name", { l: String.fromCharCode(65 + k) }); if (!used.has(n)) return n; }
  return _t("b.portal") + " " + (++portalNames);
}
function cancelBuild() { endBuild(); }
function endBuild() { placing = null; if (state === "build") setState("play"); senseTimer = 0; }
$("placeBtn").addEventListener("click", place);
$("cancelBtn").addEventListener("click", cancelBuild);

// ---- Building panels: what each building does, and what you can do with it ---------------------------------------------
let armed = null; // "dismantle": the second tap dismantles
function openPanel(b) {
  if (state !== "play" || hero.down) return;
  clearInput(); stopWork();
  sel = b; armed = null;
  setState("bpanel");
  $("bpanel").hidden = false;
  renderPanel(true);
  nav.setBack(closePanel, _t("close"));
}
function closePanel() {
  $("bpanel").hidden = true; sel = null;
  if (state === "bpanel") { setState("play"); senseTimer = 0; }
}
/** Circles to show strongly while a panel is open: the base of a dock, the reach of a hub. */
function focusAreas() {
  if (!sel || sel === "pack" || state !== "bpanel") return null;
  if (sel.type === "dock") return [{ ...centreOf(sel), r: BASE.r * SQ, c: "127,232,255" }];
  if (sel.type === "hub") return [{ ...centreOf(sel), r: factory.reach() * SQ, c: "255,192,74" }];
  return null;
}
const itemChips = (o, empty = true) => {
  const e = Object.entries(o || {}).filter(([, n]) => n >= 1);
  return e.length ? e.map(([k, n]) => `<span class="chip item" style="--c:rgb(${ITEM_COLOR[k] || "200,200,200"})"><i></i>${_t("i." + k)} ${Math.floor(n)}</span>`).join("") : empty ? `<span class="chip">${_t("empty")}</span>` : "";
};
const bar = (f) => `<span class="pbar"><i style="width:${Math.round(Math.max(0, Math.min(1, f)) * 100)}%"></i></span>`;
const btn = (act, label, ok = true, extra = "") => `<button type="button" class="pill btn" data-act="${act}" ${extra} ${ok ? "" : "disabled"}>${label}</button>`;
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
let panelDown = false;
$("bpanel").addEventListener("pointerdown", () => { panelDown = true; });
addEventListener("pointerup", () => setTimeout(() => { panelDown = false; }, 0));

function renderPanel(force) {
  if (!sel) return;
  if (!force && (panelDown || document.activeElement === $("portalName"))) return;
  const html = sel === "pack" ? packHtml() : panelHtml(sel);
  if (!force && html === shown.panel) return;
  shown.panel = html;
  $("bpTitle").textContent = sel === "pack" ? _t("pack") : nameOf(sel);
  $("bpBody").innerHTML = html;
}

/** The pack: everything you carry, your battery in energy, your tools. */
function packHtml() {
  const rows = [`<div class="bp"><div><strong>${_t("pack.battery", { e: energy(kwhOf(save.bat)), m: energy(kwhOf(cap())) })}</strong><small>${_t("pack.hull", { n: Math.round(save.hull), m: hullMax() })}</small></div></div>`];
  rows.push(`<h3>${_t("pack")}</h3><div class="chips">${itemChips(save.pack)}</div>`);
  const tools = [...Object.keys(CRAFT), ...Object.keys(FAB).filter((k) => FAB[k].tool)].filter((k) => save.tools[k]);
  if (tools.length) rows.push(`<h3>${_t("tools")}</h3><div class="chips">${tools.map((k) => `<span class="chip ok">${_t((CRAFT[k] ? "c." : "f.") + k)}</span>`).join("")}</div>`);
  const stores = localStores();
  if (stores.length) rows.push(`<h3>${_t("pack.base")}</h3><div class="chips">${itemChips(funds({}, stores))}</div>`);
  return rows.join("");
}

function panelHtml(b) {
  const d = BUILD[b.type], rows = [];
  // Power: what the grid gives and needs.
  const g = net.gridOf.get(b), s = net.sat.has(b) ? net.sat.get(b) : 1;
  if (g && (d.power || b.type === "pylon")) rows.push(`<p class="sub">${_t("p.grid", { s: g.supply, d: g.demand })}${d.power < 0 ? " · " + (s <= 0 ? _t("p.none") : s < 1 ? _t("p.slow", { p: pct(s) }) : _t("p.full")) : ""}</p>`);
  else if (d.power < 0) rows.push(`<p class="sub warn">${_t("p.none")} ${_t("p.how")}</p>`);
  rows.push(`<p class="sub">${_t("b." + b.type + ".d")}</p>`);
  const pack = save.pack;
  if (b.type === "dock") {
    const n = buildings.filter((o) => o !== b && baseAt(buildings, centreOf(o).x, centreOf(o).y) === b).length;
    rows.push(`<div class="bp"><div><strong>${homeDock() === b ? _t("dock.home") : _t("dock.other")}</strong><small>${_t("dock.base", { n })} ${_t("pack.battery", { e: energy(kwhOf(save.bat)), m: energy(kwhOf(cap())) })}</small></div>${homeDock() === b ? "" : btn("home", _t("dock.sethome"))}</div>`);
  } else if (b.type === "storage") {
    rows.push(`<div class="bp"><div><strong>${_t("st.fill", { n: stored(b), m: d.cap })}</strong>${bar(stored(b) / d.cap)}</div>${btn("deposit", _t("st.deposit"), Object.values(pack).some((n) => n > 0))}</div>`);
    const items = ITEMS.filter((k) => (b.inv[k] || 0) >= 1);
    rows.push(items.length ? items.map((k) => `<div class="bp slim"><div><span class="chip item" style="--c:rgb(${ITEM_COLOR[k]})"><i></i>${_t("i." + k)} ${Math.floor(b.inv[k])}</span></div>${btn("take", _t("st.take"), room(pack, k) > 0, `data-item="${k}"`)}</div>`).join("") : `<p class="sub">${_t("st.empty")}</p>`);
  } else if (b.type === "portal") {
    rows.push(`<div class="bp"><div><label class="sub" for="portalName">${_t("portal.rename")}</label><input id="portalName" maxlength="18" value="${esc(b.name || "")}" autocomplete="off"></div>${btn("rename", _t("portal.save"))}</div>`);
    const others = buildings.filter((o) => o.type === "portal" && o !== b);
    if (!others.length) rows.push(`<p class="sub">${_t("portal.alone")}</p>`);
    const here = s > 0;
    for (const o of others) {
      const c = centreOf(o), on = (net.sat.get(o) || 0) > 0, ok = here && on && save.bat > PORTAL.cost;
      rows.push(`<div class="bp"><div><strong>${esc(o.name || _t("b.portal"))}</strong><small>${distText(Math.hypot(c.x - hero.x, c.y - hero.y), c.x, c.y)}${on ? "" : " · " + _t("p.none")}</small></div>${btn("travel", _t("portal.go"), ok, `data-to="${buildings.indexOf(o)}"`)}</div>`);
    }
  } else if (b.type === "fab") {
    const f = have();
    for (const [id, r] of Object.entries(FAB)) {
      const lock = r.needs && !(levels()[r.needs] > 0), done = r.tool && save.tools[id];
      const ok = !lock && !done && s > 0 && needs(f, r.cost).every(([, h, n]) => h >= n) && (r.tool || room(pack, id) > 0);
      rows.push(`<div class="bp${done || lock ? " done" : ""}"><div><strong>${_t("f." + id)}</strong><small>${_t("f." + id + ".d")}</small><div class="chips">${done ? `<span class="chip ok">${_t("have")}</span>` : lock ? `<span class="chip">${_t("needs", { what: _t("r." + r.needs) })}</span>` : chipsFor(r.cost, f)}</div></div>${btn("fab", _t("make"), ok, `data-id="${id}"`)}</div>`);
    }
  } else if (b.type === "miner") {
    rows.push(`<div class="bp"><div><strong>${_t("i." + b.ore)} ${Math.floor(b.hopper || 0)}/${d.hopper}</strong>${bar((b.hopper || 0) / d.hopper)}<small>${factory.hubOf.has(b) ? _t("in.hub") : _t("in.nohub")}</small></div>${btn("unload", _t("m.take"), (b.hopper || 0) >= 1)}</div>`);
  } else if (isMachine(b)) {
    rows.push(`<div class="chips recipes">${d.recipes.map((r) => `<button type="button" class="chip pick${b.recipe === r ? " on" : ""}" data-act="recipe" data-r="${r}">${_t("i." + r)}</button>`).join("")}</div>`);
    const R = RECIPES[b.recipe];
    rows.push(`<p class="sub">${_t("m.recipe", { in: Object.entries(R.in).map(([k, n]) => n + " " + _t("i." + k)).join(" + "), out: R.out + " " + _t("i." + b.recipe), t: R.time })}</p>`);
    rows.push(`<div class="bp"><div><strong>${_t("m.in")}</strong><div class="chips">${itemChips(b.inv)}</div></div>${btn("load", _t("m.load"), Object.keys(R.in).some((k) => pack[k] > 0))}</div>`);
    rows.push(`<div class="bp"><div><strong>${_t("m.out")}</strong><div class="chips">${itemChips(b.out)}</div>${b.busy ? bar(b.prog || 0) : ""}</div>${btn("unload", _t("m.take"), Object.values(b.out).some((n) => n >= 1))}</div>`);
    rows.push(`<p class="sub">${factory.hubOf.has(b) ? _t("in.hub") : _t("in.nohub")}</p>`);
  } else if (b.type === "lab") {
    const R = factory.research;
    if (R.cur) rows.push(`<div class="bp"><div><strong>${_t("lab.now", { what: _t("r." + R.cur) })}</strong>${bar((R.prog[R.cur] || 0) / techUnits(R.cur, R.lvl[R.cur] || 0))}<small>${_t("lab.units", { n: R.prog[R.cur] || 0, m: techUnits(R.cur, R.lvl[R.cur] || 0) })} · ${_t("lab.unit", { what: Object.entries(RESEARCH[R.cur].unit).map(([k, n]) => n + " " + _t("i." + k)).join(" + ") })}</small></div></div>`);
    else rows.push(`<p class="sub warn">${_t("lab.pick")}</p>`);
    rows.push(`<div class="bp"><div><strong>${_t("m.in")}</strong><div class="chips">${itemChips(b.inv)}</div>${b.busy ? bar(b.prog || 0) : ""}</div>${btn("load", _t("m.load"), !!R.cur && Object.keys(RESEARCH[R.cur].unit).some((k) => pack[k] > 0))}</div>`);
    rows.push(`<h3>${_t("lab.techs")}</h3>`);
    for (const id of Object.keys(RESEARCH)) {
      const r = RESEARCH[id], lv = R.lvl[id] || 0, open = techOpen(id, R.lvl), done = !r.endless && lv > 0;
      const extra = id === "battery" ? " " + _t("lab.battery", { a: energy(kwhOf(cap())), b: energy(kwhOf(cap() * (1 + r.per))) }) : "";
      const tag = done ? `<span class="chip ok">${_t("lab.done")}</span>` : r.endless && lv ? `<span class="chip ok">${_t("lab.level", { n: lv })}</span>` : "";
      rows.push(`<div class="bp${done || !open ? " done" : ""}"><div><strong>${_t("r." + id)} ${tag}</strong><small>${_t("r." + id + ".d")}${extra}</small><small>${open ? _t("lab.cost", { n: techUnits(id, lv), what: Object.entries(r.unit).map(([k, n]) => n + " " + _t("i." + k)).join(" + ") }) : done ? "" : _t("needs", { what: _t("r." + r.after) })}</small></div>${done ? "" : R.cur === id ? `<span class="chip ok">${_t("lab.busy")}</span>` : btn("tech", _t("lab.go"), open, `data-id="${id}"`)}</div>`);
    }
  } else if (b.type === "hub") {
    const netw = factory.netOf.get(b), n = netw ? netw.members.length : 0;
    rows.push(`<div class="bp"><div><strong>${_t("hub.drones", { n: b.drones, m: factory.maxDrones() })}</strong><small>${_t("hub.add.d")}</small></div>${btn("drone", _t("hub.add"), b.drones < factory.maxDrones() && (have().drone || 0) > 0)}</div>`);
    rows.push(`<p class="sub">${_t("hub.net", { n, h: netw ? netw.hubs.length : 1, r: factory.reach() })}</p><p class="sub">${_t("hub.moved", { n: Math.floor(factory.delivered) })}</p>`);
  }
  rows.push(`<p class="danger">${btn("dismantle", armed === "dismantle" ? _t("dis.sure") : _t("dis"))}</p>`);
  return rows.join("");
}

$("bpanel").addEventListener("click", (e) => {
  if (e.target === $("bpanel") || e.target.closest("[data-a=close]")) { closePanel(); return; }
  const a = e.target.closest("[data-act]");
  if (!a || a.disabled || !sel) return;
  const b = sel, act = a.dataset.act, pack = save.pack;
  if (act !== "dismantle") armed = null;
  if (act === "home") { save.home = keyOf(b); toast(_t("dock.homed")); }
  else if (act === "deposit") {
    let n = 0;
    for (const k of ITEMS) {
      const q = Math.min(pack[k] || 0, BUILD.storage.cap - stored(b));
      if (q > 0) { b.inv[k] = (b.inv[k] || 0) + q; pack[k] -= q; n += q; if (!pack[k]) delete pack[k]; }
    }
    toast(n ? _t("st.put", { n }) : _t("st.full"));
  } else if (act === "take") {
    const k = a.dataset.item, q = Math.min(Math.floor(b.inv[k] || 0), room(pack, k));
    if (q > 0) { b.inv[k] -= q; if (b.inv[k] < 1e-6) delete b.inv[k]; pack[k] = (pack[k] || 0) + q; toast(_t("got", { n: q, item: _t("i." + k) })); }
  } else if (act === "rename") {
    const v = $("portalName").value.trim().slice(0, 18);
    b.name = v || portalName();
    $("portalName").blur();
    toast(_t("portal.named", { name: b.name }));
  } else if (act === "travel") travel(buildings[+a.dataset.to]);
  else if (act === "fab") fab(a.dataset.id);
  else if (act === "unload") {
    if (b.type === "miner") {
      const q = Math.min(Math.floor(b.hopper || 0), room(pack, b.ore));
      if (q > 0) { b.hopper -= q; pack[b.ore] = (pack[b.ore] || 0) + q; save.collected = (save.collected || 0) + q; toast(_t("got", { n: q, item: _t("i." + b.ore) })); }
    } else for (const [k, n] of Object.entries(b.out)) {
      const q = Math.min(Math.floor(n), room(pack, k));
      if (q > 0) { b.out[k] -= q; if (b.out[k] < 1e-6) delete b.out[k]; pack[k] = (pack[k] || 0) + q; toast(_t("got", { n: q, item: _t("i." + k) })); }
    }
  } else if (act === "load") {
    const unit = b.type === "lab" ? RESEARCH[factory.research.cur].unit : RECIPES[b.recipe].in;
    let n = 0;
    for (const [k, per] of Object.entries(unit)) {
      const q = Math.min(pack[k] || 0, Math.max(0, per * BUFFER * 5 - (b.inv[k] || 0)));
      if (q > 0) { b.inv[k] = (b.inv[k] || 0) + q; pack[k] -= q; if (!pack[k]) delete pack[k]; n += q; }
    }
    toast(n ? _t("m.loaded", { n }) : _t("m.nothing"));
  } else if (act === "recipe") { b.recipe = a.dataset.r; }
  else if (act === "tech") { factory.research.cur = a.dataset.id; toast(_t("lab.started", { what: _t("r." + a.dataset.id) })); }
  else if (act === "drone") {
    if (payFrom(pack, localStores(), { drone: 1 })) { b.drones++; changed(); toast(_t("hub.added")); }
  } else if (act === "dismantle") {
    if (armed !== "dismantle") armed = "dismantle";
    else { dismantle(b); return; }
  }
  dirty = true;
  renderPanel(true);
});

/** Take a building down: everything it cost comes back, with what was in it, into the pack (or the base's storage). */
function dismantle(b) {
  if (b.type === "storage" && stored(b) > 0) { toast(_t("dis.empty")); armed = null; renderPanel(true); return; }
  const back = { ...(b.paid || costOf(b.type, buildings.filter((o) => o !== b))) };
  for (const o of [b.inv, b.out]) for (const [k, n] of Object.entries(o || {})) back[k] = (back[k] || 0) + Math.floor(n);
  if (b.type === "miner" && b.hopper >= 1) back[b.ore] = (back[b.ore] || 0) + Math.floor(b.hopper);
  if (b.type === "hub" && b.drones > 0) back.drone = (back.drone || 0) + b.drones;
  buildings.splice(buildings.indexOf(b), 1);
  const stores = localStores();
  let lost = 0;
  for (const [k, n] of Object.entries(back)) {
    let left = n;
    const q = Math.min(left, room(save.pack, k));
    save.pack[k] = (save.pack[k] || 0) + q; left -= q;
    for (const s of stores) { const r = Math.min(left, BUILD.storage.cap - stored(s)); if (r > 0) { s.inv[k] = (s.inv[k] || 0) + r; left -= r; } }
    lost += left;
  }
  for (const [k, n] of Object.entries(save.pack)) if (!n) delete save.pack[k];
  world.built.clear();
  world.buildOn(buildings.flatMap((o) => footprint(o.type, o.i, o.j)));
  renderer.repaint([...new Set(footprint(b.type, b.i, b.j).map(([i, j]) => Math.floor((i * SQ) / 256) + "," + Math.floor((j * SQ) / 256)))]);
  if (save.home === keyOf(b) && b.type === "dock") save.home = null;
  changed();
  toast(_t("dis.done", { what: nameOf(b) }) + (lost ? " " + _t("dis.lost", { n: lost }) : ""));
  closePanel();
  writeSave();
}

/** Through a portal to another one: both need power, and it costs a little battery. */
function travel(to) {
  const from = sel;
  if (!to || !from || (net.sat.get(from) || 0) <= 0 || (net.sat.get(to) || 0) <= 0) { toast(_t("p.none")); return; }
  if (save.bat <= PORTAL.cost) { toast(_t("bat.low")); return; }
  drain(PORTAL.cost);
  const c = centreOf(to);
  closePanel();
  hero.x = c.x; hero.y = c.y + BUILD.portal.h * SQ * 0.5 + 26; hero.face = Math.PI / 2;
  cam.x = hero.x; cam.y = hero.y;
  const f = $("flash"); f.classList.remove("on"); void f.offsetWidth; f.classList.add("on");
  toast(_t("portal.arrived", { name: to.name || _t("b.portal") }));
  Platform.haptic && Platform.haptic(30);
  senseTimer = 0; dirty = true;
  writeSave();
}

/** The quantum fabricator makes a mid-tier thing from the pack and the base's storage. */
function fab(id) {
  const r = FAB[id];
  if (r.tool && save.tools[id]) return;
  if (!r.tool && room(save.pack, id) <= 0) { toast(_t("pack.full", { item: _t("i." + id) })); return; }
  if (!payFrom(save.pack, localStores(), r.cost)) return;
  if (r.tool) save.tools[id] = true; else save.pack[id] = (save.pack[id] || 0) + 1;
  if (id === "plating") save.hull = Math.min(hullMax(), save.hull + HULL.plating);
  toast(_t("made", { what: _t("f." + id) }));
  Platform.haptic && Platform.haptic(20);
}
$("pack").addEventListener("click", () => openPanel("pack"));

// ---- The map -------------------------------------------------------------------------------------------------------
const mapView = new MapView($("mapcv"), $("legend"), $("mapInfo"), () => ({
  world, hero, seen, found, buildings, net, rings: dev.opt.rings, t: _t, style: save.style, hubReach: factory.reach(),
  ground: (cls) => { const c = renderer.st.ground[cls], f = 0.62; return [c[0] * f | 0, c[1] * f | 0, c[2] * f | 0]; },
  vein: (id, f) => world.thingsNear(f.x, f.y, 1).find((t) => t.id === id),
  dist: (d, x, y) => distText(d, x, y),
}), (save.map = save.map || {}));
function openMap() {
  if (state !== "play") return;
  clearInput(); stopWork();
  state = "map";
  $("map").hidden = false;
  $("info").hidden = true; syncAct();
  nav.setBack(closeMap, _t("close"));
  mapView.store = save.map = save.map || {};
  mapView.open();
  $("mapCount").textContent = _t("map.count", { n: found.size });
}
function closeMap() {
  $("map").hidden = true;
  state = "play";
  placeNav();
  dirty = true;
}
function drawMap() { mapView.draw(); }
$("mapIn").addEventListener("click", () => mapView.zoomBy(1.6));
$("mapOut").addEventListener("click", () => mapView.zoomBy(1 / 1.6));
$("mapMe").addEventListener("click", () => mapView.me());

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
  pings = []; zaps = []; missiles = []; booms = []; scan = null; work = null; act = null; placing = null;
  if (sel) { $("bpanel").hidden = true; sel = null; }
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
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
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
  get factory() { return factory; }, get sel() { return sel; }, get map() { return mapView; }, cap, energy,
  setStyle, doScan, doAct, openMap, closeMap, openBuild, closeBuild, startBuild, setGhost, place, craft, newPlanet, writeSave, dev: null,
  openPanel, closePanel, travel, dismantle, fab, changed,
  teleport(x, y) { hero.x = cam.x = x; hero.y = cam.y = y; stopWork(); senseTimer = 0; dirty = true; },
  give(items) { for (const [k, n] of Object.entries(items)) save.pack[k] = Math.min(packCap(k), (save.pack[k] || 0) + n); senseTimer = 0; },
};

// Dev mode (?dev in the address, or tap the logo on the start screen five times): src/dev.js.
const dev = new Dev({
  get world() { return world; }, hero, get save() { return save; }, get seen() { return seen; }, toast,
  teleport: window.TBD.teleport,
  scenario(part) { useSave({ ...fresh(save.style), seed: save.seed, started: true, ...part }); if (state === "menu") $("play").click(); else setState("play"); },
  redrawMap() { if (state === "map") drawMap(); },
  persist() { writeSave(); },
  fill() { save.bat = cap(); save.hull = hullMax(); },
  give() { window.TBD.give({ scrap: 30, iron: 30, copper: 30, core: 5, ironbar: 30, copperbar: 30, plate: 30, wire: 30, circuit: 10, frame: 5, drone: 2 }); },
  buildings: () => buildings,
  finishResearch() {
    const R = factory.research, id = R.cur;
    if (!id) return false;
    R.lvl[id] = (R.lvl[id] || 0) + 1; R.prog[id] = 0;
    if (!RESEARCH[id].endless) R.cur = null;
    toast(_t("research.done", { what: _t("r." + id), n: R.lvl[id] }));
    changed();
    return true;
  },
});
window.TBD.dev = dev;
$("menu").querySelector(".logo").addEventListener("click", () => dev.tap());

setupWorld();
renderer.setStyle(save.style);
layout();
setState("menu");
setStyle(save.style);
startLoop();
