// Tenfold: the app shell. Input for both variants, the HUD with the next targets and the order, help (hint,
// undo, clear), the hold button, sparks and missions, the lobby, the result screen, sound and saving. The
// rules live in src/core.js (shared), src/chips.js and src/hive.js; the modes (levels, sprint, daily twists,
// missions) in src/modes.js; src/render.js draws; economy.js holds every price (docs/ECONOMY.md).
//
// Saves under "tenfold.v1" in localStorage: the chosen variant and lobby tab, sparks, the best run per
// variant, how far each variant has paid, the daily's stars per day, level stars, the sprint best, the
// missions, and the sound switches. Every kind of game has its own slot for the one in progress, so playing
// beside a run never touches it.
import { CONFIG, tierOf } from "./src/config.js";
import { runSeed, dailySeed, topRun, WILD } from "./src/core.js";
import { Renderer, colourOf } from "./src/render.js";
import { Sound } from "./src/audio.js";
import { chooseChips, chooseHive } from "./src/bot.js";
import { make, levelTier, buildLevel, levelSpec, levelStars, sprintSpec, dailySpec, twistOf, pastDates, MISSIONS, fillMissions, progress } from "./src/modes.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const VARIANTS = ["chips", "hive"];
const TABS = ["run", "levels", "sprint", "days"];
const HELD = -2; // sel / selTray when what is in the hold pocket is picked up
const SPARK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 2L5 13.5h6L9.5 22 19 10h-6.2z" fill="currentColor"/></svg>';
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="currentColor"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>';
const FLAG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 21V4M6 4h11l-2 3.5L17 11H6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/></svg>';

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "tenfold.v1";
function loadSave() {
  const per = (f) => ({ chips: f(), hive: f() });
  const fresh = {
    variant: "chips", tab: "run", sparks: ECO.start, sound: true, haptics: true,
    best: per(() => ({ high: 0, score: 0 })),
    paid: per(() => CONFIG.startHigh),
    runs: per(() => null),
    daily: per(() => ({ date: "", stars: 0, streak: 0, last: "", run: null, history: {} })),
    levels: per(() => ({ stars: {}, run: null })),
    sprint: per(() => ({ best: 0, run: null })),
    days: per(() => ({ run: null })),
    missions: { open: [], next: 0 },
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
  // A save from before "Past days" only remembers the last daily: count that one as played.
  for (const v of VARIANTS) {
    const d = fresh.daily[v];
    if (d.date && d.stars) d.history[d.date] = Math.max(d.history[d.date] || 0, d.stars);
  }
  fillMissions(fresh.missions);
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | play | pause | over
let variant = VARIANTS.includes(save.variant) ? save.variant : "chips";
let kind = "run";              // run | daily | level | sprint | past
let ref = null;                // the level's number, or the past day's date
let par = 0;                   // the level's par
let game = null;
let used = {}, usedAt = 0, helped = false, earned = 0;
let sel = -1, selTray = -1, armed = null, drag = null; // armed: null | "clear" | "order"
let hinted = null;             // the hint being shown
let outcome = null;            // the result of a finished game, waiting to be shown
let session = 0, raf = 0, toastTimer = 0, confirmed = null;
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
const now = () => performance.now() / 1000;
const fmt = (n) => Number(n).toLocaleString(I18n.lang);
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const today = () => dateStr(new Date());
const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dateStr(d); };
const shortDate = (s) => new Date(s + "T12:00:00").toLocaleDateString(I18n.lang, { day: "numeric", month: "short" });
const variantName = (v) => _t("v." + v);
/** The tier that prices help, and pays orders. */
const tier = () => (kind === "daily" || kind === "past" ? "hard" : kind === "level" ? levelTier(ref) : kind === "sprint" ? "medium" : tierOf(game ? game.high : CONFIG.startHigh));
const orderPay = () => Economy.tidy(ECO.extra.order * ECO.reward(tier()));
const missionPay = (M) => Economy.tidy(ECO.extra.mission[M.size] * ECO.reward("medium"));
const sprintMax = () => Economy.tidy(ECO.extra.sprint.max * ECO.reward("medium"));
const sprintPay = (v, score) => Math.min(sprintMax(), Math.floor(score / ECO.extra.sprint.score[v]));
/** The level to play next: one past the highest cleared. */
const nextLevel = (v) => Math.max(0, ...Object.keys(save.levels[v].stars).map(Number)) + 1;

// ---- Starting, resuming and keeping a game ------------------------------------------------------------------
// Each kind of game keeps its own game in progress, so a sprint or a level never costs you your run.
const holder = (k, v) => (k === "daily" ? save.daily[v] : k === "level" ? save.levels[v] : k === "sprint" ? save.sprint[v] : k === "past" ? save.days[v] : null);
function kept(k, v, at) {
  const rec = k === "run" ? save.runs[v] : holder(k, v).run;
  if (!rec) return null;
  if (k === "daily" && rec.date !== today()) return null;
  if ((k === "level" || k === "past") && rec.ref !== at) return null;
  return rec;
}
function specFor(k, v, at) {
  if (k === "run") return { seed: runSeed(), goal: 0, rules: { hold: true, orders: true, wild: true, ice: true }, setup: {} };
  if (k === "level") return buildLevel(v, at);
  if (k === "sprint") return { seed: runSeed(), ...sprintSpec(v) };
  const date = k === "daily" ? today() : at;
  return { seed: dailySeed(v, date), ...dailySpec(v, date) };
}
/** A game saved before the extras existed: it gets the ones you only use when you want to. */
const oldRules = (k) => (k === "run" ? { hold: true, orders: true } : { hold: true });

function resetPicks() { sel = -1; selTray = -1; armed = null; drag = null; hinted = null; R.hint = null; }
function start(k, v = variant, fresh = false, at = null) {
  sound.unlock();
  session++;
  kind = k; variant = v; outcome = null;
  ref = k === "level" ? at || nextLevel(v) : k === "past" ? at : null;
  resetPicks();
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  const rec = fresh ? null : kept(k, v, ref);
  if (rec) {
    const g = rec.g;
    game = make(v, g.seed, { goal: g.goal, rules: g.rules || oldRules(k), setup: g.setup || {} }).load(g);
    used = rec.used || {}; usedAt = rec.usedAt; helped = !!rec.helped; earned = rec.earned || 0; par = rec.par || 0;
    // Prices start over at each new highest number: also for a run saved before they did.
    if (usedAt == null) { if (k === "run") used = {}; usedAt = game.high; }
    if (game.status !== "play") return start(k, v, true, at);
  } else {
    const s = specFor(k, v, ref);
    game = make(v, s.seed, s);
    used = {}; usedAt = game.high; helped = false; earned = 0; par = s.par || 0;
  }
  document.body.dataset.variant = v;
  setState("play");
  updateHud(); updateTools();
  layout();
  R.setGame(game);
  syncSel();
  keep();
  if (!save.tips[v]) { save.tips[v] = 1; writeSave(); toast(_t("tip." + v), 4200); }
  else if (!save.tips.extras && game.rules.hold) { save.tips.extras = 1; writeSave(); toast(_t("tip.extras"), 4600); }
  redraw();
}
function newRun() { start(kind, variant, true, ref); }
/** Starting a new run throws the old one away: ask first. */
function askNewRun(then) {
  if (!save.runs[variant]) return then();
  confirmed = then;
  $("confirm").showModal();
}
/** Store the game in progress, so leaving the page or the app never loses it. */
function keep() {
  // Only a game being played: behind the menu is a decorative board, and a finished game is already settled.
  if (!game || (state !== "play" && state !== "pause")) return;
  const rec = game.status === "play" ? { g: game.toJSON(), used, usedAt, helped, earned, ref, par } : null;
  if (kind === "run") save.runs[variant] = rec;
  else holder(kind, variant).run = rec && kind === "daily" ? { ...rec, date: today() } : rec;
  writeSave();
}

// ---- Playing ------------------------------------------------------------------------------------------------
const canAct = () => state === "play" && game && game.status === "play" && !$("confirm").open;
function tapStack(i) {
  if (!canAct()) return;
  if (!game.open[i]) { nope(i); toast(R.unlockAt(i) ? _t("toast.locked", { n: R.unlockAt(i) }) : _t("toast.shut")); return; }
  if (armed === "clear") { doClear(i); return; }
  if (armed === "order") { doOrder(i); return; }
  if (game.iced(i)) { nope(i); toast(_t("toast.iced")); return; }
  if (game.variant === "hive") {
    if (selTray !== -1) place(selTray, i);
    else if (game.stacks[i].length) toast(_t("toast.pickTray"));
    return;
  }
  if (sel === HELD) {
    if (game.canUnpark(i)) { game.unpark(i); sel = -1; drain(); }
    else if (game.stacks[i].length) { sel = i; sound.play({ type: "pick" }); }
    else nope(i);
  } else if (sel < 0) {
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
/** Honeycomb: put tray stack t (or HELD) on cell i. */
function place(t, i) {
  const from = t === HELD ? -1 : t;
  if (!game.canPlace(from, i)) { nope(i); return false; }
  if (drag && drag.moved) R.dropFrom = { t: from, x: drag.x, y: drag.y + DRAG_LIFT() };
  game.place(from, i);
  selTray = -1; drag = null;
  drain();
  syncSel();
  return true;
}
function deal() {
  if (!canAct() || game.variant !== "chips") return;
  sel = -1; armed = null;
  if (game.left === 0) game.finish();
  else if (!game.deal()) { nope(-1); return; }
  drain();
  syncSel();
}
/** The hold button: park what is picked up, or pick up what is parked. */
function holdTap() {
  if (!canAct() || !game.rules.hold) return;
  armed = null;
  if (game.variant === "chips") {
    if (sel === HELD) sel = -1;
    else if (sel >= 0) {
      if (game.canPark(sel)) { game.park(sel); sel = -1; drain(); } else { nope(-1); toast(_t("toast.holdFull", { n: CONFIG.hold.cap })); }
    } else if (game.held.length) sel = HELD;
    else toast(_t("toast.holdChips", { n: CONFIG.hold.cap }), 2600);
  } else if (selTray >= 0) stash();
  else if (selTray === HELD) selTray = -1;
  else if (game.held.length) selTray = HELD;
  else toast(_t("toast.holdHive"), 2600);
  syncSel(); redraw();
}
function stash() {
  game.stash(selTray);
  selTray = -1; drag = null;
  drain();
}
function nope(i) { sound.play({ type: "nope" }); haptic(20); R.shake = { i, t: now() }; redraw(); }
function syncSel() { R.sel = sel; R.selTray = selTray; R.drag = drag && drag.moved ? drag : null; R.clearArmed = armed === "clear"; updateTools(); }

/** A dragged stack floats this far above the finger (negative: up), so the finger doesn't hide it. */
const DRAG_LIFT = () => -R.hex.size * 0.9;
const over = (el, x, y) => { const r = el.getBoundingClientRect(); return !el.hidden && x >= r.left - 8 && x <= r.right + 8 && y >= r.top - 14 && y <= r.bottom + 8; };

// Pointer input on the board: taps for Chips; for Honeycomb a tap or a drag from the tray to a cell (or to
// the hold button).
const cv = $("cv");
let pid = null;
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || pid !== null) return;
  const h = R.hit(e.clientX, e.clientY);
  if (h.tray != null) {
    if (!game.tray[h.tray]) return;
    armed = null;
    pid = e.pointerId;
    cv.setPointerCapture?.(e.pointerId);
    const wasSel = selTray === h.tray;
    selTray = h.tray;
    drag = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, moved: false, wasSel, over: -1 };
    sound.play({ type: "pick" }); haptic(8);
    syncSel(); redraw();
  } else if (h.stack != null) tapStack(h.stack);
  else if (game.variant === "chips" && sel !== -1) { sel = -1; syncSel(); redraw(); }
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
  if (!cancel && d.moved && over($("holdBtn"), d.x, d.y) && game.canStash(selTray)) { stash(); syncSel(); redraw(); return; }
  if (!cancel && d.moved && d.over >= 0) { place(selTray, d.over); return; }
  drag = null;
  if (!d.moved && d.wasSel) selTray = -1;      // a second tap on the same stack puts it back
  else if (d.moved) selTray = -1;              // dropped somewhere that isn't a free cell
  syncSel(); redraw();
}
cv.addEventListener("pointerup", (e) => endDrag(e, false));
cv.addEventListener("pointercancel", (e) => endDrag(e, true));

addEventListener("keydown", (e) => {
  if ($("confirm").open) return;
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") { start("run"); return; }
  if (state !== "play" || !game) return;
  const key = e.key.toLowerCase();
  if ((key === "d" || key === " ") && game.variant === "chips") { e.preventDefault(); deal(); }
  else if (key === "z" || key === "u") helpUndo();
  else if (key === "c") helpClear();
  else if (key === "h") helpHint();
  else if (key === "s") holdTap();
  else if (key === "escape") { resetPicks(); syncSel(); redraw(); }
  else if (game.variant === "hive" && e.key >= "1" && e.key <= "3") { selTray = game.tray[+e.key - 1] ? +e.key - 1 : -1; syncSel(); redraw(); }
});

// ---- Events from the game -----------------------------------------------------------------------------------
const SOUNDS = ["move", "merge", "place", "deal", "clear", "undo", "park", "unpark", "stash", "thaw", "wild", "order"];
function drain() {
  const t = now(), ev = game.events.slice();
  game.events.length = 0;
  hinted = null; R.hint = null;
  const before = R.queue.length ? Math.max(...R.queue.map((q) => q.start)) : t;
  R.onEvents(ev, t);
  // Sounds at the time each event plays on screen.
  let at = Math.max(0, before - t), ended = false;
  const A = CONFIG.anim, id = session;
  for (const e of ev) {
    const delay = at;
    if (e.type === "move" || e.type === "park" || e.type === "unpark") at += A.move + A.stagger * (e.n - 1);
    else if (e.type === "merge") at += A.merge;
    else if (e.type === "deal") at += A.deal;
    else if (e.type === "place") at += A.move;
    if (SOUNDS.includes(e.type)) later(delay, id, () => sound.play(e, 0));
    if (e.type === "merge") {
      later(delay, id, () => haptic(e.chain > 1 ? 25 : 15));
      mission("merge");
      mission("score", e.pts);
      if (e.chain === 2) mission("chain");
      if (e.chain === 3) mission("chain3");
      if (e.to >= 6) mission("six");
    }
    if (e.type === "order") {
      const pay = orderPay();
      save.sparks += pay; earned += pay;
      mission("order");
      later(delay, id, () => toast(_t("toast.order", { n: pay }), 1600));
    }
    if (e.type === "target") {
      // A new highest number in a run: help costs its first price again.
      if (kind === "run" && e.n > usedAt) { used = {}; usedAt = e.n; }
      payTarget(e.n);
      later(delay, id, () => { sound.play(e); haptic(30); toast(_t("toast.made", { n: e.n }), 1800, true); updateHud(); updateTools(); });
    }
    if (e.type === "unlock") later(delay + 0.4, id, () => { sound.play({ ...e, type: "unlock" }); toast(_t(game.variant === "chips" ? "toast.unlockChips" : "toast.unlockHive"), 2200); });
    if (e.type === "thaw") later(delay + 0.2, id, () => toast(_t("toast.thaw"), 1600));
    if (e.type === "won" || e.type === "lost" || e.type === "done") ended = true;
  }
  if (ended && !outcome) {
    outcome = settle();
    later(at + 0.9, id, showResult);
  }
  // Every column full but the pocket still has room: say so, or a greyed-out Deal looks like the end.
  if (!ended && game.variant === "chips" && game.status === "play" && game.full() && game.left !== 0) later(at + 0.4, id, () => toast(_t("toast.full"), 3200));
  keep();
  updateHud(); updateTools();
  kick();
}
function later(sec, id, fn) { if (sec <= 0.01) fn(); else setTimeout(() => { if (id === session) fn(); }, sec * 1000); }

// ---- Sparks and missions ------------------------------------------------------------------------------------
function payTarget(n) {
  // A number made for the first time ever (in this variant) pays like a level of its tier. Only in a run.
  if (kind !== "run" || n <= save.paid[variant]) return;
  for (let k = save.paid[variant] + 1; k <= n; k++) { const pay = ECO.reward(tierOf(k)); save.sparks += pay; earned += pay; }
  save.paid[variant] = n;
  writeSave();
}
function mission(id, amount = 1) {
  for (const M of progress(save.missions, id, amount)) {
    const pay = missionPay(M);
    save.sparks += pay;
    // Not tied to the session: a mission finished by the last move is still announced over the result.
    setTimeout(() => { sound.play({ type: "target" }); toast(_t("toast.mission", { n: pay }), 2000); updateHud(); }, 1900);
  }
}
function spend(cost) { save.sparks -= cost; writeSave(); updateHud(); }
function poor(cost) { sound.play({ type: "nope" }); toast(_t("toast.poor", { cost, have: save.sparks })); }

// ---- Help ---------------------------------------------------------------------------------------------------
const price = (item) => ECO.price(item, tier(), used[item] || 0);
const helpAllowed = () => kind !== "sprint";
function charge(item) {
  const cost = price(item);
  spend(cost); used[item] = (used[item] || 0) + 1; helped = true;
}
function helpUndo() {
  if (!canAct() || !helpAllowed()) return;
  if (game.rules.noUndo) { toast(_t("toast.noUndoToday")); return; }
  if (!game.canUndo()) { toast(_t("toast.noUndo")); return; }
  if (save.sparks < price("undo")) { poor(price("undo")); return; }
  charge("undo");
  resetPicks();
  game.undo();
  drain(); syncSel();
}
function helpClear() {
  if (!canAct() || !helpAllowed()) return;
  if (armed === "clear") { armed = null; syncSel(); redraw(); return; }
  if (save.sparks < price("clear")) { poor(price("clear")); return; }
  armed = "clear"; sel = -1; selTray = -1;
  toast(_t("toast.clearPick"), 2400);
  syncSel(); redraw();
}
function doClear(i) {
  if (!game.canClear(i)) { nope(i); return; }
  if (save.sparks < price("clear")) { poor(price("clear")); armed = null; syncSel(); return; }
  charge("clear");
  armed = null;
  game.clear(i);
  drain(); syncSel();
}
/** What the autoplayer would do now: chips [from, to] (either may be "hold") or "deal"; hive { t, i }. */
function findHint() {
  if (game.variant === "hive") { const c = chooseHive(game); return c ? { t: c[0], i: c[1] } : null; }
  const m = chooseChips(game);
  if (m) return m;
  const all = game.stacks.map((_, i) => i);
  if (game.held.length) {
    const to = all.find((i) => game.canUnpark(i) && game.stacks[i].every((v) => v === game.held[0]));
    if (to != null) return ["hold", to];
  }
  if (game.canDeal()) return "deal";
  const from = all.find((i) => game.canPark(i));
  return from != null ? [from, "hold"] : null;
}
function helpHint() {
  if (!canAct() || !helpAllowed() || hinted) return;
  if (save.sparks < price("hint")) { poor(price("hint")); return; }
  const h = findHint();
  if (!h) { toast(_t("toast.noHint")); return; }
  charge("hint");
  resetPicks();
  hinted = h;
  R.hint = h === "deal" ? null : h;
  if (h === "deal") toast(_t("toast.hintDeal"), 2200);
  keep(); syncSel(); redraw();
}
$("hintBtn").addEventListener("click", () => { sound.unlock(); helpHint(); });
$("undoBtn").addEventListener("click", () => { sound.unlock(); helpUndo(); });
$("clearBtn").addEventListener("click", () => { sound.unlock(); helpClear(); });
$("holdBtn").addEventListener("click", () => { sound.unlock(); holdTap(); });
$("dealBtn").addEventListener("click", () => { sound.unlock(); deal(); });

// ---- Orders -------------------------------------------------------------------------------------------------
function orderTap() {
  if (!canAct() || !game.order) return;
  if (armed === "order") { armed = null; syncSel(); redraw(); return; }
  const ready = game.stacks.map((_, i) => i).filter((i) => game.canFulfil(i));
  if (!ready.length) { toast(_t("toast.orderNeed", { n: game.order.n, v: game.order.v }), 2600); return; }
  if (ready.length === 1) { doOrder(ready[0]); return; }
  armed = "order"; sel = -1; selTray = -1;
  toast(_t("toast.orderPick"), 2400);
  syncSel(); redraw();
}
function doOrder(i) {
  if (!game.canFulfil(i)) { nope(i); return; }
  armed = null;
  game.fulfil(i);
  drain(); syncSel();
}
$("orderBtn").addEventListener("click", () => { sound.unlock(); orderTap(); });
$("orderSkip").addEventListener("click", () => {
  if (!canAct() || !game.skipOrder()) return;
  armed = null;
  keep(); updateHud(); syncSel(); redraw();
});

// ---- HUD and tools ------------------------------------------------------------------------------------------
function token(n, cls = "") { const c = colourOf(n); return `<i class="tok ${cls}" style="--c:${c.fill};--s:${c.side};--k:${c.ink}">${n === WILD ? "★" : n}</i>`; }
function title() {
  const name = variantName(variant);
  if (kind === "daily") return _t("daily") + " · " + name;
  if (kind === "past") return shortDate(ref) + " · " + name;
  if (kind === "level") return _t("level.n", { n: ref }) + " · " + name;
  if (kind === "sprint") return _t("tab.sprint") + " · " + name;
  return name;
}
function note(next) {
  if (kind === "level") return _t(variant === "chips" ? "hud.levelChips" : "hud.levelHive", { n: game.goal, t: game.turns, par });
  if (kind === "sprint") return _t(variant === "chips" ? "hud.sprintChips" : "hud.sprintHive", { n: game.left });
  if (kind === "daily" || kind === "past") {
    const tw = twistOf(kind === "daily" ? today() : ref);
    return _t("hud.goal", { n: game.goal }) + (tw === "classic" ? "" : " · " + _t("twist." + tw));
  }
  if (!next) return "";
  return next.opens ? _t(variant === "chips" ? "hud.nextChips" : "hud.nextHive", { n: next.n }) : _t("hud.next", { n: next.n });
}
function updateHud() {
  if (!game) return;
  // Short in the header (the board shows which variant it is), so it stays on one line.
  $("hudTitle").textContent = title().split(" · ")[0];
  $("hudScore").textContent = fmt(game.score);
  $("hudSparks").textContent = fmt(save.sparks);
  // The road ahead: the highest number made, then the next targets; a lock where one opens a column/cell.
  const list = game.targets(4);
  const parts = [`<span class="now" aria-hidden="true">${token(game.high)}</span>`];
  list.forEach((tg, k) => parts.push(`<span class="step${k === 0 ? " next" : ""}">${token(tg.n)}${tg.opens ? `<b class="badge">${LOCK}</b>` : ""}${tg.goal ? `<b class="badge goal">${FLAG}</b>` : ""}</span>`));
  $("road").innerHTML = parts.join('<span class="dash" aria-hidden="true"></span>');
  const next = list[0];
  $("road").setAttribute("aria-label", _t("hud.road", { high: game.high, n: next ? next.n : game.high }));
  $("nextText").innerHTML = note(next);
  updateOrder();
}
function updateOrder() {
  const on = !!game && !!game.rules.orders;
  $("order").hidden = !on;
  if (!on) return;
  const o = game.order;
  $("orderBtn").hidden = !o;
  $("orderSkip").hidden = !o;
  if (!o) { $("orderText").innerHTML = _t(variant === "chips" ? "order.waitChips" : "order.waitHive", { n: game.wait }); return; }
  $("orderText").innerHTML = `${_t("order")} <b>${o.n} ×</b> ${token(o.v)} <span class="pay">${SPARK}${orderPay()}</span>`;
  const ready = game.stacks.some((_, i) => game.canFulfil(i));
  $("orderBtn").classList.toggle("ready", ready);
  $("orderBtn").classList.toggle("on", armed === "order");
}
const POCKET = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 5h14v7a7 7 0 0 1-14 0z"/><path d="M9 9.5l3 3 3-3"/></svg>';
function updateTools() {
  const on = !!game && state !== "menu";
  $("tools").hidden = !on;
  if (!on) return;
  updateOrder();
  const help = helpAllowed();
  for (const id of ["hintBtn", "undoBtn", "clearBtn"]) $(id).hidden = !help;
  const hc = price("hint"), uc = price("undo"), cc = price("clear");
  $("hintCost").innerHTML = SPARK + hc;
  $("undoCost").innerHTML = game.rules.noUndo ? "–" : SPARK + uc;
  $("clearCost").innerHTML = SPARK + cc;
  $("undoBtn").disabled = !!game.rules.noUndo || !game.canUndo();
  $("hintBtn").classList.toggle("short", save.sparks < hc);
  $("undoBtn").classList.toggle("short", save.sparks < uc);
  $("clearBtn").classList.toggle("short", save.sparks < cc);
  $("clearBtn").classList.toggle("on", armed === "clear");
  $("clearBtn").setAttribute("aria-pressed", String(armed === "clear"));
  $("hintBtn").setAttribute("aria-label", _t("help.hint.what") + " · " + hc);
  $("undoBtn").setAttribute("aria-label", _t("help.undo.what") + " · " + uc);
  $("clearBtn").setAttribute("aria-label", _t("help.clear.what") + " · " + cc);
  // The hold button shows what is in the pocket.
  $("holdBtn").hidden = !game.rules.hold;
  const held = game.held;
  $("holdIco").innerHTML = held.length ? token(held[held.length - 1]) + `<b class="count">${held.length}</b>` : POCKET;
  const holding = sel === HELD || selTray === HELD;
  $("holdBtn").classList.toggle("on", holding);
  $("holdBtn").setAttribute("aria-pressed", String(holding));
  $("holdBtn").setAttribute("aria-label", _t("help.hold.what"));
  $("holdBtn").classList.toggle("hint", !!hinted && (Array.isArray(hinted) ? hinted.includes("hold") : hinted.t === -1));
  const dealBtn = $("dealBtn");
  dealBtn.hidden = game.variant !== "chips";
  dealBtn.textContent = game.left === 0 ? _t("finish") : game.left > 0 ? _t("deal") + " · " + game.left : _t("deal");
  dealBtn.disabled = game.variant !== "chips" || (game.left === 0 ? game.status !== "play" : !game.canDeal());
  dealBtn.classList.toggle("hint", hinted === "deal");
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
  R.draw(t, { clear: armed === "clear" });
  if (R.busy(t) || drag || armed || R.hint || sel !== -1 || selTray !== -1) raf = requestAnimationFrame(frame);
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
  const h = $("holdBtn").getBoundingClientRect();
  R.holdPoint = [h.left + h.width / 2, h.top + h.height / 2];
}

/** Count a finished game: pay it, record it and free its slot. Returns what the result screen shows. */
function settle() {
  const v = variant;
  const view = { eyebrow: title(), title: _t("res.over"), text: "", stars: null, sparks: 0, note: "", main: null, alt: null };
  const menu = { label: _t("menu"), fn: toMenu };
  const again = { label: _t("again"), fn: newRun };
  if (kind === "run") {
    const best = save.best[v];
    const newBest = game.high > best.high || (game.high === best.high && game.score > best.score);
    best.high = Math.max(best.high, game.high);
    best.score = Math.max(best.score, game.score);
    save.runs[v] = null;
    view.text = _t(v === "chips" ? "res.fullChips" : "res.fullHive", { n: game.high });
    view.note = newBest ? _t("res.newBest") : _t("res.best", { n: best.high });
    view.sparks = earned;
    view.main = { label: _t("res.newRun"), fn: newRun };
    view.alt = menu;
  } else if (kind === "sprint") {
    const s = save.sprint[v];
    const pay = sprintPay(v, game.score);
    const newBest = game.score > s.best;
    s.best = Math.max(s.best, game.score);
    s.run = null;
    save.sparks += pay;
    if (pay) mission("sprint");
    view.title = game.status === "done" ? _t("res.sprintDone") : _t("res.over");
    view.text = _t("res.sprintText", { n: fmt(game.score) });
    view.note = newBest ? _t("res.newBest") : _t("res.sprintBest", { n: fmt(s.best) });
    view.sparks = pay + earned;
    view.main = again;
    view.alt = menu;
  } else if (kind === "level") {
    const L = save.levels[v];
    const won = game.status === "won";
    const stars = won ? Economy.helped(levelStars(game.turns, par), helped) : 0;
    const prev = L.stars[ref] || 0;
    const pay = stars ? ECO.levelPay(levelTier(ref), stars, prev) : 0;
    if (stars > prev) L.stars[ref] = stars;
    L.run = null;
    save.sparks += pay;
    if (won) mission("level");
    view.title = won ? _t("res.levelWon", { n: ref }) : _t("res.over");
    view.text = won ? _t(v === "chips" ? "res.levelChips" : "res.levelHive", { t: game.turns, par }) : _t("res.dailyText", { n: game.high, goal: game.goal });
    view.stars = stars;
    view.sparks = pay;
    view.note = helped && won ? _t("res.helpedLevel") : won && !pay ? _t("res.paid") : "";
    const n = ref;
    view.main = won ? { label: _t("res.nextLevel"), fn: () => start("level", v, true, n + 1) } : again;
    view.alt = won && stars < 3 ? again : menu;
  } else {
    const d = save.daily[v];
    const date = kind === "daily" ? today() : ref;
    const stars = game.stars() ? Economy.helped(game.stars(), helped) : 0;
    const prev = d.history[date] || 0;
    let pay = 0;
    if (stars && kind === "daily") {
      const done = d.date === date ? d.stars : 0;
      const streak = done ? d.streak : d.last === yesterday() ? d.streak + 1 : 1;
      pay = ECO.dailyPay("hard", stars, done, streak);
      if (!done) { d.streak = streak; d.last = date; }
      d.date = date; d.stars = Math.max(done, stars);
    } else if (stars) pay = ECO.levelPay("hard", stars, prev);
    if (stars > prev) d.history[date] = stars;
    holder(kind, v).run = null;
    save.sparks += pay;
    view.eyebrow += kind === "daily" && d.streak && d.last === date ? " · " + _t("daily.streak", { n: d.streak }) : "";
    view.title = stars === 3 ? _t("res.dailyWon") : stars ? _t("res.dailyPart") : _t("res.over");
    view.text = _t("res.dailyText", { n: game.high, goal: game.goal });
    view.stars = stars;
    view.sparks = pay;
    view.note = helped && stars ? _t("res.helped") : "";
    view.main = menu;
    view.alt = again;
  }
  writeSave();
  return view;
}
function showResult() {
  const view = outcome;
  if (!view || state === "over") return;
  session++; // toasts and sounds still waiting from the last move stay quiet now
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  $("resultEyebrow").textContent = view.eyebrow;
  $("resultStars").innerHTML = view.stars == null ? "" : [0, 1, 2].map((i) => STAR.replace("{c}", i < view.stars ? "on" : "")).join("");
  $("resultTitle").textContent = view.title;
  $("resultScore").innerHTML = token(game.high, "big") + `<span>${_t("res.score", { n: fmt(game.score) })}</span>`;
  $("resultText").textContent = view.text;
  $("resultSparks").innerHTML = view.sparks ? SPARK + "+" + view.sparks : "";
  $("resultNote").textContent = view.note;
  const main = $("resultMain"), alt = $("resultAlt");
  main.textContent = view.main.label; main.onclick = view.main.fn;
  alt.textContent = view.alt.label; alt.onclick = view.alt.fn;
  sound.play({ type: game.status === "lost" ? "lost" : "won" });
  setState("over");
  main.focus({ preventScroll: true, focusVisible: false });
}

// ---- The lobby ----------------------------------------------------------------------------------------------
const ICON = {
  chips: '<svg viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="17" rx="7" ry="2.6" fill="#ef476f"/><path d="M5 17v-2.5h14V17" fill="#b8244a"/><ellipse cx="12" cy="14.5" rx="7" ry="2.6" fill="#3a86ff"/><path d="M5 14.5V12h14v2.5" fill="#1d5ccc"/><ellipse cx="12" cy="12" rx="7" ry="2.6" fill="#ffd23f"/><path d="M5 12V9.5h14V12" fill="#d9a400"/><ellipse cx="12" cy="9.5" rx="7" ry="2.6" fill="#ffd23f"/></svg>',
  hive: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3.5l4 2.3v4.6l-4 2.3-4-2.3V5.8z" fill="#06d6a0"/><path d="M17 3.5l4 2.3v4.6l-4 2.3-4-2.3V5.8z" fill="#c86bfa"/><path d="M12 12l4 2.3v4.6l-4 2.3-4-2.3v-4.6z" fill="#ff8c42"/></svg>',
  daily: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M12 12.5l1 2 2.2.3-1.6 1.5.4 2.2-2-1-2 1 .4-2.2-1.6-1.5 2.2-.3z" fill="currentColor" stroke="none"/></svg>',
};
function card(cls, html) {
  const e = document.createElement("section");
  e.className = "lob-card " + cls;
  e.innerHTML = html;
  return e;
}
function playItems(v) {
  const run = save.runs[v], b = save.best[v];
  const stats = [[b.high || "–", _t("st.best")], [fmt(b.score), _t("st.score")], [fmt(save.sparks), _t("st.sparks")]];
  if (!run) return [GameLobby.play({ eyebrow: variantName(v), title: _t("play.title"), text: _t("play." + v), action: { label: _t("play"), onClick: () => start("run") }, stats })];
  return [GameLobby.play({
    eyebrow: variantName(v), title: _t("play.resume", { n: run.g.now.high }), text: _t("play.resumeText", { n: fmt(run.g.now.score) }),
    action: { label: _t("resume"), onClick: () => start("run") },
    more: [{ label: _t("res.newRun"), onClick: () => askNewRun(() => start("run", v, true)) }],
    stats,
  })];
}
function levelItems(v) {
  const L = save.levels[v], next = nextLevel(v);
  const at = L.run ? L.run.ref : next;
  const spec = levelSpec(v, at), t = levelTier(at);
  return [
    GameLobby.play({
      eyebrow: _t("level.n", { n: at }) + " · " + _t("tier." + t), title: _t("daily.title", { n: spec.goal }),
      text: _t("level.text." + t),
      action: { label: L.run ? _t("resume") : _t("play"), onClick: () => start("level", v, false, at) },
      stats: [[ECO.reward(t), _t("st.pays")], [Object.keys(L.stars).length, _t("st.cleared")], [fmt(save.sparks), _t("st.sparks")]],
    }),
    GameLobby.levels({ last: next, stars: (n) => L.stars[n] || 0, onPick: (n) => start("level", v, false, n) }),
  ];
}
function sprintItems(v) {
  const s = save.sprint[v];
  return [GameLobby.play({
    eyebrow: variantName(v), title: _t("sprint.title"), text: _t("sprint." + v, { n: CONFIG.sprint[v].setup.deals, max: sprintMax() }),
    action: { label: s.run ? _t("resume") : _t("play"), onClick: () => start("sprint") },
    stats: [[fmt(s.best), _t("st.score")], [fmt(save.sparks), _t("st.sparks")]],
  })];
}
function dayItems(v) {
  const dates = pastDates(today()), seen = save.daily[v].history, rec = save.days[v].run;
  const info = card("days-info", `<p>${_t("days.text", { n: ECO.reward("hard") })}</p>`);
  if (!dates.length) return [info];
  const open = dates.findIndex((d) => !seen[d]);
  const next = rec && dates.includes(rec.ref) ? dates.indexOf(rec.ref) + 1 : open < 0 ? 1 : open + 1;
  return [info, GameLobby.levels({
    title: _t("tab.days"), count: dates.length, last: dates.length, next,
    stars: (n) => seen[dates[n - 1]] || 0, label: (n) => shortDate(dates[n - 1]),
    aria: (n) => shortDate(dates[n - 1]) + (seen[dates[n - 1]] ? ", " + seen[dates[n - 1]] + "/3" : ""),
    onPick: (n) => start("past", v, false, dates[n - 1]),
  })];
}
function missionCard() {
  return card("missions", `<span class="lob-eyebrow">${_t("missions")}</span>` + save.missions.open.map((m) => {
    const M = MISSIONS[m.k];
    return `<div class="mission"><span>${_t("mission." + M.id, { n: M.need })}</span><span class="pay">${SPARK}${missionPay(M)}</span>` +
      `<i class="bar"><i style="width:${Math.round((100 * m.have) / M.need)}%"></i></i><small>${fmt(m.have)} / ${fmt(M.need)}</small></div>`;
  }).join(""));
}
function refreshMenu() {
  const v = variant;
  const d = save.daily[v], date = today(), doneToday = d.date === date && d.stars > 0;
  const going = d.run && d.run.date === date;
  const tw = twistOf(date);
  const tab = TABS.includes(save.tab) ? save.tab : "run";
  const goal = dailySpec(v, date).goal;
  const items = [
    GameLobby.daily({
      eyebrow: _t("daily") + " · " + variantName(v) + (tw === "classic" ? "" : " · " + _t("twist." + tw)), title: _t("daily.title", { n: goal }),
      meta: doneToday ? _t("daily.done", { s: d.stars }) : going ? _t("daily.going") : d.streak && d.last === yesterday() ? _t("daily.keep", { n: d.streak }) : _t("daily.note"),
      icon: ICON.daily, done: doneToday, label: going ? _t("resume") : doneToday ? _t("again") : _t("play"), onClick: () => start("daily"),
    }),
    GameLobby.choice({
      label: _t("variant"), value: v,
      options: VARIANTS.map((x) => ({ value: x, label: variantName(x), note: _t("v." + x + ".note"), icon: ICON[x] })),
      onChoose: (x) => { variant = save.variant = x; writeSave(); refreshMenu(); showBehind(); },
    }),
    GameLobby.tabs({
      label: _t("mode"), value: tab,
      options: TABS.map((x) => ({ value: x, label: _t("tab." + x) })),
      onChoose: (x) => { save.tab = x; writeSave(); refreshMenu(); },
    }),
    ...(tab === "levels" ? levelItems(v) : tab === "sprint" ? sprintItems(v) : tab === "days" ? dayItems(v) : playItems(v)),
    missionCard(),
  ];
  $("lobby").replaceChildren(...items);
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const list = (keys) => '<ul class="how">' + keys.map((k) => "<li>" + _t(k) + "</li>").join("") + "</ul>";
const missionList = () => '<ul class="how">' + save.missions.open.map((m) => {
  const M = MISSIONS[m.k];
  return `<li>${_t("mission." + M.id, { n: M.need })} (${fmt(m.have)} / ${fmt(M.need)}), ${_t("mission.pays", { n: missionPay(M) })}</li>`;
}).join("") + "</ul>";
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Tenfold"),
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => {
    const inGame = state === "pause";
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && { icon: "restart", label: kind === "run" ? _t("res.newRun") : kind === "daily" ? _t("restartDaily") : _t("restart"), onSelect() { if (kind === "run") askNewRun(newRun); else newRun(); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: list(["how.1", "how.2", "how.3", "how.4"]) },
      { icon: "info", label: variantName("chips"), html: list(["how.chips.1", "how.chips.2", "how.chips.3"]) },
      { icon: "info", label: variantName("hive"), html: list(["how.hive.1", "how.hive.2", "how.hive.3"]) },
      { icon: "gear", label: _t("extras"), html: list(["extras.hold", "extras.orders", "extras.wild", "extras.ice"]) },
      { icon: "levels", label: _t("modes"), html: list(["modes.levels", "modes.sprint", "modes.days", "modes.daily"]) },
      { icon: "trophy", label: _t("missions"), html: missionList() },
      { icon: "shop", label: _t("sparks"), html: "<p>" + _t("sparks.how") + "</p>" },
      state === "menu" && GameNav.language(),
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function toMenu() {
  keep();
  session++;
  resetPicks(); syncSel();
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
  const g = make(variant, 7);
  game = g; kind = "run"; ref = null;
  document.body.dataset.variant = variant;
  layout();
  R.setGame(g);
  redraw();
}

$("confirmYes").addEventListener("click", () => { $("confirm").close(); const f = confirmed; confirmed = null; if (f) f(); });
$("confirmNo").addEventListener("click", () => { confirmed = null; $("confirm").close(); });

document.addEventListener("visibilitychange", () => { if (document.hidden) { keep(); if (state === "play") setState("pause"); } });
addEventListener("resize", () => { if (!game) return; layout(); redraw(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); redraw(); });

// ---- Start: the menu over a board ---------------------------------------------------------------------------
refreshMenu();
setState("menu");
showBehind();

window.Tenfold = {
  get state() { return state; }, get game() { return game; }, get kind() { return kind; }, get variant() { return variant; },
  get ref() { return ref; }, get par() { return par; }, get used() { return used; }, get hinted() { return hinted; },
  get busy() { return R.busy(now()); }, get sel() { return sel; }, get selTray() { return selTray; }, get clearArmed() { return armed === "clear"; },
  start, newRun, toMenu, deal, holdTap, helpHint, helpUndo, helpClear, orderTap, tapStack,
  get sparks() { return save.sparks; }, set sparks(n) { save.sparks = n; writeSave(); updateHud(); updateTools(); },
  get save() { return save; },
  /** Page points for the tests' taps. */
  stackPoint: (i) => R.stackTop(i), trayPoint: (k) => R.trayPoint(k), topRun,
  get renderer() { return R; },
};
