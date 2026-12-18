// Idle Miner: the app shell. The frame loop, the stick, the HUD (cash, the pit, and the three steps: dig, haul,
// wash), the shop, first-time hints, the zoom, time away and saving. The rules live in src/sim.js (every number in
// src/config.js, the site's shape in src/site.js); src/render.js draws them.
//
// Saves under "idle-miner.v2" in localStorage: the whole site (src/sim.js state), when it was saved (for time
// away), and the switches. (v1 was the first concept, with plots and a lift: it isn't carried over.)
import { CONFIG } from "./src/config.js";
import { Sim, layerAt, nextLayer } from "./src/sim.js";
import { height } from "./src/site.js";
import { View, fmt } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const S = CONFIG.site;
const DEV = /[?&]dev(?!=0)/.test(location.search);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "idle-miner.v2";
function loadSave() {
  const fresh = { site: null, at: 0, sound: true, haptics: true, tips: {}, zoom: 0 };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") return Object.assign(fresh, s);
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
const save = loadSave();
let sim = Sim.load(save.site);
let frozen = false;          // the tests stop saving to fake time away
function writeSave() {
  if (frozen) return;
  save.site = sim.toJSON();
  save.at = Date.now();
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ }
}

// ---- The scene ----------------------------------------------------------------------------------------------
const view = new View($("cv"));
view.zoom = save.zoom ? 1 : 0;
view.zoomK = view.zoom;
const sound = new Sound();
sound.on = save.sound;
let ready = false;
view.load(new URL("models/site.glb", import.meta.url).href)
  .catch((e) => console.warn("Idle Miner: the Blender models didn't load", e))
  .finally(() => { ready = true; view.build(sim); });
function resize() { view.resize(innerWidth, innerHeight); }
addEventListener("resize", resize);
resize();

// ---- Time away ----------------------------------------------------------------------------------------------
function catchUp() {
  if (!save.at) return;
  const away = (Date.now() - save.at) / 1000;
  save.at = Date.now();
  if (away < CONFIG.away.min) return;
  const r = sim.advance(away);
  if (r.cash < 1) return;
  $("awayText").innerHTML = _t("away.text", { time: duration(r.seconds), cash: fmt(r.cash), m: r.depth.toFixed(1) })
    + (away > CONFIG.away.cap ? "<br><small>" + _t("away.cap", { time: duration(CONFIG.away.cap) }) + "</small>" : "");
  $("away").hidden = false;
}
function duration(s) {
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60);
  return h ? _t("dur.hm", { h, m }) : _t("dur.m", { m: Math.max(1, m) });
}
$("awayOk").addEventListener("click", () => { $("away").hidden = true; sound.unlock(); sound.play("cash"); });
catchUp();

// ---- Input: a floating stick wherever the thumb lands, or WASD / arrows -------------------------------------
const stick = { id: null, x0: 0, y0: 0, x: 0, y: 0 };
const keys = new Set();
const R = 46;
$("touch").addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (state !== "play" || stick.id !== null) return;
  Object.assign(stick, { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: 0, y: 0 });
  $("stick").style.transform = `translate(${e.clientX}px, ${e.clientY}px)`;
  $("knob").style.transform = "";
  $("stick").classList.add("on");
  e.preventDefault();
});
addEventListener("pointermove", (e) => {
  if (e.pointerId !== stick.id) return;
  let dx = e.clientX - stick.x0, dy = e.clientY - stick.y0;
  const d = Math.hypot(dx, dy);
  if (d > R * 1.5) { const k = (d - R * 1.5) / d; stick.x0 += dx * k; stick.y0 += dy * k; dx = e.clientX - stick.x0; dy = e.clientY - stick.y0; $("stick").style.transform = `translate(${stick.x0}px, ${stick.y0}px)`; }
  const len = Math.min(1, Math.hypot(dx, dy) / R), a = Math.atan2(dy, dx);
  stick.x = Math.cos(a) * len; stick.y = Math.sin(a) * len;
  $("knob").style.transform = `translate(${stick.x * R}px, ${stick.y * R}px)`;
}, { passive: true });
const release = (e) => { if (!e || e.pointerId === stick.id) { Object.assign(stick, { id: null, x: 0, y: 0 }); $("stick").classList.remove("on"); } };
addEventListener("pointerup", release);
addEventListener("pointercancel", release);
addEventListener("keydown", (e) => { keys.add(e.code); if (e.code.startsWith("Arrow")) e.preventDefault(); if (e.code === "KeyZ" && state === "play") toggleZoom(); });
addEventListener("keyup", (e) => keys.delete(e.code));
addEventListener("blur", () => { keys.clear(); release(); });
function readStick() {
  let x = stick.x, y = stick.y;
  const kx = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
  const ky = (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0) - (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0);
  if (kx || ky) { const l = Math.hypot(kx, ky); x = kx / l; y = ky / l; }
  if (Math.hypot(x, y) < 0.18) return [0, 0];
  return [x, y];
}

// ---- Zoom: close to you, or the whole site ------------------------------------------------------------------
function toggleZoom() {
  view.zoom = view.zoom ? 0 : 1;
  save.zoom = view.zoom;
  $("zoomBtn").classList.toggle("far", !!view.zoom);
  $("zoomBtn").setAttribute("aria-label", _t(view.zoom ? "zoom.in" : "zoom.out"));
  writeSave();
}
$("zoomBtn").addEventListener("click", () => { sound.unlock(); toggleZoom(); });
$("zoomBtn").classList.toggle("far", !!view.zoom);

// ---- The HUD ------------------------------------------------------------------------------------------------
const income = [];          // [time, amount] over the last 30 s, for the $/s shown
let shownCash = sim.s.cash, rateT = 0;
const perHour = (t) => (t >= 100 ? fmt(t) : t >= 10 ? Math.round(t).toString() : (Math.round(t * 10) / 10).toString());
function hud(dt) {
  shownCash += (sim.s.cash - shownCash) * Math.min(1, dt * 8);
  if (Math.abs(sim.s.cash - shownCash) < 1) shownCash = sim.s.cash;
  $("cash").textContent = fmt(shownCash);
  const now = sim.s.time;
  while (income.length && income[0][0] < now - 30) income.shift();
  const span = Math.min(30, Math.max(5, now - (income.length ? income[0][0] : now)));
  const rate = income.reduce((a, x) => a + x[1], 0) / span;
  $("rate").textContent = _t("perSec", { n: rate < 10 ? (Math.round(rate * 10) / 10).toString() : fmt(rate) });
  const depth = sim.depth, L = layerAt(depth), N = nextLayer(depth);
  $("depth").textContent = _t("depthM", { m: depth < 10 ? depth.toFixed(1) : Math.floor(depth) });
  $("layer").textContent = _t("layer." + L.id);
  $("layerDot").style.background = L.color;
  $("next").textContent = N ? _t("nextLayer", { name: _t("layer." + N.id), m: N.from }) : "";
  // The three steps, twice a second: the slowest is marked, so you know what to fix.
  rateT -= dt;
  if (rateT <= 0) {
    rateT = 0.5;
    const r = sim.rates(), started = sim.s.workers.length > 0;
    $("steps").hidden = !started;
    for (const k of ["dig", "haul", "wash"]) {
      $("st-" + k).querySelector("b").textContent = perHour(r[k]);
      $("st-" + k).classList.toggle("slow", started && r.slow === k);
    }
    $("st-haul").querySelector("small").textContent = _t(sim.s.trucks.length ? "step.haul" : "step.carry");
  }
  const can = sim.offers().some((o) => o.can);
  $("shopBtn").classList.toggle("ready", can);
}

// Labels over the 3D scene: your bag, the pit's depth, "+$" texts, the hint's arrow.
const labelPool = [];
function labels() {
  let n = 0;
  const put = (pos, html, cls) => {
    const at = view.project(pos);
    if (!at || at[0] < -80 || at[0] > innerWidth + 80 || at[1] < -40 || at[1] > innerHeight + 40) return;
    let el = labelPool[n];
    if (!el) { el = document.createElement("div"); $("labels").append(el); labelPool.push(el); }
    if (el.className !== "lbl " + cls) el.className = "lbl " + cls;
    if (el.innerHTML !== html) el.innerHTML = html;
    el.style.transform = `translate(${at[0].toFixed(1)}px, ${at[1].toFixed(1)}px) translate(-50%, -100%)`;
    el.style.display = "";
    n++;
  };
  const pl = sim.s.player, me = view.me ? view.me.root.position : null;
  if (me && state !== "menu" && view.zoomK < 0.5) {
    const cap = sim.playerBag(), full = pl.bag.n >= cap;
    if (pl.bag.n > 0 || sim.canDig()) put(me.clone().add(new THREE.Vector3(0, 2.15, 0)), full ? _t("full") : _t("kg", { a: pl.bag.n * 10, b: cap * 10 }), full ? "bag full" : "bag");
  }
  const sh = sim.shape;
  if (sh.D > 0.6) put(new THREE.Vector3(-sh.fx + 1.2, -sh.D + 0.05, sh.fz - 0.4), _t("depthM", { m: sim.depth < 10 ? sim.depth.toFixed(1) : Math.floor(sim.depth) }), "floor");
  for (const f of view.floating) {
    const pos = f.at.clone().add(new THREE.Vector3(0, f.t * 1.3, 0));
    put(pos, f.text, "pop" + (f.big ? " big" : "") + (f.t > 1.0 ? " fade" : ""));
  }
  if (hint.target) put(hint.target, "", "arrow");
  for (let i = n; i < labelPool.length; i++) labelPool[i].style.display = "none";
}

// ---- First steps: what to do next, with an arrow over the spot ----------------------------------------------
const hint = { key: "", target: null };
function hints() {
  const s = sim.s, pl = s.player, tips = save.tips, sh = sim.shape;
  const W = (x, z, y) => new THREE.Vector3(x, y ?? height(sh, x, z) + 1.6, z);
  let key = "", target = null;
  const full = pl.bag.n >= sim.playerBag();
  if (!tips.cash) {
    if (full || (pl.bag.n > 0 && !sim.canDig())) {
      if (sim.inPit()) { key = "tip.ramp"; target = W(sh.A[0], sh.A[1]); }
      else { key = "tip.sluice"; target = W(S.tipByHand[0], S.tipByHand[1], 2.2); }
    } else if (sim.canDig()) key = "tip.dig";
    else { key = sh.D < 0.3 ? "tip.stakes" : "tip.pit"; target = W(0.4, 0.6); }
  } else if (!tips.hire && s.workers.length === 0) key = s.cash >= CONFIG.worker.price ? "tip.hire" : "tip.more";
  else if (!tips.truck && s.workers.length >= 2 && !s.trucks.length) key = "tip.truck";
  else if (!tips.slow && s.trucks.length && s.exc.length === 0) key = "tip.slow";
  if (s.earned > 0) tips.cash = true;
  if (s.workers.length) tips.hire = true;
  if (s.trucks.length) tips.truck = true;
  if (s.exc.length) tips.slow = true;
  hint.target = target;
  if (key !== hint.key) {
    hint.key = key;
    $("hint").textContent = key ? _t(key) : "";
    $("hint").hidden = !key || state !== "play";
  }
}

// ---- The shop -----------------------------------------------------------------------------------------------
const P = (d) => `<path d="${d}" stroke="currentColor" stroke-width="2.1" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`;
const ICONS = {
  worker: '<path d="M12 3a4 4 0 0 1 4 4H8a4 4 0 0 1 4-4zM7 8h10v1.5a5 5 0 0 1-10 0zM5 21c0-3.5 3-6 7-6s7 2.5 7 6z" fill="currentColor"/>',
  tools: P("M4 20l9-9M13 5c3-2 6-1 7 0-3 0-5 2-6 4M11 7l6 6"),
  excavator: P("M3 19h11v-3H3zM4 16v-4h5l2 4M9 12l5-6 5 5-2 3"),
  excTier: P("M3 19h11v-3H3zM4 16v-4h5l2 4M9 12l5-6 5 5-2 3M19 16v5M17 18l2-2 2 2"),
  blasting: P("M7 10h4v11H7zM13 10h4v11h-4zM12 10V6c0-2 2-3 4-3") + '<circle cx="17.5" cy="3" r="1.6" fill="currentColor"/>',
  truck: P("M2 16V8h10v8M12 11h5l4 3v2M2 16h19") + '<circle cx="6" cy="18" r="2" fill="currentColor"/><circle cx="17" cy="18" r="2" fill="currentColor"/>',
  fleet: P("M2 15V6h12l2 9M14 9h4l4 4v2M2 15h20") + '<circle cx="5.5" cy="18" r="2.2" fill="currentColor"/><circle cx="11" cy="18" r="2.2" fill="currentColor"/><circle cx="18.5" cy="18" r="2.2" fill="currentColor"/>',
  road: P("M8 3L4 21M16 3l4 18M12 4v3M12 10v3M12 16v4"),
  plantRate: P("M3 20h18M5 20v-6h4v6M9 14l3-4h4l3 4v6M14 10V5h3v5"),
  recovery: P("M4 7h16l-2 6H6zM6 13l2 7h8l2-7M12 3v4") + '<circle cx="12" cy="16.5" r="1.4" fill="currentColor"/>',
  pTool: P("M4 20l9-9M13 5c3-2 6-1 7 0-3 0-5 2-6 4M11 7l6 6"),
  pBag: P("M8 7a4 4 0 0 1 8 0M5 8h14l-1.5 12h-11z"),
  pBoots: P("M7 3h5v9l7 3v5H5V3z"),
};
let shopOpen = false, shopFocus = "";
function openShop(focus = "") {
  shopOpen = true;
  shopFocus = focus;
  $("shop").hidden = false;
  requestAnimationFrame(() => $("shop").classList.add("open"));
  renderShop(true);
}
function closeShop() {
  shopOpen = false;
  $("shop").classList.remove("open");
  setTimeout(() => { if (!shopOpen) $("shop").hidden = true; }, 220);
}
$("shopBtn").addEventListener("click", () => { sound.unlock(); shopOpen ? closeShop() : openShop(); });
$("shopClose").addEventListener("click", closeShop);
for (const k of ["dig", "haul", "wash"]) $("st-" + k).addEventListener("click", () => { sound.unlock(); openShop(k); });
let shopKey = "";
function renderShop(force) {
  if (!shopOpen) return;
  const offers = sim.offers();
  const key = offers.map((o) => o.id + o.level + o.price + o.can + o.locked).join(",");
  if (key === shopKey && !force) return;
  shopKey = key;
  const card = (o) => {
    const maxed = o.price === null;
    const lvl = o.max ? `<span class="lv">${_t("lv", { n: o.level, max: o.max })}</span>` : "";
    const sub = o.locked ? _t("lock." + o.locked, { m: o.depth }) : maxed ? _t("maxed") : _t("do." + o.id, describe(o));
    return `<div class="item${o.locked ? " locked" : ""}${maxed ? " maxed" : ""}">
      <svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[o.id] || ""}</svg>
      <div class="txt"><b>${_t("item." + o.id, describe(o))}${lvl}</b><span>${sub}</span></div>
      ${maxed || o.locked ? "" : `<button type="button" class="buy" data-id="${o.id}" ${o.can ? "" : "disabled"}>$${fmt(o.price)}</button>`}
    </div>`;
  };
  const r = sim.rates();
  const section = (g) => {
    const list = offers.filter((o) => o.group === g);
    if (!list.length) return "";
    const rate = g === "you" ? "" : `<small>${perHour(r[g])} t/h${r.slow === g && sim.s.workers.length ? " · " + _t("slowest") : ""}</small>`;
    return `<h3 id="sec-${g}" class="${r.slow === g && sim.s.workers.length ? "slow" : ""}">${_t("shop." + g)} ${rate}</h3>` + list.map(card).join("");
  };
  $("shopList").innerHTML = ["dig", "haul", "wash", "you"].map(section).join("");
  if (shopFocus) { const h = $("sec-" + shopFocus); if (h) $("shopList").scrollTop = h.offsetTop - 8; shopFocus = ""; }
}
function describe(o) {
  const x = (n) => (Math.round(n * 10) / 10).toString();
  const pct = (n) => Math.round(n * 100);
  switch (o.id) {
    case "worker": return { n: o.level };
    case "tools": case "pTool": return { a: x(o.from), b: x(o.to) };
    case "excavator": return { n: o.level, t: x(o.bucket) };
    case "excTier": return { a: x(o.from), b: x(o.to) };
    case "blasting": return { a: pct(o.from), b: pct(o.to) };
    case "truck": return { n: o.level, t: o.t };
    case "fleet": return { a: o.from, b: o.to, name: o.model ? _t("model." + o.model) : "" };
    case "road": return { a: pct(o.from), b: pct(o.to) };
    case "plantRate": return { a: fmt(o.from), b: fmt(o.to) };
    case "recovery": return { a: pct(o.from), b: pct(o.to) };
    case "pBag": return { a: o.from * 10, b: o.to * 10 };
    case "pBoots": return { a: pct(o.from), b: pct(o.to) };
    default: return {};
  }
}
$("shopList").addEventListener("click", (e) => {
  const b = e.target.closest(".buy");
  if (!b) return;
  if (sim.buy(b.dataset.id)) {
    sound.play("buy");
    haptic(15);
    if (I18n.has("toast." + b.dataset.id)) toast(_t("toast." + b.dataset.id, { name: _t("model." + sim.tier().id) }));
    writeSave();
    renderShop(true);
  }
});

// ---- Toasts, sounds and events ------------------------------------------------------------------------------
let toastTimer = 0;
function toast(text) {
  $("toast").textContent = text;
  $("toast").classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $("toast").classList.remove("on"), 2600);
}
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
function events() {
  for (const e of sim.events) {
    if (e.type === "cash") { income.push([sim.s.time, e.amount]); sound.play("coin"); }
    else if (e.type === "dig" && e.who === "player") sound.play("dig");
    else if (e.type === "tip" && e.who === "player") { sound.play("cash"); haptic(10); }
    else if (e.type === "full") { sound.play("full"); haptic(25); }
    else if (e.type === "dump") sound.play("dump");
    else if (e.type === "blast") { sound.play("boom"); haptic(60); }
    else if (e.type === "layer") toast(_t("toast.layer", { name: _t("layer." + e.layer), x: fmt(layerAt(sim.depth).value) }));
  }
}

// ---- The frame loop -----------------------------------------------------------------------------------------
let state = "menu";        // menu | play
let raf = 0, last = 0, saveT = 0, speed = 1;
function frame(now) {
  raf = requestAnimationFrame(frame);
  const dt = Math.min(0.1, last ? (now - last) / 1000 : 1 / 60);
  last = now;
  const [x, y] = state === "play" ? readStick() : [0, 0];
  for (let i = 0; i < speed; i++) {
    sim.steer(x, y, dt);
    sim.tick(dt);
    events();
    if (ready) view.sync(sim, dt);
    sim.events.length = 0;
  }
  if (ready) { view.draw(dt); labels(); }
  hud(dt);
  hints();
  renderShop();
  saveT += dt;
  if (saveT > 5) { saveT = 0; writeSave(); }
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { writeSave(); cancelAnimationFrame(raf); raf = 0; }
  else { catchUp(); last = 0; if (!raf) raf = requestAnimationFrame(frame); }
});
addEventListener("pagehide", writeSave);
raf = requestAnimationFrame(frame);

// ---- Menu, play, nav ----------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  $("hint").hidden = s !== "play" || !hint.key;
  if (s !== "play") { release(); closeShop(); }
  nav.setBack(s === "play" ? () => setState("menu") : undefined, s === "play" ? _t("backToMenu") : undefined);
  if (s === "menu") refreshMenu();
}
function refreshMenu() {
  const s = sim.s, started = s.earned > 0 || s.dug > 0;
  $("lobby").replaceChildren(GameLobby.play({
    eyebrow: _t("lobby.eyebrow"), title: started ? _t("lobby.going") : _t("lobby.new"),
    text: started ? _t("lobby.text", { m: Math.floor(sim.depth), n: s.workers.length, t: s.trucks.length }) : _t("lobby.first"),
    action: { label: started ? _t("resume") : _t("play"), onClick: () => { sound.unlock(); setState("play"); } },
    stats: started ? [[fmt(s.cash), _t("lobby.cash")], [Math.floor(sim.depth) + " m", _t("lobby.deepest")]] : [],
  }));
}
const nav = GameNav.create({
  title: "Idle Miner",
  items: () => [
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4, 5].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    state === "menu" && GameNav.language(),
    { icon: "restart", label: _t("reset"), onSelect() { if (confirm(_t("reset.ask"))) { localStorage.removeItem(SAVE_KEY); location.reload(); } } },
  ],
});
document.body.append(GameNav.bar(nav));

// ---- Dev mode (?dev): money, speed and time skips for testing on a phone ------------------------------------
if (DEV) {
  const box = $("dev");
  box.hidden = false;
  box.innerHTML = `<button data-d="cash">+$</button><button data-d="speed">×1</button><button data-d="hour">+1h</button>`;
  box.addEventListener("click", (e) => {
    const d = e.target.dataset.d;
    if (d === "cash") { sim.s.cash += Math.max(1000, sim.s.cash * 2); }
    if (d === "speed") { speed = speed === 1 ? 5 : speed === 5 ? 20 : 1; e.target.textContent = "×" + speed; }
    if (d === "hour") { const r = sim.advance(3600); toast("+1h: +$" + fmt(r.cash)); }
    writeSave();
  });
}

// For the tests (tests/idle-miner/e2e.mjs) and the cover (scripts/idle-miner-cover.mjs).
window.IdleMiner = { get sim() { return sim; }, get state() { return state; }, setState, view, writeSave, freeze() { frozen = true; }, toggleZoom };
setState("menu");
