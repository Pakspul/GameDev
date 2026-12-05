// Driftlight: the app shell. The HUD (the stock you've found so far), the tabs (they appear as the game unfolds),
// the panel for each tab (a system's worlds, their buildings, specialisations, relic and crew, and the event
// waiting; the star map, near and far side of the Rift; research; the scout, its modules and finds; projects), an
// expedition's controls (steer by dragging on the space, Brace, the derelict's choice, the fork, the next place
// across the Rift), the cards (something new, an arrival, a find, welcome back, the end of part one), the ship's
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
  exotic: fillSvg(`<path fill="currentColor" d="M12 2l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/><path ${SHADE} d="M12 2v20M2 12h20"/>`),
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
  tap: lineSvg('<circle cx="12" cy="12" r="3" fill="currentColor"/><ellipse cx="12" cy="12" rx="10" ry="4"/><path d="M12 2v5M12 17v5"/>'),
  siphon: lineSvg('<path d="M12 3l3 6 6 3-6 3-3 6-3-6-6-3 6-3z"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/>'),
  unknown: lineSvg('<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01"/>'),
};
const TAB_ICONS = {
  system: lineSvg('<circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="10" ry="4.5"/><circle cx="20.5" cy="10.5" r="1.4" fill="currentColor"/>'),
  map: lineSvg('<circle cx="5" cy="18" r="2"/><circle cx="12" cy="7" r="2"/><circle cx="19" cy="14" r="2"/><path d="M6.2 16.3l4.6-7.6M13.6 8.4l4 4"/>'),
  research: B_ICONS.lab,
  ship: lineSvg('<path d="M21 12l-7-4.5H6L3 12l3 4.5h8z"/><path d="M8 7.5L6 3.5M8 16.5l-2 4"/>'),
  projects: lineSvg('<path d="M4 21V9l8-6 8 6v12"/><path d="M9 21v-6h6v6M4 13h16"/>'),
};
const UI = {
  brace: lineSvg('<path d="M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6z"/>'),
  scan: lineSvg('<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3M11 8v6M8 11h6"/>'),
  retreat: lineSvg('<path d="M10 6l-6 6 6 6M4 12h16"/>'),
  left: lineSvg('<path d="M15 5l-7 7 7 7"/>'),
  right: lineSvg('<path d="M9 5l7 7-7 7"/>'),
  relic: lineSvg('<path d="M12 2l4 6-4 14-4-14z"/><path d="M8 8h8"/>'),
  crew: lineSvg('<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>'),
  module: lineSvg('<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M9 9h6v6H9z"/>'),
};
const pip = (r) => `<i class="pip" style="color:var(--${r})">${RES_ICONS[r]}</i>`;
const rname = (r) => _t("res." + r).toLowerCase();


// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "driftlight.v1";
function loadSave() {
  const fresh = { world: null, t: 0, sound: true, haptics: true, tips: {}, log: [], tab: "system", sys: CONFIG.home, site: CONFIG.home + "/cinder", mapSel: null, mapPage: "near" };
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
  save.tab = tab; save.sys = R.sys; save.site = siteSel; save.mapSel = mapSel; save.mapPage = R.mapPage;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ }
}

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";         // menu | play | pause
let tab = save.tab;         // system | map | research | ship | projects
let siteSel = save.site;    // the world selected in the system view: "sys/body"
let mapSel = save.mapSel;   // the star selected on the map
let socket = null;          // the world's socket whose chooser is open: "relic" | "crew" | null
let dirty = true;           // the panel needs building again
let panelKey = "";          // what the panel showed last (tab, system, selection)
let live = [];              // functions that keep the panel's numbers and buttons up to date
let raf = 0, lastTs = 0, lastHud = 0, lastSave = 0, lastFloat = 0, toastTimer = 0, logTimer = 0;
let shownDone = false;      // the expedition's result card is up
const keys = new Set();     // steering keys held down
const cards = [];
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
R.sys = world.claimed.has(save.sys) ? save.sys : CONFIG.home;
R.mapPage = save.mapPage === "far" && world.done.has("riftdrive") ? "far" : "near";
const now = () => performance.now() / 1000;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
/** Names of systems and bodies: from strings.js, or made with the system beyond the Rift. */
const sysName = (id) => (id === "rift" ? _t("map.rift") : world.gen.systems[id]?.name || _t("sys." + id));
const bodyName = (b) => b.name || _t("body." + b.id);
function names() {
  const n = {};
  for (const s of world.allSystems()) { n[s] = sysName(s); for (const b of world.sysDef(s).bodies) n[b.id] = bodyName(b); }
  return n;
}
R.names = names();
R.nodeMarks = { drift: "·", storm: "✶", hunt: "!", wreck: "◆", haven: "+", shore: "★" };

// ---- Time passing -------------------------------------------------------------------------------------------
function catchUp() {
  if (!save.t) return;
  const away = (Date.now() - save.t) / 1000;
  if (away < CONFIG.away.min) return;
  const { seconds, got } = world.away(away);
  world.events.length = 0;
  if (Object.keys(got).length) {
    cards.push({ eyebrow: _t("away.eyebrow"), title: _t("away.title"), big: amounts(got), text: _t("away.text", { time: _t("away.time", { s: seconds }) }) + (world.event ? " " + _t("away.event") : ""), main: _t("collect") });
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
    if (keys.has("up")) e.steer(e.y - 3);
    else if (keys.has("down")) e.steer(e.y + 3);
    e.tick(dt);
    if (!save.tips.brace && e.rocksNear(e.stats.speed * 2.5) && e.braceReady) { save.tips.brace = 1; toast(_t("tip.brace"), 2600); }
  }
  drain();
  R.view = e ? "exp" : tab === "map" ? "map" : "system";
  if (R.view === "system") R.sel = siteSel; else if (R.view === "map") R.sel = mapSel;
  R.draw(now(), world, e);
  if (ts - lastFloat > 3000 && R.view === "system" && state === "play") { lastFloat = ts; floatOutput(); }
  // A stop on an expedition swaps the buttons at once; everything else refreshes five times a second.
  if (dirty && e && e.phase !== "fly" && e.phase !== "fight") buildPanel();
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
    if (!s.on || CONFIG.buildings[b].use) continue;
    const out = world.output(siteSel, b, s), k = CONFIG.buildings[b].power ? f : 1;
    for (const r in out) if (r !== "power") sum[r] = (sum[r] || 0) + out[r] * k * 3;
  }
  let dy = 0;
  for (const r in sum) if (sum[r] >= (r === "exotic" ? 0.01 : 1)) { R.float(p[0], p[1] - 14 - dy, "+" + (r === "exotic" ? sum[r].toFixed(2) : short(sum[r])), COLORS[r], now()); dy += 16; }
}

// ---- Events from the rules ----------------------------------------------------------------------------------
function drain() {
  const ev = world.events.splice(0);
  const xev = world.exp ? world.exp.events.splice(0) : [];
  const t = now();
  for (const e of ev) {
    if (e.type === "return") sound.play({ type: e.result === "wrecked" ? "wreck" : "arrive" });
    else if (e.type !== "auto") sound.play(e);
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
        if (e.id === "tab:projects") cards.push({ eyebrow: _t("first.title"), title: _t("tab.projects"), text: _t("card.projects"), main: _t("ok") });
        if (e.id === "riftopen") cards.push({ eyebrow: _t("first.title"), title: _t("map.rift"), text: _t("card.rift"), main: _t("map.go"), onMain: () => { R.mapPage = "near"; mapSel = "rift"; setTab("map"); } });
        if (e.id.startsWith("tab:")) { newTabs.add(e.id.slice(4)); buildTabs(); }
        if (e.id.startsWith("body:")) siteSel = CONFIG.home + "/" + e.id.slice(5);
        dirty = true;
        break;
      }
      case "build": case "upgrade": case "auto": {
        const p = R.view === "system" && e.site.startsWith(R.sys + "/") ? R.bodyPoint(e.site) : null;
        if (p) R.burst(p[0], p[1], e.type === "auto" ? "#9fe3ff" : "#ffe7b0", t);
        if (e.type !== "auto") haptic(10);
        if (e.site === siteSel) dirty = true;
        break;
      }
      case "milestone": toast(_t("b." + e.b) + " · " + _t("lvl", { n: e.lvl }) + " · ×2", 2200); break;
      case "specOpen": toast(_t("spec.open", { b: _t("b." + e.b), n: e.lvl }), 2600); dirty = true; break;
      case "toggle": case "repair": case "shipup": case "research": case "spec": case "fit": case "place": dirty = true; break;
      case "project": {
        dirty = true;
        toast(_t("proj." + e.id) + " · " + _t("proj.stage", { n: e.stage, of: CONFIG.projects[e.id].stages.length }), 2400);
        if (e.last) cards.push({ eyebrow: _t("proj.done.eyebrow"), title: _t("proj." + e.id), text: _t("proj.done." + e.id), main: _t("ok") });
        break;
      }
      case "event": say("ev." + e.ev.kind, evVars(e.ev)); dirty = true; break;
      case "answer": {
        dirty = true;
        if (e.ev.got?.crew) cards.push({ eyebrow: _t("find.crew"), title: e.ev.got.crew.name, text: _t("crew.found", { kind: _t("crew." + e.ev.got.crew.kind), d: crewText(e.ev.got.crew) }), main: _t("ok") });
        break;
      }
      case "launch": dirty = true; shownDone = false; R.trail = []; break;
      case "return": dirty = true; R.names = names(); break;
      case "claim": {
        const S = sysName(e.sys);
        cards.push({ eyebrow: _t("claim.eyebrow"), title: S, text: _t("claim.text", { name: S }), main: _t("map.view"), onMain: () => { R.sys = e.sys; siteSel = e.sys + "/" + world.sysDef(e.sys).bodies[0].id; setTab("system"); } });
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
      case "crash": R.shake = t; haptic(35); break;
      case "pass": if (g) R.float(g.sx + 30, g.ly + 26, _t("exp.missed"), "#9aa5cf", t); break;
      case "near": if (!save.tips.scan) { save.tips.scan = 1; toast(_t("tip.scan"), 2600); } break;
      case "scan": if (g) R.burst(g.sx, g.ly, "#bb94ff", t); haptic(15); break;
      case "fight": if (!save.tips.fight) { save.tips.fight = 1; toast(_t("tip.fight"), 3000); } dirty = true; break;
      case "kill": if (g) R.burst(g.sx + CONFIG.exp.standoff * g.u, g.ly, "#ff8a9a", t); haptic(30); dirty = true; break;
      case "find": toast(_t("find." + e.kind), 2200); if (g) R.burst(g.sx, g.ly, "#5ff2d0", t); haptic(20); break;
      case "stop": case "choose": case "fork": case "route": case "leg": dirty = true; break;
      case "mend": toast(_t("exp.mend", { n: e.n }), 2000); break;
      case "log": say(e.id === "rift" ? "log.rift" + Math.min(4, ex.rift.sector) : "log." + e.id); break;
      case "done": dirty = true; break;
    }
  }
  if (ex && ex.phase === "done" && !shownDone) { shownDone = true; resultCard(ex); }
  if (cards.length) showCard();
}

function resultCard(e) {
  const rift = e.route === "rift", name = rift ? _t("map.rift") : sysName(e.route), first = !rift && !world.charted.has(e.route);
  let title, text;
  if (e.result === "wrecked") { title = _t("ret.wrecked"); text = _t("ret.wrecked.text"); }
  else if (e.result === "retreat") { title = _t("ret.retreat"); text = _t("ret.retreat.text"); }
  else if (rift) { title = _t("ret.shore"); text = _t("ret.shore.text"); }
  else if (first) { title = _t("ret.arrived", { name }); text = _t("ret.arrived.text"); }
  else { title = _t("ret.again", { name }); text = e.depth ? _t("ret.deep.text", { n: e.depth }) : _t("ret.again.text"); }
  let big = Object.keys(e.cargo).length ? `<span class="label">${_t("ret.cargo")}</span>` + amounts(e.cargo) : "";
  if (e.result === "arrived" && first) big += `<span class="label">${_t("ret.chart")}</span>` + amounts(world.routeDef(e.route).chart || {});
  if (e.finds.length) big += `<span class="label">${_t("ret.finds")}</span><span class="finds">${e.finds.map((k) => _t("find.short." + k)).join(" · ")}</span>`;
  cards.push({
    eyebrow: rift ? _t("rift.sector", { n: e.rift.sector }) : _t("exp.to", { name }), title, big, text, main: _t("ret.unload"),
    onMain: () => {
      const r = world.endExpedition();
      if (r?.shore) { R.names = names(); R.mapPage = "far"; mapSel = r.shore; cards.unshift({ eyebrow: _t("rift.sector", { n: e.rift.sector }), title: sysName(r.shore), text: _t("shore.text", { name: sysName(r.shore), star: _t("star.kind." + world.sysDef(r.shore).star.kind) }), main: _t("ok") }); }
      for (const f of r?.finds || []) cards.push(findCard(f));
      if (e.result === "arrived" && !rift) mapSel = e.route;
      setTab(e.result === "wrecked" ? "ship" : "map");
      drain();
    },
  });
}
function findCard(f) {
  if (f.kind === "relic") return { eyebrow: _t("find.relic"), title: _t("relic." + f.id), text: _t("relicd." + f.id) + " " + _t("relic.how"), main: _t("ok") };
  if (f.kind === "blueprint") return { eyebrow: _t("find.blueprint"), title: _t("mod." + f.id), text: _t("modd." + f.id) + " " + _t("mod.how"), main: _t("ok"), onMain: () => setTab("ship") };
  if (f.kind === "crew") return { eyebrow: _t("find.crew"), title: f.crew.name, text: _t("crew.found", { kind: _t("crew." + f.crew.kind), d: crewText(f.crew) }), main: _t("ok") };
  return { eyebrow: _t("find.exotic"), title: _t("res.exotic"), big: amounts({ exotic: f.n }), text: _t("find.exotic.text"), main: _t("ok") };
}
function crewText(c) {
  return c.kind === "engineer" ? _t("crewd.engineer") : _t("crewd.res", { r: rname(CONFIG.crew.res[c.kind]), k: String(CONFIG.crew.k).replace(".", I18n.lang === "nl" ? "," : ".") });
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
    const sm = c.querySelector("small"), min = r === "exotic" ? 0.0005 : 0.05;
    sm.textContent = Math.abs(rate) >= min ? (rate > 0 ? "+" : "") + _t("perSec", { n: perSec(rate) }) : "";
    sm.classList.toggle("neg", rate < -min);
    c.setAttribute("aria-label", `${_t("res." + r)}: ${short(world.res[r])}`);
  }
  // Tab badges: something waiting there.
  for (const b of $("tabs").querySelectorAll("button")) {
    const k = b.dataset.tab;
    let on = false;
    if (k === "research") on = world.researchList().some((x) => x.state === "open" && world.canResearch(x.r.id));
    else if (k === "ship") on = (!world.ship.repaired && world.canPay(CONFIG.ship.repair)) || [...world.blueprints].some((m) => !world.fit.includes(m)) && world.fit.length < world.slots();
    else if (k === "map") on = world.allSystems().some((s) => world.canClaim(s)) || world.allRoutes().some((id) => !world.charted.has(id) && world.canLaunch(id)) || world.canCross();
    else if (k === "projects") on = world.projects().some((id) => world.canBuild(id));
    else if (k === "system") on = !!world.event || hasLoose();
    let badge = b.querySelector(".badge");
    if (on && k !== tab && !badge) b.insertAdjacentHTML("beforeend", '<i class="badge"></i>');
    else if ((!on || k === tab) && badge) badge.remove();
    b.disabled = !!world.exp;
  }
}
/** A relic or a crew member waiting in the hold for a world. */
function hasLoose() { return Object.values(world.relics).some((s) => !s) || world.crew.some((c) => !c.at); }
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
  if (world.has("tab:projects")) out.push("projects");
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
const TALL = ["research", "ship", "projects"];
function setTab(k) {
  if (!tabsOpen().includes(k)) k = "system";
  tab = k;
  document.body.classList.toggle("tall", TALL.includes(k) && !world.exp);
  document.body.classList.toggle("flying", !!world.exp);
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
function btn(cls, html, onclick) {
  const b = el("button", cls, html);
  b.type = "button";
  b.addEventListener("click", () => { sound.unlock(); onclick(); });
  return b;
}
const fmtN = (r, n) => (r === "exotic" && n < 100 ? String(Math.round(n * 10) / 10) : short(n));
function costHtml(cost) {
  return '<span class="cost">' + Object.entries(cost).map(([r, n]) => `<span data-r="${r}" data-n="${n}" style="--c:var(--${r})">${pip(r)}${fmtN(r, n)}</span>`).join("") + "</span>";
}
function amounts(o) {
  return Object.entries(o).filter(([r, n]) => n >= (r === "exotic" ? 0.05 : 1)).map(([r, n]) => `<span style="--c:var(--${r})">${pip(r)}+${fmtN(r, n)}</span>`).join("");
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
function sw(on, label, onclick) {
  const s = el("button", "switch");
  s.type = "button"; s.setAttribute("role", "switch"); s.setAttribute("aria-checked", String(!!on)); s.setAttribute("aria-label", label);
  s.addEventListener("click", () => { sound.unlock(); onclick(); drain(); dirty = true; });
  return s;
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
  else if (tab === "projects") parts.push(...projectsPanel());
  else parts.push(...systemPanel());
  document.body.classList.toggle("flying", !!world.exp);
  // Keep the scroll position while you stay on the same thing; start at the top when the view changes.
  const key = (world.exp ? "exp" : tab) + "|" + R.sys + "|" + (tab === "map" ? mapSel + R.mapPage : siteSel);
  const keep = key === panelKey ? box.scrollTop : 0;
  panelKey = key;
  box.replaceChildren(...parts);
  box.scrollTop = keep;
  refresh();
}

// ---- The system: its worlds, their buildings, relics and crew, the event waiting ---------------------------
function evVars(ev) { return { sys: sysName(ev.sys), route: ev.route ? sysName(ev.route) : "" }; }
function eventBox() {
  const ev = world.event;
  const box = el("div", "event");
  box.append(el("p", "", `<b>${_t("ev." + ev.kind, evVars(ev))}</b><small>${_t("evd." + ev.kind, evVars(ev))}</small>`));
  const row = el("div", "opts");
  ev.opts.forEach((o, i) => {
    const b = el("button", "btn");
    b.type = "button";
    b.innerHTML = `<span>${_t("evo." + o.id)}</span>` + (o.pay ? costHtml(o.pay) : "") + (o.gain ? `<span class="cost gain">${amounts(o.gain)}</span>` : "");
    b.addEventListener("click", () => { sound.unlock(); if (world.answer(i)) { drain(); dirty = true; } });
    live.push(() => { b.disabled = !world.canAnswer(i); });
    row.append(b);
  });
  row.append(btn("btn ghost", `<span>${_t("evo.leave")}</span>`, () => { world.answer(-1); drain(); dirty = true; }));
  box.append(row);
  return box;
}
function systemPanel() {
  const out = [], sys = R.sys;
  if (world.event) out.push(eventBox());
  const held = [...world.claimed];
  const head = el("div", "ph");
  if (held.length > 1) {
    const prev = el("button", "arrow", UI.left); prev.type = "button"; prev.setAttribute("aria-label", _t("prevSystem"));
    const next = el("button", "arrow", UI.right); next.type = "button"; next.setAttribute("aria-label", _t("otherSystem"));
    const go = (d) => { const i = held.indexOf(sys); R.sys = held[(i + d + held.length) % held.length]; siteSel = R.sys + "/" + world.bodies(R.sys)[0].id; socket = null; dirty = true; };
    prev.onclick = () => go(-1); next.onclick = () => go(1);
    head.append(prev, el("h2", "", sysName(sys)), next);
  } else head.append(el("h2", "", sysName(sys)));
  const S = world.sysDef(sys);
  out.push(head, el("p", "note", S.far ? _t("star.kind." + S.star.kind) + traitText(S) : _t("star." + sys)));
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
    const site = sys + "/" + b.id, c = el("button", "", `<i class="dot" style="--c:${b.color || (b.kind === "disk" ? "#ffb070" : "#9c8f80")}"></i>${bodyName(b)}`);
    c.type = "button";
    c.setAttribute("aria-pressed", String(site === siteSel));
    c.onclick = () => { siteSel = site; socket = null; dirty = true; buildPanel(); };
    chips.append(c);
  }
  if (world.hiddenBodies(sys).length) {
    const c = el("button", "q", "?"); c.type = "button"; c.disabled = true; c.title = _t("hiddenBody"); c.setAttribute("aria-label", _t("hiddenBody"));
    chips.append(c);
  }
  out.push(chips);
  const body = world.body(siteSel);
  const mods = Object.entries(body.mod || {}).map(([r, n]) => _t("mod", { r: _t("res." + r), n: String(n).replace(".", I18n.lang === "nl" ? "," : ".") })).join(" · ");
  out.push(el("p", "note", `<b>${bodyName(body)}</b> · ${_t("kind." + body.kind)}${mods ? " · " + mods : ""}`));
  if (siteSel === CONFIG.home + "/cinder") {
    const m = el("button", "mine", `${pip("ore")}<span><b>${_t("mine.btn")}</b><small>${_t("mine.text")} · +${CONFIG.tap.ore}</small></span>`);
    m.type = "button"; m.id = "mineBtn";
    m.addEventListener("click", () => { sound.unlock(); world.tapMine(); drain(); updateHud(); refresh(); });
    out.push(m);
  }
  // Relic and crew: what sits on this world.
  if (world.has("finds")) out.push(...sockets(siteSel));
  // Foremen: this world grows its own buildings.
  if (world.done.has("foremen") && Object.keys(world.at(siteSel)).length) {
    const on = world.auto.has(siteSel);
    const li = el("div", "row slim", `<span class="who"><b>${_t("foremen")}</b><small>${_t(on ? "foremen.on" : "foremen.off")}</small></span>`);
    li.append(sw(on, _t("foremen"), () => world.setAuto(siteSel, !on)));
    out.push(li);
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
function traitText(S) {
  const parts = [];
  if (S.solar !== 1) parts.push(_t("mod", { r: _t("b.solar"), n: String(S.solar).replace(".", I18n.lang === "nl" ? "," : ".") }));
  for (const r in S.trait || {}) parts.push(_t("mod", { r: _t("res." + r), n: String(S.trait[r]).replace(".", I18n.lang === "nl" ? "," : ".") }));
  return parts.length ? " (" + parts.join(" · ") + ")" : "";
}
/** The relic and crew sockets of a world, with a chooser for each. */
function sockets(site) {
  const out = [], relic = world.relicAt(site), crew = world.crewAt(site);
  const rel = el("div", "row slim socket");
  rel.style.setProperty("--c", "var(--exotic)");
  rel.innerHTML = `<span class="ico">${UI.relic}</span><span class="who"><b>${relic ? _t("relic." + relic.id) : _t("socket.relic")}</b><small>${relic ? _t("relicd." + relic.id) : _t("socket.relic.empty")}</small></span>`;
  const relicIds = Object.keys(world.relics);
  if (relicIds.length) rel.append(btn("btn ghost small", _t(socket === "relic" ? "close" : relic ? "socket.change" : "socket.place"), () => { socket = socket === "relic" ? null : "relic"; dirty = true; }));
  out.push(rel);
  if (socket === "relic") {
    const list = el("ul", "rows pick");
    for (const id of relicIds) {
      if (id === relic?.id) continue;
      const where = world.relics[id];
      const li = el("li", "row slim", `<span class="who"><b>${_t("relic." + id)}</b><small>${_t("relicd." + id)}${where ? " · " + _t("socket.on", { name: bodyName(world.body(where)) }) : ""}</small></span>`);
      li.append(btn("btn small", _t("socket.place"), () => { world.placeRelic(id, site); socket = null; drain(); dirty = true; }));
      list.append(li);
    }
    if (relic) list.append(btn("btn ghost wide small", _t("socket.off"), () => { world.placeRelic(relic.id, ""); socket = null; drain(); dirty = true; }));
    out.push(list);
  }
  if (world.crew.length) {
    const cr = el("div", "row slim socket");
    cr.style.setProperty("--c", "var(--go)");
    cr.innerHTML = `<span class="ico">${UI.crew}</span><span class="who"><b>${crew ? crew.name + " · " + _t("crew." + crew.kind) : _t("socket.crew")}</b><small>${crew ? crewText(crew) : _t("socket.crew.empty")}</small></span>`;
    cr.append(btn("btn ghost small", _t(socket === "crew" ? "close" : crew ? "socket.change" : "socket.place"), () => { socket = socket === "crew" ? null : "crew"; dirty = true; }));
    out.push(cr);
    if (socket === "crew") {
      const list = el("ul", "rows pick");
      for (const c of world.crew) {
        if (c === crew) continue;
        const li = el("li", "row slim", `<span class="who"><b>${c.name} · ${_t("crew." + c.kind)}</b><small>${crewText(c)}${c.at ? " · " + _t("socket.on", { name: bodyName(world.body(c.at)) }) : ""}</small></span>`);
        li.append(btn("btn small", _t("socket.place"), () => { world.placeCrew(c.id, site); socket = null; drain(); dirty = true; }));
        list.append(li);
      }
      if (crew) list.append(btn("btn ghost wide small", _t("socket.off"), () => { world.placeCrew(crew.id, ""); socket = null; drain(); dirty = true; }));
      out.push(list);
    }
  }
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
      const out = world.output(site, b, s), inp = world.input(site, b, s), pu = world.powerUse(site, b, s);
      const k = pu > 0 || d.use ? world.power.f : 1;
      const made = { ...out }; if (!d.supply) delete made.power;
      let txt = s.on ? flowText(made, "+", d.supply ? 1 : k) : _t("off");
      if (s.on && d.use) txt = flowText(inp, "−", k) + " → " + txt;
      if (s.on && pu > 0) txt += ` · −${perSec(pu)} ${_t("res.power").toLowerCase()}`;
      flow.textContent = txt;
      if (s.on && d.use) { const sh = Object.keys(inp).find((r) => world.res[r] < 1 && world.rate[r] <= 0.01); if (sh) flow.textContent += " · " + _t("starved", { r: rname(sh) }); }
      const up = world.output(site, b, { ...s, lvl: s.lvl + 1 });
      const diff = {}; for (const r in up) if (r === "power" || !d.supply) diff[r] = up[r] - (out[r] || 0);
      const ms = CONFIG.milestones.find((m) => m > s.lvl), sp = CONFIG.specLevels.find((m) => m > s.lvl && CONFIG.specs[b]?.[m]);
      nx.textContent = _t("next", { txt: flowText(diff) }) + (ms && ms - s.lvl <= 3 ? " · " + _t("milestoneSoon", { n: ms }) : "") + (sp && sp - s.lvl <= 3 ? " · " + _t("specSoon", { n: sp }) : "");
    });
  }
  const side = el("span", "side");
  if (s && !d.supply && (d.power || d.use)) side.append(sw(s.on, _t("toggle"), () => world.toggle(site, b)));
  side.append(payButton(s ? "" : _t("build"), () => world.cost(site, b), () => world.grow(site, b)));
  li.append(side);
  if (!s) return li;
  // Specialisations: a choice at level 10 and at 25, changed any time.
  const choices = world.specChoices(site, b);
  if (!choices.length) return li;
  const wrap = el("li", "rowwrap");
  wrap.append(li);
  for (const c of choices) {
    const seg = el("div", "spec" + (c.chosen ? "" : " open"));
    seg.append(el("span", "lv", _t("lvl", { n: c.lvl })));
    for (const id of c.options) {
      const o = btn("seg", `<b>${_t("spec." + id)}</b><small>${specText(CONFIG.specs[b][c.lvl][id])}</small>`, () => { world.setSpec(site, b, c.lvl, id); drain(); dirty = true; });
      o.setAttribute("aria-pressed", String(c.chosen === id));
      seg.append(o);
    }
    wrap.append(seg);
  }
  return wrap;
}
function specText(o) {
  const parts = [];
  const k = (n) => String(n).replace(".", I18n.lang === "nl" ? "," : ".");
  if (o.out) parts.push(_t("sx.out", { k: k(o.out) }));
  if (o.use) parts.push(_t("sx.use", { k: k(o.use) }));
  if (o.power) parts.push(_t("sx.power", { k: k(o.power) }));
  for (const r in o.add || {}) parts.push(_t("sx.add", { r: rname(r) }));
  return parts.join(", ");
}

// ---- The star map ------------------------------------------------------------------------------------------
function mapPanel() {
  const out = [];
  const far = R.mapPage === "far" && world.done.has("riftdrive");
  if (world.done.has("riftdrive")) {
    const pages = el("div", "pages");
    for (const pg of ["near", "far"]) {
      const b = btn("", _t("map.page." + pg), () => { R.mapPage = pg; mapSel = pg === "far" ? world.gen.order.at(-1) || "rift" : null; dirty = true; buildPanel(); });
      b.setAttribute("aria-pressed", String((pg === "far") === far));
      pages.append(b);
    }
    out.push(pages);
  }
  if (!mapSel || (far && mapSel !== "rift" && !world.gen.systems[mapSel]) || (!far && world.gen.systems[mapSel])) {
    mapSel = far ? world.gen.order.at(-1) || "rift" : Object.keys(CONFIG.routes).find((id) => world.routeSeen(id) && !world.charted.has(id)) || CONFIG.home;
  }
  const id = mapSel, beyond = CONFIG.beyond.find((b) => b.id === id);
  if (id === "rift") return out.concat(riftPanel());
  if (beyond) {
    out.push(el("div", "ph", `<h2>${_t("map.faint")}</h2>`), el("p", "note", _t("map.far")));
    return out;
  }
  const S = world.sysDef(id), mine = world.claimed.has(id), charted = world.charted.has(id), R0 = world.routeDef(id);
  out.push(el("div", "ph", `<h2>${mine || charted ? sysName(id) : _t("map.unknown")}</h2>`));
  const desc = S.far ? _t("star.kind." + S.star.kind) + traitText(S) : _t("star." + id);
  if (mine) {
    out.push(el("p", "note", `<b>${_t("map.yours")}</b> · ${desc}`));
    out.push(btn("btn wide ghost", _t("map.view"), () => { R.sys = id; siteSel = id + "/" + world.bodies(id)[0].id; setTab("system"); }));
  } else if (charted) {
    out.push(el("p", "note", desc), el("p", "note", _t("map.charted")));
    out.push(payButton(_t("map.outpost"), () => world.outpostCost(id), () => world.claim(id), () => true, "btn wide"));
  } else out.push(el("p", "note", _t("map.unknown.text")));
  if (R0 && world.routeSeen(id)) {
    const dn = Math.min(4, Math.round(R0.danger / (S.far ? 2 : 1)));
    const danger = `<span class="danger" aria-label="${_t("map.danger")} ${dn}/4">` + [1, 2, 3, 4].map((k) => `<i class="${dn >= k ? "on" : ""}"></i>`).join("") + "</span>";
    out.push(el("p", "note", `${_t("map.route", { d: R0.length, f: R0.fuel })} · ${_t("map.danger")} ${danger}` + (world.runs[id] ? " · " + _t("map.runs", { n: world.runs[id] }) : "")));
    if (charted && world.done.has("drones")) out.push(el("p", "note", _t("map.survey", { list: flowText(R0.survey) })));
    if (charted) out.push(el("p", "note", _t("map.again.text")));
    if (world.rumor === id) out.push(el("p", "note rumor", _t("map.rumor")));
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
    if (world.fit.length || world.slots()) out.push(el("p", "note", _t("map.fitted", { list: world.fit.length ? world.fit.map((m) => _t("mod." + m)).join(", ") : _t("map.nothing") })));
  } else if (!mine && !charted) out.push(el("p", "note", _t("map.far")));
  return out;
}
function riftPanel() {
  const out = [el("div", "ph", `<h2>${_t("map.rift")}</h2>`)];
  if (!world.done.has("riftdrive")) { out.push(el("p", "note", _t(world.has("archive") ? "map.rift.awake" : "map.rift.text"))); return out; }
  const n = world.gen.order.length + 1;
  out.push(el("p", "note", _t("map.rift.open")), el("p", "note", _t("rift.next", { n, cols: CONFIG.rift.cols(n) })));
  const why = el("p", "note warn");
  const go = payButton(_t("rift.cross"), () => world.riftCost(), () => { const e = world.cross(); if (e) { haptic(30); drain(); setTab(tab); } return !!e; }, () => world.riftReady() && !world.exp, "btn wide");
  live.push(() => {
    why.hidden = world.riftReady();
    const last = world.gen.order.at(-1);
    why.textContent = last ? _t("rift.wait", { name: sysName(last) }) : "";
  });
  out.push(go, why);
  return out;
}

// ---- Research ------------------------------------------------------------------------------------------------
function researchPanel() {
  const out = [el("div", "ph", `<h2>${_t("tab.research")}</h2>`), el("p", "note", _t("research.note"))];
  const rows = el("ul", "rows");
  for (const { r, state: st } of world.researchList()) {
    const li = el("li", "row" + (st === "open" ? "" : " locked"));
    li.style.setProperty("--c", "var(--data)");
    let sub = _t("rd." + r.id);
    if (st === "locked") sub = _t("research.locked", { list: r.after.filter((a) => !world.has(a)).map((a) => (world.research(a) ? _t("r." + a) : _t("after." + a))).join(", ") });
    li.innerHTML = `<span class="ico">${B_ICONS.lab}</span><span class="who"><b>${_t("r." + r.id)}</b><small>${sub}</small></span>`;
    if (st === "open") { const side = el("span", "side"); side.append(payButton("", () => r.cost, () => world.learn(r.id))); li.append(side); }
    rows.append(li);
  }
  out.push(rows);
  if (world.done.size) out.push(el("p", "note", `<b>${_t("research.done")}:</b> ` + [...world.done].map((id) => _t("r." + id)).join(", ")));
  return out;
}

// ---- The scout: upgrades, modules, finds -------------------------------------------------------------------
function shipPanel() {
  const out = [];
  if (!world.ship.repaired) {
    out.push(el("div", "ph", `<h2>${_t("ship.repair.title")}</h2>`), el("p", "note", _t("ship.repair.text")));
    out.push(payButton(_t("ship.repair.btn"), () => CONFIG.ship.repair, () => world.repair(), () => true, "btn wide"));
    return out;
  }
  out.push(el("div", "ph", `<h2>${_t("tab.ship")}</h2>`), el("p", "note", _t("ship.note")));
  const st = world.stats();
  st.cargo = Math.round(st.cargo * st.mods.cargo);
  out.push(el("div", "stats", ["hull", "shield", "regen", "laser", "cargo", "speed"].map((k) => `<div><small>${_t("s." + k)}</small><b>${k === "speed" ? st[k].toFixed(2) : Math.round(st[k])}</b></div>`).join("")));
  const rows = el("ul", "rows");
  for (const k in CONFIG.ship.upgrades) {
    const u = CONFIG.ship.upgrades[k], lvl = world.shipLevel(k), max = world.shipMax(k);
    const li = el("li", "row");
    li.style.setProperty("--c", "var(--alloy)");
    const adds = Object.entries(u.add).map(([a, n]) => `${n} ${_t("s." + a).toLowerCase()}`).join(", ");
    li.innerHTML = `<span class="ico">${TAB_ICONS.ship}</span><span class="who"><b>${_t("up." + k)}<em>${_t("lvl", { n: lvl })}</em></b><small>${lvl >= max ? _t("up.max") : _t("up.adds", { list: adds })}</small></span>`;
    if (lvl < max) { const side = el("span", "side"); side.append(payButton("", () => world.shipCost(k), () => world.shipUp(k))); li.append(side); }
    rows.append(li);
  }
  out.push(rows);
  // Modules: what the scout carries on the next launch.
  if (world.slots()) {
    out.push(el("div", "ph sub", `<h3>${_t("mods.title")}</h3><span class="count">${world.fit.length}/${world.slots()}</span>`), el("p", "note", _t("mods.note")));
    const ml = el("ul", "rows");
    for (const id in CONFIG.modules) {
      if (!world.blueprints.has(id)) continue;
      const on = world.fit.includes(id);
      const li = el("li", "row" + (on ? " fitted" : ""));
      li.style.setProperty("--c", "var(--ice)");
      li.innerHTML = `<span class="ico">${UI.module}</span><span class="who"><b>${_t("mod." + id)}</b><small>${_t("modd." + id)}</small></span>`;
      const s = sw(on, _t("mod." + id), () => world.fitModule(id, !on));
      live.push(() => { s.disabled = !on && world.fit.length >= world.slots(); });
      li.append(s);
      ml.append(li);
    }
    const unknown = Object.keys(CONFIG.modules).filter((m) => !world.blueprints.has(m)).length;
    if (unknown) ml.append(el("li", "row locked", `<span class="ico">${B_ICONS.unknown}</span><span class="who"><b>${_t("mods.unknown", { n: unknown })}</b><small>${_t("mods.unknown.text")}</small></span>`));
    out.push(ml);
  }
  // Finds: relics and crew, and where they are.
  const relicIds = Object.keys(world.relics);
  if (relicIds.length || world.crew.length) {
    out.push(el("div", "ph sub", `<h3>${_t("finds.title")}</h3><span class="count">${relicIds.length}/${Object.keys(CONFIG.relics).length}</span>`), el("p", "note", _t("finds.note")));
    const fl = el("ul", "rows");
    for (const id of relicIds) {
      const where = world.relics[id];
      fl.append(el("li", "row slim", `<span class="ico" style="--c:var(--exotic)">${UI.relic}</span><span class="who"><b>${_t("relic." + id)}</b><small>${_t("relicd." + id)} · ${where ? _t("socket.on", { name: bodyName(world.body(where)) }) : _t("socket.hold")}</small></span>`));
    }
    for (const c of world.crew) fl.append(el("li", "row slim", `<span class="ico" style="--c:var(--go)">${UI.crew}</span><span class="who"><b>${c.name} · ${_t("crew." + c.kind)}</b><small>${crewText(c)} · ${c.at ? _t("socket.on", { name: bodyName(world.body(c.at)) }) : _t("socket.hold")}</small></span>`));
    out.push(fl);
  }
  return out;
}

// ---- Projects ------------------------------------------------------------------------------------------------
function projectsPanel() {
  const out = [el("div", "ph", `<h2>${_t("tab.projects")}</h2>`), el("p", "note", _t("proj.note"))];
  const rows = el("ul", "rows");
  for (const id in CONFIG.projects) {
    const P = CONFIG.projects[id], open = world.projects().includes(id), n = world.projStage(id), total = P.stages.length;
    const li = el("li", "row proj" + (open ? "" : " locked"));
    li.style.setProperty("--c", "var(--gold)");
    const pips = '<span class="pips">' + P.stages.map((_, i) => `<i class="${i < n ? "on" : ""}"></i>`).join("") + "</span>";
    const sub = !open ? _t("proj.needs", { name: sysName(P.sys) }) : n >= total ? _t("proj.complete") : _t("proj.next", { n: n + 1, txt: _t(`stage.${id}.${n + 1}`) });
    li.innerHTML = `<span class="ico">${TAB_ICONS.projects}</span><span class="who"><b>${_t("proj." + id)} ${pips}</b><small>${_t("projd." + id)}</small><small class="flow">${sub}</small></span>`;
    if (open && n < total) { const side = el("span", "side"); side.append(payButton("", () => world.projCost(id) || {}, () => world.buildStage(id))); li.append(side); }
    rows.append(li);
  }
  out.push(rows);
  return out;
}

// ---- An expedition --------------------------------------------------------------------------------------------
function expPanel(e) {
  const rift = !!e.rift;
  const title = rift ? _t("rift.title", { n: e.rift.sector }) : _t("exp.to", { name: world.charted.has(e.route) ? sysName(e.route) : _t("map.unknown") }) + (e.depth ? ` <em>+${e.depth}</em>` : "");
  const out = [el("div", "ph", `<h2>${title}</h2>`)];
  const bars = el("div", "bars",
    `<span>${_t("exp.hull")}</span><div class="bar hull"><i></i></div><b class="hv"></b>` +
    `<span>${_t("exp.shield")}</span><div class="bar shield"><i></i></div><b class="sv"></b>` +
    `<span>${_t("exp.cargo")}</span><div class="bar cargo"><i></i></div><b class="cv"></b>`);
  out.push(bars);
  const hold = el("p", "note hold");
  out.push(hold);
  live.push(() => {
    const st = e.stats;
    bars.querySelector(".hull i").style.width = (e.hull / st.hull) * 100 + "%";
    bars.querySelector(".hull").classList.toggle("low", e.hull / st.hull < 0.35);
    bars.querySelector(".shield i").style.width = (st.shield ? (e.shield / st.shield) * 100 : 0) + "%";
    bars.querySelector(".cargo i").style.width = Math.min(100, (e.used / e.cargoMax) * 100) + "%";
    bars.querySelector(".hv").textContent = `${Math.ceil(e.hull)}/${st.hull}`;
    bars.querySelector(".sv").textContent = `${Math.floor(e.shield)}/${st.shield}`;
    bars.querySelector(".cv").textContent = `${e.used}/${e.cargoMax}`;
    hold.innerHTML = (e.used ? amounts(e.cargo).replace(/\+/g, "") : _t("exp.cargo") + ": " + _t("exp.empty")) + (e.finds.length ? ` · <b>${e.finds.map((k) => _t("find.short." + k)).join(", ")}</b>` : "");
  });
  if (e.phase === "choice") {
    const n = e.enc[e.cur];
    out.push(el("p", "note", `<b>${_t("exp.derelict")}</b> · ${_t("exp.derelict.text")}`));
    const ch = el("div", "choice three");
    for (const how of ["salvage", "study"]) ch.append(btn("btn", `<span>${_t("exp." + how)}</span><span class="cost">${Object.entries(n[how]).map(([r, v]) => `<span style="--c:var(--${r})">${pip(r)}+${v}</span>`).join("")}</span>`, () => { e.choose(how); drain(); }));
    ch.append(btn("btn explore", `<span>${_t("exp.explore")}</span><small>${_t("exp.explore.text", { p: Math.round(CONFIG.encounters.derelict.guard * 100) })}</small>`, () => { e.choose("explore"); drain(); }));
    out.push(ch);
  } else if (e.phase === "fork") {
    const d = e.deeper();
    out.push(el("p", "note", `<b>${_t("fork.title")}</b> · ${_t("fork.text")}`));
    const ch = el("div", "choice");
    ch.append(btn("btn ghost", `<span>${_t("fork.home")}</span>`, () => { e.fork("home"); drain(); }));
    const deeper = btn("btn", `<span>${_t("fork.deeper")}</span><small>${_t("fork.deeper.text", { n: d.depth, d: Math.round(d.danger * 10) / 10, s: Math.round((d.scale / e.def.scale) * 10) / 10 })}</small>`, () => { e.fork("deeper"); drain(); });
    deeper.disabled = !e.canDeeper();
    ch.append(deeper);
    out.push(ch);
  } else if (e.phase === "route") {
    const R0 = e.rift, cols = R0.cols[R0.c + 1], sense = world.done.has("riftsense");
    out.push(el("p", "note", `<b>${_t("route.title", { c: R0.c + 2, n: R0.cols.length })}</b> · ${_t(R0.c < 0 ? "route.start" : "route.text")}`));
    const ch = el("div", "choice nodes");
    for (const i of e.options()) {
      const node = cols[i];
      const b = btn("btn ghost node", `<span><i class="nd" style="--c:${NODE_CSS[node.type]}">${R.nodeMarks[node.type]}</i>${_t("node." + node.type)}</span><small>${_t("noded." + node.type)}</small>`, () => { e.pick(i); drain(); });
      b.dataset.node = i;
      ch.append(b);
    }
    out.push(ch);
    if (!sense) out.push(el("p", "note", _t("route.fog")));
  } else {
    const hint = el("p", "note hint");
    live.push(() => { hint.innerHTML = expHint(e); });
    out.push(hint);
  }
  const acts = el("div", "acts two");
  const brace = el("button", "act", UI.brace + `<span>${_t("exp.brace")}</span><i class="cd"></i>`);
  const back = el("button", "act", UI.retreat + `<span>${_t("exp.retreat")}</span>`);
  for (const b of [brace, back]) b.type = "button";
  brace.id = "braceBtn"; back.id = "retreatBtn";
  brace.onclick = () => { sound.unlock(); if (e.brace()) haptic(15); drain(); };
  back.onclick = () => { sound.unlock(); e.retreat(); drain(); };
  live.push(() => {
    const ready = e.braceReady && (e.phase === "fly" || e.phase === "fight");
    brace.disabled = !ready && e.braceLeft <= 0;
    brace.classList.toggle("ready", ready);
    brace.querySelector(".cd").style.width = e.braceCd > 0 ? (1 - e.braceCd / CONFIG.ship.brace.cooldown) * 100 + "%" : "0";
    back.disabled = e.phase === "done";
  });
  acts.append(brace, back);
  out.push(acts);
  return out;
}
const NODE_CSS = { drift: "#9fd0ff", storm: "#c9a27a", hunt: "#ff6b7d", wreck: "#7fe0c0", haven: "#7fe0a8", shore: "#ffd27a" };
/** What to do right now, in a few words. */
function expHint(e) {
  if (e.phase === "fight") return _t("hint.fight");
  const a = e.scanTarget();
  if (a) return e.inBeam(a) ? _t("hint.scanning", { p: Math.round((a.prog || 0) * 100) }) : _t("hint.beam");
  if (e.rocksNear(e.stats.speed * 2)) return _t("hint.rocks");
  const n = e.next();
  if (n && (n.type === "debris" || n.type === "cache") && n.x - e.x < e.stats.speed * 3) return _t(n.type === "cache" ? "hint.cache" : "hint.debris");
  return _t("hint.steer");
}

// ---- Input on the canvas: pick a world, pick a star, steer the scout, choose a place ------------------------
let steering = false;
function steerTo(ev) {
  const e = world.exp;
  if (!e || (e.phase !== "fly" && e.phase !== "fight")) return false;
  e.steer(R.expY(ev.clientY));
  return true;
}
$("cv").addEventListener("pointerdown", (ev) => {
  sound.unlock();
  if (state !== "play" || !$("card").hidden) return;
  const e = world.exp;
  if (e) {
    if (e.phase === "route") {
      const id = R.hit(ev.clientX, ev.clientY);
      if (id?.startsWith("node:")) { e.pick(Number(id.slice(5))); drain(); }
      return;
    }
    if (steerTo(ev)) { steering = true; $("cv").setPointerCapture?.(ev.pointerId); if (!save.tips.steer) save.tips.steer = 1; }
    return;
  }
  const id = R.hit(ev.clientX, ev.clientY);
  if (!id) return;
  if (R.view === "system" && id !== siteSel) { siteSel = id; socket = null; dirty = true; buildPanel(); sound.play({ type: "near" }); }
  else if (R.view === "map" && id !== mapSel) { mapSel = id; dirty = true; buildPanel(); sound.play({ type: "near" }); }
});
$("cv").addEventListener("pointermove", (ev) => { if (steering) steerTo(ev); });
for (const t of ["pointerup", "pointercancel"]) $("cv").addEventListener(t, () => { steering = false; });
const KEY_STEER = { ArrowUp: "up", w: "up", W: "up", ArrowDown: "down", s: "down", S: "down" };
addEventListener("keydown", (e) => {
  if (state === "menu" && e.key === "Enter" && document.activeElement?.tagName !== "BUTTON") { play(); return; }
  if (state !== "play" || !$("card").hidden) return;
  const x = world.exp;
  if (x) {
    if (KEY_STEER[e.key]) { e.preventDefault(); keys.add(KEY_STEER[e.key]); }
    else if (e.key === "b" || e.key === "B" || e.key === " ") { e.preventDefault(); x.brace(); drain(); }
  } else if ((e.key === " " || e.key === "m" || e.key === "M") && tab === "system" && siteSel === CONFIG.home + "/cinder") { e.preventDefault(); world.tapMine(); drain(); }
});
addEventListener("keyup", (e) => {
  if (!KEY_STEER[e.key]) return;
  keys.delete(KEY_STEER[e.key]);
  if (world.exp && !keys.size) world.exp.steer(world.exp.y);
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
      R.sys = CONFIG.home; siteSel = CONFIG.home + "/cinder"; mapSel = null; tab = "system"; R.mapPage = "near";
      for (const r in chipEls) { chipEls[r].remove(); delete chipEls[r]; }
      $("logline").textContent = "";
      R.names = names();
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
  setTab(tab);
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
    eyebrow: sysName(CONFIG.home), title: started ? "Driftlight" : _t("play.title"),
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
    { icon: "help", label: _t("how"), html: '<ul class="how">' + [1, 2, 3, 4, 5, 6, 7, 8].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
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
document.body.classList.toggle("tall", TALL.includes(tab) && !world.exp);
layout();
updateHud();
catchUp();
startLoop();
if (save.log.length) { const l = save.log[save.log.length - 1]; $("logline").textContent = _t(l.k, l.v || undefined); $("logline").classList.add("fade"); }

window.Driftlight = {
  get state() { return state; }, get tab() { return tab; }, get world() { return world; },
  set world(w) { world = w; R.sys = CONFIG.home; siteSel = CONFIG.home + "/cinder"; mapSel = null; R.names = names(); dirty = true; buildTabs(); updateHud(); },
  get save() { return save; }, get renderer() { return R; }, get site() { return siteSel; },
  play, toMenu, setTab, writeSave, catchUp, drain, buildPanel,
  select(site) { siteSel = site; R.sys = site.split("/")[0]; dirty = true; buildPanel(); },
  selectStar(id, page) { if (page) R.mapPage = page; mapSel = id; dirty = true; buildPanel(); },
  /** Page points for the tests' taps. */
  bodyPoint: (site) => R.bodyPoint(site),
  starPoint: (id) => R.systemPoint(id),
  nodePoint: (i) => R.nodePoint(i),
  /** The page y for a height in the expedition's space (tests steer with it). */
  expPageY: (y) => { const g = R.expLayout(); return g.ly + y * g.uy; },
};
