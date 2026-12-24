// Freightown demo: the page. Starts from the same city every time (city.js), lets you build in it with every tool, and
// never writes anything to storage: a reload is a fresh start. Touches, toolbar, panels; the rules are in town.js.
import { demoCity } from "./city.js";
import { LOTS, RECIPES, HEAP } from "./town.js";
import { KINDS, TRAMS, HIGH, levelOf, slopeOf } from "./net.js";
import { View } from "./view.js";
import { Perf } from "../src/perf.js";
import { Sound } from "../src/audio.js";
import { CONFIG } from "../src/config.js";

const _t = I18n.t, $ = (id) => document.getElementById(id), fmt = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, I18n.lang === "nl" ? "." : ","), good = (g) => _t("good." + g), crate = (g) => `<i class="crate" style="--c:${CONFIG.goods[g].color}"></i>`;
const view = new View($("cv")), sound = new Sound(); let town = null, ready = false, speed = 1, frozen = false, sel = null, tool = null, tray = null, level = 0, straight = false, oneway = false, fine = false, draft = null, undos = [], sight = -1;
function fresh() { const c = demoCity(); town = c.town; window.FreightDemo && (window.FreightDemo.lost = c.lost); if (c.lost.length) console.warn("demo city:", c.lost.join("; ")); for (let k = 0; k < 900; k++) { town.step(0.05); town.events.length = 0; } c.stock(); undos = []; select(null); setLevel(0); if (ready) view.build(town); return c.lost; }
const resize = () => view.resize(innerWidth, innerHeight); addEventListener("resize", resize); resize();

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
I.road = I.street; I.land = I.farm; I.sandpit = I.quarry; I.office3 = I.office;
const GROUPS = { road: ["street", "avenue", "highway", "ramp", "streetm", "avenuem"], zone: ["home", "flats", "tower", "sky", "shop", "mall", "office", "office4", "factory"], land: ["farm", "field", "lumber", "wood", "mine", "well", "quarry", "sandpit"], rail: ["rail", "station", "halt", "metro", "subway", "stop"], civic: ["park", "school", "clinic", "airport"], clear: null };
// Tools that lay a kind of road with something in it, and what can be one way.
const WITH = { streetm: ["street", "lane"], avenuem: ["avenue", "mid"] }, ONE = new Set(["street", "avenue", "highway", "rail", "streetm", "avenuem"]), base = (t) => (WITH[t] ? WITH[t][0] : t), extra = () => ({ ...(oneway && ONE.has(tool) ? { one: true } : {}), ...(WITH[tool] ? { tram: WITH[tool][1] } : {}) });
const TIPS = new Set(["streetm", "avenuem", "station", "halt", "stop", "field", "wood", "clear"]), TINT = { road: "#5d626b", zone: "#3fa336", land: "#a5672f", rail: "#c9503f", civic: "#1d64b0", clear: "#d63a2f" }, ROW = new Set(["home", "flats", "shop", "office", "park", "tower", "sky", "office4", "mall", "factory"]), svg = (n) => `<svg viewBox="0 0 24 24" aria-hidden="true">${I[n]}</svg>`;
const groupOf = (t) => Object.keys(GROUPS).find((g) => (GROUPS[g] ? GROUPS[g].includes(t) : g === t));
function drawBar() { $("bar").innerHTML = Object.keys(GROUPS).map((g) => `<button type="button" data-g="${g}" class="${tray === g || (tool && groupOf(tool) === g) ? "on" : ""}">${svg(g)}<span>${_t("demo.g." + g)}</span></button>`).join(""); }
$("bar").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; const g = b.dataset.g; sound.unlock(); sound.play("tick"); select(null); if (!GROUPS[g]) return setTool(tool === g ? null : g); const same = tray === g || (tool && groupOf(tool) === g); setTool(null); if (!same) { tray = g; showTray(); } });
function showTray() { $("tray").hidden = !tray; drawBar(); if (tray) $("tray").innerHTML = GROUPS[tray].map((t) => `<button type="button" data-t="${t}" style="--c:${TINT[tray]}">${svg(t)}<span>${_t("demo.t." + t)}</span></button>`).join(""); }
$("tray").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) { sound.play("tick"); setTool(b.dataset.t); } });
function setTool(t) {
  tool = t; tray = null; act = null; draft = null; view.plan(null); view.ghost(null); $("tray").hidden = true; $("hand").hidden = !t; const K = KINDS[base(t)], [lo, hi] = reach();
  // A tool starts on the level you look at when it can work there; what stands on the ground is built from above.
  setLevel(level >= lo && level <= hi && !(t === null && level > 0) ? level : K && K.whole ? hi : t === "metro" ? lo : 0);
  if (t) { $("hand").style.setProperty("--c", TINT[groupOf(t)]); $("handName").textContent = _t("demo.t." + t); $("handTip").textContent = _t("demo.tip." + (KINDS[t] || TIPS.has(t) ? t : ROW.has(t) ? "row" : "one")); info(null); $("undo").disabled = !undos.length; } buttons(); drawBar();
}
/** Which buttons a tool has, and which it has while you fine-tune. */
function buttons() { const K = !!KINDS[base(tool)], d = !!draft; $("straight").hidden = !K; $("oneway").hidden = !ONE.has(tool); $("fine").hidden = !K || d; $("undo").hidden = $("handDone").hidden = $("handTip").hidden = d; $("ends").hidden = $("grips").hidden = $("cancel").hidden = $("build").hidden = !d; for (const [k, v] of [["straight", straight], ["oneway", oneway], ["fine", fine]]) $(k).setAttribute("aria-pressed", String(v)); }

// ---- Levels ----------------------------------------------------------------------------------------------------------------
// The level you look at is also the one you build on: 1 and 2 are bridges, 0 is the ground, -1 and -2 tunnels for roads and
// rails, -3 to -5 the subway's.
const sign = (n) => (n > 0 ? "+" : n < 0 ? "−" : "") + Math.abs(n), reach = () => (KINDS[base(tool)] ? KINDS[base(tool)].levels : tool === "stop" || tool === "clear" ? [-5, 2] : tool ? [0, 0] : [-5, 0]);
let levels = false; function setLevel(n) {
  const [lo, hi] = reach(); level = Math.max(lo, Math.min(hi, n)); view.setLevel(level); if (sel && (sel.stop ? !!sel.stop.deep === (level >= 0) && level < 0 : sel.way ? !tool && Math.abs(midLevel(sel.way.net, sel.way.list) - level) > (level < 0 ? 0 : 9) : level < 0)) select(null); const K = KINDS[base(tool)]; view.peek = K && K.net !== "metro" ? -4.2 : tool === "stop" || (K && K.whole) ? -99 : 0;
  $("lev").hidden = !(levels || level < 0 || (tool && lo < hi)); $("lev").className = "hud" + (level < -2 ? " sub" : level < 0 ? " deep" : ""); $("levNo").textContent = sign(level); $("levName").textContent = _t("demo.lv." + (level > 0 ? "up" : level < -2 ? "sub" : level < 0 ? "deep" : "0")); $("levUp").disabled = level >= hi; $("levDown").disabled = level <= lo; document.querySelector("[data-lay=levels]").setAttribute("aria-pressed", String(levels || level < 0)); $("layers").classList.toggle("on", !!view.lay || levels || level < 0);
}
const step = (by) => { if (act) return; setLevel(level + by); sound.play("tick"); }; $("levUp").addEventListener("click", () => step(1)); $("levDown").addEventListener("click", () => step(-1));
const openLays = (on) => { $("lays").hidden = !on; $("layers").setAttribute("aria-expanded", String(on)); };
$("lays").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; sound.play("tick"); if (b.dataset.lay === "levels") { levels = !(levels || level < 0); setLevel(levels ? level : 0); } else { view.lay = view.lay ? null : "traffic"; b.setAttribute("aria-pressed", String(!!view.lay)); setLevel(level); } openLays(false); });
const info = (why, p = null) => { $("handInfo").textContent = why ? wrong(why, p) : p ? sizes(p) : ""; $("handInfo").classList.toggle("bad", !!why); };
/** What's wrong with a plan, and what would do. */
const wrong = (why, p) => (why === "ramps2" ? _t("demo.no.ramps2", { n: p.need, m: p.have }) : _t("demo.no." + why)) + (why === "steep" && p && p.curve ? ` (${Math.round(p.curve.len)} → ${Math.ceil(Math.abs(p.a.h - p.b.h) / slopeOf(KINDS[p.kind]))})` : "");
/** Its size in numbers: how long, how steep, how sharp a bend. */
const sizes = (p) => { const L = p.curve.len, k = Math.round((p.b.h - p.a.h) / L * 100), R = p.curve.radius; return [_t("demo.num.len", { n: Math.round(L) }), k ? _t("demo.num.slope", { n: Math.abs(k) + "% " + (k > 0 ? "↑" : "↓") }) : "", R < 200 ? _t("demo.num.bend", { n: Math.round(R) }) : ""].filter(Boolean).join(" · "); };
$("handDone").addEventListener("click", () => { setTool(null); sound.play("tick"); });
$("straight").addEventListener("click", () => { straight = !straight; if (draft) { draft.mid = null; redraft(); } buttons(); sound.play("tick"); }); $("oneway").addEventListener("click", () => { oneway = !oneway; buttons(); if (draft) redraft(); sound.play("tick"); }); $("fine").addEventListener("click", () => { fine = !fine; buttons(); sound.play("tick"); });
/** Takes back the last change; the stretch of road you have in hand is then what it was before it. */
function undo() { const o = undos.pop(); if (o) { town.undo(o); sound.play("clear"); view.point(null); const w = o.way, list = sel && sel.way ? (w || sel.way).ids.map(([i, d]) => [sel.way.net.edges.get(i), d]).filter(([e]) => e) : []; if (sel && sel.way) { if (level < 0 && list.length) setLevel(Math.min(0, midLevel(sel.way.net, list))); hold2(list.length ? sel.way.net : null, list); } } $("undo").disabled = !undos.length; }
$("undo").addEventListener("click", undo);
const remember = () => { undos.push({ ...town.snapshot(), way: sel && sel.way }); if (undos.length > 15) undos.shift(); $("undo").disabled = false; }, forget = () => { undos.pop(); $("undo").disabled = !undos.length; };
let toastT = 0; function toast(s, bad) { const e = $("toast"); e.textContent = s; e.className = "on" + (bad ? " bad" : ""); clearTimeout(toastT); toastT = setTimeout(() => (e.className = ""), 2600); }
const no = (why, p = null) => { toast(wrong(why, p), true); sound.play("no"); Platform.haptic && Platform.haptic(25); };

/** A change that can't be made: why, and where. */
const refuse = (r) => {
  no(r.why === "room" ? "wider" : r.why, r); view.point(r); const q = view.project(r.x, r.h || 0, r.z), low = $("panel").hidden ? innerHeight - 90 : $("panel").getBoundingClientRect().top;
  if (!q || q[0] < 20 || q[0] > innerWidth - 70 || q[1] < 70 || q[1] > low - 20) { const d = view.dist * 0.17; view.goal = { x: r.x + Math.sin(view.az) * d, z: r.z + Math.cos(view.az) * d }; }     // bring it above the panel
}, lost = (n) => { if (n) toast(_t(n > 1 ? "demo.left" : "demo.left1", { n })); };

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
  const p = here(e); if (!p) return; const K = KINDS[base(tool)]; act = { from: p, path: [p], n: 0 };
  if (K) { act.A = grab(e.clientX, e.clientY, true); act.path = [[act.A.x, act.A.z]]; }
  else if (tool === "clear") { remember(); wipe(p); } else if (tool === "field" || tool === "wood") { /* a box from here */ } else { if (ROW.has(tool)) { remember(); row(p, true); } else preview(p); }
}
function drag(e) {
  const p = here(e); if (!p) return; const K = KINDS[base(tool)], q = act.path[act.path.length - 1]; if (K) { if (Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.8) return; act.path.push([p[0], p[1]]); if (act.path.length > 160) act.path = act.path.filter((_, i) => i % 2 === 0 || i === act.path.length - 1); act.B = grab(e.clientX, e.clientY, false); planWay(); }
  else if (tool === "clear") wipe(p); else if (tool === "field" || tool === "wood") { act.area = town.areaSpot(tool, act.from, p); view.ghost([act.area]); info(act.area.ok ? null : act.area.small ? "small" : "taken"); } else if (ROW.has(tool)) { const d = Math.hypot(p[0] - q[0], p[1] - q[1]), n = Math.max(1, Math.ceil(d / 1.5)); for (let k = 1; k <= n; k++) row([q[0] + (p[0] - q[0]) * k / n, q[1] + (p[1] - q[1]) * k / n]); act.path = [[p[0], p[1]]]; } else preview(p);
}
function planWay() {
  const { A, B, path } = act, p = act.plan = town.plan(base(tool), [[A.x, A.z], ...path.slice(1, -1), [B.x, B.z]], { snaps: [joined(A), joined(B)], straight }); view.plan(p, KINDS[base(tool)].half, oneway && ONE.has(tool)); info(p.ok ? null : p.why, p); if (Math.floor(p.curve.len / 4) !== act.n) { act.n = Math.floor(p.curve.len / 4); sound.play("tick"); }
}

// ---- Fine-tuning: the plan stays on the map with a grip at both ends and in the middle, until you build it ---------------------
/** `mid`: how far the middle lies from halfway between the ends, along and beside the line between them; null follows by itself. */
function openDraft(a) {
  const p = a.plan, o = p.curve.at(p.curve.len / 2), dx = p.b.x - p.a.x, dz = p.b.z - p.a.z, l2 = dx * dx + dz * dz, x = o.x - (p.a.x + p.b.x) / 2, z = o.z - (p.a.z + p.b.z) / 2, u = (x * dx + z * dz) / l2, v = (z * dx - x * dz) / l2;
  draft = { A: { ...a.A }, B: { ...a.B, x: p.b.x, z: p.b.z }, mid: p.tied || straight || Math.abs(v) < 0.03 ? null : [u, v], plan: p }; redraft(); buttons();
}
function redraft() {
  const { A, B, mid } = draft, dx = B.x - A.x, dz = B.z - A.z, via = mid ? [(A.x + B.x) / 2 + dx * mid[0] - dz * mid[1], (A.z + B.z) / 2 + dz * mid[0] + dx * mid[1]] : null, p = draft.plan = town.plan(base(tool), [[A.x, A.z], [B.x, B.z]], { snaps: [joined(A), joined(B)], via, straight: straight && !via, exact: true });
  view.plan(p, KINDS[base(tool)].half, oneway && ONE.has(tool)); info(p.ok ? null : p.why, p); $("build").disabled = !p.ok; const [lo, hi] = KINDS[base(tool)].levels;
  for (const k of ["A", "B"]) { const o = draft[k], h = o.on ? p[k === "A" ? "a" : "b"].h : o.h, n = Math.round(h / HIGH * 10) / 10, row = document.querySelector(`#ends [data-end=${k}]`), [dn, up] = row.querySelectorAll("button"), g = document.querySelector(`[data-grip=${k}]`); row.querySelector("b").textContent = g.firstChild.textContent = sign(n); dn.disabled = o.on || n <= lo; up.disabled = o.on || n >= hi; g.classList.toggle("on", o.on); g.setAttribute("aria-label", _t(k === "A" ? "demo.start" : "demo.end")); } document.querySelector("[data-grip=M]").setAttribute("aria-label", _t("demo.middle"));
}
function closeDraft(build) { const p = draft && draft.plan; if (!p) return; if (build) { if (!p.ok) return no(p.why, p); remember(); town.lay(p, extra()); sound.play("road"); Platform.haptic && Platform.haptic(12); } else sound.play("tick"); draft = null; view.plan(null); info(null); buttons(); $("undo").disabled = !undos.length; }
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
  remember(); const r = town.rebuild(net, [[e, 1]], want); if (r.ok) { sound.play("road"); Platform.haptic && Platform.haptic(12); lost(r.left); } else { forget(); refuse(r); }
}
function preview(p) { const s = tool === "station" ? town.stationSpot(p[0], p[1]) : tool === "halt" ? town.stationSpot(p[0], p[1], 2, undefined, true) : tool === "stop" ? town.stopSpot(p[0], p[1], level || null) : town.spot(tool, p[0], p[1]); act.spot = s; view.ghost(s ? (s.ent && level >= 0 ? [{ ...s.ent, ok: s.ok }, s] : [s]) : null); info(s ? (s.ok ? null : s.why || "room") : tool === "stop" ? "track" : "road"); }
function row(p, first) { const s = town.spot(tool, p[0], p[1]); if (!s || !s.ok || Math.hypot(s.x - p[0], s.z - p[1]) > Math.max(s.d, 6)) { if (first) act.miss = s ? "room" : "road"; return; } town.put(tool, s); act.n++; act.miss = null; sound.play("zone"); Platform.haptic && Platform.haptic(8); }
function wipe(p) { const o = town.at(p[0], p[1], level); if (o && !(o.station && act.gone === o.station) && town.clear(p[0], p[1], level)) { act.n++; sound.play("clear"); } }
function finish() {
  const a = act; act = null; view.plan(null); view.ghost(null); info(null); const K = KINDS[base(tool)];
  if (K) {
    if (!a.plan || (a.plan.curve.len < 2.5 && a.path.length < 4)) { const o = town.at(...a.from, level); if (o && o.edge && !o.edge.own && ONE.has(tool) && o.net === town.nets[K.net]) turnInto(o); return; }
    if (fine && a.plan.curve.len > 2.5) return openDraft(a); if (!a.plan.ok) return no(a.plan.why, a.plan); remember(); town.lay(a.plan, extra()); sound.play("road"); Platform.haptic && Platform.haptic(12);
  } else if (tool === "clear" || ROW.has(tool)) { if (!a.n) { forget(); if (a.miss) no(a.miss); } }
  else if (tool === "field" || tool === "wood") { if (!a.area) return; if (!a.area.ok) return no(a.area.small ? "small" : "taken"); remember(); town.putArea(a.area); sound.play("zone"); }
  else { const s = a.spot; if (!s) return no(tool === "stop" ? "track" : "road"); if (!s.ok) return no(s.why || "room"); remember(); if (tool === "station" || tool === "halt") town.putStation(s); else if (tool === "stop") town.putStop(s); else town.put(tool, s); sound.play("zone"); Platform.haptic && Platform.haptic(12); }
}
el.addEventListener("pointerdown", (e) => {
  sound.unlock(); if (!ready) return; e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch (x) { /* a made-up pointer in a test */ } touches.set(e.pointerId, [e.clientX, e.clientY]);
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
el.addEventListener("wheel", (e) => { e.preventDefault(); view.zoom(Math.exp(e.deltaY * 0.0012), e.shiftKey ? e.deltaY * 0.002 : 0, e.clientX, e.clientY); }, { passive: false });
const keys = new Set(); addEventListener("keydown", (e) => { if (e.ctrlKey || e.metaKey) return; keys.add(e.key.toLowerCase()); if (e.key === "PageUp" || e.key === "PageDown") { if (!$("lev").hidden) step(e.key === "PageUp" ? 1 : -1); } if (e.key === "Enter" && draft && !e.target.closest("button")) closeDraft(true); if (e.key === "Escape") { if (draft) closeDraft(false); else if (tool || tray) { tray = null; setTool(null); } else select(null); } }); addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase())); addEventListener("blur", () => keys.clear());
function readKeys(dt) { if (!keys.size) return; const s = view.dist * dt * 0.8, k = (a, b) => (keys.has(a) || keys.has(b) ? 1 : 0), x = k("d", "arrowright") - k("a", "arrowleft"), z = k("s", "arrowdown") - k("w", "arrowup"); if (x || z) { view.goal = null; view.target.x += (x * Math.cos(view.az) + z * Math.sin(view.az)) * s; view.target.z += (z * Math.cos(view.az) - x * Math.sin(view.az)) * s; } view.az += (k("e", "e") - k("q", "q")) * dt * 1.4; }

// ---- What you tapped -------------------------------------------------------------------------------------------------------------
function tap(x, y) { if (tool) return; if (tray) { tray = null; showTray(); return; } const o = view.over(x, y); if (o && o.edge && !o.edge.own) { reachOut(o); sound.play("tick"); return; } select(o && (o.lot || o.station || o.stop) ? o : null); if (sel) sound.play("tick"); }

// ---- A stretch of road or track: another kind, another level, one way, metro track in it ----------------------------------------------
/** Tap a road for the piece between two junctions, and further along the same road to take what lies between as well. */
function reachOut({ edge: e, net }) {
  const w = sel && sel.way; let list = net.run(e); if (w && w.net === net && w.list[0][0].kind === e.kind) {
    const all = net.run(w.list[0][0], true), at = (f) => all.findIndex((q) => q[0] === f), K = [...w.list, ...list].map((q) => at(q[0])); if (!w.list.some((q) => q[0] === e) && K.every((k) => k >= 0)) list = all.slice(Math.min(...K), Math.max(...K) + 1);
  } hold2(net, list);
}
const midLevel = (net, list) => { const L = net.line(list), q = L.seg(L.len / 2), u = L.len / 2 - q.at; return levelOf(net.h(q.e, q.dir > 0 ? u : q.e.curve.len - u)); };
function hold2(net, list) { select(net && list.length ? { way: { net, list, ids: list.map(([e, d]) => [e.id, d]) } } : null); }
/** Does something to the stretch you hold, all of it or nothing. */
function change(f, sound2 = "road") {
  const { net, list } = sel.way; remember(); const r = f(net, list); if (!r.ok) { forget(); refuse(r); return; } sound.play(sound2); Platform.haptic && Platform.haptic(12); view.point(null); if (level < 0) { const n = midLevel(net, r.list); hold2(net, r.list); setLevel(Math.min(0, n)); } hold2(net, r.list); lost(r.left);
}
function wayPanel({ net, list }) {
  const E = list.map((q) => q[0]), e = E[0], road = net === town.roads, same = (f) => (E.every((q) => f(q) === f(e)) ? f(e) : undefined), kind = same((q) => q.kind), len = Math.round(net.line(list).len), lv = midLevel(net, list), [lo, hi] = e.k.levels, one = same((q) => !!q.one), tram = same((q) => q.tram || null), can = road && kind !== "ramp", chip = (k, v, on, text) => `<button type="button" data-${k}="${v}" aria-pressed="${!!on}">${text}</button>`;
  const all = net.run(e, true).length, more = all > 1 && E.length === net.run(e).length, line = net === town.metro && town.lines.find((l) => l.legs.some((q) => q[0] === e));
  const seg = (label, ...c) => `<div class="chips seg" role="group" aria-label="${label}">${c.join("")}</div>`;
  return `<div class="top"><div><h2>${_t("demo.t." + kind)}</h2><p class="st">${_t("demo.num.len", { n: len })}${line ? " · " + _t("demo.st.line", { s: line.stops.length, r: line.trains.length }) : ""}</p></div><button type="button" data-act="undo" ${undos.length ? "" : "disabled"}>${_t("demo.undo")}</button><button type="button" data-act="gone">${_t("demo.g.clear")}</button></div>`
    + `<div class="lift">${all > 1 ? `<div class="chips seg">${chip("part", "one", all !== E.length, _t("demo.w.piece")) + chip("part", "all", all === E.length, _t("demo.w.whole"))}</div>` : `<b>${_t("demo.row.level")}</b>`}<button type="button" data-lift="-1" aria-label="${_t("demo.lev.down")}" ${lv <= lo ? "disabled" : ""}>▼</button><output aria-label="${_t("demo.row.level")}">${sign(lv)}</output><button type="button" data-lift="1" aria-label="${_t("demo.lev.up")}" ${lv >= hi ? "disabled" : ""}>▲</button></div>`
    + (can ? seg(_t("demo.w.kind"), ...["street", "avenue", "highway"].map((k) => chip("kind", k, k === kind, _t("demo.t." + k)))) : "")
    + (can || net === town.rails ? seg(_t("demo.w.dir"), chip("one", 0, one === false, "⇄ " + _t("demo.w.both")), chip("one", 1, one, "→ " + _t("demo.w.one")), ...(one ? [chip("one", -1, false, "↺ " + _t("demo.w.turn"))] : [])) : "")
    + (can && kind !== "highway" ? seg(_t("demo.w.tram"), chip("tram", "", tram === null, _t("demo.w.none")), chip("tram", "lane", tram === "lane", _t("demo.w.lane")), chip("tram", "mid", tram === "mid", _t("demo.w.mid"))) : "") + (more ? `<p class="st hint">${_t("demo.w.hint")}</p>` : "");
}
function wayClick(d) {
  const { net, list } = sel.way, e = list[0][0]; if (d.part) { hold2(net, net.run(list[Math.floor(list.length / 2)][0], d.part === "all")); sound.play("tick"); }
  if (d.lift) change((n, l) => town.relevel(n, l, midLevel(n, l) + Number(d.lift)));
  if (d.kind && !list.every((q) => q[0].kind === d.kind)) change((n, l) => town.rebuild(n, l, { kind: d.kind }));
  if (d.one !== undefined) { const v = Number(d.one); if (v < 0 || !list.every((q) => !!q[0].one === !!v)) change((n, l) => town.rebuild(n, l, { one: v < 0 ? -list[0][1] : v })); }
  if (d.tram !== undefined && !list.every((q) => (q[0].tram || "") === d.tram)) change((n, l) => town.rebuild(n, l, { tram: d.tram || null, ...(d.tram && !(l.every(([q]) => (TRAMS[q.kind] || []).includes(d.tram))) ? { kind: "avenue" } : {}) }), "road");
  if (d.act === "undo") undo(); if (d.act === "gone") { remember(); town.remove(net, list); sound.play("clear"); hold2(null); } void e;
}
function select(o) { sel = o; $("panel").hidden = !o; $("panel").innerHTML = ""; view.stretch(o && o.way ? o.way.net : null, o && o.way ? o.way.list : null); if (!o || o.way) { view.select(null); if (o) panel(); return; } const r = o.lot || (o.station ? o.station.rect : o.stop.deep && level >= 0 ? o.stop.ent : o.stop); view.select(r); panel(); }
const row2 = (a, b) => `<div><span>${a}</span><b>${b}</b></div>`;
function panel() {
  if (!sel) return; const { lot: l, station: s, stop: m } = sel; if ((l && town.lots.get(l.id) !== l) || (s && town.stations.get(s.id) !== s) || (m && town.stops.get(m.id) !== m)) return select(null); let h = "", key;
  if (sel.way) { const w = sel.way; if (w.list.some(([e]) => w.net.edges.get(e.id) !== e)) return select(null); h = wayPanel(w); }
  else if (l) {
    const K = LOTS[l.kind], g = town.makes(l), title = l.kind === "factory" ? _t("kind." + RECIPES[l.make].kind) : _t("demo.t." + l.kind), warn = !l.e ? _t("demo.noRoad") : K.area && !l.land ? _t("demo.noLand") : l.far && town.pace(l) < 0.6 ? _t("demo.noCrew") : ""; let rows = ""; if (K.people) rows += row2(_t("row.people"), K.people); if (K.area) rows += row2(_t("demo.row.land"), Math.round(l.land / 10) * 10 + " m²"); if (K.makes) rows += row2(crate(g) + " " + good(g), K.area ? Math.min(12, l.land / 34).toFixed(1) + " " + _t("demo.flow") : K.rate + " " + _t("demo.flow")); if (g) rows += row2(crate(g) + " " + _t("row.ready"), Math.floor(l.out)); for (const i in l.kind === "factory" ? RECIPES[l.make].in : K.uses || {}) rows += row2(crate(i) + " " + good(i), Math.floor(l.stock[i] || 0)); if (l.px || l.far) rows += row2(_t("demo.row.crew"), `${Math.floor(l.crew || 0)} / ${town.seats(l)}`); if (K.trucks) rows += row2(_t("demo.row.trucks"), l.busy + " / " + K.trucks);
    h = `<h2>${title}</h2><p class="st ${warn ? "warn" : ""}">${warn}</p><div class="rows">${rows}</div>` + (l.kind === "factory" ? `<b>${_t("demo.makes")}</b><div class="chips">${Object.keys(RECIPES).map((q) => `<button type="button" data-make="${q}" aria-pressed="${q === l.make}">${crate(q)} ${good(q)}</button>`).join("")}</div>` : "");
  } else if (s) {
    const near = [...town.stations.values()].filter((o) => town.joined(s, o)), trains = town.trains.list.filter((t) => t.at === s.id || near.some((o) => o.id === t.at)).length;
    const line = `<p class="st ${near.length ? "" : "warn"}">${near.length ? _t("demo.st.station", { t: s.n, r: trains }) : _t("demo.st.alone")}</p>`, more = `<button type="button" class="act buy" data-act="track" ${s.n >= 8 ? "disabled" : ""}>${_t("demo.addTrack")}</button>`;
    if (s.pax) { const to = {}; for (const g of s.q) { const o = town.stations.get(g.to), k = o ? o.name || _t("demo.k.halt") : ""; to[k] = (to[k] || 0) + g.n; } h = `<h2>${s.name || _t("demo.k.halt")}</h2>${line}<div class="rows">${row2(_t("demo.row.waits"), town.waiting(s)) + Object.entries(to).map(([k, n]) => row2("→ " + k, n)).join("") + row2(_t("demo.row.arrived"), fmt(s.moved)) + row2(_t("demo.row.near"), `${(s.homes || []).length} / ${(s.works || []).length}`)}</div><div class="acts">${more}</div>`; }
    else h = `<h2>${_t("demo.k.station")}${s.name ? ": " + s.name : ""}</h2>${line}<b>${_t("demo.stored")}</b><div class="slots">${s.slots.map((q) => `<div style="--c:${q.g ? CONFIG.goods[q.g].color : "transparent"};--p:${Math.round(q.n / HEAP * 100)}%"><span>${q.g ? good(q.g) + " " + Math.round(q.n) : _t("demo.empty")}</span></div>`).join("")}</div><div class="rows">${row2(_t("demo.moved"), fmt(s.moved)) + row2(_t("demo.row.trucks"), s.busy)}</div><b>${_t("demo.mode")}</b><div class="chips">${["both", "in", "out"].map((q) => `<button type="button" data-mode="${q}" aria-pressed="${q === s.mode}">${_t("demo.mode." + q)}</button>`).join("")}</div><div class="acts">${more}<button type="button" class="act buy" data-act="yard" ${s.slots.length >= town.most(s) ? "disabled" : ""}>${_t("demo.addYard")}</button></div>`;
  } else { const l = town.lines.find((q) => q.stops.some((o) => o.s === m)); h = `<h2>${_t(m.deep ? "demo.k.substop" : "demo.k.stop")}</h2><p class="st ${l ? "" : "warn"}">${l ? _t("demo.st.line", { s: l.stops.length, r: l.trains.length }) : _t("demo.st.noline")}</p><div class="rows">${row2(_t("demo.row.level"), sign(levelOf(m.h))) + row2(_t("demo.row.waits"), Math.floor(m.wait))}</div>`; }
  h += `<button type="button" class="x" data-act="close" aria-label="${_t("close")}">✕</button>`; key = h; if ($("panel").dataset.key !== key || !$("panel").innerHTML) { const top = $("panel").scrollTop; $("panel").dataset.key = key; $("panel").innerHTML = h; $("panel").scrollTop = top; }
}
$("panel").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b || !sel) return; const d = b.dataset; if (d.act === "close") return select(null); if (sel.way) { wayClick(d); return panel(); } if (d.make) { town.setMake(sel.lot, d.make); sound.play("zone"); } if (d.mode) { sel.station.mode = d.mode; sound.play("tick"); } if (d.act === "track") { remember(); if (town.addTrack(sel.station)) { sound.play("road"); view.select(sel.station.rect); } else { forget(); no("room"); } } if (d.act === "yard") { remember(); if (town.addYard(sel.station)) sound.play("zone"); else forget(); } panel(); });

// ---- The rest of the page ------------------------------------------------------------------------------------------------------------
const setSpeed = (s) => { speed = s; $("speed").textContent = s === 0 ? "❚❚" : s === 1 ? "▶" : "▶▶"; $("speed").classList.toggle("on", s !== 1); };
$("speed").addEventListener("click", () => { sound.unlock(); setSpeed(speed === 1 ? 3 : speed === 3 ? 0 : 1); }); $("layers").addEventListener("click", () => openLays($("lays").hidden));
// A walk past what's new here: where to look, from how far and from which side.
const SIGHTS = [[0, -46, 128, 0.5], [82, -106, 64, 2.4], [0, 62, 84, 0.35], [-290, 8, 150, 0.3], [286, 178, 112, 0.3], [209, 175, 74, 1.85], [-300, 226, 130, 0.3], [345, -90, 140, -0.5], [139, 14, 72, 2.2], [4, 4, 150, 0.35, -3], [-4, -146, 74, 0.6], [-18, 0, 440, 0]]; const go = (k) => { const [x, z, dist, az, l = 0] = SIGHTS[k], f = innerWidth < innerHeight ? 1.35 : 1; view.goal = { x, z, dist: dist * f, az }; if (!tool) setLevel(l); };
$("tour").addEventListener("click", () => { sight = (sight + 1) % SIGHTS.length; go(sight); toast(_t("demo.s." + sight)); });
// The frame rate: a switch in the menu, or ?fps in the address. Not remembered, like everything here.
const perf = new Perf(_t, () => (town ? [[_t("perf.vehicles"), town.traffic.list.length], [_t("perf.trains"), town.trains.list.length + town.lines.reduce((a, l) => a + l.trains.length, 0)], [_t("perf.walkers"), town.walkers.length + view.walk.length], [_t("perf.lots"), town.lots.size]] : [])); if (/[?&]fps\b/.test(location.search)) perf.show(true);
const how = `<ul class="howto">${[1, 9, 10, 2, 7, 8, 3, 4, 5, 6].map((n) => `<li>${_t("demo.how." + n)}</li>`).join("")}</ul>`;
const nav = GameNav.create({ title: "Freightown", items: () => [{ icon: "help", label: _t("demo.help"), html: how }, { icon: "sound", label: _t("demo.sound"), checked: sound.on, onToggle(on) { sound.on = on; } }, { icon: "timer", label: _t("perf"), checked: perf.on, onToggle: (on) => perf.show(on) }, { icon: "restart", label: _t("demo.again"), onSelect() { setTool(null); fresh(); } }] }); nav.setBack(() => { location.href = "index.html"; }, _t("demo.back")); document.body.append(GameNav.bar(nav));

let last = 0, slow = 0, hudT = 0, rest = 0, stale = false; const STEP = 0.05;
function frame(now) {
  requestAnimationFrame(frame); const gap = now - last, dt = Math.min(0.1, gap / 1000 || 0.016), t0 = performance.now(); last = now; if (!ready || document.hidden) return; readKeys(dt); if (stale) { stale = false; resize(); }
  if (!frozen) { rest = Math.min(rest + dt * speed, 0.4); while (rest >= STEP) { town.step(STEP); rest -= STEP; } for (const e of town.events) if (e.type === "depart" && view.dist < 150) { const [t] = [e.t], s = town.stations.get(t.from); if (s && Math.hypot(s.rect.x - view.target.x, s.rect.z - view.target.z) < 60) sound.play("train"); } town.events.length = 0; }
  const t1 = performance.now(); view.draw(dt, frozen ? 0 : speed, Math.min(1, rest / STEP)); grips(); perf.frame(now, gap, t1 - t0, performance.now() - t1, view.r, view.quality); if ((hudT -= dt) < 0) { hudT = 0.5; $("pop").textContent = fmt(town.pop); $("flow").textContent = fmt(town.flow); panel(); }
  // A phone that can't keep up gets fewer pixels.
  slow = slow * 0.95 + dt * 0.05; if (slow > 0.036 && !frozen && view.quality > 0.55 && now > 6000) { view.quality -= 0.15; slow = 0.02; stale = true; }
}
window.FreightDemo = { get town() { return town; }, get ready() { return ready; }, get tool() { return tool; }, get sel() { return sel; }, get level() { return level; }, get draft() { return draft; }, setLevel, view, perf, setTool, setSpeed, fresh, go, freeze(on = true) { frozen = on; }, lost: [], screen: (x, z, h = 0) => view.project(x, h, z) };
drawBar(); setTool(null); requestAnimationFrame(frame);
setTimeout(() => view.load(new URL("../models/town.glb", import.meta.url).href).then(() => { fresh(); view.build(town); Object.assign(view.target, { x: -10, z: 30 }); view.dist = 330; go(0); ready = true; $("loading").hidden = true; }).catch((e) => { console.error(e); $("loading").textContent = _t("err.models"); }), 30);
