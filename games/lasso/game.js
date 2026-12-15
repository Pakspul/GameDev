// Lasso: the app shell. Drawing a line with the finger, the HUD (moves left and what is still to collect),
// the lobby (daily, the next level, the level grid), the result screen, sound and saving. The rules live
// in src/core.js, levels in src/levels.js; src/render.js draws them.
//
// Saves under "lasso.v1" in localStorage: the highest level open, each level's stars, the level in
// progress, the daily, and the switches.
import { CONFIG, levelTier } from "./src/config.js";
import { Game, extendPath, loopStart, COLS } from "./src/core.js";
import { makeLevel, dailyLevel } from "./src/levels.js";
import { Renderer, drawDot, drawFly, PALETTE } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const stars = (n) => [0, 1, 2].map((i) => STAR.replace("{c}", i < n ? "on" : "")).join("");

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "lasso.v1";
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
let path = [], pid = null, lastPt = null;
let flying = 0;                // caught fireflies on their way to the HUD
let session = 0, raf = 0, idleTimer = 0, toastTimer = 0;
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
  path = []; pid = null; flying = 0;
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
  buildGoals(); updateHud();
  if (k === "level" && n === 1 && !save.tips.t1) { save.tips.t1 = 1; writeSave(); toast(_t("tip.1"), 5000); }
  else if (game.goalFlies && !save.tips.t2) { save.tips.t2 = 1; writeSave(); toast(_t("tip.2"), 5500); }
  redraw();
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

// ---- Drawing a line -----------------------------------------------------------------------------------------
const canAct = () => state === "play" && game && game.status === "play";
/** Play a path (dot indices) as a move. */
function play(p) {
  if (!canAct() || !game.move(p)) return false;
  drain();
  return true;
}
function setPath(np) {
  if (np === path) return;
  const grew = np.length > path.length;
  const closed = loopStart(np) >= 0 && loopStart(path) < 0;
  path = np; R.path = path;
  if (closed) { sound.play({ type: "loop", n: path.length - 1 }); haptic(25); }
  else if (grew) { sound.play({ type: "link", n: path.length - 1 }); haptic(6); }
  else sound.play({ type: "unlink", n: path.length });
}
/** The finger moved to (x, y): every dot it passed over since the last point joins (or leaves) the line. */
function trace(x, y) {
  const [x0, y0] = lastPt || [x, y];
  const steps = Math.max(1, Math.ceil(Math.hypot(x - x0, y - y0) / (R.cell * 0.25)));
  for (let s = 1; s <= steps; s++) {
    const px = x0 + ((x - x0) * s) / steps, py = y0 + ((y - y0) * s) / steps;
    const i = R.hit(px, py);
    if (i < 0) continue;
    const np = extendPath(game.cells, path, i);
    if (np) setPath(np);
  }
  lastPt = [x, y];
}
const cv = $("cv");
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || pid !== null || R.falling(now())) return;
  const i = R.hit(e.clientX, e.clientY, 0.5);
  if (i < 0) return;
  pid = e.pointerId;
  cv.setPointerCapture?.(e.pointerId);
  path = []; lastPt = [e.clientX, e.clientY];
  setPath([i]);
  R.finger = [e.clientX, e.clientY];
  redraw();
});
cv.addEventListener("pointermove", (e) => {
  if (e.pointerId !== pid || !canAct()) return;
  trace(e.clientX, e.clientY);
  R.finger = [e.clientX, e.clientY];
  redraw();
});
function endLine(e, cancel) {
  if (e.pointerId !== pid) return;
  pid = null; lastPt = null;
  const p = path;
  path = []; R.path = []; R.finger = null;
  if (!cancel && p.length >= 2) play(p);
  redraw();
}
cv.addEventListener("pointerup", (e) => endLine(e, false));
cv.addEventListener("pointercancel", (e) => endLine(e, true));
addEventListener("keydown", (e) => {
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") start("level", save.level);
});

// ---- Events from the game -----------------------------------------------------------------------------------
function drain() {
  const t = now(), ev = game.events.slice();
  game.events.length = 0;
  R.onEvents(ev, t);
  const id = session;
  let end = 0.6;
  for (const e of ev) {
    if (e.type === "clear") {
      sound.play({ type: "clear", n: e.cells.length, loop: !!e.loop });
      haptic(e.loop ? 40 : 15);
      flying += e.caught.length;
      if (e.caught.length) end = Math.max(end, 0.3 + CONFIG.anim.flyCatch + e.caught.length * 0.08);
    }
    if (e.type === "drift" && e.hops.some((h) => h.lit)) {
      later(0.5, id, () => sound.play({ type: "drift" }));
      if (!save.tips.fly) { save.tips.fly = 1; writeSave(); later(0.9, id, () => toast(_t("tip.fly"), 4200)); }
    }
    if (e.type === "shuffle") later(0.8, id, () => { sound.play(e); toast(_t("toast.shuffle")); });
    if (e.type === "won" || e.type === "lost") later(end + 0.5, id, finish);
  }
  keep();
  updateHud();
  kick();
}
function later(sec, id, fn) { setTimeout(() => { if (id === session) fn(); }, sec * 1000); }
R.onFlyArrive = () => {
  flying = Math.max(0, flying - 1);
  sound.play({ type: "fly" }); haptic(8);
  updateHud();
  const el = document.querySelector('.goal[data-t="flies"]');
  if (el) { el.classList.remove("bump"); void el.offsetWidth; el.classList.add("bump"); }
};
R.flyTarget = () => {
  const el = document.querySelector('.goal[data-t="flies"] canvas');
  if (!el) return null;
  const r = el.getBoundingClientRect();
  return [r.left + r.width / 2, r.top + r.height / 2];
};

// ---- HUD ----------------------------------------------------------------------------------------------------
function icon(t, size) {
  const c = document.createElement("canvas"), d = Math.min(2, devicePixelRatio || 1);
  c.width = c.height = Math.round(size * d);
  c.style.width = c.style.height = size + "px";
  const x = c.getContext("2d");
  x.scale(d, d);
  if (t === "flies") drawFly(x, size / 2, size / 2 - size * 0.08, size * 0.62, 1);
  else drawDot(x, size / 2, size / 2, size * 0.36, PALETTE[t]);
  return c;
}
function buildGoals() {
  const box = $("goals");
  box.replaceChildren();
  if (!game) return;
  const kinds = [];
  for (let c = 1; c <= CONFIG.maxColours; c++) if (game.goal[c]) kinds.push(c);
  if (game.goalFlies) kinds.push("flies");
  for (const t of kinds) {
    const el = document.createElement("span");
    el.className = "goal"; el.dataset.t = t;
    el.append(icon(t, innerWidth < 380 ? 24 : 30), Object.assign(document.createElement("b"), { className: "left" }));
    box.append(el);
  }
}
const leftOf = (t) => (t === "flies" ? Math.min(game.goalFlies, game.left("flies") + flying) : game.left(+t));
function leftList() {
  const parts = [];
  for (const el of $("goals").children) { const t = el.dataset.t, n = leftOf(t); if (n) parts.push(n + " " + _t(t === "flies" ? "flies" : "col." + t)); }
  return parts.join(", ");
}
function onCourse() {
  const par = game.level.par, two = par + Math.ceil((game.limit - par) / 2);
  return game.moves <= par ? 3 : game.moves <= two ? 2 : 1;
}
function updateHud() {
  if (!game) return;
  $("hudMoves").textContent = game.movesLeft;
  $("hudMoves").parentElement.classList.toggle("low", game.movesLeft <= 3);
  $("hudLevel").textContent = kind === "daily" ? _t("daily") : _t("level", { n: levelN });
  for (const el of $("goals").children) {
    const n = leftOf(el.dataset.t);
    el.classList.toggle("done", n === 0);
    el.querySelector(".left").innerHTML = n === 0 ? CHECK : String(n);
  }
  $("goals").setAttribute("aria-label", _t("hud.goals", { list: leftList() }));
  const st = onCourse();
  $("hudStars").innerHTML = stars(st);
  $("hudStars").setAttribute("aria-label", _t("hud.stars", { n: game.moves, s: st }));
}
function toast(text, ms = 1800) {
  const el = $("toast");
  el.textContent = text;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}

// ---- Frame loop: while something moves, and slowly while fireflies glow -------------------------------------
function frame(ts) {
  raf = 0;
  const t = ts / 1000;
  R.draw(t);
  if (R.busy(t)) raf = requestAnimationFrame(frame);
  else if (state === "play" && game && game.fliesOnBoard() && !document.hidden) {
    clearTimeout(idleTimer);
    idleTimer = setTimeout(kick, 42); // about 24 frames a second for the glow
  }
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
  R.top = Math.round($("hud").getBoundingClientRect().bottom);
  R.bottom = 24;
  R.resize();
}

function finish() {
  if (!game || state === "over") return;
  session++;
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  const main = $("resultMain"), alt = $("resultAlt");
  $("resultStars").innerHTML = ""; $("resultNote").textContent = "";
  const won = game.status === "won", st = game.stars();
  if (kind === "level") {
    save.lvRun = null;
    $("resultEyebrow").textContent = _t("level", { n: levelN }) + " · " + _t("tier." + levelTier(levelN));
    if (won) {
      save.stars[levelN] = Math.max(save.stars[levelN] || 0, st);
      save.level = Math.max(save.level, levelN + 1);
      $("resultStars").innerHTML = stars(st);
      $("resultTitle").textContent = st === 3 ? _t("res.perfect") : _t("res.won");
      $("resultText").textContent = _t("res.wonText", { n: game.moves, par: game.level.par });
      if (st < 3) $("resultNote").textContent = _t("res.parHint", { par: game.level.par });
      main.textContent = _t("res.next"); main.onclick = () => start("level", levelN + 1);
      alt.textContent = _t("menu"); alt.onclick = toMenu;
    } else {
      $("resultTitle").textContent = _t("res.over");
      $("resultText").textContent = _t("res.lostText", { list: leftList() });
      main.textContent = _t("res.retry"); main.onclick = again;
      alt.textContent = _t("menu"); alt.onclick = toMenu;
    }
  } else {
    const d = save.daily, date = today();
    if (won) {
      const prev = d.date === date ? d.stars : 0;
      if (!prev) { d.streak = d.last === yesterday() ? d.streak + 1 : 1; d.last = date; }
      d.date = date; d.stars = Math.max(prev, st);
    }
    d.run = null;
    $("resultEyebrow").textContent = _t("daily") + (d.streak && d.last === date ? " · " + _t("daily.streak", { n: d.streak }) : "");
    $("resultStars").innerHTML = won ? stars(st) : "";
    $("resultTitle").textContent = won ? _t("res.dailyWon") : _t("res.over");
    $("resultText").textContent = won ? _t("res.wonText", { n: game.moves, par: game.level.par }) : _t("res.lostText", { list: leftList() });
    main.textContent = _t("menu"); main.onclick = toMenu;
    alt.textContent = _t("again"); alt.onclick = again;
  }
  writeSave();
  sound.play({ type: won ? "won" : "lost" });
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
  title: () => (state === "pause" ? _t("paused") : "Lasso"),
  onOpen: () => { if (state === "play") setState("pause"); },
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
  keep();
  path = []; R.path = []; R.finger = null; pid = null;
  refreshMenu();
  setState("menu");
  showBehind();
}
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
/** Behind the menu: a quiet board with a few fireflies. */
function showBehind() {
  game = new Game(makeLevel(6));
  kind = "level";
  layout();
  R.setGame(game);
  redraw();
}

document.addEventListener("visibilitychange", () => { if (document.hidden) { keep(); if (state === "play") setState("pause"); } else kick(); });
addEventListener("resize", () => { if (!game) return; layout(); redraw(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); redraw(); });

// ---- Start: the menu over a board ---------------------------------------------------------------------------
refreshMenu();
setState("menu");
showBehind();

window.Lasso = {
  get state() { return state; }, get game() { return game; }, get kind() { return kind; }, get level() { return levelN; },
  get busy() { return R.busy(now()); }, get path() { return path.slice(); },
  start, again, toMenu, finish, play,
  get save() { return save; },
  /** Page point of dot i (row r, column c is r * COLS + c), for the tests. */
  dotPoint: (i) => R.cellCenter(i), COLS,
  /** Show the game as it is now (after a test changed it directly). */
  refresh() { game.events.length = 0; flying = 0; buildGoals(); updateHud(); redraw(); },
};
