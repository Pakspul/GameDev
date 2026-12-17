// Gates: the app shell. Dragging blocks with the finger, the HUD (moves against par, blocks left), undo,
// hints and restart, the lobby (daily, the next level, the level grid), the result screen, sound and saving.
// The rules live in src/core.js, the boards in src/boards.js (made offline by src/levels.js); src/render.js
// draws them with the Blender art.
//
// Saves under "gates.v1" in localStorage: the highest level open, each level's stars, the level in progress,
// the daily, tips seen and the switches.
import { CONFIG, levelTier } from "./src/config.js";
import { Game, pathTo } from "./src/core.js";
import { makeLevel, dailyLevel } from "./src/boards.js";
import { solve } from "./src/solver.js";
import { Renderer, loadArt } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const stars = (n) => [0, 1, 2].map((i) => STAR.replace("{c}", i < n ? "on" : "")).join("");

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "gates.v1";
function loadSave() {
  const fresh = {
    sound: true, haptics: true,
    level: 1, stars: {}, lvRun: null,
    daily: { date: "", stars: 0, streak: 0, last: "", run: null },
    tips: {},
  };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") for (const k in fresh) {
      if (!(k in s)) continue;
      fresh[k] = fresh[k] && typeof fresh[k] === "object" && s[k] && typeof s[k] === "object" ? Object.assign(fresh[k], s[k]) : s[k];
    }
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | play | pause | over
let kind = "level";            // level | daily
let levelN = 1;
let game = null;
let pid = null, grabAt = null;
let session = 0, raf = 0, toastTimer = 0;
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
const now = () => performance.now() / 1000;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const today = () => dateStr(new Date());
const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dateStr(d); };

// ---- Starting, resuming and keeping a game ------------------------------------------------------------------
function start(k, n = levelN, fresh = false) {
  sound.unlock();
  session++;
  kind = k; levelN = n;
  endDrag();
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  const L = k === "daily" ? dailyLevel(today()) : makeLevel(n);
  const kept = k === "level" ? (save.lvRun && save.lvRun.n === n ? save.lvRun : null) : (save.daily.run && save.daily.run.date === today() ? save.daily.run : null);
  game = null;
  if (kept && !fresh) { try { game = new Game(L).load(kept.g); } catch (e) { game = null; } }
  if (!game || game.status !== "play") game = new Game(L);
  setState("play");
  layout();
  R.setGame(game);
  keep();
  updateHud();
  tips();
  redraw();
}
function tips() {
  const P = game.spec.pieces;
  const show = (key, ms) => { if (save.tips[key]) return false; save.tips[key] = 1; writeSave(); toast(_t(key), ms); return true; };
  if (kind === "level" && levelN === 1 && show("tip.1", 5500)) return;
  if (P.some((p) => p.axis) && show("tip.lock", 5000)) return;
  if (P.some((p) => p.ice) && show("tip.ice", 6000)) return;
  if (game.level.stones.length) show("tip.stone", 4000);
}
function again() { start(kind, levelN, true); }
/** Store the game in progress, so leaving the page or the app never loses it. */
function keep() {
  if (!game || (state !== "play" && state !== "pause")) return;
  const rec = game.status === "play" ? { g: game.toJSON() } : null;
  if (kind === "level") save.lvRun = rec ? { ...rec, n: levelN } : null;
  else save.daily.run = rec ? { ...rec, date: today() } : null;
  writeSave();
}

// ---- Dragging a block ---------------------------------------------------------------------------------------
const canAct = () => state === "play" && game && game.status === "play";
const cv = $("cv");
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || pid !== null) return;
  const [fx, fy] = R.toCell(e.clientX, e.clientY);
  const i = game.pieceAt(Math.floor(fx), Math.floor(fy));
  if (i < 0) return;
  if (!game.grab(i)) { drain(); return; }
  pid = e.pointerId;
  cv.setPointerCapture?.(e.pointerId);
  grabAt = [fx - game.px[i], fy - game.py[i]];
  R.held = i; R.hint = null;
  sound.play({ type: "grab" }); haptic(6);
  drain();
  if (game.gone[i]) finishDrag(); // it stood at its gate already
  redraw();
});
cv.addEventListener("pointermove", (e) => {
  if (e.pointerId !== pid || !game.drag) return;
  const [fx, fy] = R.toCell(e.clientX, e.clientY);
  const i = game.drag.i, bx = game.px[i], by = game.py[i];
  if (game.slide(Math.round(fx - grabAt[0]), Math.round(fy - grabAt[1]))) {
    const steps = Math.abs(game.px[i] - bx) + Math.abs(game.py[i] - by);
    if (steps) { sound.play({ type: "tick" }); haptic(4); }
  }
  if (game.gone[i]) finishDrag();
  else redraw();
});
function finishDrag() {
  game.release();
  pid = null; grabAt = null; R.held = -1;
  drain();
}
function endDrag() { pid = null; grabAt = null; R.held = -1; }
cv.addEventListener("pointerup", (e) => { if (e.pointerId === pid) finishDrag(); });
cv.addEventListener("pointercancel", (e) => { if (e.pointerId === pid) finishDrag(); });

$("btnUndo").addEventListener("click", () => {
  if (!canAct() || game.drag) return;
  if (game.undo()) { sound.play({ type: "undo" }); drain(); }
});
$("btnRestart").addEventListener("click", () => { if (state === "play") again(); });
$("btnHint").addEventListener("click", () => {
  if (!canAct() || game.drag) return;
  const r = solve(game.spec, { px: game.px, py: game.py, gone: game.gone, exited: game.exited }, 40000);
  if (!r.first) { toast(_t("toast.noHint"), 3200); return; }
  const [i, x, y] = r.first;
  R.hint = { i, x, y, t0: now() };
  const out = !game.gone[i] && game.spec.gates.length && r.extra >= 0 && isExit(i, x, y);
  toast(_t(out ? "toast.hintOut" : "toast.hint"), 2600);
  sound.play({ type: "hint" });
  kick();
});
/** Would piece i at (x, y) leave? (For the hint's words.) */
function isExit(i, x, y) {
  const g = new Game(game.level);
  g.restore(game.snapshot());
  return g.moveTo(i, x, y) && g.gone[i];
}

// ---- Events from the game -----------------------------------------------------------------------------------
function drain() {
  const t = now(), ev = game.events.slice();
  game.events.length = 0;
  R.onEvents(ev, t);
  const id = session;
  for (const e of ev) {
    if (e.type === "exit") { sound.play({ type: "exit", n: game.exited }); haptic(22); }
    if (e.type === "stuck") {
      sound.play({ type: "stuck" }); haptic(12);
      if (e.ice) toast(_t("toast.ice", { n: e.ice }), 2000);
    }
    if (e.type === "won") later(CONFIG.anim.exit + 0.5, id, finish);
  }
  keep();
  updateHud();
  kick();
}
function later(sec, id, fn) { setTimeout(() => { if (id === session) fn(); }, sec * 1000); }

// ---- HUD ----------------------------------------------------------------------------------------------------
function updateHud() {
  if (!game) return;
  const par = game.level.par;
  $("hudMoves").textContent = game.moves;
  $("hudMoves").parentElement.classList.toggle("over", game.moves > par);
  $("hudPar").textContent = par;
  $("hudParLabel").textContent = _t("hud.par", { n: "" }).trim();
  $("hudLeft").textContent = game.left;
  $("hudLevel").textContent = kind === "daily" ? _t("daily") : _t("level", { n: levelN }) + " · " + _t("tier." + levelTier(levelN));
  const st = game.stars();
  $("hudStars").innerHTML = stars(st);
  $("hudStars").setAttribute("aria-label", _t("hud.stars", { n: game.moves, s: st }));
  $("btnUndo").disabled = !game.history.length || game.status !== "play";
}
function toast(text, ms = 1800) {
  const el = $("toast");
  el.textContent = text;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}

// ---- Frame loop: only while something moves ------------------------------------------------------------------
function frame(ts) {
  raf = 0;
  const t = ts / 1000;
  R.draw(t);
  if (R.busy(t) && !document.hidden) raf = requestAnimationFrame(frame);
}
function kick() { if (!raf) raf = requestAnimationFrame(frame); }
const redraw = kick;

// ---- Screens ------------------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.classList.remove("state-menu", "state-play", "state-pause", "state-over");
  document.body.classList.add("state-" + s);
  $("menu").hidden = s !== "menu";
  $("result").hidden = s !== "over";
  if (s === "pause") nav.open(); else if (nav.isOpen()) nav.close();
  placeNav();
  if (s === "play") kick();
}
function layout() {
  R.top = Math.round($("hud").getBoundingClientRect().bottom) + 6;
  R.bottom = state === "menu" ? 24 : Math.round(innerHeight - $("tools").getBoundingClientRect().top) + 10;
  R.resize();
}

function finish() {
  if (!game || state === "over") return;
  session++;
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  const main = $("resultMain"), alt = $("resultAlt");
  $("resultStars").innerHTML = ""; $("resultNote").textContent = "";
  const st = game.stars(), par = game.level.par;
  if (kind === "level") {
    save.lvRun = null;
    save.stars[levelN] = Math.max(save.stars[levelN] || 0, st);
    save.level = Math.max(save.level, levelN + 1);
    $("resultEyebrow").textContent = _t("level", { n: levelN }) + " · " + _t("tier." + levelTier(levelN));
    $("resultStars").innerHTML = stars(st);
    $("resultTitle").textContent = st === 3 ? _t("res.perfect") : _t("res.won");
    $("resultText").textContent = _t("res.wonText", { n: game.moves, par });
    if (st < 3) $("resultNote").textContent = _t("res.parHint", { par });
    main.textContent = _t("res.next"); main.onclick = () => start("level", levelN + 1);
    alt.textContent = st < 3 ? _t("res.retry") : _t("menu"); alt.onclick = st < 3 ? again : toMenu;
  } else {
    const d = save.daily, date = today();
    const prev = d.date === date ? d.stars : 0;
    if (!prev) { d.streak = d.last === yesterday() ? d.streak + 1 : 1; d.last = date; }
    d.date = date; d.stars = Math.max(prev, st);
    d.run = null;
    $("resultEyebrow").textContent = _t("daily") + (d.streak && d.last === date ? " · " + _t("daily.streak", { n: d.streak }) : "");
    $("resultStars").innerHTML = stars(st);
    $("resultTitle").textContent = _t("res.dailyWon");
    $("resultText").textContent = _t("res.wonText", { n: game.moves, par });
    main.textContent = _t("menu"); main.onclick = toMenu;
    alt.textContent = _t("again"); alt.onclick = again;
  }
  writeSave();
  sound.play({ type: "won" }); haptic(40);
  setState("over");
  main.focus({ preventScroll: true, focusVisible: false });
}

// ---- The lobby ----------------------------------------------------------------------------------------------
const ICON = {
  daily: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M12 12.5l1 2 2.2.3-1.6 1.5.4 2.2-2-1-2 1 .4-2.2-1.6-1.5 2.2-.3z" fill="currentColor" stroke="none"/></svg>',
};
function refreshMenu() {
  const d = save.daily, date = today(), doneToday = d.date === date && d.stars > 0;
  const going = d.run && d.run.date === date;
  const cleared = Object.keys(save.stars).length;
  let total = 0;
  for (const k in save.stars) total += save.stars[k];
  const run = save.lvRun, n = run ? run.n : Math.max(1, save.level);
  $("lobby").replaceChildren(
    GameLobby.daily({
      eyebrow: _t("daily"), title: _t("daily.title"),
      meta: doneToday ? _t("daily.done", { s: d.stars }) : going ? _t("daily.going") : d.streak && d.last === yesterday() ? _t("daily.keep", { n: d.streak }) : _t("daily.note"),
      icon: ICON.daily, done: doneToday, label: going ? _t("resume") : doneToday ? _t("again") : _t("play"), onClick: () => start("daily"),
    }),
    GameLobby.play({
      eyebrow: _t("levels") + " · " + _t("tier." + levelTier(n)), title: _t("level", { n }),
      text: run ? _t("play.resume") : _t("play.text"),
      action: { label: run ? _t("resume") : _t("play"), onClick: () => start("level", n) },
      more: run ? [{ label: _t("res.retry"), onClick: () => start("level", n, true) }] : [],
      stats: [[cleared, _t("lobby.cleared")], [total, _t("lobby.stars")]],
    }),
    GameLobby.levels({
      last: save.level, next: save.level, stars: (k) => save.stars[k] || 0,
      onPick: (k) => start("level", k, !(save.lvRun && save.lvRun.n === k)),
    }),
  );
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Gates"),
  onOpen: () => { if (state === "play") { if (game && game.drag) finishDrag(); setState("pause"); } },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => {
    const inGame = state === "pause";
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && { icon: "restart", label: _t("restartLevel"), onSelect() { again(); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
      state === "menu" && GameNav.language(),
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function toMenu() {
  session++;
  if (game && game.drag) game.release();
  keep();
  endDrag();
  refreshMenu();
  setState("menu");
  showBehind();
}
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
/** Behind the menu: a full tray. */
function showBehind() {
  game = new Game(makeLevel(24));
  kind = "level";
  layout();
  R.setGame(game);
  redraw();
}

document.addEventListener("visibilitychange", () => {
  if (document.hidden) { if (game && game.drag) finishDrag(); keep(); if (state === "play") setState("pause"); }
  else kick();
});
addEventListener("resize", () => { if (!game) return; layout(); redraw(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); R.sprites = null; redraw(); });
loadArt().then(() => { R.sprites = null; redraw(); });

// ---- Start: the menu over a tray ----------------------------------------------------------------------------
refreshMenu();
setState("menu");
showBehind();

window.Gates = {
  get state() { return state; }, get game() { return game; }, get kind() { return kind; }, get level() { return levelN; },
  get busy() { return R.busy(now()); }, get save() { return save; },
  start, again, toMenu, finish,
  /** The next move towards a clear tray, from the solver: [piece, x, y] (as the hint shows it). */
  nextMove: () => solve(game.spec, { px: game.px, py: game.py, gone: game.gone, exited: game.exited }, 40000).first,
  /** The cells piece i passes on its way to (x, y), for the tests' drags. */
  path: (i, x, y) => pathTo(game.spec, game.occ(), i, x, y, game.px[i], game.py[i]),
  /** Page point of the middle of cell (x, y), for the tests. */
  cellPoint: (x, y) => R.cellPoint(x, y),
  /** Show the game as it is now (after a test changed it directly). */
  refresh() { game.events.length = 0; R.setGame(game); updateHud(); redraw(); },
};
