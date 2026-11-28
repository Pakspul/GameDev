// Ironwing: the app shell. Screens (the lobby with the Sahara's map, the hangar, a level, the result, the
// level selector), the fixed-step loop, the HUD, sound and saving. The rules live in src/engine.js (one level's world), src/shop.js
// (the hangar) and src/config.js (every number); src/render/ draws; src/ui/ takes input and shows the hangar.
//
// Saves under "ironwing.v1" in localStorage: credits, the ship (parts and levels), finished levels with their
// best result, the difficulty and the settings. Saved at the start of every level and in the hangar.
// Test flights from the level selector (or a link like ?level=dustline&ship=max&god=1&enemies=off&speed=2,
// or ?ground=sahara) save nothing: no credits, no results. Only the selector's own choices are kept.
// Nothing runs in the menus, while paused or in the background: the frame loop only runs while flying.
import { CONFIG, START_SHIP, START_CREDITS } from "./src/config.js";
import { World, DT } from "./src/engine.js";
import { LEVELS, CAMPAIGN, FIRST, WORLDS, REGIONS, openLevels, nextLevel, groundLevel } from "./src/levels/index.js";
import { Renderer } from "./src/render/render.js";
import { Sound } from "./src/audio.js";
import { Controls } from "./src/ui/controls.js";
import { Hangar } from "./src/ui/hangar.js";
import { cleanShip, cloneShip, fullShip } from "./src/shop.js";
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
const TEST = () => ({ world: "earth", region: "sahara", ship: "own", god: false, enemies: true, speed: 1 });
function cleanTest(raw) {
  const t = TEST();
  if (raw && typeof raw === "object") {
    if (REGIONS[raw.region]) t.region = raw.region;
    t.world = WORLDS.some((w) => w.id === raw.world) ? raw.world : REGIONS[t.region].world;
    if (raw.ship === "max") t.ship = "max";
    t.god = raw.god === true;
    t.enemies = raw.enemies !== false;
    if (SPEEDS.includes(raw.speed)) t.speed = raw.speed;
  }
  return t;
}

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "ironwing.v1";
function loadSave() {
  const fresh = {
    credits: START_CREDITS, ship: cloneShip(START_SHIP), done: {}, diff: "normal",
    sound: true, haptics: true, liftPause: true, sens: 1, assist: false, reduceMotion: false, perf: false, tips: {}, test: TEST(),
  };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") {
      for (const k in fresh) if (k in s) fresh[k] = s[k];
      fresh.ship = cleanShip(s.ship);
      fresh.credits = Math.max(0, Math.round(Number(fresh.credits) || 0));
      if (!DIFFS.includes(fresh.diff)) fresh.diff = "normal";
      if (!fresh.done || typeof fresh.done !== "object") fresh.done = {};
      for (const k of Object.keys(fresh.done)) if (!LEVELS[k]) delete fresh.done[k];
      fresh.test = cleanTest(fresh.test);
    }
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
let save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | hangar | play | pause | hold | over
let world = null, levelId = FIRST;
let flight = null;             // a test flight's options ({ ship, god, enemies, speed }), or null in the campaign
let raf = 0, last = 0, acc = 0, toastTimer = 0;
let autopilot = false, speed = 1;
let perf = { frames: 0, t: 0, sim: 0, fps: 0, ms: 0 };
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
R.reduceMotion = save.reduceMotion || matchMedia("(prefers-reduced-motion: reduce)").matches;
const controls = new Controls($("cv"), {
  toField: (x, y) => R.toField(x, y),
  scale: () => R.field.s,
  onLift: () => { if (state === "play" && save.liftPause && !autopilot) setState("hold"); },
  onTouch: () => { sound.unlock(); if (state === "hold") setState("play"); },
});
controls.sens = save.sens;
const hangar = new Hangar($("hangarCard"), { onChange: () => writeSave(), sound });
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const levelName = (id) => (id.startsWith("ground-") ? _t("ground") : _t("level." + id));
const labelOf = (id) => { const c = CAMPAIGN.find((e) => e.id === id); return c ? c.label : ""; };
const regionName = (id) => _t("world." + REGIONS[id].world) + " · " + _t("region." + id);
/** Can `id` be flown as a test flight: a level, or a ready region's ground ("ground-sahara")? */
const flyable = (id) => !!id && (!!LEVELS[id] || (id.startsWith("ground-") && !!REGIONS[id.slice(7)] && REGIONS[id.slice(7)].ready));
/** The level a test flight flies: without enemies, there's no script and no boss. */
function testLevel(id, t) {
  const level = id.startsWith("ground-") ? groundLevel(id.slice(7)) : LEVELS[id];
  return t.enemies ? level : { ...level, script: [], boss: null };
}

// ---- A level ------------------------------------------------------------------------------------------------
/** Fly a level: from the campaign, or as a test flight with the selector's options `test`. */
function start(id, test = null) {
  sound.unlock();
  if (flight && !test) speed = 1;
  levelId = id; flight = test ? { ...test } : null;
  const level = flight ? testLevel(id, flight) : LEVELS[id];
  const ship = flight && flight.ship === "max" ? fullShip(save.ship) : save.ship;
  world = new World({ level, ship, difficulty: save.diff, assist: save.assist, god: !!(flight && flight.god), seed: (Math.random() * 4294967296) >>> 0 });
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
  R.showBanner(levelName(id), regionName(level.region) + " · " + (flight ? _t("test.flight") : _t("level.n", { n: labelOf(id) })), 2.8);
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
      case "bossDown": haptic(120); break;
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
  R.top = state === "menu" || state === "hangar" || state === "select" ? 0 : Math.round(hud.bottom + 4);
  R.bottom = 0;
  R.resize();
  hudCache = {};
}

function bank() {
  // Every credit picked up is kept, won or lost (and when you leave a level early). Test flights keep nothing.
  if (!world || flight) return;
  const add = world.credits - (world.banked || 0); // only what's new since the last time
  if (add <= 0) return;
  world.banked = world.credits;
  save.credits += add;
  writeSave();
}
function finish() {
  bank();
  const won = world.status === "won", id = levelId;
  const main = $("resultMain"), alt = $("resultAlt"), menu = $("resultMenu");
  const pct = Math.round(world.destroyed * 100), stars = won ? world.stars : 0;
  $("resultEyebrow").textContent = (flight ? _t("test.flight") : _t("level.n", { n: labelOf(id) })) + " · " + levelName(id);
  $("resultTitle").textContent = won ? _t("res.won") : _t("res.lost");
  $("resultStars").innerHTML = won ? [0, 1, 2].map((i) => STAR.replace("{c}", i < stars ? "on" : "")).join("") : "";
  $("resultText").textContent = _t("res.destroyed", { n: pct });
  $("resultCredits").innerHTML = `<small>${_t("res.credits")}</small><span>${CR}+${fmt(world.credits)}</span>`;
  let note = won ? "" : _t("res.keep") + " " + _t("res.retryNote");
  if (flight) {
    note = _t("test.nothing");
    main.textContent = _t("test.again"); main.onclick = restart;
    alt.textContent = _t("select"); alt.onclick = showSelect;
  } else if (won) {
    const prev = save.done[id];
    if (!prev || pct > prev.pct) { if (prev) note = _t("res.newStars"); save.done[id] = { stars: Math.max(stars, prev ? prev.stars : 0), pct: Math.max(pct, prev ? prev.pct : 0), diff: save.diff }; }
    if (id === "furnace") note = _t("res.regionDone");
    writeSave();
    main.textContent = _t("hangar"); main.onclick = showHangar;
    alt.textContent = _t("retry"); alt.onclick = restart;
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
  const next = nextLevel(save.done);
  hangar.show(save, {
    launch: { label: _t("launch"), sub: levelName(next), onClick: () => start(next) },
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
function refreshMenu() {
  const open = openLevels(save.done), next = nextLevel(save.done);
  $("wallet").replaceChildren(GameLobby.wallet({ value: fmt(save.credits), icon: CR, label: _t("hangar"), onClick: showHangar }));
  const items = [
    GameLobby.tabs({
      label: _t("difficulty"), value: save.diff,
      options: DIFFS.map((d) => ({ value: d, label: _t("diff." + d), note: _t(`diff.${d}.note`) })),
      onChoose: (d) => { save.diff = d; writeSave(); refreshMenu(); },
    }),
  ];
  const doneAll = CAMPAIGN.every((c) => save.done[c.id] || (c.id === "redmesa" && save.done.oldriver) || (c.id === "oldriver" && save.done.redmesa));
  const routeOpen = open.has("redmesa") && !save.done.redmesa && !save.done.oldriver;
  const doneN = Object.keys(save.done).length, stars = Object.values(save.done).reduce((a, d) => a + (d.stars || 0), 0);
  const stats = [[doneN, _t("st.done")], [stars, _t("st.stars")], [fmt(save.credits), _t("st.credits")]];
  if (routeOpen) {
    items.push(GameLobby.play({
      eyebrow: regionName("sahara"), title: _t("route"), text: _t("level.redmesa.what") + " " + _t("level.oldriver.what"),
      action: { label: "4A · " + levelName("redmesa"), sub: _t("route.hard"), onClick: () => start("redmesa") },
      more: [{ label: "4B · " + levelName("oldriver"), sub: _t("route.easy"), onClick: () => start("oldriver") }, { label: _t("hangar"), onClick: showHangar }],
      stats,
    }));
  } else {
    items.push(GameLobby.play({
      eyebrow: regionName("sahara"), title: _t("level.n", { n: labelOf(next) }) + " · " + levelName(next),
      text: doneAll ? _t("play.again") : _t("level." + next + ".what"),
      action: { label: _t("play"), onClick: () => start(next) },
      more: [{ label: _t("hangar"), onClick: showHangar }],
      stats,
    }));
  }
  const idx = (n) => CAMPAIGN[n - 1].id;
  items.push(GameLobby.levels({
    title: regionName("sahara"), count: CAMPAIGN.length, last: CAMPAIGN.length,
    next: CAMPAIGN.findIndex((c) => c.id === next) + 1,
    stars: (n) => (save.done[idx(n)] ? save.done[idx(n)].stars : 0),
    locked: (n) => !open.has(idx(n)),
    label: (n) => CAMPAIGN[n - 1].label,
    aria: (n) => `${_t("level.n", { n: CAMPAIGN[n - 1].label })} · ${levelName(idx(n))}` + (save.done[idx(n)] ? ` · ${save.done[idx(n)].stars} ★` : open.has(idx(n)) ? "" : " · 🔒"),
    onPick: (n) => start(idx(n)),
  }));
  $("lobby").replaceChildren(...items);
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
      inGame && flight && { icon: "levels", label: _t("select"), onSelect() { showSelect(); } },
      state === "menu" && { icon: "levels", label: _t("select"), onSelect() { showSelect(); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "timer", label: _t("liftPause"), checked: save.liftPause, onToggle(on) { save.liftPause = on; writeSave(); } },
      { icon: "route", label: _t("sens"), value: SENS.indexOf(save.sens) >= 0 ? save.sens : 1, options: [["slow", 0.75], ["normal", 1], ["fast", 1.35]].map(([k, v]) => ({ value: v, label: _t("sens." + k) })), onChoose(v) { save.sens = controls.sens = v; writeSave(); } },
      !inGame && { icon: "view", label: _t("assist"), checked: save.assist, onToggle(on) { save.assist = on; writeSave(); } },
      { icon: "glow", label: _t("reduceMotion"), checked: save.reduceMotion, onToggle(on) { save.reduceMotion = on; R.reduceMotion = on || matchMedia("(prefers-reduced-motion: reduce)").matches; writeSave(); } },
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
  else if (e.key === "Enter" && state === "menu" && document.activeElement?.tagName !== "BUTTON") start(nextLevel(save.done));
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
  start, restart, toMenu, showHangar, showSelect, stress,
  get flight() { return flight; }, get speed() { return speed; },
  /** Tests: let the autopilot fly, n× as fast. */
  autopilot(on = true, n = 1) { autopilot = on; speed = n; },
  toPage: (x, y) => R.toPage(x, y),
  get field() { return R.field; },
};
