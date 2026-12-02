// Tenfold: the app shell. Input for both variants, the HUD with the next targets, help (undo and clear),
// sparks, the lobby, the result screen, sound and saving. The rules live in src/core.js (shared),
// src/chips.js and src/hive.js; src/render.js draws them; economy.js holds every price (docs/ECONOMY.md).
//
// Saves under "tenfold.v1" in localStorage: the chosen variant, sparks, the best run per variant, how far
// each variant has paid, the run in progress per variant (so a run can be left and picked up again), the
// daily per variant, and the sound switches.
import { CONFIG, tierOf } from "./src/config.js";
import { Chips } from "./src/chips.js";
import { Hive } from "./src/hive.js";
import { runSeed, dailySeed, topRun } from "./src/core.js";
import { Renderer, colourOf } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const VARIANTS = ["chips", "hive"];
const SPARK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 2L5 13.5h6L9.5 22 19 10h-6.2z" fill="currentColor"/></svg>';
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="currentColor"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>';
const FLAG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 21V4M6 4h11l-2 3.5L17 11H6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/></svg>';

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "tenfold.v1";
function loadSave() {
  const per = (f) => ({ chips: f(), hive: f() });
  const fresh = {
    variant: "chips", sparks: ECO.start, sound: true, haptics: true,
    best: per(() => ({ high: 0, score: 0 })),
    paid: per(() => CONFIG.startHigh),
    runs: per(() => null),
    daily: per(() => ({ date: "", stars: 0, streak: 0, last: "", run: null })),
    tips: {},
  };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s) for (const k in fresh) {
      if (!(k in s)) continue;
      if (fresh[k] && typeof fresh[k] === "object" && "chips" in fresh[k]) for (const v of VARIANTS) { if (s[k] && v in s[k]) fresh[k][v] = s[k][v] && typeof s[k][v] === "object" && !Array.isArray(s[k][v]) && fresh[k][v] ? Object.assign(fresh[k][v], s[k][v]) : s[k][v]; }
      else fresh[k] = typeof fresh[k] === "object" ? Object.assign(fresh[k], s[k]) : s[k];
    }
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | play | pause | over
let variant = VARIANTS.includes(save.variant) ? save.variant : "chips";
let kind = "run";              // run | daily
let game = null;
let used = {}, helped = false, earned = 0;
let sel = -1, selTray = -1, clearArmed = false, drag = null;
let session = 0, raf = 0, toastTimer = 0;
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
const now = () => performance.now() / 1000;
const fmt = (n) => Number(n).toLocaleString(I18n.lang);
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const today = () => dateStr(new Date());
const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dateStr(d); };
const tier = () => (kind === "daily" ? "hard" : tierOf(game ? game.high : CONFIG.startHigh));
const make = (v, seed, goal) => (v === "chips" ? new Chips(seed, { goal }) : new Hive(seed, { goal }));
const variantName = (v) => _t("v." + v);

// ---- Starting, resuming and keeping a run -------------------------------------------------------------------
function start(k, v = variant, fresh = false) {
  sound.unlock();
  session++;
  kind = k; variant = v;
  sel = -1; selTray = -1; clearArmed = false; drag = null;
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  const kept = k === "daily" ? (save.daily[v].run && save.daily[v].run.date === today() ? save.daily[v].run : null) : save.runs[v];
  if (kept && !fresh) {
    game = make(v, kept.g.seed, kept.g.goal).load(kept.g);
    used = kept.used || {}; helped = !!kept.helped; earned = kept.earned || 0;
  } else {
    game = k === "daily" ? make(v, dailySeed(v, today()), CONFIG.daily[v]) : make(v, runSeed(), 0);
    used = {}; helped = false; earned = 0;
  }
  if (game.status !== "play") { game = make(v, runSeed(), 0); used = {}; helped = false; earned = 0; }
  document.body.dataset.variant = v;
  setState("play");
  layout();
  R.setGame(game);
  keep();
  updateHud(); updateTools();
  if (!save.tips[v]) { save.tips[v] = 1; writeSave(); toast(_t("tip." + v), 4200); }
  redraw();
}
function newRun() { start(kind, variant, true); }
/** Store the game in progress, so leaving the page or the app never loses it. */
function keep() {
  // Only a game being played: behind the menu is a decorative board, and a finished game is already settled.
  if (!game || (state !== "play" && state !== "pause")) return;
  const rec = game.status === "play" ? { g: game.toJSON(), used, helped, earned } : null;
  if (kind === "daily") save.daily[variant].run = rec ? { ...rec, date: today() } : null;
  else save.runs[variant] = rec;
  writeSave();
}

// ---- Playing ------------------------------------------------------------------------------------------------
const canAct = () => state === "play" && game && game.status === "play";
function tapStack(i) {
  if (!canAct()) return;
  if (!game.open[i]) { nope(i); toast(_t("toast.locked", { n: R.unlockAt(i) })); return; }
  if (clearArmed) { doClear(i); return; }
  if (game.variant === "hive") {
    if (selTray >= 0) place(selTray, i);
    else if (game.stacks[i].length) toast(_t("toast.pickTray"));
    return;
  }
  if (sel < 0) {
    if (!game.stacks[i].length) return;
    sel = i; sound.play({ type: "pick" }); haptic(8);
  } else if (sel === i) sel = -1;
  else if (game.canMove(sel, i)) {
    game.move(sel, i);
    sel = -1;
    drain();
  } else if (game.stacks[i].length && game.stacks[i].at(-1) !== game.stacks[sel].at(-1)) {
    // Not onto a different number: pick this column up instead (what such a tap usually means).
    sel = i; sound.play({ type: "pick" });
  } else { nope(i); sel = -1; }
  syncSel(); redraw();
}
function place(t, i) {
  if (!game.canPlace(t, i)) { nope(i); return false; }
  if (drag && drag.moved) R.dropFrom = { t, x: drag.x, y: drag.y + DRAG_LIFT() };
  game.place(t, i);
  selTray = -1; drag = null;
  drain();
  syncSel();
  return true;
}
function deal() {
  if (!canAct() || game.variant !== "chips") return;
  sel = -1; clearArmed = false;
  if (!game.deal()) { nope(-1); return; }
  drain();
  syncSel();
}
function nope(i) { sound.play({ type: "nope" }); haptic(20); R.shake = { i, t: now() }; redraw(); }
function syncSel() { R.sel = sel; R.selTray = selTray; R.drag = drag; R.clearArmed = clearArmed; updateTools(); }

/** A dragged stack floats this far above the finger (negative: up), so the finger doesn't hide it. */
const DRAG_LIFT = () => -R.hex.size * 0.9;

// Pointer input on the board: taps for Chips; for Honeycomb a tap or a drag from the tray to a cell.
const cv = $("cv");
let pid = null;
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || pid !== null) return;
  const h = R.hit(e.clientX, e.clientY);
  if (h.tray != null) {
    if (!game.tray[h.tray]) return;
    clearArmed = false;
    pid = e.pointerId;
    cv.setPointerCapture?.(e.pointerId);
    const wasSel = selTray === h.tray;
    selTray = h.tray;
    drag = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, moved: false, wasSel, over: -1 };
    sound.play({ type: "pick" }); haptic(8);
    syncSel(); redraw();
  } else if (h.stack != null) tapStack(h.stack);
  else if (game.variant === "chips" && sel >= 0) { sel = -1; syncSel(); redraw(); }
});
cv.addEventListener("pointermove", (e) => {
  if (!drag || e.pointerId !== pid) return;
  drag.x = e.clientX; drag.y = e.clientY;
  if (Math.hypot(drag.x - drag.x0, drag.y - drag.y0) > 10) drag.moved = true;
  const h = R.hit(drag.x, drag.y + DRAG_LIFT());
  drag.over = h.stack != null && game.canPlace(selTray, h.stack) ? h.stack : -1;
  R.drag = drag.moved ? drag : null;
  redraw();
});
function endDrag(e, cancel) {
  if (!drag || e.pointerId !== pid) return;
  pid = null;
  const d = drag;
  if (!cancel && d.moved && d.over >= 0) { place(selTray, d.over); return; }
  drag = null;
  if (!d.moved && d.wasSel) selTray = -1;      // a second tap on the same stack puts it back
  else if (d.moved) selTray = -1;              // dropped somewhere that isn't a free cell
  syncSel(); redraw();
}
cv.addEventListener("pointerup", (e) => endDrag(e, false));
cv.addEventListener("pointercancel", (e) => endDrag(e, true));

addEventListener("keydown", (e) => {
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") { start("run"); return; }
  if (state !== "play" || !game) return;
  if ((e.key === "d" || e.key === "D" || e.key === " ") && game.variant === "chips") { e.preventDefault(); deal(); }
  else if ((e.key === "z" || e.key === "Z") || (e.key === "u" || e.key === "U")) helpUndo();
  else if (e.key === "c" || e.key === "C") helpClear();
  else if (e.key === "Escape") { sel = -1; selTray = -1; clearArmed = false; syncSel(); redraw(); }
  else if (game.variant === "hive" && e.key >= "1" && e.key <= "3") { selTray = game.tray[+e.key - 1] ? +e.key - 1 : -1; syncSel(); redraw(); }
});

// ---- Events from the game -----------------------------------------------------------------------------------
function drain() {
  const t = now(), ev = game.events.slice();
  game.events.length = 0;
  const before = R.queue.length ? Math.max(...R.queue.map((q) => q.start)) : t;
  R.onEvents(ev, t);
  // Sounds at the time each event plays on screen.
  let at = Math.max(0, before - t);
  const A = CONFIG.anim, id = session;
  for (const e of ev) {
    const delay = at;
    if (e.type === "move") at += A.move + A.stagger * (e.n - 1);
    else if (e.type === "merge") at += A.merge;
    else if (e.type === "deal") at += A.deal;
    else if (e.type === "place") at += A.move;
    if (["move", "merge", "place", "deal", "clear", "undo"].includes(e.type)) later(delay, id, () => sound.play(e, 0));
    if (e.type === "merge") later(delay, id, () => haptic(e.chain > 1 ? 25 : 15));
    if (e.type === "target") {
      payTarget(e.n);
      later(delay, id, () => { sound.play(e); haptic(30); toast(_t("toast.made", { n: e.n }), 1800, true); updateHud(); });
    }
    if (e.type === "unlock") later(delay + 0.4, id, () => { sound.play(e); toast(_t(game.variant === "chips" ? "toast.unlockChips" : "toast.unlockHive"), 2200); });
    if (e.type === "won" || e.type === "lost") later(delay + 0.9, id, finish);
  }
  keep();
  updateHud(); updateTools();
  kick();
}
function later(sec, id, fn) { if (sec <= 0.01) fn(); else setTimeout(() => { if (id === session) fn(); }, sec * 1000); }

// ---- Sparks -------------------------------------------------------------------------------------------------
function payTarget(n) {
  // A number made for the first time ever (in this variant) pays like a level of its tier. Not the daily:
  // that pays for its stars.
  if (kind !== "run" || n <= save.paid[variant]) return;
  for (let k = save.paid[variant] + 1; k <= n; k++) { const pay = ECO.reward(tierOf(k)); save.sparks += pay; earned += pay; }
  save.paid[variant] = n;
  writeSave();
}
function spend(cost) { save.sparks -= cost; writeSave(); updateHud(); }
function poor(cost) { sound.play({ type: "nope" }); toast(_t("toast.poor", { cost, have: save.sparks })); }

// ---- Help ---------------------------------------------------------------------------------------------------
const price = (item) => ECO.price(item, tier(), used[item] || 0);
function helpUndo() {
  if (!canAct() || !game.canUndo()) { if (canAct()) toast(_t("toast.noUndo")); return; }
  const cost = price("undo");
  if (save.sparks < cost) { poor(cost); return; }
  spend(cost); used.undo = (used.undo || 0) + 1; helped = true;
  sel = -1; selTray = -1; clearArmed = false;
  game.undo();
  drain(); syncSel();
}
function helpClear() {
  if (!canAct()) return;
  if (clearArmed) { clearArmed = false; syncSel(); redraw(); return; }
  const cost = price("clear");
  if (save.sparks < cost) { poor(cost); return; }
  clearArmed = true; sel = -1; selTray = -1;
  toast(_t("toast.clearPick"), 2400);
  syncSel(); redraw();
}
function doClear(i) {
  const cost = price("clear");
  if (!game.canClear(i)) { nope(i); return; }
  if (save.sparks < cost) { poor(cost); clearArmed = false; syncSel(); return; }
  spend(cost); used.clear = (used.clear || 0) + 1; helped = true;
  clearArmed = false;
  game.clear(i);
  drain(); syncSel();
}
$("undoBtn").addEventListener("click", () => { sound.unlock(); helpUndo(); });
$("clearBtn").addEventListener("click", () => { sound.unlock(); helpClear(); });
$("dealBtn").addEventListener("click", () => { sound.unlock(); deal(); });

// ---- HUD and tools ------------------------------------------------------------------------------------------
function token(n, cls = "") { const c = colourOf(n); return `<i class="tok ${cls}" style="--c:${c.fill};--s:${c.side};--k:${c.ink}">${n}</i>`; }
function updateHud() {
  if (!game) return;
  $("hudTitle").textContent = kind === "daily" ? _t("daily") + " · " + variantName(variant) : variantName(variant);
  $("hudScore").textContent = fmt(game.score);
  $("hudSparks").textContent = fmt(save.sparks);
  // The road ahead: the highest number made, then the next targets; a lock where one opens a column/cell.
  const list = game.targets(4);
  const parts = [`<span class="now" aria-hidden="true">${token(game.high)}</span>`];
  list.forEach((tg, k) => parts.push(`<span class="step${k === 0 ? " next" : ""}">${token(tg.n)}${tg.opens ? `<b class="badge">${LOCK}</b>` : ""}${tg.goal ? `<b class="badge goal">${FLAG}</b>` : ""}</span>`));
  $("road").innerHTML = parts.join('<span class="dash" aria-hidden="true"></span>');
  const next = list[0];
  $("road").setAttribute("aria-label", _t("hud.road", { high: game.high, n: next ? next.n : game.high }));
  $("nextText").innerHTML = next ? (next.goal ? _t("hud.goal", { n: next.n }) : next.opens ? _t(variant === "chips" ? "hud.nextChips" : "hud.nextHive", { n: next.n }) : _t("hud.next", { n: next.n })) : "";
}
function updateTools() {
  const on = !!game && state !== "menu";
  $("tools").hidden = !on;
  if (!on) return;
  const uc = price("undo"), cc = price("clear");
  $("undoCost").innerHTML = SPARK + uc;
  $("clearCost").innerHTML = SPARK + cc;
  $("undoBtn").disabled = !game.canUndo();
  $("undoBtn").classList.toggle("short", save.sparks < uc);
  $("clearBtn").classList.toggle("short", save.sparks < cc);
  $("clearBtn").classList.toggle("on", clearArmed);
  $("clearBtn").setAttribute("aria-pressed", String(clearArmed));
  $("undoBtn").setAttribute("aria-label", _t("help.undo.what") + " · " + uc);
  $("clearBtn").setAttribute("aria-label", _t("help.clear.what") + " · " + cc);
  $("dealBtn").hidden = game.variant !== "chips";
  $("dealBtn").disabled = !(game.variant === "chips" && game.canDeal());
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
function frame(ts) {
  raf = 0;
  const t = ts / 1000;
  R.draw(t, { clear: clearArmed });
  if (R.busy(t) || drag || clearArmed || sel >= 0 || selTray >= 0) raf = requestAnimationFrame(frame);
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
  R.bottom = Math.round(window.innerHeight - $("tools").getBoundingClientRect().top);
  R.resize();
}

function finish() {
  if (!game || state === "over") return;
  session++; // toasts and sounds still waiting from the last move stay quiet now
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  const main = $("resultMain"), alt = $("resultAlt");
  $("resultStars").innerHTML = "";
  $("resultSparks").innerHTML = "";
  $("resultNote").textContent = "";
  $("resultScore").innerHTML = token(game.high, "big") + `<span>${_t("res.score", { n: fmt(game.score) })}</span>`;
  const best = save.best[variant];
  if (kind === "run") {
    const newBest = game.high > best.high || (game.high === best.high && game.score > best.score);
    best.high = Math.max(best.high, game.high);
    best.score = Math.max(best.score, game.score);
    save.runs[variant] = null;
    writeSave();
    $("resultEyebrow").textContent = variantName(variant);
    $("resultTitle").textContent = _t("res.over");
    $("resultText").textContent = _t(variant === "chips" ? "res.fullChips" : "res.fullHive", { n: game.high });
    $("resultNote").textContent = newBest ? _t("res.newBest") : _t("res.best", { n: best.high });
    if (earned) $("resultSparks").innerHTML = SPARK + "+" + earned;
    main.textContent = _t("res.newRun"); main.onclick = newRun;
    alt.textContent = _t("menu"); alt.onclick = toMenu;
  } else {
    const d = save.daily[variant], date = today();
    const stars = game.stars() ? Economy.helped(game.stars(), helped) : 0;
    let pay = 0;
    if (stars) {
      const prev = d.date === date ? d.stars : 0;
      const streak = prev ? d.streak : d.last === yesterday() ? d.streak + 1 : 1;
      pay = ECO.dailyPay("hard", stars, prev, streak);
      if (!prev) { d.streak = streak; d.last = date; }
      d.date = date; d.stars = Math.max(prev, stars);
      save.sparks += pay;
    }
    d.run = null;
    writeSave();
    $("resultEyebrow").textContent = _t("daily") + " · " + variantName(variant) + (d.streak && d.last === date ? " · " + _t("daily.streak", { n: d.streak }) : "");
    $("resultStars").innerHTML = [0, 1, 2].map((i) => STAR.replace("{c}", i < stars ? "on" : "")).join("");
    $("resultTitle").textContent = stars === 3 ? _t("res.dailyWon") : stars ? _t("res.dailyPart") : _t("res.over");
    $("resultText").textContent = _t("res.dailyText", { n: game.high, goal: game.goal });
    if (pay) $("resultSparks").innerHTML = SPARK + "+" + pay;
    $("resultNote").textContent = helped && stars ? _t("res.helped") : "";
    main.textContent = _t("menu"); main.onclick = toMenu;
    alt.textContent = _t("again"); alt.onclick = newRun;
  }
  sound.play({ type: game.status === "won" ? "won" : "lost" });
  setState("over");
  main.focus({ preventScroll: true, focusVisible: false });
}

// ---- The lobby ----------------------------------------------------------------------------------------------
const ICON = {
  chips: '<svg viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="17" rx="7" ry="2.6" fill="#ef476f"/><path d="M5 17v-2.5h14V17" fill="#b8244a"/><ellipse cx="12" cy="14.5" rx="7" ry="2.6" fill="#3a86ff"/><path d="M5 14.5V12h14v2.5" fill="#1d5ccc"/><ellipse cx="12" cy="12" rx="7" ry="2.6" fill="#ffd23f"/><path d="M5 12V9.5h14V12" fill="#d9a400"/><ellipse cx="12" cy="9.5" rx="7" ry="2.6" fill="#ffd23f"/></svg>',
  hive: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3.5l4 2.3v4.6l-4 2.3-4-2.3V5.8z" fill="#06d6a0"/><path d="M17 3.5l4 2.3v4.6l-4 2.3-4-2.3V5.8z" fill="#c86bfa"/><path d="M12 12l4 2.3v4.6l-4 2.3-4-2.3v-4.6z" fill="#ff8c42"/></svg>',
  daily: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M12 12.5l1 2 2.2.3-1.6 1.5.4 2.2-2-1-2 1 .4-2.2-1.6-1.5 2.2-.3z" fill="currentColor" stroke="none"/></svg>',
};
function refreshMenu() {
  const d = save.daily[variant], date = today(), doneToday = d.date === date && d.stars > 0;
  const going = d.run && d.run.date === date;
  const items = [
    GameLobby.daily({
      eyebrow: _t("daily") + " · " + variantName(variant), title: _t("daily.title", { n: CONFIG.daily[variant] }),
      meta: doneToday ? _t("daily.done", { s: d.stars }) : going ? _t("daily.going") : d.streak && d.last === yesterday() ? _t("daily.keep", { n: d.streak }) : _t("daily.note"),
      icon: ICON.daily, done: doneToday, label: going ? _t("resume") : doneToday ? _t("again") : _t("play"), onClick: () => start("daily"),
    }),
    GameLobby.choice({
      label: _t("variant"), value: variant,
      options: VARIANTS.map((v) => ({ value: v, label: variantName(v), note: _t("v." + v + ".note"), icon: ICON[v] })),
      onChoose: (v) => { variant = save.variant = v; writeSave(); refreshMenu(); showBehind(); },
    }),
  ];
  const run = save.runs[variant], b = save.best[variant];
  const stats = [[b.high || "–", _t("st.best")], [fmt(b.score), _t("st.score")], [fmt(save.sparks), _t("st.sparks")]];
  if (run) {
    items.push(GameLobby.play({
      eyebrow: variantName(variant), title: _t("play.resume", { n: run.g.now.high }), text: _t("play.resumeText", { n: fmt(run.g.now.score) }),
      action: { label: _t("resume"), onClick: () => start("run") },
      more: [{ label: _t("res.newRun"), onClick: () => start("run", variant, true) }],
      stats,
    }));
  } else {
    items.push(GameLobby.play({
      eyebrow: variantName(variant), title: _t("play.title"), text: _t("play." + variant),
      action: { label: _t("play"), onClick: () => start("run") },
      stats,
    }));
  }
  $("lobby").replaceChildren(...items);
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Tenfold"),
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => {
    const inGame = state === "pause";
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && { icon: "restart", label: kind === "daily" ? _t("restartDaily") : _t("res.newRun"), onSelect() { newRun(); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
      { icon: "info", label: variantName("chips"), html: "<ul class=\"how\">" + [1, 2, 3].map((n) => "<li>" + _t("how.chips." + n) + "</li>").join("") + "</ul>" },
      { icon: "info", label: variantName("hive"), html: "<ul class=\"how\">" + [1, 2, 3].map((n) => "<li>" + _t("how.hive." + n) + "</li>").join("") + "</ul>" },
      { icon: "shop", label: _t("sparks"), html: "<p>" + _t("sparks.how") + "</p>" },
      state === "menu" && GameNav.language(),
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function toMenu() {
  session++;
  keep();
  sel = -1; selTray = -1; clearArmed = false; drag = null; syncSel();
  refreshMenu();
  setState("menu");
  showBehind();
}
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
/** Behind the menu: a quiet board of the chosen variant. */
function showBehind() {
  const g = make(variant, 7, 0);
  game = g; kind = "run";
  document.body.dataset.variant = variant;
  layout();
  R.setGame(g);
  redraw();
}

document.addEventListener("visibilitychange", () => { if (document.hidden) { keep(); if (state === "play") setState("pause"); } });
addEventListener("resize", () => { if (!game) return; layout(); redraw(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); redraw(); });

// ---- Start: the menu over a board ---------------------------------------------------------------------------
refreshMenu();
setState("menu");
showBehind();

window.Tenfold = {
  get state() { return state; }, get game() { return game; }, get kind() { return kind; }, get variant() { return variant; },
  get busy() { return R.busy(now()); }, get sel() { return sel; }, get selTray() { return selTray; }, get clearArmed() { return clearArmed; },
  start, newRun, toMenu, deal, helpUndo, helpClear, tapStack, finish,
  get sparks() { return save.sparks; }, set sparks(n) { save.sparks = n; writeSave(); updateHud(); updateTools(); },
  get save() { return save; },
  /** Page points for the tests' taps. */
  stackPoint: (i) => R.stackTop(i), trayPoint: (k) => R.trayPoint(k), topRun,
  get renderer() { return R; },
};
