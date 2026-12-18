// Idle Miner: the app shell. The frame loop, the stick, the HUD, the shop, first-time hints, time away and
// saving. The rules live in src/sim.js (every number in src/config.js); src/render.js draws them.
//
// Saves under "idle-miner.v1" in localStorage: the whole site (src/sim.js state), when it was saved (for
// time away), and the switches.
import { CONFIG } from "./src/config.js";
import { Sim, layerAt, nextLayer, plotOrigin } from "./src/sim.js";
import { View, fmt } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const P = CONFIG.plot;
const DEV = /[?&]dev(?!=0)/.test(location.search);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "idle-miner.v1";
function loadSave() {
  const fresh = { site: null, at: 0, sound: true, haptics: true, tips: {} };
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
const view = new View($("cv"), $("labels"));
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
  const deeper = r.depth.reduce((a, b) => a + b, 0);
  $("awayText").innerHTML = _t("away.text", { time: duration(r.seconds), cash: fmt(r.cash), m: deeper.toFixed(1) })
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
addEventListener("keydown", (e) => { keys.add(e.code); if (e.code.startsWith("Arrow")) e.preventDefault(); });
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

// ---- The HUD ------------------------------------------------------------------------------------------------
const income = [];          // [time, amount] over the last 30 s, for the $/s shown
let shownCash = sim.s.cash;
function hud(dt) {
  shownCash += (sim.s.cash - shownCash) * Math.min(1, dt * 8);
  if (Math.abs(sim.s.cash - shownCash) < 1) shownCash = sim.s.cash;
  $("cash").textContent = fmt(shownCash);
  const now = sim.s.time;
  while (income.length && income[0][0] < now - 30) income.shift();
  const span = Math.min(30, Math.max(5, now - (income.length ? income[0][0] : now)));
  const rate = income.reduce((a, x) => a + x[1], 0) / span;
  $("rate").textContent = _t("perSec", { n: rate < 10 ? (Math.round(rate * 10) / 10).toString() : fmt(rate) });
  const pl = sim.s.player, k = pl.leg ? pl.leg.plot : sim.plotAt(pl.z), p = sim.plot(k);
  const L = layerAt(p.depth), N = nextLayer(p.depth);
  $("depth").textContent = _t("depthM", { m: p.depth < 10 ? p.depth.toFixed(1) : Math.floor(p.depth) });
  $("layer").textContent = _t("layer." + L.id);
  $("layerDot").style.background = L.color;
  $("next").textContent = N ? _t("nextLayer", { name: _t("layer." + N.id), m: N.from }) : "";
  $("plotName").textContent = sim.s.plots.filter((q) => q.owned).length > 1 ? _t("plotN", { n: k + 1, x: CONFIG.plots[k].value }) : "";
  // Something to buy?
  const can = sim.offers(k).some((o) => o.can);
  $("shopBtn").classList.toggle("ready", can);
}

// Labels over the 3D scene: your bag, each pit's depth, the sign on land for sale, "+$" texts.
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
  if (me && state !== "menu") {
    const cap = sim.playerBag(), full = pl.bag.n >= cap;
    put(me.clone().add(new THREE.Vector3(0, 2.05, 0)), full ? _t("full") : `${pl.bag.n}/${cap}`, full ? "bag full" : "bag");
  }
  view.plots.forEach((v, k) => {
    if (!v) return;
    const p = sim.plot(k), o = plotOrigin(k);
    if (p.owned && v.vd) put(new THREE.Vector3(o[0] - 1.6, -v.vd + 0.05, o[1] + 2.4), _t("depthM", { m: p.depth < 10 ? p.depth.toFixed(1) : Math.floor(p.depth) }), "floor");
    if (!p.owned && v.sign) put(v.sign, `<b>${_t("forSale")}</b><span>${_t("groundX", { x: CONFIG.plots[k].value })}</span><span>$${fmt(CONFIG.plots[k].price)}</span>`, "sign");
  });
  for (const f of view.floating) {
    const pos = f.at.clone().add(new THREE.Vector3(0, f.t * 1.3, 0));
    put(pos, f.text, "pop" + (f.big ? " big" : "") + (f.t > 0.9 ? " fade" : ""));
  }
  if (hint.target) put(hint.target, "", "arrow");
  for (let i = n; i < labelPool.length; i++) labelPool[i].style.display = "none";
}

// ---- First steps: what to do next, with an arrow over the spot ----------------------------------------------
const hint = { key: "", target: null };
function hints() {
  const s = sim.s, pl = s.player, tips = save.tips, k = pl.leg ? pl.leg.plot : sim.plotAt(pl.z), o = plotOrigin(k), p = sim.plot(k);
  const W = (spot, y = 0.6) => new THREE.Vector3(o[0] + spot[0], y, o[1] + spot[1]);
  let key = "", target = null;
  if (!tips.cash) {
    if (pl.leg) key = pl.leg.kind === "down" || pl.leg.kind === "ride" ? "tip.climbing" : "tip.up";
    else if (pl.where === "pit") {
      if (pl.bag.n >= sim.playerBag()) { key = "tip.full"; target = W(P.ladderFoot, -(view.plots[k]?.vd || 1.3) + 2.6); }
      else key = "tip.dig";
    } else if (pl.bag.n > 0) { key = "tip.bin"; target = W(P.bin, 2.0); }
    else { key = "tip.ladder"; target = W(P.ladderTop, 1.4); }
  } else if (!tips.hire && p.workers.length === 0) key = s.cash >= 20 ? "tip.hire" : "tip.more";
  else if (!tips.lift && p.workers.length >= 2 && !p.lift) key = "tip.lift";
  if (s.earned > 0) tips.cash = true;
  if (p.workers.length) tips.hire = true;
  if (p.lift) tips.lift = true;
  hint.target = target;
  if (key !== hint.key) {
    hint.key = key;
    $("hint").textContent = key ? _t(key) : "";
    $("hint").hidden = !key || state !== "play";
  }
}

// ---- The shop -----------------------------------------------------------------------------------------------
const ICONS = {
  worker: '<path d="M12 3a4 4 0 0 1 4 4H8a4 4 0 0 1 4-4zM7 8h10v1.5a5 5 0 0 1-10 0zM5 21c0-3.5 3-6 7-6s7 2.5 7 6z" fill="currentColor"/>',
  tools: '<path d="M4 20l9-9M13 5c3-2 6-1 7 0-3 0-5 2-6 4M11 7l6 6" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
  lift: '<path d="M6 3v18M18 3v18M6 4h12M12 4v5M8 9h8v6H8z" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linejoin="round"/>',
  liftLevel: '<path d="M6 3v18M18 3v18M6 4h12M12 4v5M8 9h8v6H8zM12 17v3M10.5 18.5L12 17l1.5 1.5" stroke="currentColor" stroke-width="2" fill="none"/>',
  excavator: '<path d="M3 19h11v-3H3zM4 16v-4h5l2 4M9 12l5-6 5 5-2 3" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/>',
  excLevel: '<path d="M3 19h11v-3H3zM4 16v-4h5l2 4M9 12l5-6 5 5-2 3" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/>',
  dynamite: '<path d="M7 10h4v11H7zM13 10h4v11h-4zM12 10V6c0-2 2-3 4-3" stroke="currentColor" stroke-width="2" fill="none"/><circle cx="17.5" cy="3" r="1.6" fill="currentColor"/>',
  dynLevel: '<path d="M7 10h4v11H7zM13 10h4v11h-4zM12 10V6c0-2 2-3 4-3" stroke="currentColor" stroke-width="2" fill="none"/><circle cx="17.5" cy="3" r="1.6" fill="currentColor"/>',
  pTool: '<path d="M4 20l9-9M13 5c3-2 6-1 7 0-3 0-5 2-6 4M11 7l6 6" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
  pBag: '<path d="M8 7a4 4 0 0 1 8 0M5 8h14l-1.5 12h-11z" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linejoin="round"/>',
  pBoots: '<path d="M7 3h5v9l7 3v5H5V3z" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linejoin="round"/>',
  plot: '<path d="M3 20l4-14h10l4 14zM9 6v14M15 6v14M4.5 14h15" stroke="currentColor" stroke-width="2" fill="none"/>',
};
let shopOpen = false;
function openShop() {
  shopOpen = true;
  $("shop").hidden = false;
  requestAnimationFrame(() => $("shop").classList.add("open"));
  renderShop();
}
function closeShop() {
  shopOpen = false;
  $("shop").classList.remove("open");
  setTimeout(() => { if (!shopOpen) $("shop").hidden = true; }, 220);
}
$("shopBtn").addEventListener("click", () => { sound.unlock(); shopOpen ? closeShop() : openShop(); });
$("shopClose").addEventListener("click", closeShop);
let shopKey = "";
function renderShop(force) {
  if (!shopOpen) return;
  const pl = sim.s.player, k = pl.leg ? pl.leg.plot : sim.plotAt(pl.z);
  const offers = sim.offers(k);
  const key = k + "|" + offers.map((o) => o.id + o.level + o.price + o.can + o.locked).join(",");
  if (key === shopKey && !force) return;
  shopKey = key;
  $("shopTitle").textContent = sim.s.plots.filter((q) => q.owned).length > 1 ? _t("shop.plot", { n: k + 1 }) : _t("shop.site");
  const card = (o) => {
    const maxed = o.price === null;
    const lvl = o.max ? `<span class="lv">${_t("lv", { n: o.level, max: o.max })}</span>` : "";
    const sub = o.locked ? _t("lock." + o.locked, { m: o.depth }) : maxed ? _t("maxed") : _t("do." + o.id, describe(o));
    return `<div class="item${o.locked ? " locked" : ""}${maxed ? " maxed" : ""}">
      <svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[o.id] || ""}</svg>
      <div class="txt"><b>${_t("item." + o.id)}${lvl}</b><span>${sub}</span></div>
      ${maxed || o.locked ? "" : `<button type="button" class="buy" data-id="${o.id}" ${o.can ? "" : "disabled"}>$${fmt(o.price)}</button>`}
    </div>`;
  };
  const site = offers.filter((o) => o.group === "site"), you = offers.filter((o) => o.group === "you");
  $("shopList").innerHTML = `<h3>${_t("shop.siteHead")}</h3>` + site.map(card).join("") + (you.length ? `<h3>${_t("shop.you")}</h3>` + you.map(card).join("") : "");
}
function describe(o) {
  const x = (n) => (Math.round(n * 10) / 10).toString();
  switch (o.id) {
    case "worker": return { n: o.level };
    case "tools": case "pTool": case "excLevel": return { a: x(o.from), b: x(o.to) };
    case "liftLevel": return { a: o.from[0], b: o.to[0], c: o.from[1], d: o.to[1] };
    case "dynLevel": return { a: o.from[0], b: o.to[0], c: o.from[1], d: o.to[1] };
    case "pBag": return { a: o.from, b: o.to };
    case "pBoots": return { a: Math.round(o.from * 100), b: Math.round(o.to * 100) };
    case "plot": return { x: o.value };
    default: return {};
  }
}
$("shopList").addEventListener("click", (e) => {
  const b = e.target.closest(".buy");
  if (!b) return;
  const pl = sim.s.player, k = pl.leg ? pl.leg.plot : sim.plotAt(pl.z);
  if (sim.buy(k, b.dataset.id)) {
    sound.play("buy");
    haptic(15);
    if (b.dataset.id === "plot") toast(_t("toast.plot"));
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
  const pl = sim.s.player, here = pl.leg ? pl.leg.plot : sim.plotAt(pl.z);
  for (const e of sim.events) {
    if (e.type === "cash") { income.push([sim.s.time, e.amount]); if (e.at === "player") { sound.play("cash"); haptic(10); } else if (e.plot === here) sound.play("coin"); }
    else if (e.type === "dig" && e.who === "player") sound.play("dig");
    else if (e.type === "full") { sound.play("full"); haptic(25); }
    else if (e.type === "blast" && e.plot === here) { sound.play("boom"); haptic(60); }
    else if (e.type === "layer") { if (e.plot === here) toast(_t("toast.layer", { name: _t("layer." + e.layer), x: layerAt(sim.plot(e.plot).depth).value })); }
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
  const s = sim.s, started = s.earned > 0 || s.player.where !== "top" || s.plots[0].dug > 0;
  const deepest = Math.max(...s.plots.map((p) => p.depth));
  $("lobby").replaceChildren(GameLobby.play({
    eyebrow: _t("lobby.eyebrow"), title: started ? _t("lobby.going") : _t("lobby.new"),
    text: started ? _t("lobby.text", { m: Math.floor(deepest), n: s.plots.reduce((a, p) => a + p.workers.length, 0) }) : _t("lobby.first"),
    action: { label: started ? _t("resume") : _t("play"), onClick: () => { sound.unlock(); setState("play"); } },
    stats: started ? [[fmt(s.cash), _t("lobby.cash")], [Math.floor(deepest) + " m", _t("lobby.deepest")]] : [],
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

// For the tests (tests/idle-miner/e2e.mjs).
window.IdleMiner = { get sim() { return sim; }, get state() { return state; }, setState, view, writeSave, freeze() { frozen = true; } };
setState("menu");
