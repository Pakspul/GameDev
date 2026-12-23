// Nook & Cranny: the app shell. The map in the menu, looking around a scene (drag, pinch, double tap), picking
// things up, opening, keys, people who miss something, the tray, the hint, sound and saving. What is where:
// src/scene.js. The rules: src/play.js. Drawing: src/render.js. The scenes: src/scenes. The art comes from Blender
// (blender/nook, docs/HIDDEN-OBJECTS.md).
//
// A scene is one puzzle; a place on the map has three of them ("canal", "canal-2", "canal-3").
// Saves under "nook.v1": per scene the round being played, the best stars, the most ever found, how many rounds were
// finished, and whether Nook and Cranny were found; the round of the day; the switches; tips seen.
// `?dev` opens all scenes and adds switches in the menu: ring everything still hidden, and the editor.
// `?editor` starts right in the editor (src/editor.js); `?scene=mill-2` picks the scene.
import { CONFIG } from "./src/config.js";
import { View } from "./src/view.js";
import { Scene } from "./src/scene.js";
import { Play } from "./src/play.js";
import { roundOf, daily } from "./src/hide.js";
import { Renderer, sprite } from "./src/render.js";
import { Sound } from "./src/audio.js";
import { SCENES, sceneOf, puzzlesOf } from "./src/scenes/index.js";
import { mapOf, PLACES, spotsOf } from "./src/map.js";
import { tapOf, isPerson, SECRETS } from "./src/kit.js";
import { PX } from "./art/atlas.js";

const _t = I18n.t, $ = (id) => document.getElementById(id), Q = new URLSearchParams(location.search);
const DEV = Q.has("dev") || Q.has("editor");
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const svg = (d, more = "") => `<svg viewBox="0 0 24 24" aria-hidden="true" ${more}>${d}</svg>`;
const STAR = svg('<path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/>', 'class="{c}"');
const LOCK = svg('<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>', 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"');
const SUN = svg('<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>', 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"');
const starRow = (n) => [0, 1, 2].map((i) => STAR.replace("{c}", i < n ? "on" : "")).join("");
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
const button = (cls, text, f) => { const b = el("button", cls, text); b.type = "button"; b.onclick = f; return b; };

// ---- Saving ---------------------------------------------------------------------------------------------------
const SAVE_KEY = "nook.v1";
const save = { sound: true, haptics: true, air: true, living: true, scenes: {}, today: {}, tips: {} };
try {
  const s = JSON.parse(localStorage.getItem(SAVE_KEY));
  if (s && typeof s === "object") for (const k in save) if (typeof s[k] === typeof save[k] && s[k] !== null) save[k] = s[k];
} catch (e) { /* storage blocked or broken: start fresh */ }
const writeSave = () => { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } };
/** What is kept of a scene. Saves from before the map only had { run, stars }. */
function record(id) {
  const r = (save.scenes[id] ||= {});
  r.run ??= null; r.stars ??= 0; r.rounds ??= r.stars > 0 ? 1 : 0; r.best ??= 0; r.seed ??= 0; r.pair ??= {};
  return r;
}

// ---- Puzzles: which are open -----------------------------------------------------------------------------------
// The next place opens after some finds in the first puzzle of the one before; the next puzzle of a place when the
// one before it is finished.
const listed = (def) => def.things.filter((t) => t.find && !SECRETS.includes(t.o)).length;
const STEP = 20;                          // this many finds in one place open the next
const FIRSTS = SCENES.filter((s) => s.no === 1), placeOf = (id) => sceneOf(id).place;
/** The puzzle that opens this one, or undefined. */
const before = (def) => (def.no > 1 ? puzzlesOf(def.place)[def.no - 2] : FIRSTS[FIRSTS.indexOf(def) - 1]);
const after = (id) => puzzlesOf(placeOf(id))[sceneOf(id).no];
const finished = (id) => record(id).rounds > 0;
/** How many finds are still needed before it opens; 0 when it is open. */
function toOpen(id) {
  const def = sceneOf(id), b = before(def);
  if (!b || DEV || finished(b.id)) return 0;
  return Math.max(def.no > 1 ? 1 : 0, (def.no > 1 ? listed(b) : STEP) - record(b.id).best);
}
const isOpen = (id) => toOpen(id) === 0;
/** Which puzzle of a place to show: the one being played, else the first that isn't finished. */
function pick(where) {
  const open = puzzlesOf(where).filter((s) => isOpen(s.id));
  return (open.find((s) => record(s.id).run?.got > 0 && !finished(s.id)) || open.find((s) => !finished(s.id)) || open[0] || sceneOf(where)).id;
}
const part = (id) => (finished(id) ? 1 : isOpen(id) ? Math.max(0.02, Math.min(0.95, record(id).best / listed(sceneOf(id)))) : 0);
/** Today: which scene, and how far. */
function today() {
  const d = daily(new Date(), SCENES.filter((s) => isOpen(s.id)).map((s) => s.id));
  if (save.today.day !== d.day) save.today = { day: d.day, id: d.id, seed: d.seed, run: null, done: false };
  return save.today;
}

// ---- State ----------------------------------------------------------------------------------------------------
let state = "menu";                       // menu | play | pause | over | edit
let place = null, round = "place";        // the puzzle chosen (a scene's id), and which round of it: place | today
let play = null, map = null, editor = null;
let kind = null;                          // the card chosen in the tray (for the hint)
let raf = 0, tick = 0, toastTimer = 0, move = null; // move: a flick, or a glide to a place
let view = new View(22, 26), touched = performance.now(), party = 0, loadedNow = false;
const R = new Renderer($("cv")), sound = new Sound();
sound.on = save.sound; sound.air = save.air;
R.onback = () => kick();
const haptic = (ms) => { if (save.haptics) Platform.haptic(ms); };
const shown = () => (state === "menu" ? map : state === "edit" ? editor?.scene : play?.scene);
const making = (id, seed, few) => new Scene(sceneOf(id), roundOf(sceneOf(id), seed, few));

// ---- Drawing: when something changes, and gently on by itself while the picture is alive -------------------------
const alive = () => save.living && !calm.matches && !document.hidden && performance.now() - touched < 90000;
function frame(t) {
  raf = 0;
  follow();
  if (move) move = move(t);
  if (R.hint && t >= R.hint.until) R.hint = null;
  R.live = save.living && !calm.matches;
  R.party = party ? 0.3 * Math.max(0, Math.min(1, (party - t) / 900)) : 0;
  if (party && t > party) party = 0;
  const s = shown();
  if (s && loadedNow) R.draw(s, view, t);
  if (state === "menu") pins();
  if (document.hidden) return;
  if (move || R.moving) kick();
  else if (alive()) { clearTimeout(tick); tick = setTimeout(kick, 34); }
}
function kick() { clearTimeout(tick); if (!raf) raf = requestAnimationFrame(frame); }
const touch = () => { const idle = performance.now() - touched > 80000; touched = performance.now(); if (idle) kick(); };
addEventListener("pointerdown", touch, true); addEventListener("keydown", touch, true);
function layout() {
  const box = (id) => Math.round($(id).getBoundingClientRect().height);
  if (state === "menu") {
    // on a wide screen the card stands beside the map (style.css, the same rule)
    const top = Math.round($("menu").querySelector(".logo").getBoundingClientRect().bottom), side = matchMedia("(min-aspect-ratio: 11/10)").matches, room = side ? $("lobby").getBoundingClientRect().left - 16 : innerWidth;
    const h = Math.max(120, innerHeight - top - (side ? 0 : box("lobby"))), w = side ? Math.min(room, Math.round(h * 1.25)) : room;
    view.resize(Math.round((room - w) / 2), top, w, h, R.dpr, PX);
  } else {
    const top = box("hud"), dock = state === "edit" ? Math.round(document.getElementById("editor")?.getBoundingClientRect().height || 0) : box("dock");
    view.resize(0, top, innerWidth, Math.max(120, innerHeight - top - dock), R.dpr, PX);
  }
  kick();
}
/** Glide to scene point (x, y) at scale s. */
function glide(x, y, s, ms = 420) {
  const a = { cx: view.cx, cy: view.cy, s: view.s }, t0 = performance.now(), v = view;
  const b = Object.assign(new View(view.W, view.H), view, { cx: x, cy: y, s }).clamp();
  if (calm.matches) ms = 1;
  move = (t) => {
    const k = Math.min(1, Math.max(0, (t - t0) / ms));
    v.between(a, b, 1 - (1 - k) ** 3);
    return k < 1 ? move : null;
  };
  kick();
}
/** Load what a scene needs, and say so while it takes a moment. */
let loading = 0;
async function show(def, then) {
  const me = ++loading, wait = setTimeout(() => { if (me === loading) toast(_t("loading"), 60000); }, 250);
  loadedNow = false;
  try {
    if (!(await R.prepare(def))) throw new Error("no WebGL");
    clearTimeout(wait);
    if (me !== loading) return false;
    loadedNow = true;
    if ($("toast").textContent === _t("loading")) $("toast").classList.remove("on");
    then?.(); kick();
    return true;
  } catch (e) { clearTimeout(wait); if (me === loading) toast(_t("failed"), 60000); return false; }
}

// ---- Fingers ----------------------------------------------------------------------------------------------------
// The browser reports fingers one by one, and more often than it draws. So only note where they are; the picture
// follows once per frame, with all fingers at once. (Moving it per finger made a pinch shake.)
const cv = $("cv"), fingers = new Map();
let moved = false, lastTap = null, track = [], pinchAt = 0, stale = false;
const where = () => [...fingers.values()].slice(0, 2).map((f) => [f.x, f.y]);
function follow() {
  if (!stale) return;
  stale = false;
  if (moved && fingers.size && view.held && !editor?.hold) view.follow(where());
}
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (state !== "play" && state !== "menu" && state !== "edit") return;
  try { cv.setPointerCapture(e.pointerId); } catch (err) { /* already gone */ }
  follow();
  moved = fingers.size > 0;
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY });
  move = null; track = [];
  if (state === "edit") { if (fingers.size > 1) editor.up(); else if (editor.down(...view.toScene(e.clientX, e.clientY))) return; }
  view.grab(where());
});
cv.addEventListener("pointermove", (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  f.x = e.clientX; f.y = e.clientY;
  if (editor?.hold) { if (moved || Math.hypot(f.x - f.x0, f.y - f.y0) > 5) { moved = true; editor.move(...view.toScene(f.x, f.y)); } return; }
  if (!moved) {
    if (Math.hypot(f.x - f.x0, f.y - f.y0) < CONFIG.tap.slop) return;
    moved = true; view.grab(where());                    // from here on, so the first bit doesn't jump
  }
  if (fingers.size === 1) { track.push([e.timeStamp, f.x, f.y]); while (e.timeStamp - track[0][0] > 90) track.shift(); }
  stale = true; kick();
});
function lift(e) {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  follow();
  const mid = where(), px = mid.reduce((n, p) => n + p[0], 0) / mid.length, py = mid.reduce((n, p) => n + p[1], 0) / mid.length;
  if (fingers.size > 1) pinchAt = e.timeStamp;
  fingers.delete(e.pointerId);
  if (fingers.size) { track = []; view.grab(where()); return; }      // the other finger holds on, exactly where it is
  view.held = null;
  if (editor?.hold) { editor.up(); return; }
  if (state !== "play" && state !== "menu" && state !== "edit") return;
  const back = view.rest(px, py);
  if (back) { glide(back.cx, back.cy, back.s, 260); return; }
  if (e.type === "pointercancel") return;
  if (!moved) { if (state === "play") tap(e.clientX, e.clientY, e.timeStamp); else if (state === "menu") tapMap(e.clientX, e.clientY); return; }
  // a flick; but not the last finger of a pinch slipping away
  const a = track[0], z = track[track.length - 1];
  if (!a || z[0] - a[0] < 12 || e.timeStamp - z[0] > 50 || e.timeStamp - pinchAt < 250 || calm.matches) return;
  let v = [(z[1] - a[1]) / (z[0] - a[0]), (z[2] - a[2]) / (z[0] - a[0])], last = performance.now();
  if (Math.hypot(...v) < 0.2) return;
  move = (t) => {
    const dt = Math.min(40, Math.max(0, t - last)), k = Math.exp(-CONFIG.fling * dt);
    last = t; view.pan(v[0] * dt, v[1] * dt); v = [v[0] * k, v[1] * k];
    return Math.hypot(...v) > 0.02 ? move : null;
  };
  kick();
}
cv.addEventListener("pointerup", lift);
cv.addEventListener("pointercancel", lift);
cv.addEventListener("wheel", (e) => {
  if (state !== "play" && state !== "menu" && state !== "edit") return;
  e.preventDefault(); move = null;
  view.zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * 0.0016)); kick();
}, { passive: false });

/** Tap: pick up what is there, open it, hear someone out. Two quick taps on no item zoom in, or back out. */
function tap(px, py, at) {
  const [x, y] = view.toScene(px, py), [w, h] = [view.w, view.h];
  if (px < view.left || py < view.top || px > view.left + w || py > view.top + h) return;
  const twice = lastTap && at - lastTap.at < CONFIG.tap.double && Math.hypot(px - lastTap.px, py - lastTap.py) < 32, slack = Math.min(CONFIG.tap.slackMax, CONFIG.tap.slack / view.s);
  if (twice && (lastTap.did || play.scene.itemAt(x, y, slack) < 0)) {   // did: the first tap opened it, nobody sees what is in there that fast
    lastTap = null;
    if (view.zoomed) glide(view.W / 2, y, view.min);
    else {
      const s = Math.min(view.max, view.min * CONFIG.zoom.double);
      glide(x - (px - view.left - w / 2) / s, y - (py - view.top - h / 2) / s, s);
    }
    return;
  }
  const got = play.tap(x, y, slack);
  lastTap = got?.type === "find" ? null : { px, py, at, did: got?.type === "open" || got?.type === "unlock" };
  if (got?.type === "find") { found(got); return; }
  const t = got?.t;
  if (got && got.type !== "poke") haptic(8);
  if (got?.type === "open" || got?.type === "unlock") {
    sound.play(got.type === "unlock" ? "unlock" : t.opens.sound); if (got.type === "unlock") sound.play(t.opens.sound);
    if (R.hint?.t === t) R.hint = null;
    R.poke(t.i, "pop"); sparks(px, py, got.type === "unlock" ? 9 : 5, 26);
    if (got.type === "unlock") toast("🗝", 700); else tip("open");
    keep(); hud();
  } else if (got?.type === "close") { sound.play("close"); R.poke(t.i, "squash"); keep(); }
  else if (got?.type === "locked") { sound.play("rattle"); R.poke(t.i, "shake"); toast(_t("needKey")); }
  else if (got?.type === "wish") wish(t);
  else if (tapOf(t?.o || "")) {
    const [name, how] = tapOf(t.o);
    sound.play(name); R.poke(t.i, how);
    if (isPerson(t.o)) toast(_t("say." + (1 + ((said++ + t.i) % 6))), 1500);
  } else {
    sound.play("miss");
    const m = el("div", "miss");
    $("fx").append(m);
    m.animate([{ transform: `translate(${px - 15}px,${py - 15}px) scale(.3)`, opacity: 0.9 }, { transform: `translate(${px - 15}px,${py - 15}px) scale(1)`, opacity: 0 }], { duration: 300 }).finished.finally(() => m.remove());
  }
  kick();
}
let said = 0;
/** In their own words, if they have them. */
const words = (t) => { const own = `wish.${t.wants}.${t.o.split("-")[0]}`; return _t(I18n.has(own) ? own : "wish." + t.wants); };
function wish(t) { sound.play("hello"); R.poke(t.i, "hop"); toast(words(t), 3200); kick(); }
/** A tap on the map picks the nearest place. */
function tapMap(px, py) {
  const [x, y] = view.toScene(px, py), p = PLACES.map((q) => [Math.hypot(q.x - x, q.y - y), q.id]).sort((a, b) => a[0] - b[0])[0];
  if (p[0] < 7) choose(pick(p[1]));
}

// ---- A find -----------------------------------------------------------------------------------------------------
function found(got) {
  const { n, t, kind: k, left, done, who, gift } = got, [bx, by, bw, bh] = play.scene.box(t), [px, py] = view.toPage(bx + bw / 2, by + bh / 2), size = Math.max(bw, bh) * view.s;
  if (R.hint && R.hint.n === n) R.hint = null;
  haptic(14); keep();
  if (t.secret) {
    sound.play("secret"); toast(_t(k), 3000);
    record(play.scene.id).pair[k] = 1; writeSave();
    fly(t, px, py, size, [innerWidth / 2, 34], () => {});
    hud(); kick(); return;
  }
  sound.play("find", play.got); if (!left) sound.play("kind");
  const end = () => { drawTray(); if (done) finish(); };
  if (who) {
    // back to whoever missed it, if they are in the picture; their thanks, and maybe a key
    const [wx, wy] = view.toPage(who.x, who.y - who.lift - 0.8), inside = wx > view.left && wx < view.left + view.w && wy > view.top && wy < view.top + view.h;
    fly(t, px, py, size, inside ? [wx, wy] : cardOf(k), () => {
      R.poke(who.i, "hop"); sound.play("thanks"); if (inside) hearts(wx, wy);
      toast(_t("thanks." + (who.wants === "carrot" && who.kind === "snowman" ? "carrot" : 1 + (who.i % 4))) + (gift ? " " + _t("gift") : ""), 3400);
      if (gift) fly({ o: "key" }, inside ? wx : px, inside ? wy : py, 30, [38, innerHeight - $("dock").getBoundingClientRect().height - 36], () => { hud(true); tip("key"); });
      end();
    });
  } else fly(t, px, py, size, cardOf(k), () => { if (k === "key") { hud(true); if (play.scene.things.some((q) => q.opens?.lock)) tip("key"); } end(); });
  hud(); kick();
}
const tip = (name, ms = 4200) => { if (save.tips[name]) return; save.tips[name] = 1; writeSave(); setTimeout(() => toast(_t("tip." + name), ms), name === "key" ? 1200 : 500); };
function sparks(px, py, n, d) {
  for (let i = 0; i < (calm.matches ? 0 : n); i++) {
    const s = el("div", "spark"), a = (i / n) * Math.PI * 2; $("fx").append(s);
    const at = (k, sc) => `translate(${px - 4 + Math.cos(a) * d * k}px,${py - 4 + Math.sin(a) * d * k}px) scale(${sc})`;
    s.animate([{ transform: at(0, 0.4), opacity: 1 }, { transform: at(1, 1), opacity: 1, offset: 0.6 }, { transform: at(1.2, 0), opacity: 0 }], { duration: 520, easing: "ease-out" }).finished.finally(() => s.remove());
  }
}
function hearts(px, py) {
  for (let i = 0; i < (calm.matches ? 0 : 4); i++) {
    const c = sprite("heart", 22), x = px - 11 + (i - 1.5) * 13; $("fx").append(c);
    c.animate([{ transform: `translate(${x}px,${py - 20}px) scale(0)`, opacity: 1 }, { transform: `translate(${x + (i % 2 ? 7 : -7)}px,${py - 52}px) scale(1.1)`, opacity: 1, offset: 0.4 }, { transform: `translate(${x}px,${py - 100}px) scale(.8)`, opacity: 0 }], { duration: 1100, delay: i * 90, fill: "backwards", easing: "ease-out" }).finished.finally(() => c.remove());
  }
}
/** The item lifts off, and flies to a place on the page (its card in the tray, or whoever missed it). */
const cardOf = (k) => { const r = document.querySelector(`#tray [data-kind="${k}"] .pic`).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };
function fly(item, px, py, size, [tx, ty], then) {
  const big = Math.max(size, 30) * 1.5, c = sprite(item.o, big), fx = $("fx");
  const w = parseFloat(c.style.width), h = parseFloat(c.style.height), f = item.flip ? "scaleX(-1)" : "";
  const at = (x, y, s) => `translate(${x - w / 2}px,${y - h / 2}px) scale(${s}) ${f}`;
  fx.append(c);
  const ms = calm.matches ? 1 : 760;
  c.animate([
    { transform: at(px, py, size / big), offset: 0, easing: "cubic-bezier(.2,1.6,.5,1)" },
    { transform: at(px, py - 14, 1), offset: 0.34, easing: "cubic-bezier(.5,0,.7,1)" },
    { transform: at(tx, ty, 38 / big), offset: 1 },
  ], { duration: ms, fill: "forwards" }).finished.finally(() => { c.remove(); then(); });
  sparks(px, py, 9, 26 + size * 0.5);
}
$("btnHint").addEventListener("click", () => {
  if (state !== "play" || R.hint) return;
  const h = play.hint(kind);
  if (!h) return;
  const t = performance.now();
  R.hint = { ...h, t0: t, until: t + CONFIG.hint.ms };
  glide(h.x, h.y, Math.max(view.s, Math.min(view.max, view.min * CONFIG.hint.zoom)), 600);
  toast(_t(h.why ? "hint." + h.why : "hint.note"), 3000);
  sound.play("hint"); keep();
});

// ---- The tray and the bar ---------------------------------------------------------------------------------------
/** The cards: one per kind, and one for what people here have lost, with the next of them on it. */
const cards = () => [...play.scene.kinds.filter((k) => play.count(k)), ...(play.count("lost") ? ["lost"] : [])];
const asking = () => play.scene.people.filter((t) => !t.helped);
let next = 0;
function drawTray() {
  $("tray").replaceChildren(...cards().map((k) => {
    const n = play.left(k), b = button(n ? (k === kind ? "on" : "") : "done", undefined, () => {
      kind = kind === k ? null : k; drawTray();
      if (k === "lost") { const who = asking()[next++ % asking().length]; glide(who.x, who.y - 0.6, Math.max(view.s, Math.min(view.max, view.min * 2)), 600); wish(who); drawTray(); }
      else { sound.play("tap"); toast(_t("it." + k), 1100); }
    }), pic = el("span", "pic");
    b.dataset.kind = k; b.disabled = !n;
    b.setAttribute("aria-label", _t("left", { name: _t("it." + k), n }));
    b.setAttribute("aria-pressed", String(k === kind && n > 0));
    pic.append(k === "lost" ? sprite((asking()[next % (asking().length || 1)] || play.scene.people[0]).o, 46) : sprite(k, 44));
    b.append(pic, el("b", "", n || "✓"));
    return b;
  }));
}
/** "The harbour 2" */
const nameOf = (id) => _t("scene." + placeOf(id)), titleOf = (id) => `${nameOf(id)} ${sceneOf(id).no}`;
function hud(bump) {
  $("hudScene").textContent = round === "today" ? _t("today") : titleOf(play.scene.id);
  $("hudFound").textContent = _t("hud.found", { n: play.got, of: play.total });
  $("btnHint").hidden = play.done;
  const locks = play.scene.things.some((t) => t.opens?.lock && !t.open), n = play.keys;
  $("keys").hidden = !(n > 0 && locks); $("keys").lastElementChild.textContent = n; $("keys").setAttribute("aria-label", _t("keys", { n }));
  if (!$("keys").firstElementChild.firstChild) $("keys").firstElementChild.append(sprite("key", 34));
  if (bump) { $("keys").classList.remove("on"); void $("keys").offsetWidth; $("keys").classList.add("on"); }
}
function toast(text, ms = 1800) {
  $("toast").textContent = text; $("toast").classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $("toast").classList.remove("on"), ms);
}
function keep() {
  if (!play || play.scene.def.rev === "edit") return;
  if (round === "today") save.today.run = play.toJSON();
  else {
    const r = record(play.scene.id), was = SCENES.map((s) => isOpen(s.id));
    r.run = { ...play.toJSON(), got: play.got };
    if (play.got > r.best) r.best = play.got;
    if (play.done) { r.stars = Math.max(r.stars, play.stars); if (!r.counted) { r.rounds++; r.counted = true; } }
    const fresh = SCENES.find((s, k) => !was[k] && s.no === 1 && isOpen(s.id));        // (a next puzzle says so itself: finish())
    if (fresh) { save.tips.fresh = fresh.id; setTimeout(() => { sound.play("place"); toast(_t("opened", { name: nameOf(fresh.id) }), 3600); }, 900); }
  }
  writeSave();
}

// ---- Screens ----------------------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  $("menu").hidden = s !== "menu"; $("result").hidden = s !== "over";
  if (s === "pause") nav.open(); else if (nav.isOpen()) nav.close();
  if (s === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
/** Play the chosen place. how: "go" on, "fresh" (the same places again), "hide" (somewhere else), or "today". */
function start(how = "go", id = place) {
  sound.unlock();
  let few = 0, seed, run;
  if (how === "today") { const d = today(); id = d.id; round = "today"; few = 12; seed = d.seed; run = d.run; }
  else {
    const r = record(id); round = "place"; place = id;
    if (how === "hide") { r.seed = r.seed + 1; r.run = null; }
    if (how === "fresh" || how === true) r.run = null;
    if (!r.run) r.counted = false;
    seed = r.seed; run = r.run;
  }
  play = new Play(making(id, seed, few), run);
  fingers.clear(); move = null; R.hint = null; kind = null; next = 0; party = 0;
  view = new View(play.scene.w, play.scene.h);
  setState("play"); hud(); writeSave();
  sound.ambient(play.scene.def.amb);
  drawTray(); layout();                           // in this order: the tray is only as high as what's in it, and nothing may cover the canvas
  const go = () => { drawTray(); hud(); layout(); };
  show(play.scene.def, go).then((yes) => { if (yes && !save.tips.start) { save.tips.start = 1; writeSave(); toast(_t("tip.start"), 5000); } });
}
function finish() {
  if (state !== "play") return;
  if (round === "today") { save.today.done = true; save.tips.days = (save.tips.days || 0) + 1; }
  keep();
  R.hint = null; move = null; party = performance.now() + 5200;
  const id = play.scene.id, h = play.hints, more = round === "today" ? null : after(id), all = round !== "today" && puzzlesOf(placeOf(id)).every((s) => finished(s.id));
  $("resultStars").innerHTML = starRow(play.stars);
  $("resultTitle").textContent = _t(round === "today" ? "res.today" : all ? "res.place" : "res.title", { name: nameOf(id) });
  $("resultNext").hidden = !more || finished(more.id); $("resultMain").className = $("resultNext").hidden ? "primary" : "secondary";
  $("resultText").textContent = _t("res.text." + Math.min(h, 2).toString().replace("2", "n"), { h });
  $("resultPair").replaceChildren(...(round === "today" ? [] : pair(id, 30)));
  glide(view.W / 2, view.H / 2, view.min, 700);
  sound.play("done"); haptic(40);
  setState("over");
  ($("resultNext").hidden ? $("resultMain") : $("resultNext")).focus({ preventScroll: true, focusVisible: false });
}
function pair(id, size) {
  return SECRETS.map((k) => { const on = !!record(id).pair[k], s = el("span", on ? "" : "off"); s.setAttribute("role", "img"); s.setAttribute("aria-label", _t(on ? "seenHim" : "still", { name: _t(k + "Is") })); s.append(sprite(k, size)); return s; });
}
function toMenu() {
  if (editor) { editor.end(); editor = null; }
  keep(); fingers.clear(); move = null; R.hint = null; party = 0; sound.ambient(null);
  setState("menu"); openMap();
}
$("resultMain").onclick = toMenu;
$("resultNext").onclick = () => { if (state === "over") start("go", after(play.scene.id).id); };
$("resultLook").onclick = () => setState("play");

// ---- The map ----------------------------------------------------------------------------------------------------
function openMap() {
  map = new Scene(mapOf(new Set(SCENES.filter((s) => finished(s.id)).map((s) => s.id))));
  if (save.tips.fresh && isOpen(save.tips.fresh) && !(sceneOf(place).no > 1 && !finished(place))) place = save.tips.fresh;
  R.spots = spotsOf(part);
  view = new View(map.w, map.h);
  drawPins(); lobby(); layout();
  const p = PLACES.find((q) => q.id === placeOf(place)); view.cx = p.x; view.cy = p.y; view.clamp();
  return show(map.def, () => { drawPins(); lobby(); layout(); });
}
function drawPins() {
  $("pins").replaceChildren(...PLACES.map((p) => {
    // while the first puzzle isn't done: how far it is; from then on the stars of all of them
    const def = sceneOf(p.id), r = record(p.id), open = isOpen(p.id), of = listed(def), n = r.best, all = puzzlesOf(p.id), stars = all.reduce((k, s) => k + record(s.id).stars, 0);
    const b = button([p.id === placeOf(place) && "on", !open && "locked", finished(p.id) && "done", save.tips.fresh === p.id && "new"].filter(Boolean).join(" "), undefined, () => { sound.unlock(); choose(pick(p.id)); });
    b.dataset.place = p.id;
    b.innerHTML = !open ? LOCK : finished(p.id) ? `${STAR.replace("{c}", "")}${stars}/${all.length * 3}` : n ? `${n}/${of}` : svg('<path fill="currentColor" d="M7 4.5v15l12.5-7.5z"/>');
    b.setAttribute("aria-label", _t(!open ? "lockedPin" : finished(p.id) ? "pinStars" : "pin", { name: _t("scene." + p.id), n: finished(p.id) ? stars : n, of: finished(p.id) ? all.length * 3 : of }));
    return b;
  }));
}
function pins() {
  for (const b of $("pins").children) {
    const p = PLACES.find((q) => q.id === b.dataset.place), [x, y] = view.toPage(p.x, p.y);
    b.style.transform = `translate(${Math.round(Math.max(view.left + 4, Math.min(view.left + view.w - b.offsetWidth - 4, x - 6)))}px,${Math.round(y - 50)}px)`;
    b.style.visibility = y - 50 < view.top - 6 || y > view.top + view.h - 14 ? "hidden" : "";
  }
}
function choose(id) {
  place = id; if (save.tips.fresh === placeOf(id)) { delete save.tips.fresh; writeSave(); }
  sound.play("tap"); drawPins(); lobby();
  const p = PLACES.find((q) => q.id === placeOf(id)); glide(p.x, p.y, view.s, 450);
}
/** The three puzzles of the chosen place: what there is to find, and how far you are. */
function puzzles() {
  const row = el("div", "puzzles"); row.setAttribute("role", "group"); row.setAttribute("aria-label", _t("puzzles"));
  for (const s of puzzlesOf(placeOf(place))) {
    const r = record(s.id), open = isOpen(s.id), of = listed(s), n = finished(s.id) ? r.stars : r.best;
    const b = button([s.id === place && "on", !open && "locked"].filter(Boolean).join(" "), undefined, () => { choose(s.id); layout(); $("lobby").querySelector(`[data-puzzle="${s.id}"]`).focus({ preventScroll: true, focusVisible: false }); });
    b.dataset.puzzle = s.id; b.setAttribute("aria-pressed", String(s.id === place));
    b.setAttribute("aria-label", _t(!open ? "puzzleLocked" : finished(s.id) ? "puzzleStars" : "puzzle", { no: s.no, n, of }));
    const pics = el("span", "pics"), foot = el("span", "foot"); pics.setAttribute("aria-hidden", "true");
    if (loadedNow) pics.append(...s.kinds.filter((k) => k !== "key").slice(0, 3).map((k) => sprite(k, 25)));
    foot.innerHTML = !open ? LOCK : finished(s.id) ? starRow(r.stars) : ""; if (open && !finished(s.id)) foot.textContent = n ? `${n}/${of}` : s.no;
    b.append(pics, foot); row.append(b);
  }
  return row;
}
function lobby() {
  const def = sceneOf(place), r = record(place), need = toOpen(place), run = r.run?.rev === def.rev ? r.run : null, d = today();
  const got = run?.got || 0, of = listed(def), all = run && got >= of, busy = got > 0 && !all;
  const top = el("div", "place-top"), text = el("div"), right = el("div", "place-right"), acts = el("div", "acts");
  text.append(el("h2", "", nameOf(place)), el("p", "", need ? def.no > 1 ? _t("lockedPuzzle", { n: def.no - 1 }) : _t("locked", { n: need, name: nameOf(before(def).id) }) : busy ? _t("play.going", { n: got, of }) : all ? _t("play.done") : _t("about." + place)));
  if (!need) { const s = el("div", "stars"); s.innerHTML = starRow(r.stars); right.append(s); if (loadedNow) { const q = el("div", "pair"); q.append(...pair(place, 22)); right.append(q); } }
  top.append(text, right);
  const main = button("primary", _t(busy ? "resume" : all ? "hideAgain" : "play"), () => start(all ? "hide" : "go")); main.id = "btnPlay"; main.disabled = need > 0;
  acts.append(main);
  if (all) acts.append(button("secondary", _t("res.look"), () => start()));
  else if (busy) acts.append(button("secondary", _t(finished(place) ? "hideAgain" : "again"), () => start(finished(place) ? "hide" : "fresh")));
  const out = [top, ...(isOpen(def.place) ? [puzzles()] : [])];
  if (busy) { const b = el("div", "bar"), q = el("i"); q.style.width = (got / of) * 100 + "%"; b.append(q); out.push(b); }
  out.push(acts);
  if (record("canal").best > 0 || DEV) {            // the round of the day: once you have been somewhere
    const t = button("today", undefined, () => start("today")), s = el("span", "", _t("today")), name = nameOf(d.id), n = d.run?.found?.length || 0; t.id = "btnToday";
    s.append(el("small", "", d.done ? _t("today.done") : n ? _t("today.going", { n, of: 12, name }) : _t("today.text", { n: 12, name })));
    t.innerHTML = SUN; t.append(s); if (d.done) t.append("✓"); out.push(t);
  }
  $("lobby").replaceChildren(...out);
}

// ---- The editor (?editor), for making scenes on the phone ---------------------------------------------------------
async function edit(id = place) {
  const { Editor } = await import("./src/editor.js"), def = sceneOf(id);
  place = id; view = new View(def.w, def.h); play = new Play(new Scene(def)); round = "edit";
  setState("edit"); $("hudScene").textContent = titleOf(id); $("hudFound").textContent = "";
  R.marks = true;
  editor = new Editor({
    get view() { return view; }, R, toast, show: () => kick(),
    close: () => { R.marks = false; toMenu(); },
    play: (d) => { editor.end(); editor = null; R.marks = false; play = new Play(new Scene(d)); setState("play"); hud(); drawTray(); layout(); },
  }, def);
  layout();
  await show(def); $("hudFound").textContent = "";
}

const toggle = (icon, label, key, then) => ({ icon, label: _t(label), checked: save[key], onToggle(on) { save[key] = on; writeSave(); then?.(on); } });
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Nook & Cranny"),
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => [
    state === "pause" && { icon: "play", label: _t("resume"), onSelect() {} },
    state === "pause" && round === "place" && { icon: "restart", label: _t("again"), onSelect() { start("fresh"); } },
    toggle("sound", "sound", "sound", (on) => { sound.on = on; sound.ambient(sound.place); }),
    toggle("sound", "ambience", "air", (on) => { sound.air = on; sound.ambient(sound.place); }),
    toggle("view", "living", "living", () => kick()),
    toggle("tap", "haptics", "haptics"),
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4, 5, 6, 7].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    DEV && { icon: "glow", label: _t("marks"), checked: R.marks, onToggle(on) { R.marks = on; kick(); } },
    DEV && { icon: "gear", label: _t("edit"), onSelect() { edit(); } },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);

addEventListener("resize", layout);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { fingers.clear(); if (state !== "menu") keep(); sound.ctx?.suspend(); }
  else { touched = performance.now(); sound.ctx?.resume(); kick(); }
});

// ---- Start ------------------------------------------------------------------------------------------------------
{
  // the place to go on with: what was begun, or the last one that is open
  const open = SCENES.filter((s) => isOpen(s.id));
  place = sceneOf(Q.get("scene"))?.id || (open.find((s) => record(s.id).run && !finished(s.id)) || open.find((s) => !finished(s.id)) || open.at(-1)).id;
}
setState("menu");
const ready = openMap().then((yes) => { if (yes && Q.has("editor")) edit(); return yes; });

window.Nook = {
  ready, R, save, start, toMenu, edit, choose, SCENES, listed,
  get view() { return view; }, get state() { return state; }, get play() { return play; }, get place() { return place; }, get editor() { return editor; }, get map() { return map; },
  get loaded() { return loadedNow; }, get busy() { return !!(move || stale || !loadedNow || $("fx").children.length); },
};
