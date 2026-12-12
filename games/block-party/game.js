// Block Party: the app shell. Dragging pieces onto the board, the HUD (score, or the gems still to find),
// help (undo, swap, bomb) with coins, the lobby (daily, Classic and Gems, the level grid), the result
// screen, sound and saving. The rules live in src/core.js, gem levels in src/levels.js; src/render.js
// draws them; economy.js holds every price (docs/ECONOMY.md).
//
// Saves under "block-party.v1" in localStorage: the mode, coins, the classic best and run in progress,
// how far classic has paid, gem levels' stars and the level in progress, the daily, and the switches.
import { CONFIG, classicTier, levelTier, milestonesUpTo, nextMilestone } from "./src/config.js";
import { Board, runSeed } from "./src/core.js";
import { makeLevel, dailyLevel } from "./src/levels.js";
import { Renderer, drawGem, drawBlock, PALETTE } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const MODES = ["classic", "gems"];
const COIN = '<i class="coin" aria-hidden="true"></i>';
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "block-party.v1";
function loadSave() {
  const fresh = {
    mode: "classic", coins: ECO.start, sound: true, haptics: true,
    best: 0, paidScore: 0, run: null,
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
let mode = MODES.includes(save.mode) ? save.mode : "classic";
let kind = "classic";          // classic | level | daily
let levelN = 1;
let game = null;
let used = {}, helped = false, earned = 0;
let drag = null, bombArmed = false, pid = null;
let flying = [0, 0, 0, 0, 0];  // gems on their way to the HUD, per type
let session = 0, raf = 0, toastTimer = 0;
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
R.labels = { combo: (n) => _t("fx.combo", { n }), praise: (n) => _t(n >= 3 ? "fx.amazing" : "fx.great"), perfect: _t("fx.perfect") };
const now = () => performance.now() / 1000;
const fmt = (n) => Number(n).toLocaleString(I18n.lang);
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const today = () => dateStr(new Date());
const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dateStr(d); };
const tier = () => (kind === "daily" ? "hard" : kind === "level" ? levelTier(levelN) : classicTier(game ? game.score : 0));

// ---- Starting, resuming and keeping a game ------------------------------------------------------------------
function start(k, n = levelN, fresh = false) {
  sound.unlock();
  session++;
  kind = k; levelN = n;
  mode = k === "classic" ? "classic" : "gems";
  drag = null; bombArmed = false; pid = null; flying = [0, 0, 0, 0, 0];
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  let kept = null, make;
  if (k === "classic") { kept = save.run; make = (seed) => new Board({ mode: "classic", seed }); }
  else if (k === "level") { kept = save.lvRun && save.lvRun.n === n ? save.lvRun : null; const L = makeLevel(n); make = () => new Board({ level: L }); }
  else { kept = save.daily.run && save.daily.run.date === today() ? save.daily.run : null; const L = dailyLevel(today()); make = () => new Board({ level: L }); }
  game = null;
  if (kept && !fresh) {
    try { game = make(kept.g.seed).load(kept.g); used = kept.used || {}; helped = !!kept.helped; earned = kept.earned || 0; } catch (e) { game = null; }
  }
  if (!game || game.status === "won" || game.status === "lost") { game = make(runSeed()); used = {}; helped = false; earned = 0; }
  document.body.dataset.mode = mode;
  setState("play");
  layout();
  R.setGame(game);
  R.fx.push({ kind: "deal", slots: [0, 1, 2], t0: now(), dur: CONFIG.anim.deal + 0.2 });
  keep();
  buildGoals(); updateHud(); updateTools();
  const tip = k === "classic" ? "classic" : "gems";
  if (!save.tips[tip]) { save.tips[tip] = 1; writeSave(); toast(_t("tip." + tip), 4200); }
  redraw();
}
function again() { start(kind, levelN, true); }
/** Store the game in progress, so leaving the page or the app never loses it. */
function keep() {
  if (!game || (state !== "play" && state !== "pause")) return;
  const live = game.status === "play" || game.status === "stuck";
  const rec = live ? { g: game.toJSON(), used, helped, earned } : null;
  if (kind === "classic") save.run = rec;
  else if (kind === "level") save.lvRun = rec ? { ...rec, n: levelN } : null;
  else save.daily.run = rec ? { ...rec, date: today() } : null;
  writeSave();
}

// ---- Playing ------------------------------------------------------------------------------------------------
const canAct = () => state === "play" && game && (game.status === "play" || game.status === "stuck");
function place(t, r, c) {
  if (!canAct() || !game.canPlace(t, r, c)) return false;
  game.place(t, r, c);
  drain();
  return true;
}
function nope() { sound.play({ type: "nope" }); haptic(20); R.shake(now()); redraw(); }

const cv = $("cv");
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || pid !== null) return;
  const h = R.hit(e.clientX, e.clientY);
  if (bombArmed) {
    if (h.cell) doBomb(h.cell[0], h.cell[1]);
    else { bombArmed = false; syncTools(); }
    return;
  }
  if (h.tray == null || !game.tray[h.tray] || game.status !== "play") return;
  pid = e.pointerId;
  cv.setPointerCapture?.(e.pointerId);
  drag = { t: h.tray, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: now(), moved: false };
  R.drag = drag;
  sound.play({ type: "pick" }); haptic(8);
  redraw();
});
cv.addEventListener("pointermove", (e) => {
  if (!drag || e.pointerId !== pid) return;
  drag.x = e.clientX; drag.y = e.clientY;
  if (Math.hypot(drag.x - drag.x0, drag.y - drag.y0) > 8) drag.moved = true;
  redraw();
});
function endDrag(e, cancel) {
  if (!drag || e.pointerId !== pid) return;
  pid = null;
  const d = drag;
  drag = null; R.drag = null;
  const p = game.tray[d.t];
  if (!cancel && p) {
    const [r, c] = R.dropCell(p, d.x, d.y);
    if (game.canPlace(d.t, r, c)) { place(d.t, r, c); return; }
    if (d.moved) R.flyBack(d.t, d.x, d.y - R.lift(p), now());
  }
  redraw();
}
cv.addEventListener("pointerup", (e) => endDrag(e, false));
cv.addEventListener("pointercancel", (e) => endDrag(e, true));
addEventListener("keydown", (e) => {
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") { start(mode === "classic" ? "classic" : "level", save.level); return; }
  if (state !== "play" || !game) return;
  if (e.key === "z" || e.key === "Z" || e.key === "u" || e.key === "U") helpUndo();
  else if (e.key === "s" || e.key === "S") helpSwap();
  else if (e.key === "b" || e.key === "B") helpBomb();
  else if (e.key === "Escape" && bombArmed) { bombArmed = false; syncTools(); }
});

// ---- Events from the game -----------------------------------------------------------------------------------
function drain() {
  const t = now(), ev = game.events.slice();
  game.events.length = 0;
  R.onEvents(ev, t);
  const A = CONFIG.anim, id = session;
  let end = 0;
  for (const e of ev) {
    if (e.type === "place") { sound.play(e); haptic(10); }
    if (e.type === "clear" || e.type === "bomb") {
      for (const cl of e.cells) if (cl.g) flying[cl.g]++;
      if (e.type === "clear") later(A.place * 0.6, id, () => { sound.play(e); haptic(e.lines > 1 ? 35 : 20); });
      else { sound.play(e); haptic(40); }
      end = Math.max(end, A.clear + A.stagger * e.cells.length + (e.cells.some((c) => c.g) ? A.gemFly + 0.3 : 0));
    }
    if (e.type === "perfect") later(A.place + 0.3, id, () => sound.play(e));
    if (e.type === "deal") later(0.12, id, () => sound.play(e));
    if (e.type === "undo") sound.play(e);
    if (e.type === "stuck") later(end + 0.3, id, () => { sound.play(e); updateTools(); });
    if (e.type === "won" || e.type === "lost") later(end + 0.6, id, finish);
  }
  if (kind === "classic") payMilestones();
  keep();
  updateHud(); updateTools();
  kick();
}
function later(sec, id, fn) { if (sec <= 0.01) fn(); else setTimeout(() => { if (id === session) fn(); }, sec * 1000); }
R.onGemArrive = (type) => {
  flying[type] = Math.max(0, flying[type] - 1);
  sound.play({ type: "gem" }); haptic(6);
  updateHud();
  const el = document.querySelector(`.goal[data-t="${type}"]`);
  if (el) { el.classList.remove("bump"); void el.offsetWidth; el.classList.add("bump"); }
};
R.gemTarget = (type) => {
  const el = document.querySelector(`.goal[data-t="${type}"] canvas`);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  return [r.left + r.width / 2, r.top + r.height / 2];
};

// ---- Coins --------------------------------------------------------------------------------------------------
/** Classic: a score reached for the first time ever pays like a level of its tier. */
function payMilestones() {
  let pay = 0, last = 0;
  for (const [s, tr] of milestonesUpTo(game.score)) if (s > save.paidScore) { pay += ECO.reward(tr); last = s; }
  if (!pay) return;
  save.paidScore = last; save.coins += pay; earned += pay;
  writeSave();
  const id = session;
  later(0.7, id, () => { sound.play({ type: "coins" }); toast(_t("toast.milestone", { s: fmt(last), c: pay }), 2200, true); });
}
function spend(cost) { save.coins -= cost; writeSave(); updateTools(); }
function poor(cost) { sound.play({ type: "nope" }); toast(_t("toast.poor", { cost, have: save.coins })); }

// ---- Help ---------------------------------------------------------------------------------------------------
const price = (item) => ECO.price(item, tier(), used[item] || 0);
function pay(item) {
  const cost = price(item);
  if (save.coins < cost) { poor(cost); return false; }
  spend(cost); used[item] = (used[item] || 0) + 1; helped = true;
  return true;
}
function helpUndo() {
  if (!canAct()) return;
  if (!game.canUndo()) { toast(_t("toast.noUndo")); return; }
  if (!pay("undo")) return;
  bombArmed = false; flying = [0, 0, 0, 0, 0];
  game.undo();
  drain();
}
function helpSwap() {
  if (!canAct() || !game.canSwap()) return;
  if (!pay("swap")) return;
  bombArmed = false;
  game.swap();
  drain();
}
function helpBomb() {
  if (!canAct()) return;
  if (bombArmed) { bombArmed = false; syncTools(); return; }
  if (!game.canBomb()) { toast(_t("toast.noBomb")); return; }
  const cost = price("bomb");
  if (save.coins < cost) { poor(cost); return; }
  bombArmed = true;
  toast(_t("toast.bombPick"), 2400);
  syncTools();
}
function doBomb(r, c) {
  bombArmed = false;
  const cost = price("bomb");
  if (save.coins < cost) { poor(cost); syncTools(); return; }
  if (!game.bomb(r, c)) { nope(); syncTools(); return; }
  spend(cost); used.bomb = (used.bomb || 0) + 1; helped = true;
  drain(); syncTools();
}
$("undoBtn").addEventListener("click", () => { sound.unlock(); helpUndo(); });
$("swapBtn").addEventListener("click", () => { sound.unlock(); helpSwap(); });
$("bombBtn").addEventListener("click", () => { sound.unlock(); helpBomb(); });
$("endBtn").addEventListener("click", () => { if (game && game.status === "stuck") { game.end(); drain(); } });

// ---- HUD and tools ------------------------------------------------------------------------------------------
function gemCanvas(type, size) {
  const c = document.createElement("canvas"), d = Math.min(2, devicePixelRatio || 1);
  c.width = c.height = Math.round(size * d);
  c.style.width = c.style.height = size + "px";
  const x = c.getContext("2d");
  x.scale(d, d);
  drawGem(x, size / 2, size / 2, size * 0.86, type);
  return c;
}
function buildGoals() {
  const box = $("goals");
  box.replaceChildren();
  if (!game || !game.goal) return;
  game.goal.forEach((g, type) => {
    if (!g) return;
    const el = document.createElement("span");
    el.className = "goal"; el.dataset.t = type;
    el.append(gemCanvas(type, 34), Object.assign(document.createElement("b"), { className: "left" }));
    box.append(el);
  });
}
const remaining = (type) => Math.max(0, game.goal[type] - (game.got[type] - flying[type]));
function updateHud() {
  if (!game) return;
  $("hudScore").textContent = fmt(game.score);
  $("hudBest").textContent = fmt(Math.max(save.best, kind === "classic" ? game.score : 0));
  if (game.goal) {
    $("hudLevel").textContent = kind === "daily" ? _t("daily") : _t("level", { n: levelN });
    const parts = [];
    for (const el of $("goals").children) {
      const type = +el.dataset.t, left = remaining(type);
      el.classList.toggle("done", left === 0);
      el.querySelector(".left").innerHTML = left === 0 ? CHECK : String(left);
      parts.push(_t("gem." + type) + " " + left);
    }
    $("goals").setAttribute("aria-label", _t("hud.goals", { list: parts.join(", ") }));
    const two = Math.round(game.par * CONFIG.levels.twoStar);
    const st = game.placed <= game.par ? 3 : game.placed <= two ? 2 : 1;
    const limit = st === 3 ? game.par : st === 2 ? two : null;
    $("hudPieces").innerHTML = `<span class="mini">${[0, 1, 2].map((i) => STAR.replace("{c}", i < st ? "on" : "")).join("")}</span>` +
      `<b>${game.placed}</b>${limit ? "<small>/" + limit + "</small>" : ""}`;
    $("hudPieces").setAttribute("aria-label", _t("hud.pieces", { n: game.placed, s: st }));
  }
}
function updateTools() {
  const on = !!game && state !== "menu";
  $("tools").hidden = !on;
  $("stuck").hidden = !(on && state === "play" && game.status === "stuck" && !R.busy(now()));
  if (!on) return;
  const uc = price("undo"), sc = price("swap"), bc = price("bomb");
  $("undoCost").innerHTML = COIN + uc;
  $("swapCost").innerHTML = COIN + sc;
  $("bombCost").innerHTML = COIN + bc;
  $("coinCount").textContent = fmt(save.coins);
  $("undoBtn").disabled = !game.canUndo() || !canAct();
  $("swapBtn").disabled = !game.canSwap() || !canAct();
  $("bombBtn").disabled = !game.canBomb() || !canAct();
  $("undoBtn").classList.toggle("short", save.coins < uc);
  $("swapBtn").classList.toggle("short", save.coins < sc);
  $("bombBtn").classList.toggle("short", save.coins < bc);
  $("undoBtn").setAttribute("aria-label", _t("help.undo.what") + " · " + uc);
  $("swapBtn").setAttribute("aria-label", _t("help.swap.what") + " · " + sc);
  $("bombBtn").setAttribute("aria-label", _t("help.bomb.what") + " · " + bc);
  syncTools();
}
function syncTools() {
  R.bombArmed = bombArmed;
  $("bombBtn").classList.toggle("on", bombArmed);
  $("bombBtn").setAttribute("aria-pressed", String(bombArmed));
  kick();
}

function toast(text, ms = 1800, big = false) {
  const el = $("toast");
  el.innerHTML = text;
  el.classList.toggle("big", big);
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}

// ---- Frame loop: only while something moves -----------------------------------------------------------------
let wasBusy = false;
function frame(ts) {
  raf = 0;
  const t = ts / 1000;
  R.draw(t);
  const busy = R.busy(t);
  if (busy) raf = requestAnimationFrame(frame);
  else if (wasBusy) updateTools();
  wasBusy = busy;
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
  updateTools();
  if (s === "play") kick();
}
function layout() {
  R.top = Math.round($("hud").getBoundingClientRect().bottom);
  const tools = $("tools").getBoundingClientRect();
  R.bottom = tools.height ? Math.round(window.innerHeight - tools.top) : 96;
  R.resize();
}

function finish() {
  if (!game || state === "over") return;
  session++;
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  bombArmed = false; R.bombArmed = false;
  const main = $("resultMain"), alt = $("resultAlt");
  $("resultStars").innerHTML = ""; $("resultCoins").innerHTML = ""; $("resultNote").textContent = ""; $("resultScore").textContent = "";
  const won = game.status === "won";
  if (kind === "classic") {
    const newBest = game.score > save.best;
    save.best = Math.max(save.best, game.score);
    save.run = null;
    writeSave();
    $("resultEyebrow").textContent = _t("m.classic");
    $("resultTitle").textContent = _t("res.over");
    $("resultScore").textContent = fmt(game.score);
    $("resultText").textContent = _t("res.classicText", { n: game.placed });
    $("resultNote").textContent = newBest ? _t("res.newBest") : _t("res.best", { n: fmt(save.best) });
    if (earned) $("resultCoins").innerHTML = COIN + "+" + earned;
    main.textContent = _t("res.newGame"); main.onclick = again;
    alt.textContent = _t("menu"); alt.onclick = toMenu;
  } else if (kind === "level") {
    save.lvRun = null;
    $("resultEyebrow").textContent = _t("level", { n: levelN });
    if (won) {
      const stars = Economy.helped(game.stars(), helped), prev = save.stars[levelN] || 0;
      const got = ECO.levelPay(levelTier(levelN), stars, prev);
      save.stars[levelN] = Math.max(prev, stars);
      save.level = Math.max(save.level, levelN + 1);
      save.coins += got;
      $("resultStars").innerHTML = [0, 1, 2].map((i) => STAR.replace("{c}", i < stars ? "on" : "")).join("");
      $("resultTitle").textContent = stars === 3 ? _t("res.perfect") : _t("res.won");
      $("resultText").textContent = _t("res.wonText", { n: game.placed, par: game.par });
      if (got) $("resultCoins").innerHTML = COIN + "+" + got;
      $("resultNote").textContent = helped ? _t("res.helped") : stars < 3 ? _t("res.parHint", { par: game.par }) : "";
      main.textContent = _t("res.next"); main.onclick = () => start("level", levelN + 1);
      alt.textContent = _t("menu"); alt.onclick = toMenu;
    } else {
      $("resultTitle").textContent = _t("res.over");
      $("resultText").textContent = _t("res.lostText");
      main.textContent = _t("res.retry"); main.onclick = again;
      alt.textContent = _t("menu"); alt.onclick = toMenu;
    }
    writeSave();
  } else {
    const d = save.daily, date = today();
    const stars = won ? Economy.helped(game.stars(), helped) : 0;
    let got = 0;
    if (stars) {
      const prev = d.date === date ? d.stars : 0;
      const streak = prev ? d.streak : d.last === yesterday() ? d.streak + 1 : 1;
      got = ECO.dailyPay("hard", stars, prev, streak);
      if (!prev) { d.streak = streak; d.last = date; }
      d.date = date; d.stars = Math.max(prev, stars);
      save.coins += got;
    }
    d.run = null;
    writeSave();
    $("resultEyebrow").textContent = _t("daily") + (d.streak && d.last === date ? " · " + _t("daily.streak", { n: d.streak }) : "");
    $("resultStars").innerHTML = [0, 1, 2].map((i) => STAR.replace("{c}", i < stars ? "on" : "")).join("");
    $("resultTitle").textContent = won ? _t("res.dailyWon") : _t("res.over");
    $("resultText").textContent = won ? _t("res.wonText", { n: game.placed, par: game.par }) : _t("res.lostText");
    if (got) $("resultCoins").innerHTML = COIN + "+" + got;
    $("resultNote").textContent = helped && stars ? _t("res.helped") : "";
    main.textContent = _t("menu"); main.onclick = toMenu;
    alt.textContent = _t("again"); alt.onclick = again;
  }
  sound.play({ type: won ? "won" : "lost" });
  setState("over");
  main.focus({ preventScroll: true, focusVisible: false });
}

// ---- The lobby ----------------------------------------------------------------------------------------------
function iconFor(m) {
  const c = document.createElement("canvas"), d = 2, s = 24;
  c.width = c.height = s * d;
  const x = c.getContext("2d");
  x.scale(d, d);
  if (m === "classic") { drawBlock(x, 2, 2, 9.5, PALETTE[1]); drawBlock(x, 12.5, 2, 9.5, PALETTE[3]); drawBlock(x, 12.5, 12.5, 9.5, PALETTE[5]); drawBlock(x, 2, 12.5, 9.5, PALETTE[7]); }
  else { drawGem(x, 8, 9, 11, 1); drawGem(x, 17, 9, 11, 2); drawGem(x, 12.5, 17, 11, 3); }
  return `<img src="${c.toDataURL()}" width="24" height="24" alt="" aria-hidden="true">`;
}
const ICON = {
  daily: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M12 12.5l1 2 2.2.3-1.6 1.5.4 2.2-2-1-2 1 .4-2.2-1.6-1.5 2.2-.3z" fill="currentColor" stroke="none"/></svg>',
};
function refreshMenu() {
  const d = save.daily, date = today(), doneToday = d.date === date && d.stars > 0;
  const going = d.run && d.run.date === date;
  const items = [
    GameLobby.daily({
      eyebrow: _t("daily"), title: _t("daily.title"),
      meta: doneToday ? _t("daily.done", { s: d.stars }) : going ? _t("daily.going") : d.streak && d.last === yesterday() ? _t("daily.keep", { n: d.streak }) : _t("daily.note"),
      icon: ICON.daily, done: doneToday, label: going ? _t("resume") : doneToday ? _t("again") : _t("play"), onClick: () => start("daily"),
    }),
    GameLobby.choice({
      label: _t("mode"), value: mode,
      options: MODES.map((m) => ({ value: m, label: _t("m." + m), note: _t("m." + m + ".note"), icon: iconFor(m) })),
      onChoose: (m) => { mode = save.mode = m; writeSave(); refreshMenu(); },
    }),
  ];
  if (mode === "classic") {
    const run = save.run;
    const stats = [[fmt(save.best), _t("st.best")], [fmt(nextMilestone(save.paidScore)), _t("st.next")], [fmt(save.coins), _t("st.coins")]];
    items.push(run ? GameLobby.play({
      eyebrow: _t("m.classic"), title: _t("play.resume", { n: fmt(run.g.now.score) }), text: _t("play.resumeText"),
      action: { label: _t("resume"), onClick: () => start("classic") },
      more: [{ label: _t("res.newGame"), onClick: () => start("classic", 1, true) }], stats,
    }) : GameLobby.play({
      eyebrow: _t("m.classic"), title: _t("play.classic"), text: _t("play.classicText"),
      action: { label: _t("play"), onClick: () => start("classic") }, stats,
    }));
  } else {
    const cleared = Object.keys(save.stars).length;
    let total = 0;
    for (const k in save.stars) total += save.stars[k];
    const run = save.lvRun, n = run ? run.n : Math.max(1, save.level);
    items.push(GameLobby.play({
      eyebrow: _t("m.gems") + " · " + _t("tier." + levelTier(n)), title: _t("level", { n }),
      text: run ? _t("play.lvResume") : _t("play.gemsText"),
      action: { label: run ? _t("resume") : _t("play"), onClick: () => start("level", n) },
      more: run ? [{ label: _t("res.retry"), onClick: () => start("level", n, true) }] : [],
      stats: [[cleared, _t("lobby.cleared")], [total, _t("lobby.stars")], [fmt(save.coins), _t("st.coins")]],
    }));
    items.push(GameLobby.levels({
      last: save.level, next: save.level, stars: (k) => save.stars[k] || 0,
      onPick: (k) => start("level", k, !(save.lvRun && save.lvRun.n === k)),
    }));
  }
  $("lobby").replaceChildren(...items);
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Block Party"),
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => {
    const inGame = state === "pause";
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && { icon: "restart", label: kind === "classic" ? _t("res.newGame") : _t("restartLevel"), onSelect() { again(); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
      { icon: "info", label: _t("m.gems"), html: "<ul class=\"how\">" + [1, 2, 3].map((n) => "<li>" + _t("how.gems." + n) + "</li>").join("") + "</ul>" },
      { icon: "shop", label: _t("coins"), html: "<p>" + _t("coins.how") + "</p>" },
      state === "menu" && GameNav.language(),
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function toMenu() {
  session++;
  keep();
  drag = null; R.drag = null; bombArmed = false; R.bombArmed = false; pid = null;
  refreshMenu();
  setState("menu");
  showBehind();
}
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
/** Behind the menu: a quiet board. */
function showBehind() {
  game = new Board({ level: makeLevel(3) });
  kind = "level";
  layout();
  R.setGame(game);
  redraw();
}

document.addEventListener("visibilitychange", () => { if (document.hidden) { keep(); if (state === "play") setState("pause"); } });
addEventListener("resize", () => { if (!game) return; layout(); redraw(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); redraw(); });

// ---- Start: the menu over a board ---------------------------------------------------------------------------
refreshMenu();
setState("menu");
showBehind();

window.BlockParty = {
  get state() { return state; }, get game() { return game; }, get kind() { return kind; }, get level() { return levelN; },
  get busy() { return R.busy(now()); }, get bombArmed() { return bombArmed; },
  start, again, toMenu, finish, place, helpUndo, helpSwap, helpBomb, doBomb,
  get coins() { return save.coins; }, set coins(n) { save.coins = n; writeSave(); updateTools(); },
  get save() { return save; },
  /** Page points for the tests: where to press a tray piece, and where to let go to drop it on (r, c). */
  trayPoint: (k) => R.trayPoint(k), fingerFor: (k, r, c) => R.fingerFor(game.tray[k], r, c), cellCenter: (r, c) => R.cellCenter(r, c),
  /** Show the game as it is now (after a test changed it directly). */
  refresh() { game.events.length = 0; flying = [0, 0, 0, 0, 0]; buildGoals(); updateHud(); updateTools(); redraw(); },
  get renderer() { return R; },
};
