// Patience Parlour: the app shell. Tapping and dragging cards, the HUD (moves and the clock; points in
// TriPeaks), free undo and hints, Finish, the lobby (a daily deal per game, the five games and their
// rules, the deal in progress), the result, the table's look, sound and saving. The rules of each game live
// in src/variants/, deals and the game in progress in src/table.js; src/render.js draws them.
//
// Saves under "patience-parlour.v1" in localStorage: the game and rules last chosen, the next deal number
// per game, the deal in progress per game (as its moves), wins and best times, the dailies, and the switches.
import { VARIANTS, ORDER, CHOICES, DAILY_OPT, Table, listKey, dailyDeal } from "./src/table.js";
import { Renderer, FELTS, BACKS } from "./src/render.js";
import { Sound } from "./src/audio.js";
import { solve } from "./src/solver.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const HINT_BUDGET = 6000; // positions the solver may look at for a hint (a few dozen milliseconds on a phone)

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "patience-parlour.v1";
function loadSave() {
  const fresh = {
    variant: "klondike", opt: { klondike: "1", spider: "2" },
    next: {}, runs: {}, stats: {},
    daily: { date: "", won: {}, runs: {}, streak: 0, last: "" },
    sound: true, haptics: true, felt: "green", back: "burgundy", tips: {},
  };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") for (const k in fresh) {
      if (!(k in s)) continue;
      fresh[k] = fresh[k] && typeof fresh[k] === "object" && s[k] && typeof s[k] === "object" ? Object.assign(fresh[k], s[k]) : s[k];
    }
  } catch (e) { /* storage blocked or broken: start fresh */ }
  if (!VARIANTS[fresh.variant]) fresh.variant = "klondike";
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";           // menu | play | pause | over
let kind = "deal";            // deal | daily
let table = null;
let press = null;             // a finger on a card: { pile, i, n, x0, y0, dx, dy, moved }
let pid = null, raf = 0, toastTimer = 0, session = 0, finishing = false;
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
R.setStyle(save.felt, save.back);
const now = () => performance.now() / 1000;
const fmt = (n) => Number(n).toLocaleString(I18n.lang);
const clock = (sec) => { sec = Math.round(sec); const m = Math.floor(sec / 60), s = sec % 60; return m >= 60 ? `${Math.floor(m / 60)}:${String(m % 60).padStart(2, "0")}:${String(s).padStart(2, "0")}` : `${m}:${String(s).padStart(2, "0")}`; };
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const today = () => dateStr(new Date());
const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dateStr(d); };
const variant = () => save.variant;
const optOf = (v) => (CHOICES[v].includes(save.opt[v]) ? save.opt[v] : CHOICES[v][0]);
const stats = (lk) => (save.stats[lk] = save.stats[lk] || { played: 0, won: 0, best: 0, fewest: 0 });
const vname = (v) => _t("v." + v);
const optName = (v, o) => (o ? _t(`o.${v}.${o}`) : "");

// ---- Starting, resuming and keeping a game ------------------------------------------------------------------
function applyFelt() {
  const [a, b] = FELTS[save.felt] || FELTS.green;
  document.documentElement.style.setProperty("--felt-1", a);
  document.documentElement.style.setProperty("--felt-2", b);
  document.querySelector('meta[name="theme-color"]').setAttribute("content", b);
}
/** Start or resume. k: "deal" (the variant's own deals) or "daily". fresh: a new deal (or n: this deal again). */
function start(k = "deal", { fresh = false, n = null } = {}) {
  sound.unlock();
  session++;
  kind = k;
  const v = variant(), o = k === "daily" ? DAILY_OPT[v] : optOf(v), lk = listKey(v, o);
  press = null; pid = null; finishing = false;
  clearTimeout(toastTimer); $("toast").classList.remove("on");
  let kept = k === "daily" ? (save.daily.date === today() ? save.daily.runs[v] : null) : save.runs[lk];
  table = null;
  if (kept && !fresh && n == null) {
    try { table = Table.load(kept); } catch (e) { table = null; }
    if (table && table.won) table = null;
  }
  let dealt = false;
  if (!table) {
    let num = n;
    if (num == null) {
      if (k === "daily") num = dailyDeal(v, today());
      else { num = save.next[lk] || 1; save.next[lk] = num + 1; }
    }
    table = new Table(v, o, num);
    dealt = true;
    sound.play({ type: "deal" });
  }
  setState("play");
  layout();
  R.setTable(table, dealt, now());
  keep();
  updateHud(); updateTools();
  if (!save.tips[v]) { save.tips[v] = 1; writeSave(); toast(_t("tip." + v), 4200); }
  kick();
}
/** Store the game in progress, so leaving the page or the app never loses it. */
function keep() {
  if (!table) return;
  const live = !table.won && !table.over && table.log.length > 0;
  const rec = live ? table.toJSON() : null;
  if (kind === "daily") {
    if (save.daily.date !== today()) { save.daily.date = today(); save.daily.won = {}; save.daily.runs = {}; }
    if (rec) save.daily.runs[table.v] = rec; else delete save.daily.runs[table.v];
  } else if (rec) save.runs[listKey(table.v, table.o)] = rec;
  else delete save.runs[listKey(table.v, table.o)];
  writeSave();
}

// ---- Playing ------------------------------------------------------------------------------------------------
const canAct = () => state === "play" && table && !table.won && !finishing;
/** Play a move, with sounds and effects. Returns true when it was legal. */
function play(m, { quiet = false } = {}) {
  if (!canAct() || !table.legal(m)) return false;
  const V = table.V, before = table.s, t = now();
  const runs = before.done ? before.done.length : 0;
  // Where pairs were, for the sparkle (Pyramid), before they go.
  const spots = m.k === "pair" ? [R.pileCenter(m.a), R.pileCenter(m.b)] : m.k === "king" ? [R.pileCenter(m.a)] : [];
  const firstMove = table.moves === 0;
  const autos = table.play(m);
  if (firstMove) { stats(listKey(table.v, table.o)).played++; }
  R.picked = null; R.hint = null;
  R.layout(true, t);
  const s = table.s;
  if (!quiet) {
    if (m.k === "draw" || m.k === "deal") sound.play({ type: m.k === "deal" ? "deal" : "draw" });
    else if (m.k === "pair" || m.k === "king") { sound.play({ type: "pair" }); for (const [x, y] of spots) R.pop("spark", x, y, t); haptic(12); }
    else if (m.k === "play") {
      sound.play({ type: "chain", n: s.chain });
      if (s.chain >= 3) { const [x, y] = R.pileCenter("w"); R.pop("text", x, y - R.ch * 0.7, t, _t("fx.chain", { n: s.chain })); }
      haptic(8);
    } else if (m.t && m.t[0] === "f") { sound.play({ type: "home", rank: s.f[+m.t[1]] }); haptic(10); }
    else { sound.play({ type: "place" }); haptic(8); }
  }
  // FreeCell's automatic moves, one tick each.
  autos.forEach((a, k) => setTimeout(() => sound.play({ type: "home", rank: 4 + k }), 90 * (k + 1)));
  if (s.done && s.done.length > runs) {
    sound.play({ type: "run" }); haptic(30);
    const [x, y] = R.pileCenter("done");
    R.pop("text", x + R.cw, y - R.ch * 0.4, t, _t("fx.run"));
  }
  afterMove();
  return true;
}
function afterMove() {
  keep();
  updateHud(); updateTools();
  kick();
  if (table.won) { win(); return; }
  if (table.over) { const id = session; setTimeout(() => { if (id === session && table.over) lose(); }, 700); }
}
function nope() { sound.play({ type: "nope" }); haptic(15); }

// ---- Fingers ------------------------------------------------------------------------------------------------
const cv = $("cv");
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || pid !== null) return;
  const h = R.hit(e.clientX, e.clientY);
  if (!h) { if (R.picked) { R.picked = null; kick(); } return; }
  pid = e.pointerId;
  cv.setPointerCapture?.(e.pointerId);
  const n = table.V.grab(table.s, h.pile, h.i);
  const o = n ? R.cards.get(R.piles.find((p) => p.id === h.pile).cards[h.i]) : null;
  press = { pile: h.pile, i: h.i, n, x0: e.clientX, y0: e.clientY, dx: o ? e.clientX - o.x : 0, dy: o ? e.clientY - o.y : 0, moved: false };
});
cv.addEventListener("pointermove", (e) => {
  if (!press || e.pointerId !== pid || !press.n) return;
  if (!press.moved && Math.hypot(e.clientX - press.x0, e.clientY - press.y0) < 7) return;
  if (!press.moved) { press.moved = true; R.drag = { pile: press.pile, i: press.i, n: press.n, dx: press.dx, dy: press.dy, x: e.clientX, y: e.clientY }; sound.play({ type: "pick" }); }
  R.drag.x = e.clientX; R.drag.y = e.clientY;
  const d = dropFor(press, e.clientX - press.dx, e.clientY - press.dy);
  R.dropGlow = d && d.to[0] !== "p" ? d.to : null;
  kick();
});
function dropFor(press, x, y) {
  for (const t of R.dropTargets(x, y)) {
    if (t === press.pile) continue;
    const m = table.V.drop(table.s, press.pile, press.i, t);
    if (m) return { m, to: t };
  }
  return null;
}
function endPress(e, cancel) {
  if (!press || e.pointerId !== pid) return;
  pid = null;
  const p = press;
  press = null;
  if (p.moved) {
    const gx = R.drag.x - p.dx, gy = R.drag.y - p.dy;
    const d = cancel ? null : dropFor(p, gx, gy);
    // The cards start from where the finger left them, whether they land or go back.
    const pile = R.piles.find((q) => q.id === p.pile), t = now();
    for (let k = 0; k < p.n; k++) {
      const o = R.cards.get(pile.cards[p.i + k]);
      if (!o) continue;
      const off = pile.pos[p.i + k][1] - pile.pos[p.i][1];
      o.fx = gx; o.fy = gy + off; o.t0 = t; o.dur = 0.2;
    }
    R.busyUntil = Math.max(R.busyUntil, t + 0.25);
    R.drag = null; R.dropGlow = null;
    if (d) play(d.m);
    else { if (!cancel) nope(); kick(); }
    return;
  }
  if (!cancel) tap(p.pile, p.i);
}
cv.addEventListener("pointerup", (e) => endPress(e, false));
cv.addEventListener("pointercancel", (e) => endPress(e, true));

/** A tap: the variant says what it does. Pyramid: pick a card, then its partner. */
function tap(pile, i) {
  if (!canAct()) return;
  const V = table.V, s = table.s;
  if (V.id === "pyramid" && pile !== "s") {
    const k = V.tap(s, pile, i);
    if (k) { play(k); return; }
    if (!V.grab(s, pile, i)) { nope(); return; }
    if (R.picked === pile) { R.picked = null; kick(); return; }
    if (R.picked && play({ k: "pair", a: R.picked, b: pile })) return;
    R.picked = pile;
    sound.play({ type: "pick" });
    if (!save.tips.pick) { save.tips.pick = 1; writeSave(); toast(_t("toast.pick")); }
    kick();
    return;
  }
  const m = V.tap(s, pile, i);
  if (m) { play(m); return; }
  if (V.id === "spider" && pile === "s" && V.dealBlocked(s)) toast(_t("toast.spiderEmpty"));
  nope();
  const o = R.piles.find((p) => p.id === pile);
  if (o && o.cards.length) { const c = R.cards.get(o.cards[Math.min(i, o.cards.length - 1)]); if (c) { R.pop("spark", c.x + R.cw / 2, c.y + R.ch / 2, now()); kick(); } }
}

addEventListener("keydown", (e) => {
  if (state !== "play" || !table) return;
  if (e.key === "z" || e.key === "Z" || e.key === "u" || e.key === "U") undo();
  else if (e.key === "h" || e.key === "H") hint();
  else if (e.key === " " || e.key === "d" || e.key === "D") { const m = table.V.tap(table.s, "s", 0); if (m) play(m); }
});

// ---- Tools --------------------------------------------------------------------------------------------------
function undo() {
  if (!table || state !== "play" || finishing) return;
  if (!table.canUndo()) { toast(_t("toast.noUndo")); return; }
  table.undo();
  R.picked = null; R.hint = null;
  R.layout(true, now());
  sound.play({ type: "undo" });
  keep(); updateHud(); updateTools(); kick();
}
/** Show a good move: the solver's first move from here if it finds a win quickly, otherwise the best candidate. */
function hint() {
  if (!canAct()) return;
  const V = table.V, s = table.s;
  let m = null;
  const r = solve(V, s, HINT_BUDGET);
  if (r.ok && r.moves.length) m = r.moves[0];
  else m = V.next(s)[0] || null;
  if (!m) { toast(_t("toast.noHint"), 2600); nope(); return; }
  table.hints++;
  if (m.d) m = { k: "draw" }; // Klondike: the card it wants is further down the stock
  const last = (p) => { const q = R.piles.find((x) => x.id === p); return q ? Math.max(0, q.cards.length - 1) : 0; };
  let h;
  if (m.k === "draw" || m.k === "deal") h = { from: [["s", 0]], to: null };
  else if (m.k === "pair") h = { from: [[m.a, last(m.a)], [m.b, last(m.b)]], to: null };
  else if (m.k === "king") h = { from: [[m.a, 0]], to: null };
  else if (m.k === "play") h = { from: [[m.a, 0]], to: "w" };
  else h = { from: [[m.f, m.i != null ? m.i : last(m.f)]], to: m.t };
  R.hint = { ...h, t0: now() };
  sound.play({ type: "hint" });
  keep();
  kick();
}
/** Every card home, one after another. */
function finish() {
  if (!canAct() || !table.V.finishable(table.s)) return;
  finishing = true;
  updateTools();
  const id = session;
  const step = () => {
    if (id !== session) return;
    const m = table.V.finishMove(table.s);
    if (!m) { finishing = false; afterMove(); return; }
    table.play(m);
    R.layout(true, now());
    sound.play({ type: "home", rank: table.s.f[+m.t[1]] });
    kick();
    if (table.won) { finishing = false; afterMove(); return; }
    setTimeout(step, 70);
  };
  step();
}
function newDeal() {
  if (!table) return;
  if (kind === "daily") { toMenu(); return; }
  start("deal", { fresh: true });
}
$("undoBtn").addEventListener("click", () => { sound.unlock(); undo(); });
$("hintBtn").addEventListener("click", () => { sound.unlock(); hint(); });
$("newBtn").addEventListener("click", () => { sound.unlock(); newDeal(); });
$("finishBtn").addEventListener("click", () => { sound.unlock(); finish(); });
$("stuckNew").addEventListener("click", () => { sound.unlock(); newDeal(); });

// ---- HUD and tools ------------------------------------------------------------------------------------------
function updateHud() {
  if (!table) return;
  const v = table.v, o = table.o;
  $("hudTitle").textContent = [kind === "daily" ? _t("daily") : vname(v), kind === "daily" ? vname(v) : optName(v, o), _t("deal", { n: table.n })].filter(Boolean).join(" · ");
  $("hudMoves").textContent = _t("hud.moves", { n: table.moves });
  $("hudTime").textContent = clock(table.time);
  const tp = v === "tripeaks";
  $("hudScoreWrap").hidden = !tp;
  if (tp) $("hudScore").textContent = _t("hud.score", { n: fmt(table.s.score) });
}
function stuckNow() {
  if (!table || table.won || table.over || state !== "play") return false;
  const V = table.V;
  if (V.id === "pyramid" || V.id === "tripeaks") return false;
  return V.next(table.s).length === 0;
}
function updateTools() {
  const on = !!table && state !== "menu";
  $("tools").hidden = !on;
  const playing = on && state === "play" && !table.won;
  $("finishBtn").hidden = !(playing && !finishing && table.V.finishable(table.s));
  $("stuck").hidden = !(playing && stuckNow() && $("finishBtn").hidden);
  if (!on) return;
  $("undoBtn").disabled = !table.canUndo() || !playing || finishing;
  $("hintBtn").disabled = !playing || finishing;
  $("newBtn").disabled = finishing;
  $("undoBtn").setAttribute("aria-label", _t("help.undo.what"));
  $("hintBtn").setAttribute("aria-label", _t("help.hint.what"));
  $("newBtn").setAttribute("aria-label", _t("help.new.what"));
  $("finishBtn").setAttribute("aria-label", _t("finish.what"));
}
function toast(text, ms = 1800) {
  const el = $("toast");
  el.textContent = text;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}
// The clock runs while a deal is being played (from its first move) and the page is in view.
setInterval(() => {
  if (state !== "play" || document.hidden || !table || table.won || !table.moves) return;
  table.time += 1;
  $("hudTime").textContent = clock(table.time);
  if (Math.round(table.time) % 10 === 0) keep();
}, 1000);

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
  kick();
}
function layout() {
  R.top = Math.round($("hud").getBoundingClientRect().bottom);
  const tools = $("tools").getBoundingClientRect();
  R.bottom = tools.height ? Math.round(window.innerHeight - tools.top) : 84;
  R.resize();
}

function win() {
  session++;
  const id = session;
  const lk = listKey(table.v, table.o), st = stats(lk);
  const newBest = !st.best || table.time < st.best;
  st.won++;
  if (newBest) st.best = Math.round(table.time);
  if (!st.fewest || table.moves < st.fewest) st.fewest = table.moves;
  let streakNote = "";
  if (kind === "daily") {
    const d = save.daily, date = today();
    if (d.date !== date) { d.date = date; d.won = {}; d.runs = {}; }
    const firstToday = !Object.keys(d.won).length;
    d.won[table.v] = true;
    if (firstToday) { d.streak = d.last === yesterday() ? d.streak + 1 : d.last === date ? d.streak : 1; d.last = date; }
    streakNote = _t("daily.streak", { n: d.streak });
  }
  keep();
  writeSave();
  updateTools();
  setTimeout(() => { if (id !== session) return; sound.play({ type: "won" }); haptic(40); R.celebrate(now()); kick(); }, 350);
  setTimeout(() => {
    if (id !== session) return;
    $("resultEyebrow").textContent = (kind === "daily" ? _t("daily") + " · " + streakNote : vname(table.v) + (table.o ? " · " + optName(table.v, table.o) : "")) + " · " + _t("deal", { n: table.n });
    $("resultTitle").textContent = kind === "daily" ? _t("res.dailyWon") : _t("res.won");
    $("resultText").textContent = _t("res.wonText", { m: table.moves, t: clock(table.time) }) + (table.v === "tripeaks" ? " " + _t("res.score", { n: fmt(table.s.score), c: table.s.best }) : "");
    $("resultNote").textContent = newBest && st.won > 1 ? _t("res.newBest") : _t("res.best", { t: clock(st.best) });
    const main = $("resultMain"), alt = $("resultAlt");
    if (kind === "daily") { main.textContent = _t("menu"); main.onclick = toMenu; alt.textContent = _t("again"); alt.onclick = () => start("daily", { n: table.n }); }
    else { main.textContent = _t("newDeal"); main.onclick = () => start("deal", { fresh: true }); alt.textContent = _t("replay"); alt.onclick = () => start("deal", { n: table.n }); }
    setState("over");
    main.focus({ preventScroll: true, focusVisible: false });
  }, 2600);
}
function lose() {
  session++;
  sound.play({ type: "lost" });
  keep();
  const left = table.s.p.filter((c) => c >= 0).length;
  $("resultEyebrow").textContent = (kind === "daily" ? _t("daily") + " · " : "") + vname(table.v) + " · " + _t("deal", { n: table.n });
  $("resultTitle").textContent = _t("res.over");
  $("resultText").textContent = _t("res.left", { n: left }) + (table.v === "tripeaks" ? " · " + _t("hud.score", { n: fmt(table.s.score) }) : "") + ". " + _t("res.overText");
  $("resultNote").textContent = "";
  const main = $("resultMain"), alt = $("resultAlt");
  main.textContent = _t("res.retry"); main.onclick = () => start(kind, { n: table.n });
  if (kind === "daily") { alt.textContent = _t("menu"); alt.onclick = toMenu; }
  else { alt.textContent = _t("newDeal"); alt.onclick = () => start("deal", { fresh: true }); }
  setState("over");
}

// ---- The lobby ----------------------------------------------------------------------------------------------
const ICON = {
  daily: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M12 12.5l1 2 2.2.3-1.6 1.5.4 2.2-2-1-2 1 .4-2.2-1.6-1.5 2.2-.3z" fill="currentColor" stroke="none"/></svg>',
};
function refreshMenu() {
  const v = variant(), o = optOf(v), lk = listKey(v, o), st = stats(lk);
  const d = save.daily, date = today(), doneToday = d.date === date && d.won[v];
  const going = d.date === date && d.runs[v];
  const items = [
    GameLobby.daily({
      eyebrow: _t("daily") + " · " + _t("deal", { n: dailyDeal(v, date) }), title: _t("daily.title", { v: vname(v) }),
      meta: doneToday ? _t("daily.done") + (d.streak > 1 ? " · " + _t("daily.streak", { n: d.streak }) : "") : going ? _t("daily.going") : d.streak && d.last === yesterday() ? _t("daily.keep", { n: d.streak }) : _t("daily.note"),
      icon: ICON.daily, done: !!doneToday, label: going ? _t("resume") : doneToday ? _t("again") : _t("play"),
      onClick: () => start("daily", doneToday && !going ? { n: dailyDeal(v, date) } : {}),
    }),
    GameLobby.tabs({
      label: _t("variant"), value: v,
      options: ORDER.map((x) => ({ value: x, label: vname(x), note: _t("vn." + x) })),
      onChoose: (x) => { save.variant = x; writeSave(); refreshMenu(); showBehind(); },
    }),
  ];
  if (CHOICES[v].length > 1) items.push(GameLobby.choice({
    label: _t("choice"), value: o,
    options: CHOICES[v].map((x) => ({ value: x, label: optName(v, x), note: _t(`on.${v}.${x}`) })),
    onChoose: (x) => { save.opt[v] = x; writeSave(); refreshMenu(); showBehind(); },
  }));
  const run = save.runs[lk];
  const statLine = [[_t("st.of", { w: st.won, p: st.played }), _t("st.won")]];
  if (st.best) statLine.push([clock(st.best), _t("st.best")]);
  if (st.fewest) statLine.push([st.fewest, _t("st.fewest")]);
  const eyebrow = vname(v) + (o ? " · " + optName(v, o) : "");
  items.push(run ? GameLobby.play({
    eyebrow, title: _t("play.resume", { n: run.n, m: run.moves }) + " " + clock(run.time || 0), text: _t("play.resumeText"),
    action: { label: _t("resume"), onClick: () => start("deal") },
    more: [{ label: _t("newDeal"), onClick: () => start("deal", { fresh: true }) }], stats: statLine,
  }) : GameLobby.play({
    eyebrow, title: _t("deal", { n: save.next[lk] || 1 }), text: _t("vt." + v),
    action: { label: _t("play"), onClick: () => start("deal") }, stats: statLine,
  }));
  $("lobby").replaceChildren(...items);
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Patience Parlour"),
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => {
    const inGame = state === "pause";
    const v = table && state !== "menu" ? table.v : variant();
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && kind === "deal" && { icon: "restart", label: _t("newDeal"), onSelect() { start("deal", { fresh: true }); } },
      inGame && { icon: "restart", label: _t("replay"), onSelect() { start(kind, { n: table.n }); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "theme", label: _t("felt"), value: save.felt, options: Object.keys(FELTS).map((k) => ({ value: k, label: _t("felt." + k) })), onChoose(k) { save.felt = k; writeSave(); R.setStyle(save.felt, save.back); applyFelt(); kick(); } },
      { icon: "view", label: _t("back"), value: save.back, options: Object.keys(BACKS).map((k) => ({ value: k, label: _t("back." + k) })), onChoose(k) { save.back = k; writeSave(); R.setStyle(save.felt, save.back); kick(); } },
      { icon: "help", label: _t("how") + ": " + vname(v), html: "<ul class=\"how\">" + [1, 2, 3, 4].map((n) => "<li>" + _t(`how.${v}.${n}`) + "</li>").join("") + "</ul><p>" + _t("how.all") + "</p>" },
      state === "menu" && GameNav.language(),
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function toMenu() {
  session++;
  keep();
  press = null; pid = null; R.drag = null; finishing = false;
  refreshMenu();
  setState("menu");
  showBehind();
}
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
/** Behind the menu: the chosen game's first deal, quietly. */
function showBehind() {
  const v = variant();
  table = new Table(v, optOf(v), 1);
  kind = "deal";
  layout();
  R.setTable(table, false);
  kick();
}

document.addEventListener("visibilitychange", () => { if (document.hidden) { if (state === "play" || state === "pause") keep(); if (state === "play") setState("pause"); } });
addEventListener("resize", () => { if (!table) return; layout(); kick(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { R.sprites.clear(); layout(); kick(); });

// ---- Start: the menu over a table ---------------------------------------------------------------------------
applyFelt();
refreshMenu();
setState("menu");
showBehind();

window.Patience = {
  get state() { return state; }, get table() { return table; }, get kind() { return kind; },
  get busy() { return R.busy(now()); }, get save() { return save; },
  start, toMenu, play, undo, hint, finish, tap, win,
  /** Page point of card i of a pile (the part of it that shows), for the tests. */
  point: (pile, i) => R.cardCenter(pile, i),
  /** Show the table as it is now (after a test changed it directly). */
  refresh() { R.layout(false); updateHud(); updateTools(); kick(); },
  get renderer() { return R; },
};
