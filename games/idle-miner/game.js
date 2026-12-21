// Idle Miner: the app shell. The frame loop, the touches (drag to look around, pinch, the wheel or the button to
// zoom, tap to pick), the panel for what's picked (a dig site: its crew, how deep to dig, mothballing; a wash plant; open
// ground, also on the slope of an old pit), the HUD (cash, the deepest site, the three steps: dig, haul, wash, and
// the buyer's order), the list of dig sites (fly to one, remove many at once), the shop, hints, time away and
// saving. The rules live in src/sim.js (every number in src/config.js, the site's shape in src/site.js);
// src/render.js draws them.
//
// Saves under "idle-miner.v4" in localStorage: the whole site (src/sim.js state), when it was saved (for time
// away), and the switches. (v1–v3 were earlier concepts; v3 had holes of a fixed shape: they aren't carried over.)
import { CONFIG } from "./src/config.js";
import { Sim, layerAt, nextLayer, GOALS } from "./src/sim.js";
import { room } from "./src/site.js";
import { View, fmt } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const S = CONFIG.site;
const DEV = /[?&]dev(?!=0)/.test(location.search);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "idle-miner.v4";
function loadSave() {
  const fresh = { site: null, at: 0, sound: true, haptics: true, tips: {}, zoom: 0, outlines: false };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") return Object.assign(fresh, s);
  } catch (e) { /* storage blocked or broken: start fresh */ }
  return fresh;
}
const save = loadSave();
let sim = Sim.load(save.site);
let job = null;              // time away being worked out (sim.away), or null
let frozen = false;          // the tests stop saving to fake time away
function writeSave() {
  if (frozen) return;
  save.site = sim.toJSON();
  // Still working out time away: saved as of the moment it has got to, so the rest is worked out next time.
  save.at = Date.now() - (job ? job.left * 1000 : 0);
  save.zoom = Math.round(view.zoom * 1000) / 1000;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ }
}

// What's picked and what the screen keeps per site. Declared before time away is worked out (below), which can
// remove sites (sim.onRemove) and show events.
let sel = null;              // { kind: "site" | "washer", i } or { kind: "ground", x, z }
let mover = null;            // { kind, i, x, z }: moving plant i ("washer") or the office, to (x, z) once picked
let removeAsk = -1;          // the site whose panel asks whether to remove it
let wasBlocked = new Set();  // sites stuck at the last look (a toast when one gets stuck)
let sitesOpen = false, sitesAsk = "";   // the list of sites; sitesAsk: "off" | "all" while it asks to remove them
const quiet = new Set();     // numbers of sites removed all at once: no toast for each as it goes

// ---- The scene ----------------------------------------------------------------------------------------------
const view = new View($("cv"));
// A site removed (by you, or swallowed by a bigger pit): the screen forgets it, and the later sites move up one.
sim.onRemove.push((k) => {
  view.dropSite(k);
  const fix = (i) => (i === k ? -1 : i > k ? i - 1 : i);
  if (sel && sel.kind === "site") { sel.i = fix(sel.i); if (sel.i < 0) sel = null; }
  removeAsk = -1;
  wasBlocked = new Set([...wasBlocked].map(fix).filter((i) => i >= 0));
});
view.zoom = view.zoomK = Math.min(1, Math.max(0, Number(save.zoom) || 0));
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
// Twelve hours of a big, deep mine takes a phone some seconds to work out. It's done in slices, a bar showing how
// far it is, so the page never hangs. Most mines are done in the first slice and never show the bar.
const SLICE = 60;            // milliseconds of work between two frames
let awayFor = 0;             // seconds away, before the cap
function catchUp() {
  if (!save.at) return;
  const away = (Date.now() - save.at) / 1000;
  save.at = Date.now();
  if (job) {
    // The game was hidden while it was still working: the time hidden comes on top.
    const extra = Math.max(0, away - job.left);
    awayFor += extra; job.more(extra);
    return;
  }
  if (away < CONFIG.away.min) return;
  awayFor = away;
  job = sim.away(away);
  if (!workAway(100)) {
    $("awayText").textContent = _t("away.busy", { time: duration(job.total) });
    busyAway(true); $("away").hidden = false;
  }
}
function busyAway(on) { $("away").classList.toggle("busy", on); $("awayBar").hidden = !on; $("awayOk").hidden = on; }
/** Work on the time away for about `ms`; true when it's done, with what the mine made in the box. */
function workAway(ms) {
  const done = job.run(ms);
  $("awayBar").value = 1 - job.left / job.total;
  if (!done) return false;
  const r = job.result();
  job = null;
  busyAway(false);
  $("away").hidden = r.cash < 1;
  $("awayText").innerHTML = _t("away.text", { time: duration(r.seconds), cash: fmt(r.cash), m: r.depth.toFixed(1) })
    + (awayFor > CONFIG.away.cap ? "<br><small>" + _t("away.cap", { time: duration(CONFIG.away.cap) }) + "</small>" : "");
  return true;
}
function duration(s) {
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60);
  return h ? _t("dur.hm", { h, m }) : _t("dur.m", { m: Math.max(1, m) });
}
$("awayOk").addEventListener("click", () => { $("away").hidden = true; sound.unlock(); sound.play("cash"); });
catchUp();

// ---- Touches: drag to look around, pinch to zoom (toward the fingers), tap to pick ---------------------------
const touches = new Map();
let drag = null, pinch = null;
$("touch").addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (state !== "play") return;
  touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (touches.size === 1) drag = { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, t0: performance.now(), moved: false };
  else if (touches.size === 2) {
    const [a, b] = [...touches.values()];
    pinch = { d0: Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), z0: view.zoom };
    view.zoomAt(view.zoom, (a.x + b.x) / 2, (a.y + b.y) / 2, true);
    if (drag) drag.moved = true;
  }
  e.preventDefault();
});
addEventListener("pointermove", (e) => {
  const p = touches.get(e.pointerId);
  if (!p) return;
  p.x = e.clientX; p.y = e.clientY;
  if (pinch && touches.size >= 2) {
    // Fingers twice as far apart: the ground looks twice as big. The point under them stays under them.
    const [a, b] = [...touches.values()];
    const d = Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), [near, far] = view.zoomRange();
    view.zoomAt(pinch.z0 - Math.log(d / pinch.d0) / Math.log(far / near), (a.x + b.x) / 2, (a.y + b.y) / 2, true);
    view.zoomK = view.zoom;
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
  if (touches.size < 2) { if (pinch) { view.zoomAt(view.zoom, null); zoomButton(); } pinch = null; }
}
addEventListener("pointerup", release);
addEventListener("pointercancel", (e) => { if (drag && drag.id === e.pointerId) drag.moved = true; release(e); });
addEventListener("wheel", (e) => { if (state === "play") { view.zoomAt(view.zoom + e.deltaY * 0.0012, e.clientX, e.clientY); zoomButton(); } }, { passive: true });
const keys = new Set();
addEventListener("keydown", (e) => {
  keys.add(e.code);
  if (e.code.startsWith("Arrow")) e.preventDefault();
  if (e.code === "KeyZ" && state === "play") toggleZoom();
  if ((e.code === "Minus" || e.code === "NumpadSubtract" || e.code === "Equal" || e.code === "NumpadAdd") && state === "play") {
    view.zoomAt(view.zoom + (e.code === "Minus" || e.code === "NumpadSubtract" ? 0.12 : -0.12), innerWidth / 2, innerHeight / 2);
    zoomButton();
  }
  if (e.code === "Escape") { if (mover) cancelMove(); else if (sitesOpen) closeSites(); else choose(null); }
});
addEventListener("keyup", (e) => keys.delete(e.code));
addEventListener("blur", () => keys.clear());
function readKeys(dt) {
  const kx = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
  const ky = (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0) - (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0);
  if (kx || ky) { view.goTo = null; view.pan(-kx * dt * 700, -ky * dt * 700); }
}

// ---- Zoom: the button steps out (close, the area round you, all the land), then back in -----------------------
function toggleZoom() {
  const next = view.zoomStops().find((z) => z > view.zoom + 0.02);
  view.zoomAt(next === undefined ? 0 : next, null);
  zoomButton();
  writeSave();
}
/** The button shows "zoom in" once all the land is in view. */
function zoomButton() {
  const all = view.zoom > 0.98, b = $("zoomBtn");
  if (b.classList.contains("far") !== all) { b.classList.toggle("far", all); b.setAttribute("aria-label", _t(all ? "zoom.in" : "zoom.out")); }
}
$("zoomBtn").addEventListener("click", () => { sound.unlock(); toggleZoom(); });
zoomButton();

// ---- Picking: a site, a plant, or open ground; moving a plant ------------------------------------------------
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
  removeAsk = -1;
  sim.focus = s && s.kind === "site" ? s.i : -1;
  if (s) { closeShop(); closeSites(); }
  renderPanel(true);
}
function startMove(i) {
  mover = { kind: i < 0 ? "office" : "washer", i, x: null, z: null };
  closeShop();
  renderPanel(true);
}
function cancelMove() { mover = null; renderPanel(true); }

const siteName = (i) => _t("site", { n: sim.s.sites[i] ? sim.s.sites[i].n : i + 1 });
const metres = (m) => _t("depthM", { m: m < 10 ? m.toFixed(1) : Math.floor(m) });
/** A target depth for the panel: "60 m · Copper" (or no limit). */
const goalText = (g) => (g == null ? _t("goal.none") : _t("depthM", { m: g }) + " · " + _t("layer." + layerAt(g).id));
let panelKey = "";
function renderPanel(force) {
  const box = $("panel");
  document.body.classList.toggle("picking", !!sel || !!mover);
  if (!sel && !mover) { box.hidden = true; panelKey = ""; view.preview(sim, null); return; }
  box.hidden = false;
  let html = "", key = "";
  if (mover) {
    const office = mover.kind === "office";
    const why = mover.x === null ? "" : office ? sim.officeProblem(mover.x, mover.z) : sim.washerProblem(mover.i, mover.x, mover.z);
    const ok = mover.x !== null && !why;
    key = ["m", mover.kind, mover.i, mover.x, mover.z, why].join();
    view.preview(sim, mover.x === null ? null : { kind: mover.kind, x: mover.x, z: mover.z, ok });
    html = `<div class="ph"><b>${_t(office ? "move.officeTitle" : "move.title")}</b></div>
      <p class="pst${why ? " warn" : ""}">${mover.x === null ? _t(office ? "move.officeTap" : "move.tap") : why ? _t("where." + (office && why === "pit" ? "officePit" : why)) : _t(office ? "move.officeOk" : "move.ok")}</p>
      <div class="pbtns"><button type="button" class="pb" data-a="cancel">${_t("cancel")}</button><button type="button" class="pb go" data-a="place" ${ok ? "" : "disabled"}>${_t("move.place")}</button></div>`;
  } else if (sel.kind === "ground") {
    const why = sim.siteProblem(sel.x, sel.z), deep = sim.ground.depth(sel.x, sel.z);
    key = ["g", sel.x, sel.z, why, sim.free("worker"), Math.floor(deep)].join();
    view.preview(sim, { kind: "site", x: sel.x, z: sel.z, ok: !why });
    const pit = deep > 0.3, floor = pit && sim.ground.lowest(sel.x, sel.z, 1.5) > deep - 0.05;
    html = `<div class="ph"><b>${_t(floor ? "ground.floor" : pit ? "ground.pit" : "ground")}</b>${pit ? `<span><i class="dot" style="background:${layerAt(deep).color}"></i>${metres(deep)} · ${_t("layer." + layerAt(deep).id)}</span>` : ""}${close()}</div>
      <p class="pst${why ? " warn" : ""}">${why ? _t("where." + why) : _t(floor ? "ground.floorText" : pit ? "ground.pitText" : "ground.text")}</p>
      ${why ? "" : `<div class="pbtns"><button type="button" class="pb go" data-a="dig">${_t("ground.dig")}</button></div>`}`;
  } else if (sel.kind === "site") {
    view.preview(sim, null);
    const i = sel.i, site = sim.s.sites[i], sh = sim.shapes[i];
    if (!site) { choose(null); return; }
    const st = sim.status(i), c = sim.crew(i), r = room(sh), b = sim.blocker(i), wa = sim.water();
    const offers = Object.fromEntries(sim.offers().map((o) => [o.id, o]));
    const ow = offers.worker, oe = offers.excavator, fw = sim.free("worker"), fe = sim.free("exc");
    // The mining shovels and the bucket wheel get a row once they're for sale (or you have some).
    const bigOffers = CONFIG.big.models.map((M) => offers[M.id]), fb = sim.free("big"), fwh = sim.free("wheel"), owh = offers.wheel;
    const ob = [...bigOffers].reverse().find((o) => !o.locked && o.price !== null && sh.d >= o.depth) || null;
    const showBig = sim.s.big.length > 0 || bigOffers.some((o) => o.locked !== "needExcTier");
    const showWheel = sim.s.wheels.length > 0 || owh.locked !== "needExcTier";
    const wheelOn = c.wheel > 0, wb = wheelOn ? sim.wideBlocker(i) : null, out = sim.wheelDig(i, wa.dry, c) * 3600;
    const dig = sim.digRate(i) * 3600, heap = site.heap.t / sim.heapCap(i);
    const layer = layerAt(sh.d), flood = sim.flood(i, wa.dry);
    let status = "";
    if (st === "off") status = `<p class="pst">${_t("site.off")}</p>`;
    else if (st === "blocked") status = `<p class="pst warn">${_t("block." + b.by)}</p>`;
    else if (st === "new") status = `<p class="pst">${_t("site.new")}</p>`;
    else if (st === "full") status = `<p class="pst warn">${_t("site.full")}</p>`;
    else if (st === "widen") status = `<p class="pst">${_t("site.widen", { t: perHour(dig), m: site.goal })}</p>`;
    else status = `<p class="pst">${_t("site.dig", { t: perHour(dig), v: fmt(sim.tonneValue(i)) })}</p>`;
    // The bucket wheel widens the floor while the rest dig down (at a target it widens with them).
    if (wheelOn && st !== "off" && st !== "widen") status += wb ? `<p class="pst warn">${_t("wheel.block." + wb.by)}</p>` : `<p class="pst">${_t(c.digWh ? "wheel.widen" : "wheel.coming", { t: perHour(out), r: sh.rf.toFixed(1) })}</p>`;
    if (flood > 0.02 && st !== "off") status += `<p class="pst warn">${_t("site.flood", { p: Math.round(sim.wet(i, wa.dry) * 100) })}</p>`;
    else if (sh.d > CONFIG.water.table && st !== "off" && st !== "new") status += `<p class="pst">${_t("site.pumped")}</p>`;
    const plus = (kind, n, max, free, offer) => {
      if (n >= max) return `<button type="button" class="pm" disabled>+</button>`;
      if (free > 0) return `<button type="button" class="pm" data-a="${kind}+">+</button>`;
      if (!offer || offer.price === null) return `<button type="button" class="pm" disabled>+</button>`;
      if (offer.locked) return `<button type="button" class="pm" disabled>+</button>`;
      return `<button type="button" class="pm buyp" data-a="${kind}$" ${offer.can ? "" : "disabled"}>+ $${fmt(offer.price)}</button>`;
    };
    const bigNote = r.big === 0 ? _t("room.exc0", { m: CONFIG.big.models[0].needsDepth }) : fb ? _t("free", { n: fb }) : ob && c.big < r.big ? _t("model.big." + ob.id) : "";
    const whNote = r.wheel === 0 ? _t("room.exc0", { m: CONFIG.wheel.needsDepth }) : fwh ? _t("free", { n: fwh }) : "";
    const exNote = r.excavators === 0 ? _t("room.exc0", { m: CONFIG.excavator.needsDepth[0] }) : oe && oe.locked && !fe && !c.excavators ? _t("lock." + oe.locked, { m: oe.depth }) : fe ? _t("free", { n: fe }) : "";
    key = ["s", i, st, b && b.by, c.workers, c.excavators, r.workers, r.excavators, fw, fe, ow && ow.price, ow && ow.can, oe && oe.price, oe && oe.can, oe && oe.locked, Math.round(dig),
      c.big, c.wheel, c.digWh, r.big, r.wheel, fb, fwh, ob && ob.id, ob && ob.price, ob && ob.can, owh.price, owh.can, owh.locked, showBig, showWheel, wb && wb.by, Math.round(out), sh.rf.toFixed(1), sh.d < 10 ? sh.d.toFixed(1) : Math.floor(sh.d), Math.round(heap * 10), site.goal, Math.round(flood * 20), removeAsk === i].join();
    const many = listed().length > 1;
    key += "," + many;
    html = `<div class="ph"><b>${siteName(i)}</b><span><i class="dot" style="background:${layer.color}"></i>${metres(sh.d)} · ${_t("layer." + layer.id)}</span>${many ? arrows() : ""}${close()}</div>
      ${status}
      ${st === "blocked" && (b.by === "washer" || b.by === "office") ? `<div class="pbtns"><button type="button" class="pb go" data-a="movefor">${_t(b.by === "office" ? "block.moveOffice" : "block.move")}</button></div>` : ""}
      <div class="crew"><span>${_t("crew.workers")}</span><button type="button" class="pm" data-a="worker-" ${c.workers ? "" : "disabled"}>−</button><b>${c.workers}/${r.workers}</b>${plus("worker", c.workers, r.workers, fw, ow)}<small>${fw ? _t("free", { n: fw }) : ""}</small></div>
      <div class="crew"><span>${_t("crew.exc")}</span><button type="button" class="pm" data-a="exc-" ${c.excavators ? "" : "disabled"}>−</button><b>${c.excavators}/${r.excavators}</b>${plus("exc", c.excavators, r.excavators, fe, oe)}<small>${exNote}</small></div>
      ${showBig ? `<div class="crew"><span>${_t("crew.big")}</span><button type="button" class="pm" data-a="big-" ${c.big ? "" : "disabled"}>−</button><b>${c.big}/${r.big}</b>${plus("big", c.big, r.big, fb && sim.fits("big", i) > 0 && sim.s.big.some((u) => u.site < 0 && sh.d >= CONFIG.big.models[u.m].needsDepth) ? fb : 0, ob)}<small>${bigNote}</small></div>` : ""}
      ${showWheel ? `<div class="crew"><span>${_t("crew.wheel")}</span><button type="button" class="pm" data-a="wheel-" ${c.wheel ? "" : "disabled"}>−</button><b>${c.wheel}/${r.wheel}</b>${plus("wheel", c.wheel, r.wheel, fwh, owh)}<small>${whNote}</small></div>` : ""}
      <div class="crew goal"><span>${_t("goal")}</span><button type="button" class="pm" data-a="goal-" ${site.goal == null || site.goal > GOALS[0] ? "" : "disabled"}>−</button><b>${goalText(site.goal)}</b><button type="button" class="pm" data-a="goal+" ${site.goal == null ? "disabled" : ""}>+</button></div>
      <p class="hintline">${_t(site.goal == null ? "goal.help" : "goal.then")}</p>
      ${removeAsk === i
    ? `<p class="pst warn">${_t("site.removeAsk", { site: siteName(i) })}</p>
      <div class="pbtns"><button type="button" class="pb" data-a="keep">${_t("cancel")}</button><button type="button" class="pb go" data-a="removeYes">${_t("site.removeYes")}</button></div>`
    : `<div class="pbtns">${st === "off" ? "" : `<button type="button" class="pb" data-a="mothball">${_t("site.mothball")}</button>`}<button type="button" class="pb" data-a="remove">${_t("site.remove")}</button></div>`}`;
  } else if (sel.kind === "order") {
    view.preview(sim, null);
    const o = sim.s.order;
    if (!o) { choose(null); return; }
    const L = CONFIG.layers.find((l) => l.id === o.layer), at = sim.shapes.filter((h) => !h.off && layerAt(h.d).id === o.layer).length;
    key = ["o", o.layer, Math.floor(o.done), at].join();
    html = `<div class="ph"><b>${_t("order.title")}</b><span><i class="dot" style="background:${L.color}"></i>${_t("layer." + o.layer)}</span>${close()}</div>
      <p class="pst">${_t("order.text", { t: fmt(o.need), name: _t("layer." + o.layer), x: o.mult, from: L.from, done: fmt(o.done) })}</p>
      <p class="pst${at ? "" : " warn"}">${at ? _t("order.at", { n: at }) : _t("order.none", { m: L.from })}</p>
      <div class="pbtns"><button type="button" class="pb" data-a="skip">${_t("order.skip")}</button><button type="button" class="pb go" data-a="close">${_t("order.ok")}</button></div>`;
  } else if (sel.kind === "office") {
    view.preview(sim, null);
    key = "office";
    html = `<div class="ph"><b>${_t("office.title")}</b>${close()}</div>
      <p class="pst">${_t("office.text")}</p>
      <div class="pbtns"><button type="button" class="pb go" data-a="move">${_t("plant.move")}</button></div>`;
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
/** ‹ and › in a site's panel: the previous and next site, by number. */
const arrows = () => ["prev", "next"].map((d) => `<button type="button" class="pn" data-a="${d}" aria-label="${_t("site." + d)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d === "prev" ? "M15 5l-7 7 7 7" : "M9 5l7 7-7 7"}" stroke="currentColor" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></button>`).join("");
const close = () => `<button type="button" class="px" data-a="close" aria-label="${_t("close")}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/></svg></button>`;
$("panel").addEventListener("click", (e) => {
  const b = e.target.closest("[data-a]");
  if (!b || b.disabled) return;
  sound.unlock();
  const a = b.dataset.a;
  if (a === "close") return choose(null);
  if (a === "cancel") return cancelMove();
  if (a === "place" && mover) {
    if (mover.kind === "office") {
      if (sim.moveOffice(mover.x, mover.z)) { sound.play("dump"); haptic(20); mover = null; choose({ kind: "office" }); writeSave(); }
    } else if (sim.moveWasher(mover.i, mover.x, mover.z)) { sound.play("dump"); haptic(20); const i = mover.i; mover = null; choose({ kind: "washer", i }); writeSave(); }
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
  if (a === "move" && sel && sel.kind === "office") return startMove(-1);
  if (a === "skip") { sim.skipOrder(); writeSave(); return choose(null); }
  if (a === "upgrade") { choose(null); return openShop("wash"); }
  if (!sel || sel.kind !== "site") return;
  const i = sel.i;
  if (a === "prev" || a === "next") {
    const list = listed(), k = list.indexOf(i);
    return goToSite(list[(k + (a === "next" ? 1 : list.length - 1)) % list.length]);
  }
  if (a === "movefor") {
    const bl = sim.blocker(i);
    if (bl && bl.by === "washer") { view.lookAt(sim.s.washers[bl.i].x, sim.s.washers[bl.i].z); startMove(bl.i); }
    if (bl && bl.by === "office") { view.lookAt(sim.s.office[0], sim.s.office[1]); startMove(-1); }
    return;
  }
  if (a === "mothball") { sim.mothball(i); toast(_t("toast.mothball", { site: siteName(i) })); writeSave(); return choose(null); }
  if (a === "remove") { removeAsk = i; return renderPanel(true); }
  if (a === "keep") { removeAsk = -1; return renderPanel(true); }
  if (a === "removeYes") {
    const n = sim.s.sites[i].n;
    choose(null);
    sim.remove(i);
    // With dirt on its heap it goes once the haulers have taken it; say so now.
    if (sim.s.sites.some((x) => x.n === n)) toast(_t("toast.removing", { site: _t("site", { n }) }));
    writeSave();
    return;
  }
  if (a === "goal-" || a === "goal+") {
    const g = sim.s.sites[i].goal, d = sim.shapes[i].d;
    // − from "no limit" goes to the first target below the floor's next layer; + past the last is no limit.
    let next;
    if (a === "goal-") next = g == null ? ([...GOALS].reverse().find((x) => x <= Math.max(GOALS[0], (nextLayer(d) || { from: 1e9 }).from)) ?? GOALS[0]) : ([...GOALS].reverse().find((x) => x < g) ?? GOALS[0]);
    else next = g == null ? null : GOALS.find((x) => x > g) ?? null;
    sim.setGoal(i, next);
    writeSave(); renderPanel(true); return;
  }
  const kind = a.slice(0, -1), op = a.slice(-1);
  if (!["worker", "exc", "big", "wheel"].includes(kind)) return;
  if (op === "+") { if (sim.assign(kind, i)) sound.play("dig"); }
  else if (op === "-") sim.unassign(kind, i);
  else if (op === "$") {
    sim.focus = i;
    // A mining shovel: the biggest model for sale that may go this deep.
    const big = kind === "big" ? [...CONFIG.big.models].reverse().find((M) => { const o = sim.offers().find((x) => x.id === M.id); return o && !o.locked && o.can && sim.shapes[i].d >= M.needsDepth; }) : null;
    const id = { worker: "worker", exc: "excavator", wheel: "wheel", big: big && big.id }[kind];
    if (id && sim.buy(id)) { sound.play("buy"); haptic(15); if (I18n.has("toast." + id)) toast(_t("toast." + id)); }
  }
  writeSave();
  renderPanel(true);
});

// ---- The buyer's order: tap it for what it is, and to turn it down ------------------------------------------
let orderSeen = false;
$("order").addEventListener("click", () => {
  sound.unlock();
  const o = sim.s.order;
  if (!o) return;
  orderSeen = true;
  choose({ kind: "order" });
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
  // The buyer's order.
  const o = sim.s.order, ob = $("order");
  ob.hidden = !o;
  if (o) {
    const html = `<b>${_t("order.short", { name: _t("layer." + o.layer), x: o.mult })}</b><small>${fmt(o.done)} / ${fmt(o.need)} t</small><i style="width:${(100 * o.done / o.need).toFixed(1)}%"></i>`;
    if (ob.innerHTML !== html) ob.innerHTML = html;
  }
}

// Labels over the 3D scene: each site's depth and state, "+$" texts, the hint's arrow.
const labelPool = [];
function labels() {
  let n = 0;
  const far = view.dist > 300;
  if ($("labels").classList.contains("far") !== far) $("labels").classList.toggle("far", far);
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
  const dry = sim.water().dry;
  sim.shapes.forEach((sh, i) => {
    const st = sim.status(i);
    if (st === "off") return;            // mothballed: no label
    if (view.dist > 600 && st !== "blocked") return;   // all the land in view: only the sites that need you
    const b = st === "blocked" ? sim.blocker(i) : null;
    const m = sh.d < 10 ? sh.d.toFixed(1) : Math.floor(sh.d), wet = st !== "new" && sim.flood(i, dry) > 0.02;
    const text = st === "blocked" ? (b.by === "washer" ? _t("lbl.move") : b.by === "fence" ? _t("lbl.fence") : _t("lbl.office")) : st === "new" ? _t("lbl.new") : st === "full" ? _t("lbl.full") : wet ? _t("lbl.flood") : st === "widen" ? _t("lbl.widen") : "";
    // On the floor, where the crew is (not over the pit at the grass: seen from the side, far from the floor).
    const y = view.y(sim, sh.x, sh.z) + 1.4;
    put(new THREE.Vector3(sh.x, y, sh.z), `<b>${_t("depthM", { m })}</b>${text ? `<small>${text}</small>` : ""}`, "site " + st + (wet && text === _t("lbl.flood") ? " wet" : ""));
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
  const over = (w) => W(w.x, w.z, view.y(sim, w.x, w.z) + 3.6);      // over a plant (on the grass or a pit's floor)
  let key = "", target = null, vars = {};
  // A plant in a site's way comes first, always: it stops the digging there.
  const blocked = s.sites.findIndex((site, i) => { if (site.off || !sim.manned(i)) return false; const b = sim.blocker(i); return b && b.by === "washer" && sim.next(i).mode !== "widen"; });
  const fenced = s.sites.findIndex((site, i) => { if (site.off || !sim.manned(i)) return false; const b = sim.blocker(i); return b && b.by === "fence" && sim.next(i).mode !== "widen"; });
  const up = sim.offers().find((o) => o.id === "plantRate");
  if (mover) key = "";
  else if (blocked >= 0) {
    const w = s.washers[sim.blocker(blocked).i];
    key = "tip.blocked"; vars = { n: s.sites[blocked].n }; target = over(w);
  } else if (!s.sites.length) {
    key = "tip.start"; target = W(S.start[0], S.start[1], 1.2);
  } else if (!tips.cash) key = s.earned > 0 ? "" : "tip.wait";
  else if (!tips.hire && s.workers.length <= CONFIG.worker.start) key = s.cash >= CONFIG.worker.price ? "tip.hire" : "tip.more";
  else if (fenced >= 0) {
    // Which side of the fence it's at: the land to buy.
    const h = sim.shapes[fenced], f = sim.fence, d = { w: h.x - f.x0, e: f.x1 - h.x, n: h.z - f.z0, s: f.z1 - h.z };
    key = "tip.fence"; vars = { n: s.sites[fenced].n, side: _t("side." + Object.keys(d).reduce((a, b) => (d[b] < d[a] ? b : a))) };
  }
  else if (up && up.locked === "noRoom" && s.cash >= up.price * 0.5) { key = "tip.noRoom"; target = over(s.washers[0]); }
  else if (sim.water().dry < 0.7 && !tips.water) key = "tip.water";
  else if (sim.free("worker") > 0 && sim.bestSite("worker") < 0 && sim.active() < sim.maxSites()) key = "tip.newSite";
  else if (s.order && !tips.order) key = "tip.order";
  else if (!tips.slow && s.haulers.length >= 2) key = "tip.slow";
  if (s.earned > 0) tips.cash = true;
  if (s.workers.length > CONFIG.worker.start) tips.hire = true;
  if (s.haulers.length >= 3) tips.slow = true;
  if (s.pumps > 0) tips.water = true;
  if (s.orders > 0 || orderSeen) tips.order = true;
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
  backhoe: P("M2 20h12v-3H2zM3 17v-5h6l2 5M9 12l4-7 6 5-1 4M18 14l3 2-2 3"),
  shovel: P("M2 20h12v-3H2zM3 17v-5h6l2 5M10 12l6-4 2 4M18 12l3-1v5h-4"),
  eshovel: P("M2 20h12v-3H2zM3 17v-5h6l2 5M10 12l6-4 2 4M18 12l3-1v5h-4M5 12V8l2-2"),
  wheel: P("M2 20h9v-3H2zM4 17v-4h4l2 4M8 13l9-6") + '<circle cx="18.5" cy="6.5" r="3.5" stroke="currentColor" stroke-width="2.1" fill="none"/>',
  blasting: P("M7 10h4v11H7zM13 10h4v11h-4zM12 10V6c0-2 2-3 4-3") + '<circle cx="17.5" cy="3" r="1.6" fill="currentColor"/>',
  hauler: P("M2 16V8h10v8M12 11h5l4 3v2M2 16h19") + '<circle cx="6" cy="18" r="2" fill="currentColor"/><circle cx="17" cy="18" r="2" fill="currentColor"/>',
  fleet: P("M2 15V6h12l2 9M14 9h4l4 4v2M2 15h20") + '<circle cx="5.5" cy="18" r="2.2" fill="currentColor"/><circle cx="11" cy="18" r="2.2" fill="currentColor"/><circle cx="18.5" cy="18" r="2.2" fill="currentColor"/>',
  road: P("M8 3L4 21M16 3l4 18M12 4v3M12 10v3M12 16v4"),
  plantRate: P("M3 20h18M5 20v-6h4v6M9 14l3-4h4l3 4v6M14 10V5h3v5"),
  recovery: P("M4 7h16l-2 6H6zM6 13l2 7h8l2-7M12 3v4") + '<circle cx="12" cy="16.5" r="1.4" fill="currentColor"/>',
  washer: P("M3 20h18M5 20v-6h4v6M9 14l3-4h4l3 4v6M19 4v6M16 7h6"),
  pumps: P("M12 3c3 4 5 7 5 10a5 5 0 0 1-10 0c0-3 2-6 5-10z") + P("M10 14a2 2 0 0 0 2 2"),
  land: P("M3 7l6-3 6 3 6-3v13l-6 3-6-3-6 3zM9 4v13M15 7v13"),
};
let shopOpen = false, shopFocus = "";
function openShop(focus = "") {
  closeSites();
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
    const sub = o.locked ? _t("lock." + o.locked, { m: o.depth, t: o.tier }) : maxed ? _t("maxed") : _t("do." + o.id, describe(o));
    return `<div class="item${o.locked ? " locked" : ""}${maxed ? " maxed" : ""}">
      <svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[o.id] || ICONS[o.id.split("_")[0]] || ""}</svg>
      <div class="txt"><b>${_t("item." + o.id, describe(o))}${lvl}</b><span>${sub}</span></div>
      ${maxed || o.locked ? "" : `<button type="button" class="buy" data-id="${o.id}" ${o.can ? "" : "disabled"}>$${fmt(o.price)}</button>`}
    </div>`;
  };
  const r = sim.rates(), started = sim.s.sites.length > 0;
  const section = (g) => {
    const list = offers.filter((o) => o.group === g);
    if (!list.length) return "";
    const rate = g === "land" ? `<small>${_t("shop.landNote", { n: sim.active(), max: sim.maxSites() })}</small>` : `<small>${perHour(r[g])} t/h${r.slow === g && started ? " · " + _t("slowest") : ""}</small>`;
    return `<h3 id="sec-${g}" class="${r.slow === g && started ? "slow" : ""}">${_t("shop." + g)} ${rate}</h3>` + list.map(card).join("");
  };
  $("shopList").innerHTML = ["dig", "haul", "wash", "land"].map(section).join("");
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
    case "backhoe": case "shovel": case "eshovel": return { n: o.level, t: x(o.bucket), m: o.depth };
    case "wheel": return { n: o.level, t: fmt(o.rate * 3600), m: o.depth };
    case "blasting": return { a: pct(o.from), b: pct(o.to) };
    case "hauler": return { n: o.level, t: o.t < 1 ? Math.round(o.t * 1000) + " kg" : o.t + " t", name: _t("model." + o.model) };
    case "fleet": return { a: o.from < 1 ? Math.round(o.from * 1000) + " kg" : o.from + " t", b: o.to < 1 ? Math.round(o.to * 1000) + " kg" : o.to + " t", name: o.model ? _t("model." + o.model) : "" };
    case "road": return { a: pct(o.from), b: pct(o.to) };
    case "plantRate": return { a: fmt(o.from), b: fmt(o.to) };
    case "recovery": return { a: pct(o.from), b: pct(o.to) };
    case "washer": return { n: o.level };
    case "pumps": return { a: fmt(o.from), b: fmt(o.to), in: fmt(o.inflow) };
    default: return o.id.startsWith("land_") ? { side: _t("side." + o.side), m: o.m, l: Math.round(o.area / o.m), k: o.level + 1, max: o.max, n: o.sites } : {};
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

// ---- The dig sites: a list of every site (tap one to fly there), and removing many at once ------------------
// With dozens of sites, most of them mothballed and without a label, a site is easy to lose: the list finds it.
let sitesKey = "";
/** The sites you can pick (not those going once their heap is hauled), by number. */
function listed() {
  return sim.s.sites.map((site, i) => (site.drop ? -1 : i)).filter((i) => i >= 0).sort((a, b) => sim.s.sites[a].n - sim.s.sites[b].n);
}
/** Fly to site i, zoomed so it fits, and open its panel. */
function goToSite(i) {
  const sh = sim.shapes[i];
  if (!sh || sim.s.sites[i].drop) return;
  // Its centre a little above the middle of the screen, so the panel at the bottom doesn't hide it.
  const across = Math.max(24, sh.R * 2 + 14), dist = view.distFor(across);
  view.zoomAt(view.zoomFor(dist), null);
  zoomButton();
  view.lookAt(sh.x, sh.z + dist * 0.12);
  choose({ kind: "site", i });
  writeSave();
}
function openSites() {
  if (state !== "play") return;
  mover = null;
  choose(null);
  closeShop();
  sitesOpen = true;
  sitesAsk = "";
  $("sites").hidden = false;
  requestAnimationFrame(() => $("sites").classList.add("open"));
  renderSites(true);
  $("sitesList").scrollTop = 0;
}
function closeSites() {
  if (!sitesOpen) return;
  sitesOpen = false;
  sitesAsk = "";
  $("sites").classList.remove("open");
  setTimeout(() => { if (!sitesOpen) $("sites").hidden = true; }, 220);
}
/** The button: how many sites, red when one of them is stuck. */
function sitesButton() {
  const list = listed(), b = $("sitesBtn");
  b.hidden = !list.length;
  const n = String(list.length), stuck = list.some((i) => sim.status(i) === "blocked");
  if ($("sitesN").textContent !== n) $("sitesN").textContent = n;
  if (b.classList.contains("stuck") !== stuck) b.classList.toggle("stuck", stuck);
  outlinesButton();
}
/** The outlines of all sites, on or off (the button under the list's): how each is drawn. */
const outlineLook = (i) => {
  const st = sim.s.sites[i] && !sim.s.sites[i].drop ? sim.status(i) : null;
  return st === null ? null : st === "off" ? "off" : st === "blocked" ? "stuck" : "on";
};
function outlinesButton() {
  const b = $("outlineBtn"), on = !!save.outlines;
  b.hidden = $("sitesBtn").hidden;
  if (b.classList.contains("on") !== on) b.classList.toggle("on", on);
  b.setAttribute("aria-pressed", String(on));
}
$("outlineBtn").addEventListener("click", () => { sound.unlock(); save.outlines = !save.outlines; outlinesButton(); writeSave(); });
/** A site's line in the list: what's wrong (or what it does), short. */
function siteLine(i, st) {
  if (st === "off") return _t("list.off");
  if (st === "blocked") { const b = sim.blocker(i); return b.by === "washer" ? _t("lbl.move") : b.by === "fence" ? _t("lbl.fence") : _t("lbl.office"); }
  if (st === "new") return _t("lbl.new");
  if (st === "full") return _t("lbl.full");
  const wet = sim.flood(i) > 0.02;
  return (st === "widen" ? _t("lbl.widen") : _t("list.dig")) + (wet ? " · " + _t("lbl.flood") : "");
}
function renderSites(force) {
  if (!sitesOpen) return;
  const list = listed();
  const rows = list.map((i) => {
    const site = sim.s.sites[i], sh = sim.shapes[i], st = sim.status(i), c = sim.crew(i);
    return { i, n: site.n, st, d: sh.d < 10 ? sh.d.toFixed(1) : Math.floor(sh.d), line: siteLine(i, st), c: [c.workers, c.excavators, c.big, c.wheel] };
  });
  const nOff = rows.filter((r) => r.st === "off").length;
  const key = rows.map((r) => [r.i, r.n, r.st, r.d, r.line, r.c].join(":")).join(",") + "|" + sitesAsk + "|" + (sel && sel.kind === "site" ? sel.i : -1);
  if (key === sitesKey && !force) return;
  sitesKey = key;
  $("sitesTitle").textContent = _t("sites.title", { n: rows.length });
  const icon = (id, n) => (n ? `<i><svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[id]}</svg>${n}</i>` : "");
  const row = (r) => {
    const L = layerAt(sim.shapes[r.i].d), warn = r.st === "blocked" || r.st === "new" || r.st === "full";
    return `<button type="button" class="item srow ${r.st}" data-i="${r.i}">
      <i class="dot" style="background:${L.color}"></i>
      <div class="txt"><b>${_t("site", { n: r.n })}<span>${_t("depthM", { m: r.d })} · ${_t("layer." + L.id)}</span></b><span${warn ? ' class="warn"' : ""}>${r.line}</span></div>
      <span class="cc">${icon("worker", r.c[0])}${icon("excavator", r.c[1])}${icon("shovel", r.c[2])}${icon("wheel", r.c[3])}</span>
    </button>`;
  };
  const groups = [
    ["need", rows.filter((r) => r.st === "blocked" || r.st === "new" || r.st === "full")],
    ["work", rows.filter((r) => r.st === "dig" || r.st === "widen")],
    ["off", rows.filter((r) => r.st === "off")],
  ];
  $("sitesList").innerHTML = rows.length
    ? `<p class="hintline">${_t("sites.tapHint")}</p>` + groups.filter(([, g]) => g.length).map(([k, g]) => `<h3>${_t("sites." + k)} <small>${g.length}</small></h3>` + g.map(row).join("")).join("")
    : `<p class="empty">${_t("sites.none")}</p>`;
  if (sitesAsk === "off" && !nOff) sitesAsk = "";
  const n = sitesAsk === "off" ? nOff : rows.length;
  $("sitesFoot").innerHTML = !rows.length ? ""
    : sitesAsk
      ? `<p class="pst warn">${_t(sitesAsk === "off" ? "sites.askOff" : "sites.askAll", { n })}</p>
        <div class="pbtns"><button type="button" class="pb" data-s="keep">${_t("cancel")}</button><button type="button" class="pb go" data-s="yes">${_t("sites.yes", { n })}</button></div>`
      : `<p class="hintline">${_t("sites.note")}</p>
        <div class="pbtns"><button type="button" class="pb" data-s="off" ${nOff ? "" : "disabled"}>${_t("sites.removeOff", { n: nOff })}</button><button type="button" class="pb" data-s="all">${_t("sites.removeAll", { n: rows.length })}</button></div>`;
}
$("sitesBtn").addEventListener("click", () => { sound.unlock(); if (sitesOpen) closeSites(); else openSites(); });
$("sitesClose").addEventListener("click", closeSites);
$("sitesList").addEventListener("click", (e) => {
  const b = e.target.closest(".srow");
  if (!b) return;
  sound.unlock();
  goToSite(Number(b.dataset.i));
});
$("sitesFoot").addEventListener("click", (e) => {
  const b = e.target.closest("[data-s]");
  if (!b || b.disabled) return;
  sound.unlock();
  const a = b.dataset.s;
  if (a === "off" || a === "all") sitesAsk = a;
  else if (a === "keep") sitesAsk = "";
  else if (a === "yes" && sitesAsk) {
    const ns = sim.removeAll(sitesAsk === "off");
    sitesAsk = "";
    for (const n of ns) quiet.add(n);
    // Those with dirt on their heaps go once the haulers have taken it.
    const w = sim.s.sites.filter((x) => quiet.has(x.n)).length;
    if (ns.length) { toast(_t(w ? "toast.removedWait" : "toast.removedMany", { n: ns.length, w })); sound.play("dump"); haptic(20); }
    writeSave();
    sitesButton();
    if (!listed().length) return closeSites();
  }
  renderSites(true);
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
function events() {
  for (const e of sim.events) {
    if (e.type === "cash") { income.push([sim.s.time, e.amount]); sound.play("coin"); }
    else if (e.type === "dump" && !e.hand) sound.play("dump");
    else if (e.type === "blast") { sound.play("boom"); haptic(60); }
    else if (e.type === "layer") toast(_t("toast.layer", { site: siteName(e.site), name: _t("layer." + e.layer), x: fmt(layerAt(sim.shapes[e.site].d).value) }));
    else if (e.type === "merge") toast(_t("toast.merge", { a: sim.s.sites[e.a].n, b: sim.s.sites[e.b].n }));
    else if (e.type === "done") { toast(_t("toast.done", { site: siteName(e.site), m: Math.floor(sim.shapes[e.site].d) })); sound.play("full"); }
    else if (e.type === "order") toast(_t("toast.order", { name: _t("layer." + sim.s.order.layer), x: sim.s.order.mult }));
    else if (e.type === "orderDone") { toast(_t("toast.orderDone", { name: _t("layer." + e.layer) })); sound.play("cash"); haptic(30); }
    else if (e.type === "land") { toast(_t("toast.land", { side: _t("side." + e.side) })); }
    else if (e.type === "removed" && quiet.delete(e.n)) continue;     // one of many removed at once: one toast said so
    else if (e.type === "removed") toast(_t(e.pit ? "toast.removed" : "toast.swallowed", { site: _t("site", { n: e.n }) }));
  }
}
/** A site that just ran into something: say so once. */
function watchBlocks() {
  const now = new Set();
  sim.s.sites.forEach((_, i) => {
    if (sim.s.sites[i].off || !sim.manned(i) || sim.next(i).mode === "widen") return;
    const b = sim.blocker(i);
    if (!b) return;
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
  if (job) {
    // Time away first: the mine stands still on screen (nothing reads the ground) until it has caught up.
    if (workAway(SLICE)) { last = 0; writeSave(); if (state === "menu") refreshMenu(); }
    else if ((saveT += dt) > 5) { saveT = 0; writeSave(); }
    return;
  }
  if (state === "play") readKeys(dt);
  for (let i = 0; i < speed; i++) {
    sim.tick(dt);
    events();
    if (ready) view.sync(sim, dt);
    sim.events.length = 0;
  }
  if (ready) { view.select(sim, mover ? { kind: mover.kind, i: mover.i } : sel); view.outlines(sim, save.outlines && outlineLook); view.draw(dt); labels(); }
  hud(dt);
  slowT -= dt;
  if (slowT <= 0) { slowT = 0.25; hints(); watchBlocks(); renderPanel(); sitesButton(); }
  renderShop();
  renderSites();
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
  if (s !== "play") { touches.clear(); drag = pinch = null; closeShop(); closeSites(); mover = null; choose(null); }
  nav.setBack(s === "play" ? () => setState("menu") : undefined, s === "play" ? _t("backToMenu") : undefined);
  if (s === "menu") refreshMenu();
  // Sites that bigger pits had swallowed in an old save were tidied up when it loaded: say so once.
  if (s === "play" && sim.swept) { toast(_t("toast.swept", { n: sim.swept })); sim.swept = 0; }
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
  box.innerHTML = `<button data-d="cash">+$</button><button data-d="speed">×1</button><button data-d="hour">+1h</button><button data-d="deep">+20 m</button>`;
  box.addEventListener("click", (e) => {
    const d = e.target.dataset.d;
    if (d === "cash") { sim.s.cash += Math.max(1000, sim.s.cash * 2); }
    if (d === "speed") { speed = speed === 1 ? 5 : speed === 5 ? 20 : 1; e.target.textContent = "×" + speed; }
    if (d === "hour") { const r = sim.advance(3600); toast("+1h: +$" + fmt(r.cash)); }
    // Dig the picked site (or the deepest) 20 m deeper at once, to see the deep ground.
    if (d === "deep") { const i = sel && sel.kind === "site" ? sel.i : sim.deepest(); if (i >= 0) { sim.digTo(i, sim.shapes[i].d + 20); toast(siteName(i) + ": " + metres(sim.shapes[i].d)); } }
    writeSave();
  });
}

// For the tests (tests/idle-miner/e2e.mjs) and the cover (scripts/idle-miner-cover.mjs).
window.IdleMiner = {
  get sim() { return sim; }, get state() { return state; }, get sel() { return sel; }, get mover() { return mover; },
  setState, view, writeSave, freeze() { frozen = true; }, toggleZoom, choose, openSites, goToSite,
  /** Where a world point is on the screen (CSS pixels), to tap it. */
  screen(x, z, y = 0) { return view.project(new THREE.Vector3(x, y, z)); },
};
setState("menu");
