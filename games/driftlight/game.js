// Driftlight: the app shell. The HUD (the stock you've found so far), the tabs (they appear as the game unfolds),
// the panel for each tab (a system's worlds and their buildings, the star map, research, the scout), an
// expedition's controls, the cards (something new, an arrival, welcome back, the end of this part), the ship's
// log, the lobby, sound and saving. The rules live in src/core.js and src/expedition.js (every number in
// src/config.js); src/render.js draws them.
//
// Saves under "driftlight.v1" in localStorage: the world (src/core.js toJSON, including an expedition under way),
// when it was saved (for the time away), what you were looking at, the sound switches, which tips were shown and
// the ship's log. Everything keeps working while the page is open (also behind the menu); while it is closed or
// hidden, time counts at CONFIG.away.rate for up to a day. An expedition waits for you while you're away.
import { CONFIG } from "./src/config.js";
import { World, short, perSec } from "./src/core.js";
import { Renderer, COLORS } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const RES = CONFIG.resources;

// ---- Icons --------------------------------------------------------------------------------------------------
const fillSvg = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
const lineSvg = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const SHADE = 'stroke="rgba(0,0,0,.28)" stroke-width="1.5" fill="none"';
const RES_ICONS = {
  ore: fillSvg(`<path fill="currentColor" d="M7 4l7-1 6 5-1 8-6 5-8-2-3-7z"/><path ${SHADE} d="M7 4l3 7 9-3M10 11l-5 7m5-7l8 5"/>`),
  ice: fillSvg(`<path fill="currentColor" d="M12 2l5.5 6.5L12 22 6.5 8.5z"/><path ${SHADE} d="M6.5 8.5h11M12 2v20"/>`),
  alloy: fillSvg(`<path fill="currentColor" d="M2.5 17l4-9h11l4 9z"/><path ${SHADE} d="M6.5 8l2.5 9m8.5-9L15 17"/>`),
  fuel: fillSvg(`<path fill="currentColor" d="M12 2c4 6 7 9.5 7 13a7 7 0 0 1-14 0c0-3.5 3-7 7-13z"/><path ${SHADE} d="M9 15a3 3 0 0 0 3 3"/>`),
  data: fillSvg(`<path fill="currentColor" d="M12 2l8.5 5v10L12 22l-8.5-5V7z"/><path ${SHADE} d="M12 7v10M7.7 9.5l8.6 5M16.3 9.5l-8.6 5"/>`),
  power: fillSvg(`<path fill="currentColor" d="M13.5 2L5 13.5h6L9.5 22 19 10h-6.2z"/>`),
};
const B_ICONS = {
  mine: lineSvg('<path d="M5 20l9-9"/><path d="M8 6c4-3 9-2 12 2-4-1-7-.5-10 2"/><path d="M13 9l2 2"/>'),
  drill: lineSvg('<path d="M12 3v3M7 6h10l-1.5 6h-7z"/><path d="M9.5 12L12 21l2.5-9"/>'),
  solar: lineSvg('<path d="M3 15l3-9h12l3 9z"/><path d="M8.5 6L7.5 15M15.5 6l1 9M4.5 10.5h15M12 15v5M8 20h8"/>'),
  refinery: lineSvg('<path d="M3 20V10l5 3V9l5 3V5h4l1.5 15z"/><path d="M15 2.5h2.5"/>'),
  lab: lineSvg('<path d="M9 3h6M10 3v6l-5 10a1.5 1.5 0 0 0 1.4 2h11.2a1.5 1.5 0 0 0 1.4-2L14 9V3"/><path d="M7.5 15h9"/>'),
  cracker: lineSvg('<path d="M12 21c-4 0-6-2.5-6-6 0-4 4-6 4-11 3 2 4 5 4 7 1-1 2-2 2-3 2 2 2 4 2 7 0 3.5-2 6-6 6z"/>'),
  skimmer: lineSvg('<circle cx="12" cy="9" r="6"/><path d="M8 14l-3 7M16 14l3 7M12 15v6"/>'),
  unknown: lineSvg('<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01"/>'),
};
const TAB_ICONS = {
  system: lineSvg('<circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="10" ry="4.5"/><circle cx="20.5" cy="10.5" r="1.4" fill="currentColor"/>'),
  map: lineSvg('<circle cx="5" cy="18" r="2"/><circle cx="12" cy="7" r="2"/><circle cx="19" cy="14" r="2"/><path d="M6.2 16.3l4.6-7.6M13.6 8.4l4 4"/>'),
  research: B_ICONS.lab,
  ship: lineSvg('<path d="M21 12l-7-4.5H6L3 12l3 4.5h8z"/><path d="M8 7.5L6 3.5M8 16.5l-2 4"/>'),
};
const UI = {
  brace: lineSvg('<path d="M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6z"/>'),
  scan: lineSvg('<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3M11 8v6M8 11h6"/>'),
  retreat: lineSvg('<path d="M10 6l-6 6 6 6M4 12h16"/>'),
  left: lineSvg('<path d="M15 5l-7 7 7 7"/>'),
  right: lineSvg('<path d="M9 5l7 7-7 7"/>'),
};
const pip = (r) => `<i class="pip" style="color:var(--${r})">${RES_ICONS[r]}</i>`;
const rname = (r) => _t("res." + r).toLowerCase();

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "driftlight.v1";
function loadSave() {
  const fresh = { world: null, t: 0, sound: true, haptics: true, tips: {}, log: [], tab: "system", sys: CONFIG.home, site: CONFIG.home + "/cinder", mapSel: null };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") Object.assign(fresh, s, { tips: { ...(s.tips || {}) }, log: Array.isArray(s.log) ? s.log : [] });
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
const save = loadSave();
let world = new World(save.world || {});
function writeSave() {
  save.world = world.toJSON();
  save.t = Date.now();
  save.tab = tab; save.sys = R.sys; save.site = siteSel; save.mapSel = mapSel;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ }
}

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";         // menu | play | pause
let tab = save.tab;         // system | map | research | ship
let siteSel = save.site;    // the world selected in the system view: "sys/body"
let mapSel = save.mapSel;   // the star selected on the map
let dirty = true;           // the panel needs building again
let panelKey = "";          // what the panel showed last (tab, system, selection)
let live = [];              // functions that keep the panel's numbers and buttons up to date
let raf = 0, lastTs = 0, lastHud = 0, lastSave = 0, lastFloat = 0, toastTimer = 0, logTimer = 0;
let shownDone = false;      // the expedition's result card is up
const cards = [];
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
R.sys = world.claimed.has(save.sys) ? save.sys : CONFIG.home;
const now = () => performance.now() / 1000;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
function names() {
  const n = {};
  for (const s in CONFIG.systems) { n[s] = _t("sys." + s); for (const b of CONFIG.systems[s].bodies) n[b.id] = _t("body." + b.id); }
  return n;
}
R.names = names();

// ---- Time passing -------------------------------------------------------------------------------------------
function catchUp() {
  if (!save.t) return;
  const away = (Date.now() - save.t) / 1000;
  if (away < CONFIG.away.min) return;
  const { seconds, got } = world.away(away);
  world.events.length = 0;
  if (Object.keys(got).length) {
    cards.push({ eyebrow: _t("away.eyebrow"), title: _t("away.title"), big: amounts(got), text: _t("away.text", { time: _t("away.time", { s: seconds }) }), main: _t("collect") });
  }
  writeSave();
  showCard();
}

function frame(ts) {
  raf = requestAnimationFrame(frame);
  if (ts - lastTs < 1000 / 31) return;
  const dt = lastTs ? Math.min(0.5, (ts - lastTs) / 1000) : 0;
  lastTs = ts;
  world.tick(dt);
  const e = world.exp;
  if (e && state === "play" && $("card").hidden && e.phase !== "done") {
    e.tick(dt);
    if (!save.tips.brace && e.rocksNear(e.stats.speed * 2.5) && e.braceReady) { save.tips.brace = 1; toast(_t("tip.brace"), 2600); }
  }
  drain();
  R.view = e ? "exp" : tab === "map" ? "map" : "system";
  if (R.view === "system") R.sel = siteSel; else if (R.view === "map") R.sel = mapSel;
  R.draw(now(), world, e);
  if (ts - lastFloat > 3000 && R.view === "system" && state === "play") { lastFloat = ts; floatOutput(); }
  if (ts - lastHud > 200) { lastHud = ts; if (dirty) buildPanel(); updateHud(); refresh(); }
  if (ts - lastSave > 4000) { lastSave = ts; writeSave(); }
}
function startLoop() { if (!raf) { lastTs = 0; raf = requestAnimationFrame(frame); } }
function stopLoop() { cancelAnimationFrame(raf); raf = 0; }

/** Every few seconds the selected world shows what it made: numbers going up, where they come from. */
function floatOutput() {
  const p = R.bodyPoint(siteSel);
  if (!p) return;
  const here = world.sites[siteSel] || {}, f = world.power.f, sum = {};
  for (const b in here) {
    const s = here[b];
    if (!s.on || CONFIG.buildings[b].supply || CONFIG.buildings[b].use) continue;
    const out = world.output(siteSel, b, s), k = CONFIG.buildings[b].power ? f : 1;
    for (const r in out) sum[r] = (sum[r] || 0) + out[r] * k * 3;
  }
  let dy = 0;
  for (const r in sum) if (sum[r] >= 1) { R.float(p[0], p[1] - 14 - dy, "+" + short(sum[r]), COLORS[r], now()); dy += 16; }
}

// ---- Events from the rules ----------------------------------------------------------------------------------
function drain() {
  const ev = world.events.splice(0);
  const xev = world.exp ? world.exp.events.splice(0) : [];
  const t = now();
  for (const e of ev) {
    if (e.type === "return") sound.play({ type: e.result === "wrecked" ? "wreck" : "arrive" });
    else sound.play(e);
    switch (e.type) {
      case "tap": {
        const p = R.bodyPoint(CONFIG.home + "/cinder");
        if (p) R.float(p[0] + (Math.random() - 0.5) * 30, p[1] - 16, "+" + e.ore, COLORS.ore, t);
        haptic(6);
        break;
      }
      case "unfold": {
        say("unfold." + e.id);
        if (e.id === "tab:research") cards.push({ eyebrow: _t("first.title"), title: _t("tab.research"), text: _t("card.research"), main: _t("ok") });
        if (e.id === "tab:map") cards.push({ eyebrow: _t("first.title"), title: _t("tab.map"), text: _t("card.map"), main: _t("ok"), onMain: () => setTab("map") });
        if (e.id.startsWith("tab:")) { newTabs.add(e.id.slice(4)); buildTabs(); }
        if (e.id.startsWith("body:")) siteSel = CONFIG.home + "/" + e.id.slice(5);
        dirty = true;
        break;
      }
      case "build": case "upgrade": {
        const p = R.bodyPoint(e.site);
        if (p) R.burst(p[0], p[1], "#ffe7b0", t);
        haptic(10);
        dirty = true;
        break;
      }
      case "milestone": toast(_t("b." + e.b) + " · " + _t("lvl", { n: e.lvl }) + " · ×2", 2200); break;
      case "toggle": case "repair": case "shipup": case "research": dirty = true; break;
      case "launch": dirty = true; shownDone = false; break;
      case "return": dirty = true; break;
      case "claim": {
        const S = _t("sys." + e.sys);
        cards.push({ eyebrow: _t("claim.eyebrow"), title: S, text: _t("claim.text", { name: S }), main: _t("map.view"), onMain: () => { R.sys = e.sys; siteSel = e.sys + "/" + CONFIG.systems[e.sys].bodies[0].id; setTab("system"); } });
        dirty = true;
        break;
      }
      case "finale": cards.push({ eyebrow: _t("finale.eyebrow"), title: _t("finale.title"), text: _t("finale.text"), main: _t("onward") }); break;
    }
  }
  const ex = world.exp;
  for (const e of xev) {
    sound.play(e);
    const g = R.expGeom;
    switch (e.type) {
      case "loot": {
        let dy = 0;
        for (const r in e.got) { if (g) R.float(g.sx + 10, g.ly - 30 - dy, "+" + short(e.got[r]) + " " + rname(r), COLORS[r], t); dy += 18; }
        break;
      }
      case "full": toast(_t("exp.full"), 1600); break;
      case "hit": R.flash = t; if (e.hull) haptic(25); break;
      case "near": if (!ex.auto && !save.tips.scan) { save.tips.scan = 1; toast(_t("tip.scan"), 2400); } break;
      case "fight": if (!save.tips.fight) { save.tips.fight = 1; toast(_t("tip.fight"), 2600); } dirty = true; break;
      case "kill": if (g) R.burst(g.sx + 4 * g.u, g.ly, "#ff8a9a", t); haptic(30); dirty = true; break;
      case "stop": case "choose": dirty = true; break;
      case "log": say("log." + e.id); break;
      case "done": dirty = true; break;
    }
  }
  if (ex && ex.phase === "done" && !shownDone) { shownDone = true; resultCard(ex); }
  if (cards.length) showCard();
}

function resultCard(e) {
  const name = _t("sys." + e.route), first = !world.charted.has(e.route);
  const title = e.result === "wrecked" ? _t("ret.wrecked") : e.result === "retreat" ? _t("ret.retreat") : first ? _t("ret.arrived", { name }) : _t("ret.again", { name });
  const text = e.result === "wrecked" ? _t("ret.wrecked.text") : e.result === "retreat" ? _t("ret.retreat.text") : first ? _t("ret.arrived.text") : _t("ret.again.text");
  let big = Object.keys(e.cargo).length ? `<span class="label">${_t("ret.cargo")}</span>` + amounts(e.cargo) : "";
  if (e.result === "arrived" && first) big += `<span class="label">${_t("ret.chart")}</span>` + amounts(CONFIG.routes[e.route].chart);
  cards.push({
    eyebrow: _t("exp.to", { name }), title, big, text, main: _t("ret.unload"),
    onMain: () => { world.endExpedition(); if (e.result === "arrived") mapSel = e.route; setTab(e.result === "wrecked" ? "ship" : "map"); drain(); },
  });
}

// ---- The ship's log -----------------------------------------------------------------------------------------
function say(key, vars) {
  if (!I18n.has(key)) return;
  save.log.push({ k: key, v: vars || null });
  if (save.log.length > 60) save.log.splice(0, save.log.length - 60);
  const el = $("logline");
  el.textContent = _t(key, vars);
  el.classList.remove("fade");
  clearTimeout(logTimer);
  logTimer = setTimeout(() => el.classList.add("fade"), 9000);
}

// ---- HUD ----------------------------------------------------------------------------------------------------
const chipEls = {};
function updateHud() {
  const box = $("stock");
  for (const r of RES) {
    const seen = world.total[r] > 0 || (r === "ore");
    if (!seen) continue;
    if (!chipEls[r]) {
      const c = document.createElement("span");
      c.className = "chip" + (state === "play" ? " new" : "");
      c.style.setProperty("--c", `var(--${r})`);
      c.innerHTML = `${pip(r)}<b></b><small></small>`;
      c.title = _t("res." + r);
      box.append(c);
      chipEls[r] = c;
    }
    const c = chipEls[r], rate = world.rate[r];
    c.querySelector("b").textContent = short(world.res[r]);
    const sm = c.querySelector("small");
    sm.textContent = Math.abs(rate) >= 0.05 ? (rate > 0 ? "+" : "") + _t("perSec", { n: perSec(rate) }) : "";
    sm.classList.toggle("neg", rate < -0.05);
    c.setAttribute("aria-label", `${_t("res." + r)}: ${short(world.res[r])}`);
  }
  // Tab badges: something waiting there.
  for (const b of $("tabs").querySelectorAll("button")) {
    const k = b.dataset.tab;
    let on = false;
    if (k === "research") on = world.researchList().some((x) => x.state === "open" && world.canResearch(x.r.id));
    else if (k === "ship") on = !world.ship.repaired && world.canPay(CONFIG.ship.repair);
    else if (k === "map") on = Object.keys(CONFIG.outpost).some((s) => world.canClaim(s)) || Object.keys(CONFIG.routes).some((id) => !world.charted.has(id) && world.canLaunch(id));
    let badge = b.querySelector(".badge");
    if (on && k !== tab && !badge) b.insertAdjacentHTML("beforeend", '<i class="badge"></i>');
    else if ((!on || k === tab) && badge) badge.remove();
    b.disabled = !!world.exp;
  }
}
function fmtTime(s) {
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
  return h ? `${h}:${String(m).padStart(2, "0")}` : `${m} min`;
}
function toast(html, ms = 1800) {
  const el = $("toast");
  el.innerHTML = html;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), ms);
}

// ---- Tabs ---------------------------------------------------------------------------------------------------
const newTabs = new Set();
function tabsOpen() {
  const out = ["system"];
  if (world.has("tab:map")) out.push("map");
  if (world.has("tab:research")) out.push("research");
  if (world.has("tab:ship")) out.push("ship");
  return out;
}
function buildTabs() {
  const list = tabsOpen(), nav = $("tabs");
  nav.hidden = list.length < 2 || state === "menu";
  nav.replaceChildren(...list.map((k) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.tab = k;
    b.setAttribute("role", "tab");
    b.setAttribute("aria-selected", String(k === tab));
    if (newTabs.has(k)) { b.classList.add("new"); newTabs.delete(k); }
    b.innerHTML = TAB_ICONS[k] + `<span>${_t("tab." + k)}</span>`;
    b.addEventListener("click", () => { sound.unlock(); setTab(k); });
    return b;
  }));
  nav.setAttribute("role", "tablist");
  updateHud();
}
function setTab(k) {
  if (!tabsOpen().includes(k)) k = "system";
  tab = k;
  document.body.classList.toggle("tall", (k === "research" || k === "ship") && !world.exp);
  buildTabs();
  dirty = true;
  buildPanel();
  layout();
}

// ---- The panel ----------------------------------------------------------------------------------------------
function el(tag, cls, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html != null) e.innerHTML = html;
  return e;
}
function costHtml(cost) {
  return '<span class="cost">' + Object.entries(cost).map(([r, n]) => `<span data-r="${r}" data-n="${n}" style="--c:var(--${r})">${pip(r)}${short(n)}</span>`).join("") + "</span>";
}
function amounts(o) {
  return Object.entries(o).filter(([, n]) => n >= 1).map(([r, n]) => `<span style="--c:var(--${r})">${pip(r)}+${short(n)}</span>`).join("");
}
function flowText(o, sign = "+", k = 1) {
  return Object.entries(o).map(([r, n]) => `${sign}${perSec(n * k)} ${r === "power" ? _t("res.power").toLowerCase() : rname(r)}/s`).join(" · ");
}
/** A button that pays `cost()` for `act()`, kept enabled only while it can be paid (and `ok()` holds). */
function payButton(label, cost, act, ok = () => true, cls = "btn") {
  const b = el("button", cls);
  b.type = "button";
  const draw = () => { b.innerHTML = (label ? `<span>${label}</span>` : "") + costHtml(cost()); };
  draw();
  b.addEventListener("click", () => {
    sound.unlock();
    if (!act()) { sound.play({ type: "nope" }); return; }
    drain();
    dirty = true;
  });
  live.push(() => {
    const c = cost();
    b.disabled = !ok() || !world.canPay(c);
    for (const s of b.querySelectorAll(".cost span")) s.classList.toggle("short", (world.res[s.dataset.r] ?? 0) < Number(s.dataset.n));
  });
  return b;
}
function refresh() { for (const f of live) f(); }

function buildPanel() {
  dirty = false;
  live = [];
  const box = $("panelIn"), parts = [];
  if (world.exp) parts.push(...expPanel(world.exp));
  else if (tab === "map") parts.push(...mapPanel());
  else if (tab === "research") parts.push(...researchPanel());
  else if (tab === "ship") parts.push(...shipPanel());
  else parts.push(...systemPanel());
  // Keep the scroll position while you stay on the same thing; start at the top when the view changes.
  const key = (world.exp ? "exp" : tab) + "|" + R.sys + "|" + (tab === "map" ? mapSel : siteSel);
  const keep = key === panelKey ? box.scrollTop : 0;
  panelKey = key;
  box.replaceChildren(...parts);
  box.scrollTop = keep;
  refresh();
}

function systemPanel() {
  const out = [], sys = R.sys, S = CONFIG.systems[sys];
  const held = [...world.claimed];
  const head = el("div", "ph");
  if (held.length > 1) {
    const prev = el("button", "arrow", UI.left); prev.type = "button"; prev.setAttribute("aria-label", _t("prevSystem"));
    const next = el("button", "arrow", UI.right); next.type = "button"; next.setAttribute("aria-label", _t("otherSystem"));
    const go = (d) => { const i = held.indexOf(sys); R.sys = held[(i + d + held.length) % held.length]; siteSel = R.sys + "/" + world.bodies(R.sys)[0].id; dirty = true; };
    prev.onclick = () => go(-1); next.onclick = () => go(1);
    head.append(prev, el("h2", "", _t("sys." + sys)), next);
  } else head.append(el("h2", "", _t("sys." + sys)));
  out.push(head, el("p", "note", _t("star." + sys)));
  // Power: a budget, not a resource.
  if (world.has("b:solar")) {
    const p = el("div", "power", RES_ICONS.power + '<div class="bar"><i></i></div><span></span>');
    live.push(() => {
      const { supply, demand, f } = world.power;
      p.classList.toggle("short", f < 1);
      p.querySelector("i").style.width = (demand > 0 ? Math.min(100, (demand / Math.max(supply, 0.01)) * 100) : 0) + "%";
      p.querySelector("span").textContent = f < 1 ? Math.round(f * 100) + "%" : _t("power.ok", { s: perSec(supply), d: perSec(demand) });
    });
    out.push(p);
    const warn = el("p", "note warn", "");
    live.push(() => { const f = world.power.f; warn.hidden = f >= 1; warn.textContent = _t("power.short", { p: Math.round(f * 100) }); });
    out.push(warn);
  }
  // The worlds of this system.
  const bodies = world.bodies(sys);
  if (!bodies.some((b) => sys + "/" + b.id === siteSel)) siteSel = sys + "/" + bodies[0].id;
  const chips = el("div", "bodies");
  for (const b of bodies) {
    const site = sys + "/" + b.id, c = el("button", "", `<i class="dot" style="--c:${b.color || "#9c8f80"}"></i>${_t("body." + b.id)}`);
    c.type = "button";
    c.setAttribute("aria-pressed", String(site === siteSel));
    c.onclick = () => { siteSel = site; dirty = true; buildPanel(); };
    chips.append(c);
  }
  if (world.hiddenBodies(sys).length) {
    const c = el("button", "q", "?"); c.type = "button"; c.disabled = true; c.title = _t("hiddenBody"); c.setAttribute("aria-label", _t("hiddenBody"));
    chips.append(c);
  }
  out.push(chips);
  const body = world.body(siteSel);
  const mods = Object.entries(body.mod || {}).map(([r, n]) => _t("mod", { r: _t("res." + r), n: String(n).replace(".", I18n.lang === "nl" ? "," : ".") })).join(" · ");
  out.push(el("p", "note", `<b>${_t("body." + body.id)}</b> · ${_t("kind." + body.kind)}${mods ? " · " + mods : ""}`));
  if (siteSel === CONFIG.home + "/cinder") {
    const m = el("button", "mine", `${pip("ore")}<span><b>${_t("mine.btn")}</b><small>${_t("mine.text")} · +${CONFIG.tap.ore}</small></span>`);
    m.type = "button"; m.id = "mineBtn";
    m.addEventListener("click", () => { sound.unlock(); world.tapMine(); drain(); updateHud(); refresh(); });
    out.push(m);
  }
  // Its buildings: built ones, ones you could build, and a glimpse of what you don't know yet.
  const rows = el("ul", "rows");
  const here = world.at(siteSel), fits = world.fits(siteSel);
  const built = fits.filter((b) => here[b]), can = fits.filter((b) => !here[b] && world.known(b)), unknown = fits.filter((b) => !world.known(b));
  for (const b of built) rows.append(buildingRow(siteSel, b));
  for (const b of can) rows.append(buildingRow(siteSel, b));
  if (unknown.length) rows.append(el("li", "row locked", `<span class="ico">${B_ICONS.unknown}</span><span class="who"><b>${_t("unknown")}</b><small>${_t("unknown.text")}</small></span>`));
  out.push(rows);
  return out;
}
function buildingRow(site, b) {
  const d = CONFIG.buildings[b], s = world.at(site)[b];
  const li = el("li", "row" + (s && !s.on ? " off" : ""));
  li.style.setProperty("--c", COLORS[Object.keys(d.make || { power: 1 })[0]] || "#fff");
  li.innerHTML = `<span class="ico">${B_ICONS[b]}</span>`;
  const who = el("span", "who");
  li.append(who);
  if (!s) {
    who.innerHTML = `<b>${_t("b." + b)}</b><small>${_t("bd." + b)}</small>`;
  } else {
    who.innerHTML = `<b>${_t("b." + b)}<em>${_t("lvl", { n: s.lvl })}</em></b><small class="flow"></small><small class="nx"></small>`;
    const flow = who.querySelector(".flow"), nx = who.querySelector(".nx");
    live.push(() => {
      const out = world.output(site, b, s), inp = world.input(b, s);
      const k = d.power || d.use ? world.power.f : 1;
      let txt = s.on ? flowText(out, "+", d.supply ? 1 : k) : _t("off");
      if (s.on && d.use) txt = flowText(inp, "−", k) + " → " + txt;
      if (s.on && d.power) txt += ` · −${perSec(world.powerUse(b, s))} ${_t("res.power").toLowerCase()}`;
      flow.textContent = txt;
      if (s.on && d.use) { const short = Object.keys(inp).find((r) => world.res[r] < 1 && world.rate[r] <= 0.01); if (short) flow.textContent += " · " + _t("starved", { r: rname(short) }); }
      const up = world.output(site, b, { ...s, lvl: s.lvl + 1 });
      const diff = {}; for (const r in up) diff[r] = up[r] - out[r];
      const ms = CONFIG.milestones.find((m) => m > s.lvl);
      nx.textContent = _t("next", { txt: flowText(diff) }) + (ms && ms - s.lvl <= 3 ? " · " + _t("milestoneSoon", { n: ms }) : "");
    });
  }
  const side = el("span", "side");
  if (s && !d.supply && (d.power || d.use)) {
    const sw = el("button", "switch");
    sw.type = "button"; sw.setAttribute("role", "switch"); sw.setAttribute("aria-checked", String(s.on)); sw.setAttribute("aria-label", _t("toggle"));
    sw.onclick = () => { world.toggle(site, b); drain(); };
    side.append(sw);
  }
  side.append(payButton(s ? "" : _t("build"), () => world.cost(site, b), () => world.grow(site, b)));
  li.append(side);
  return li;
}

function mapPanel() {
  const out = [];
  if (!mapSel) mapSel = Object.keys(CONFIG.routes).find((id) => world.routeSeen(id) && !world.charted.has(id)) || CONFIG.home;
  const id = mapSel, S = CONFIG.systems[id], beyond = CONFIG.beyond.find((b) => b.id === id);
  if (beyond) {
    const awake = world.has("archive");
    out.push(el("div", "ph", `<h2>${beyond.rift ? _t("map.rift") : _t("map.faint")}</h2>`));
    out.push(el("p", "note", beyond.rift ? _t(awake ? "map.rift.awake" : "map.rift.text") : _t("map.far")));
    return out;
  }
  const mine = world.claimed.has(id), charted = world.charted.has(id), R0 = CONFIG.routes[id];
  out.push(el("div", "ph", `<h2>${mine || charted ? _t("sys." + id) : _t("map.unknown")}</h2>`));
  if (mine) {
    out.push(el("p", "note", `<b>${_t("map.yours")}</b> · ${_t("star." + id)}`));
    const v = el("button", "btn wide ghost", _t("map.view")); v.type = "button";
    v.onclick = () => { R.sys = id; siteSel = id + "/" + world.bodies(id)[0].id; setTab("system"); };
    out.push(v);
  } else if (charted) {
    out.push(el("p", "note", _t("star." + id)), el("p", "note", _t("map.charted")));
    out.push(payButton(_t("map.outpost"), () => CONFIG.outpost[id], () => world.claim(id), () => true, "btn wide"));
  } else out.push(el("p", "note", _t("map.unknown.text")));
  if (R0 && world.routeSeen(id)) {
    const danger = `<span class="danger" aria-label="${_t("map.danger")} ${Math.round(R0.danger)}/4">` + [1, 2, 3, 4].map((k) => `<i class="${R0.danger >= k - 0.5 ? "on" : ""}"></i>`).join("") + "</span>";
    out.push(el("p", "note", `${_t("map.route", { d: R0.length, f: R0.fuel })} · ${_t("map.danger")} ${danger}` + (world.runs[id] ? " · " + _t("map.runs", { n: world.runs[id] }) : "")));
    if (charted && world.done.has("drones")) out.push(el("p", "note", _t("map.survey", { list: flowText(R0.survey) })));
    if (charted) out.push(el("p", "note", _t("map.again.text")));
    const why = el("p", "note warn");
    const go = el("button", "btn wide" + (charted ? " ghost" : ""), `<span>${charted ? _t("map.again") : _t("map.launch")}</span><span class="cost"><span style="--c:var(--fuel)">${pip("fuel")}${R0.fuel}</span></span>`);
    go.type = "button";
    go.onclick = () => { sound.unlock(); if (world.launch(id)) { haptic(30); drain(); setTab(tab); } };
    live.push(() => {
      go.disabled = !world.canLaunch(id);
      why.hidden = world.canLaunch(id);
      why.textContent = !world.routeOpen(id) ? _t("map.needs", { r: _t("r." + R0.needs) }) : _t("map.fuel", { n: R0.fuel });
    });
    out.push(go, why);
  } else if (!mine && !charted) out.push(el("p", "note", _t("map.far")));
  return out;
}

function researchPanel() {
  const out = [el("div", "ph", `<h2>${_t("tab.research")}</h2>`), el("p", "note", _t("research.note"))];
  const rows = el("ul", "rows");
  for (const { r, state: st } of world.researchList()) {
    const li = el("li", "row" + (st === "open" ? "" : " locked"));
    li.style.setProperty("--c", "var(--data)");
    let sub = _t("rd." + r.id);
    if (st === "locked") sub = _t("research.locked", { list: r.after.filter((a) => !world.has(a)).map((a) => (world.research(a) ? _t("r." + a) : _t("after." + a))).join(", ") });
    if (st === "teaser") sub += " " + _t("research.teaser");
    li.innerHTML = `<span class="ico">${B_ICONS.lab}</span><span class="who"><b>${_t("r." + r.id)}</b><small>${sub}</small></span>`;
    if (st === "open") { const side = el("span", "side"); side.append(payButton("", () => r.cost, () => world.learn(r.id))); li.append(side); }
    rows.append(li);
  }
  out.push(rows);
  if (world.done.size) out.push(el("p", "note", `<b>${_t("research.done")}:</b> ` + [...world.done].map((id) => _t("r." + id)).join(", ")));
  return out;
}

function shipPanel() {
  const out = [];
  if (!world.ship.repaired) {
    out.push(el("div", "ph", `<h2>${_t("ship.repair.title")}</h2>`), el("p", "note", _t("ship.repair.text")));
    out.push(payButton(_t("ship.repair.btn"), () => CONFIG.ship.repair, () => world.repair(), () => true, "btn wide"));
    return out;
  }
  out.push(el("div", "ph", `<h2>${_t("tab.ship")}</h2>`), el("p", "note", _t("ship.note")));
  const st = world.stats();
  out.push(el("div", "stats", ["hull", "shield", "regen", "laser", "cargo", "speed"].map((k) => `<div><small>${_t("s." + k)}</small><b>${k === "speed" ? st[k].toFixed(2) : Math.round(st[k])}</b></div>`).join("")));
  const rows = el("ul", "rows");
  for (const k in CONFIG.ship.upgrades) {
    const u = CONFIG.ship.upgrades[k], lvl = world.shipLevel(k);
    const li = el("li", "row");
    li.style.setProperty("--c", "var(--alloy)");
    const adds = Object.entries(u.add).map(([a, n]) => `${n} ${_t("s." + a).toLowerCase()}`).join(", ");
    li.innerHTML = `<span class="ico">${TAB_ICONS.ship}</span><span class="who"><b>${_t("up." + k)}<em>${_t("lvl", { n: lvl })}</em></b><small>${lvl >= u.max ? _t("up.max") : _t("up.adds", { list: adds })}</small></span>`;
    if (lvl < u.max) { const side = el("span", "side"); side.append(payButton("", () => world.shipCost(k), () => world.shipUp(k))); li.append(side); }
    rows.append(li);
  }
  out.push(rows);
  return out;
}

function expPanel(e) {
  const out = [el("div", "ph", `<h2>${_t("exp.to", { name: world.charted.has(e.route) ? _t("sys." + e.route) : _t("map.unknown") })}</h2>`)];
  const bars = el("div", "bars",
    `<span>${_t("exp.hull")}</span><div class="bar hull"><i></i></div><b class="hv"></b>` +
    `<span>${_t("exp.shield")}</span><div class="bar shield"><i></i></div><b class="sv"></b>` +
    `<span>${_t("exp.cargo")}</span><div class="bar cargo"><i></i></div><b class="cv"></b>`);
  out.push(bars);
  const hold = el("p", "note");
  out.push(hold);
  live.push(() => {
    const st = e.stats;
    bars.querySelector(".hull i").style.width = (e.hull / st.hull) * 100 + "%";
    bars.querySelector(".hull").classList.toggle("low", e.hull / st.hull < 0.35);
    bars.querySelector(".shield i").style.width = (st.shield ? (e.shield / st.shield) * 100 : 0) + "%";
    bars.querySelector(".cargo i").style.width = Math.min(100, (e.used / st.cargo) * 100) + "%";
    bars.querySelector(".hv").textContent = `${Math.ceil(e.hull)}/${st.hull}`;
    bars.querySelector(".sv").textContent = `${Math.floor(e.shield)}/${st.shield}`;
    bars.querySelector(".cv").textContent = `${e.used}/${st.cargo}`;
    hold.innerHTML = e.used ? amounts(e.cargo).replace(/\+/g, "") : _t("exp.cargo") + ": " + _t("exp.empty");
  });
  if (e.phase === "choice") {
    const n = e.enc[e.cur];
    out.push(el("p", "note", `<b>${_t("exp.derelict")}</b> · ${_t("exp.derelict.text")}`));
    const ch = el("div", "choice");
    for (const how of ["salvage", "study"]) {
      const b = el("button", "btn", `<span>${_t("exp." + how)}</span><span class="cost">${Object.entries(n[how]).map(([r, v]) => `<span style="--c:var(--${r})">${pip(r)}+${v}</span>`).join("")}</span>`);
      b.type = "button";
      b.onclick = () => { e.choose(how); drain(); };
      ch.append(b);
    }
    out.push(ch);
  } else if (e.phase === "fight") out.push(el("p", "note warn", _t("exp.fight")));
  const acts = el("div", "acts");
  const brace = el("button", "act", UI.brace + `<span>${_t("exp.brace")}</span><i class="cd"></i>`);
  const scan = el("button", "act scan", UI.scan + `<span>${_t("exp.scan")}</span>`);
  const back = el("button", "act", UI.retreat + `<span>${_t("exp.retreat")}</span>`);
  for (const b of [brace, scan, back]) b.type = "button";
  brace.id = "braceBtn"; scan.id = "scanBtn"; back.id = "retreatBtn";
  brace.onclick = () => { sound.unlock(); if (e.brace()) haptic(15); drain(); };
  scan.onclick = () => { sound.unlock(); e.scan(); drain(); };
  back.onclick = () => { sound.unlock(); e.retreat(); drain(); };
  live.push(() => {
    const ready = e.braceReady && e.phase !== "choice";
    brace.disabled = !ready && e.braceLeft <= 0;
    brace.classList.toggle("ready", ready);
    brace.querySelector(".cd").style.width = e.braceCd > 0 ? (1 - e.braceCd / CONFIG.ship.brace.cooldown) * 100 + "%" : "0";
    const tgt = !!e.scanTarget();
    scan.disabled = !tgt;
    scan.classList.toggle("ready", tgt);
    back.disabled = e.phase === "done";
  });
  acts.append(brace, scan, back);
  out.push(acts);
  return out;
}

// ---- Input on the canvas: pick a world, pick a star ---------------------------------------------------------
$("cv").addEventListener("pointerdown", (ev) => {
  sound.unlock();
  if (state !== "play" || !$("card").hidden || world.exp) return;
  const id = R.hit(ev.clientX, ev.clientY);
  if (!id) return;
  if (R.view === "system" && id !== siteSel) { siteSel = id; dirty = true; buildPanel(); sound.play({ type: "near" }); }
  else if (R.view === "map" && id !== mapSel) { mapSel = id; dirty = true; buildPanel(); sound.play({ type: "near" }); }
});
addEventListener("keydown", (e) => {
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") { play(); return; }
  if (state !== "play" || !$("card").hidden) return;
  const x = world.exp;
  if (x) {
    if (e.key === "b" || e.key === "B" || e.key === " ") { e.preventDefault(); x.brace(); drain(); }
    else if (e.key === "s" || e.key === "S") { x.scan(); drain(); }
  } else if ((e.key === " " || e.key === "m" || e.key === "M") && tab === "system" && siteSel === CONFIG.home + "/cinder") { e.preventDefault(); world.tapMine(); drain(); }
});

// ---- Cards: one at a time -----------------------------------------------------------------------------------
function showCard() {
  if (!$("card").hidden || !cards.length) return;
  const c = cards.shift();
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
  $("card").hidden = false;
  main.focus({ preventScroll: true, focusVisible: false });
}
function closeCard() { $("card").hidden = true; setTimeout(showCard, 150); }
function askReset() {
  cards.unshift({
    title: _t("reset.title"), text: _t("reset.text"), main: _t("reset.no"), alt: _t("reset"),
    onAlt: () => {
      world = new World();
      save.tips = {}; save.log = [];
      R.sys = CONFIG.home; siteSel = CONFIG.home + "/cinder"; mapSel = null; tab = "system";
      for (const r in chipEls) { chipEls[r].remove(); delete chipEls[r]; }
      $("logline").textContent = "";
      writeSave();
      if (state !== "menu") toMenu(); else refreshMenu();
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
  $("panel").hidden = s === "menu";
  if (s === "pause") nav.open(); else if (nav.isOpen()) nav.close();
  buildTabs();
  placeNav();
}
function layout() {
  requestAnimationFrame(() => {
    R.top = Math.round($("hud").getBoundingClientRect().bottom);
    const p = $("panelIn").getBoundingClientRect();
    R.bottom = state === "menu" ? 0 : Math.round(window.innerHeight - (p.height ? p.top : $("tabs").getBoundingClientRect().top));
    if (document.body.classList.contains("tall")) R.bottom = Math.round(window.innerHeight * 0.45);
    R.resize();
  });
}
function play() {
  sound.unlock();
  setState("play");
  setTab(world.exp ? tab : tab);
  updateHud();
  if (!save.tips.start) { save.tips.start = 1; say("play.text"); }
  if (world.exp && world.exp.phase === "done") { shownDone = false; drain(); }
}
function toMenu() {
  writeSave();
  refreshMenu();
  setState("menu");
}
function refreshMenu() {
  const started = world.time > 5 || world.total.ore > 0;
  const card = GameLobby.play({
    eyebrow: _t("sys." + CONFIG.home), title: started ? "Driftlight" : _t("play.title"),
    text: started ? _t("play.going") : _t("play.text"),
    action: { label: started ? _t("resume") : _t("play.new"), onClick: play },
    stats: started ? [[String(world.claimed.size), _t("st.systems")], [String(world.done.size), _t("st.research")], [fmtTime(world.time), _t("st.time")]] : [],
  });
  $("lobby").replaceChildren(card);
}

// ---- Back (top left) and the menu drawer (top right) --------------------------------------------------------
const nav = GameNav.create({
  title: () => "Driftlight",
  onOpen: () => { if (state === "play") setState("pause"); },
  onClose: () => { if (state === "pause") setState("play"); },
  items: () => [
    state === "pause" && { icon: "play", label: _t("resume"), onSelect() {} },
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "info", label: _t("logbook"), html: save.log.length ? '<ul class="logbook">' + save.log.slice().reverse().map((l) => "<li>" + _t(l.k, l.v || undefined) + "</li>").join("") + "</ul>" : "<p>" + _t("logbook.empty") + "</p>" },
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4, 5].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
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

document.addEventListener("visibilitychange", () => {
  if (document.hidden) { writeSave(); stopLoop(); if (state === "play") setState("pause"); }
  else { catchUp(); startLoop(); }
});
addEventListener("pagehide", writeSave);
addEventListener("resize", layout);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { layout(); updateHud(); });

// ---- Start: the menu over your home system, already turning -----------------------------------------------
refreshMenu();
setState("menu");
document.body.classList.toggle("tall", (tab === "research" || tab === "ship") && !world.exp);
layout();
updateHud();
catchUp();
startLoop();
if (save.log.length) { const l = save.log[save.log.length - 1]; $("logline").textContent = _t(l.k, l.v || undefined); $("logline").classList.add("fade"); }

window.Driftlight = {
  get state() { return state; }, get tab() { return tab; }, get world() { return world; },
  set world(w) { world = w; R.sys = CONFIG.home; siteSel = CONFIG.home + "/cinder"; mapSel = null; dirty = true; buildTabs(); updateHud(); },
  get save() { return save; }, get renderer() { return R; }, get site() { return siteSel; },
  play, toMenu, setTab, writeSave, catchUp, drain, buildPanel,
  select(site) { siteSel = site; R.sys = site.split("/")[0]; dirty = true; buildPanel(); },
  selectStar(id) { mapSel = id; dirty = true; buildPanel(); },
  /** Page points for the tests' taps. */
  bodyPoint: (site) => R.bodyPoint(site),
  starPoint: (id) => R.systemPoint(id),
};
