// Freightown: the app. Touches (one finger draws with a tool, two move, zoom and turn the map, a tap opens what's there), the
// toolbar, the signs at the top, the panel of what you tapped, the cargo sheet, labels on the map, sounds, saving, the frame
// loop. What it plays is a Town (src/town.js): your own city, where everything costs money and people decide what grows
// (City, src/city.js), or the finished big city from the menu, where everything is free (src/bigcity.js). `town.free` tells
// them apart. Every number is in src/config.js, the 3D view in src/view.js.
//
// Saves under "freightown.v1" in localStorage: your city (City.toJSON), and the switches. Cargo on the road goes back to where
// it came from in a save. The city stands still while the game is closed. The big city is never saved.
import { CONFIG as C, GOODS, LEVELS } from "./src/config.js";
import { City, DIGS } from "./src/city.js";
import { LOTS, RECIPES, HEAP, SIZE } from "./src/town.js";
import { SHIP } from "./src/ships.js";
import { KINDS, TRAMS, HIGH, levelOf, slopeOf } from "./src/net.js";
import { View } from "./src/view.js";
import { Sound } from "./src/audio.js";
import { Perf } from "./src/perf.js";

const _t = I18n.t, $ = (id) => document.getElementById(id), DEV = /[?&]dev(?!=0)/.test(location.search), KEY = "freightown.v1", clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const fmt = (n) => { const a = Math.abs(n), s = n < 0 ? "-" : ""; return s + (a >= 1e6 ? (a / 1e6).toFixed(a >= 1e7 ? 1 : 2) + "M" : a >= 1e5 ? Math.round(a / 1e3) + "k" : String(Math.round(a)).replace(/\B(?=(\d{3})+$)/g, I18n.lang === "nl" ? "." : ",")); };
const brief = (n) => (Math.abs(n) < 1e4 ? fmt(n) : Math.round(n / 1e3) + "k"), cash = (n) => (n < 0 ? "-$" : "$") + fmt(Math.abs(n));
const good = (g) => _t("good." + g), crate = (g) => `<i class="crate" style="--c:${C.goods[g].color}"></i>`, listGoods = (o) => Object.keys(o).filter((g) => o[g] > 0).map((g) => good(g).toLowerCase()).join(" + ");

// ---- Saving ---------------------------------------------------------------------------------------------------
const save = Object.assign({ city: null, sound: true, haptics: true, fps: false }, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })());
const newSeed = () => 1 + Math.floor(Math.random() * 1e6);
let city = null, keep = true, frozen = false; try { city = City.load(save.city); } catch (e) { console.warn("Freightown: the save couldn't be read", e); }
const lost = !!save.city && !city; city ||= City.start(save.city ? newSeed() : 1);      // a city from before the free roads can't come along
function writeSave() { if (!keep) return; save.city = city.toJSON(); try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }

const view = new View($("cv")), sound = new Sound(); sound.on = save.sound;
let town = city, state = "menu", ready = false, speed = 1, sel = null, tool = null, tray = null, level = 0, straight = false, oneway = false, fine = false, draft = null, undos = [], lay = null, sale = -1;
const resize = () => view.resize(innerWidth, innerHeight); addEventListener("resize", resize); resize();
const haptic = (ms) => { if (save.haptics) Platform.haptic(ms); }, purse = () => (town.free ? 0 : town.s.cash);

// ---- Tools -------------------------------------------------------------------------------------------------------------
const I = {
  street: '<path d="M7 3v18M17 3v18M12 4v3M12 10.500v3M12 17v3"/>', avenue: '<path d="M4 3v18M20 3v18M11 3v18M13 3v18M7.500 5v3M7.500 13v3M16.500 5v3M16.500 13v3"/>', highway: '<path d="M3 21C6 14 6 10 6 3M21 21c-3-7-3-11-3-18M12 3v18M9 5v3M9 12v3M15 5v3M15 12v3"/>', ramp: '<path d="M6 21V3M10 21V13C10 8 13 6 19 6M16 2.500L19.500 6 16 9.500"/>',
  rail: '<path d="M8 3v18M16 3v18M5 6h14M5 12h14M5 18h14"/>', station: '<path d="M3 9.500L12 4l9 5.500M5 9.500V15M19 9.500V15M3 18h18M3 21h18M9 15v-3h6v3"/>', metro: '<path d="M3 9h18M5.500 9v11M18.500 9v11M7 9V5.500C7 4.500 8 4 9 4h6c1 0 2 .500 2 1.500V9M9.500 6.500h5"/>', stop: '<circle cx="12" cy="12" r="9"/><path d="M8 16.500v-9l4 5.500 4-5.500v9"/>',
  zone: '<rect x="3.500" y="3.500" width="7" height="7" rx="1"/><rect x="13.500" y="3.500" width="7" height="7" rx="1"/><rect x="3.500" y="13.500" width="7" height="7" rx="1"/><path d="M13.500 17h7M17 13.500v7"/>', home: '<path d="M4 11.500L12 4.500l8 7M6.500 10v10h11V10M10.500 20v-5h3v5"/>', flats: '<path d="M5 21V6h14v15M3 21h18M8.500 9.500h2M13.500 9.500h2M8.500 13h2M13.500 13h2M10.500 21v-4h3v4"/>', tower: '<path d="M8 21V4h8v17M4 21h16M10.500 7.500h3M10.500 11h3M10.500 14.500h3"/>', sky: '<path d="M9 21V7l3-5 3 5v14M4 21h16M9 11h6M9 15h6"/>',
  shop: '<path d="M4 9l1.500-5h13L20 9M4 9c0 3 4 3 4 0 0 3 4 3 4 0 0 3 4 3 4 0 0 3 4 3 4 0M5.500 12v8h13v-8M9 20v-4h4v4"/>', mall: '<path d="M3 20h18M4 20v-8a8 8 0 0 1 16 0v8M8 20v-7h8v7M12 13v7"/>', office: '<path d="M5 21V4.500h9V21M14 10h5v11M3 21h18M8 8.500h3M8 12.500h3M8 16.500h3"/>', office4: '<path d="M7 21V5l10-2v18M4 21h16M10 8h4M10 12h4M10 16h4"/>', factory: '<path d="M3.500 20V10l5 3.500V10l5 3.500V10l3 2V4h3.500v16zM7 17h2M12 17h2"/>',
  farm: '<path d="M4 20V10l5-5 5 5v10zM7 20v-6h4v6M17 20V8a2 2 0 0 1 4 0v12z"/>', field: '<path d="M3 18L8 6h8l5 12zM8 18l2-12M16 18L14 6M12 18V6"/>', lumber: '<circle cx="7" cy="16" r="3.500"/><circle cx="17" cy="16" r="3.500"/><circle cx="12" cy="8.500" r="3.500"/>', wood: '<path d="M8 3l4 6H9.500l3.500 5H3l3.500-5H4zM8 14v6M17 8l3 5h-2l2.500 4h-7M17 17v3"/>', mine: '<path d="M4 20L10 6h4l6 14M7.500 12h9M3 20h18M12 6v14"/>', well: '<path d="M4 20h16M8 20l4-11 4 11M4 11l15-5M19 6v6M4 11v3"/>', quarry: '<path d="M2 20h20M5 20l3-7 5-2 3 4 3 5M8 13l3 7"/>',
  civic: '<path d="M3 20h18M5 20v-9M19 20v-9M9.500 20v-9M14.500 20v-9M3.500 11L12 4.500l8.500 6.500z"/>', park: '<path d="M12 21v-7M12 14c-4 0-6-2.200-6-5s2.500-6 6-6 6 3.200 6 6-2 5-6 5zM12 11l-2.500-2.500M12 9l2-2"/>', school: '<path d="M2.500 9.500L12 5l9.500 4.500L12 14zM6.500 11.500v5c1.500 1.500 3.500 2 5.500 2s4-.500 5.500-2v-5M21.500 9.500V15"/>', clinic: '<rect x="4" y="4" width="16" height="16" rx="2.500"/><path d="M12 8v8M8 12h8"/>', airport: '<path d="M12 3c1 0 1.500 1.500 1.500 3v3.500l7 4.500v2l-7-2v4l2 1.500V21L12 20l-3.500 1v-1.500l2-1.500v-4l-7 2v-2l7-4.500V6c0-1.500.500-3 1.500-3z"/>', clear: '<path d="M3 20h18M5 20l1.500-6M9 14.500L18.500 5l2 2L11 16.500l-4 .500zM15 8.500l2 2"/>',
};
I.halt = '<path d="M6.500 17V6.500C6.500 4.500 8 3.500 12 3.500s5.500 1 5.500 3V17c0 1-1 1.500-2 1.500h-7c-1 0-2-.500-2-1.500zM6.500 11.500h11M12 6v5.500M9 21l1.500-2.500M15 21l-1.500-2.500M9.300 15h.4M14.300 15h.4"/>';
I.subway = '<path d="M3 20V11a9 7.500 0 0 1 18 0v9zM8 18V9.500C8 8.500 9 8 10 8h4c1 0 2 .500 2 1.500V18M8 12.500h8M9 20l1-2M15 20l-1-2"/>';
I.streetm = '<path d="M5 3v18M19 3v18M9.500 3v18M14.500 3v18M9.500 6h5M9.500 10h5M9.500 14h5M9.500 18h5"/>'; I.avenuem = '<path d="M3 3v18M21 3v18M6 5v3M6 13v3M18 5v3M18 13v3M9.500 21V10c0-1.500.700-2 2.500-2s2.500.500 2.500 2v11M9.500 14h5M12 8V4M9 4h6"/>';
I.depot = '<path d="M3 20V9.500L12 4l9 5.500V20M3 20h18M7 20v-7h10v7M7 16.500h10M12 13v7"/>'; I.port = '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M8 10.500h8M4 13.500c0 4.500 3.500 7.500 8 7.500s8-3 8-7.500M2.500 15.500L4 13l2.500 1.500M21.500 15.500L20 13l-2.500 1.500"/>';
I.road = I.street; I.land = I.farm; I.sandpit = I.quarry; I.office3 = I.office;
I.cargo = '<path d="M3.500 7.500L12 3l8.500 4.500v9L12 21l-8.500-4.500zM3.500 7.500L12 12l8.500-4.500M12 12v9"/>';
const ALL = { road: ["street", "avenue", "highway", "ramp", "streetm", "avenuem"], zone: ["home", "flats", "tower", "sky", "shop", "mall", "office", "office4", "factory", "depot"], land: ["farm", "field", "lumber", "wood", "mine", "well", "quarry", "sandpit"], rail: ["rail", "station", "halt", "metro", "subway", "stop"], civic: ["park", "school", "clinic", "airport", "port"], clear: null };
// In your own city the big buildings grow by themselves, and there's a sheet about the cargo.
const OWN = { ...ALL, zone: ["home", "shop", "office", "factory", "depot"], cargo: null }, groups = () => (town.free ? ALL : OWN);
// Tools that lay a kind of road with something in it, and what can be one way.
const WITH = { streetm: ["street", "lane"], avenuem: ["avenue", "mid"] }, ONE = new Set(["street", "avenue", "highway", "rail", "streetm", "avenuem"]), base = (t) => (WITH[t] ? WITH[t][0] : t), extra = () => ({ ...(oneway && ONE.has(tool) ? { one: true } : {}), ...(WITH[tool] ? { tram: WITH[tool][1] } : {}) });
const TIPS = new Set(["depot", "port", "streetm", "avenuem", "station", "halt", "stop", "field", "wood", "clear"]), MINE = new Set(["home", "shop", "office", "factory", "farm", "lumber", "park", "school", "clinic", "airport"]), TINT = { road: "#5d626b", zone: "#3fa336", land: "#a5672f", rail: "#c9503f", civic: "#1d64b0", clear: "#d63a2f" }, ROW = new Set(["home", "flats", "shop", "office", "park", "tower", "sky", "office4", "mall", "factory", "depot"]), svg = (n) => `<svg viewBox="0 0 24 24" aria-hidden="true">${I[n]}</svg>`;
const SOILS = { farm: 1, field: 1, lumber: 1, wood: 1, ...DIGS };                                  // with one of these in hand you see what's in the ground
const groupOf = (t) => Object.keys(ALL).find((g) => (ALL[g] ? ALL[g].includes(t) : g === t)), news = {};
/** What a tool costs, in words: a building, or so much a length or an area. */
const tag = (t) => { if (town.free || t === "clear") return ""; if (KINDS[base(t)]) return _t("per10", { n: fmt((C.ways[base(t)].cost + (WITH[t] ? C.ways[WITH[t][1]].cost : 0)) * 10) }); if (t === "field" || t === "wood") return _t("perArea", { n: C.build[t].cost }); return t === "stop" ? _t("from", { n: fmt(C.build.tramstop.cost) }) : cash(C.build[t].cost); };
const tip = (t) => (KINDS[t] || TIPS.has(t) ? _t("tip." + t) : !town.free && DIGS[t] ? _t("tip.dig", { g: _t("soil." + DIGS[t]) }) : !town.free && MINE.has(t) ? _t("tip." + t) : _t(ROW.has(t) ? "tip.row" : "tip.one"));
function drawBar() { if (tray) delete news[tray]; $("bar").style.setProperty("--n", Object.keys(groups()).length); $("bar").innerHTML = Object.keys(groups()).map((g) => `<button type="button" data-g="${g}" class="${tray === g || (tool && groupOf(tool) === g) ? "on" : ""}${news[g] ? " new" : ""}">${svg(g)}<span>${_t("g." + g)}</span></button>`).join(""); }
$("bar").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; const g = b.dataset.g; sound.unlock(); sound.play("tick"); select(null); if (g === "cargo") { setTool(null); openCargo(true); return; } if (!groups()[g]) return setTool(tool === g ? null : g); const same = tray === g || (tool && groupOf(tool) === g); setTool(null); if (!same) { tray = g; showTray(); } });
function showTray() { $("tray").hidden = !tray; drawBar(); if (tray) $("tray").innerHTML = groups()[tray].map((t) => { const open = town.unlocked(t); return `<button type="button" data-t="${t}" style="--c:${open ? TINT[tray] : "#8a958e"}" aria-disabled="${!open}">${svg(t)}<span>${_t("t." + t)}</span>${town.free ? "" : `<small>${open ? tag(t) : _t("locked", { n: fmt(C.unlock[t]) })}</small>`}</button>`; }).join(""); }
$("tray").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; if (b.getAttribute("aria-disabled") === "true") { toast(_t("no.locked", { n: fmt(C.unlock[b.dataset.t]) }), true); sound.play("no"); return; } sound.play("tick"); setTool(b.dataset.t); });
function setTool(t) {
  tool = t; tray = null; act = null; draft = null; view.plan(null); view.ghost(null); $("tray").hidden = true; $("hand").hidden = !t; const K = KINDS[base(t)], [lo, hi] = reach(); if (t && sel) select(null); view.lay = !town.free && SOILS[t] ? "ground" : lay;
  // A tool starts on the level you look at when it can work there; what stands on the ground is built from above.
  setLevel(level >= lo && level <= hi && !(t === null && level > 0) ? level : K && K.whole ? hi : t === "metro" ? lo : 0);
  if (t) { $("hand").style.setProperty("--c", TINT[groupOf(t)]); $("handName").textContent = _t("t." + t); $("handTip").textContent = tip(t); info(null); $("undo").disabled = !undos.length; } buttons(); drawBar();
}
/** Which buttons a tool has, and which it has while you fine-tune. */
function buttons() { const K = !!KINDS[base(tool)], d = !!draft; $("straight").hidden = !K; $("oneway").hidden = !ONE.has(tool); $("fine").hidden = !K || d; $("undo").hidden = $("handDone").hidden = $("handTip").hidden = d; $("ends").hidden = $("grips").hidden = $("cancel").hidden = $("build").hidden = !d; for (const [k, v] of [["straight", straight], ["oneway", oneway], ["fine", fine]]) $(k).setAttribute("aria-pressed", String(v)); }

// ---- Levels and layers -------------------------------------------------------------------------------------------------------
// The level you look at is also the one you build on: 1 and 2 are bridges, 0 is the ground, -1 and -2 tunnels for roads and
// rails, -3 to -5 the subway's.
const sign = (n) => (n > 0 ? "+" : n < 0 ? "−" : "") + Math.abs(n), reach = () => (KINDS[base(tool)] ? KINDS[base(tool)].levels : tool === "stop" || tool === "clear" ? [-5, 2] : tool ? [0, 0] : [-5, 0]);
let levels = false; function setLevel(n) {
  const [lo, hi] = reach(); level = Math.max(lo, Math.min(hi, n)); view.setLevel(level); if (sel && (sel.stop ? !!sel.stop.deep === (level >= 0) && level < 0 : sel.way ? !tool && Math.abs(midLevel(sel.way.net, sel.way.list) - level) > (level < 0 ? 0 : 9) : level < 0)) select(null); const K = KINDS[base(tool)]; view.peek = K && K.net !== "metro" ? -4.2 : tool === "stop" || (K && K.whole) ? -99 : 0;
  $("lev").hidden = !(levels || level < 0 || (tool && lo < hi)); $("lev").className = "hud" + (level < -2 ? " sub" : level < 0 ? " deep" : ""); $("levNo").textContent = sign(level); $("levName").textContent = _t("lv." + (level > 0 ? "up" : level < -2 ? "sub" : level < 0 ? "deep" : "0")); $("levUp").disabled = level >= hi; $("levDown").disabled = level <= lo; showLays();
}
const showLays = () => { for (const b of $("lays").children) { const k = b.dataset.lay; b.hidden = town.free && (k === "happy" || k === "ground"); b.setAttribute("aria-pressed", String(k === "levels" ? levels || level < 0 : lay === k)); } $("layers").classList.toggle("on", !!lay || levels || level < 0); };
const step = (by) => { if (act) return; setLevel(level + by); sound.play("tick"); }; $("levUp").addEventListener("click", () => step(1)); $("levDown").addEventListener("click", () => step(-1));
const openLays = (on) => { $("lays").hidden = !on; $("layers").setAttribute("aria-expanded", String(on)); };
function setLay(k) { lay = k; if (town.free || !SOILS[tool]) view.lay = k; showLays(); if (k) toast(_t("lay." + k), false, true); }
$("lays").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; sound.play("tick"); const k = b.dataset.lay; if (k === "levels") { levels = !(levels || level < 0); setLevel(levels ? level : 0); } else setLay(lay === k ? null : k); openLays(false); });
const info = (why, p = null, cost = null) => { const dear = !why && cost > purse() && !town.free, e = $("handInfo"); e.textContent = why ? wrong(why, p) : [cost === null || town.free ? "" : cash(cost), dear ? _t("no.money") : p ? sizes(p) : ""].filter(Boolean).join(" · ") || (tool ? tag(tool) : ""); e.classList.toggle("bad", !!why || dear); };
/** What's wrong with a plan, and what would do. */
const wrong = (why, p) => (why === "ramps2" ? _t("no.ramps2", { n: p.need, m: p.have }) : why === "money" && p && p.cost ? _t("no.money2", { n: fmt(p.cost) }) : /^ground_/.test(why) ? _t("no.soil", { g: _t("soil." + why.slice(7)) }) : _t("no." + why)) + (why === "steep" && p && p.curve ? ` (${Math.round(p.curve.len)} → ${Math.ceil(Math.abs(p.a.h - p.b.h) / slopeOf(KINDS[p.kind]))})` : "");
/** Its size in numbers: how long, how steep, how sharp a bend; or how much a field brings in. */
const sizes = (p) => { if (!p.curve) return p.type && !town.free ? _t("num.crop", { n: town.yields(p).toFixed(1) }) : ""; const L = p.curve.len, k = Math.round((p.b.h - p.a.h) / L * 100), R = p.curve.radius; return [_t("num.len", { n: Math.round(L) }), k ? _t("num.slope", { n: Math.abs(k) + "% " + (k > 0 ? "↑" : "↓") }) : "", R < 200 ? _t("num.bend", { n: Math.round(R) }) : ""].filter(Boolean).join(" · "); };
$("handDone").addEventListener("click", () => { setTool(null); sound.play("tick"); });
$("straight").addEventListener("click", () => { straight = !straight; if (draft) { draft.mid = null; redraft(); } buttons(); sound.play("tick"); }); $("oneway").addEventListener("click", () => { oneway = !oneway; buttons(); if (draft) redraft(); sound.play("tick"); }); $("fine").addEventListener("click", () => { fine = !fine; buttons(); sound.play("tick"); });

// ---- Undo, and saying no ----------------------------------------------------------------------------------------------------------
/** Takes back the last change, and the money with it; the stretch of road you have in hand is then what it was before it. */
function undo() { const o = undos.pop(); if (o) { if (town.undo(o) === false) { undos.push(o); return no("money"); } sound.play("clear"); view.point(null); rehold(o.way); } $("undo").disabled = !undos.length; }
/** Holds the same stretch again, after its pieces were put back. */
function rehold(w) { if (!sel || !sel.way) return; const net = sel.way.net, list = (w || sel.way).ids.map(([i, d]) => [net.edges.get(i), d]).filter(([e]) => e); if (level < 0 && list.length) setLevel(Math.min(0, midLevel(net, list))); hold2(list.length ? net : null, list); }
$("undo").addEventListener("click", undo);
const remember = () => { undos.push({ ...town.snapshot(), way: sel && sel.way }); if (undos.length > 15) undos.shift(); $("undo").disabled = false; }, forget = () => { undos.pop(); $("undo").disabled = !undos.length; };
let toastT = 0; const queue = [];
/** now: say it at once, in place of what's on the screen (what a tap asks for), not after it. */
function toast(text, bad = false, now = bad) { queue.length = Math.min(queue.length, 3); if (toastT && !now) { queue.push(text); return; } const e = $("toast"), r = $("panel").getBoundingClientRect(); e.style.bottom = !$("panel").hidden && r.left < 40 ? innerHeight - r.top + 10 + "px" : ""; e.textContent = text; e.className = "on" + (bad ? " bad" : ""); clearTimeout(toastT); toastT = setTimeout(() => { e.className = ""; toastT = 0; if (queue.length) setTimeout(() => toast(queue.shift()), 160); }, bad ? 2400 : 2700); }
const no = (why, p = null) => { toast(wrong(why, p), true); sound.play("no"); haptic(25); };
/** A change that can't be made: why, and where. */
const refuse = (r) => {
  no(r.why === "room" ? "wider" : r.why, r); if (r.x === undefined) return; view.point(r); const q = view.project(r.x, r.h || 0, r.z), low = $("panel").hidden ? innerHeight - 90 : $("panel").getBoundingClientRect().top;
  if (!q || q[0] < 20 || q[0] > innerWidth - 70 || q[1] < 70 || q[1] > low - 20) { const d = view.dist * 0.17; view.goal = { x: r.x + Math.sin(view.az) * d, z: r.z + Math.cos(view.az) * d }; }     // bring it above the panel
}, cutOff = (n) => { if (n) toast(_t(n > 1 ? "left" : "left1", { n }), false, true); };
/** Something was built: heard and felt. */
const built = (s = "zone", ms = 12) => { sound.play(s); haptic(ms); };

// ---- Drawing with a finger -----------------------------------------------------------------------------------------------
const touches = new Map(); let act = null, move = null, two = null; const el = $("touch"), tapR = () => Math.max(1.6, view.dist * 0.016);
/** The height the finger works at: that of the level you look at. */
const here = (e) => view.ground2(e.clientX, e.clientY, KINDS[base(tool)] || tool === "clear" || level < 0 ? level * HIGH : 0);
/** What an end of a way joins, under a point of the screen: { x, z, h, on }. First what's on the level you work on. A start
 *  also takes what you see one level up or down, so that a ramp is one stroke; an end takes only a loose end there. */
function grab(cx, cy, first, y0 = level * HIGH) {
  const K = KINDS[base(tool)], net = town.nets[K.net], R = tapR(); let best = null, top = R;
  for (let i = -4; i <= 4; i++) {
    const h = y0 + i * HIGH / 4, far = Math.abs(i); if (h < K.levels[0] * HIGH - 0.1 || h > K.levels[1] * HIGH + 0.1) continue; const p = view.ground2(cx, cy, h), s = p && net.snap(p[0], p[1], R, { want: h, tol: HIGH / 8 + 0.02, loose: !!K.whole }); if (!s || s.h === null) continue;
    const d = Math.hypot(s.x - p[0], s.z - p[1]); if (far > 1 && !(s.node && s.node.edges.length === 1)) { if (!first || d > R * (s.node ? 0.8 : 0.5)) continue; } const c = d * 0.9 + far * R * 0.1; if (c < top) { top = c; best = { x: s.x, z: s.z, h: s.h, on: true }; }
  }
  if (best) return best; const p = view.ground2(cx, cy, y0); return p && { x: p[0], z: p[1], h: y0, on: false };
}
/** An end as the network has it now. */
const joined = (o) => { const K = KINDS[base(tool)]; if (o.on) { const s = town.nets[K.net].snap(o.x, o.z, 0.8, { want: o.h, tol: 0.5, loose: !!K.whole }); if (s.h !== null) return s; } return { x: o.x, z: o.z, h: o.h }; };
function begin(e) {
  const p = here(e); if (!p) return; const K = KINDS[base(tool)]; act = { from: p, path: [p], n: 0, cash: purse() };
  if (K) { act.A = grab(e.clientX, e.clientY, true); act.path = [[act.A.x, act.A.z]]; }
  else if (tool === "clear") { remember(); wipe(p); } else if (tool === "field" || tool === "wood") { /* a box from here */ } else { if (ROW.has(tool)) { remember(); row(p, true); } else preview(p); }
}
function drag(e) {
  const p = here(e); if (!p) return; const K = KINDS[base(tool)], q = act.path[act.path.length - 1]; if (K) { if (Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.8) return; act.path.push([p[0], p[1]]); if (act.path.length > 160) act.path = act.path.filter((_, i) => i % 2 === 0 || i === act.path.length - 1); act.B = grab(e.clientX, e.clientY, false); planWay(); }
  else if (tool === "clear") wipe(p); else if (tool === "field" || tool === "wood") { const a = act.area = town.areaSpot(tool, act.from, p); view.ghost([a]); info(a.ok ? null : flawOf(a), a, town.free ? null : town.areaPrice(a)); } else if (ROW.has(tool)) { const d = Math.hypot(p[0] - q[0], p[1] - q[1]), n = Math.max(1, Math.ceil(d / 1.5)); for (let k = 1; k <= n; k++) row([q[0] + (p[0] - q[0]) * k / n, q[1] + (p[1] - q[1]) * k / n]); act.path = [[p[0], p[1]]]; } else preview(p);
}
const flawOf = (a) => (a.small ? "small" : a.why || "taken"), costOf = (p) => (town.free ? null : town.planPrice(p, extra()));
function planWay() {
  const { A, B, path } = act, p = act.plan = town.plan(base(tool), [[A.x, A.z], ...path.slice(1, -1), [B.x, B.z]], { snaps: [joined(A), joined(B)], straight }); view.plan(p, KINDS[base(tool)].half, oneway && ONE.has(tool)); info(p.ok ? null : p.why, p, costOf(p)); if (Math.floor(p.curve.len / 4) !== act.n) { act.n = Math.floor(p.curve.len / 4); sound.play("tick"); }
}

// ---- Fine-tuning: the plan stays on the map with a grip at both ends and in the middle, until you build it ---------------------
/** `mid`: how far the middle lies from halfway between the ends, along and beside the line between them; null follows by itself. */
function openDraft(a) {
  const p = a.plan, o = p.curve.at(p.curve.len / 2), dx = p.b.x - p.a.x, dz = p.b.z - p.a.z, l2 = dx * dx + dz * dz, x = o.x - (p.a.x + p.b.x) / 2, z = o.z - (p.a.z + p.b.z) / 2, u = (x * dx + z * dz) / l2, v = (z * dx - x * dz) / l2;
  draft = { A: { ...a.A }, B: { ...a.B, x: p.b.x, z: p.b.z }, mid: p.tied || straight || Math.abs(v) < 0.03 ? null : [u, v], plan: p }; redraft(); buttons();
}
function redraft() {
  const { A, B, mid } = draft, dx = B.x - A.x, dz = B.z - A.z, via = mid ? [(A.x + B.x) / 2 + dx * mid[0] - dz * mid[1], (A.z + B.z) / 2 + dz * mid[0] + dx * mid[1]] : null, p = draft.plan = town.plan(base(tool), [[A.x, A.z], [B.x, B.z]], { snaps: [joined(A), joined(B)], via, straight: straight && !via, exact: true });
  view.plan(p, KINDS[base(tool)].half, oneway && ONE.has(tool)); info(p.ok ? null : p.why, p, costOf(p)); $("build").disabled = !p.ok; const [lo, hi] = KINDS[base(tool)].levels;
  for (const k of ["A", "B"]) { const o = draft[k], h = o.on ? p[k === "A" ? "a" : "b"].h : o.h, n = Math.round(h / HIGH * 10) / 10, row = document.querySelector(`#ends [data-end=${k}]`), [dn, up] = row.querySelectorAll("button"), g = document.querySelector(`[data-grip=${k}]`); row.querySelector("b").textContent = g.firstChild.textContent = sign(n); dn.disabled = o.on || n <= lo; up.disabled = o.on || n >= hi; g.classList.toggle("on", o.on); g.setAttribute("aria-label", _t(k === "A" ? "start" : "end")); } document.querySelector("[data-grip=M]").setAttribute("aria-label", _t("middle"));
}
/** Pays for a plan and lays it. */
function layIt(p) { if (!p.ok) return no(p.why, p); remember(); const r = town.buy(() => town.lay(p, extra()), costOf(p)); if (r && r.ok === false) { forget(); return no(r.why, r); } built("road"); return true; }
function closeDraft(build) { const p = draft && draft.plan; if (!p) return; if (!build) sound.play("tick"); else if (!layIt(p)) return; draft = null; view.plan(null); info(null); buttons(); $("undo").disabled = !undos.length; }
$("build").addEventListener("click", () => closeDraft(true)); $("cancel").addEventListener("click", () => closeDraft(false));
$("ends").addEventListener("click", (e) => { const b = e.target.closest("button"), k = b && b.closest("[data-end]").dataset.end; if (!k || !draft) return; const [lo, hi] = KINDS[base(tool)].levels, o = draft[k]; o.h = Math.max(lo, Math.min(hi, levelOf(o.h) + Number(b.dataset.by))) * HIGH; sound.play("tick"); redraft(); });
let hold = null; $("grips").addEventListener("pointerdown", (e) => { const g = e.target.closest(".grip"); if (!g || !draft || hold) return; e.preventDefault(); const c = g.getBoundingClientRect(); hold = { k: g.dataset.grip, id: e.pointerId, dx: c.left + c.width / 2 - e.clientX, dy: c.top + c.height / 2 - e.clientY }; try { g.setPointerCapture(e.pointerId); } catch (x) { /* a made-up pointer in a test */ } });
$("grips").addEventListener("pointermove", (e) => {
  if (!hold || !draft || hold.id !== e.pointerId) return; const x = e.clientX + hold.dx, y = e.clientY + hold.dy, { k } = hold, { A, B, plan } = draft;
  if (k !== "M") { const o = draft[k], q = grab(x, y, k === "A", o.on ? level * HIGH : o.h); if (q) draft[k] = q; }
  else { const p = view.ground2(x, y, (plan.a.h + plan.b.h) / 2), dx = B.x - A.x, dz = B.z - A.z, l2 = dx * dx + dz * dz; if (!p || l2 < 1) return; const mx = p[0] - (A.x + B.x) / 2, mz = p[1] - (A.z + B.z) / 2; draft.mid = [Math.max(-0.4, Math.min(0.4, (mx * dx + mz * dz) / l2)), Math.max(-1.2, Math.min(1.2, (mz * dx - mx * dz) / l2))]; if (straight) { straight = false; buttons(); } }
  redraft();
});
for (const n of ["pointerup", "pointercancel"]) $("grips").addEventListener(n, (e) => { if (hold && hold.id === e.pointerId) hold = null; });
/** Keeps the grips on the map. */
function grips() { if (!draft) return; const p = draft.plan, m = p.curve.at(p.curve.len / 2, {}); for (const [k, x, z, h] of [["A", p.a.x, p.a.z, p.a.h], ["B", p.b.x, p.b.z, p.b.h], ["M", m.x, m.z, (p.a.h + p.b.h) / 2]]) { const q = view.project(x, h + 0.3, z), g = document.querySelector(`[data-grip=${k}]`); g.hidden = !q; if (q) g.style.transform = `translate(${q[0].toFixed(1)}px, ${q[1].toFixed(1)}px)`; } }
/** A tap with a road tool: what's there becomes what you hold. One that's one way already turns round. */
function turnInto({ edge: e, net }) {
  const x = extra(), want = {}; if (e.kind !== base(tool)) want.kind = base(tool); if (x.tram && e.tram !== x.tram) want.tram = x.tram; if (oneway) want.one = e.one ? -1 : 1; if (!Object.keys(want).length) return;
  remember(); const r = town.buy(() => town.rebuild(net, [[e, 1]], want)); if (r.ok) { built("road"); cutOff(r.left); } else { forget(); refuse(r); }
}
function preview(p) { const s = tool === "station" ? town.stationSpot(p[0], p[1]) : tool === "halt" ? town.stationSpot(p[0], p[1], 2, undefined, true) : tool === "stop" ? town.stopSpot(p[0], p[1], level || null) : town.spot(tool, p[0], p[1]); act.spot = s; view.ghost(s ? (s.ent && level >= 0 ? [{ ...s.ent, ok: s.ok }, s] : s.berth ? [s, { ...s.berth, ok: s.ok }] : [s]) : null); info(s ? (s.ok ? null : s.why || "room") : tool === "stop" ? "track" : "road", null, town.free || !s ? null : tool === "stop" ? town.stopPrice(s) : C.build[tool].cost); }
function row(p, first) {
  if (act.miss === "money") return; const s = town.spot(tool, p[0], p[1]); if (!s || !s.ok || Math.hypot(s.x - p[0], s.z - p[1]) > Math.max(s.d, 6)) { if (first) act.miss = s ? s.why || "room" : "road"; return; }
  const r = town.buy(() => town.put(tool, s), town.free ? null : C.build[tool].cost); if (r.ok === false) { act.miss = r.why; no(r.why, r); return; } act.n++; act.miss = null; built("zone", 8); if (!town.free) $("handInfo").textContent = "-" + cash(act.cash - purse());
}
function wipe(p) { const o = town.at(p[0], p[1], level); if (!o || (o.edge && o.edge.fixed) || (o.station && act.gone === o.station)) return; if (town.buy(() => town.clear(p[0], p[1], level))) { act.n++; sound.play("clear"); haptic(10); if (!town.free) $("handInfo").textContent = "+" + cash(purse() - act.cash); } }
function finish() {
  const a = act; act = null; view.plan(null); view.ghost(null); if (tool !== "clear") info(null); const K = KINDS[base(tool)];
  if (K) {
    if (!a.plan || (a.plan.curve.len < 2.5 && a.path.length < 4)) { const o = town.at(...a.from, level); if (o && o.edge && !o.edge.own && !o.edge.fixed && ONE.has(tool) && o.net === town.nets[K.net]) turnInto(o); return; }
    if (fine && a.plan.curve.len > 2.5) return openDraft(a); layIt(a.plan);
  } else if (tool === "clear" || ROW.has(tool)) { if (!a.n) { forget(); if (a.miss && a.miss !== "money") no(a.miss); } }
  else if (tool === "field" || tool === "wood") { const s = a.area; if (!s) return; if (!s.ok) return no(flawOf(s)); place(() => town.putArea(s), town.free ? null : town.areaPrice(s)); }
  else { const s = a.spot; if (!s) return no(tool === "stop" ? "track" : "road"); if (!s.ok) return no(s.why || "room"); place(() => (tool === "station" || tool === "halt" ? town.putStation(s) : tool === "stop" ? town.putStop(s) : town.put(tool, s)), town.free ? null : tool === "stop" ? town.stopPrice(s) : C.build[tool].cost); }
}
/** Pays for one thing and puts it there. */
function place(f, cost) { remember(); const r = town.buy(f, cost); if (r && r.ok === false) { forget(); return no(r.why, r); } built(); }
el.addEventListener("pointerdown", (e) => {
  sound.unlock(); if (!ready || state !== "play") return; e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch (x) { /* a made-up pointer in a test */ } touches.set(e.pointerId, [e.clientX, e.clientY]);
  if (touches.size === 2) { if (act) { if ((tool === "clear" || ROW.has(tool)) && undos.length) { const o = undos.pop(); if (act.n) town.undo(o); $("undo").disabled = !undos.length; } act = null; view.plan(null); view.ghost(null); info(null); } move = null; const [a, b] = [...touches.values()]; two = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), a: Math.atan2(b[1] - a[1], b[0] - a[0]), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; return; }
  openLays(false); if (touches.size > 2) return; if (tool && !draft && e.button === 0) begin(e); else move = { x0: e.clientX, y0: e.clientY, far: false };
});
el.addEventListener("pointermove", (e) => {
  const p = touches.get(e.pointerId); if (!p) return; const [ox, oy] = p; p[0] = e.clientX; p[1] = e.clientY;
  if (two && touches.size >= 2) { const [a, b] = [...touches.values()], d = Math.max(24, Math.hypot(a[0] - b[0], a[1] - b[1])), g = Math.atan2(b[1] - a[1], b[0] - a[0]), x = (a[0] + b[0]) / 2, y = (a[1] + b[1]) / 2; let turn = g - two.a; turn = Math.atan2(Math.sin(turn), Math.cos(turn)); view.pan(two.x, two.y, x, y); view.zoom(two.d / d, turn, x, y); two = { d, a: g, x, y }; return; }
  if (act) return drag(e); if (move) { if (!move.far && Math.hypot(e.clientX - move.x0, e.clientY - move.y0) > 9) move.far = true; if (move.far) view.pan(ox, oy, e.clientX, e.clientY); }
});
const up = (e) => { if (!touches.delete(e.pointerId)) return; if (two) { if (touches.size < 2) { two = null; move = null; } return; } if (act) { if (e.type === "pointerup") finish(); else { act = null; view.plan(null); view.ghost(null); } return; } if (move && !move.far && e.type === "pointerup") tap(e.clientX, e.clientY); move = null; };
el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up); el.addEventListener("contextmenu", (e) => e.preventDefault());
el.addEventListener("touchend", (e) => { if (e.cancelable) e.preventDefault(); }, { passive: false });   // else the click that follows a tap lands on the panel it just opened
el.addEventListener("wheel", (e) => { e.preventDefault(); if (state === "play") view.zoom(Math.exp(e.deltaY * 0.0012), e.shiftKey ? e.deltaY * 0.002 : 0, e.clientX, e.clientY); }, { passive: false });
const keys = new Set(); addEventListener("keydown", (e) => { if (state !== "play" || e.ctrlKey || e.metaKey) return; keys.add(e.key.toLowerCase()); if (e.key === "PageUp" || e.key === "PageDown") { if (!$("lev").hidden) step(e.key === "PageUp" ? 1 : -1); } if (e.key === "Enter" && draft && !e.target.closest("button")) closeDraft(true); if (e.key === " " && e.target === document.body) { e.preventDefault(); setSpeed(speed ? 0 : 1); } if (e.key === "Escape") { if (!$("cargo").hidden) openCargo(false); else if (draft) closeDraft(false); else if (tool || tray) { tray = null; setTool(null); } else select(null); } }); addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase())); addEventListener("blur", () => keys.clear());
function readKeys(dt) { if (!keys.size) return; const s = view.dist * dt * 0.8, k = (a, b) => (keys.has(a) || keys.has(b) ? 1 : 0), x = k("d", "arrowright") - k("a", "arrowleft"), z = k("s", "arrowdown") - k("w", "arrowup"); if (x || z) { view.goal = null; view.target.x += (x * Math.cos(view.az) + z * Math.sin(view.az)) * s; view.target.z += (z * Math.cos(view.az) - x * Math.sin(view.az)) * s; } view.az += (k("e", "e") - k("q", "q")) * dt * 1.4; }

// ---- What you tapped -------------------------------------------------------------------------------------------------------------
function tap(x, y) {
  if (tool) return; if (tray) { tray = null; showTray(); return; } const o = view.over(x, y); if (o && o.edge && !o.edge.own && !o.edge.fixed) { reachOut(o); sound.play("tick"); return; }
  if (o && (o.lot || o.station || o.stop)) { select(o); sound.play("tick"); const r = o.lot || (o.station ? o.station.rect : o.stop); show(r.x, r.z); return; }
  const g = level === 0 && !town.free && view.ground2(x, y); if (g && Math.abs(g[0]) < SIZE.x && Math.abs(g[1]) < SIZE.z && !town.owned(...g)) { offer(town.parcel(...g)); sound.play("tick"); } else select(null);
}
/** Moves the map when the panel would cover what you tapped. */
function show(x, z) { const s = view.project(x, 0, z), r = $("panel").getBoundingClientRect(); if (!s || r.left > s[0]) return; const over = s[1] - (r.top - 50); if (over <= 0) return; const y = Math.min(s[1], innerHeight - 2), from = view.ground2(s[0], y), a = from && [...from], to = view.ground2(s[0], y - over); if (a && to) view.goal = { x: view.target.x + a[0] - to[0], z: view.target.z + a[1] - to[1] }; }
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

// ---- Land that isn't yours yet: what's in the ground, and what it costs ---------------------------------------------------------------
function offer(k) { select(null); const [x, z] = town.middle(k), P = C.map.parcel; sale = k; view.select({ x, z, a: 0, w: P, d: P }); $("panel").hidden = false; renderOffer(); }
function renderOffer() {
  if (town.land[sale]) { select(null); return; } const [x, z] = town.middle(sale), P = C.map.parcel, early = !town.s.all && town.s.peak < C.land.from, price = town.landPrice(), why = early ? _t("land.early", { n: C.land.from }) : !town.forSale(sale) ? _t("land.far") : price > town.s.cash ? _t("no.money") : "", has = {}; let wet = 0;
  for (let i = -4.5; i < 5; i++) for (let j = -4.5; j < 5; j++) { const u = x + i * P / 10, v = z + j * P / 10, s = town.soil(u, v); if (town.wet(u, v) > 0) wet++; else if (s) has[s] = (has[s] || 0) + 1; }
  const list = Object.keys(has).filter((g) => has[g] > 2).sort((a, b) => has[b] - has[a]).map((g) => `<div>${crate(C.ground[g].good)}<span>${_t("ground." + g)}</span><b>${_t(has[g] > 24 ? "land.lots" : has[g] > 10 ? "land.good" : "land.some")}</b></div>`).join("");
  morph($("panel"), `<h2>${_t("land.title")}</h2><p class="st">${_t("land.text", { n: P })}</p><div class="rows">${list || `<div><span>${_t("land.none")}</span></div>`}${wet > 5 ? `<div><span>${_t("land.water")}</span></div>` : ""}</div>${why ? `<p class="st warn">${why}</p>` : ""}<button type="button" class="act buy" data-act="buy"${why ? " disabled" : ""}>${_t("land.buy", { n: fmt(price) })}</button><button type="button" class="x" data-act="close" aria-label="${_t("close")}">✕</button>`);
}

// ---- A stretch of road or track: another kind, another level, one way, metro track in it ----------------------------------------------
/** Tap a road for the piece between two junctions, and further along the same road to take what lies between as well. */
function reachOut({ edge: e, net }) {
  const w = sel && sel.way; let list = runOf(net, e); if (w && w.net === net && w.list[0][0].kind === e.kind) {
    const all = runOf(net, w.list[0][0], true), at = (f) => all.findIndex((q) => q[0] === f), K = [...w.list, ...list].map((q) => at(q[0])); if (!w.list.some((q) => q[0] === e) && K.every((k) => k >= 0)) list = all.slice(Math.min(...K), Math.max(...K) + 1);
  } hold2(net, list);
}
/** A stretch of the same road: from junction to junction, or all of it. The bit that comes in at the edge of the map stays as it is. */
const runOf = (net, e, all) => net.run(e, all).filter(([q]) => !q.fixed);
const midLevel = (net, list) => { const L = net.line(list), q = L.seg(L.len / 2), u = L.len / 2 - q.at; return levelOf(net.h(q.e, q.dir > 0 ? u : q.e.curve.len - u)); };
function hold2(net, list) { select(net && list.length ? { way: { net, list, ids: list.map(([e, d]) => [e.id, d]) } } : null); }
/** Does something to the stretch you hold, all of it or nothing. */
function change(f) {
  const { net, list } = sel.way, was = purse(); remember(); const r = town.buy(() => f(net, list)); if (!r.ok) { forget(); refuse(r); rehold(); return; } built("road"); view.point(null); if (level < 0) { const n = midLevel(net, r.list); hold2(net, r.list); setLevel(Math.min(0, n)); } hold2(net, r.list); const n = Math.round(was - purse()); if (r.left) cutOff(r.left); else if (n) toast(_t(n > 0 ? "paid" : "back", { n: fmt(Math.abs(n)) }), false, true);
}
/** What clearing something gives back, on its button. */
const clearing = (n) => (town.free ? _t("g.clear") : _t("clearIt", { n: fmt(n) }));
function wayPanel({ net, list }) {
  const E = list.map((q) => q[0]), e = E[0], road = net === town.roads, same = (f) => (E.every((q) => f(q) === f(e)) ? f(e) : undefined), kind = same((q) => q.kind), len = Math.round(net.line(list).len), lv = midLevel(net, list), [lo, hi] = e.k.levels, one = same((q) => !!q.one), tram = same((q) => q.tram || null), can = road && kind !== "ramp";
  const more = (want) => { if (town.free) return ""; const n = town.changePrice(net, list, want); return n ? `<small>${n > 0 ? "" : "+"}${cash(Math.abs(n))}</small>` : ""; }, chip = (k, v, on, text, want = null, id = null) => { const open = on || !id || town.unlocked(id); return `<button type="button" data-${k}="${v}" aria-pressed="${!!on}" ${open ? "" : "disabled"}>${text}${on || !want ? "" : open ? more(want) : `<small>${_t("locked", { n: fmt(C.unlock[id]) })}</small>`}</button>`; };
  const all = runOf(net, e, true).length, on = all > 1 && E.length === runOf(net, e).length, line = net === town.metro && town.lines.find((l) => l.legs.some((q) => q[0] === e)), tramKind = (t) => (E.every((q) => (TRAMS[q.kind] || []).includes(t)) ? {} : { kind: "avenue" });
  const seg = (label, ...c) => `<div class="chips seg" role="group" aria-label="${label}">${c.join("")}</div>`;
  return `<div class="top"><div><h2>${_t("t." + kind)}</h2><p class="st">${_t("num.len", { n: len })}${line ? " · " + _t("st.line", { s: line.stops.length, r: line.trains.length }) : ""}</p></div><button type="button" data-act="undo" ${undos.length ? "" : "disabled"}>${_t("undo")}</button><button type="button" data-act="gone">${clearing(town.free ? 0 : E.reduce((a, q) => a + town.edgePrice(net, q), 0))}</button></div>`
    + `<div class="lift">${all > 1 ? `<div class="chips seg">${chip("part", "one", all !== E.length, _t("w.piece")) + chip("part", "all", all === E.length, _t("w.whole"))}</div>` : `<b>${_t("row.level")}</b>`}<button type="button" data-lift="-1" aria-label="${_t("lev.down")}" ${lv <= lo ? "disabled" : ""}>▼</button><output aria-label="${_t("row.level")}">${sign(lv)}</output><button type="button" data-lift="1" aria-label="${_t("lev.up")}" ${lv >= hi ? "disabled" : ""}>▲</button></div>`
    + (can ? seg(_t("w.kind"), ...["street", "avenue", "highway"].map((k) => chip("kind", k, k === kind, _t("t." + k), { kind: k }, k))) : "")
    + (can || net === town.rails ? seg(_t("w.dir"), chip("one", 0, one === false, "⇄ " + _t("w.both")), chip("one", 1, one, "→ " + _t("w.one")), ...(one ? [chip("one", -1, false, "↺ " + _t("w.turn"))] : [])) : "")
    + (can && kind !== "highway" ? seg(_t("w.tram"), chip("tram", "", tram === null, _t("w.none")), chip("tram", "lane", tram === "lane", _t("w.lane"), { tram: "lane", ...tramKind("lane") }, "streetm"), chip("tram", "mid", tram === "mid", _t("w.mid"), { tram: "mid", ...tramKind("mid") }, "avenuem")) : "") + (on ? `<p class="st hint">${_t("w.hint")}</p>` : "");
}
function wayClick(d) {
  const { net, list } = sel.way; if (d.part) { hold2(net, runOf(net, list[Math.floor(list.length / 2)][0], d.part === "all")); sound.play("tick"); }
  if (d.lift) change((n, l) => town.relevel(n, l, midLevel(n, l) + Number(d.lift)));
  if (d.kind && !list.every((q) => q[0].kind === d.kind)) change((n, l) => town.rebuild(n, l, { kind: d.kind }));
  if (d.one !== undefined) { const v = Number(d.one); if (v < 0 || !list.every((q) => !!q[0].one === !!v)) change((n, l) => town.rebuild(n, l, { one: v < 0 ? -list[0][1] : v })); }
  if (d.tram !== undefined && !list.every((q) => (q[0].tram || "") === d.tram)) change((n, l) => town.rebuild(n, l, { tram: d.tram || null, ...(d.tram && !(l.every(([q]) => (TRAMS[q.kind] || []).includes(d.tram))) ? { kind: "avenue" } : {}) }));
  if (d.act === "undo") undo(); if (d.act === "gone") { remember(); town.buy(() => town.remove(net, list)); sound.play("clear"); hold2(null); }
}

// ---- The panel -----------------------------------------------------------------------------------------------------------------------
function select(o) { sel = o; sale = -1; $("panel").hidden = !o; $("panel").innerHTML = ""; delete $("panel").dataset.html; view.stretch(o && o.way ? o.way.net : null, o && o.way ? o.way.list : null); if (!o || o.way) { view.select(null); if (o) panel(); return; } if (tray) { tray = null; showTray(); } mark(); panel(); }
/** The frame round what you tapped; a home that grew into a tower is a bigger one. */
function mark() { const o = sel; view.select(o.lot || (o.station ? o.station.rect : o.stop.deep && level >= 0 ? o.stop.ent : o.stop)); }
const row2 = (a, b, x = "") => `<div>${x}<span>${a}</span><b>${b}</b></div>`, stock = (g, n, cap, word) => `<div>${crate(g)}<span>${good(g)}</span><i class="fill" style="--c:${C.goods[g].color};--p:${Math.min(100, n / cap * 100)}%"></i><b>${Math.floor(n)}</b> ${word}</div>`;
/** What the ship of a terminal is doing. */
const harbour = (l) => { const q = town.ships.at(l), n = q ? q.cargo.length : 0, k = !q || q.phase === "away" ? "away" : q.phase === "in" || q.phase === "moor" ? "in" : q.phase === "unload" ? "unload" : q.phase === "load" ? (n - q.keep < SHIP.least && !q.go ? "wait" : "load") : "out"; return [_t("ship." + k, { n, m: SHIP.hold }), false]; };
/** The pieces of storage of a station, a terminal or a warehouse. */
const slotsOf = (S) => `<div class="slots">${S.map((q) => `<div style="--c:${q.g ? C.goods[q.g].color : "transparent"};--p:${Math.round(q.n / HEAP * 100)}%"><span>${q.g ? good(q.g) + " " + Math.round(q.n) : _t("empty")}</span></div>`).join("")}</div>`;
/** One line on how a place is doing: [text, is it a problem]. */
function status(l) {
  const K = LOTS[l.kind], [fam] = LEVELS[l.kind] || [], own = !town.free; if (!l.e) return [_t("noRoad"), true]; if (own && l.want) return [_t("st.builders", { g: listGoods(l.want) }), false]; if (own && fam && !l.go) return [_t("st.wait." + fam), false];
  if (l.built < 1) return [_t("st.building"), false]; if (l.kind === "port" && !town.ships.reached(l)) return [_t("no.bridge"), true]; if (K.area && !l.land) return [_t("noLand." + K.area), true]; if (l.far && town.pace(l) < 0.6) return [_t("noCrew"), true]; if (!own && !l.slots) return ["", false];
  if (l.kind === "port") return harbour(l); if (l.kind === "depot") return [_t(l.slots.some((q) => q.n >= 1) ? "st.depot" : "st.depot0"), false];
  if (K.makes || l.make) return l.full ? [_t("st.full"), true] : l.short ? [_t("st.short", { g: good(l.short).toLowerCase() }), true] : town.staff < 0.9 ? [_t("st.slow", { n: Math.round(town.staff * 100) }), true] : [_t("st.work"), false];
  if (fam === "office") { const g = Object.keys(K.uses).filter((g) => !(l.stock[g] >= 1)); return l.sup > 0.6 || !g.length ? [_t("st.work"), false] : [_t("st.bare", { g: g.map((q) => good(q).toLowerCase()).join(" + ") }), true]; }
  if (fam === "shop") return Object.values(l.stock).some((n) => n >= 1) ? [_t("st.shop"), false] : [_t("st.empty"), true]; if (l.kind === "airport") return [_t(l.fly > 0 ? "st.plane" : "st.noPlane"), false];
  return [l.kind === "park" || l.kind === "school" || l.kind === "clinic" ? _t("helps", { n: C[l.kind].reach }) : "", false];
}
/** What it takes for a home, shop or office to become the next bigger one. */
function next(l) {
  const [fam, lv] = LEVELS[l.kind], F = C[fam], need = F.needs[lv + 1]; if (!need || l.want || !l.go || l.built < 1) return ""; const v = { n: F.happy ? F.happy[lv + 1] : 0, g: listGoods(need), p: fmt(F.pop[lv + 1]) };
  return _t(town.s.peak < F.pop[lv + 1] ? "next.pop" : lv === 2 && !l.near ? "next.metro" : (fam === "home" ? "next.home" : "next.busy") + (lv === 1 ? ".big" : ""), v);
}
function lotPanel(l) {
  const K = LOTS[l.kind], [fam] = LEVELS[l.kind] || [], own = !town.free, g = town.makes(l), [text, warn] = status(l), name = _t("kind." + (l.make ? RECIPES[l.make].kind : l.kind)), going = !own || !fam || l.go; let r = "";
  if (K.area) r += row2(_t("row.land"), Math.round((own ? [...town.areas.values()].filter((a) => a.of === l.id).reduce((a, q) => a + q.w * q.d, 0) : l.land) / 10) * 10 + " m²") + row2(crate(g) + " " + _t("row.perMin"), (own ? town.rate(l) : Math.min(12, l.land / 34)).toFixed(1)); else if (K.makes) r += row2(crate(g) + " " + _t("row.perMin"), town.rate(l));
  if (fam === "home" && going) { r += row2(_t("row.people"), own ? `${Math.round(l.people)} / ${K.people}` : K.people); if (own) r += row2(_t("row.happy"), Math.round(l.happy)); }
  if (own && fam === "home" && l.why && l.go) {
    const T = town.why; let w = ""; for (const [k, v] of [["base", C.happy.base], ["parks", l.why.parks], ["food", T.food], ["furniture", T.furniture], ["electronics", T.electronics], ["cars", T.cars], ["metro", l.why.metro], ["school", l.why.school], ["clinic", l.why.clinic], ["pollution", l.why.pollution], ["jam", l.why.jam], ["noWork", T.noWork], ["noShops", T.noShops], ["big", T.big]]) if (Math.abs(v) >= 0.5) w += `<div><span>${_t("why." + k)}</span><b class="${v < 0 ? "dn" : "up"}">${v > 0 ? "+" : ""}${Math.round(v)}</b></div>`; if (w) r += `<section class="why">${w}</section>`;
  }
  if (own && fam === "office" && l.go) r += row2(_t("row.jobs"), K.jobs); if (going) for (const i of l.make ? Object.keys(RECIPES[l.make].in) : Object.keys(K.uses || {})) r += stock(i, l.stock[i] || 0, K.cap || 8, _t(fam === "shop" ? "row.shelf" : l.kind === "airport" ? "row.board" : "row.in")); if (g) r += stock(g, l.out, 12, _t("row.ready"));
  if (l.kind === "port") r += row2(_t("row.ships"), fmt(l.ships || 0)) + row2(_t("row.quay"), fmt(l.moved || 0)); if (l.px || l.far) r += row2(_t("row.crew"), `${Math.floor(l.crew || 0)} / ${town.seats(l)}`); if (K.trucks && (l.kind !== "port" || town.brings.length)) r += row2(_t("row.trucks"), l.busy + " / " + K.trucks); if (own && l.made && (g || fam === "shop")) r += row2(_t(g ? "row.made" : "row.sold"), fmt(l.made)); if (own && fam) { const n = next(l); if (n) r += `<div><span>${n}</span></div>`; }
  return `<h2>${name}</h2><p class="st${warn ? " warn" : ""}">${text}</p>${l.slots ? `<b>${_t("stored")}</b>${slotsOf(l.slots)}` : ""}<div class="rows">${r}</div>` + (l.kind === "depot" ? `<b>${_t("row.only")}</b><div class="chips"><button type="button" data-only="" aria-pressed="${!l.only}">${_t("any")}</button>${GOODS.filter((q) => q === l.only || town.unlocked(q)).map((q) => `<button type="button" data-only="${q}" aria-pressed="${q === l.only}">${crate(q)} ${good(q)}</button>`).join("")}</div>` : "") + (l.kind === "factory" ? `<b>${_t("row.makes")}</b><div class="chips">${Object.keys(RECIPES).filter((q) => town.unlocked(q)).map((q) => `<button type="button" data-make="${q}" aria-pressed="${q === l.make}">${crate(q)} ${good(q)}</button>`).join("")}</div>` : "") + `<button type="button" class="act" data-act="clear">${clearing(l.paid || 0)}</button>`;
}
function stationPanel(s) {
  const near = [...town.stations.values()].filter((o) => town.joined(s, o)), trains = town.trains.list.filter((t) => t.at === s.id || near.some((o) => o.id === t.at)).length, B = C.build, dear = (n) => (town.free ? "" : ` (${cash(n)})`), end = `<button type="button" class="act" data-act="clear">${clearing(town.free ? 0 : town.stationPrice(s))}</button></div>`;
  const line = `<p class="st ${near.length ? "" : "warn"}">${near.length ? _t("st.station", { t: s.n, r: trains }) : _t("st.alone")}</p>`, more = `<button type="button" class="act buy" data-act="track" ${s.n >= 8 ? "disabled" : ""}>${_t("addTrack")}${dear(B.track.cost)}</button>`;
  if (s.pax) { const to = {}; for (const g of s.q) { const o = town.stations.get(g.to), k = o ? o.name || _t("t.halt") : ""; to[k] = (to[k] || 0) + g.n; } return `<h2>${s.name || _t("t.halt")}</h2>${line}<div class="rows">${row2(_t("row.waits"), town.waiting(s)) + Object.entries(to).map(([k, n]) => row2("→ " + k, n)).join("") + row2(_t("row.arrived"), fmt(s.moved)) + row2(_t("row.near"), `${(s.homes || []).length} / ${(s.works || []).length}`)}</div><div class="acts">${more}${end}`; }
  return `<h2>${_t("t.station")}${s.name ? ": " + s.name : ""}</h2>${line}<b>${_t("stored")}</b>${slotsOf(s.slots)}<div class="rows">${row2(_t("moved"), fmt(s.moved)) + row2(_t("row.trucks"), s.busy)}</div><b>${_t("mode")}</b><div class="chips">${["both", "in", "out"].map((q) => `<button type="button" data-mode="${q}" aria-pressed="${q === s.mode}">${_t("mode." + q)}</button>`).join("")}</div><div class="acts">${more}<button type="button" class="act buy" data-act="yard" ${s.slots.length >= town.most(s) ? "disabled" : ""}>${_t("addYard")}${dear(B.yard.cost)}</button>${end}`;
}
function panel() {
  if (sale >= 0) return renderOffer(); if (!sel) return; const { lot: l, station: s, stop: m } = sel; if ((l && town.lots.get(l.id) !== l) || (s && town.stations.get(s.id) !== s) || (m && town.stops.get(m.id) !== m)) return select(null); let h = "";
  if (sel.way) { const w = sel.way; if (w.list.some(([e]) => w.net.edges.get(e.id) !== e)) return select(null); h = wayPanel(w); }
  else { mark(); if (l) h = lotPanel(l); else if (s) h = stationPanel(s); else { const l = town.lines.find((q) => q.stops.some((o) => o.s === m)); h = `<h2>${_t(m.deep ? "k.substop" : "k.stop")}</h2><p class="st ${l ? "" : "warn"}">${l ? _t("st.line", { s: l.stops.length, r: l.trains.length }) : _t("st.noline")}</p><div class="rows">${row2(_t("row.level"), sign(levelOf(m.h))) + row2(_t("row.waits"), Math.floor(m.wait))}</div><button type="button" class="act" data-act="clear">${clearing(town.free ? 0 : town.stopPrice(m))}</button>`; } }
  morph($("panel"), h + `<button type="button" class="x" data-act="close" aria-label="${_t("close")}">✕</button>`);
}
$("panel").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return; const d = b.dataset; if (sale >= 0) { if (d.act === "buy" && town.buyLand(sale)) { sound.play("goal"); haptic(40); toast(_t("land.bought"), false, true); select(null); } else if (d.act === "close") select(null); return; }
  if (!sel) return; if (d.act === "close") return select(null); if (sel.way) { wayClick(d); return panel(); } const { lot: l, station: s, stop: m } = sel;
  if (d.act === "clear") { remember(); town.buy(() => (l ? town.clear(l.x, l.z) : s ? town.clear(s.rect.x, s.rect.z) : town.clear(m.x, m.z, levelOf(m.h)))); sound.play("clear"); return select(null); }
  if (d.make) { town.setMake(l, d.make); sound.play("zone"); } if (d.only !== undefined) { l.only = d.only || null; sound.play("tick"); } if (d.mode) { s.mode = d.mode; sound.play("tick"); }
  if (d.act === "track" || d.act === "yard") { remember(); const r = town.buy(() => (d.act === "track" ? town.addTrack(s) : town.addYard(s)), town.free ? null : C.build[d.act].cost); if (r === true) { built(d.act === "track" ? "road" : "zone"); mark(); } else { forget(); no(r ? r.why : "room", r || null); } } panel();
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

// ---- Signs at the top, demand, speed ---------------------------------------------------------------------------------------------
function setSpeed(s) { speed = s; $("speed").textContent = s === 0 ? "❚❚" : s === 1 ? "▶" : "▶▶"; $("speed").classList.toggle("on", s !== 1); }
$("speed").addEventListener("click", () => { sound.unlock(); setSpeed(speed === 1 ? 3 : speed === 3 ? 0 : 1); sound.play("tick"); }); $("layers").addEventListener("click", () => openLays($("lays").hidden));
$("demand").innerHTML = [["home", "h", "#7be06a"], ["shop", "s", "#7cc4ff"], ["work", "w", "#ffc629"]].map(([k, b, c]) => `<div title="${_t("bar." + k)}" style="--c:${c}"><span id="d-${k}"></span>${_t("bar." + b)}</div>`).join("");
let shown = city.s.cash;
function hud(dt) { if (town.free) return; const c = town.s.cash; shown += (c - shown) * Math.min(1, dt * 9); if (Math.abs(c - shown) < 1) shown = c; $("cash").textContent = cash(shown); $("cash").style.color = c < 0 ? "#ffc9b8" : ""; }
function hudSlow() {
  $("pop").textContent = fmt(town.pop); if (town.free) { $("titleName").textContent = _t("people"); $("flow").textContent = fmt(town.flow); view.arrow.visible = false; return; }
  const net = Object.values(town.money).reduce((a, b) => a + town.perMin(b), 0); $("rate").textContent = (net > -0.5 ? "+" : "") + _t("perMin", { n: brief(net > -0.5 ? Math.max(0, net) : net) }); $("rate").classList.toggle("neg", net < -1); $("titleName").textContent = _t("title." + town.s.title);
  for (const k of ["home", "shop", "work"]) $("d-" + k).style.setProperty("--v", Math.round(town.demand[k] * 100) + "%");
  const g = town.goalAt(), b = $("goal"); b.style.setProperty("--p", g ? Math.round(g.now / g.need * 100) + "%" : "100%"); $("goalText").textContent = g ? _t("goal." + g.id) : _t("goal.all"); $("goalNum").textContent = g ? `${fmt(g.now)}/${fmt(g.need)}` : ""; $("goalHow").textContent = g ? _t("goal." + g.id + ".how") : "";
  // The first steps get an arrow on the map.
  const at = !g || act || level < 0 ? null : g.id === "road" ? [-354, town.ground.road] : g.id === "raw" ? town.ground.spots.filter((s) => (s.type === "forest" || s.type === "fertile") && town.owned(s.x, s.z)).map((s) => [s.x, s.z])[town.s.counts["made.wood"] ? 1 : 0] : null; view.arrow.visible = !!at; if (at) { view.arrow.position.x = at[0]; view.arrow.position.z = at[1]; }
}
$("goal").addEventListener("click", () => { $("goal").classList.toggle("open"); sound.play("tick"); });
// A walk past the sights of the big city: where to look, from how far and from which side.
let sight = -1;
const SIGHTS = [[0, -46, 128, 0.5], [82, -106, 64, 2.4], [0, 62, 84, 0.35], [-290, 8, 150, 0.3], [286, 178, 112, 0.3], [209, 175, 74, 1.85], [-300, 226, 130, 0.3], [345, -90, 140, -0.5], [139, 14, 72, 2.2], [4, 4, 150, 0.35, -3], [-4, -146, 74, 0.6], [153, 266, 78, 0.95], [-18, 0, 440, 0]]; const go = (k) => { const [x, z, dist, az, l = 0] = SIGHTS[k], f = innerWidth < innerHeight ? 1.35 : 1; view.goal = { x, z, dist: dist * f, az }; if (!tool) setLevel(l); };
$("tour").addEventListener("click", () => { sight = (sight + 1) % SIGHTS.length; go(sight); toast(_t("s." + sight), false, true); });

// ---- Labels on the map: money where cargo is used up, what a place is short of, land for sale ----------------------------------------------
const pops = [], needs = new Map();
function pop(e) {
  if (pops.length > 14 || view.dist > 190 || level < 0) return; const same = pops.find((p) => p.x === e.x && p.z === e.z && p.t < 0.5); if (same) { same.amount += e.amount; same.el.lastChild.textContent = "+" + cash(same.amount); return; }
  const el = document.createElement("div"); el.className = "pop"; el.innerHTML = `${e.g ? crate(e.g) : ""}<span>+${cash(e.amount)}</span>`; $("labels").append(el); pops.push({ el, amount: e.amount, t: 0, x: e.x, z: e.z });
}
function labels(dt) {
  for (const p of pops) { p.t += dt; const s = view.project(p.x, 4 + p.t * 3.4, p.z); if (!s || p.t > 1.5) { p.el.remove(); p.dead = true; continue; } p.el.style.transform = `translate(${s[0].toFixed(1)}px,${s[1].toFixed(1)}px) translate(-50%,-50%)`; p.el.style.opacity = Math.min(1, (1.5 - p.t) * 2.5); } for (let i = pops.length; i--;) if (pops[i].dead) pops.splice(i, 1);
  for (const n of needs.values()) { const s = level >= 0 && view.project(n.x, n.h, n.z); n.el.hidden = !s; if (s) n.el.style.transform = `translate(${s[0].toFixed(1)}px,${s[1].toFixed(1)}px)`; }
}
/** What the city wants you to see, nearest first: [key, x, z, height]. */
function findNeeds() {
  const want = new Map(), add = (id, k, x, z, h) => want.set(id, { k, x, z, h, d: Math.hypot(x - view.target.x, z - view.target.z) }); if (!town.free && state === "play") {
    if (view.dist < 170) {
      for (const l of town.lots.values()) { let k = null; const K = LOTS[l.kind]; if (!l.short) l.dry = 0; if (!l.e) k = "road"; else if (l.want) k = "want:" + Object.keys(l.want).find((g) => l.want[g] > 0); else if (l.built >= 1 && K.area && !l.land) k = K.area; else if (l.kind === "factory" && l.short && (l.dry = (l.dry || 0) + 1) > 24) k = "short:" + l.short; else if (l.kind === "port" && l.built >= 1 && !town.ships.reached(l)) k = "port"; else if (l.full) k = "full"; if (k) { const m = view.models && view.models[l.model]; add(l.id, k, l.x, l.z, l.built > 0.5 && m ? m.boundingBox.max.y * 0.8 : 1); } }
      for (const s of town.stations.values()) if (!s.world && ![...town.stations.values()].some((o) => town.joined(s, o))) add(s.id, "rail", s.rect.x, s.rect.z, 3); for (const s of town.stops.values()) if (!town.lines.some((l) => l.stops.some((o) => o.s === s))) add(s.id, "metro", (s.ent || s).x, (s.ent || s).z, 2);
    }
    if (!tool && sale < 0 && view.dist > 70) for (let k = 0; k < town.land.length; k++) if (town.forSale(k)) { const [x, z] = town.middle(k); add("sale" + k, "sale:" + town.landPrice(), x, z, 1); }
  }
  const list = [...want].sort((a, b) => a[1].d - b[1].d).slice(0, 26), on = new Map(list); for (const [id, n] of needs) { const w = on.get(id); if (!w || w.k !== n.k || w.x !== n.x) { n.el.remove(); needs.delete(id); } }
  for (const [id, w] of on) if (!needs.has(id)) { const el = document.createElement("div"), [a, g] = w.k.split(":"); el.className = a === "sale" ? "lot4sale" : "need" + (a === "want" ? " builder" : ""); el.innerHTML = a === "sale" ? `<small>${_t("forSale")}</small>${cash(Number(g))}` : g ? crate(g) : a === "full" ? "!" : svg(a); $("labels").append(el); needs.set(id, { el, ...w }); }
}
const wipeLabels = () => { for (const n of needs.values()) n.el.remove(); needs.clear(); for (const p of pops) p.el.remove(); pops.length = 0; };
// What a bigger town opens: its name in the message, and the button it's under.
const OPENS = { park: "civic", depot: "zone", port: "civic", mine: "land", avenue: "road", furniture: "zone", rail: "rail", school: "civic", well: "land", electronics: "zone", quarry: "land", highway: "road", office: "zone", airport: "civic", streetm: "road", halt: "rail", clinic: "civic", sandpit: "land", metro: "rail", subway: "rail", cars: "zone", land: "" };
function events() {
  for (const e of town.events) {
    if (e.type === "sale") { pop(e); sound.play(e.by === "air" ? "plane" : "coin"); }
    else if (e.type === "depart") { const s = town.stations.get(e.t.from); if (s && view.dist < 150 && Math.hypot(s.rect.x - view.target.x, s.rect.z - view.target.z) < 60) sound.play("train"); }
    else if (e.type === "built" || e.type === "level") { const { l } = e; if (Math.hypot(l.x - view.target.x, l.z - view.target.z) < view.dist * 0.6 + 20) sound.play(e.type); }
    else if (e.type === "goal") { toast(_t("toast.goal", { n: fmt(e.pay) })); sound.play("goal"); haptic(40); }
    else if (e.type === "title") toast(_t("toast.title", { a: _t("title." + (e.n - 1)).toLowerCase(), b: _t("title." + e.n).toLowerCase() }));
    else if (e.type === "unlock" && OPENS[e.id] !== undefined) { toast(_t("toast.unlock", { n: _t("unlock." + e.id) })); if (OPENS[e.id]) { news[OPENS[e.id]] = true; drawBar(); } }
  }
  town.events.length = 0;
}

// ---- The frame loop ---------------------------------------------------------------------------------------------------------------
const perf = new Perf(_t, () => [[_t("perf.vehicles"), town.traffic.list.length], [_t("perf.trains"), town.trains.list.length + town.lines.reduce((a, l) => a + l.trains.length, 0)], [_t("perf.walkers"), town.walkers.length + view.walk.length], [_t("perf.lots"), town.lots.size]]); if (save.fps || /[?&]fps\b/.test(location.search)) perf.show(true);
// The rules run in steps of 0.05 s, however fast the screen is; the view draws in between two steps.
let last = 0, slow = 0, hudT = 0, saveT = 0, rest = 0, stale = false; const STEP = 0.05;
function frame(now) {
  requestAnimationFrame(frame); if (document.hidden || !ready) { last = now; return; } if (state === "menu" && now - last < 32) return;           // the menu needs no 60 frames a second
  const gap = now - last, dt = Math.min(0.1, gap / 1000 || 0.016), t0 = performance.now(); last = now; if (stale) { stale = false; resize(); } const run = state === "play" && !frozen;
  if (state === "play") {
    readKeys(dt); if (run) { rest = Math.min(rest + dt * speed, 0.4); while (rest >= STEP) { town.step(STEP); rest -= STEP; } events(); } hud(dt); if ((hudT -= dt) < 0) { hudT = 0.3; hudSlow(); findNeeds(); panel(); if (!$("cargo").hidden) renderCargo(); }
    if (run && !town.free && (saveT += dt) > 6) { saveT = 0; writeSave(); }
  } else view.az += Math.cos(now / 9000) * dt * 0.012;
  const t1 = performance.now(); view.draw(dt, run ? speed : 0, Math.min(1, rest / STEP)); if (state === "play") { grips(); labels(dt); } perf.frame(now, gap, t1 - t0, performance.now() - t1, view.r, view.quality);
  // A phone that can't keep up gets fewer pixels rather than fewer frames.
  slow = slow * 0.95 + dt * 0.05; if (state === "play" && slow > 0.036 && !frozen && view.quality > 0.55 && now > 6000) { view.quality -= 0.15; slow = 0.02; stale = true; }
}
const putAway = () => { if (state === "play" && !town.free) writeSave(); }; document.addEventListener("visibilitychange", () => { if (document.hidden) putAway(); }); addEventListener("pagehide", putAway);

// ---- Menu, play, nav ----------------------------------------------------------------------------------------------------------------
/** Another town on the screen: your city, or the big one. */
function setTown(t) { town = t; undos = []; lay = view.lay = null; levels = false; for (const g in news) delete news[g]; select(null); setTool(null); setLevel(0); wipeLabels(); if (!t.free) shown = t.s.cash; document.body.classList.toggle("free", t.free); if (ready) view.build(t); home(); }
const home = () => { view.goal = null; view.az = 0.45; view.dist = !town.free && town.lots.size < 4 ? 125 : 150; if (town.free) Object.assign(view.target, { x: -10, z: 30 }); else { let x = 0, z = 0, n = 0; for (const l of town.lots.values()) { x += l.x; z += l.z; n++; } Object.assign(view.target, n > 3 ? { x: x / n, z: z / n } : { x: -344, z: town.ground.road - 6 }); } };
function setState(s) {
  if (s === "menu") putAway(); state = s; document.body.classList.toggle("state-menu", s === "menu"); document.body.classList.toggle("state-play", s === "play"); touches.clear(); act = move = two = null; setTool(null); select(null); openCargo(false); openLays(false); $("menu").hidden = s !== "menu"; if (s === "menu" && town !== city) setTown(city); view.arrow.visible = false; view.lift(s === "menu" ? 0.24 : 0);
  nav.setBack(s === "play" ? () => setState("menu") : undefined, s === "play" ? _t("backToMenu") : undefined); if (s === "menu") { wipeLabels(); lobby(); } else { hudSlow(); $("goal").classList.toggle("open", !town.free && town.s.goal < 3); }
}
/** The finished city: to look round in and try everything, free and never saved. It takes a moment to build, so say so first. */
function visit() {
  $("loading").textContent = _t("big.loading"); $("loading").hidden = false; return new Promise((done) => setTimeout(async () => { const { bigCity } = await import("./src/bigcity.js"), c = bigCity(); if (c.lost.length) console.warn("big city:", c.lost.join("; ")); for (let k = 0; k < 900; k++) { c.town.step(STEP); c.town.events.length = 0; } c.stock(); setTown(c.town); setState("play"); sight = 0; go(0); $("loading").hidden = true; done(c); }, 60));
}
function bigCard() { const b = document.createElement("button"); b.type = "button"; b.id = "big"; b.className = "big"; b.innerHTML = `<b>${_t("big.title")}</b><span>${_t("big.text")}</span>`; b.addEventListener("click", () => { sound.unlock(); visit(); }); return b; }
let told = lost;
function lobby() {
  const started = city.lots.size > 0 || city.s.time > 30, f = [...city.lots.values()].filter((l) => l.kind === "factory").length, t = city.traffic.list.filter((v) => v.kind === "truck").length;
  $("lobby").replaceChildren(GameLobby.play({ eyebrow: _t("lobby.eyebrow"), title: started ? _t("title." + city.s.title) : _t("lobby.new"), text: started ? _t("lobby.text", { n: fmt(city.pop), f, t }) : _t(told ? "lobby.old" : "lobby.first"), action: { label: _t(started ? "resume" : "play"), onClick: () => { sound.unlock(); told = false; setState("play"); } }, stats: started ? [[cash(city.s.cash), _t("lobby.cash")], [fmt(city.pop), _t("lobby.pop")]] : [] }), bigCard());
}
const howTo = [1, 2, 3, 4, 14, 5, 6, 7, 8, 9, 10, 11, 12, 13].map((n) => `<li>${_t("how." + n)}</li>`).join(""); $("howList").innerHTML = howTo;
function newCity(seed) { city = City.start(seed); setTown(city); }
const nav = GameNav.create({
  title: "Freightown",
  items: () => [
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "timer", label: _t("perf"), checked: perf.on, onToggle(on) { save.fps = on; perf.show(on); writeSave(); } },
    { icon: "help", label: _t("how"), html: `<ul class="howto">${howTo}</ul>` },
    state === "menu" && GameNav.language(),
    town.free ? { icon: "restart", label: _t("big.again"), onSelect() { setTool(null); visit(); } } : { icon: "restart", label: _t("newMap"), onSelect() { if (confirm(_t("newMap.ask"))) { newCity(newSeed()); writeSave(); setState("play"); } } },
  ],
});
document.body.append(GameNav.bar(nav));

// ---- ?dev: money, everything open, a fast clock, and a city built by the autoplayer -------------------------------------------------------
if (DEV) {
  $("dev").hidden = false; $("dev").innerHTML = '<button data-d="cash">+$50k</button><button data-d="open">unlock</button><button data-d="fast">×12</button><button data-d="bot">bot +5 min</button><button data-d="night">+¼ day</button><button data-d="land">all land</button>'; let bot = null;
  $("dev").addEventListener("click", async (e) => {
    const d = e.target.dataset.d; if (d === "fast") setSpeed(speed === 12 ? 1 : 12); if (d === "night") view.clock += 0.25; if (town.free) return;
    if (d === "cash") city.s.cash += 50000; if (d === "open") city.s.all = true; if (d === "land") { city.land.fill(1); city.ver++; }
    if (d === "bot") { const { Bot } = await import("./src/bot.js"); if (!bot || bot.c !== city) bot = new Bot(city); bot.run(300); writeSave(); }
  });
}
// For the tests (tests/freightown) and the cover (scripts/freightown-cover.mjs).
window.Freightown = { get city() { return city; }, get town() { return town; }, get state() { return state; }, get ready() { return ready; }, get tool() { return tool; }, get sel() { return sel; }, get level() { return level; }, get draft() { return draft; }, get undos() { return undos.length; }, view, perf, setState, setTool, setTown, setLevel, setLay, setSpeed, newCity, visit, go, writeSave, freeze(on = true) { frozen = on; }, noSave() { keep = false; }, screen: (x, z, h = 0) => view.project(x, h, z) };
document.body.classList.toggle("free", false); home(); setState("menu"); requestAnimationFrame(frame);
view.load(new URL("models/town.glb", import.meta.url).href).then(() => { view.build(town); ready = true; $("loading").hidden = true; }).catch((e) => { console.error(e); $("loading").textContent = _t("err.models"); });
