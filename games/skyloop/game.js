// Skyloop: the app shell. Dragging planes (merge, move, swap, scrap), tapping balloons, Buy, Turbo, the hangar
// (every plane and the shop, and the Flight School: seasons and perks), the HUD with the flight orders, the
// cards (welcome back, a new airfield, the last plane, the Flight School, a new season, start over), the lobby,
// sound, saving and the developer switch (?dev). The rules live in src/core.js (numbers in src/config.js), src/render.js draws them.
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
const STAR = '<i class="star" aria-hidden="true">★</i>';
const DEV = /[?&]dev(?!=0)/.test(location.search);
/** Small line icons for the orders (24×24, stroked). */
const ICON = {
  merge: '<path d="M6 4v5a4 4 0 0 0 4 4h4M18 4v5a4 4 0 0 1-4 4M12 13v7"/>',
  laps: '<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v4h-4"/>',
  crates: '<rect x="4" y="8" width="16" height="12" rx="2"/><path d="M12 8v12M4 13h16M12 8c-2-4-6-4-6-1s6 1 6 1c2-4 6-4 6-1s-6 1-6 1"/>',
  turbo: '<path d="M13.5 2L5 13.5h6L9.5 22 19 10h-6.2z"/>',
  balloon: '<path d="M12 3c4 0 6.5 3 6.5 6.5S14 16 12 16 5.5 13 5.5 9.5 8 3 12 3z"/><path d="M10.5 16l-.5 2.5h4l-.5-2.5M10 18.5v2.5h4v-2.5"/>',
  buy: '<circle cx="12" cy="12" r="8"/><path d="M12 7v10M9.5 9.5h4a1.5 1.5 0 0 1 0 3h-3a1.5 1.5 0 0 0 0 3h4"/>',
};
const svg = (k) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[k]}</svg>`;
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
let speed = 1;             // the developer switch's time speed-up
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
R.words = { lucky: _t("lucky") };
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
      big: COIN + short(coins), text: _t("away.text", { time: _t("away.time", { s: Math.min(away, CONFIG.offline.max) }), p: Math.round(sky.offlineRate * 100) }),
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
  sky.tick(dt * speed);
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
    if (e.type === "merge") { haptic(e.lucky ? 30 : 15); hud = true; }
    else if (e.type === "buy" || e.type === "sell" || e.type === "open" || e.type === "turbo" || e.type === "perk") hud = true;
    else if (e.type === "pop") { haptic(20); hud = true; if (e.kind === "turbo") toast(_t("toast.popTurbo"), 1600); }
    else if (e.type === "balloon" && !save.tips.balloon && state === "play") { save.tips.balloon = 1; toast(_t("tip.balloon"), 2600); }
    else if (e.type === "chain" && e.n === CONFIG.chain.from && !save.tips.chain && state === "play") { save.tips.chain = 1; toast(_t("tip.chain"), 2400); }
    else if (e.type === "order") {
      hud = true;
      const what = e.pad >= 0 ? _t("toast.orderCrate", { n: e.tier }) : COIN + "+" + short(e.coins);
      if (state === "play") toast(`<span>${_t("toast.order")}<small>${orderText(e.order)} · ${what}</small></span>`, 2200, true);
    } else if (e.type === "school") {
      cards.push({ eyebrow: _t("school.eyebrow"), title: _t("school.open"), big: STAR, text: _t("school.openText", { n: CONFIG.season.from }), main: _t("gotIt"), alt: _t("school.look"), onAlt: () => openShop("school") });
    } else if (e.type === "season") {
      hud = true;
      R.setSky(sky);
      cards.push({ eyebrow: _t("season.eyebrow", { n: e.season }), title: weatherName(e.weather), big: STAR + e.stars, text: _t("season.text", { w: weatherText(e.weather) }), main: _t("school.go"), onMain: () => openShop("school"), alt: _t("later") });
    }
    else if (e.type === "crate" && !save.tips.crate && state === "play") { save.tips.crate = 1; toast(_t("tip.crate"), 2600); }
    else if (e.type === "best") {
      haptic(30); hud = true;
      if (e.tier >= 2) toast(`<img src="${img(e.tier, 56)}" alt=""><span>${_t("toast.best")}<small>${_t("toast.bestText", { n: e.tier, name: planeName(e.tier) })}</small></span>`, 2600, true);
      if (e.tier === CONFIG.tiers) cards.push({ art: img(e.tier, 120), eyebrow: _t("finale.eyebrow"), title: planeName(e.tier),
        big: e.time != null && sky.season > 1 ? _t(e.record ? "finale.record" : "finale.time", { t: _t("away.time", { s: e.time }) }) : "",
        text: _t("finale.text", { n: sky.starsFor(CONFIG.tiers) }), main: _t("keepFlying") });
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
  if (R.hitBalloon(e.clientX, e.clientY, now())) { sky.pop(); drain(); return; }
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
$("field").addEventListener("click", () => { if (sky.seasonOpen && canAct()) { sound.unlock(); openShop("school"); } });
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
let tab = "planes";
function openShop(which = "planes") {
  if (state !== "play") return;
  tab = which === "school" && sky.seasonOpen ? "school" : "planes";
  fillShop();
  $("shop").hidden = false;
  if (tab === "planes") {
    const best = $("shopList").querySelector("li.buyable:last-of-type") || $("shopList").querySelector(".best");
    best?.scrollIntoView({ block: "center" });
  } else $("schoolBox").scrollTop = 0;
}
for (const b of document.querySelectorAll("#shopTabs [data-tab]")) b.addEventListener("click", () => { tab = b.dataset.tab; fillShop(); });
function closeShop() { $("shop").hidden = true; }
function fillShop() {
  $("shopTabs").hidden = !sky.seasonOpen;
  for (const b of document.querySelectorAll("#shopTabs [data-tab]")) b.setAttribute("aria-selected", String(b.dataset.tab === tab));
  $("shopTitle").textContent = tab === "school" ? _t("school") : _t("hangar");
  $("tabStars").innerHTML = STAR + sky.stars;
  $("shopList").hidden = tab !== "planes";
  $("schoolBox").hidden = tab !== "school";
  if (tab === "school") { fillSchool(); return; }
  $("shopNote").textContent = _t("shop.note", { n: sky.shopTop });
  const rows = [];
  for (let t = 1; t <= CONFIG.tiers; t++) {
    const made = t <= sky.best, known = t <= sky.seen, li = document.createElement("li");
    li.className = (known ? "" : "locked") + (t === sky.best ? " best" : "") + (t <= sky.shopTop ? " buyable" : "");
    const c = tint(t), dark = parseInt(c.slice(1), 16), lum = (0.299 * (dark >> 16) + 0.587 * ((dark >> 8) & 255) + 0.114 * (dark & 255)) / 255;
    const name = known ? planeName(t) : _t("shop.lockedName");
    const stars = sky.seasonOpen && sky.starsFor(t) ? ` · ${STAR}${sky.starsFor(t)}` : "";
    li.innerHTML = `<span class="tier" style="--c:${c};--k:${lum > 0.6 ? "#1d2430" : "#fff"}">${t}</span>` +
      `<img src="${img(t, 54, known ? "parked" : "locked")}" alt="">` +
      `<span class="who"><b>${name}</b><small>${known ? _t("shop.tier", { n: t, v: short(sky.lapValue(t)) }) + stars : _t("shop.locked")}</small></span>`;
    if (t <= sky.shopTop) {
      const b = document.createElement("button");
      b.type = "button";
      b.innerHTML = COIN + short(sky.price(t));
      b.disabled = sky.coins < sky.price(t) || sky.full;
      b.setAttribute("aria-label", _t("buy", { n: t }) + ": " + short(sky.price(t)));
      b.addEventListener("click", () => { if (buy(t)) fillShop(); });
      li.append(b);
    } else if (made) li.insertAdjacentHTML("beforeend", `<span class="tag">${_t("shop.made")}</span>`);
    else if (known) li.insertAdjacentHTML("beforeend", `<span class="tag">${_t("shop.before")}</span>`);
    rows.push(li);
  }
  $("shopList").replaceChildren(...rows);
}

// ---- The Flight School: the season, stars and perks ----------------------------------------------------------
const weatherName = (w) => _t("w." + w);
const weatherText = (w) => _t("w." + w + ".text");
/** What a perk does at a level, as a short line ("+50%", "every 6 s"). */
function perkNow(id, L) {
  const P = CONFIG.perk;
  switch (id) {
    case "tailwind": return "+" + Math.round(P.tailwind * L * 100) + "%";
    case "headstart": return _t("perk.tier", { n: 1 + P.headstart * L });
    case "crew": return L ? _t("perk.every", { n: P.crew[L] }) : "–";
    case "crates": return _t("perk.every", { n: CONFIG.crate.every - P.crateSecs * L });
    case "turbo": return (CONFIG.turbo.secs + P.turboSecs * L) + " s";
    case "wingman": return "+" + P.wingman * L;
    case "lucky": return Math.round(P.lucky * L * 100) + "%";
    case "night": return Math.round((CONFIG.offline.rate + P.night * L) * 100) + "%";
    case "haggle": return "−" + Math.round((1 - Math.pow(P.haggle, L)) * 100) + "%";
  }
  return "";
}
function fillSchool() {
  const pend = sky.starsPending, next = sky.season + 1;
  $("shopNote").innerHTML = _t("school.note");
  const parts = [];
  parts.push(`<section class="season-box">
    <div class="season-top"><span class="eyebrow">${_t("season.eyebrow", { n: sky.season })}</span>${sky.weather ? `<span class="wx">${weatherName(sky.weather)}</span>` : ""}</div>
    ${sky.weather ? `<p class="muted small">${weatherText(sky.weather)}</p>` : ""}
    <p class="${pend ? "worth" : "small"}">${pend ? _t("school.worth", { n: pend }) : _t("school.none", { n: CONFIG.season.from })}</p>
    <p class="muted small">${_t("school.how", { a: CONFIG.season.from, b: CONFIG.tiers, n: sky.starsFor(CONFIG.tiers) })}</p>
    ${pend ? `<button type="button" class="primary" id="seasonGo">${_t("school.start", { n: next })}</button>` : ""}
    ${sky.fastest != null ? `<p class="muted small">${_t("school.record", { t: _t("away.time", { s: sky.fastest }) })}</p>` : ""}
  </section>`);
  parts.push(`<p class="bank">${_t("school.bank", { n: sky.stars })}</p><ol class="perks">`);
  for (const p of CONFIG.perks) {
    const L = sky.lv(p.id), cost = sky.perkCost(p.id), max = L >= p.max;
    const pips = Array.from({ length: p.max }, (_, i) => `<i class="${i < L ? "on" : ""}"></i>`).join("");
    parts.push(`<li><span class="who"><b>${_t("perk." + p.id)}</b><small>${_t("perk." + p.id + ".text")}</small>
      <span class="lvl"><span class="pips">${pips}</span>${L ? `<em>${perkNow(p.id, L)}</em>` : ""}${!max ? ` <span class="muted">→ ${perkNow(p.id, L + 1)}</span>` : ""}</span></span>
      ${max ? `<span class="tag">${_t("perk.max")}</span>` : `<button type="button" data-perk="${p.id}" ${sky.stars < cost ? "disabled" : ""} aria-label="${_t("perk." + p.id)}: ${cost}">${STAR}${cost}</button>`}</li>`);
  }
  parts.push("</ol>");
  $("schoolBox").innerHTML = parts.join("");
  $("seasonGo")?.addEventListener("click", askSeason);
  for (const b of $("schoolBox").querySelectorAll("[data-perk]")) b.addEventListener("click", () => {
    if (sky.buyPerk(b.dataset.perk)) { sound.play({ type: "perk" }); haptic(20); drain(); fillShop(); }
  });
}
function askSeason() {
  const pend = sky.starsPending, next = sky.season + 1;
  cards.unshift({
    eyebrow: _t("season.eyebrow", { n: next }), title: _t("school.ask", { n: next }), big: STAR + pend,
    text: _t(pend ? "school.askText" : "school.askNone", { n: pend }), main: _t("school.start", { n: next }), alt: _t("notYet"),
    onMain: () => {
      closeShop();
      if (drag) { drag = null; R.drag = null; }
      sky.newSeason();
      R.fx = []; R.padFx.clear(); R.flyFx.clear();
      drain();
      writeSave(); updateHud();
    },
  });
  showCard();
}

// ---- Orders -------------------------------------------------------------------------------------------------
function orderText(o) { return _t("order." + o.k, { n: o.need, t: o.tier }); }
let ordersKey = "";
function updateOrders() {
  const box = $("orders");
  const show = sky.orders.length > 0;
  box.hidden = !show;
  if (!show) return;
  const key = sky.orders.map((o) => o.k + o.tier + o.need).join();
  if (key !== ordersKey) {
    ordersKey = key;
    box.replaceChildren(...sky.orders.map((o, i) => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "order"; b.dataset.i = i;
      const icon = o.k === "make" ? `<img src="${img(o.tier, 22)}" alt="">` : svg(o.k);
      b.innerHTML = `${icon}<span class="o-txt"><b></b><small>${_t("order.short." + o.k, { t: o.tier })}</small></span>${o.crate ? '<i class="o-gift" aria-hidden="true"></i>' : ""}`;
      b.addEventListener("click", () => {
        const o2 = sky.orders[i];
        if (o2) toast(`<span>${orderText(o2)}<small>${o2.crate ? _t("order.payCrate") : _t("order.payCoins", { n: CONFIG.orders.coinSecs })}</small></span>`, 2400, true);
      });
      return b;
    }));
  }
  sky.orders.forEach((o, i) => {
    const b = box.children[i];
    if (!b) return;
    b.querySelector("b").textContent = `${short(o.n)}/${short(o.need)}`;
    b.style.setProperty("--p", String(o.n / o.need));
    b.setAttribute("aria-label", `${orderText(o)}: ${o.n}/${o.need}`);
  });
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
  $("fieldGoal").innerHTML = sky.done ? (sky.seasonOpen ? _t("field.season", { n: sky.starsPending }) : _t("field.done")) : `<img src="${img(f.goal, 22, "locked")}" alt="">` + _t(last ? "field.end" : "field.goal", { n: f.goal });
  const pend = sky.starsPending;
  $("fieldStars").hidden = sky.done || !sky.seasonOpen || !pend;
  $("fieldStars").innerHTML = STAR + pend;
  $("field").classList.toggle("tap", sky.seasonOpen);
  updateOrders();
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
  const part = on ? sky.turboLeft / sky.turboSecs : sky.charge / CONFIG.turbo.need;
  $("turboRing").style.strokeDashoffset = String(106.8 * (1 - part));
  tb.classList.toggle("ready", sky.turboReady);
  tb.classList.toggle("on", on);
  $("turboCap").textContent = on ? _t("turbo.left", { s: Math.ceil(sky.turboLeft) }) : _t("turbo");
  tb.setAttribute("aria-label", sky.turboReady ? _t("turbo.ready") : _t("turbo.charge", { n: CONFIG.turbo.need - sky.charge }));
  if (!$("shop").hidden && tab === "planes") {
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
      ordersKey = "";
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
  R.words = { lucky: _t("lucky") };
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
  const stats = [[String(sky.best), _t("st.best")], [fmtRate(sky.income()), _t("st.rate")], sky.seasonOpen ? [String(sky.stars), _t("st.stars")] : [short(sky.coins), _t("st.coins")]];
  const card = GameLobby.play({
    eyebrow: (sky.season > 1 ? _t("season.eyebrow", { n: sky.season }) + " · " : "") + fieldName(sky.field), title: started ? planeName(sky.best) : _t("play.title"),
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
    { icon: "help", label: _t("how"), html: "<ul class=\"how\">" + [1, 2, 3, 4, 5, 6, 7].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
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

// ---- Developer switch (?dev, ?dev=0 off): coins, speed, stars and time away, for testing on a phone ----------
if (DEV) {
  const box = $("dev");
  box.hidden = false;
  box.innerHTML = `<button data-d="cash">+$</button><button data-d="speed">×1</button><button data-d="stars">+★50</button><button data-d="tier">+tier</button><button data-d="hour">+1h</button>`;
  box.addEventListener("click", (e) => {
    const d = e.target.dataset.d;
    if (d === "cash") sky.coins += Math.max(1000, sky.coins * 9);
    if (d === "speed") { speed = speed === 1 ? 5 : speed === 5 ? 20 : 1; e.target.textContent = "×" + speed; }
    if (d === "stars") { sky.stars += 50; if (!sky.seasonOpen) sky.seen = CONFIG.season.unlock; }
    if (d === "tier") { const i = sky.freePad(); if (i >= 0) { sky.pads[i] = Math.min(CONFIG.tiers, sky.best + 1); sky.reached(sky.pads[i]); sky.syncFly(); } }
    if (d === "hour") { const c = sky.away(3600); toast("+1h: " + COIN + short(c)); }
    drain(); updateHud(); writeSave();
    if (!$("shop").hidden) fillShop();
  });
}

window.Skyloop = {
  get state() { return state; }, get sky() { return sky; }, set sky(s) { sky = s; R.setSky(s); updateHud(); },
  get save() { return save; }, get renderer() { return R; },
  play, toMenu, buy, turbo, openShop, closeShop, writeSave, catchUp, updateHud, drain,
  /** Where the balloon is now (page pixels), or null. */
  balloonPoint: () => { const b = sky.balloon; if (!b) return null; const p = R.balloonAt(b, now()); return [p.x, p.y]; },
  /** Page points for the tests' taps and drags. */
  padPoint: (i) => R.padPoint(i),
  buyPoint: () => { const r = $("buyBtn").getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; },
};
