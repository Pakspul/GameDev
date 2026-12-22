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
R.onback = () => kick();
const haptic = (ms) => { if (save.haptics) Platform.haptic(ms); };

// ---- Drawing: only when something changes -----------------------------------------------------------------------
function frame(t) {
  raf = 0;
  follow();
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
  const a = { cx: view.cx, cy: view.cy, s: view.s }, t0 = performance.now();
  const b = Object.assign(new View(CANAL.w, CANAL.h), view, { cx: x, cy: y, s }).clamp();
  if (calm.matches) ms = 1;
  move = (t) => {
    const k = Math.min(1, Math.max(0, (t - t0) / ms));
    view.between(a, b, 1 - (1 - k) ** 3);
    return k < 1 ? move : null;
  };
  kick();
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
  if (moved && fingers.size && view.held) view.follow(where());
}
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (state !== "play") return;
  try { cv.setPointerCapture(e.pointerId); } catch (err) { /* already gone */ }
  follow();
  moved = fingers.size > 0;
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY });
  move = null; track = [];
  view.grab(where());
});
cv.addEventListener("pointermove", (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  f.x = e.clientX; f.y = e.clientY;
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
  if (state !== "play") return;
  const back = view.rest(px, py);
  if (back) { glide(back.cx, back.cy, back.s, 260); return; }
  if (e.type === "pointercancel") return;
  if (!moved) { tap(e.clientX, e.clientY, e.timeStamp); return; }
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
  fly(k, t, px, py, Math.max(bw, bh) * view.s, () => { drawTray(); if (done) finish(); });
  hud(); kick();
}
/** The item lifts off, and flies to its card in the tray. */
function fly(k, item, px, py, size, then) {
  const card = document.querySelector(`#tray [data-kind="${k}"] .pic`), r = card.getBoundingClientRect();
  const big = Math.max(size, 30) * 1.5, c = sprite(item.o, big), fx = $("fx");
  const w = parseFloat(c.style.width), h = parseFloat(c.style.height), f = item.flip ? "scaleX(-1)" : "";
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
const ready = loadArt().then(() => {
  if (!R.prepare()) throw new Error("no WebGL");
  $("toast").classList.remove("on"); if (state !== "menu") drawTray(); kick(); return true;
}).catch(() => { toast(_t("failed"), 60000); return false; });

window.Nook = {
  ready, view, R, save, start, toMenu,
  get state() { return state; }, get play() { return play; }, get busy() { return !!(move || raf || $("fx").children.length); },
};
