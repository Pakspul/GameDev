// Nook & Cranny: the app shell. Looking around the scene (drag, pinch, double tap), picking things up, the tray,
// the hint, the menu, sound and saving. The scene and what's visible where: src/scene.js. The rules: src/play.js.
// Drawing: src/render.js. The art comes from Blender (blender/nook, docs/HIDDEN-OBJECTS.md).
//
// Saves under "nook.v1": per scene what is found, the hints used and the best stars; the switches; tips seen.
// `?dev` adds a switch in the menu that rings everything still hidden.
import { CONFIG } from "./src/config.js";
import { View } from "./src/view.js";
import { Scene } from "./src/scene.js";
import { Play } from "./src/play.js";
import { Renderer, loadArt, sprite } from "./src/render.js";
import { Sound } from "./src/audio.js";
import { CANAL } from "./src/scenes/canal.js";
import { PX } from "./art/atlas.js";

const _t = I18n.t, $ = (id) => document.getElementById(id);
const DEV = /[?&]dev\b/.test(location.search);
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const STAR = '<svg viewBox="0 0 24 24" class="{c}"><path fill="currentColor" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3-4.6-4.4 6.3-.9z"/></svg>';

// ---- Saving ---------------------------------------------------------------------------------------------------
const SAVE_KEY = "nook.v1";
const save = { sound: true, haptics: true, scenes: {}, tips: {} };
try {
  const s = JSON.parse(localStorage.getItem(SAVE_KEY));
  if (s && typeof s === "object") for (const k in save) if (typeof s[k] === typeof save[k] && s[k] !== null) save[k] = s[k];
} catch (e) { /* storage blocked or broken: start fresh */ }
const writeSave = () => { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } };
const record = () => (save.scenes[CANAL.id] ||= { run: null, stars: 0 });

// ---- State ----------------------------------------------------------------------------------------------------
let state = "menu";                       // menu | play | pause | over
let play = new Play(new Scene(CANAL), record().run);
let kind = null;                          // the card chosen in the tray (for the hint)
let raf = 0, toastTimer = 0, move = null; // move: a flick, or a glide to a place
const view = new View(CANAL.w, CANAL.h), R = new Renderer($("cv")), sound = new Sound();
sound.on = save.sound;
const haptic = (ms) => { if (save.haptics) Platform.haptic(ms); };

// ---- Drawing: only when something changes -----------------------------------------------------------------------
function frame(t) {
  raf = 0;
  if (move) move = move(t);
  if (R.hint && t >= R.hint.until) R.hint = null;
  R.draw(play.scene, view, t);
  if ((move || R.hint) && !document.hidden) kick();
}
function kick() { if (!raf) raf = requestAnimationFrame(frame); }
function layout() {
  const menu = state === "menu";
  const top = menu ? 0 : Math.round($("hud").getBoundingClientRect().height), dock = menu ? 0 : Math.round($("dock").getBoundingClientRect().height);
  R.resize();
  view.resize(0, top, innerWidth, Math.max(120, innerHeight - top - dock), R.dpr, PX);
  kick();
}
/** Glide to scene point (x, y) at scale s. */
function glide(x, y, s, ms = 420) {
  const a = { x: view.cx, y: view.cy, s: view.s }, t0 = performance.now();
  if (calm.matches) ms = 1;
  move = (t) => {
    const k = Math.min(1, Math.max(0, (t - t0) / ms)), e = 1 - (1 - k) ** 3;
    view.s = a.s * (s / a.s) ** e; view.cx = a.x + (x - a.x) * e; view.cy = a.y + (y - a.y) * e;
    view.clamp();
    return k < 1 ? move : null;
  };
  kick();
}

// ---- Fingers ----------------------------------------------------------------------------------------------------
const cv = $("cv"), fingers = new Map();
let moved = false, lastTap = null, speed = [0, 0], lastAt = 0;
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (state !== "play") return;
  try { cv.setPointerCapture(e.pointerId); } catch (err) { /* already gone */ }
  if (!fingers.size) { moved = false; speed = [0, 0]; }
  else moved = true;
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY });
  move = null; lastAt = e.timeStamp;
});
cv.addEventListener("pointermove", (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  if (!moved && Math.hypot(e.clientX - f.x0, e.clientY - f.y0) < CONFIG.tap.slop) return;
  if (fingers.size === 1) {
    const dx = e.clientX - f.x, dy = e.clientY - f.y, dt = Math.max(1, e.timeStamp - lastAt);
    if (moved) { view.pan(dx, dy); speed = [speed[0] * 0.6 + (dx / dt) * 0.4, speed[1] * 0.6 + (dy / dt) * 0.4]; }
    moved = true;
  } else if (fingers.size === 2) {
    const o = [...fingers].find(([id]) => id !== e.pointerId)[1];
    const d0 = Math.hypot(f.x - o.x, f.y - o.y), d1 = Math.hypot(e.clientX - o.x, e.clientY - o.y);
    view.pan((e.clientX - f.x) / 2, (e.clientY - f.y) / 2);
    if (d0 > 8 && d1 > 8) view.zoomAt((e.clientX + o.x) / 2, (e.clientY + o.y) / 2, d1 / d0);
    speed = [0, 0];
  }
  f.x = e.clientX; f.y = e.clientY; lastAt = e.timeStamp;
  kick();
});
function lift(e) {
  if (!fingers.delete(e.pointerId) || fingers.size) return;
  if (e.type === "pointercancel" || state !== "play") return;
  if (!moved) { tap(e.clientX, e.clientY, e.timeStamp); return; }
  if (e.timeStamp - lastAt < 60 && Math.hypot(...speed) > 0.25 && !calm.matches) {
    let v = speed, last = performance.now();
    move = (t) => {
      const dt = Math.min(40, Math.max(0, t - last)), k = Math.exp(-CONFIG.fling * dt);
      last = t; view.pan(v[0] * dt, v[1] * dt); v = [v[0] * k, v[1] * k];
      return Math.hypot(...v) > 0.02 ? move : null;
    };
    kick();
  }
}
cv.addEventListener("pointerup", lift);
cv.addEventListener("pointercancel", lift);
cv.addEventListener("wheel", (e) => {
  if (state !== "play") return;
  e.preventDefault(); move = null;
  view.zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * 0.0016)); kick();
}, { passive: false });

/** Tap: pick up what is there. Two quick taps on nothing zoom in, or back out. */
function tap(px, py, at) {
  const [x, y] = view.toScene(px, py), [w, h] = [view.w, view.h];
  if (px < view.left || py < view.top || px > view.left + w || py > view.top + h) return;
  const got = play.done ? null : play.tap(x, y, Math.min(CONFIG.tap.slackMax, CONFIG.tap.slack / view.s));
  if (got) { lastTap = null; found(got); return; }
  if (lastTap && at - lastTap.at < CONFIG.tap.double && Math.hypot(px - lastTap.px, py - lastTap.py) < 32) {
    lastTap = null;
    if (view.zoomed) glide(CANAL.w / 2, y, view.min);
    else {
      const s = Math.min(view.max, view.min * CONFIG.zoom.double);
      glide(x - (px - view.left - w / 2) / s, y - (py - view.top - h / 2) / s, s);
    }
    return;
  }
  lastTap = { px, py, at };
  sound.play("miss");
  const m = document.createElement("div");
  m.className = "miss";
  $("fx").append(m);
  m.animate([{ transform: `translate(${px - 15}px,${py - 15}px) scale(.3)`, opacity: 0.9 }, { transform: `translate(${px - 15}px,${py - 15}px) scale(1)`, opacity: 0 }], { duration: 300 }).finished.finally(() => m.remove());
}

// ---- A find -----------------------------------------------------------------------------------------------------
function found({ n, kind: k, left, done }) {
  const t = play.scene.items[n], [bx, by, bw, bh] = play.scene.box(t), [px, py] = view.toPage(bx + bw / 2, by + bh / 2);
  if (R.hint && R.hint.n === n) R.hint = null;
  sound.play("find", play.found.size); if (!left) sound.play("kind");
  haptic(14);
  keep();
  fly(k, t.flip, px, py, Math.max(bw, bh) * view.s, () => { drawTray(); if (done) finish(); });
  hud(); kick();
}
/** The item lifts off, and flies to its card in the tray. */
function fly(k, flip, px, py, size, then) {
  const card = document.querySelector(`#tray [data-kind="${k}"] .pic`), r = card.getBoundingClientRect();
  const big = Math.max(size, 30) * 1.5, c = sprite(k, big), fx = $("fx");
  const w = parseFloat(c.style.width), h = parseFloat(c.style.height), f = flip ? "scaleX(-1)" : "";
  const at = (x, y, s) => `translate(${x - w / 2}px,${y - h / 2}px) scale(${s}) ${f}`;
  fx.append(c);
  const ms = calm.matches ? 1 : 760;
  c.animate([
    { transform: at(px, py, size / big), offset: 0, easing: "cubic-bezier(.2,1.6,.5,1)" },
    { transform: at(px, py - 14, 1), offset: 0.34, easing: "cubic-bezier(.5,0,.7,1)" },
    { transform: at(r.x + r.width / 2, r.y + r.height / 2, 38 / big), offset: 1 },
  ], { duration: ms, fill: "forwards" }).finished.finally(() => { c.remove(); then(); });
  for (let i = 0; i < (calm.matches ? 0 : 9); i++) {
    const s = document.createElement("div"), a = (i / 9) * Math.PI * 2, d = 26 + size * 0.5;
    s.className = "spark"; fx.append(s);
    s.animate([{ transform: `translate(${px - 4}px,${py - 4}px) scale(.4)`, opacity: 1 }, { transform: `translate(${px - 4 + Math.cos(a) * d}px,${py - 4 + Math.sin(a) * d}px) scale(1)`, opacity: 1, offset: 0.6 },
      { transform: `translate(${px - 4 + Math.cos(a) * d * 1.2}px,${py - 4 + Math.sin(a) * d * 1.2}px) scale(0)`, opacity: 0 }], { duration: 520, easing: "ease-out" }).finished.finally(() => s.remove());
  }
}
$("btnHint").addEventListener("click", () => {
  if (state !== "play" || R.hint) return;
  const h = play.hint(kind);
  if (!h) return;
  const t = performance.now();
  R.hint = { ...h, t0: t, until: t + CONFIG.hint.ms };
  glide(h.x, h.y, Math.max(view.s, Math.min(view.max, view.min * CONFIG.hint.zoom)), 600);
  toast(_t("hint.note"), 2600);
  sound.play("hint"); keep();
});

// ---- The tray and the bar ---------------------------------------------------------------------------------------
function drawTray() {
  $("tray").replaceChildren(...play.scene.kinds.map((k) => {
    const n = play.left(k), b = document.createElement("button"), pic = document.createElement("span"), c = document.createElement("b");
    b.type = "button"; b.dataset.kind = k; b.className = n ? (k === kind ? "on" : "") : "done"; b.disabled = !n;
    b.setAttribute("aria-label", _t("left", { name: _t("it." + k), n }));
    b.setAttribute("aria-pressed", String(k === kind && n > 0));
    pic.className = "pic"; pic.append(sprite(k, 44));
    c.textContent = n || "✓";
    b.append(pic, c);
    b.onclick = () => { kind = kind === k ? null : k; drawTray(); toast(_t("it." + k), 1100); };
    return b;
  }));
}
function hud() {
  $("hudScene").textContent = _t("scene." + CANAL.id);
  $("hudFound").textContent = _t("hud.found", { n: play.found.size, of: play.total });
  $("btnHint").hidden = play.done;
}
function toast(text, ms = 1800) {
  $("toast").textContent = text; $("toast").classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $("toast").classList.remove("on"), ms);
}
function keep() { record().run = play.toJSON(); writeSave(); }

// ---- Screens ----------------------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  $("menu").hidden = s !== "menu"; $("result").hidden = s !== "over";
  if (s === "pause") nav.open(); else if (nav.isOpen()) nav.close();
  if (s === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}
function start(fresh = false) {
  sound.unlock();
  if (fresh) { record().run = null; play = new Play(new Scene(CANAL)); writeSave(); }
  fingers.clear(); move = null; R.hint = null; kind = null;
  setState("play"); hud(); drawTray();
  view.s = 0; view.cx = CANAL.w / 2; view.cy = CANAL.h / 2;
  layout();
  if (!save.tips.start) { save.tips.start = 1; writeSave(); toast(_t("tip.start"), 5000); }
}
function finish() {
  if (state !== "play") return;
  const r = record();
  r.stars = Math.max(r.stars, play.stars); writeSave();
  R.hint = null; move = null;
  $("resultStars").innerHTML = [0, 1, 2].map((i) => STAR.replace("{c}", i < play.stars ? "on" : "")).join("");
  $("resultText").textContent = _t("res.text", { h: play.hints });
  glide(CANAL.w / 2, CANAL.h / 2, view.min, 700);
  sound.play("done"); haptic(40);
  setState("over");
  $("resultMain").focus({ preventScroll: true, focusVisible: false });
}
function toMenu() { keep(); fingers.clear(); move = null; R.hint = null; setState("menu"); lobby(); view.s = 0; layout(); }
$("resultMain").onclick = toMenu;
$("resultLook").onclick = () => setState("play");

function lobby() {
  const n = play.found.size, of = play.total, busy = n > 0 && !play.done;
  $("lobby").replaceChildren(GameLobby.play({
    eyebrow: _t("scenes"), title: _t("scene." + CANAL.id),
    text: play.done ? _t("play.done") : busy ? _t("play.going", { n, of }) : _t("play.text"),
    action: play.done ? { label: _t("again"), onClick: () => start(true) } : { label: _t(busy ? "resume" : "play"), onClick: () => start() },
    more: play.done ? [{ label: _t("res.look"), onClick: () => start() }] : busy ? [{ label: _t("again"), onClick: () => start(true) }] : [],
    stats: [[n + "/" + of, _t("lobby.found")], [record().stars, _t("lobby.stars")]],
  }));
}
const nav = GameNav.create({
  title: () => (state === "pause" ? _t("paused") : "Nook & Cranny"),
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => [
    state === "pause" && { icon: "play", label: _t("resume"), onSelect() {} },
    state === "pause" && { icon: "restart", label: _t("again"), onSelect() { start(true); } },
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    DEV && { icon: "glow", label: _t("marks"), checked: R.marks, onToggle(on) { R.marks = on; kick(); } },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);

addEventListener("resize", layout);
document.addEventListener("visibilitychange", () => { if (document.hidden) { fingers.clear(); keep(); } else kick(); });

// ---- Start ------------------------------------------------------------------------------------------------------
setState("menu"); lobby(); layout();
toast(_t("loading"), 60000);
const ready = loadArt().then(() => { $("toast").classList.remove("on"); if (state !== "menu") drawTray(); kick(); return true; }, () => { toast(_t("failed"), 60000); return false; });

window.Nook = {
  ready, view, R, save, start, toMenu,
  get state() { return state; }, get play() { return play; }, get busy() { return !!(move || raf || $("fx").children.length); },
};
