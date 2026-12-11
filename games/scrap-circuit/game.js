// Scrap Circuit: the app shell. Screens (the lobby, the race list, the garage, the ranking, a race, the
// result), the frame loop, the HUD, sound, settings and saving. The rules live in src/sim (one race),
// src/season (the season and the garage) and src/config.js (every number); src/render draws with
// three.js r186; src/ui takes input and shows the garage and the season's screens.
//
// Saves under "scrap-circuit.v1" in localStorage: cash, your car (class, upgrades, damage, what it
// carries), the season (race day, points, grudges, today's offers), best laps and the settings. Saved
// after every race and in the garage. The frame loop only runs while racing.
import { CONFIG, DT } from "./src/config.js";
import { TRACK_IDS, track } from "./src/tracks/index.js";
import { Race, IDLE } from "./src/sim/race.js";
import { View } from "./src/render/scene.js";
import { loadCarModels } from "./src/render/models.js";
import { Minimap } from "./src/render/minimap.js";
import { Controls } from "./src/ui/controls.js";
import { Sound } from "./src/audio.js";
import * as Season from "./src/season/season.js";
import * as Garage from "./src/season/garage.js";
import { PLAYER_ID, PLAYER_COLOR, rivalById } from "./src/season/rivals.js";
import { GarageUI } from "./src/ui/garage.js";
import { drawOffers, drawRanking, drawResults, money, fmt, ordinal, fmtTime, COIN } from "./src/ui/season.js";
import { handlingPanel } from "./src/ui/debug.js";
import { wrapAngle } from "./src/rng.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const isTouch = matchMedia("(pointer: coarse)").matches;
const portrait = matchMedia("(orientation: portrait) and (pointer: coarse)");
const SCHEMES = ["zones", "stick", "tilt"];
const PRACTICE_RIVALS = ["petrov", "mercer", "abara"];

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "scrap-circuit.v1";
function fresh() {
  return {
    v: 1, cash: CONFIG.startCash, car: Garage.newCar(), season: Season.newSeason(), best: {}, practice: TRACK_IDS[0],
    stats: { races: 0, wins: 0, wrecks: 0 },
    settings: { controls: "zones", autoFire: true, sound: true, haptics: true, gentle: false, fps: 60, perf: false, full: true, tune: false },
  };
}
function cleanSeason(s) {
  const out = Season.newSeason(Math.max(1, s.n | 0));
  out.day = Math.max(1, s.day | 0);
  for (const id of Object.keys(out.points)) if (Number.isFinite(s.points && s.points[id])) out.points[id] = s.points[id];
  if (s.grudges && typeof s.grudges === "object") out.grudges = s.grudges;
  out.won = !!s.won;
  if (Array.isArray(s.offers) && s.offers.length === 3 && s.offers.every((o) => TRACK_IDS.includes(o.track))) out.offers = s.offers;
  return out;
}
function loadSave() {
  const f = fresh();
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && s.v === 1) {
      f.cash = Math.max(0, Math.round(Number(s.cash) || 0));
      f.car = Garage.cleanCar(s.car);
      if (s.season) f.season = cleanSeason(s.season);
      if (s.best && typeof s.best === "object") for (const id of TRACK_IDS) if (s.best[id] > 0) f.best[id] = s.best[id];
      Object.assign(f.stats, s.stats || {});
      Object.assign(f.settings, s.settings || {});
      if (!SCHEMES.includes(f.settings.controls)) f.settings.controls = "zones";
      if (TRACK_IDS.includes(s.practice)) f.practice = s.practice;
    }
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return f;
}
let save = loadSave();
if (/[?&]debug\b/.test(location.search)) save.settings.perf = save.settings.tune = true;
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- The pieces ---------------------------------------------------------------------------------------------
const view = new View($("cv"));
// The cars made in Blender load in the background; until they have, a race uses the cars made in code.
const carsLoaded = loadCarModels();
const minimap = new Minimap($("mini"));
const sound = new Sound();
sound.on = save.settings.sound;
const controls = new Controls($("touch"), {
  stick: $("stick"), knob: $("knob"), zoneL: $("zoneL"), zoneR: $("zoneR"),
  buttons: { fire: $("btnFire"), mine: $("btnMine"), turbo: $("btnTurbo"), oil: $("btnOil") },
});
controls.setScheme(save.settings.controls);
controls.autoFire = save.settings.autoFire;
controls.onPause = () => { if (state === "race") setState("pause"); };
const garageUI = new GarageUI($("garageCard"), { onChange: () => writeSave(), sound });
const haptic = (ms) => { if (save.settings.haptics) Platform.haptic(ms); };

let state = "menu";            // menu | choose | garage | ranking | race | pause | results | champion
let mode = "season", offer = null, race = null, entrants = null;
let raf = 0, last = 0, acc = 0, ended = 0, lastInput = IDLE, rankBack = "menu";
const perf = { frames: 0, t: 0, sim: 0 };

function resize() {
  const dpr = Math.min(devicePixelRatio || 1, isTouch ? 1.5 : 2);
  view.resize(innerWidth, innerHeight, dpr);
  if (state !== "race") view.render();
}

// ---- A race -------------------------------------------------------------------------------------------------
function practiceEntrants(id) {
  // Practice: your car as it is, repaired and full of everything, against three rivals from the middle.
  const cap = CONFIG.cars[save.car.cls];
  const car = { ...save.car, hp: 1, stock: { ammo: cap.ammo, mines: cap.mines, oil: cap.oil, turbo: cap.turbo } };
  return Season.entrants({ ...save, car, season: Season.newSeason(1) }, { tier: "medium", rivals: PRACTICE_RIVALS, track: id }, _t("you"));
}

function startRace(o, m) {
  sound.unlock();
  mode = m; offer = o;
  const tr = track(o.track);
  entrants = m === "season" ? Season.entrants(save, o, _t("you")) : practiceEntrants(o.track);
  for (const e of entrants) if (e.player) e.color = PLAYER_COLOR;
  race = new Race({ track: tr, entrants, laps: o.laps, seed: o.seed ?? (Math.random() * 4294967296) >>> 0, gentle: save.settings.gentle, tier: o.tier });
  view.setRace(race, entrants);
  ended = 0; acc = 0; hudCache = {};
  $("banner").hidden = true;
  $("lights").className = "on";
  $("lights").dataset.n = "1";
  setState("race");
  minimap.setTrack(tr);
  if (save.settings.controls === "tilt") controls.calibrate();
  goFull();
}

/** Is a rival in front of your gun? (For auto-fire.) */
function inSights() {
  const p = race.player;
  if (!p || p.wrecked || p.stock.ammo <= 0) return false;
  for (const c of race.cars) {
    if (c === p || c.wrecked) continue;
    const dx = c.x - p.x, dy = c.y - p.y, d = Math.hypot(dx, dy);
    if (d > CONFIG.ai.fireRange) continue;
    if (Math.abs(wrapAngle(Math.atan2(dy, dx) - p.h)) < CONFIG.ai.fireCone + 1.3 / Math.max(6, d)) return true;
  }
  return false;
}

function followCar() {
  const p = race.player;
  if (p.wrecked && race.t - p.wreckT > 2.5 && !race.over) return race.order.find((c) => !c.wrecked) || p;
  return p;
}

// ---- The frame loop: only while racing ---------------------------------------------------------------------
const frameEvents = [];
function frame(ts) {
  raf = requestAnimationFrame(frame);
  const cap = save.settings.fps;
  if (last && ts - last < 1000 / cap - 2) return;
  const dt = last ? Math.min(0.1, (ts - last) / 1000) : 1 / 60;
  last = ts;
  if (state !== "race" || !race) return;
  const t0 = performance.now();
  acc += dt;
  frameEvents.length = 0;
  let steps = 0;
  const p = race.player;
  while (acc >= DT && steps < 24) {
    lastInput = race.over || portrait.matches ? IDLE : controls.read(p, inSights);
    if (!portrait.matches) race.step(lastInput);
    if (race.events.length) { for (const e of race.events) frameEvents.push(e); race.events.length = 0; }
    acc -= DT; steps++;
  }
  if (steps >= 24) acc = 0;
  perf.sim += performance.now() - t0;
  onEvents(frameEvents);
  view.frame(dt, race, frameEvents, followCar());
  sound.events(frameEvents, PLAYER_ID);
  sound.drive(p.speed, p.spec.top, p.wrecked ? 0 : lastInput.throttle, p.slip, p.turboT > 0);
  updateHud();
  if (save.settings.perf) countPerf(dt);
  if (race.over) { ended += dt; if (ended > (race.player.wrecked ? 1.2 : 2.4)) finish(); }
}
function kick() { if (!raf) { last = 0; raf = requestAnimationFrame(frame); } }
function stopLoop() { cancelAnimationFrame(raf); raf = 0; }

function countPerf(dt) {
  perf.frames++; perf.t += dt;
  if (perf.t < 0.5) return;
  const info = view.renderer.info.render, p = race.player;
  $("perf").textContent = `${(perf.frames / perf.t).toFixed(0)} fps · sim ${(perf.sim / perf.frames).toFixed(2)} ms\n${info.calls} draws · ${(info.triangles / 1000).toFixed(0)}k tris\n` +
    `${Math.round(Math.abs(p.speed) * 3.6)} km/h · slip ${p.slip.toFixed(1)} · steer ${p.steer.toFixed(2)}\nrounds ${race.arms.bullets.length} · mines ${race.arms.mines.length}`;
  perf.frames = 0; perf.t = 0; perf.sim = 0;
}

// ---- What happened: toasts, banners, haptics ----------------------------------------------------------------
const nameOf = (id) => (id === PLAYER_ID ? _t("you") : rivalById(id)?.name || id);
function onEvents(list) {
  const P = mode === "season" ? Season.prizeOf(offer.tier, save.season.n) : null;
  for (const e of list) {
    switch (e.type) {
      case "count": $("lights").dataset.n = String(4 - e.n); break;
      case "go": $("lights").dataset.n = "go"; setTimeout(() => { $("lights").className = ""; }, 900); haptic(30); break;
      case "lap":
        if (e.car !== PLAYER_ID) break;
        toast(e.lap === race.laps ? _t("toast.final") : _t("toast.lap", { n: e.lap, t: fmtTime(e.time) }));
        break;
      case "wreck":
        if (e.car === PLAYER_ID) { banner(_t("ban.wrecked"), _t("ban.wreckedSub"), true); haptic(200); }
        else if (e.by === PLAYER_ID) { toast(_t("toast.wrecked", { name: nameOf(e.car) }) + (P ? " +" + fmt(P.wreck) : ""), 2400); haptic(80); }
        else toast(e.by ? _t("toast.wreckedBy", { name: nameOf(e.car), by: nameOf(e.by) }) : _t("toast.out", { name: nameOf(e.car) }));
        break;
      case "finish":
        if (e.car === PLAYER_ID) { banner(e.place === 1 ? _t("ban.won") : _t("ban.place", { p: ordinal(e.place) }), _t("ban.finished")); haptic(60); }
        break;
      case "pick":
        if (e.car !== PLAYER_ID) break;
        toast(e.kind === "cash" && P ? "+" + fmt(P.cash) : _t("toast." + e.kind, { n: CONFIG.pickups.ammo }));
        haptic(15);
        break;
      case "hit": if (e.car === PLAYER_ID) haptic(8); break;
      case "ram": if ((e.a === PLAYER_ID || e.b === PLAYER_ID) && e.power > 6) haptic(Math.min(60, e.power * 3)); break;
      case "wall": if (e.car === PLAYER_ID && e.power > 8) haptic(Math.min(50, e.power * 2)); break;
      case "boom": if (race.player && Math.hypot(e.x - race.player.x, e.y - race.player.y) < 12) haptic(90); break;
      case "oil": if (e.car === PLAYER_ID) toast(_t("toast.oil")); break;
    }
  }
}

let toastTimer = 0;
function toast(text, ms = 1600) {
  const el = $("toast");
  el.textContent = text;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}
function banner(title, sub, skip = false) {
  $("bannerText").textContent = title;
  $("bannerSub").textContent = sub || "";
  $("skipBtn").hidden = !skip;
  $("banner").hidden = false;
}
$("skipBtn").addEventListener("click", (e) => { e.stopPropagation(); if (race && !race.over) race.runOut(); finish(); });

// ---- HUD ------------------------------------------------------------------------------------------------------
let hudCache = {};
function setText(id, v) { if (hudCache[id] !== v) { hudCache[id] = v; $(id).textContent = v; } }
function updateHud() {
  const p = race.player, place = race.over ? p.place : race.order.indexOf(p) + 1;
  setText("hPos", ordinal(place));
  setText("hLap", `${Math.min(race.laps, Math.max(1, p.lap))}/${race.laps}`);
  setText("hTime", race.state === "countdown" ? "0:00.0" : fmtTime(race.t).slice(0, -1));
  const hp = Math.round(Math.max(0, p.health) * 100);
  if (hudCache.hp !== hp) { hudCache.hp = hp; $("hHpBar").style.width = hp + "%"; $("hHp").classList.toggle("low", hp < 35); }
  for (const [k, id] of [["ammo", "nAmmo"], ["mines", "nMine"], ["oil", "nOil"], ["turbo", "nTurbo"]]) {
    const n = p.stock[k] | 0;
    setText(id, String(n));
    const b = $(id).parentElement;
    if (hudCache["e" + k] !== (n > 0)) { hudCache["e" + k] = n > 0; b.classList.toggle("empty", n <= 0); }
  }
  $("btnTurbo").classList.toggle("active", p.turboT > 0);
  $("btnFire").classList.toggle("firing", p.firing);
  if ((hudCache.mini = (hudCache.mini || 0) + 1) % 3 === 0) minimap.draw(race);
}

// ---- Screens ------------------------------------------------------------------------------------------------
const SCREENS = ["menu", "choose", "garage", "ranking", "results", "champion"];
function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  for (const id of SCREENS) $(id).hidden = s !== id;
  controls.enabled = s === "race";
  if (s !== "race") controls.release();
  if (s === "pause") { if (!nav.isOpen()) nav.open(); } else if (nav.isOpen()) nav.close();
  $("perf").hidden = !save.settings.perf || !(s === "race" || s === "pause");
  $("tune").hidden = !save.settings.tune || !(s === "race" || s === "pause");
  placeNav();
  if (s === "race") { sound.unlock(); kick(); }
  else { stopLoop(); sound.engineOff(); }
  if (s === "pause") sound.suspend();
}

function backdrop(id) {
  // Behind the menus: a still picture of a track, no frame loop.
  race = null;
  view.still(track(id));
}

function toMenu() {
  leaveFull();
  backdrop(save.practice);
  refreshMenu();
  setState("menu");
}

function showChoose() {
  if (save.season.won) return showChampion();
  const list = Season.offers(save.season);
  writeSave();
  $("chooseEyebrow").textContent = _t("seasonDay", { n: save.season.n, d: save.season.day });
  $("chooseCash").innerHTML = money(save.cash);
  $("chooseRank").textContent = _t("rankNow", { r: Season.rankOf(save.season) });
  drawOffers($("offers"), { offers: list, season: save.season, onPick: (o) => startRace(o, "season") });
  backdrop(list[1].track);
  setState("choose");
}
function showGarage() {
  backdrop(save.practice);
  garageUI.show(save, { next: showChoose, ranking: () => showRanking("garage") });
  setState("garage");
}
function showRanking(from = state) {
  rankBack = from;
  drawRanking($("rankList"), save.season, save.car.cls);
  $("rankingNote").textContent = _t("seasonDay", { n: save.season.n, d: save.season.day }) + " · " + _t("rankHow");
  setState("ranking");
}
$("rkBack").addEventListener("click", () => ({ menu: toMenu, choose: showChoose, garage: showGarage, results: () => setState("results") })[rankBack]?.() ?? toMenu());
$("chGarage").addEventListener("click", showGarage);
$("chRanking").addEventListener("click", () => showRanking("choose"));
function showChampion() {
  const n = save.season.n;
  $("champTitle").textContent = _t("champ.title", { n });
  $("champText").textContent = _t("champ.text", { n: n + 1 });
  $("champGo").textContent = _t("champ.go", { n: n + 1 });
  setState("champion");
}
$("champGo").addEventListener("click", () => { Season.nextSeason(save); writeSave(); showChoose(); });

/** The race is over (or skipped): pay out and show the result. */
function finish() {
  if (state !== "race" && state !== "pause") return;
  stopLoop();
  const res = race.final || race.results();
  const me = res.find((r) => r.player), id = race.track.id;
  const newBest = !!me.bestLap && (!save.best[id] || me.bestLap < save.best[id]);
  if (newBest) save.best[id] = +me.bestLap.toFixed(3);
  let sum = null;
  if (mode === "season") sum = Season.finishDay(save, offer, res);
  writeSave();
  drawResults($("resultsBody"), { results: res, sum, mode, trackId: id, best: save.best[id], newBest, lapsOf: _t("laps", { n: race.laps }) });
  const main = $("resMain"), alt = $("resAlt");
  if (mode === "season") {
    main.textContent = sum.champWon ? _t("champ.see") : _t("toGarage"); main.onclick = sum.champWon ? showChampion : showGarage;
    alt.textContent = _t("ranking"); alt.onclick = () => showRanking("results");
  } else {
    main.textContent = _t("again"); main.onclick = () => startRace(offer, "practice");
    alt.textContent = _t("toMenu"); alt.onclick = toMenu;
  }
  if (sum && sum.champWon) sound.events([{ type: "finish", car: PLAYER_ID }], PLAYER_ID);
  setState("results");
  leaveFull();
}

/** Leave a race early. In a season that counts as dropping out: no prize, no points (your car is not hurt by it). */
function retire() {
  if (!race) return;
  if (mode === "practice" || race.over) { race = null; return toMenu(); }
  race.retire();
  race.runOut();
  finish();
}

// ---- The lobby ------------------------------------------------------------------------------------------------
function refreshMenu() {
  const s = save.season, rank = Season.rankOf(s);
  $("wallet").replaceChildren(GameLobby.wallet({ value: fmt(save.cash), icon: COIN, label: _t("garage"), onClick: showGarage }));
  const items = [GameLobby.play({
    eyebrow: _t("season", { n: s.n }),
    title: s.won ? _t("champ.title", { n: s.n }) : rank === 1 ? _t("lob.champ") : _t("lob.day", { d: s.day }),
    text: _t("lob.text", { r: rank, car: _t("car." + save.car.cls) }),
    action: { label: s.day === 1 && s.n === 1 ? _t("lob.start") : _t("lob.next"), onClick: showChoose },
    more: [{ label: _t("garage"), onClick: showGarage }, { label: _t("ranking"), onClick: () => showRanking("menu") }],
    stats: [["#" + rank, _t("st.rank")], [save.stats.wins, _t("st.wins")], [save.stats.wrecks, _t("st.wrecks")]],
  })];
  $("lobby").replaceChildren(...items);
  const list = $("practiceList");
  list.replaceChildren(...TRACK_IDS.map((id) => {
    const b = document.createElement("button");
    b.type = "button"; b.className = "chip";
    b.innerHTML = `<b>${_t("track." + id)}</b><small>${save.best[id] ? fmtTime(save.best[id]) : _t("theme." + track(id).theme)}</small>`;
    b.addEventListener("click", () => { save.practice = id; writeSave(); startRace({ track: id, laps: track(id).laps, tier: "medium" }, "practice"); });
    return b;
  }));
}

// ---- Full screen and landscape on phones ----------------------------------------------------------------------
async function goFull() {
  if (!isTouch || !save.settings.full) return;
  try {
    if (!document.fullscreenElement && document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen({ navigationUI: "hide" });
    if (screen.orientation && screen.orientation.lock) await screen.orientation.lock("landscape");
  } catch (e) { /* not allowed here (iPhone, desktop): the "turn your phone" screen does the job */ }
}
function leaveFull() {
  try { if (screen.orientation && screen.orientation.unlock) screen.orientation.unlock(); } catch (e) { /* ignore */ }
  if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
}
portrait.addEventListener("change", () => { controls.release(); resize(); });

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Scrap Circuit"),
  onOpen: () => { if (state === "race") setState("pause"); },
  onClose: () => { if (state === "pause") { setState("race"); if (save.settings.controls === "tilt") controls.calibrate(); } },
  items: () => {
    const inRace = state === "pause";
    const list = (keys) => "<ul class=\"how\">" + keys.map((k) => "<li>" + _t(k) + "</li>").join("") + "</ul>";
    return [
      inRace && { icon: "play", label: _t("resume"), onSelect() {} },
      inRace && mode === "practice" && { icon: "restart", label: _t("restartRace"), onSelect() { startRace(offer, "practice"); } },
      inRace && { icon: "home", label: mode === "season" ? _t("retire") : _t("leave"), note: mode === "season" ? _t("retireNote") : "", onSelect() { setTimeout(() => (mode === "season" ? retire() : toMenu()), 0); } },
      { heading: _t("set.controls") },
      {
        icon: "tap", label: _t("controls"), note: _t("controls.note." + save.settings.controls), value: save.settings.controls,
        options: SCHEMES.map((v) => ({ value: v, label: _t("controls." + v) })),
        async onChoose(v) {
          if (v === "tilt" && !(await Controls.askTilt())) { toast(_t("tiltNo")); return; }
          save.settings.controls = v; controls.setScheme(v); controls.calibrate(); writeSave();
        },
      },
      { icon: "view", label: _t("autoFire"), note: _t("autoFireNote"), checked: save.settings.autoFire, onToggle(on) { save.settings.autoFire = controls.autoFire = on; writeSave(); } },
      { heading: _t("set.game") },
      { icon: "sound", label: _t("sound"), checked: save.settings.sound, onToggle(on) { save.settings.sound = sound.on = on; if (!on) sound.engineOff(); writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.settings.haptics, onToggle(on) { save.settings.haptics = on; writeSave(); } },
      !inRace && { icon: "levels", label: _t("gentle"), note: _t("gentleNote"), checked: save.settings.gentle, onToggle(on) { save.settings.gentle = on; writeSave(); } },
      { icon: "timer", label: _t("fps"), note: _t("fpsNote"), value: String(save.settings.fps), options: [{ value: "30", label: "30" }, { value: "60", label: "60" }], onChoose(v) { save.settings.fps = +v; writeSave(); } },
      isTouch && { icon: "fullscreen", label: _t("full"), checked: save.settings.full, onToggle(on) { save.settings.full = on; writeSave(); if (!on) leaveFull(); } },
      { heading: _t("set.tools") },
      { icon: "info", label: _t("perf"), note: _t("perfNote"), checked: save.settings.perf, onToggle(on) { save.settings.perf = on; writeSave(); } },
      { icon: "gear", label: _t("tune"), note: _t("tuneNote"), checked: save.settings.tune, onToggle(on) { save.settings.tune = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: list(["how.1", "how.2", "how.3", "how.4", "how.5", "how.6"]) },
      { icon: "info", label: _t("keys"), html: "<p>" + _t("keys.how") + "</p>" },
      state === "menu" && GameNav.language(),
      state === "menu" && { icon: "restart", label: _t("reset"), onSelect() { if (confirm(_t("reset.confirm"))) { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} save = loadSave(); refreshMenu(); } } },
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "race" || state === "pause") { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(() => setState("pause"), _t("paused")); }
  else {
    navBar.append(nav.back, nav.menu);
    if (state === "menu") nav.setBack(); else nav.setBack(toMenu, _t("toMenu"));
  }
}

document.addEventListener("visibilitychange", () => {
  if (document.hidden) { if (state === "race") setState("pause"); sound.suspend(); writeSave(); }
});
addEventListener("pagehide", () => writeSave());
addEventListener("resize", resize);

// ---- Start: the lobby over the last practised track ----------------------------------------------------------
handlingPanel($("tune"));
resize();
backdrop(save.practice);
refreshMenu();
setState("menu");

window.ScrapCircuit = {
  get state() { return state; }, get race() { return race; }, get save() { return save; }, get mode() { return mode; },
  startRace, showChoose, showGarage, showRanking, toMenu, finish, controls, view, carsLoaded,
  /** Tests: let your car drive itself (and n× faster). */
  autopilot(on = true) { if (race) race.autopilot = on; },
  practice(id = TRACK_IDS[0]) { startRace({ track: id, laps: track(id).laps, tier: "medium" }, "practice"); },
};
