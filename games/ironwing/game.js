// Ironwing: the app shell. Screens (the lobby with the open regions and each region's endless map, the hangar,
// a level, the result, the level selector), the fixed-step loop, the HUD, sound and saving. The rules live in
// src/engine.js (one level's world), src/shop.js (the hangar, a ship's power), src/levels/ (the regions, threat,
// generated levels) and src/config.js (every number); src/render/ draws; src/ui/ takes input and shows the hangar.
//
// Saves under "ironwing.v1" in localStorage: credits, the ship (parts and levels), finished levels with their
// best result (hand-made ids and generated ones like "sahara-7"; how deep you are in a region and which regions
// are open follow from these), the blueprints owned (`bp`: part ids; bosses in a region hand them out, and a save
// from before them gets the ones its beaten bosses earned), the region last flown, the difficulty and the settings.
// Saved at the start of every level and in the hangar. Saves from before the endless regions load as they are.
// Test flights from the level selector (or a link like ?level=dustline&ship=max&god=1&enemies=off&speed=2,
// or ?ground=sahara) save nothing: no credits, no results. Only the selector's own choices are kept.
// Intel (the unit manual): chapters per region, a page per unit with its picture moving, and Watch it fly, a
// test flight with only that unit. The save keeps `seen`: the enemy types met in campaign levels. Its last
// chapter, Weapons (src/armoury.js), has a page per gun, pod and special: a live firing range at any level, the
// numbers and costs per level, and Fly it, a test flight with only that weapon.
// Nothing runs in the menus, while paused or in the background: the frame loop only runs while flying (and
// Intel's picture, while a page is open).
import { CONFIG, START_SHIP, START_CREDITS, W, H, PARTS, MAX_LV, CURVE, PRICE_STEP } from "./src/config.js";
import { World, DT } from "./src/engine.js";
import {
  LEVELS, CAMPAIGN, FIRST, WORLDS, REGIONS, ORDER, openLevels, groundLevel, getLevel, parseId, threatOf, regionOpen,
  playable, nextIn, after, opens, deepest, cleanDone, firstGen, idAt, gateOf, prevRegion, isBossLevel, missionAt, earnedBlueprints, regionStart,
} from "./src/levels/index.js";
import { demoLevel } from "./src/levels/generate.js";
import { CHAPTERS, GROUPS, byId, pagesOf, statsOf, foundIn, pageState, chapterOpen, cleanSeen, demoRegion } from "./src/intel.js";
import { Specimen } from "./src/render/specimen.js";
import { WEAPONS, ARM_GROUPS, weaponById, statsAt, strength, strengthUnit, costAt, vsCurve, TABLE_LEVELS, ARMOURS, rangeShip, rangeLevelFor, armourFor } from "./src/armoury.js";
import { FiringRange, SPECIAL_EVERY } from "./src/render/range.js";
import { Renderer } from "./src/render/render.js";
import { loadArt, useArt } from "./src/render/sprites.js";
import { Sound } from "./src/audio.js";
import { Controls } from "./src/ui/controls.js";
import { Hangar } from "./src/ui/hangar.js";
import { cleanShip, cloneShip, cleanBp, fullShipFor, shipPower } from "./src/shop.js";
import { botInput } from "./src/bot.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const fmt = (n) => Math.round(n).toLocaleString(I18n.lang);
const CR = '<svg viewBox="0 0 24 24" class="cr" aria-hidden="true"><path d="M12 2l8.7 5v10L12 22l-8.7-5V7z" fill="currentColor"/><path d="M12 7l4 5-4 5-4-5z" fill="rgba(0,0,0,.35)"/></svg>';
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const DIFFS = ["easy", "normal", "hard"];
const SENS = [0.75, 1, 1.35];
const SPEEDS = [1, 2, 4];
/** The level selector's choices: which region it shows, and how a test flight flies. */
const TEST = () => ({ world: "earth", region: "sahara", ship: "own", god: false, enemies: true, speed: 1, n: 6 });
function cleanTest(raw) {
  const t = TEST();
  if (raw && typeof raw === "object") {
    if (REGIONS[raw.region]) t.region = raw.region;
    t.world = WORLDS.some((w) => w.id === raw.world) ? raw.world : REGIONS[t.region].world;
    if (raw.ship === "max") t.ship = "max";
    t.god = raw.god === true;
    t.enemies = raw.enemies !== false;
    if (SPEEDS.includes(raw.speed)) t.speed = raw.speed;
    if (Number.isInteger(raw.n) && raw.n >= 1 && raw.n <= 9999) t.n = raw.n;
  }
  return t;
}

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "ironwing.v1";
function loadSave() {
  const fresh = {
    credits: START_CREDITS, ship: cloneShip(START_SHIP), done: {}, bp: [], region: "sahara", diff: "normal",
    sound: true, haptics: true, liftPause: true, sens: 1, assist: false, reduceMotion: false, perf: false, art: true, tips: {}, test: TEST(), seen: [],
  };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") {
      for (const k in fresh) if (k in s) fresh[k] = s[k];
      fresh.ship = cleanShip(s.ship);
      fresh.credits = Math.max(0, Math.round(Number(fresh.credits) || 0));
      if (!DIFFS.includes(fresh.diff)) fresh.diff = "normal";
      fresh.done = cleanDone(fresh.done);
      fresh.bp = cleanBp([...(Array.isArray(fresh.bp) ? fresh.bp : []), ...earnedBlueprints(fresh.done)], fresh.ship);
      if (!REGIONS[fresh.region] || !regionOpen(fresh.done, fresh.region)) fresh.region = "sahara";
      fresh.test = cleanTest(fresh.test);
      fresh.seen = cleanSeen(fresh.seen);
    }
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
let save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | hangar | play | pause | hold | over | select | intel
let world = null, levelId = FIRST;
let flight = null;             // a test flight's options ({ ship, god, enemies, speed }), or null in the campaign
let raf = 0, last = 0, acc = 0, toastTimer = 0;
let autopilot = false, speed = 1;
let perf = { frames: 0, t: 0, sim: 0, fps: 0, ms: 0 };
const sound = new Sound();
sound.on = save.sound;
// The Blender sprites (render/sprites.js ART) before the first picture, so the game never starts with the code
// drawings and swaps them a moment later.
useArt(save.art !== false);
await loadArt();
const R = new Renderer($("cv"));
R.reduceMotion = save.reduceMotion || matchMedia("(prefers-reduced-motion: reduce)").matches;
const controls = new Controls($("cv"), {
  toField: (x, y) => R.toField(x, y),
  scale: () => R.field.s,
  onLift: () => { if (state === "play" && save.liftPause && !autopilot) setState("hold"); },
  onTouch: () => { sound.unlock(); if (state === "hold") setState("play"); },
});
controls.sens = save.sens;
const hangar = new Hangar($("hangarCard"), { onChange: () => writeSave(), sound, onTry: (id) => showArms(id) });
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
/** A level's name: its own for a hand-made level or a mission, "Sahara 7" for a generated one. */
const levelName = (id) => {
  if (id.startsWith("ground-")) return _t("ground");
  if (id.startsWith("intel-")) return _t("intel." + id.slice(6));
  if (id.startsWith("arms-")) return _t("part." + id.slice(5));
  if (LEVELS[id]) return _t("level." + id);
  const p = parseId(id), m = p && missionAt(p.region, p.n);
  return m ? _t("mission." + m.name) : p ? _t("gen.name", { region: _t("region." + p.region), n: p.n }) : id;
};
/** The blueprints beating level `id` for the first time would hand out (none in a test flight). */
const blueprintsFor = (id) => (flight || save.done[id] ? [] : earnedBlueprints({ ...save.done, [id]: {} }).filter((b) => !save.bp.includes(b)));
const labelOf = (id) => { const c = CAMPAIGN.find((e) => e.id === id); if (c) return c.label; const p = parseId(id); return p ? String(p.n) : ""; };
const regionName = (id) => _t("world." + REGIONS[id].world) + " · " + _t("region." + id);
const r1 = (n) => (n < 10 ? Math.round(n * 10) / 10 : Math.round(n)).toLocaleString(I18n.lang);
/** "Threat 2.7 · your ship 2.1" */
const threatLine = (id) => _t("lobby.threat", { t: r1(threatOf(id)), p: r1(shipPower(save.ship)) });
/** Can `id` be flown as a test flight: a level (hand-made or generated), or a ready region's ground? */
const flyable = (id) => !!id && (id.startsWith("ground-") ? !!REGIONS[id.slice(7)] && REGIONS[id.slice(7)].ready : !!getLevel(id));
/** The level a test flight flies: without enemies, there's no script and no boss. Intel's Watch it fly
 *  ("intel-<type>") flies the demo level of that type over the region `t.region`. */
function testLevel(id, t) {
  if (id.startsWith("intel-")) return demoLevel(t.intel, REGIONS[t.region], regionStart(t.region));
  if (id.startsWith("arms-")) return rangeLevelFor(groundOf(t.region), t.arms.id, { fire: t.arms.fire, armour: armourFor(t.arms.armour, t.arms.lv) });
  const level = id.startsWith("ground-") ? groundLevel(id.slice(7)) : getLevel(id);
  return t.enemies ? level : { ...level, script: [], boss: null };
}

// ---- A level ------------------------------------------------------------------------------------------------
/** Fly a level: from the campaign, or as a test flight with the selector's options `test`. */
function start(id, test = null) {
  sound.unlock();
  if (flight && !test) speed = 1;
  levelId = id; flight = test ? { ...test } : null;
  const level = flight ? testLevel(id, flight) : getLevel(id);
  // The selector's full ship: every slot at level 10, or higher for a level whose threat asks for more.
  // Fly it (Intel's weapons): only that weapon, at its level.
  const A = flight && flight.arms;
  const ship = A ? rangeShip(A.id, A.lv, A.energy === "own" ? save.ship : null)
    : flight && flight.ship === "max" ? fullShipFor(save.ship, (level.threat || level.hp || 1) * 1.25) : save.ship;
  if (!flight) save.region = level.region;
  world = new World({ level, ship, difficulty: save.diff, assist: save.assist, god: !!(flight && flight.god), seed: (Math.random() * 4294967296) >>> 0 });
  world.blueprint = blueprintsFor(id)[0] || null; // what its boss drops, the first time
  if (A && A.energy !== "own") { world.stats.genRate = 1e9; world.ship.energyMax = world.ship.energy = 1e9; }
  if (flight) speed = flight.speed;
  else writeSave(); // the ship as it is at the start of this level
  $("speedChip").hidden = !flight;
  $("speedChip").textContent = "×" + speed;
  R.setLevel(level);
  controls.reset();
  controls.attach(world.ship);
  hudCache = {};
  setState("play");
  layout();
  const what = flight && (flight.intel || flight.arms) ? _t("intel") : flight ? _t("test.flight") : level.gen ? _t("threat", { n: r1(level.threat) }) : _t("level.n", { n: labelOf(id) });
  R.showBanner(levelName(id), regionName(level.region) + " · " + what, 2.8);
  acc = 0; last = performance.now() / 1000;
  kick();
}
function restart() { start(levelId, flight); }

/** Everything the world said in the last step. */
function drain() {
  const ev = world.events;
  if (!ev.length) { sound.gun(world.firedFront); sound.hits(world.hitCount); return; }
  R.onEvents(ev);
  sound.gun(world.firedFront); sound.hits(world.hitCount);
  for (const e of ev) {
    sound.play(e);
    switch (e.type) {
      case "say": if (!save.tips[e.key]) { save.tips[e.key] = 1; toast(_t(e.key), 3200); } break;
      case "pick":
        if (e.kind === "power") toast(world.frontLevel >= CONFIG.powerMax ? _t("toast.powerMax") : _t("toast.power", { n: world.frontLevel }));
        else if (e.kind === "shield" || e.kind === "hull") toast(_t("toast." + e.kind));
        if (e.kind !== "credit") haptic(20);
        break;
      case "hurt": haptic(e.shield ? 18 : 45); break;
      case "bossIn": R.showBanner(_t("warning"), _t("boss." + e.name), 2.6, "warn"); haptic(60); break;
      case "bossDown":
        haptic(120);
        if (world.blueprint && world.status === "won") toast(_t("toast.bp", { part: _t("part." + world.blueprint) }), 3200);
        break;
      case "secret": toast(_t("toast.secret", { n: e.n, of: e.of })); haptic(20); break;
      case "lost": haptic(150); break;
      case "boom": if (e.size > 25) haptic(25); break;
    }
  }
  ev.length = 0;
}

// ---- The frame loop: only while flying ------------------------------------------------------------------------
function frame(ts) {
  raf = 0;
  const now = ts / 1000, dt = Math.min(0.1, Math.max(0, now - last));
  last = now;
  if (state === "play" && world) {
    acc += dt * speed;
    const t0 = performance.now();
    let steps = 0;
    const maxSteps = 6 * speed;
    while (acc >= DT && steps < maxSteps) {
      const input = autopilot ? botInput(world, controls.input) : controls.poll();
      world.step(input);
      drain();
      acc -= DT; steps++;
      if (world.over) break;
    }
    if (steps >= maxSteps) acc = 0;
    perf.sim += performance.now() - t0;
    if (controls.padPause) setState("pause");
    if (world.over) { finish(); return; }
  }
  R.draw(world, dt, { bossName: world && world.boss ? _t("boss." + world.boss.name) : "" });
  updateHud();
  if (save.perf) countPerf(dt);
  if (state === "play") raf = requestAnimationFrame(frame);
}
function kick() { if (!raf) { last = performance.now() / 1000; raf = requestAnimationFrame(frame); } }
/** Draw once without stepping (paused, behind the menus). */
function redraw() { if (!raf) requestAnimationFrame(() => { if (!raf) { R.draw(world, 0, {}); updateHud(); } }); }
function countPerf(dt) {
  perf.frames++; perf.t += dt;
  if (perf.t < 0.5) return;
  perf.fps = perf.frames / perf.t; perf.ms = perf.sim / perf.frames;
  perf.frames = 0; perf.t = 0; perf.sim = 0;
  if (!world) return;
  $("perf").textContent = `${perf.fps.toFixed(0)} fps · sim ${perf.ms.toFixed(2)} ms\nbullets ${world.bullets.n} · shots ${world.shots.n}\nenemies ${world.enemies.n} · fx ${world.fx.n}`;
}

// ---- HUD ----------------------------------------------------------------------------------------------------
let hudCache = {};
function setBar(id, f) {
  const v = Math.round(Math.max(0, Math.min(1, f)) * 200) / 2;
  if (hudCache[id] === v) return;
  hudCache[id] = v;
  $(id).style.width = v + "%";
}
function updateHud() {
  if (!world) return;
  const s = world.ship;
  setBar("barHull", s.hull / s.hullMax);
  setBar("barShield", s.shield / s.shieldMax);
  setBar("barEnergy", s.energy / s.energyMax);
  if (hudCache.cr !== world.credits) { hudCache.cr = world.credits; $("hudCredits").textContent = fmt(world.credits); }
  const lv = world.frontLevel;
  if (hudCache.lv !== lv) { hudCache.lv = lv; $("hudLv").textContent = "Lv " + lv; $("hudLv").classList.toggle("up", world.power > 0); }
  const ch = Math.floor(s.charge * 50) / 50;
  if (hudCache.ch !== ch) {
    hudCache.ch = ch;
    $("specialRing").style.setProperty("--c", ch);
    const ready = ch >= 1;
    if (ready && !$("special").classList.contains("ready") && state === "play") sound.play({ type: "tap" });
    $("special").classList.toggle("ready", ready);
  }
  $("hud").classList.toggle("low", s.hull / s.hullMax < 0.3);
}
function toast(text, ms = 1800) {
  const el = $("toast");
  el.textContent = text;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}
$("special").addEventListener("pointerdown", (e) => {
  e.stopPropagation(); sound.unlock();
  if (state === "hold") setState("play");
  if (state === "play") controls.input.special = true;
});

// ---- Screens ------------------------------------------------------------------------------------------------
function setState(s) {
  const was = state;
  state = s;
  document.body.className = "state-" + s;
  $("menu").hidden = s !== "menu";
  $("hangar").hidden = s !== "hangar";
  $("result").hidden = s !== "over";
  $("select").hidden = s !== "select";
  $("intel").hidden = s !== "intel";
  if (s !== "intel" && spec) spec.free();
  if (s !== "intel" && range) range.free();
  $("hold").hidden = s !== "hold";
  $("perf").hidden = !save.perf || !(s === "play" || s === "hold" || s === "pause");
  controls.enabled = s === "play" || s === "hold";
  if (s === "pause") { if (!nav.isOpen()) nav.open(); } else if (nav.isOpen()) nav.close();
  placeNav();
  if (s === "play") { if (was !== "play") { acc = 0; } kick(); }
  else if (was === "play") redraw();
}
function layout() {
  const hud = $("hud").getBoundingClientRect();
  R.top = state === "menu" || state === "hangar" || state === "select" || state === "intel" ? 0 : Math.round(hud.bottom + 4);
  R.bottom = 0;
  R.resize();
  hudCache = {};
}

function bank() {
  // Every credit picked up is kept, won or lost (and when you leave a level early). Test flights keep nothing.
  if (!world || flight) return;
  // The enemy types met (Intel's rules), kept with the credits.
  const met = [...world.met].filter((t) => !save.seen.includes(t));
  if (met.length) { save.seen.push(...met); writeSave(); }
  const add = world.credits - (world.banked || 0); // only what's new since the last time
  if (add <= 0) return;
  world.banked = world.credits;
  save.credits += add;
  writeSave();
}
function finish() {
  if (flight && (flight.intel || flight.arms)) { backToIntel(); return; } // Watch it fly, Fly it: straight back to the page
  bank();
  const won = world.status === "won", short = world.short, id = levelId;
  const main = $("resultMain"), alt = $("resultAlt"), menu = $("resultMenu");
  const pct = Math.round(world.destroyed * 100), stars = won ? world.stars : 0;
  $("resultEyebrow").textContent = (flight ? _t("test.flight") : _t("level.n", { n: labelOf(id) })) + " · " + levelName(id);
  $("resultTitle").textContent = won ? _t("res.won") : short ? _t("res.short") : _t("res.lost");
  $("resultStars").innerHTML = won ? [0, 1, 2].map((i) => STAR.replace("{c}", i < stars ? "on" : "")).join("") : "";
  $("resultText").textContent = _t("res.destroyed", { n: pct }) + (world.secretTotal ? " · " + _t("res.secrets", { n: world.secretsFound, of: world.secretTotal }) : "");
  $("resultCredits").innerHTML = `<small>${_t("res.credits")}</small><span>${CR}+${fmt(world.credits)}</span>`;
  let note = won ? "" : short ? _t("res.shortNote") + " " + _t("res.keep") : _t("res.keep") + " " + _t("res.retryNote");
  if (flight) {
    note = _t("test.nothing");
    main.textContent = _t("test.again"); main.onclick = restart;
    alt.textContent = _t("select"); alt.onclick = showSelect;
  } else if (won) {
    const prev = save.done[id], region = opens(id), wasOpen = region && regionOpen(save.done, region);
    if (!prev || pct > prev.pct) { if (prev) note = _t("res.newStars"); save.done[id] = { stars: Math.max(stars, prev ? prev.stars : 0), pct: Math.max(pct, prev ? prev.pct : 0), diff: save.diff }; }
    if (id === "furnace") note = _t("res.regionDone");
    else if (region && !wasOpen) note = _t("res.regionOpen", { region: _t("region." + region) });
    // Blueprints the boss handed out (the first time a boss level here is beaten).
    const got = earnedBlueprints(save.done).filter((b) => !save.bp.includes(b));
    if (got.length) { save.bp.push(...got); note = [note, ...got.map((b) => _t("res.bp", { part: _t("part." + b) }))].filter(Boolean).join(" "); }
    writeSave();
    main.textContent = _t("hangar"); main.onclick = showHangar;
    const next = after(save.done, id);
    if (next && playable(save.done, next)) { alt.textContent = _t("res.next"); alt.onclick = () => start(next); }
    else { alt.textContent = _t("retry"); alt.onclick = restart; }
  } else {
    main.textContent = _t("retry"); main.onclick = restart;
    alt.textContent = _t("hangar"); alt.onclick = showHangar;
  }
  menu.textContent = _t("map"); menu.onclick = toMenu;
  $("resultNote").textContent = note;
  setState("over");
  main.focus({ preventScroll: true });
}

function showHangar() {
  bank();
  setState("hangar");
  const next = nextIn(save.done, save.region);
  hangar.show(save, {
    launch: playable(save.done, next) ? { label: _t("launch"), sub: levelName(next) + " · " + _t("threat", { n: r1(threatOf(next)) }), onClick: () => start(next) } : null,
    map: toMenu,
  });
  const h = $("hangarCard").querySelector("h2");
  if (h) h.id = "hangarTitle";
}
/** Leave the level (if any): bank its credits, forget a test flight. */
function leave() {
  bank();
  world = null;
  if (flight) { flight = null; speed = 1; }
}
function toMenu() {
  leave();
  refreshMenu();
  setState("menu");
  layout();
  redraw();
}

// ---- The lobby ----------------------------------------------------------------------------------------------
// The difficulty; the regions you can fly (and the next one, locked); where you are in the chosen region with
// its threat against your ship's power; and the region's endless map of levels. In the Sahara the map's first
// six tiles are the hand-made levels (1, 2, 3, 4A, 4B, 5), then 6, 7, … are generated.
/** The level on map tile i of a region, and the other way round. */
const tileId = (region, i) => (region === "sahara" ? (i <= CAMPAIGN.length ? CAMPAIGN[i - 1].id : idAt("sahara", i - 1)) : idAt(region, i));
const tileOf = (region, id) => { const c = CAMPAIGN.findIndex((e) => e.id === id); if (c >= 0) return c + 1; const p = parseId(id); return region === "sahara" ? p.n + 1 : p.n; };
function refreshMenu() {
  const done = save.done, region = save.region;
  $("wallet").replaceChildren(GameLobby.wallet({ value: fmt(save.credits), icon: CR, label: _t("hangar"), onClick: showHangar }));
  const items = [
    GameLobby.tabs({
      label: _t("difficulty"), value: save.diff,
      options: DIFFS.map((d) => ({ value: d, label: _t("diff." + d), note: _t(`diff.${d}.note`) })),
      onChoose: (d) => { save.diff = d; writeSave(); refreshMenu(); },
    }),
  ];
  // The regions: every open one, and the one after the last open one (locked, with what opens it).
  const shown = ORDER.filter((r, i) => regionOpen(done, r) || (i > 0 && regionOpen(done, ORDER[i - 1])));
  items.push(GameLobby.tabs({
    label: _t("select.region"), value: region,
    options: shown.map((r) => ({
      value: r, label: _t("region." + r),
      note: !regionOpen(done, r) ? _t("lobby.locked") : !REGIONS[r].ready ? _t("select.soon") : _t("lobby.deep", { n: deepest(done, r) }),
    })),
    onChoose: (r) => { if (regionOpen(done, r)) { save.region = r; writeSave(); refreshMenu(); } else { lockedCard(r); } },
  }));
  const doneN = Object.keys(done).length, stars = Object.values(done).reduce((a, d) => a + (d.stars || 0), 0);
  const stats = [[deepest(done, region), _t("st.deep")], [doneN, _t("st.done")], [stars, _t("st.stars")]];
  const next = nextIn(done, region), open = openLevels(done);
  const routeOpen = region === "sahara" && open.has("redmesa") && !done.redmesa && !done.oldriver;
  if (!REGIONS[region].ready) {
    items.push(GameLobby.play({ eyebrow: regionName(region), title: _t("select.soon"), text: _t("select.notBuilt") }));
  } else if (routeOpen) {
    items.push(GameLobby.play({
      eyebrow: regionName("sahara"), title: _t("route"), text: _t("level.redmesa.what") + " " + _t("level.oldriver.what") + " " + threatLine("redmesa"),
      action: { label: "4A · " + levelName("redmesa"), sub: _t("route.hard"), onClick: () => start("redmesa") },
      more: [{ label: "4B · " + levelName("oldriver"), sub: _t("route.easy"), onClick: () => start("oldriver") }, { label: _t("hangar"), onClick: showHangar }, { label: _t("intel"), onClick: () => showIntel() }],
      stats,
    }));
  } else {
    const L = getLevel(next), t = threatOf(next), p = shipPower(save.ship);
    const hint = t > p * 1.5 ? _t("lobby.tough") : t < p * 0.6 ? _t("lobby.easy") : "";
    const what = LEVELS[next] ? _t("level." + next + ".what") : L && L.mission ? _t("mission." + L.mission + ".what") : L && L.boss ? _t("lobby.boss") : _t("lobby.gen");
    items.push(GameLobby.play({
      eyebrow: regionName(region), title: LEVELS[next] ? _t("level.n", { n: labelOf(next) }) + " · " + levelName(next) : levelName(next),
      text: [what, threatLine(next) + ".", hint].filter(Boolean).join(" "),
      action: { label: _t("play"), onClick: () => start(next) },
      more: [{ label: _t("hangar"), onClick: showHangar }, { label: _t("intel"), onClick: () => showIntel() }],
      stats,
    }));
  }
  if (REGIONS[region].ready) {
    const nextTile = tileOf(region, next);
    let last = 1;
    for (let i = 1; i <= nextTile + 1; i++) if (playable(done, tileId(region, i))) last = i;
    items.push(GameLobby.levels({
      title: regionName(region), last, next: nextTile,
      stars: (i) => (done[tileId(region, i)] ? done[tileId(region, i)].stars : 0),
      locked: (i) => !playable(done, tileId(region, i)),
      label: (i) => labelOf(tileId(region, i)),
      aria: (i) => { const id = tileId(region, i), p = parseId(id); return `${_t("level.n", { n: labelOf(id) })} · ${levelName(id)}` + (p && !p.hand && isBossLevel(p.n) ? " · " + _t("boss") : "") + (done[id] ? ` · ${done[id].stars} ★` : playable(done, id) ? "" : " · 🔒"); },
      onPick: (i) => start(tileId(region, i)),
    }));
  }
  $("lobby").replaceChildren(...items);
}
/** A locked region was chosen: say what opens it. */
function lockedCard(r) {
  const p = prevRegion(r);
  toast(_t("lobby.lockedWhat", { region: _t("region." + r), level: levelName(idAt(p, gateOf(p))) }), 3200);
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Ironwing"),
  onOpen: () => { if (state === "play" || state === "hold") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => {
    const inGame = state === "pause";
    const list = (keys) => "<ul class=\"how\">" + keys.map((k) => "<li>" + _t(k) + "</li>").join("") + "</ul>";
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && { icon: "restart", label: _t("restart"), onSelect() { bank(); restart(); } },
      inGame && save.perf && { icon: "dots", label: _t("stress"), onSelect() { stress(500); } },
      inGame && flight && !flight.intel && !flight.arms && { icon: "levels", label: _t("select"), onSelect() { showSelect(); } },
      inGame && flight && (flight.intel || flight.arms) && { icon: "view", label: _t("intel.back"), onSelect() { backToIntel(); } },
      state === "menu" && { icon: "levels", label: _t("select"), onSelect() { showSelect(); } },
      (state === "menu" || state === "hangar") && { icon: "view", label: _t("intel"), onSelect() { showIntel(); } },
      (state === "menu" || state === "hangar") && { icon: "shop", label: _t("arms.drawer"), onSelect() { showArms(null); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "timer", label: _t("liftPause"), checked: save.liftPause, onToggle(on) { save.liftPause = on; writeSave(); } },
      { icon: "route", label: _t("sens"), value: SENS.indexOf(save.sens) >= 0 ? save.sens : 1, options: [["slow", 0.75], ["normal", 1], ["fast", 1.35]].map(([k, v]) => ({ value: v, label: _t("sens." + k) })), onChoose(v) { save.sens = controls.sens = v; writeSave(); } },
      !inGame && { icon: "view", label: _t("assist"), checked: save.assist, onToggle(on) { save.assist = on; writeSave(); } },
      { icon: "glow", label: _t("reduceMotion"), checked: save.reduceMotion, onToggle(on) { save.reduceMotion = on; R.reduceMotion = on || matchMedia("(prefers-reduced-motion: reduce)").matches; writeSave(); } },
      { icon: "view", label: _t("art"), checked: save.art !== false, onToggle(on) { save.art = on; writeSave(); useArt(on); R.resize(); redraw(); if (state === "intel") drawIntel(); } },
      { icon: "gear", label: _t("perf"), checked: save.perf, onToggle(on) { save.perf = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: list(["how.1", "how.2", "how.3", "how.4", "how.5"]) },
      { icon: "shop", label: _t("ship"), html: "<p>" + _t("ship.how") + "</p>" },
      { icon: "info", label: _t("keys"), html: "<p>" + _t("keys.how") + "</p>" },
      state === "menu" && GameNav.language(),
      state === "menu" && { icon: "restart", label: _t("reset"), onSelect() { if (confirm(_t("reset.confirm"))) { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} save = loadSave(); refreshMenu(); } } },
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else if (state === "hangar" || state === "over" || state === "select") { navBar.append(nav.back, nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
  else if (state === "intel") { navBar.append(nav.back, nav.menu); nav.setBack(intelBack, intelUI.arm ? _t("arms.all") : intelUI.page ? _t("intel.all") : intelUI.from === "hangar" ? _t("hangar") : _t("backToMenu")); }
  else if (flight && (flight.intel || flight.arms)) { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(backToIntel, _t("intel.back")); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}

// ---- The level selector ------------------------------------------------------------------------------------
// Any world, region and level, or a region's "just the ground", as a test flight with its own ship, damage,
// enemies and scroll speed. A region whose ground isn't built yet shows, but can't be flown.
function h(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function showSelect() {
  leave();
  drawSelect();
  setState("select");
  layout();
  redraw();
  $("select").scrollTop = 0;
}
function drawSelect() {
  const T = save.test, set = (k, v) => { T[k] = v; writeSave(); drawSelect(); };
  const W0 = WORLDS.find((w) => w.id === T.world) || WORLDS[0];
  const head = h("div", "sel-head");
  const title = h("h2", "", _t("select")); title.id = "selectTitle";
  head.append(title, h("p", "note", _t("select.note")));
  const out = [head];
  const row = (label, el) => { const box = h("div", "sel-row"); box.append(h("span", "sel-label", label), el); out.push(box); };
  row(_t("select.world"), GameLobby.tabs({
    label: _t("select.world"), value: W0.id,
    options: WORLDS.map((w) => ({ value: w.id, label: _t("world." + w.id), note: w.regions.length ? null : _t("select.later") })),
    onChoose: (v) => { const w = WORLDS.find((x) => x.id === v); T.world = v; if (w.regions.length && REGIONS[T.region].world !== v) T.region = w.regions[0].id; writeSave(); drawSelect(); },
  }));
  const region = W0.regions.find((r) => r.id === T.region);
  if (!W0.regions.length) out.push(h("p", "note sel-empty", _t("select.laterWhat")));
  else {
    row(_t("select.region"), GameLobby.tabs({
      label: _t("select.region"), value: region ? region.id : null,
      options: W0.regions.map((r) => ({ value: r.id, label: _t("region." + r.id), note: !r.ready ? _t("select.soon") : r.levels.length ? _t("select.levels", { n: r.levels.length }) : _t("select.groundOnly") })),
      onChoose: (v) => set("region", v),
    }));
  }
  if (region && !region.ready) out.push(h("p", "note sel-empty", _t("select.notBuilt")));
  else if (region) {
    const opts = () => ({ ship: T.ship, god: T.god, enemies: T.enemies, speed: T.speed });
    const ground = h("button", "sel-ground");
    ground.type = "button";
    ground.append(h("b", "", _t("ground")), h("small", "", _t("ground.what")));
    ground.onclick = () => start("ground-" + region.id, opts());
    out.push(ground);
    const L = region.levels;
    if (L.length) out.push(GameLobby.levels({
      title: _t("region." + region.id), count: L.length, last: L.length, next: L.length + 1,
      stars: (n) => (save.done[L[n - 1].id] ? save.done[L[n - 1].id].stars : 0),
      label: (n) => L[n - 1].label,
      aria: (n) => `${_t("level.n", { n: L[n - 1].label })} · ${levelName(L[n - 1].id)}`,
      onPick: (n) => start(L[n - 1].id, opts()),
    }));
    // Any generated level of the region, by number.
    const lo = firstGen(region.id), n = Math.max(lo, T.n || lo), gen = h("div", "sel-gen");
    const step = (d) => { T.n = Math.max(lo, n + d); writeSave(); drawSelect(); };
    const btn = (txt, cls, fn, label) => { const b = h("button", cls, txt); b.type = "button"; b.onclick = fn; if (label) b.setAttribute("aria-label", label); return b; };
    gen.append(btn("−10", "sel-step", () => step(-10)), btn("−", "sel-step", () => step(-1), _t("select.less")),
      h("b", "sel-n", levelName(idAt(region.id, n))),
      btn("+", "sel-step", () => step(1), _t("select.more")), btn("+10", "sel-step", () => step(10)),
      btn(_t("play"), "sel-fly", () => start(idAt(region.id, n), opts())));
    row(_t("select.level") + " · " + _t("threat", { n: r1(threatOf(idAt(region.id, n))) }), gen);
    const tabs = (key, label, options) => row(label, GameLobby.tabs({ label, value: T[key], options, onChoose: (v) => set(key, v) }));
    tabs("ship", _t("opt.ship"), [{ value: "own", label: _t("opt.ship.own") }, { value: "max", label: _t("opt.ship.max") }]);
    tabs("god", _t("opt.hits"), [{ value: false, label: _t("opt.hits.on") }, { value: true, label: _t("opt.hits.off") }]);
    tabs("enemies", _t("opt.enemies"), [{ value: true, label: _t("opt.on") }, { value: false, label: _t("opt.off") }]);
    tabs("speed", _t("opt.speed"), SPEEDS.map((v) => ({ value: v, label: "×" + v })));
  }
  $("selectCard").replaceChildren(...out);
}
// In a test flight, the chip under the credits steps the scroll speed: ×1 → ×2 → ×4 → ×1.
$("speedChip").addEventListener("pointerdown", (e) => {
  e.stopPropagation();
  if (!flight) return;
  speed = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length];
  flight.speed = save.test.speed = speed;
  writeSave();
  $("speedChip").textContent = "×" + speed;
});

// ---- Intel: the unit manual ----------------------------------------------------------------------------------
// A chapter per region (src/intel.js), each unit in it as a small picture; a unit's page with its picture moving
// (render/specimen.js: close up, or at the size it has in the game on a region's ground), what it does, armour,
// pay, how it fights, where it's found, and Watch it fly. Back goes from a page to the list, from the list to
// where Intel was opened (the menu or the hangar). Pages of units not met yet are dark shapes once the rules
// are on (intel.js INTEL_RULES).
const intelUI = {
  region: "sahara", chapter: "sahara", page: null, view: "close", ground: "sahara", from: "menu",
  // The weapons chapter (region "weapons"): the weapon whose page is open, the level shown per weapon, and the
  // range's options.
  arm: null, lvs: {}, armour: "fixed", fire: false, energy: "free",
};
let spec = null;
const specCv = document.createElement("canvas");
specCv.className = "intel-cv";
specCv.setAttribute("role", "img");
const groundCache = {};
/** A region's "just the ground" level (made once), for the real-size view. */
const groundOf = (r) => groundCache[r] || (groundCache[r] = groundLevel(r));
/** The game's css px per field unit while flying (the HUD takes about 56 px at the top). */
const playScale = () => Math.min(innerWidth / W, Math.max(100, innerHeight - 56) / H);

function showIntel(id = null) {
  if (state === "menu" || state === "hangar") intelUI.from = state;
  leave();
  if (id) openPage(id, false);
  else intelUI.arm = null;
  setState("intel");
  layout();
  redraw();
  drawIntel();
  $("intel").scrollTop = 0;
}
function openPage(id, draw = true) {
  const u = byId(id);
  intelUI.page = id; intelUI.arm = null; intelUI.region = intelUI.chapter = u.region; intelUI.ground = u.region;
  if (draw) { drawIntel(); $("intel").scrollTop = 0; }
}
/** Back: from a page to the list, from the list out of Intel. */
function intelBack() {
  if (intelUI.arm) { intelUI.arm = null; drawIntel(); return; }
  if (intelUI.page) { intelUI.page = null; drawIntel(); return; }
  if (intelUI.from === "hangar") showHangar(); else toMenu();
}
/** The page before or after this one in its chapter (round the end). */
function flipIntel(d) {
  const pages = pagesOf(intelUI.region), i = pages.findIndex((u) => u.id === intelUI.page);
  openPage(pages[(i + d + pages.length) % pages.length].id);
}
function drawIntel() {
  if (!spec) spec = new Specimen(specCv);
  const a = intelUI.arm && weaponById(intelUI.arm), u = !a && intelUI.page && byId(intelUI.page);
  $("intelCard").replaceChildren(...(a ? armsPage(a) : u ? intelPage(u) : intelUI.region === "weapons" ? armsList() : intelList()));
  placeNav();
  if (!a && range) range.stop();
  if (a) { spec.stop(); fillArms(); }
  else if (u) {
    const st = pageState(save, u);
    spec.show(u.id, { view: intelUI.view, ground: groundOf(intelUI.ground), scale: playScale(), dark: st !== "open" });
    specCv.setAttribute("aria-label", st === "open" ? _t("intel." + u.id) : _t("intel.unseen"));
  } else {
    spec.stop();
    for (const cv of $("intelCard").querySelectorAll("canvas[data-unit]")) spec.thumb(cv.dataset.unit, cv, pageState(save, byId(cv.dataset.unit)) !== "open");
  }
}
/** Intel's head: the title, a note, the two parts of the book (the enemy's units, your weapons) and, for the
 *  units, the chapters (one per region). */
function intelHead(note) {
  const head = h("div", "sel-head"), title = h("h2", "", _t("intel"));
  title.id = "intelTitle";
  head.append(title, h("p", "note", note));
  const arms = intelUI.region === "weapons", out = [head];
  out.push(GameLobby.tabs({
    label: _t("intel.part"), value: arms ? "weapons" : "units",
    options: [
      { value: "units", label: _t("intel.part.units"), note: _t("intel.units", { n: CHAPTERS.reduce((n, r) => n + pagesOf(r).length, 0) }) },
      { value: "weapons", label: _t("arms"), note: _t("arms.n", { n: WEAPONS.length }) },
    ],
    onChoose: (v) => { intelUI.region = v === "weapons" ? "weapons" : intelUI.chapter; drawIntel(); },
  }));
  if (!arms) out.push(GameLobby.tabs({
    label: _t("intel.chapter"), value: intelUI.region,
    options: CHAPTERS.map((r) => ({ value: r, label: _t("region." + r), note: chapterOpen(save.done, r) ? _t("intel.units", { n: pagesOf(r).length }) : _t("lobby.locked") })),
    onChoose: (r) => { intelUI.region = intelUI.chapter = r; drawIntel(); },
  }));
  return out;
}
function intelList() {
  const region = intelUI.region, out = intelHead(_t("intel.note"));
  if (!chapterOpen(save.done, region)) { out.push(h("p", "note sel-empty", _t("intel.locked", { region: _t("region." + region) }))); return out; }
  for (const g of GROUPS) {
    const units = pagesOf(region).filter((u) => u.group === g);
    if (!units.length) continue;
    out.push(h("h3", "intel-group", _t("intel.group." + g)));
    const grid = h("div", "intel-grid");
    for (const u of units) {
      const open = pageState(save, u) === "open", b = h("button", "intel-unit" + (open ? "" : " unseen"));
      b.type = "button";
      const cv = h("canvas");
      cv.dataset.unit = u.id; cv.setAttribute("aria-hidden", "true");
      b.append(cv, h("b", "", open ? _t("intel." + u.id) : "???"));
      if (!open) b.append(h("small", "", _t("intel.unseen")));
      b.onclick = () => openPage(u.id);
      grid.append(b);
    }
    out.push(grid);
  }
  return out;
}
/** 1–5 bars. */
function barsEl(n, cls) {
  const el = h("span", "intel-bars " + cls);
  for (let i = 0; i < 5; i++) el.append(h("i", i < n ? "on" : ""));
  el.setAttribute("aria-label", n + " / 5");
  return el;
}
function intelPage(u) {
  const pages = pagesOf(u.region), i = pages.indexOf(u), open = pageState(save, u) === "open";
  const head = h("div", "sel-head");
  head.append(h("span", "eyebrow", `${_t("region." + u.region)} · ${_t("intel.group." + u.group)} · ${_t("intel.page", { n: i + 1, of: pages.length })}`));
  const title = h("h2", "", open ? _t("intel." + u.id) : "???");
  title.id = "intelTitle";
  head.append(title);
  const out = [head];
  // The picture, and how to look at it.
  const views = h("div", "intel-views");
  views.append(specCv, GameLobby.tabs({
    label: _t("intel.view"), value: intelUI.view,
    options: [{ value: "close", label: _t("intel.close") }, { value: "real", label: _t("intel.real") }],
    onChoose: (v) => { intelUI.view = v; drawIntel(); },
  }));
  if (intelUI.view === "real") {
    views.append(GameLobby.tabs({
      label: _t("intel.ground"), value: intelUI.ground,
      options: ORDER.filter((r) => REGIONS[r].ready).map((r) => ({ value: r, label: _t("region." + r) })),
      onChoose: (r) => { intelUI.ground = r; drawIntel(); },
    }));
  }
  views.append(h("p", "note", _t(intelUI.view === "real" ? "intel.realNote" : "intel.closeNote")));
  out.push(views);
  if (!open) out.push(h("p", "intel-what", _t("intel.unseenWhat", { region: _t("region." + u.region) })));
  else {
    out.push(h("p", "intel-what", _t("intel." + u.id + ".what")));
    const S = statsOf(u.id), F = foundIn(u.id), dl = h("dl", "intel-stats");
    const row = (label, dd) => { const d = h("dd"); d.append(dd); dl.append(h("dt", "", label), d); };
    row(_t("intel.armour"), barsEl(S.armour, "armour"));
    row(_t("intel.pay"), barsEl(S.pay, "pay"));
    row(_t("intel.fights"), S.fire.map((k) => _t("intel.fire." + k)).join(", "));
    const where = [[...F.levels.map(levelName), ...F.missions.map((m) => _t("mission." + m))].join(", "),
      F.regions.length ? _t("intel.found.gen", { regions: F.regions.map((r) => _t("region." + r)).join(", ") }) : ""].filter(Boolean).join(" · ");
    row(_t("intel.found"), where || _t("intel.found.none"));
    out.push(dl);
    const region = demoRegion(u.id, intelUI.ground);
    if (region) {
      const go = h("button", "primary intel-watch");
      go.type = "button";
      go.append(h("span", "", _t("intel.watch")), h("small", "", _t("intel.watch.sub", { region: _t("region." + region) })));
      go.onclick = () => watchIntel(u.id, region);
      out.push(go);
    }
  }
  // Previous, all units, next.
  const nav = h("div", "intel-nav"), name = (v) => (pageState(save, v) === "open" ? _t("intel." + v.id) : "???");
  const prev = pages[(i - 1 + pages.length) % pages.length], next = pages[(i + 1) % pages.length];
  const btn = (txt, cls, fn, label) => { const b = h("button", cls, txt); b.type = "button"; b.onclick = fn; b.setAttribute("aria-label", label); return b; };
  nav.append(btn("‹ " + name(prev), "prev", () => flipIntel(-1), _t("intel.prev")), btn(_t("intel.all"), "all", () => { intelUI.page = null; drawIntel(); }, _t("intel.all")),
    btn(name(next) + " ›", "next", () => flipIntel(1), _t("intel.next")));
  out.push(nav);
  return out;
}
/** Watch it fly: a test flight over `region` with only unit `id` (levels/generate.js demoLevel); the full ship,
 *  can't be hit, nothing saved. Its end, or back, returns to the page. */
function watchIntel(id, region) {
  if (spec) spec.stop();
  start("intel-" + id, { ship: "max", god: true, enemies: true, speed: 1, intel: id, region });
}

// ---- Intel: weapons ------------------------------------------------------------------------------------------
// The last chapter (src/armoury.js): every gun, pod and special as a card with its strength at level 1 and 10. A
// weapon's page: the firing range (render/range.js: the real engine with only that weapon, at the level picked,
// drag to fly), the level (a stepper and a slider, 1–MAX_LV, and "your ship" if it's on it), the range's options,
// the numbers at level 1, now and next, what it costs, a chart of its strength per level (tap or drag to pick a
// level), the upgrade path as a table, and Fly it: a test flight with only that weapon (can't be hit, nothing
// saved). The level and the options are kept while the game runs, not saved.
let range = null;
const rangeCv = document.createElement("canvas");
rangeCv.className = "arms-cv";
rangeCv.setAttribute("role", "img");
/** Live parts of the open weapon page, filled by fillArms. */
const armsEl = { live: null, measured: null, slider: null, lv: null, chart: null, table: null, yours: null };
/** A number for the page: whole from 100 up, else up to `d` decimals. */
const num = (v, d = 1) => (Math.abs(v) >= 100 ? fmt(v) : (Math.round(v * 10 ** d) / 10 ** d).toLocaleString(I18n.lang));
/** The level a weapon has on your ship (the higher pod), or 0. */
const ownLv = (id) => ["front", "second", "podL", "podR", "special"].reduce((m, k) => (save.ship[k] && save.ship[k].id === id ? Math.max(m, save.ship[k].lv) : m), 0);
/** The level the page shows: the one picked, else the one on your ship, else 1. */
const armLv = (id) => intelUI.lvs[id] || ownLv(id) || 1;

/** The weapons chapter: weapon `id`'s page, or the list (null). */
function showArms(id) {
  if (state === "menu" || state === "hangar") intelUI.from = state;
  leave();
  intelUI.arm = id || null; intelUI.page = null; intelUI.region = "weapons";
  setState("intel");
  layout();
  redraw();
  drawIntel();
  $("intel").scrollTop = 0;
}
function openArm(id) {
  intelUI.arm = id; intelUI.page = null; intelUI.region = "weapons";
  drawIntel();
  $("intel").scrollTop = 0;
}
/** From a Watch it fly or a Fly it, back to its page. */
function backToIntel() {
  const f = flight;
  if (f && f.arms) showArms(f.arms.id); else showIntel(f && f.intel);
}
function flipArms(d) {
  const i = WEAPONS.findIndex((w) => w.id === intelUI.arm);
  openArm(WEAPONS[(i + d + WEAPONS.length) % WEAPONS.length].id);
}

function armsList() {
  const out = intelHead(_t("arms.note"));
  for (const g of ARM_GROUPS) {
    out.push(h("h3", "intel-group", _t("arms.group." + g)));
    const grid = h("div", "arms-grid");
    for (const w of WEAPONS.filter((x) => x.group === g)) {
      const b = h("button", "arms-item"), own = ownLv(w.id), unit = _t("arms.unit." + strengthUnit(w.id));
      b.type = "button";
      b.append(h("b", "", _t("part." + w.id)), h("small", "", _t("arms.span", { a: num(strength(w.id, 1)), b: num(strength(w.id, 10)), unit })));
      if (own) b.append(h("em", "", _t("arms.mine", { n: own })));
      else if (PARTS[w.id].bp) b.append(h("em", "bp", _t("arms.bp", { region: _t("region." + PARTS[w.id].bp) })));
      b.onclick = () => openArm(w.id);
      grid.append(b);
    }
    out.push(grid);
  }
  return out;
}

function armsPage(a) {
  const P = PARTS[a.id], group = WEAPONS.filter((w) => w.group === a.group), unit = _t("arms.unit." + strengthUnit(a.id));
  const head = h("div", "sel-head");
  head.append(h("span", "eyebrow", `${_t("arms")} · ${_t("arms.group." + a.group)} · ${_t("intel.page", { n: group.indexOf(a) + 1, of: group.length })}`));
  const title = h("h2", "", _t("part." + a.id));
  title.id = "intelTitle";
  head.append(title);
  const out = [head, h("p", "intel-what", _t("part." + a.id + ".what"))];

  // The firing range, and what it measures.
  const box = h("div", "intel-views");
  rangeCv.setAttribute("aria-label", _t("arms.range") + " · " + _t("part." + a.id));
  armsEl.measured = h("p", "arms-measured", _t("arms.measuring"));
  box.append(rangeCv, armsEl.measured, h("p", "note", P.slot === "special" ? _t("arms.rangeSpecial", { n: SPECIAL_EVERY }) : P.guard ? _t("arms.rangeGuard") : _t("arms.rangeNote")));
  out.push(box);

  // The level: −10 − Lv + +10, a slider, and the level on your ship.
  const row = (label, el) => { const r = h("div", "sel-row"); r.append(h("span", "sel-label", label), el); out.push(r); };
  const btn = (txt, cls, fn, label) => { const b = h("button", cls, txt); b.type = "button"; b.onclick = fn; if (label) b.setAttribute("aria-label", label); return b; };
  const step = (d) => setArmLv(armLv(a.id) + d);
  const lvRow = h("div", "sel-gen");
  armsEl.lv = h("b", "sel-n", "");
  lvRow.append(btn("−10", "sel-step", () => step(-10)), btn("−", "sel-step", () => step(-1), _t("arms.less")), armsEl.lv,
    btn("+", "sel-step", () => step(1), _t("arms.more")), btn("+10", "sel-step", () => step(10)));
  const slider = document.createElement("input");
  slider.type = "range"; slider.min = "1"; slider.max = String(MAX_LV); slider.step = "1"; slider.className = "arms-slider";
  slider.setAttribute("aria-label", _t("arms.lv"));
  slider.oninput = () => setArmLv(+slider.value);
  armsEl.slider = slider;
  const lvBox = h("div", "arms-lv");
  lvBox.append(lvRow, slider);
  const own = ownLv(a.id);
  armsEl.yours = own ? btn(_t("arms.yours", { n: own }), "arms-yours", () => setArmLv(own)) : null;
  if (armsEl.yours) lvBox.append(armsEl.yours);
  row(_t("arms.lv"), lvBox);

  // The range's options: they start a new flight (the armour only changes the targets still to come).
  const tabs = (key, label, options) => row(label, GameLobby.tabs({ label, value: intelUI[key], options, onChoose: (v) => { intelUI[key] = v; drawIntel(); } }));
  tabs("armour", _t("arms.armour"), ARMOURS.map((v) => ({ value: v, label: _t("arms.armour." + v) })));
  if (!P.guard) tabs("fire", _t("arms.fire"), [{ value: false, label: _t("opt.off") }, { value: true, label: _t("opt.on") }]);
  if (P.slot !== "special" && !P.guard) tabs("energy", _t("arms.energy"), [{ value: "free", label: _t("arms.energy.free") }, { value: "own", label: _t("arms.energy.own") }]);
  tabs("ground", _t("intel.ground"), ORDER.filter((r) => REGIONS[r].ready).map((r) => ({ value: r, label: _t("region." + r) })));

  // The numbers at this level (filled by fillArms).
  armsEl.live = h("div", "arms-live");
  out.push(armsEl.live);

  // Its strength per level: one bar a level on a log scale, lines at ×10, ×100, …; tap or drag to pick a level.
  const vals = Array.from({ length: MAX_LV }, (_, k) => strength(a.id, k + 1)), v1 = vals[0], top = Math.log(Math.max(...vals) / v1) || 1;
  const y = (v) => 6 + 94 * (Math.log(v / v1) / top);
  const fig = h("figure", "arms-fig");
  const chart = h("div", "arms-chart");
  chart.setAttribute("role", "img");
  chart.setAttribute("aria-label", _t("arms.chartAria", { unit, a: num(vals[0]), b: num(vals[9]), c: num(vals[MAX_LV - 1]), n: MAX_LV }));
  for (let k = 1; 10 ** k <= Math.max(...vals) / v1; k++) {
    const line = h("span", "arms-grid-line", "×" + fmt(10 ** k));
    line.style.bottom = y(v1 * 10 ** k) + "%";
    chart.append(line);
  }
  vals.forEach((v, k) => {
    const bar = h("i", k >= 10 ? "past" : "");
    bar.style.height = y(v) + "%";
    bar.title = `${_t("arms.lvN", { n: k + 1 })}: ${num(v)} ${unit}`;
    chart.append(bar);
  });
  const pick = (e) => { const r = chart.getBoundingClientRect(); setArmLv(Math.ceil(((e.clientX - r.left) / r.width) * MAX_LV)); };
  chart.addEventListener("pointerdown", (e) => { chart.setPointerCapture?.(e.pointerId); chart.dataset.drag = "1"; pick(e); });
  chart.addEventListener("pointermove", (e) => { if (chart.dataset.drag) pick(e); });
  chart.addEventListener("pointerup", () => { delete chart.dataset.drag; });
  chart.addEventListener("pointercancel", () => { delete chart.dataset.drag; });
  armsEl.chart = chart;
  const axis = h("div", "arms-axis");
  axis.append(h("span", "", "1"), h("span", "", "10"), h("span", "", String(MAX_LV)));
  axis.children[1].style.left = (9.5 / MAX_LV) * 100 + "%";
  const cap = h("figcaption", "note", _t("arms.chart", { unit }) + " " + _t("arms.tuned", { g: num(CURVE.step, 2), p: num(PRICE_STEP, 1) }));
  fig.append(chart, axis, cap);
  out.push(fig);

  // The upgrade path: levels 1–10, then every fifth; tap a row to pick that level.
  const EXTRA = ["streams", "missiles", "jumps", "rate", "eps", "guard", "cool", "charge"];
  const cols = statsAt(a.id, 1).filter((r) => EXTRA.includes(r.k));
  const wrap = h("div", "arms-table-wrap"), table = h("table", "arms-table");
  const tr = (cells, tag = "td") => { const r = h("tr"); for (const c of cells) r.append(h(tag, "", c)); return r; };
  const thead = h("thead");
  thead.append(tr([_t("arms.col.lv"), unit, _t("arms.col.x"), ...cols.map((c) => _t("arms.stat." + c.k)), _t("arms.col.cost")], "th"));
  const tbody = h("tbody");
  for (const L of TABLE_LEVELS) {
    const S = Object.fromEntries(statsAt(a.id, L).map((r) => [r.k, r]));
    const r = tr([String(L), num(strength(a.id, L)), "×" + num(strength(a.id, L) / v1, 1), ...cols.map((c) => num(S[c.k].v, c.d)), fmt(costAt(a.id, L).total)]);
    r.dataset.lv = L;
    r.onclick = () => setArmLv(L);
    tbody.append(r);
  }
  table.append(thead, tbody);
  wrap.append(table);
  armsEl.table = table;
  out.push(h("h3", "intel-group", _t("arms.table")), wrap);

  // Previous, all weapons, next (through every weapon).
  const i = WEAPONS.indexOf(a), prev = WEAPONS[(i - 1 + WEAPONS.length) % WEAPONS.length], next = WEAPONS[(i + 1) % WEAPONS.length];
  const nav = h("div", "intel-nav");
  nav.append(btn("‹ " + _t("part." + prev.id), "prev", () => flipArms(-1), _t("arms.prev")), btn(_t("arms.all"), "all", () => { intelUI.arm = null; drawIntel(); }, _t("arms.all")),
    btn(_t("part." + next.id) + " ›", "next", () => flipArms(1), _t("arms.next")));
  out.push(nav);
  return out;
}
function setArmLv(lv) {
  const id = intelUI.arm;
  if (!id) return;
  lv = Math.max(1, Math.min(MAX_LV, Math.round(lv) || 1));
  if (lv === armLv(id) && intelUI.lvs[id]) return;
  intelUI.lvs[id] = lv;
  fillArms();
}
/** The parts of the page that follow the level, and the range. */
function fillArms() {
  const id = intelUI.arm;
  if (!id || !armsEl.live) return;
  const P = PARTS[id], lv = armLv(id);
  armsEl.slider.value = String(lv);
  armsEl.lv.textContent = _t("arms.lvN", { n: lv });
  if (armsEl.yours) armsEl.yours.classList.toggle("on", lv === ownLv(id));
  armsEl.chart.querySelectorAll("i").forEach((b, k) => b.classList.toggle("on", k + 1 === lv));
  for (const r of armsEl.table.tBodies[0].rows) r.classList.toggle("on", +r.dataset.lv === lv);

  // At level 1, now, and next, with how much the next level adds.
  const one = statsAt(id, 1), now = statsAt(id, lv), nx = lv < MAX_LV ? statsAt(id, lv + 1) : null;
  const t = h("table", "arms-stats"), head = h("tr");
  for (const c of ["", _t("arms.lvN", { n: 1 }), _t("arms.lvN", { n: lv }), nx ? _t("arms.lvN", { n: lv + 1 }) : ""]) head.append(h("th", "", c));
  const thead = h("thead"), tbody = h("tbody");
  thead.append(head);
  const add = (label, a, b, c, rise) => {
    const r = h("tr");
    r.append(h("th", "", label), h("td", "", a), h("td", "now", b));
    const td = h("td", "next", c);
    if (rise) td.append(h("em", "", rise));
    r.append(td);
    tbody.append(r);
  };
  const pct = (a, b) => (a && b !== a ? (b > a ? "+" : "−") + num(Math.abs((b / a - 1) * 100), 0) + "%" : "");
  now.forEach((r, k) => add(_t("arms.stat." + r.k), num(one[k].v, r.d), num(r.v, r.d), nx ? num(nx[k].v, r.d) : "", nx ? pct(r.v, nx[k].v) : ""));
  const S = (L) => strength(id, L) / strength(id, 1);
  add(_t("arms.stat.times"), "×1", "×" + num(S(lv), 1), nx ? "×" + num(S(lv + 1), 1) : "", "");
  if (P.rate) add(_t("arms.stat.curve"), "×" + num(vsCurve(id, 1), 2), "×" + num(vsCurve(id, lv), 2), nx ? "×" + num(vsCurve(id, lv + 1), 2) : "", "");
  t.append(thead, tbody);
  const C = costAt(id, lv);
  const cost = h("p", "arms-cost");
  cost.innerHTML = _t("arms.cost", { p: CR + fmt(C.price), n: lv, t: CR + fmt(C.total) }) + (C.next ? " · " + _t("arms.costNext", { u: CR + fmt(C.next) }) : "");
  const go = h("button", "primary intel-watch");
  go.type = "button";
  go.append(h("span", "", _t("arms.fly")), h("small", "", _t("arms.fly.sub", { region: _t("region." + intelUI.ground), n: lv })));
  go.onclick = () => flyArm(id);
  armsEl.live.replaceChildren(t, cost, go);

  if (!range) { range = new FiringRange(rangeCv); range.onMeasure = showMeasured; }
  range.reduceMotion = R.reduceMotion;
  range.show({ id, lv, ground: groundOf(intelUI.ground), fire: intelUI.fire, armour: intelUI.armour, energy: P.slot === "special" || P.guard ? "free" : intelUI.energy, own: save.ship });
}
let measuredAt = 0;
/** The range's measured damage, a few times a second. */
function showMeasured(m) {
  const now = performance.now(), el = armsEl.measured;
  if (now - measuredAt < 250 || !el || !el.isConnected) return;
  measuredAt = now;
  el.textContent = PARTS[intelUI.arm] && PARTS[intelUI.arm].guard ? _t("arms.blocked", { n: m.blocks })
    : m.t ? _t("arms.measured", { dps: num(m.dps), n: m.kills }) : _t("arms.measuring");
}
/** Fly it: the range as a test flight over the chosen ground, with only this weapon at the page's level. */
function flyArm(id) {
  if (range) range.stop();
  start("arms-" + id, { ship: "own", god: true, enemies: true, speed: 1, region: intelUI.ground,
    arms: { id, lv: armLv(id), fire: intelUI.fire, armour: intelUI.armour, energy: intelUI.energy } });
}

/** Debug: fill the screen with bullets, to see the frame rate hold. */
function stress(n) {
  if (!world) return;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 * 7, r = 40 + (i % 50) * 5;
    world.addBullet(180 + Math.cos(a) * r * 0.4, 120 + Math.sin(a) * r * 0.25, Math.cos(a) * 30, 40 + Math.abs(Math.sin(a)) * 50, i % 3 ? "orb" : "dart");
  }
}

addEventListener("keydown", (e) => {
  if (e.key === "Escape" && (state === "play" || state === "hold")) { e.preventDefault(); setState("pause"); }
  else if (state === "intel" && intelUI.arm && (e.key === "ArrowLeft" || e.key === "ArrowRight") && document.activeElement?.type !== "range") { e.preventDefault(); flipArms(e.key === "ArrowLeft" ? -1 : 1); }
  else if (state === "intel" && intelUI.page && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); flipIntel(e.key === "ArrowLeft" ? -1 : 1); }
  else if (e.key === "Enter" && state === "menu" && document.activeElement?.tagName !== "BUTTON") { const n = nextIn(save.done, save.region); if (playable(save.done, n)) start(n); }
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { if (state === "play" || state === "hold") setState("pause"); sound.suspend(); }
});
addEventListener("resize", () => { layout(); if (state !== "play") redraw(); });
addEventListener("pagehide", () => { bank(); });

// ---- Start: the menu over the first level's ground -----------------------------------------------------------
R.setLevel(LEVELS[FIRST]);
refreshMenu();
setState("menu");
layout();
redraw();

// A link straight into a test flight: ?level=<id> or ?ground=<region>, with ship=max, god=1, enemies=off, speed=2|4.
{
  const q = new URLSearchParams(location.search);
  const id = q.get("level") || (q.get("ground") ? "ground-" + q.get("ground") : null);
  if (flyable(id)) {
    const sp = Number(q.get("speed"));
    start(id, { ship: q.get("ship") === "max" ? "max" : "own", god: q.get("god") === "1", enemies: q.get("enemies") !== "off", speed: SPEEDS.includes(sp) ? sp : 1 });
  }
}

window.Ironwing = {
  get state() { return state; }, get world() { return world; }, get level() { return levelId; }, get save() { return save; },
  start, restart, toMenu, showHangar, showSelect, showIntel, showArms, stress,
  get intel() { return intelUI; }, get range() { return range; },
  get flight() { return flight; }, get speed() { return speed; },
  /** Tests: let the autopilot fly, n× as fast. */
  autopilot(on = true, n = 1) { autopilot = on; speed = n; },
  toPage: (x, y) => R.toPage(x, y),
  get field() { return R.field; },
};
