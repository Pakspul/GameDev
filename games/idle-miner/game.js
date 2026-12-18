// Idle Miner: the app shell. The frame loop, the touches (drag to look around, pinch or the button to zoom, tap
// to pick), the panel for what's picked (a dig site and its crew, a wash plant, open ground), the HUD (cash, the
// deepest site, and the three steps: dig, haul, wash), the shop, hints, time away and saving. The rules live in
// src/sim.js (every number in src/config.js, the site's shape in src/site.js); src/render.js draws them.
//
// Saves under "idle-miner.v3" in localStorage: the whole site (src/sim.js state), when it was saved (for time
// away), and the switches. (v1 and v2 were earlier concepts, with a miner you walked: they aren't carried over.)
import { CONFIG } from "./src/config.js";
import { Sim, layerAt, nextLayer } from "./src/sim.js";
import { room } from "./src/site.js";
import { View, fmt } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const S = CONFIG.site;
const DEV = /[?&]dev(?!=0)/.test(location.search);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "idle-miner.v3";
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
view.zoom = view.zoomK = save.zoom ? 1 : 0;
if (sim.s.sites.length) { const k = sim.deepest(), h = sim.shapes[k]; view.camTarget.set(h.x, 0, h.z); }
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

// ---- Touches: drag to look around, pinch to zoom, tap to pick ----------------------------------------------
const touches = new Map();
let drag = null, pinch = null;
$("touch").addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (state !== "play") return;
  touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (touches.size === 1) drag = { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, t0: performance.now(), moved: false };
  else if (touches.size === 2) {
    const [a, b] = [...touches.values()];
    pinch = { d0: Math.hypot(a.x - b.x, a.y - b.y), z0: view.zoom };
    if (drag) drag.moved = true;
  }
  e.preventDefault();
});
addEventListener("pointermove", (e) => {
  const p = touches.get(e.pointerId);
  if (!p) return;
  p.x = e.clientX; p.y = e.clientY;
  if (pinch && touches.size >= 2) {
    const [a, b] = [...touches.values()];
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    view.zoom = view.zoomK = Math.min(1, Math.max(0, pinch.z0 - (d - pinch.d0) / 260));
    return;
  }
  if (!drag || drag.id !== e.pointerId) return;
  if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > 9) drag.moved = true;
  if (drag.moved) { view.goTo = null; view.pan(e.clientX - drag.x, e.clientY - drag.y); }
  drag.x = e.clientX; drag.y = e.clientY;
}, { passive: true });
function release(e) {
  if (!touches.has(e.pointerId)) return;
  touches.delete(e.pointerId);
  if (drag && drag.id === e.pointerId) {
    if (!drag.moved && performance.now() - drag.t0 < 600) tap(e.clientX, e.clientY);
    drag = null;
  }
  if (touches.size < 2) { if (pinch) { save.zoom = view.zoom > 0.5 ? 1 : 0; } pinch = null; }
}
addEventListener("pointerup", release);
addEventListener("pointercancel", (e) => { if (drag && drag.id === e.pointerId) drag.moved = true; release(e); });
addEventListener("wheel", (e) => { if (state === "play") view.zoom = Math.min(1, Math.max(0, view.zoom + e.deltaY * 0.0015)); }, { passive: true });
const keys = new Set();
addEventListener("keydown", (e) => {
  keys.add(e.code);
  if (e.code.startsWith("Arrow")) e.preventDefault();
  if (e.code === "KeyZ" && state === "play") toggleZoom();
  if (e.code === "Escape") { if (mover) cancelMove(); else choose(null); }
});
addEventListener("keyup", (e) => keys.delete(e.code));
addEventListener("blur", () => keys.clear());
function readKeys(dt) {
  const kx = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
  const ky = (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0) - (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0);
  if (kx || ky) { view.goTo = null; view.pan(-kx * dt * 700, -ky * dt * 700); }
}

// ---- Zoom: close, or the whole site -------------------------------------------------------------------------
function toggleZoom() {
  view.zoom = view.zoom > 0.5 ? 0 : 1;
  save.zoom = view.zoom;
  $("zoomBtn").classList.toggle("far", !!view.zoom);
  $("zoomBtn").setAttribute("aria-label", _t(view.zoom ? "zoom.in" : "zoom.out"));
  writeSave();
}
$("zoomBtn").addEventListener("click", () => { sound.unlock(); toggleZoom(); });
$("zoomBtn").classList.toggle("far", !!view.zoom);

// ---- Picking: a site, a plant, or open ground; moving a plant ------------------------------------------------
let sel = null;              // { kind: "site" | "washer", i } or { kind: "ground", x, z }
let mover = null;            // { i, x, z }: moving plant i, to (x, z) once picked
const snap = (v) => Math.round(v * 2) / 2;
function tap(px, py) {
  const p = view.groundAt(px, py);
  if (!p) return;
  const x = snap(p[0]), z = snap(p[1]);
  if (mover) { mover.x = x; mover.z = z; renderPanel(true); return; }
  const hit = sim.pick(p[0], p[1]);
  choose(hit.kind === "ground" ? { kind: "ground", x, z } : hit);
}
function choose(s) {
  sel = s;
  sim.focus = s && s.kind === "site" ? s.i : -1;
  if (s) closeShop();
  renderPanel(true);
}
function startMove(i) {
  mover = { i, x: null, z: null };
  closeShop();
  renderPanel(true);
}
function cancelMove() { mover = null; renderPanel(true); }

const siteName = (i) => _t("site", { n: i + 1 });
let panelKey = "";
function renderPanel(force) {
  const box = $("panel");
  document.body.classList.toggle("picking", !!sel || !!mover);
  if (!sel && !mover) { box.hidden = true; panelKey = ""; view.preview(sim, null); return; }
  box.hidden = false;
  let html = "", key = "";
  if (mover) {
    const ok = mover.x !== null && !sim.washerProblem(mover.i, mover.x, mover.z);
    const why = mover.x === null ? "" : sim.washerProblem(mover.i, mover.x, mover.z);
    key = ["m", mover.i, mover.x, mover.z, why].join();
    view.preview(sim, mover.x === null ? null : { kind: "washer", x: mover.x, z: mover.z, ok });
    html = `<div class="ph"><b>${_t("move.title")}</b></div>
      <p class="pst${why ? " warn" : ""}">${mover.x === null ? _t("move.tap") : why ? _t("where." + why) : _t("move.ok")}</p>
      <div class="pbtns"><button type="button" class="pb" data-a="cancel">${_t("cancel")}</button><button type="button" class="pb go" data-a="place" ${ok ? "" : "disabled"}>${_t("move.place")}</button></div>`;
  } else if (sel.kind === "ground") {
    const why = sim.siteProblem(sel.x, sel.z);
    key = ["g", sel.x, sel.z, why, sim.free("worker")].join();
    view.preview(sim, { kind: "site", x: sel.x, z: sel.z, ok: !why });
    html = `<div class="ph"><b>${_t("ground")}</b>${close()}</div>
      <p class="pst${why ? " warn" : ""}">${why ? _t("where." + why) : _t("ground.text")}</p>
      ${why ? "" : `<div class="pbtns"><button type="button" class="pb go" data-a="dig">${_t("ground.dig")}</button></div>`}`;
  } else if (sel.kind === "site") {
    view.preview(sim, null);
    const i = sel.i, sh = sim.shapes[i], st = sim.status(i), c = sim.crew(i), r = room(sh), b = sim.blocker(i);
    const offers = Object.fromEntries(sim.offers().map((o) => [o.id, o]));
    const ow = offers.worker, oe = offers.excavator, fw = sim.free("worker"), fe = sim.free("exc");
    const dig = sim.digRate(i) * 3600, heap = sim.s.sites[i].heap.t / sim.heapCap();
    const layer = layerAt(sh.d);
    let status = "";
    if (st === "blocked") status = `<p class="pst warn">${_t("block." + b.by)}</p>`;
    else if (st === "new") status = `<p class="pst">${_t("site.new")}</p>`;
    else if (st === "full") status = `<p class="pst warn">${_t("site.full")}</p>`;
    else status = `<p class="pst">${_t("site.dig", { t: perHour(dig), v: fmt(sim.tonneValue(i)) })}</p>`;
    const plus = (kind, n, max, free, offer) => {
      if (n >= max) return `<button type="button" class="pm" disabled>+</button>`;
      if (free > 0) return `<button type="button" class="pm" data-a="${kind}+">+</button>`;
      if (!offer || offer.price === null) return `<button type="button" class="pm" disabled>+</button>`;
      if (offer.locked) return `<button type="button" class="pm" disabled>+</button>`;
      return `<button type="button" class="pm buyp" data-a="${kind}$" ${offer.can ? "" : "disabled"}>+ $${fmt(offer.price)}</button>`;
    };
    const exNote = r.excavators === 0 ? _t("room.exc0", { m: CONFIG.excavator.needsDepth[0] }) : oe && oe.locked && !fe && !c.excavators ? _t("lock." + oe.locked, { m: oe.depth }) : fe ? _t("free", { n: fe }) : "";
    key = ["s", i, st, b && b.by, c.workers, c.excavators, r.workers, r.excavators, fw, fe, ow && ow.price, ow && ow.can, oe && oe.price, oe && oe.can, oe && oe.locked, Math.round(dig), Math.floor(sh.d), Math.round(heap * 10)].join();
    html = `<div class="ph"><b>${siteName(i)}</b><span><i class="dot" style="background:${layer.color}"></i>${_t("depthM", { m: sh.d < 10 ? sh.d.toFixed(1) : Math.floor(sh.d) })} · ${_t("layer." + layer.id)}</span>${close()}</div>
      ${status}
      ${st === "blocked" && b.by === "washer" ? `<div class="pbtns"><button type="button" class="pb go" data-a="movefor">${_t("block.move")}</button></div>` : ""}
      <div class="crew"><span>${_t("crew.workers")}</span><button type="button" class="pm" data-a="worker-" ${c.workers ? "" : "disabled"}>−</button><b>${c.workers}/${r.workers}</b>${plus("worker", c.workers, r.workers, fw, ow)}<small>${fw ? _t("free", { n: fw }) : ""}</small></div>
      <div class="crew"><span>${_t("crew.exc")}</span><button type="button" class="pm" data-a="exc-" ${c.excavators ? "" : "disabled"}>−</button><b>${c.excavators}/${r.excavators}</b>${plus("exc", c.excavators, r.excavators, fe, oe)}<small>${exNote}</small></div>`;
  } else if (sel.kind === "washer") {
    view.preview(sim, null);
    const w = sim.s.washers[sel.i];
    if (!w) { choose(null); return; }
    const feed = w.feed.t;
    key = ["w", sel.i, w.move > 0, Math.round(feed * 10), sim.s.plant.rate, sim.s.plant.rec].join();
    html = `<div class="ph"><b>${_t("plant.title", { n: sim.s.washers.length > 1 ? " " + (sel.i + 1) : "" })}</b><span>${_t("plant.sub", { t: fmt(CONFIG.plant.rate[sim.s.plant.rate]), p: Math.round(sim.recovery() * 100) })}</span>${close()}</div>
      <p class="pst">${w.move > 0 ? _t("plant.moving") : _t("plant.stock", { t: feed < 10 ? feed.toFixed(1) : fmt(feed) })}</p>
      <div class="pbtns"><button type="button" class="pb" data-a="upgrade">${_t("plant.upgrade")}</button><button type="button" class="pb go" data-a="move">${_t("plant.move")}</button></div>`;
  }
  if (key === panelKey && !force) return;
  panelKey = key;
  box.innerHTML = html;
}
const close = () => `<button type="button" class="px" data-a="close" aria-label="${_t("close")}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/></svg></button>`;
$("panel").addEventListener("click", (e) => {
  const b = e.target.closest("[data-a]");
  if (!b || b.disabled) return;
  sound.unlock();
  const a = b.dataset.a;
  if (a === "close") return choose(null);
  if (a === "cancel") return cancelMove();
  if (a === "place" && mover) {
    if (sim.moveWasher(mover.i, mover.x, mover.z)) { sound.play("dump"); haptic(20); const i = mover.i; mover = null; choose({ kind: "washer", i }); writeSave(); }
    return;
  }
  if (a === "dig" && sel && sel.kind === "ground") {
    const i = sim.newSite(sel.x, sel.z);
    if (i >= 0) {
      sound.play("dig"); haptic(15);
      // Free workers go there; if there are none, it waits for a crew.
      for (let n = 0; n < room(sim.shapes[i]).workers && sim.free("worker") > 0; n++) sim.assign("worker", i);
      choose({ kind: "site", i });
      writeSave();
    }
    return;
  }
  if (a === "move" && sel && sel.kind === "washer") return startMove(sel.i);
  if (a === "upgrade") { choose(null); return openShop("wash"); }
  if (!sel || sel.kind !== "site") return;
  const i = sel.i;
  if (a === "movefor") { const bl = sim.blocker(i); if (bl && bl.by === "washer") { view.lookAt(sim.s.washers[bl.i].x, sim.s.washers[bl.i].z); startMove(bl.i); } return; }
  const kind = a.startsWith("worker") ? "worker" : "exc", op = a.slice(-1);
  if (op === "+") { if (sim.assign(kind, i)) sound.play("dig"); }
  else if (op === "-") sim.unassign(kind, i);
  else if (op === "$") { sim.focus = i; if (sim.buy(kind === "worker" ? "worker" : "excavator")) { sound.play("buy"); haptic(15); } }
  writeSave();
  renderPanel(true);
});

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
    const r = sim.rates(), started = sim.s.sites.length > 0;
    $("steps").hidden = !started;
    for (const k of ["dig", "haul", "wash"]) {
      $("st-" + k).querySelector("b").textContent = perHour(r[k]);
      $("st-" + k).classList.toggle("slow", started && r.slow === k);
    }
  }
  $("shopBtn").classList.toggle("ready", sim.offers().some((o) => o.can));
}

// Labels over the 3D scene: each site's depth and state, "+$" texts, the hint's arrow.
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
  sim.shapes.forEach((sh, i) => {
    const st = sim.status(i), b = st === "blocked" ? sim.blocker(i) : null;
    const m = sh.d < 10 ? sh.d.toFixed(1) : Math.floor(sh.d);
    const text = st === "blocked" ? (b.by === "washer" ? _t("lbl.move") : _t("lbl.stuck")) : st === "new" ? _t("lbl.new") : st === "full" ? _t("lbl.full") : "";
    put(new THREE.Vector3(sh.x, 1.4, sh.z), `<b>${_t("depthM", { m })}</b>${text ? `<small>${text}</small>` : ""}`, "site " + st);
  });
  for (const f of view.floating) {
    const pos = f.at.clone().add(new THREE.Vector3(0, f.t * 1.3, 0));
    put(pos, f.text, "pop" + (f.big ? " big" : "") + (f.t > 1.0 ? " fade" : ""));
  }
  if (hint.target) put(hint.target, "", "arrow");
  for (let i = n; i < labelPool.length; i++) labelPool[i].style.display = "none";
}

// ---- Hints: what to do next, with an arrow over the spot ----------------------------------------------------
const hint = { key: "", target: null, vars: {} };
function hints() {
  const s = sim.s, tips = save.tips;
  const W = (x, z, y = 2.4) => new THREE.Vector3(x, y, z);
  let key = "", target = null, vars = {};
  // A plant in a site's way comes first, always: it stops the digging there.
  const blocked = s.sites.findIndex((_, i) => { const b = sim.blocker(i); const c = sim.crew(i); return b && b.by === "washer" && (c.workers || c.excavators); });
  const up = sim.offers().find((o) => o.id === "plantRate");
  if (mover) key = "";
  else if (blocked >= 0) {
    const w = s.washers[sim.blocker(blocked).i];
    key = "tip.blocked"; vars = { n: blocked + 1 }; target = W(w.x, w.z, 3.6);
  } else if (!s.sites.length) {
    key = "tip.start"; target = W(S.start[0], S.start[1], 1.2);
  } else if (!tips.cash) key = s.earned > 0 ? "" : "tip.wait";
  else if (!tips.hire && s.workers.length <= CONFIG.worker.start) key = s.cash >= CONFIG.worker.price ? "tip.hire" : "tip.more";
  else if (up && up.locked === "noRoom" && s.cash >= up.price * 0.5) { key = "tip.noRoom"; target = W(s.washers[0].x, s.washers[0].z, 3.6); }
  else if (sim.free("worker") > 0 && sim.bestSite("worker") < 0 && s.sites.length < S.maxSites) key = "tip.newSite";
  else if (!tips.slow && s.haulers.length >= 2) key = "tip.slow";
  if (s.earned > 0) tips.cash = true;
  if (s.workers.length > CONFIG.worker.start) tips.hire = true;
  if (s.haulers.length >= 3) tips.slow = true;
  hint.target = target;
  const k = key + JSON.stringify(vars);
  if (k !== hint.key) {
    hint.key = k;
    $("hint").textContent = key ? _t(key, vars) : "";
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
  hauler: P("M2 16V8h10v8M12 11h5l4 3v2M2 16h19") + '<circle cx="6" cy="18" r="2" fill="currentColor"/><circle cx="17" cy="18" r="2" fill="currentColor"/>',
  fleet: P("M2 15V6h12l2 9M14 9h4l4 4v2M2 15h20") + '<circle cx="5.5" cy="18" r="2.2" fill="currentColor"/><circle cx="11" cy="18" r="2.2" fill="currentColor"/><circle cx="18.5" cy="18" r="2.2" fill="currentColor"/>',
  road: P("M8 3L4 21M16 3l4 18M12 4v3M12 10v3M12 16v4"),
  plantRate: P("M3 20h18M5 20v-6h4v6M9 14l3-4h4l3 4v6M14 10V5h3v5"),
  recovery: P("M4 7h16l-2 6H6zM6 13l2 7h8l2-7M12 3v4") + '<circle cx="12" cy="16.5" r="1.4" fill="currentColor"/>',
  washer: P("M3 20h18M5 20v-6h4v6M9 14l3-4h4l3 4v6M19 4v6M16 7h6"),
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
  if (!shopOpen) return;
  shopOpen = false;
  $("shop").classList.remove("open");
  setTimeout(() => { if (!shopOpen) $("shop").hidden = true; }, 220);
}
$("shopBtn").addEventListener("click", () => { sound.unlock(); if (shopOpen) closeShop(); else { choose(null); mover = null; openShop(); } });
$("shopClose").addEventListener("click", closeShop);
for (const k of ["dig", "haul", "wash"]) $("st-" + k).addEventListener("click", () => { sound.unlock(); choose(null); openShop(k); });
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
  const r = sim.rates(), started = sim.s.sites.length > 0;
  const section = (g) => {
    const list = offers.filter((o) => o.group === g);
    if (!list.length) return "";
    const rate = `<small>${perHour(r[g])} t/h${r.slow === g && started ? " · " + _t("slowest") : ""}</small>`;
    return `<h3 id="sec-${g}" class="${r.slow === g && started ? "slow" : ""}">${_t("shop." + g)} ${rate}</h3>` + list.map(card).join("");
  };
  $("shopList").innerHTML = ["dig", "haul", "wash"].map(section).join("");
  if (shopFocus) { const h = $("sec-" + shopFocus); if (h) $("shopList").scrollTop = h.offsetTop - 8; shopFocus = ""; }
}
function describe(o) {
  const x = (n) => (Math.round(n * 10) / 10).toString();
  const pct = (n) => Math.round(n * 100);
  switch (o.id) {
    case "worker": return { n: o.level, free: sim.free("worker") };
    case "tools": return { a: x(o.from), b: x(o.to) };
    case "excavator": return { n: o.level, t: x(o.bucket) };
    case "excTier": return { a: x(o.from), b: x(o.to) };
    case "blasting": return { a: pct(o.from), b: pct(o.to) };
    case "hauler": return { n: o.level, t: o.t < 1 ? Math.round(o.t * 1000) + " kg" : o.t + " t", name: _t("model." + o.model) };
    case "fleet": return { a: o.from < 1 ? Math.round(o.from * 1000) + " kg" : o.from + " t", b: o.to < 1 ? Math.round(o.to * 1000) + " kg" : o.to + " t", name: o.model ? _t("model." + o.model) : "" };
    case "road": return { a: pct(o.from), b: pct(o.to) };
    case "plantRate": return { a: fmt(o.from), b: fmt(o.to) };
    case "recovery": return { a: pct(o.from), b: pct(o.to) };
    case "washer": return { n: o.level };
    default: return {};
  }
}
$("shopList").addEventListener("click", (e) => {
  const b = e.target.closest(".buy");
  if (!b) return;
  const id = b.dataset.id;
  if (sim.buy(id)) {
    sound.play("buy");
    haptic(15);
    if (I18n.has("toast." + id)) toast(_t("toast." + id, { name: _t("model." + sim.tier().id) }));
    if (id === "washer") { const w = sim.s.washers[sim.s.washers.length - 1]; view.lookAt(w.x, w.z); }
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
  toastTimer = setTimeout(() => $("toast").classList.remove("on"), 2800);
}
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
let wasBlocked = new Set();
function events() {
  for (const e of sim.events) {
    if (e.type === "cash") { income.push([sim.s.time, e.amount]); sound.play("coin"); }
    else if (e.type === "dump" && !e.hand) sound.play("dump");
    else if (e.type === "blast") { sound.play("boom"); haptic(60); }
    else if (e.type === "layer") toast(_t("toast.layer", { site: siteName(e.site), name: _t("layer." + e.layer), x: fmt(layerAt(sim.shapes[e.site].d).value) }));
    else if (e.type === "merge") toast(_t("toast.merge", { a: e.a + 1, b: e.b + 1 }));
    else if (e.type === "merged") toast(_t("toast.merged", { a: e.a + 1, b: e.b + 1 }));
  }
}
/** A site that just ran into something: say so once. */
function watchBlocks() {
  const now = new Set();
  sim.s.sites.forEach((_, i) => {
    const b = sim.blocker(i), c = sim.crew(i);
    if (!b || (!c.workers && !c.excavators)) return;
    now.add(i);
    if (!wasBlocked.has(i)) { toast(_t("toast.block." + b.by, { site: siteName(i) })); sound.play("full"); haptic(30); }
  });
  wasBlocked = now;
}

// ---- The frame loop -----------------------------------------------------------------------------------------
let state = "menu";        // menu | play
let raf = 0, last = 0, saveT = 0, speed = 1, slowT = 0;
function frame(now) {
  raf = requestAnimationFrame(frame);
  const dt = Math.min(0.1, last ? (now - last) / 1000 : 1 / 60);
  last = now;
  if (state === "play") readKeys(dt);
  for (let i = 0; i < speed; i++) {
    sim.tick(dt);
    events();
    if (ready) view.sync(sim, dt);
    sim.events.length = 0;
  }
  if (ready) { view.select(sim, mover ? { kind: "washer", i: mover.i } : sel); view.draw(dt); labels(); }
  hud(dt);
  slowT -= dt;
  if (slowT <= 0) { slowT = 0.25; hints(); watchBlocks(); renderPanel(); }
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
  if (s !== "play") { touches.clear(); drag = pinch = null; closeShop(); mover = null; choose(null); }
  nav.setBack(s === "play" ? () => setState("menu") : undefined, s === "play" ? _t("backToMenu") : undefined);
  if (s === "menu") refreshMenu();
}
function refreshMenu() {
  const s = sim.s, started = s.earned > 0 || s.sites.length > 0;
  $("lobby").replaceChildren(GameLobby.play({
    eyebrow: _t("lobby.eyebrow"), title: started ? _t("lobby.going") : _t("lobby.new"),
    text: started ? _t("lobby.text", { s: s.sites.length, n: s.workers.length, t: s.haulers.length }) : _t("lobby.first"),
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
window.IdleMiner = {
  get sim() { return sim; }, get state() { return state; }, get sel() { return sel; }, get mover() { return mover; },
  setState, view, writeSave, freeze() { frozen = true; }, toggleZoom, choose,
  /** Where a world point is on the screen (CSS pixels), to tap it. */
  screen(x, z, y = 0) { return view.project(new THREE.Vector3(x, y, z)); },
};
setState("menu");
