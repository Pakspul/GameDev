// Skyloop: the app shell. Dragging planes (merge, move, swap, scrap), Buy, Turbo, the hangar (every plane and
// the shop), the HUD, the cards (welcome back, a new airfield, the last plane, start over), the lobby, sound
// and saving. The rules live in src/core.js (numbers in src/config.js), src/render.js draws them.
//
// Saves under "skyloop.v1" in localStorage: the game (src/core.js toJSON), when it was saved (for the time
// away), the sound switches and which tips were shown. The planes keep flying while the page is open (also
// behind the menu); while it is closed or hidden they earn at the offline rate (CONFIG.offline).
import { CONFIG } from "./src/config.js";
import { Sky, short } from "./src/core.js";
import { Renderer, thumb } from "./src/render.js";
import { PLANES, tint } from "./src/planes.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const COIN = '<i class="coin" aria-hidden="true"></i>';
const PLANE_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2c.8 0 1.4.9 1.4 2.2V9l7.6 4.3v2l-7.6-2.2v4.8l2.3 1.7v1.6L12 20.4l-3.7.8v-1.6l2.3-1.7v-4.8L3 15.3v-2L10.6 9V4.2C10.6 2.9 11.2 2 12 2z"/></svg>';

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "skyloop.v1";
function loadSave() {
  const fresh = { sky: null, t: 0, sound: true, haptics: true, tips: {} };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") Object.assign(fresh, s, { tips: { ...(s.tips || {}) } });
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
const save = loadSave();
let sky = new Sky(save.sky || { coins: 50 });
function writeSave() {
  save.sky = sky.toJSON();
  save.t = Date.now();
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ }
}

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";        // menu | play | pause
let drag = null;           // { pad, x, y, x0, y0, moved, over, scrap, id }
let raf = 0, lastTs = 0, lastHud = 0, lastSave = 0, toastTimer = 0;
const cards = [];          // cards waiting to be shown, one at a time
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
R.setSky(sky);
const now = () => performance.now() / 1000;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const planeName = (t) => _t("p." + t);
const fieldName = (f) => _t("field." + CONFIG.airfields[f].id);
const thumbs = new Map();
function img(t, size, look = "parked") {
  const k = `${t}|${size}|${look}`;
  if (!thumbs.has(k)) thumbs.set(k, thumb(t, size, look));
  return thumbs.get(k);
}

// ---- Time passing -------------------------------------------------------------------------------------------
/** The time away since the last save: planes earned at the offline rate. Shows a card when it's worth it. */
function catchUp() {
  if (!save.t) return;
  const away = (Date.now() - save.t) / 1000;
  const coins = sky.away(away);
  sky.events.length = 0;
  if (coins > 0) {
    cards.push({
      art: img(sky.best, 120), eyebrow: _t("away.eyebrow"), title: _t("away.title"),
      big: COIN + short(coins), text: _t("away.text", { time: _t("away.time", { s: Math.min(away, CONFIG.offline.max) }) }),
      main: _t("collect"),
    });
  }
  writeSave();
  showCard();
}

// ---- Frame loop: runs while the page is visible, capped at 30 frames a second --------------------------------
function frame(ts) {
  raf = requestAnimationFrame(frame);
  if (ts - lastTs < 1000 / 31) return;
  const dt = lastTs ? Math.min(0.5, (ts - lastTs) / 1000) : 0;
  lastTs = ts;
  sky.tick(dt);
  drain();
  R.draw(now());
  if (ts - lastHud > 200) { lastHud = ts; updateHud(); }
  if (ts - lastSave > 3000) { lastSave = ts; writeSave(); }
}
function startLoop() { if (!raf) { lastTs = 0; raf = requestAnimationFrame(frame); } }
function stopLoop() { cancelAnimationFrame(raf); raf = 0; }

// ---- Events from the rules ----------------------------------------------------------------------------------
function drain() {
  if (!sky.events.length) return;
  const ev = sky.events.slice();
  sky.events.length = 0;
  R.onEvents(ev, now());
  let hud = false;
  for (const e of ev) {
    if (e.type !== "lap" || state === "play") sound.play(e);
    if (e.type === "merge") { haptic(15); hud = true; }
    else if (e.type === "buy" || e.type === "sell" || e.type === "open" || e.type === "turbo") hud = true;
    else if (e.type === "crate" && !save.tips.crate && state === "play") { save.tips.crate = 1; toast(_t("tip.crate"), 2600); }
    else if (e.type === "best") {
      haptic(30); hud = true;
      if (e.tier >= 2) toast(`<img src="${img(e.tier, 56)}" alt=""><span>${_t("toast.best")}<small>${_t("toast.bestText", { n: e.tier, name: planeName(e.tier) })}</small></span>`, 2600, true);
      if (e.tier === CONFIG.tiers) cards.push({ art: img(e.tier, 120), eyebrow: _t("finale.eyebrow"), title: planeName(e.tier), text: _t("finale.text"), main: _t("keepFlying") });
      else if (e.tier > CONFIG.shopBack + 1) later(2.8, () => { if (state === "play") toast(_t("toast.shop", { n: sky.shopTop }), 2200); });
    } else if (e.type === "airfield") {
      hud = true;
      R.setSky(sky);
      const f = CONFIG.airfields[e.field];
      cards.push({ art: img(sky.best, 120), eyebrow: _t("airfield.eyebrow"), title: fieldName(e.field), text: _t("airfield.text", { n: f.slots }), main: _t("flyOn"), sound: "airfield" });
    }
  }
  if (hud) { updateHud(); writeSave(); }
  if (cards.length) showCard();
}
function later(sec, fn) { setTimeout(fn, sec * 1000); }

// ---- Input: drag planes, tap crates -------------------------------------------------------------------------
const cv = $("cv");
const canAct = () => state === "play" && $("card").hidden && $("shop").hidden;
function overScrap(x, y) {
  const r = $("buyBtn").getBoundingClientRect();
  return x >= r.left - 8 && x <= r.right + 8 && y >= r.top - 8 && y <= r.bottom + 8;
}
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (!canAct() || drag) return;
  const i = R.hit(e.clientX, e.clientY);
  if (i < 0) return;
  const v = sky.pads[i];
  if (v < 0) { sky.open(i); drain(); return; }
  if (v > 0) {
    drag = { pad: i, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, moved: false, over: -1, scrap: false, id: e.pointerId };
    cv.setPointerCapture?.(e.pointerId);
    sound.play({ type: "pick" }); haptic(8);
  }
});
cv.addEventListener("pointermove", (e) => {
  if (!drag || e.pointerId !== drag.id) return;
  drag.x = e.clientX; drag.y = e.clientY;
  if (!drag.moved && Math.hypot(drag.x - drag.x0, drag.y - drag.y0) > 8) {
    drag.moved = true;
    R.drag = drag;
    const b = $("buyBtn");
    b.classList.add("scrap");
    $("buyWhat").textContent = _t("scrap");
    $("buyPrice").innerHTML = _t("scrap.for", { n: short(sky.sellValue(drag.pad)) });
  }
  if (!drag.moved) return;
  drag.over = R.hit(drag.x, drag.y);
  drag.scrap = overScrap(drag.x, drag.y);
  $("buyBtn").classList.toggle("over", drag.scrap);
});
function endDrag(e, cancel) {
  if (!drag || e.pointerId !== drag.id) return;
  const d = drag;
  drag = null; R.drag = null;
  $("buyBtn").classList.remove("scrap", "over");
  if (!cancel && !d.moved) {
    const t = sky.pads[d.pad];
    if (t > 0) toast(`<img src="${img(t, 56)}" alt=""><span>${planeName(t)}<small>${_t("shop.tier", { n: t, v: short(sky.lapValue(t)) })}</small></span>`, 1800, true);
  } else if (!cancel && d.scrap) { sky.sell(d.pad); haptic(20); }
  else if (!cancel && d.over >= 0 && d.over !== d.pad) {
    const kind = sky.drop(d.pad, d.over);
    if (!kind) sound.play({ type: "nope" });
  }
  drain();
  updateHud();
}
cv.addEventListener("pointerup", (e) => endDrag(e, false));
cv.addEventListener("pointercancel", (e) => endDrag(e, true));

// ---- Buttons ------------------------------------------------------------------------------------------------
function buy(t = sky.buyTier()) {
  sound.unlock();
  if (!canAct() && $("shop").hidden) return false;
  if (sky.full) { sound.play({ type: "nope" }); toast(_t("toast.full"), 2600); return false; }
  if (sky.coins < sky.price(t)) { sound.play({ type: "nope" }); toast(_t("toast.poor"), 1400); return false; }
  sky.buy(t);
  drain();
  if (!save.tips.merge) { save.tips.merge = 1; toast(_t("tip.merge"), 3000); }
  return true;
}
function turbo() {
  sound.unlock();
  if (!canAct()) return;
  if (sky.turbo()) { haptic(25); drain(); return; }
  if (sky.turboLeft <= 0) toast(_t("turbo.charge", { n: CONFIG.turbo.need - sky.charge }), 1600);
}
$("buyBtn").addEventListener("click", () => { if (!drag) buy(); });
$("turboBtn").addEventListener("click", turbo);
$("shopBtn").addEventListener("click", () => { sound.unlock(); openShop(); });
$("shopClose").addEventListener("click", closeShop);
$("shop").addEventListener("click", (e) => { if (e.target === $("shop")) closeShop(); });
addEventListener("keydown", (e) => {
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") { play(); return; }
  if (e.key === "Escape" && !$("shop").hidden) { closeShop(); return; }
  if (!canAct()) return;
  if (e.key === "b" || e.key === "B" || e.key === " ") { e.preventDefault(); buy(); }
  else if (e.key === "t" || e.key === "T") turbo();
  else if (e.key === "h" || e.key === "H") openShop();
});

// ---- The hangar ---------------------------------------------------------------------------------------------
function openShop() {
  if (state !== "play") return;
  fillShop();
  $("shop").hidden = false;
  const best = $("shopList").querySelector("li.buyable:last-of-type") || $("shopList").querySelector(".best");
  best?.scrollIntoView({ block: "center" });
}
function closeShop() { $("shop").hidden = true; }
function fillShop() {
  $("shopNote").textContent = _t("shop.note", { n: sky.shopTop });
  const rows = [];
  for (let t = 1; t <= CONFIG.tiers; t++) {
    const made = t <= sky.best, li = document.createElement("li");
    li.className = (made ? "" : "locked") + (t === sky.best ? " best" : "") + (t <= sky.shopTop ? " buyable" : "");
    const c = tint(t), dark = parseInt(c.slice(1), 16), lum = (0.299 * (dark >> 16) + 0.587 * ((dark >> 8) & 255) + 0.114 * (dark & 255)) / 255;
    const name = made ? planeName(t) : _t("shop.lockedName");
    li.innerHTML = `<span class="tier" style="--c:${c};--k:${lum > 0.6 ? "#1d2430" : "#fff"}">${t}</span>` +
      `<img src="${img(t, 54, made ? "parked" : "locked")}" alt="">` +
      `<span class="who"><b>${name}</b><small>${made ? _t("shop.tier", { n: t, v: short(sky.lapValue(t)) }) : _t("shop.locked")}</small></span>`;
    if (t <= sky.shopTop) {
      const b = document.createElement("button");
      b.type = "button";
      b.innerHTML = COIN + short(sky.price(t));
      b.disabled = sky.coins < sky.price(t) || sky.full;
      b.setAttribute("aria-label", _t("buy", { n: t }) + ": " + short(sky.price(t)));
      b.addEventListener("click", () => { if (buy(t)) fillShop(); });
      li.append(b);
    } else if (made) li.insertAdjacentHTML("beforeend", `<span class="tag">${_t("shop.made")}</span>`);
    rows.push(li);
  }
  $("shopList").replaceChildren(...rows);
}

// ---- HUD ----------------------------------------------------------------------------------------------------
function updateHud() {
  $("coins").textContent = short(sky.coins);
  const rate = fmtRate(sky.income() * sky.speed);
  const r = $("rate");
  r.textContent = sky.turboLeft > 0 ? _t("rate.turbo", { n: rate, s: Math.ceil(sky.turboLeft) }) : _t("rate", { n: rate });
  r.classList.toggle("turbo", sky.turboLeft > 0);
  $("fieldName").textContent = fieldName(sky.field);
  $("fieldAir").innerHTML = PLANE_ICON + _t("field.air", { n: sky.fly.size, m: sky.slots });
  const f = sky.airfield, last = sky.field === CONFIG.airfields.length - 1;
  $("fieldGoal").innerHTML = sky.done ? _t("field.done") : `<img src="${img(f.goal, 22, "locked")}" alt="">` + _t(last ? "field.end" : "field.goal", { n: f.goal });
  // Buy: the plane, its tier, its price.
  const t = sky.buyTier(), price = sky.price(t);
  if (!(drag && drag.moved)) {
    $("buyImg").src = img(t, 50);
    $("buyWhat").textContent = _t("buy", { n: t });
    $("buyPrice").innerHTML = COIN + short(price);
    $("buyBtn").classList.toggle("short", sky.coins < price || sky.full);
    $("buyBtn").setAttribute("aria-label", _t("buy", { n: t }) + ": " + short(price));
  }
  // Turbo: a ring that fills with merges; while on, the seconds left.
  const tb = $("turboBtn"), on = sky.turboLeft > 0;
  const part = on ? sky.turboLeft / CONFIG.turbo.secs : sky.charge / CONFIG.turbo.need;
  $("turboRing").style.strokeDashoffset = String(106.8 * (1 - part));
  tb.classList.toggle("ready", sky.turboReady);
  tb.classList.toggle("on", on);
  $("turboCap").textContent = on ? _t("turbo.left", { s: Math.ceil(sky.turboLeft) }) : _t("turbo");
  tb.setAttribute("aria-label", sky.turboReady ? _t("turbo.ready") : _t("turbo.charge", { n: CONFIG.turbo.need - sky.charge }));
  if (!$("shop").hidden) {
    // Keep the shop's buttons in step with the coins (cheap: only their disabled state).
    for (const b of $("shopList").querySelectorAll("button")) {
      const tier = Number(b.closest("li").querySelector(".tier").textContent);
      b.disabled = sky.coins < sky.price(tier) || sky.full;
    }
  }
}
function fmtRate(n) { return n < 10 ? n.toFixed(1).replace(".", I18n.lang === "nl" ? "," : ".") : short(n); }

function toast(html, ms = 1800, big = false) {
  const el = $("toast");
  el.innerHTML = html;
  el.classList.toggle("big", big);
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}

// ---- Cards: one at a time -----------------------------------------------------------------------------------
function showCard() {
  if (!$("card").hidden || !cards.length) return;
  const c = cards.shift();
  if (c.art) $("cardArt").src = c.art; else $("cardArt").removeAttribute("src");
  $("cardEyebrow").textContent = c.eyebrow || "";
  $("cardTitle").textContent = c.title;
  $("cardBig").innerHTML = c.big || "";
  $("cardText").innerHTML = c.text || "";
  const main = $("cardMain"), alt = $("cardAlt");
  main.textContent = c.main;
  main.onclick = () => { closeCard(); c.onMain?.(); };
  alt.hidden = !c.alt;
  alt.textContent = c.alt || "";
  alt.onclick = () => { closeCard(); c.onAlt?.(); };
  if (c.sound) sound.play({ type: c.sound });
  $("card").hidden = false;
  main.focus({ preventScroll: true, focusVisible: false });
}
function closeCard() { $("card").hidden = true; setTimeout(showCard, 150); }
function askReset() {
  cards.unshift({
    eyebrow: "", title: _t("reset.title"), text: _t("reset.text"), main: _t("reset.no"), alt: _t("reset"),
    onAlt: () => {
      sky = new Sky({ coins: 50 });
      save.tips = {};
      R.setSky(sky); R.fx = []; R.padFx.clear(); R.flyFx.clear();
      writeSave(); updateHud();
      if (state !== "menu") toMenu();
      else refreshMenu();
    },
  });
  showCard();
}

// ---- Screens ------------------------------------------------------------------------------------------------
function setState(s) {
  state = s;
  document.body.classList.remove("state-menu", "state-play", "state-pause");
  document.body.classList.add("state-" + s);
  $("menu").hidden = s !== "menu";
  $("tools").hidden = s === "menu";
  if (s === "pause") nav.open(); else if (nav.isOpen()) nav.close();
  placeNav();
}
function layout() {
  R.top = Math.round($("hud").getBoundingClientRect().bottom);
  R.bottom = Math.round(window.innerHeight - $("tools").getBoundingClientRect().top);
  R.resize();
}
function play() {
  sound.unlock();
  setState("play");
  layout();
  updateHud();
  if (!save.tips.fly) { save.tips.fly = 1; toast(_t("tip.fly", { n: sky.slots }), 3200); }
}
function toMenu() {
  if (drag) { drag = null; R.drag = null; }
  closeShop();
  writeSave();
  refreshMenu();
  setState("menu");
}

// ---- The lobby ----------------------------------------------------------------------------------------------
function refreshMenu() {
  const started = sky.best > 1 || sky.earned > 0;
  const stats = [[String(sky.best), _t("st.best")], [fmtRate(sky.income()), _t("st.rate")], [short(sky.coins), _t("st.coins")]];
  const card = GameLobby.play({
    eyebrow: fieldName(sky.field), title: started ? planeName(sky.best) : _t("play.title"),
    text: started ? _t("play.going") : _t("play.text"),
    action: { label: started ? _t("resume") : _t("play.new"), onClick: play },
    stats,
  });
  $("lobby").replaceChildren(card);
}

// ---- Back (top left) and the menu drawer (top right) ------------------------------------------------------
const nav = GameNav.create({
  title: () => "Skyloop",
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => [
    state === "pause" && { icon: "play", label: _t("resume"), onSelect() {} },
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4, 5].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    { icon: "info", label: _t("honest"), html: "<p>" + _t("honest.text") + "</p>" },
    { icon: "restart", label: _t("reset"), onSelect() { askReset(); } },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "menu") { navBar.append(nav.back, nav.menu); nav.setBack(); }
  else { const row = $("hud").querySelector(".hud-row"); row.prepend(nav.back); row.append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
}

// Closed or hidden: save, stop drawing. Back: count the time away at the offline rate.
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { writeSave(); stopLoop(); if (state === "play") setState("pause"); }
  else { catchUp(); startLoop(); }
});
addEventListener("pagehide", writeSave);
addEventListener("resize", () => { layout(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); updateHud(); });

// ---- Start: the menu over the airfield, planes already flying -----------------------------------------------
refreshMenu();
setState("menu");
layout();
updateHud();
catchUp();
startLoop();

window.Skyloop = {
  get state() { return state; }, get sky() { return sky; }, set sky(s) { sky = s; R.setSky(s); updateHud(); },
  get save() { return save; }, get renderer() { return R; },
  play, toMenu, buy, turbo, openShop, closeShop, writeSave, catchUp, updateHud,
  /** Page points for the tests' taps and drags. */
  padPoint: (i) => R.padPoint(i),
  buyPoint: () => { const r = $("buyBtn").getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; },
};
