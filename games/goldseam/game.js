// Goldseam: the app shell. Fingers (picking up shards, turning the pot), the HUD, hints, the lobby (daily pot, the
// next pot, the pots so far, the shelf), the result, sound and saving. The rules are in src/core.js, the pots in
// src/pots.js, and src/scene.js draws the bench.
//
// Saves under "goldseam.v1" in localStorage: the highest pot open, each pot's stars, the pot on the bench, the daily
// (and the days that were mended, for the shelf), tips seen and the switches.
import { Game, GOLD } from "./src/core.js";
import { levelPot, dailyPot, PARCELS, STORIES } from "./src/pots.js";
import { Bench } from "./src/scene.js";
import { Sound } from "./src/audio.js";
import { hash32 } from "./src/rng.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const STAR = '<svg viewBox="0 0 24 24" class="{c}" aria-hidden="true"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';
const stars = (n) => [0, 1, 2].map((i) => STAR.replace("{c}", i < n ? "on" : "")).join("");

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "goldseam.v1";
function loadSave() {
  const fresh = {
    sound: true, haptics: true,
    level: 1, stars: {}, lvRun: null,
    daily: { date: "", stars: 0, streak: 0, last: "", run: null, mended: {} },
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
let state = "menu";            // menu | shelf | play | pause | over | view
let kind = "level";            // level | daily
let levelN = 1, day = "";
let game = null;
let session = 0, raf = 0, toastTimer = 0;
const sound = new Sound();
sound.on = save.sound;
const cv = $("cv");
const B = new Bench(cv);
B.onKick = kick;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const today = () => dateStr(new Date());
const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dateStr(d); };
const spec = () => (kind === "daily" ? dailyPot(day) : levelPot(levelN));
const potName = (s) => _t("pot." + s.id);
const story = (s) => _t(s.later ? "later." + (hash32("goldseam.story", s.key) % 10) : "story." + s.id);

// ---- Starting, resuming and keeping a pot -----------------------------------------------------------------------
function start(k, n = levelN, fresh = false) {
  sound.unlock();
  session++;
  kind = k; if (k === "level") levelN = n; else day = today();
  dropAll(); hush();
  const S = spec(), kept = k === "level" ? (save.lvRun && save.lvRun.n === n ? save.lvRun : null) : (save.daily.run && save.daily.run.date === day ? save.daily.run : null);
  game = null;
  if (kept && !fresh) { try { game = new Game(S).load(kept.g); } catch (e) { game = null; } }
  if (!game || game.done) game = new Game(S);
  sound.pot(S.parcel, game.log.length);
  setState("play");
  updateHud();
  B.setGame(game);
  layout();
  keep(); tips();
}
function tips() {
  const S = game.spec, show = (key, ms) => { if (save.tips[key]) return false; save.tips[key] = 1; writeSave(); toast(_t(key), ms); return true; };
  if (show("tip.1", 7000)) return;
  if (S.turned && show("tip.turned", 6500)) return;
  if (S.borrowed && show("tip.borrowed", 7000)) return;
  if (S.lost) show("tip.lost", 7000);
}
function again() { start(kind, levelN, true); }
/** Store the pot on the bench, so leaving the page or the app never loses it. */
function keep() {
  if (!game || (state !== "play" && state !== "pause")) return;
  const rec = game.done || (!game.log.length && !game.slips && !game.hints) ? null : { g: game.toJSON() };
  if (kind === "level") save.lvRun = rec ? { ...rec, n: levelN } : null;
  else save.daily.run = rec ? { ...rec, date: day } : null;
  writeSave();
}

// ---- Fingers --------------------------------------------------------------------------------------------------
// One finger on the cloth: tap = a quarter turn, up (or any way that isn't scrolling) = pick up. One finger
// elsewhere: turn the pot. A second finger while holding a shard turns the shard; two beside the pot pinch.
const fingers = new Map();
let hand = null, longPress = 0; // hand: the pointer id that holds a shard
const canAct = () => state === "play" && game && !game.done;
const canLook = () => state === "play" || state === "over" || state === "view";
const lift = (e) => (e.pointerType === "mouse" ? 0 : 66);
function pickUp(f) {
  if (hand !== null || !canAct() || !B.items.get(f.item) || B.items.get(f.item).where !== "tray") return;
  clearTimeout(longPress);
  f.mode = "hold"; hand = f.id;
  B.pick(f.item, f.x, f.y, f.lift);
  hush(); sound.play("grab"); haptic(8);
}
function turnShard(i) { if (game.rotate(i)) { B.turned(i); sound.play("turn"); haptic(6); keep(); } }
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canLook() || (e.pointerType === "mouse" && e.button !== 0 && hand === null)) return;
  if (hand !== null) { turnShard(B.held.it.id); return; }
  cv.setPointerCapture?.(e.pointerId);
  const f = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: e.timeStamp, mode: "orbit", item: null, lift: lift(e), moved: false };
  fingers.set(f.id, f);
  B.stop();
  if (canAct() && B.inTray(f.x, f.y)) {
    f.mode = "tray"; f.item = B.itemAt(f.x, f.y);
    if (f.item !== null) longPress = setTimeout(() => { if (f.mode === "tray" && !f.moved && fingers.has(f.id)) pickUp(f); }, 260);
  } else B.turning = true;
});
cv.addEventListener("pointermove", (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  const dx = e.clientX - f.x, dy = e.clientY - f.y, dt = Math.max(0.001, (e.timeStamp - f.t) / 1000), wx = e.clientX - f.x0, wy = e.clientY - f.y0;
  f.x = e.clientX; f.y = e.clientY; f.t = e.timeStamp;
  if (f.mode === "hold") { B.move(f.x, f.y); return; }
  if (f.mode === "tray") {
    if (Math.hypot(wx, wy) < 9) return;
    f.moved = true; clearTimeout(longPress);
    if (f.item !== null && (B.scrollMax <= 0 || -wy > Math.abs(wx) * 0.7 || !B.inTray(f.x, f.y))) pickUp(f);
    else if (B.scrollMax > 0) { f.mode = "slide"; B.sliding = true; B.slide(dx); }
    return;
  }
  if (f.mode === "slide") { B.slide(dx); return; }
  const others = [...fingers.values()].filter((o) => o !== f && o.mode === "orbit");
  if (others.length) { const o = others[0], was = Math.hypot(f.x - dx - o.x, f.y - dy - o.y), is = Math.hypot(f.x - o.x, f.y - o.y); if (was > 20) zoom(is / was); return; }
  B.orbit(dx, dy, dt);
});
function zoom(k) { B.zoom = Math.min(2.2, Math.max(1, B.zoom * k)); B.frameCamera(); B.kick(); }
function up(e, cancelled) {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  fingers.delete(f.id); clearTimeout(longPress);
  B.turning = [...fingers.values()].some((o) => o.mode === "orbit"); B.sliding = false;
  if (f.mode === "orbit" && e.timeStamp - f.t > 70) B.yawV = 0;
  if (f.mode === "hold") { hand = null; letGo(cancelled); }
  else if (f.mode === "tray" && !f.moved && f.item !== null && !cancelled) { if (game.spec.turned) turnShard(f.item); else if (f.item < GOLD) { sound.play("turn"); } }
  B.kick();
}
cv.addEventListener("pointerup", (e) => up(e, false));
cv.addEventListener("pointercancel", (e) => up(e, true));
cv.addEventListener("contextmenu", (e) => e.preventDefault());
cv.addEventListener("wheel", (e) => {
  e.preventDefault();
  if (hand !== null) { if (Math.abs(e.deltaY) > 10 && e.timeStamp - (cv.wheelT || 0) > 180) { cv.wheelT = e.timeStamp; turnShard(B.held.it.id); } }
  else if (canAct() && B.inTray(e.clientX, e.clientY)) B.slide(-(e.deltaX || e.deltaY));
  else if (canLook()) zoom(Math.exp(-e.deltaY * 0.0012));
}, { passive: false });
addEventListener("keydown", (e) => { if ((e.key === "r" || e.key === "R") && hand !== null && B.held) turnShard(B.held.it.id); });
/** Whatever is in the hand goes back (a call, the menu, another pot). */
function dropAll() {
  clearTimeout(longPress);
  if (B.held) B.giveBack(B.release().id, false);
  fingers.clear(); hand = null; B.turning = B.sliding = false;
}

function letGo(cancelled) {
  const r = B.release();
  if (!r) return;
  if (!r.hit || cancelled || !canAct()) { B.giveBack(r.id, false); sound.play("back"); return; }
  const d = game.drop(r.id, r.hit.u, r.hit.q);
  if (d.what === "set") {
    B.set(r.id, d.at, d.seams, () => sound.play("gold"));
    sound.play("set"); haptic(18);
    if (kind === "level" && levelN === 1 && game.log.length === 1 && !save.tips["tip.turnpot"]) { save.tips["tip.turnpot"] = 1; toast(_t("tip.turnpot"), 4500); }
    if (game.done) { const id = session; keepDone(); later(1.5, id, celebrate); }
  } else {
    B.giveBack(r.id, d.what !== "none");
    if (d.what === "none") sound.play("back");
    else {
      const wrong = d.what === "slip" || d.what === "turned" || d.what === "kept";
      sound.play(wrong ? "slip" : "loose"); haptic(wrong ? 30 : 12);
      toast(_t("drop." + d.what), d.what === "slip" ? 1400 : 3000);
    }
  }
  keep(); updateHud();
}
$("btnHint").addEventListener("click", () => {
  if (!canAct() || hand !== null) return;
  const h = game.next();
  if (!h) return;
  game.hints++;
  if (h.item < GOLD && game.turn[h.item]) { B.turned(h.item); game.turn[h.item] = 0; }
  B.hint(h.item, h.at);
  toast(_t("toast.hint"), 2800); sound.play("hint");
  keep(); updateHud();
});

// ---- HUD ----------------------------------------------------------------------------------------------------
function updateHud() {
  if (!game) return;
  const n = game.count, a = n - game.left, S = game.spec;
  $("hudName").textContent = potName(S);
  $("hudLevel").textContent = (kind === "daily" ? _t("daily") : _t("level", { n: levelN })) + " · " + _t("hud", { a, b: n });
  const st = game.stars();
  $("hudStars").innerHTML = stars(st); $("hudStars").setAttribute("aria-label", _t("hud.stars", { s: st }));
  const bar = $("hudBar"); bar.firstElementChild.style.width = (100 * a) / n + "%";
  bar.setAttribute("aria-valuemax", n); bar.setAttribute("aria-valuenow", a); bar.setAttribute("aria-label", _t("hud", { a, b: n }));
}
function toast(text, ms = 1800) {
  const el = $("toast");
  el.textContent = text; el.classList.add("on");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}
function hush() { clearTimeout(toastTimer); $("toast").classList.remove("on"); }
function later(sec, id, fn) { setTimeout(() => { if (id === session) fn(); }, sec * 1000); }

// ---- Frame loop: only while something moves ------------------------------------------------------------------
function frame(ts) {
  raf = 0;
  B.draw(ts);
  if (B.busy() && !document.hidden) raf = requestAnimationFrame(frame);
}
function kick() { if (!raf && !document.hidden && state !== "menu" && state !== "shelf") raf = requestAnimationFrame(frame); }

// ---- Screens ------------------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.className = "state-" + s + (innerWidth > innerHeight * 1.15 ? " side" : "");
  $("menu").hidden = s !== "menu"; $("shelf").hidden = s !== "shelf"; $("result").hidden = s !== "over" && s !== "view";
  if (s === "pause") nav.open(); else if (nav.isOpen()) nav.close();
  cv.style.visibility = s === "menu" || s === "shelf" ? "hidden" : "";
  placeNav();
}
/** Upright: the cloth lies below the pot. On its side: to the right of it. */
function layout() {
  const W = innerWidth, H = innerHeight, side = W > H * 1.15, top = Math.round($("hudBar").getBoundingClientRect().bottom || 80) + 6, cloth = $("cloth").style;
  document.body.classList.toggle("side", side);
  const inset = parseFloat(getComputedStyle($("tools")).right) - 12 || 0;
  if (state === "over" || state === "view") {
    const c = $("result").firstElementChild, h = c.offsetHeight;
    B.layout(side ? { x: 0, y: 50, w: W * 0.54, h: H - 60 } : { x: 0, y: 58, w: W, h: Math.max(180, H - h - 12 - 66) }, null);
    return;
  }
  let t;
  if (side) { const w = Math.round(Math.min(W * 0.42, H * 1.1)); t = { x: W - w, y: 0, w, h: H }; document.body.style.setProperty("--cloth", w + "px"); }
  else { const h = Math.round(Math.min(Math.max(170, H * (game.count > 11 ? 0.32 : 0.27)), 320)); t = { x: 0, y: H - h, w: W, h }; }
  Object.assign(cloth, { left: t.x + "px", top: t.y + "px", width: t.w + "px", height: t.h + "px" });
  const tool = $("tools").style;
  tool.bottom = side ? "12px" : H - t.y + 10 + "px"; tool.right = side ? t.w + 12 + "px" : "";
  const safe = side ? inset : Math.min(20, parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--sab")) || 0);
  B.layout(side ? { x: 0, y: top, w: W - t.w, h: H - top - 8 } : { x: 0, y: top, w: W, h: t.y - top - 14 }, side ? { ...t, w: t.w - safe } : { ...t, h: t.h - safe });
}

/** The last shard is in. Saved at once: whatever happens during the show, the pot is mended. */
function keepDone() {
  const st = game.stars();
  if (kind === "level") {
    save.lvRun = null; save.stars[levelN] = Math.max(save.stars[levelN] || 0, st); save.level = Math.max(save.level, levelN + 1);
  } else {
    const d = save.daily, prev = d.date === day ? d.stars : 0;
    if (!prev && d.last !== day) { const y = new Date(day + "T12:00"); y.setDate(y.getDate() - 1); d.streak = d.last === dateStr(y) ? d.streak + 1 : 1; d.last = day; }
    d.date = day; d.stars = Math.max(prev, st); d.run = null; d.mended[day] = d.stars;
  }
  writeSave();
}
function celebrate() { hush(); B.celebrate(); sound.play("done"); haptic(40); later(2.3, session, finish); }
function finish() {
  if (!game || state === "over") return;
  if (!game.done) return;
  dropAll();
  const st = game.stars(), S = game.spec, d = save.daily;
  $("resultEyebrow").textContent = kind === "daily" ? _t("daily") + (d.streak > 1 && d.last === day ? " · " + _t("daily.streak", { n: d.streak }) : "") : _t("level", { n: levelN }) + " · " + _t("from", { p: _t("parcel." + S.parcel) });
  $("resultTitle").textContent = potName(S);
  $("resultStars").innerHTML = stars(st); $("resultStory").textContent = story(S);
  $("resultNote").textContent = _t(st === 3 ? "res.three" : st === 2 ? "res.two" : "res.one");
  const main = $("resultMain"), alt = $("resultAlt");
  if (kind === "level") { main.textContent = _t("next"); main.onclick = () => start("level", levelN + 1); alt.textContent = st < 3 ? _t("retry") : _t("menu"); alt.onclick = st < 3 ? again : toMenu; }
  else { main.textContent = _t("menu"); main.onclick = toMenu; alt.textContent = _t("retry"); alt.onclick = again; }
  setState("over");
  layout();
  B.idleSpin = B.reduced ? 0 : 9;
  main.focus({ preventScroll: true, focusVisible: false });
}

// ---- The shelf --------------------------------------------------------------------------------------------------
const pictures = new Map(); // key -> canvas
function mended() {
  const out = Object.keys(save.stars).map(Number).sort((a, b) => b - a).map((n) => ({ n, spec: () => levelPot(n), key: "L" + n, stars: save.stars[n], tag: _t("level", { n }) }));
  const days = Object.keys(save.daily.mended).sort().reverse().map((d) => ({ d, spec: () => dailyPot(d), key: "D" + d, stars: save.daily.mended[d], tag: new Date(d + "T12:00").toLocaleDateString(I18n.lang, { day: "numeric", month: "short" }) }));
  return [...days.slice(0, 1), ...out, ...days.slice(1)];
}
let queue = [], painting = 0;
/** Pictures are drawn one at a time, when they come into view, so the shelf opens at once. */
function wantPicture(m, el) { const c = pictures.get(m.key); if (c) { el.replaceChildren(c.isConnected ? copy(c) : c); return; } queue.push([m, el]); if (!painting) painting = setTimeout(paintNext, 30); }
function copy(c) { const k = document.createElement("canvas"); k.width = c.width; k.height = c.height; k.getContext("2d").drawImage(c, 0, 0); return k; }
function paintNext() {
  painting = 0;
  let job; while ((job = queue.shift()) && !job[1].isConnected);
  if (!job || (state !== "menu" && state !== "shelf")) { queue = []; return; }
  const c = B.picture(job[0].spec(), 224);
  pictures.set(job[0].key, c); job[1].replaceChildren(c.isConnected ? copy(c) : c);
  if (queue.length) painting = setTimeout(paintNext, 16);
}
const inView = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { inView.unobserve(e.target); wantPicture(e.target.pot, e.target); } }), { rootMargin: "120px" });
function openShelf() {
  const all = mended();
  $("shelfText").textContent = all.length === 1 ? _t("shelf.text1") : all.length ? _t("shelf.text", { n: all.length }) : _t("shelf.empty");
  $("shelfRows").replaceChildren(...all.map((m) => {
    const b = document.createElement("button"), pic = document.createElement("span"), s = document.createElement("small");
    b.type = "button"; b.className = "potcell"; pic.className = "pic"; pic.pot = m; s.textContent = m.tag;
    b.setAttribute("aria-label", potName(m.spec()) + ", " + m.tag); b.onclick = () => look(m); b.append(pic, s); inView.observe(pic);
    return b;
  }));
  setState("shelf");
}
/** Take a mended pot off the shelf. */
function look(m) {
  session++; dropAll();
  const S = m.spec();
  game = new Game(S);
  $("resultEyebrow").textContent = m.d ? _t("daily") + " · " + m.tag : m.tag + " · " + _t("from", { p: _t("parcel." + S.parcel) });
  $("resultTitle").textContent = potName(S); $("resultStars").innerHTML = stars(m.stars); $("resultStory").textContent = story(S); $("resultNote").textContent = "";
  const main = $("resultMain"), alt = $("resultAlt");
  main.textContent = _t("back"); main.onclick = openShelf;
  alt.textContent = _t("retry"); alt.onclick = () => { if (m.d) { if (m.d === today()) start("daily", 0, true); else { openShelf(); } } else start("level", m.n, true); };
  alt.hidden = !!m.d && m.d !== today();
  setState("view");
  B.setGame(game, true); layout();
  B.idleSpin = B.reduced ? 0 : 12; B.kick();
}

// ---- The lobby ----------------------------------------------------------------------------------------------
const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.5h8M9 3.5c0 3-4.5 4.5-4.5 9.2 0 4 2.6 6.4 4.5 7.8h6c1.9-1.4 4.5-3.8 4.5-7.8C19.5 8 15 6.5 15 3.5"/><path d="M5 11l4.5 2-1 3 4-1.5 1.5-5 4.5 1.5M12.5 14.5l2 5.5"/></svg>';
function what(S) {
  const p = [_t("shards", { n: S.shards })];
  if (S.lost) p.push(S.lost === 1 ? _t("lost1") : _t("lostN", { n: S.lost }));
  if (S.borrowed) p.push(S.borrowed === 1 ? _t("borrowed1") : _t("borrowedN", { n: S.borrowed }));
  return p.join(" · ");
}
function shelfCard() {
  const all = mended(), b = document.createElement("button"), txt = document.createElement("span"), t = document.createElement("b"), s = document.createElement("small"), pots = document.createElement("span");
  b.type = "button"; b.className = "shelfcard"; b.id = "btnShelf"; b.onclick = () => { sound.unlock(); openShelf(); };
  t.textContent = _t("shelf"); s.textContent = !all.length ? _t("shelf.empty") : all.length === 1 ? _t("shelf.one") : _t("shelf.n", { n: all.length });
  txt.append(t, s); pots.className = "pots";
  for (const m of all.slice(0, 3)) { const p = document.createElement("span"); pots.append(p); p.pot = m; inView.observe(p); }
  b.append(txt, pots);
  return b;
}
function refreshMenu() {
  const d = save.daily, date = today(), doneToday = d.date === date && d.stars > 0, going = d.run && d.run.date === date;
  let total = 0;
  for (const k in save.stars) total += save.stars[k];
  const run = save.lvRun, n = run ? run.n : Math.max(1, save.level), S = levelPot(n);
  $("lobby").replaceChildren(
    GameLobby.daily({
      eyebrow: _t("daily"), title: _t("daily.title"),
      meta: going ? _t("daily.going") : doneToday ? _t("daily.done", { s: d.stars }) : d.streak && d.last === yesterday() ? _t("daily.keep", { n: d.streak }) : _t("daily.note"),
      icon: ICON, done: doneToday, label: going ? _t("resume") : doneToday ? _t("again") : _t("play"), onClick: () => start("daily"),
    }),
    GameLobby.play({
      eyebrow: _t("level", { n }) + " · " + _t("from", { p: _t("parcel." + S.parcel) }), title: potName(S),
      text: run ? _t("going.text", { a: run.g.l.length, b: S.shards }) : what(S),
      action: { label: run ? _t("resume") : _t("play"), onClick: () => start("level", n) },
      more: run ? [{ label: _t("restartPot"), onClick: () => start("level", n, true) }] : [],
      stats: [[Object.keys(save.stars).length, _t("mended")], [total, _t("lobby.stars")]],
    }),
    shelfCard(),
    GameLobby.levels({ last: save.level, next: save.level, stars: (k) => save.stars[k] || 0, onPick: (k) => start("level", k, !(save.lvRun && save.lvRun.n === k)) }),
  );
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Goldseam"),
  onOpen: () => { if (state === "play") { dropAll(); keep(); setState("pause"); } },
  onClose: () => { if (state === "pause") { setState("play"); kick(); } },
  items: () => {
    const inGame = state === "pause";
    return [
      inGame && { icon: "play", label: _t("resume"), onSelect() {} },
      inGame && { icon: "restart", label: _t("restartPot"), onSelect() { again(); } },
      { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
      { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
      { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4, 5].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
      state === "menu" && GameNav.language(),
    ];
  },
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function toMenu() { session++; dropAll(); hush(); keep(); $("resultAlt").hidden = false; B.clearPot(); setState("menu"); refreshMenu(); }
function placeNav() {
  if (state !== "view") $("resultAlt").hidden = false;
  if (state === "menu" || state === "shelf") { navBar.append(nav.back, nav.menu); if (state === "menu") nav.setBack(); else nav.setBack(toMenu, _t("backToMenu")); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(state === "view" ? openShelf : toMenu, _t(state === "view" ? "back" : "backToMenu")); }
}

document.addEventListener("visibilitychange", () => {
  if (document.hidden) { dropAll(); keep(); if (state === "play" && !game.done) setState("pause"); } else kick();
});
addEventListener("resize", () => { if (state !== "menu" && state !== "shelf") layout(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (state !== "menu" && state !== "shelf") layout(); });
cv.addEventListener("webglcontextrestored", () => location.reload()); // the phone took the graphics away: the pot is saved

setState("menu");
refreshMenu();
B.load();

window.Goldseam = {
  get state() { return state; }, get game() { return game; }, get kind() { return kind; }, get level() { return levelN; }, get save() { return save; },
  /** Something is still moving (a shard on its way, gold running). */
  get busy() { return !B.settled; },
  bench: B, start, again, toMenu, finish, openShelf, parcels: PARCELS, stories: STORIES,
  /** What to do next, as the hint would say it: { item, at }. */
  next: () => game.next(),
  /** Turn the pot so that place `at` faces you. */
  face(at) { if (!B.pot.V.dish) { B.yaw = -game.F.cells[at].c[0]; B.yawTo = null; B.yawV = 0; B.pitch = 0.24; } B.update(0.001); B.kick(); },
  /** Page points for the tests' fingers: a tray item, and the middle of a shard's place. */
  itemPoint: (id) => { const it = B.items.get(id); return [it.slot.x - B.scroll, -it.slot.y]; },
  placePoint: (at) => { const v = B.worldOf(game.F.cells[at].home.p).project(B.cam); return [((v.x + 1) / 2) * innerWidth, ((1 - v.y) / 2) * innerHeight]; },
};
