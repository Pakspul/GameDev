// Freightown: the app shell. Touches (move, zoom and turn the map, draw with a tool, tap a building), the toolbar, the
// signs at the top, the panel of what you tapped, the cargo sheet, labels on the map, sounds, saving, the frame loop.
// The rules are in src/sim.js (numbers in src/config.js), the 3D view in src/render.js.
//
// Saves under "freightown.v1" in localStorage: the whole city (City.toJSON), and the switches. Cargo on the road goes
// back to where it came from in a save. The city stands still while the game is closed.
import { CONFIG as C, GOODS } from "./src/config.js";
import { City, GATE, LEVEL } from "./src/sim.js";
import { View } from "./src/render.js";
import { wx } from "./src/kit.js";
import { Sound } from "./src/audio.js";
import { Perf } from "./src/perf.js";

const _t = I18n.t, $ = (id) => document.getElementById(id), DEV = /[?&]dev(?!=0)/.test(location.search), KEY = "freightown.v1";
const fmt = (n) => { const a = Math.abs(n), s = n < 0 ? "-" : ""; return s + (a >= 1e6 ? (a / 1e6).toFixed(a >= 1e7 ? 1 : 2) + "M" : a >= 1e5 ? Math.round(a / 1e3) + "k" : String(Math.round(a)).replace(/\B(?=(\d{3})+$)/g, I18n.lang === "nl" ? "." : ",")); };
const brief = (n) => (Math.abs(n) < 1e4 ? fmt(n) : Math.round(n / 1e3) + "k");
const cash = (n) => (n < 0 ? "-$" : "$") + fmt(Math.abs(n));
const good = (g) => _t("good." + g), crate = (g) => `<i class="crate" style="--c:${C.goods[g].color}"></i>`;

// ---- Saving ---------------------------------------------------------------------------------------------------
const save = Object.assign({ city: null, sound: true, haptics: true, fps: false, seen: {} }, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })());
const newSeed = () => 1 + Math.floor(Math.random() * 1e6);
let city = null, frozen = false;
try { city = City.load(save.city); } catch (e) { console.warn("Freightown: the save couldn't be read", e); }
if (!city) city = new City(save.city ? newSeed() : 1);
function writeSave() { if (frozen) return; save.city = city.toJSON(); try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

const view = new View($("cv")), sound = new Sound(); sound.on = save.sound;
let ready = false;
view.load(new URL("models/town.glb", import.meta.url).href).then(() => { ready = true; view.build(city); }).catch((e) => { console.error(e); toast(_t("err.models"), true); });
const home = () => { view.target.set(wx(city.gate[0] + 4), 0, wx(city.gate[1] + 1)); view.dist = 150; view.az = 0.45; };
const resize = () => view.resize(innerWidth, innerHeight); addEventListener("resize", resize); resize(); home();
const haptic = (ms) => { if (save.haptics) Platform.haptic(ms); };

// ---- Tools ------------------------------------------------------------------------------------------------------
const ICON = {
  road: '<path d="M8 3L5 21M16 3l3 18M12 4v3M12 10.5v3M12 17v3"/>', zone: '<rect x="3.5" y="3.5" width="7" height="7" rx="1"/><rect x="13.5" y="3.5" width="7" height="7" rx="1"/><rect x="3.5" y="13.5" width="7" height="7" rx="1"/><path d="M13.5 17h7M17 13.5v7"/>',
  rail: '<path d="M8 3v18M16 3v18M5 6h14M5 12h14M5 18h14"/>', park: '<path d="M12 21v-7M12 14c-4 0-6-2.200-6-5s2.500-6 6-6 6 3.200 6 6-2 5-6 5zM12 11l-2.500-2.500M12 9l2-2"/>', cargo: '<path d="M3.500 7.500L12 3l8.500 4.500v9L12 21l-8.500-4.500zM3.500 7.500L12 12l8.500-4.500M12 12v9"/>',
  office: '<path d="M5 21V4.500h9V21M14 10h5v11M3 21h18M8 8.500h3M8 12.500h3M8 16.500h3"/>', metro: '<path d="M3 9h18M5.500 9v11M18.500 9v11M7 9V5.500C7 4.500 8 4 9 4h6c1 0 2 .500 2 1.500V9M9.500 6.500h5"/>',
  subway: '<path d="M4 20v-8a8 8 0 0 1 16 0v8M2 20h20M8.500 17v-5c0-1.500 1.500-2.500 3.500-2.500s3.500 1 3.500 2.500v5zM8.500 13.500h7"/>', mstop: '<circle cx="12" cy="12" r="9"/><path d="M8 16.500v-9l4 5.500 4-5.500v9"/>',
  civic: '<path d="M3 20h18M5 20v-9M19 20v-9M9.500 20v-9M14.500 20v-9M3.500 11L12 4.500l8.500 6.500z"/>', school: '<path d="M2.500 9.500L12 5l9.500 4.500L12 14zM6.500 11.500v5c1.500 1.500 3.500 2 5.500 2s4-.500 5.500-2v-5M21.500 9.500V15"/>', clinic: '<rect x="4" y="4" width="16" height="16" rx="2.500"/><path d="M12 8v8M8 12h8"/>',
  land: '<path d="M4 20V5M4 5.500l15-1.500v9L4 14.500"/>',
  clear: '<path d="M3 20h18M5 20l1.500-6M9 14.500L18.500 5l2 2L11 16.500l-4 .5zM15 8.500l2 2"/>', street: '<path d="M7 3v18M17 3v18M12 4v3M12 10.500v3M12 17v3"/>', avenue: '<path d="M4 3v18M20 3v18M11 3v18M13 3v18M7.500 5v3M7.500 13v3M16.500 5v3M16.500 13v3"/>',
  home: '<path d="M4 11.500L12 4.500l8 7M6.500 10v10h11V10M10.500 20v-5h3v5"/>', shop: '<path d="M4 9l1.500-5h13L20 9M4 9c0 3 4 3 4 0 0 3 4 3 4 0 0 3 4 3 4 0 0 3 4 3 4 0M5.500 12v8h13v-8M9 20v-4h4v4"/>', ind: '<path d="M3.500 20V10l5 3.500V10l5 3.500V10l3 2V4h3.500v16zM7 17h2M12 17h2"/>',
  raw: '<path d="M12 3l4.500 6h-3l4 5.500h-11l4-5.500h-3zM12 14.500V21M4 21h16"/>', station: '<rect x="6" y="3" width="12" height="13" rx="3"/><path d="M6 10h12M9.500 13h.01M14.500 13h.01M9 16l-3 5M15 16l3 5M7.500 19h9"/>', airport: '<path d="M12 3c1 0 1.500 1.500 1.500 3v3.500l7 4.500v2l-7-2v4l2 1.500V21L12 20l-3.500 1v-1.500l2-1.500v-4l-7 2v-2l7-4.500V6c0-1.500.5-3 1.500-3z"/>',
};
const svg = (n) => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[n]}</svg>`;
const GROUPS = { road: ["street", "avenue"], zone: ["home", "shop", "office", "ind", "raw"], rail: ["rail", "station", "airport"], metro: ["mstop", "metro", "subway"], civic: ["park", "school", "clinic"], clear: null, cargo: null };
const COLOR = { street: "#5d626b", avenue: "#5d626b", home: "#3fa336", shop: "#2b83cf", ind: "#d99a0b", raw: "#a5672f", park: "#3fa336", rail: "#7b5a3e", station: "#c9503f", airport: "#2f7fc4", clear: "#d63a2f", office: "#0f8d8d", mstop: "#1d64b0", metro: "#1d64b0", subway: "#34406b", school: "#d8691a", clinic: "#c93f7f" };
const costOf = (t) => (t === "street" ? C.roads[1].cost : t === "avenue" ? C.roads[2].cost : t === "rail" ? C.rail.cost : t === "metro" ? C.metro.up.cost : t === "subway" ? C.metro.down.cost : t === "clear" ? 0 : C.tools[t].cost);
const isLine = (t) => t === "street" || t === "avenue" || t === "rail" || t === "metro" || t === "subway";
let tool = null, tray = null, undoList = [];
$("bar").innerHTML = Object.keys(GROUPS).map((g) => `<button type="button" data-g="${g}">${svg(g)}<span>${_t(g === "clear" ? "tool.clear" : "group." + g)}</span></button>`).join("");
$("bar").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return; const g = b.dataset.g; sound.unlock(); sound.play("tick"); select(null);
  if (g === "cargo") { setTool(null); openCargo(true); return; }
  if (!GROUPS[g]) { setTool(tool === g ? null : g); return; }
  if (tray === g || (tool && GROUPS[g].includes(tool))) { setTool(null); return; }
  setTool(null); tray = g; showTray();
});
function showTray() {
  $("tray").hidden = !tray; drawBar(); if (!tray) return;
  $("tray").innerHTML = GROUPS[tray].map((t) => { const open = city.unlocked(t); return `<button type="button" data-t="${t}" style="--c:${open ? COLOR[t] : "#8a958e"}" aria-disabled="${!open}">${svg(t)}<span>${_t("tool." + t)}</span><small>${open ? (isLine(t) ? _t("aTile", { n: costOf(t) }) : cash(costOf(t))) : _t("locked", { n: C.unlock[t] })}</small></button>`; }).join("");
}
$("tray").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; if (b.getAttribute("aria-disabled") === "true") { sound.play("no"); return; } sound.play("tick"); setTool(b.dataset.t); });
function setTool(t) {
  tool = t; tray = null; draw = null; view.preview(null); $("tray").hidden = true; $("hand").hidden = !t; view.grid.visible = !!t;
  view.lay = t === "raw" ? "ground" : t === "subway" ? "metro" : lay;
  if (t) { undoList = []; $("undo").disabled = true; $("hand").style.setProperty("--c", COLOR[t]); $("handName").textContent = _t("tool." + t); $("handTip").textContent = _t("tip." + t + (t === "clear" && lay === "metro" ? ".under" : "")); handCost(null); }
  drawBar();
}
function handCost(p) { const e = $("handCost"); e.classList.toggle("bad", !!p && (p.cost > city.s.cash || !p.count)); e.textContent = p ? (p.count ? cash(p.cost) : _t("no." + p.why, C.unlock)) : tool === "clear" ? "" : isLine(tool) ? _t("aTile", { n: costOf(tool) }) : _t("each", { n: fmt(costOf(tool)) }); }
function drawBar() { for (const b of $("bar").children) { const g = b.dataset.g; b.classList.toggle("on", tray === g || tool === g || (!!GROUPS[g] && GROUPS[g].includes(tool))); b.classList.toggle("new", !!fresh[g]); } if (tray) delete fresh[tray]; }
const fresh = {};
$("handDone").addEventListener("click", () => { setTool(null); sound.play("tick"); });
$("undo").addEventListener("click", () => { const op = undoList.pop(); if (op) { city.undo(op); sound.play("clear"); } $("undo").disabled = !undoList.length; });

/** Carry out the plan under the finger. */
function apply(p) {
  if (!p.count) { toast(_t("no." + (p.why || "taken"), C.unlock), true); sound.play("no"); haptic(30); return; }
  if (p.cost > city.s.cash) { toast(_t("no.money"), true); sound.play("no"); haptic(30); return; }
  const op = city.build(p); if (!op) return;
  undoList.push(op); if (undoList.length > 20) undoList.shift(); $("undo").disabled = false;
  sound.play(p.line ? "road" : "zone"); haptic(12);
}

// ---- Touches ------------------------------------------------------------------------------------------------------
const touches = new Map(); let draw = null, move = null, two = null;
const el = $("touch");
el.addEventListener("pointerdown", (e) => {
  sound.unlock(); if (state !== "play") return; e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch (x) { /* a made-up pointer in a test */ }
  touches.set(e.pointerId, [e.clientX, e.clientY]);
  if (touches.size === 2) { draw = null; view.preview(null); if (tool) handCost(null); move = null; const [a, b] = [...touches.values()]; two = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), a: Math.atan2(b[1] - a[1], b[0] - a[0]), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; return; }
  if (touches.size > 2) return;
  const t = view.tile(e.clientX, e.clientY);
  if (tool && t && e.button === 0) { draw = { a: t, b: t, first: 0, cleared: 0 }; if (tool === "clear") wipe(t, t); else plan(); }
  else move = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, far: false, t: performance.now() };
});
el.addEventListener("pointermove", (e) => {
  const p = touches.get(e.pointerId);
  if (!p) return;
  const [ox, oy] = p; p[0] = e.clientX; p[1] = e.clientY;
  if (two && touches.size >= 2) {
    const [a, b] = [...touches.values()], d = Math.max(24, Math.hypot(a[0] - b[0], a[1] - b[1])), g = Math.atan2(b[1] - a[1], b[0] - a[0]), x = (a[0] + b[0]) / 2, y = (a[1] + b[1]) / 2;
    let turn = g - two.a; turn = Math.atan2(Math.sin(turn), Math.cos(turn)); view.pan(two.x, two.y, x, y); view.zoom(two.d / d, turn, x, y); two = { d, a: g, x, y }; return;
  }
  if (draw) {
    const t = view.tile(e.clientX, e.clientY); if (!t || (t[0] === draw.b[0] && t[1] === draw.b[1])) return;
    const from = draw.b; draw.b = t; sound.play("tick");
    if (tool === "clear") { wipe(from, t); return; }
    const dx = Math.abs(t[0] - draw.a[0]), dy = Math.abs(t[1] - draw.a[1]); if (dx + dy <= 2 || !dx || !dy) draw.first = dx >= dy ? 0 : 1;
    plan(); return;
  }
  if (move) { if (!move.far && Math.hypot(e.clientX - move.x0, e.clientY - move.y0) > 9) move.far = true; if (move.far) view.pan(ox, oy, e.clientX, e.clientY); }
});
const up = (e) => {
  if (!touches.delete(e.pointerId)) return;
  if (two) { if (touches.size < 2) { two = null; move = null; } return; }
  if (draw) { const p = draw.plan; draw = null; view.preview(null); if (p && e.type === "pointerup") apply(p); if (tool) handCost(null); return; }
  if (move && !move.far && e.type === "pointerup") tap(e.clientX, e.clientY);
  move = null;
};
el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up);
el.addEventListener("wheel", (e) => { e.preventDefault(); if (state === "play") view.zoom(Math.exp(e.deltaY * 0.0012), 0, e.clientX, e.clientY); }, { passive: false });
el.addEventListener("contextmenu", (e) => e.preventDefault());
const keys = new Set(); addEventListener("keydown", (e) => { if (state !== "play" || e.ctrlKey || e.metaKey) return; keys.add(e.key.toLowerCase()); if (e.key === "Escape") { if (!$("cargo").hidden) openCargo(false); else if (tool || tray) setTool(null); else select(null); } if (e.key === " " && e.target === document.body) { e.preventDefault(); setSpeed(speed ? 0 : 1); } }); addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase())); addEventListener("blur", () => keys.clear());
function readKeys(dt) { const s = view.dist * dt * 0.8, k = (a, b) => (keys.has(a) || keys.has(b) ? 1 : 0), x = k("d", "arrowright") - k("a", "arrowleft"), z = k("s", "arrowdown") - k("w", "arrowup"); if (x || z) { view.goal = null; view.target.x += (x * Math.cos(view.az) + z * Math.sin(view.az)) * s; view.target.z += (z * Math.cos(view.az) - x * Math.sin(view.az)) * s; } const q = k("e", "e") - k("q", "q"); if (q) view.az += q * dt * 1.4; }
function plan() { draw.plan = city.plan(tool, draw.a, draw.b, draw.first); view.preview(draw.plan, draw.plan.cost <= city.s.cash); handCost(draw.plan); }
function wipe(a, b) { for (const [x, y] of city.line(a, b)) { const back = city.clear(x, y, view.lay === "metro"); if (back >= 0) { sound.play("clear"); haptic(15); $("handCost").textContent = "+" + cash(draw.cleared = (draw.cleared || 0) + back); } } }
function tap(x, y) {
  if (tray) { tray = null; showTray(); } const l = ready && view.lotAt(x, y), t = view.tile(x, y); select(l || null);
  if (l) { sound.play("tick"); show(l); } else if (t && !city.owned(...t)) { sound.play("tick"); offer(...t); }
}
/** Moves the map when the panel would cover what you tapped. */
function show(l) { const s = view.project(wx(l.x + l.s / 2 - 0.5), 0, wx(l.y + l.s / 2 - 0.5)), r = $("panel").getBoundingClientRect(); if (!s || r.left > s[0]) return; const over = s[1] - (r.top - 50); if (over > 0) { const from = view.ground(s[0], Math.min(s[1], innerHeight - 2)), to = view.ground(s[0], Math.min(s[1], innerHeight - 2) - over); if (from && to) view.goal = { x: view.target.x + from[0] - to[0], z: view.target.z + from[1] - to[1], dist: view.dist }; } }

/** Changes a sheet to new HTML while keeping the elements that are there: a button must not vanish under a finger. */
function morph(el, html) {
  if (el.dataset.html === html) return; el.dataset.html = html;
  const t = document.createElement("template"); t.innerHTML = html;
  const sync = (a, b) => {
    while (a.childNodes.length > b.childNodes.length) a.lastChild.remove();
    [...b.childNodes].forEach((n, i) => {
      const o = a.childNodes[i]; if (!o) { a.append(n.cloneNode(true)); return; }
      if (o.nodeName !== n.nodeName) { o.replaceWith(n.cloneNode(true)); return; }
      if (n.nodeType === 3) { if (o.data !== n.data) o.data = n.data; return; }
      for (const { name, value } of n.attributes) if (o.getAttribute(name) !== value) o.setAttribute(name, value);
      for (const { name } of [...o.attributes]) if (!n.hasAttribute(name)) o.removeAttribute(name);
      sync(o, n);
    });
  };
  sync(el, t.content);
}

// ---- The panel: what you tapped ---------------------------------------------------------------------------------------
let sel = 0, lot4sale = null;
function select(l) { sel = l ? l.id : 0; lot4sale = null; view.select(l); $("panel").hidden = !l; if (l) { if (tray) { tray = null; showTray(); } renderPanel(); } }
const row = (name, val, extra = "") => `<div>${extra}<span>${name}</span><b>${val}</b></div>`;
const stock = (g, n, cap, word) => `<div>${crate(g)}<span>${good(g)}</span><i class="fill" style="--c:${C.goods[g].color};--p:${Math.min(100, n / cap * 100)}%"></i><b>${Math.floor(n)}</b> ${word}</div>`;
const listGoods = (o) => Object.keys(o).filter((g) => o[g] > 0).map((g) => good(g).toLowerCase()).join(" + ");
/** Land that isn't yours yet: what's in the ground, and what it costs. */
function offer(x, y) { const p = city.parcel(x, y); lot4sale = [p.x, p.y]; view.select({ x: p.x, y: p.y, s: C.parcel }); $("panel").hidden = false; renderOffer(); }
function renderOffer() {
  const p = city.parcel(...lot4sale), early = !city.s.all && city.s.peak < C.land.from, no = early ? _t("land.early", { n: C.land.from }) : !p.open ? _t("land.far") : p.price > city.s.cash ? _t("no.money") : "";
  if (p.owned) { select(null); return; }
  const list = Object.keys(C.ground).filter((g) => p.ground[g] > 3).sort((a, b) => p.ground[b] - p.ground[a]).map((g) => { const n = p.ground[g], k = C.ground[g].good; return `<div>${crate(k)}<span>${_t("ground." + g)}</span><b>${_t(n > 90 ? "land.lots" : n > 35 ? "land.good" : "land.some")}</b></div>`; }).join("");
  morph($("panel"), `<button type="button" class="x" data-a="close" aria-label="${_t("close")}">✕</button><h2>${_t("land.title")}</h2><p class="st">${_t("land.text", { n: C.parcel })}</p><div class="rows">${list || `<div><span>${_t("land.none")}</span></div>`}${p.ground.water > 20 ? `<div><span>${_t("land.water")}</span></div>` : ""}</div>${no ? `<p class="st warn">${no}</p>` : ""}<button type="button" class="act buy" data-a="buy"${no ? " disabled" : ""}>${_t("land.buy", { n: fmt(p.price) })}</button>`);
}
/** One line on how a place is doing: [text, is it a problem]. */
function status(l) {
  if (l.zone === "depot") return ["", false]; if (l.zone === "park") return [_t("park.text", { n: C.park.reach }), false];
  if (l.zone === "mstop") {
    if (l.want && !l.on) return [_t("st.noRoad"), true]; if (l.want) return [_t("st.builders", { g: listGoods(l.want) }), false]; if (l.built < 1) return [_t("st.building"), false];
    const i = l.y * C.size + l.x; if (!city.tube[i] && !city.tube[i + LEVEL]) return [_t("st.noMetro"), true]; if (!l.lines.length) return [_t("st.oneMetro"), true];
    return [_t(l.lines.length > 1 ? "st.change" : "st.metro", { n: C.metro.reach }), false];
  }
  if (!l.on) return [_t("st.noRoad"), true];
  if (l.want) return [_t("st.builders", { g: listGoods(l.want) }), false];
  if (!l.k) return [_t(l.zone === "home" ? "st.waitHome" : l.zone === "shop" ? "st.waitShop" : l.zone === "office" ? "st.waitOffice" : "st.building"), false];
  if (l.built < 1) return [_t("st.building"), false];
  if (l.zone === "raw" || l.zone === "ind") return l.full ? [_t("st.full"), true] : l.short ? [_t("st.short", { g: good(l.short).toLowerCase() }), true] : city.staff < 0.9 ? [_t("st.slow", { n: Math.round(city.staff * 100) }), true] : [_t("st.work"), false];
  if (l.zone === "station") { if (!l.net) return [_t("st.noRail"), true]; let n = l.net === city.gateNet ? 1 : 0; for (const o of city.lots.values()) if (o !== l && o.zone === "station" && o.net === l.net) n++; return n ? [_t("st.rail", { n, t: city.trains.filter((t) => city.stopNet(t.to ?? t.at) === l.net).length }), false] : [_t("st.oneStop"), true]; }
  if (l.zone === "school" || l.zone === "clinic") return [_t(l.zone + ".text", { n: C[l.zone].reach }), false];
  if (l.zone === "office") return l.sup > 0.6 ? [_t("st.work"), false] : [_t("st.bare", { g: C.office.uses[l.lv].filter((g) => !(l.inp[g] >= 1)).map((g) => good(g).toLowerCase()).join(" + ") || "…" }), true];
  if (l.zone === "airport") return [_t(l.plane ? "st.plane" : "st.noPlane"), false];
  if (l.zone === "shop") return city.sum(l.inp) >= 1 ? [_t("st.shop"), false] : [_t("st.empty"), true];
  return ["", false];
}
function renderPanel() {
  const l = city.lots.get(sel); if (!l) { select(null); return; }
  const [text, warn] = status(l), name = !l.k && l.zone !== "depot" ? _t("zoned." + l.zone) : l.zone === "home" || l.zone === "shop" || l.zone === "office" ? _t("kind." + l.zone + l.lv) : _t("kind." + (l.zone === "depot" ? "depot" : l.k));
  let h = `<button type="button" class="x" data-a="close" aria-label="${_t("close")}">✕</button><h2>${name}</h2><p class="st${warn ? " warn" : ""}">${text}</p>`, r = "";
  if (l.zone === "raw" && l.k) { const g = C.ground[l.ground].good; r += stock(g, l.out[g] || 0, C.raw.cap, _t("row.ready")) + row(_t("row.trucks"), `${l.busy} / ${C.raw.trucks}`) + row(_t("row.made"), l.made); }
  if (l.zone === "ind" && l.recipe) { const c = C.recipes[l.recipe]; for (const g in c.in) r += stock(g, l.inp[g] || 0, C.factory.cap, _t("row.in")); r += stock(c.out, l.out[c.out] || 0, C.factory.cap, _t("row.ready")) + row(_t("row.trucks"), `${l.busy} / ${C.factory.trucks}`) + row(_t("row.made"), l.made); }
  if (l.zone === "home" && l.k) {
    r += row(_t("row.people"), `${Math.round(l.people)} / ${C.home.cap[l.lv]}`) + row(_t("row.happy"), Math.round(l.happy));
    let w = ""; if (l.why) for (const [k, v] of [["base", C.happy.base], ["parks", l.why.parks], ["food", city.why.food], ["furniture", city.why.furniture], ["electronics", city.why.electronics], ["cars", city.why.cars], ["metro", l.why.metro], ["school", l.why.school], ["clinic", l.why.clinic], ["pollution", l.why.pollution], ["jam", l.why.jam], ["noWork", city.why.noWork], ["big", city.why.big]]) if (Math.abs(v) >= 0.5) w += `<div><span>${_t("why." + k)}</span><b class="${v < 0 ? "dn" : "up"}">${v > 0 ? "+" : ""}${Math.round(v)}</b></div>`;
    if (w) r += `<section class="why">${w}</section>`;
    if (l.lv < 3 && !l.want) r += `<div><span>${_t(l.lv === 1 && !city.block(l) ? "why.next.square" : l.lv < 2 ? "why.next" : l.near && l.near.length ? "why.sky" : "why.sky.metro", { n: C.home.happy[l.lv + 1], g: listGoods(C.home.needs[l.lv + 1]), p: fmt(C.home.pop[l.lv + 1]) })}</span></div>`;
  }
  if (l.zone === "office" && l.k) {
    r += row(_t("row.jobs"), C.office.jobs[l.lv]); for (const g of C.office.uses[l.lv]) r += stock(g, l.inp[g] || 0, C.office.cap[l.lv], _t("row.in"));
    if (l.lv < 3 && !l.want) r += `<div><span>${_t(l.lv === 1 && !city.block(l) ? "why.office.square" : l.lv < 2 ? "why.office" : l.near && l.near.length ? "why.office" : "why.office.metro", { g: listGoods(C.office.needs[l.lv + 1]), p: fmt(C.office.pop[l.lv + 1]) })}</span></div>`;
  }
  if (l.zone === "mstop" && l.built >= 1) {
    for (const id of l.lines) { const n = city.lineOf.get(id); if (n) r += `<div><i class="line" style="--c:${C.metro.colors[n.color]}"></i><span>${_t("row.line", { n: n.stops.length, t: n.trains.length })}</span><b>${n.down ? _t(n.down === n.tiles.length ? "row.down" : "row.both") : _t("row.up")}</b></div>`; }
    r += row(_t("row.queue"), (l.q || []).reduce((a, q) => a + q.n, 0)) + row(_t("row.riders"), fmt(l.made));
  }
  if ((l.zone === "school" || l.zone === "clinic") && l.built >= 1) r += row(_t("row.homes"), l.on ? [...city.lots.values()].filter((h) => h.zone === "home" && h.k && Math.hypot(h.x - l.x - 0.5, h.y - l.y - 0.5) < C[l.zone].reach + 1).length : 0);
  if (l.zone === "shop" && l.k) { for (const g of C.shop.sells[l.lv]) r += stock(g, l.inp[g] || 0, C.shop.cap[l.lv], _t("row.shelf")); r += row(_t("row.sold"), l.made); }
  if (l.zone === "station" && l.k) { const w = {}; for (const q of l.wait) w[q.g] = (w[q.g] || 0) + q.n; for (const g in l.out) if (l.out[g]) w[g] = (w[g] || 0) + l.out[g]; r += row(_t("row.waiting"), Math.round(city.sum(w))); for (const g in w) if (w[g] >= 1) r += stock(g, w[g], C.station.cap, ""); r += row(_t("row.trucks"), `${l.busy} / ${C.station.trucks}`); }
  if (l.zone === "airport" && l.k) for (const g in C.airport.takes) r += stock(g, l.inp[g] || 0, C.airport.cap / 2, _t("row.board"));
  if (l.zone === "depot") { r += `<div><span>${_t("row.prices")}</span></div>`; for (const g of GOODS) if (city.stat[g].made > 0.05 || (city.s.counts["sold." + g] || 0) > 0) { const p = city.exportPrice(g), k = p / C.goods[g].price; r += `<div>${crate(g)}<span>${good(g)}</span><b class="${k < 0.75 ? "dn" : ""}">${cash(p)}</b></div>`; } }
  h += `<div class="rows">${r}</div>`;
  if (l.zone === "ind") h += `<div>${_t("row.makes")}</div><div class="chips">${Object.keys(C.recipes).filter((q) => city.unlocked(q)).map((q) => `<button type="button" data-r="${q}" aria-pressed="${q === l.recipe}">${crate(q)} ${good(q)}</button>`).join("")}</div>`;
  if (l.zone !== "depot") h += `<button type="button" class="act" data-a="clear">${_t("clearIt", { n: fmt(city.value(l)) })}</button>`;
  morph($("panel"), h);
}
$("panel").addEventListener("click", (e) => {
  const b = e.target.closest("button"), l = city.lots.get(sel); if (!b) return;
  if (lot4sale) {
    if (b.dataset.a === "buy" && city.buyLand(city.parcel(...lot4sale).k)) { sound.play("goal"); haptic(40); toast(_t("land.bought")); undoList = []; select(null); } else if (b.dataset.a === "close") select(null);
    return;
  }
  if (!l) return;
  if (b.dataset.a === "close") select(null);
  else if (b.dataset.a === "clear") { city.clear(l.x, l.y); sound.play("clear"); select(null); }
  else if (b.dataset.r) { city.setRecipe(l, b.dataset.r); sound.play("built"); renderPanel(); }
});

// ---- The cargo sheet: made, used up, and what it pays --------------------------------------------------------------------
const USE = { work: "#6b7280", shop: "#2b83cf", build: "#ffb000", out: "#0b6b4b" };
function openCargo(on) { $("cargo").hidden = !on; if (on) { renderCargo(); $("cargoClose").focus(); } }
function renderCargo() {
  const per = (v) => city.perMin(v), n1 = (v) => (v < 9.95 ? v.toFixed(1) : String(Math.round(v))); let top = 4, h = `<p>${_t("cargo.lead")}</p>`;
  const list = GOODS.filter((g) => city.stat[g].made > 0.05 || (city.s.counts["sold." + g] || 0) > 0 || (city.s.counts["made." + g] || 0) > 0);
  for (const g of list) top = Math.max(top, per(city.stat[g].made), per(city.stat[g].used));
  if (!list.length) h += `<p>${_t("cargo.none")}</p>`;
  for (const g of list) {
    const s = city.stat[g], use = { work: Math.max(0, s.used - s.shop - s.build - s.out), shop: s.shop, build: s.build, out: s.out }, w = (v) => (per(v) / top * 100).toFixed(1) + "%", on = !city.s.noExport[g];
    h += `<div class="flow">${crate(g)}<b>${good(g)}</b><span class="p">${_t("cargo.price", { n: fmt(city.exportPrice(g)) })}</span><div class="bars"><div class="bar"><i style="width:${w(s.made)};background:${C.goods[g].color}"></i></div><div class="bar">${Object.keys(use).map((k) => `<i style="width:${w(use[k])};background:${USE[k]}"></i>`).join("")}</div></div><small>${[`${n1(per(s.made))} ${_t("cargo.made")}`, ...Object.keys(use).filter((k) => per(use[k]) >= 0.05).map((k) => `<span style="color:${k === "build" ? "#8a5f00" : USE[k]};font-weight:600">${n1(per(use[k]))} ${_t("cargo." + k)}</span>`)].join(" · ")}</small><button type="button" data-g="${g}" aria-pressed="${on}">${_t("cargo.export")}</button></div>`;
  }
  h += `<h3>${_t("money.title")}</h3><div class="rows">` + ["tax", "shop", "build", "export", "office", "metro", "upkeep"].filter((k) => city.money[k] || (k !== "office" && k !== "metro")).map((k) => { const v = per(city.money[k]); return `<div><span>${_t("money." + k)}</span><b class="${v < -0.5 ? "dn" : ""}">${cash(v)}</b></div>`; }).join("") + "</div>";
  morph($("cargoBody"), h);
}
$("cargoClose").addEventListener("click", () => openCargo(false));
$("cargo").addEventListener("click", (e) => { if (e.target.id === "cargo") openCargo(false); const b = e.target.closest("[data-g]"); if (b) { const g = b.dataset.g; if (city.s.noExport[g]) delete city.s.noExport[g]; else city.s.noExport[g] = true; renderCargo(); } });

// ---- Signs at the top, demand, speed, layers ---------------------------------------------------------------------------------
let speed = 1, lay = null;
const LAYS = [null, "traffic", "happy", "metro", "ground"];
function setSpeed(s) { speed = s; $("speed").textContent = s === 0 ? "❚❚" : s === 1 ? "▶" : "▶▶"; $("speed").classList.toggle("on", s !== 1); }
$("speed").addEventListener("click", () => { setSpeed(speed === 1 ? 3 : speed === 3 ? 0 : 1); sound.play("tick"); });
$("layers").addEventListener("click", () => { lay = LAYS[(LAYS.indexOf(lay) + 1) % LAYS.length]; if (tool !== "raw" && tool !== "subway") view.lay = lay; if (tool === "clear") $("handTip").textContent = _t("tip.clear" + (lay === "metro" ? ".under" : "")); $("layers").classList.toggle("on", !!lay); toast(_t("lay." + (lay || "off")), false, true); sound.play("tick"); });
$("demand").innerHTML = [["home", "h", "#7be06a"], ["shop", "s", "#7cc4ff"], ["work", "w", "#ffc629"]].map(([k, b, c]) => `<div title="${_t("bar." + k)}" style="--c:${c}"><span id="d-${k}"></span>${_t("bar." + b)}</div>`).join("");
let shown = city.s.cash;
function hud(dt) {
  shown += (city.s.cash - shown) * Math.min(1, dt * 9); if (Math.abs(city.s.cash - shown) < 1) shown = city.s.cash;
  $("cash").textContent = cash(shown); $("cash").style.color = city.s.cash < 0 ? "#ffc9b8" : "";
}
function hudSlow() {
  const net = Object.values(city.money).reduce((a, b) => a + city.perMin(b), 0); $("rate").textContent = (net > -0.5 ? "+" : "") + _t("perMin", { n: brief(net > -0.5 ? Math.max(0, net) : net) }); $("rate").classList.toggle("neg", net < -1);
  $("pop").textContent = fmt(city.pop); $("titleName").textContent = _t("title." + city.s.title);
  for (const k of ["home", "shop", "work"]) $("d-" + k).style.setProperty("--v", Math.round(city.demand[k] * 100) + "%");
  const g = city.goalAt(), b = $("goal"); b.style.setProperty("--p", g ? Math.round(g.now / g.need * 100) + "%" : "100%");
  $("goalText").textContent = g ? _t("goal." + g.id) : _t("goal.all"); $("goalNum").textContent = g ? `${g.now}/${g.need}` : ""; $("goalHow").textContent = g ? _t("goal." + g.id + ".how") : "";
  // The first steps get an arrow on the map.
  let at = null; if (g && g.id === "road") { let x = city.gate[0]; while (city.road[city.gate[1] * C.size + x + 1]) x++; at = [x, city.gate[1]]; } else if (g && g.id === "raw") at = spot();
  view.arrow.visible = !!at && !draw; if (at) { view.arrow.position.x = wx(at[0]); view.arrow.position.z = wx(at[1]); }
}
/** The nearest forest or soil to the depot, for the arrow. */
let spotAt = null;
function spot() { if (spotAt && spotAt.c === city) return spotAt.p; let best = null, top = 1e9; for (let y = 2; y < C.size - 3; y++) for (let x = 2; x < C.size - 3; x++) { if (!city.owned(x, y)) continue; const g = city.groundUnder(x, y); if (!g || g.tiles < 4 || (g.type !== "forest" && g.type !== "fertile") || !city.groundUnder(x + 1, y + 1)?.tiles || city.groundUnder(x + 1, y + 1).tiles < 4) continue; const d = Math.hypot(x - city.gate[0] - 4, y - city.gate[1]); if (d < top) { top = d; best = [x, y]; } } spotAt = { c: city, p: best }; return best; }
$("goal").addEventListener("click", () => { $("goal").classList.toggle("open"); sound.play("tick"); });

let toastT = 0; const queue = [];
/** now: say it at once, in place of what's on the screen (what a tap asks for), not after it. */
function toast(text, bad = false, now = bad) { queue.length = Math.min(queue.length, 3); if (toastT && !now) { queue.push(text); return; } const e = $("toast"); e.textContent = text; e.classList.toggle("bad", bad); e.classList.add("on"); clearTimeout(toastT); toastT = setTimeout(() => { e.classList.remove("on"); toastT = 0; if (queue.length) setTimeout(() => toast(queue.shift()), 160); }, bad ? 1700 : 2300); }

// ---- Labels on the map: money where cargo is used up, and what a place is short of ---------------------------------------------
const pops = [], needs = new Map();
function pop(e) {
  const at = e.lot === GATE ? [city.railEnd[0], city.railEnd[1], 1] : (() => { const l = city.lots.get(e.lot); return l && [l.x, l.y, l.s]; })(); if (!at || pops.length > 14 || view.dist > 175) return;
  const same = pops.find((p) => p.lot === e.lot && p.t < 0.5); if (same) { same.amount += e.amount; same.el.lastChild.textContent = "+" + cash(same.amount); return; }
  const el = document.createElement("div"); el.className = "pop"; el.innerHTML = `${e.g ? crate(e.g) : ""}<span>+${cash(e.amount)}</span>`; $("labels").append(el); pops.push({ el, lot: e.lot, amount: e.amount, t: 0, x: wx(at[0] + at[2] / 2 - 0.5), z: wx(at[1] + at[2] / 2 - 0.5) });
}
function labels(dt) {
  for (const p of pops) { p.t += dt; const s = view.project(p.x, 4 + p.t * 3.4, p.z); if (!s || p.t > 1.5) { p.el.remove(); p.dead = true; continue; } p.el.style.transform = `translate(${s[0].toFixed(1)}px,${s[1].toFixed(1)}px) translate(-50%,-50%)`; p.el.style.opacity = Math.min(1, (1.5 - p.t) * 2.5); }
  for (let i = pops.length; i--;) if (pops[i].dead) pops.splice(i, 1);
  for (const n of needs.values()) { const s = view.project(n.x, n.h, n.z); n.el.hidden = !s; if (s) n.el.style.transform = `translate(${s[0].toFixed(1)}px,${s[1].toFixed(1)}px)`; }
}
function findNeeds() {
  const want = new Map();
  if (view.dist < 150) { const list = []; for (const l of city.lots.values()) { let k = null; if (l.zone === "depot" || l.zone === "park") continue; if (l.zone === "mstop" ? l.want && !l.on : !l.on) k = "road"; else if (l.want) k = "want:" + Object.keys(l.want).find((g) => l.want[g] > 0); else if (l.zone === "ind" && l.built >= 1 && l.short && (l.dry = (l.dry || 0) + 1) > 8) k = "short:" + l.short; else if ((l.zone === "raw" || l.zone === "ind") && l.full) k = "full"; else if (l.zone === "station" && !l.net) k = "rail"; if (!l.short) l.dry = 0; if (k) list.push([l, k, Math.hypot(wx(l.x) - view.target.x, wx(l.y) - view.target.z)]); } list.sort((a, b) => a[2] - b[2]); for (const [l, k] of list.slice(0, 22)) want.set(l.id, [l, k]); }
  for (const [id, n] of needs) { const w = want.get(id); if (!w || w[1] !== n.k) { n.el.remove(); needs.delete(id); } }
  for (const [id, [l, k]] of want) if (!needs.has(id)) { const el = document.createElement("div"), g = k.split(":")[1]; el.className = "need" + (k.startsWith("want") ? " builder" : ""); el.innerHTML = g ? crate(g) : k === "road" ? svg("street") : k === "rail" ? svg("rail") : "!"; $("labels").append(el); needs.set(id, { el, k, x: wx(l.x + l.s / 2 - 0.5), z: wx(l.y + l.s / 2 - 0.5), h: l.lv > 1 ? 9 : l.s > 1 ? 4.4 : l.k ? 3.2 : 0.4 }); }
}
function events() {
  for (const e of city.events) {
    if (e.type === "sale") { pop(e); sound.play(e.by === "air" ? "plane" : "coin"); }
    else if (e.type === "built") sound.play("built"); else if (e.type === "level") sound.play("level"); else if (e.type === "train") sound.play("train");
    else if (e.type === "goal") { toast(_t("toast.goal", { n: fmt(e.pay) })); sound.play("goal"); haptic(40); }
    else if (e.type === "title") toast(_t("toast.title", { a: _t("title." + (e.n - 1)).toLowerCase(), b: _t("title." + e.n).toLowerCase() }).replace(/^./, (c) => c.toUpperCase()));
    else if (e.type === "unlock" && e.id !== "steel" && e.id !== "plastic" && e.id !== "station" && e.id !== "concrete" && e.id !== "glass" && e.id !== "mstop") { toast(_t("toast.unlock", { n: _t("unlock." + e.id) })); const g = { park: "civic", school: "civic", clinic: "civic", avenue: "road", rail: "rail", airport: "rail", metro: "metro", subway: "metro", land: "none" }[e.id] || "zone"; fresh[g] = true; drawBar(); }
  }
  city.events.length = 0;
}

// ---- The frame loop ---------------------------------------------------------------------------------------------------------------
const perf = new Perf(_t, () => [[_t("perf.vehicles"), city.veh.length]]); if (save.fps || /[?&]fps/.test(location.search)) perf.show(true);
let state = "menu", raf = 0, last = 0, saveT = 0, slowT = 0, slower = 0;
function frame(now) {
  raf = requestAnimationFrame(frame);
  if (state === "menu" && last && now - last < 32) return;                  // the menu needs no 60 frames a second
  const real = last ? (now - last) / 1000 : 1 / 60, dt = Math.min(0.1, real), t0 = performance.now(); last = now;
  if (state === "play") {
    readKeys(dt); let left = dt * speed; while (left > 0.0001) { const s = Math.min(0.05, left); city.step(s); left -= s; }
    events(); hud(dt); if ((slowT -= dt) <= 0) { slowT = 0.3; hudSlow(); findNeeds(); if (sel) renderPanel(); else if (lot4sale) renderOffer(); if (!$("cargo").hidden) renderCargo(); }
    if (sel) view.select(city.lots.get(sel)); if ((saveT += dt) > 6) { saveT = 0; writeSave(); }
    // A phone that can't keep up gets fewer pixels rather than fewer frames.
    slower = slower * 0.97 + (real > 0.036 ? 0.03 : 0); if (slower > 0.8 && view.quality > 0.5 && ready) { view.quality -= 0.2; slower = 0; resize(); }
  } else view.az += Math.cos(now / 9000) * dt * 0.012;
  const t1 = performance.now(); if (ready) view.draw(dt, state === "play" ? speed : 0.0001); if (state === "play") labels(dt);
  if (ready) perf.frame(now, real * 1000, t1 - t0, performance.now() - t1, view.r, view.quality);
}
document.addEventListener("visibilitychange", () => { if (document.hidden) { if (state === "play") writeSave(); cancelAnimationFrame(raf); raf = 0; } else if (!raf) { last = 0; raf = requestAnimationFrame(frame); } });
addEventListener("pagehide", () => { if (state === "play") writeSave(); });

// ---- Menu, play, nav ----------------------------------------------------------------------------------------------------------------
function setState(s) {
  if (state === "play" && s === "menu") writeSave();
  state = s; document.body.className = "state-" + s; touches.clear(); draw = move = two = null; setTool(null); select(null); openCargo(false); $("menu").hidden = s !== "menu"; view.arrow.visible = false; view.lift(s === "menu" ? 0.24 : 0);
  nav.setBack(s === "play" ? () => setState("menu") : undefined, s === "play" ? _t("backToMenu") : undefined);
  if (s === "menu") lobby(); else { hudSlow(); $("goal").classList.toggle("open", city.s.goal < 3); }
}
/** The demo city (demo.html): a whole town on free roads to look round and build in. It never saves, and leaves this city alone. */
function demoCard() { const a = document.createElement("a"); a.id = "demo"; a.className = "demo"; a.href = "demo.html"; a.innerHTML = `<b>${_t("demo.card")}</b><span>${_t("demo.card.text")}</span>`; return a; }
function lobby() {
  const started = city.lots.size > 1 || city.s.time > 30, f = [...city.lots.values()].filter((l) => l.zone === "ind").length;
  $("lobby").replaceChildren(GameLobby.play({ eyebrow: _t("lobby.eyebrow"), title: started ? _t("title." + city.s.title) : _t("lobby.new"), text: started ? _t("lobby.text", { n: fmt(city.pop), f, t: city.veh.filter((v) => v.kind === "truck").length }) : _t("lobby.first"), action: { label: _t(started ? "resume" : "play"), onClick: () => { sound.unlock(); setState("play"); } }, stats: started ? [[cash(city.s.cash), _t("lobby.cash")], [fmt(city.pop), _t("lobby.pop")]] : [] }), demoCard());
}
const howTo = [1, 2, 3, 4, 7, 5, 8, 6].map((n) => `<li>${_t("how." + n)}</li>`).join(""); $("howList").innerHTML = howTo;
function newCity(seed) { city = new City(seed); select(null); undoList = []; for (const n of needs.values()) n.el.remove(); needs.clear(); shown = city.s.cash; if (ready) view.build(city); home(); }
const nav = GameNav.create({
  title: "Freightown",
  items: () => [
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "timer", label: _t("perf"), checked: perf.on, onToggle(on) { save.fps = on; perf.show(on); writeSave(); } },
    { icon: "help", label: _t("how"), html: `<ul class="howto">${howTo}</ul>` },
    state === "menu" && GameNav.language(),
    { icon: "restart", label: _t("newMap"), onSelect() { if (confirm(_t("newMap.ask"))) { newCity(newSeed()); writeSave(); setState("play"); } } },
  ],
});
document.body.append(GameNav.bar(nav));

// ---- ?dev: money, everything open, a fast clock, and a city built by the autoplayer -------------------------------------------------------
if (DEV) {
  $("dev").hidden = false; $("dev").innerHTML = '<button data-d="cash">+$50k</button><button data-d="open">unlock</button><button data-d="fast">×12</button><button data-d="bot">bot +5 min</button><button data-d="night">+¼ day</button><button data-d="land">all land</button>'; let bot = null;
  $("dev").addEventListener("click", async (e) => {
    const d = e.target.dataset.d;
    if (d === "cash") city.s.cash += 50000; if (d === "open") city.s.all = true; if (d === "fast") speed = speed === 12 ? 1 : 12; if (d === "night") view.clock += 0.25; if (d === "land") { city.land.fill(1); city.netVer++; }
    if (d === "bot") { const { Bot } = await import("./src/bot.js"); if (!bot || bot.c !== city) bot = new Bot(city); bot.run(300); writeSave(); }
  });
}
// For the tests (tests/freightown/e2e.mjs) and the cover (scripts/freightown-cover.mjs).
window.Freightown = { get city() { return city; }, get state() { return state; }, get tool() { return tool; }, get ready() { return ready; }, get sel() { return sel; }, view, setState, setTool, setSpeed, newCity, writeSave, freeze() { frozen = true; }, screen: (x, y, h = 0) => view.project(wx(x), h, wx(y)) };
setState("menu"); raf = requestAnimationFrame(frame);
